# Yeufonic — la guía

Esto trata de **usar** la aplicación. La instalación, y todo lo que necesitas antes de que funcione, está en el
[README](https://github.com/yeufonic/yeufonic#readme).

La aplicación escribe canciones con YuE2, un modelo que trabaja en dos pasos: primero escribe un **plan de partitura** —
la melodía, los acordes y las secciones, como texto — y después **renderiza** ese plan en audio.
Casi todo lo que sigue se deriva de esa división. Un plan cuesta segundos y se puede leer, editar y
desechar; un render cuesta minutos. Por eso la aplicación te deja ver el plan primero.

---

## Tu primera canción {#your-first-song}

1. Pulsa **+ Canción** en la parte superior del panel izquierdo. Se abre la ventana del editor.
2. **Escribe un estilo.** Una frase, no una lista de etiquetas: *«warm indie rock, expressive female lead, jangly
   guitars, 96 BPM»*. Es lo que más influye en el resultado.
3. **Añade una letra**, o pulsa **Escribir letra** y deja que Gemma la redacte a partir de una descripción.
4. Pulsa **Escribir plan de partitura**. La ventana se cierra y la toma aparece en el panel izquierdo. Con
   **Renderizar en cuanto el plan esté listo** marcado junto al botón, como está al principio, el plan
   pasa directamente a su render.

Para leer el plan antes de que se renderice nada, desmarca primero **Renderizar en cuanto el plan esté listo**. La
toma se detiene entonces en su plan: ábrela, y en su página **Partitura**, **Escribir un plan nuevo** vuelve a tirar los dados con una melodía que no
te guste por el precio de unos segundos, y **Renderizar esta partitura** la renderiza. Una toma que aún no tiene audio
se completa; una que ya tiene audio se renderiza como una toma nueva a su lado, así que un render nunca
sobrescribe una que quieras conservar. **Escribir un plan nuevo** funciona igual: en una toma con audio, el plan nuevo se escribe en una toma nueva a su lado (con *new plan* en el título), y la toma que has escuchado conserva su partitura y su audio.

La toma aparece en la biblioteca a la derecha y suena en la barra inferior.

### El panel de la toma y el editor {#the-take-panel-and-the-editor}

El **panel izquierdo** muestra la última toma en la que hiciste clic, solo para leer: su estilo, sus ajustes de sonido, las
primeras líneas de su letra, y su partitura como tonalidad, tempo, duración y los acordes de cada sección.
**+ Canción**, **+ Versión** y **+ Instrumental** arriba empiezan algo nuevo; el del tipo de
la toma destaca. El chevrón junto al panel lo pliega, para que las tomas tengan el ancho,
y lo trae de vuelta. Teclas sueltas actúan sobre la toma que muestra el panel (M para el rack de masterización, E para
el editor y más): consulta [Atajos de teclado](#hot-keys). Haz clic en el título de un bloque (Estilo, Sonido, Letra, Partitura) para plegarlo hasta el título; el panel lo recuerda en este navegador.

Crear y cambiar una toma se hace en la **ventana del editor**. Su botón principal en el panel dice lo que
corresponde: *Editar*, o *Revisar el plan y renderizar* cuando hay un plan esperando. **Vídeo**, al lado, abre el [videoclip](#music-videos) de la toma, una vez instalado el modelo de vídeo. Los botones
**Partitura** y **Otra vez** de una tarjeta también lo abren, igual que un doble clic en una tarjeta. Tiene tres
columnas (la canción, la letra y el sonido), todo a la vista, con la partitura en una pestaña propia.

Cerrar la ventana, con **Cerrar**, la cruz o Escape, conserva lo que escribiste.

El botón después de **Cerrar**, en la esquina superior derecha, hace que la ventana ocupe toda la ventana del navegador, y
un segundo clic la devuelve a su tamaño habitual. La ventana se abre como la dejaste la última vez. Al ocupar toda la ventana,
la columna de la letra toma toda su altura: el cuadro de la letra (cuando ya tiene palabras) y la estructura crecen en
el espacio, y el reproductor se queda al pie de la columna.

La fila superior de la ventana tiene, más grandes, los botoncitos de la tarjeta de la toma: Cantar de nuevo, Variaciones,
Probar más, Dentro, Sacar, Normalizar y Mover, cada uno donde lo mostraría la tarjeta. Normalizar está en azul
mientras la toma está normalizada, y un clic la devuelve entonces al nivel con que se renderizó; Dentro
se ilumina mientras la toma contiene otras, y cierra la ventana para mostrarlas bajo la toma.

### Una voz grabada {#a-recorded-voice}

Una toma puede cantarse con una voz entrenada a partir de grabaciones de alguien cantando: la tuya o la de quien canta en un corpus. La toma se renderiza como siempre; después su voz se separa, se vuelve a cantar con la voz y se mezcla de nuevo sobre el resto. Las voces se crean y gestionan en la página **Voces**, desde el menú. Necesita el servicio de voz opcional (en el README, «Recorded voices»); sin él, los campos de voz están ocultos.

#### Crear una voz {#making-a-voice}

**Nueva voz** crea una voz a partir de tus propias grabaciones, o una entrenada con las canciones de un corpus. Una voz de grabaciones empieza vacía, y su página las reúne:

- **Grabar…** abre la grabadora. Cada toma que conservas va a la voz tal como se cantó, nunca afinada automáticamente.
- **Subir…** acepta archivos de audio.
- **De la biblioteca…** añade grabaciones que ya tienes, como una voz que grabaste para una versión. Cada una tiene un reproductor para escucharla antes, y se enlaza, no se copia.

Cada grabación indica si es una voz sola (**solo voz**, marcado en lo que grabaste aquí) o una canción, que se separa primero. La página cuenta el canto: unos diez minutos a lo largo de tu registro son de sobra, y una grabación corta ya da una voz reconocible. Después pulsa **Entrenar**.

El entrenamiento espera su turno en la GPU y muestra su progreso en el indicador de trabajos y en el registro. **Entrenar de nuevo** vuelve a entrenar con las grabaciones tal como están ahora, o con las canciones del corpus. **De qué aprendió** guarda la voz separada de cada canción y los fragmentos entrenados, para escucharlos. Configuración → *Entrenamiento de voces* fija de cuánto canto aprende una voz, con cuántas pasadas y con qué arquitectura de entrenamiento (**RefineGAN 32k + Spin-v2** de forma predeterminada, marcado en los instaladores y pidiendo confirmación antes de descargarlo si se omitió, o **HiFi-GAN 48k + ContentVec** bajo el motor Applio).

#### Ajustes de una voz {#settings-for-a-voice}

Son los valores por defecto de la voz, fijados en su página. Una toma puede tener los suyos (abajo).

| Ajuste | Qué hace |
|---|---|
| **Octava** | Sube o baja la voz una octava entera, para quien canta en un registro muy lejano al de la toma. |
| **Nivel de la voz**, **Nivel de los instrumentos** | El equilibrio de la remezcla. |
| **Parecido** | Cuánto se ciñe la voz a los sonidos propios de quien canta. Más alto suena más parecido y puede sonar más procesado. Al 100 % la voz puede perder la letra: las palabras que nunca le oyó cantar pueden salir confusas, y el editor lo avisa. |
| **Formante** | El tamaño de la voz, sin cambiar la altura: *Más grave* suena más grande, *Más brillante* más pequeña. |
| **Mezcla** | Cuánto de la voz canta la voz grabada; el resto es la voz renderizada de la que salió. |
| **Sala** | Una sala corta bajo la voz convertida (*Seca*, *Sutil* o *Más*), para que se asiente en la mezcla. |
| **Brillo** | *Auto* sube su parte alta para igualar la de la voz renderizada; *Desactivado* la deja como salió de la conversión. |
| **Respiraciones y consonantes** | Cuánto conservan los sonidos de la voz renderizada: *Conservadas* quedan nítidas pero llevan un rastro de ella, *Convertidas* pueden romperse. |
| **Dinámica** | A quién sigue el volumen de la voz de frase en frase: a la toma, tal como se renderizó, o a los propios crescendos de la voz. |
| **Puerta final** | Atenúa suavemente las colas de reverberación tenues y la filtración de bajo nivel al final de las frases cantadas, antes y después de la conversión (*Desactivado*, *Suave*, *Estándar*, *Firme* o *Ajustada*). Súbela hacia *Firme* o *Ajustada* si oyes gruñidos graves al final de las frases; bájala hacia *Suave* o *Desactivado* si los finales suaves y susurrados parecen cortados. |
| **Detección** | Cuán seguro debe estar el detector de tono antes de cantar un fotograma como nota afinada (*Sensible*, *Equilibrado*, *Estricto* o *Muy estricto*). Los ajustes más estrictos tratan las respiraciones dudosas y las colas que se apagan como no sonoras, para que el modelo de voz deje de cantarlas como gruñidos graves. |
| **Tono mínimo** | El tono cantado más grave (*50 Hz* a *140 Hz*, por defecto *75 Hz*). Todo lo que quede por debajo de esta frecuencia se trata como no sonoro en lugar de cantarse; subirlo cerca de la nota real más grave de quien canta evita graznidos suboctava y gruñidos graves al final de las frases. |

#### Usar una voz en una toma {#using-a-voice-in-a-take}

En el editor, elige la voz en **Voz grabada**. **Configuración**, a su lado, abre los trece ajustes de arriba solo para esta toma; la toma los conserva, y el botón indica *ajustes propios* cuando difieren de los de la voz. El mismo panel plegable **Ajustes de la voz** está disponible en **Jam** bajo **Voz → Timbre:** cuando se elige una voz grabada (y **Canción completa** guarda los trece ajustes en la toma resultante).

#### Escuchar una voz antes de usarla {#hearing-a-voice-before-you-use-it}

**Escuchar**, en esos ajustes, reproduce la voz cantando un bucle corto, *Un hombre cantando* o *Una mujer cantando*, una y otra vez mientras cambias los ajustes, así oyes cada cambio al hacerlo. **Guardar como voz nueva…** guarda lo que oyes como una voz propia, con el mismo modelo.

**Tus propios bucles.** Los dos bucles vienen con la app; puedes añadir los tuyos:

1. Busca o graba de 15 a 30 segundos de una sola voz cantando sola: seca, sin acompañamiento, reverberación ni armonías.
2. Guárdalo como FLAC, WAV, MP3, M4A, OGG u Opus, con el nombre que quieres que aparezca.
3. Ponlo en la carpeta *voice-loops* de la biblioteca: `data/voice-loops` con Docker; en Windows, dentro de la carpeta `data` de la instalación, salvo que `data_dir` en `settings.ini` indique otra carpeta de biblioteca.
4. Abre de nuevo **Configuración**: aparece con su nombre de archivo.

#### Compartir e importar voces {#sharing-and-importing-voices}

- **Descargar voz** guarda una voz entrenada como zip para dársela a alguien.
- **Importar una voz…** añade una: ese zip, o un modelo RVC de otra parte (su archivo `.zip` o `.rar`, o su `.pth` y `.index` elegidos juntos). Una voz importada sin su índice puede recibirlo después con **Añadir su índice…**: Parecido se basa en él.
- **Voces listas para usar**, modelos RVC entrenados por otras personas, en sitios como [voice-models.com](https://voice-models.com/): **Importar una voz…** acepta el archivo `.zip` o `.rar` tal como se descarga.
- La receta de una toma nombra su voz y los ajustes de la toma para ella, e importarla recupera la voz con ese nombre en esta instalación, si existe.

#### Conseguir una voz limpia {#getting-a-clean-voice}

El resultado es una voz convertida sobre un acompañamiento separado, así que encaja con menos naturalidad que una voz que el modelo cantó por sí mismo.

- Una voz aprende la reverberación y la producción de la grabación junto con quien canta, así que un canto limpio y seco con una voz principal clara da una voz más limpia que un corpus de canciones mezcladas.
- Una sola canción o una grabación corta da una voz reconocible, pero que puede desdibujar palabras que nunca oyó cantar.
- Una voz entrenada con mucho más canto y muchas más pasadas, como suelen estarlo las voces listas para usar, conserva las palabras incluso con un Parecido alto.
- Si oyes un artefacto grave parecido a un gruñido al final de las frases cantadas (causado porque el detector de tono se engancha a colas de reverberación tenues o filtraciones al apagarse una frase), prueba a poner **Puerta final** en *Firme* o *Ajustada* y **Detección** en *Estricto* o *Muy estricto* (manteniendo **Tono mínimo** en *75 Hz* o subiéndolo cerca de la nota real más grave del cantante).

### Ajustes avanzados {#advanced-settings}

El botón **Avanzado** en la cabecera del editor abre ajustes solo para esta toma. La mayoría de las canciones
nunca los necesitan. Se guardan con la toma, así que *Editar* los encuentra como los dejaste.
El botón se ilumina cuando algún ajuste difiere de su valor por defecto, y **Restablecer valores** los devuelve
todos.

Cada número se usa tal como lo escribes. Uno fuera del rango habitual de un ajuste (el que nombra su fila) pone su casilla en ámbar y se usa igual, para quien quiera experimentar; uno que el motor no puede aceptar, como un top_p mayor que 1, se fija en el valor más cercano que acepta al salir de la casilla, y la casilla lo indica.

**Los valores lejos de los predeterminados pueden estropear una toma.** Estos ajustes cambian lo que se le pide al modelo, y algunas combinaciones (una temperatura alta del planificador con una Variedad del plan más viva, por ejemplo) hacen que el plan salga ilegible o que el renderizado falle. Si una toma falla tras un cambio aquí, pulsa **Restablecer valores**, o acerca los valores a los predeterminados, y vuelve a intentarlo; el registro nombra los valores con que se ejecutó un plan o renderizado fallido.

Algunos actúan sobre el plan, y otros sobre el render y el archivo final:

- **Pasos de difusión** (16–64, por defecto 32): cuántos pasos da el decodificador de audio. Más pasos tardan
  más en renderizar.
- **Seguir el estilo/CFG** (0–100, por defecto 1.0): con cuánta firmeza sigue la música el estilo y la letra, la guía
  de la etapa que convierte la partitura en sonido (CFG). Por encima de 1.0 se acerca más a ellos; por debajo, se aleja. La
  diferencia es sutil con valores pequeños, y un render tarda un poco más. Se puede introducir cualquier valor que acepte el motor:
  una guía muy alta tiende a sonar áspera más que más fiel. Se muestra cuando el motor lo tiene: yue2.cpp, o el motor ComfyUI
  en su versión más reciente (reconstruye un motor Docker antiguo para tenerlo).
- **Evitar:** palabras de las que alejarse, como «drums» o «rap vocals». Se añaden al estilo
  como «avoid: …». Es una pista para el planificador, no una garantía: el renderizador no tiene prompt negativo.
- **Fijar tonalidad:** el plan se traslada a esta tonalidad una vez que el planificador lo ha escrito. El planificador ignora
  una tonalidad nombrada en el estilo, así que esto se hace sobre la propia partitura: cada nota y cada acorde se desplaza el
  mismo intervalo y se reescribe la armadura. Un plan menor sigue siendo menor, y solo se mueve
  la tónica. Un plan que la aplicación no puede leer con certeza, como uno en un modo o con un cambio de tonalidad
  a mitad, se queda en la tonalidad del planificador y el registro lo indica.
  Al planificador no se le puede pedir un modo, así que el bloqueo solo nombra la nota; para una canción en menor, haz unas cuantas y quédate con una en menor (**Probar más** hace varias a la vez).
- **Fijar tempo** (BPM): el plan se fija a este tempo, que sustituye a cualquier tempo del estilo o de la
  propia partitura del planificador, y el render lo sigue.
- **Compás** (Auto, 4/4, 2/4, 3/4 o 6/8): la partitura se escribe en este compás y el render la sigue: 3/4 para un vals, 6/8 para un ritmo mecido. Auto lo deja al planificador, que casi siempre escribe en cuatro. No sirve para una versión, que mantiene el de su grabación.
- **Límite de tokens de la partitura** (por defecto 8192): lo máximo que puede escribir el planificador. Un límite más bajo impide que el plan de una canción corta
  se alargue.
- **Límite de acorde sostenido** (compases, por defecto 8): el máximo de compases que el planificador se queda en una misma fundamental antes
  de tener que cambiar.
- **Bonificación de armonía fuera de tono** (0–10, por defecto 0): con cuánta fuerza se empuja al planificador hacia acordes
  prestados y fundamentales fuera de la tonalidad principal. Estos dos actúan sobre las elecciones del planificador, así que se ven como
  una diferencia en los acordes del plan más que como una diferencia clara al oído. Compara en la ventana
  Partitura.
- **Las voces siguen las indicaciones** (una casilla bajo el cuadro de la letra, que aparece cuando la letra tiene una indicación de voz como
  `[male voice]`; activada para una toma nueva): la melodía de cada línea indicada se mueve por octavas a donde se canta la voz que
  nombra su indicación. Consulta [La letra](#the-words).
- **Seguir esta estructura exactamente** (una casilla bajo el cuadro de la letra, no en Avanzado; canciones; desactivada por defecto): el plan escribe exactamente las secciones que nombra la letra, en
  orden, y ninguna más. Desactivada, el planificador da forma a la canción por su cuenta y a menudo añade una intro, un outro o un
  interludio, o deja fuera una sección. Un plan puede aun así terminar antes que la lista.
- **Las secciones empiezan distinto** (Seguir la armonía, Siempre, Nunca): si una sección puede empezar con los mismos
  acordes que la anterior. *Seguir la armonía* lo activa a partir de Colorida y lo deja desactivado por debajo; *Siempre* y
  *Nunca* deciden para esta toma en cualquier nivel, para comparar dos planes con y sin.
- **Volumen objetivo:** el nivel al que se normaliza una toma. Solo se aplica cuando la normalización está activada.
- **Fundido final** (segundos, por defecto 3): la duración del fundido cuando una toma se corta en el límite de
  duración.
- **Muestreo** (plegado al pie de la ventana): los valores de muestreo propios del planificador y de la etapa musical, temperature, top_p, top_k y repetition_penalty, para quien los quiera en números. Cada casilla vacía sigue la Variedad del plan (el planificador) o la Interpretación (la etapa musical) y muestra su valor en gris; un valor escrito sustituye solo a ese, y la tarjeta muestra entonces *(propio)* junto al Plan o la Interpretación. Los valores se guardan con la toma y su archivo de receta. Los valores muy alejados de los preajustes pueden hacer que el planificador escriba una partitura que no se pueda renderizar.

### Qué poner en el cuadro Estilo {#what-to-put-in-the-style-box}

YuE2 lee esto como la descripción de una grabación, así que describe una grabación. Idioma, género, voz,
instrumentos, ambiente, tempo y producción, más o menos en ese orden, todo en una frase. Las listas de etiquetas sueltas
funcionan peor, y los marcadores de sección como `[Verse]` van en la letra, no aquí.

Los chips **Voz** de debajo escriben en el estilo por ti: femenina, masculina o dúo, y un carácter
como aireada o rasgada. Son un atajo para escribir, y puedes editar el resultado a mano.

**Sonidos**, bajo la casilla, ofrece instrumentos, formas de tocar, géneros, producción y ritmo. Haz clic en uno para añadirlo al estilo, otra vez para quitarlo, y usa sus cuatro barras para decir con cuánta fuerza lo quieres, de Sutil a Protagonista. Los instrumentos están en grupos como Sintes, Cuerdas y Metales: haz clic en un grupo para abrirlo. Lo que escribes en la casilla también aparece ahí. Para sacar el estilo de una grabación, consulta [Extraer el estilo](#extracting-the-style).

### Redactar la letra {#drafting-the-lyrics}

**La estructura.** Sobre el cuadro de la letra, mientras no tiene palabras, una canción tiene una **estructura** que construir, como una instrumental: una lista de secciones que puedes reordenar, quitar y ampliar (intro, estrofa, preestribillo, estribillo, puente, interludio, outro).

- **Empezar con…** la llena con una forma habitual, y la descripción de cada forma dice para qué sirve.
- Un **interludio** es un pasaje instrumental: el redactor pone su etiqueta en una línea propia, y el planificador lo toca con la voz instrumental.
- **Poner secciones en el cuadro de la letra** coloca las etiquetas como secciones vacías para escribir debajo a mano.
- En cuanto el cuadro tiene palabras, la letra es lo que se canta y la estructura se aparta.

**Escribir letra**, junto al cuadro de la letra, pregunta de qué trata la canción y escribe palabras para las secciones que construiste.

- **Versos por estrofa o estribillo** fija cuánto dura cada una: más versos en una sección dan una canción más larga, porque el planificador escribe más o menos tanta música como palabras hay.
- El estilo de arriba marca el ambiente.
- Gemma escribe el borrador en el mismo motor, y llega al cuadro con un título si no habías puesto uno; un [LLM externo](#external-llm) puede escribirlo en su lugar, configurado en Configuración.
- La ventana se cierra en cuanto empieza el borrador, y el progreso aparece junto al cuadro de la letra.

Los botones del editor de letras también añaden cualquiera de estas secciones, además de indicaciones de voz (+ Hombre, + Mujer, + Ambas).

**Cómo suenan los versos** fija el ritmo y la rima que busca el redactor, de *Natural* (por defecto) a *Corto y contundente* o *Largo y fluido*: [La letra](#the-words) enumera cada opción.

Es un primer borrador. Los versos tienen métrica y rima, pero un modelo recurre a imágenes conocidas, y nada comprueba si un verso ya es de otra persona. Léelo y hazlo tuyo antes de planificar.

---

## Escribir una canción a partir de un prompt: todas las opciones {#writing-a-song-from-a-prompt-every-option}

**+ Canción** tiene ya muchas opciones. Ninguna es obligatoria: un estilo y algo de letra bastan, como en
[Tu primera canción](#your-first-song). Este capítulo las recorre todas en el orden en que las muestra el editor,
sus tres columnas (la canción, la letra y el sonido), y después qué hacer tras el plan. Termina con una
tabla de los deseos habituales, como una canción más larga o un estribillo que suene distinto de la estrofa.

Las columnas pueden hacerse más anchas o más estrechas: arrastra la barra entre dos de ellas (aparece cuando el ratón está sobre el espacio entre ambas) y haz doble clic en ella para volver a los anchos de siempre. Los anchos se guardan en este navegador. En una ventana estrecha, las columnas se colocan una encima de otra.

### La canción {#the-song}

- **Título.** Opcional. Si se deja en blanco, se usa la primera línea de la letra.
- **Estilo.** La lista **Elegir un estilo…** tiene 200 puntos de partida, del afrobeats al zydeco, por orden alfabético.
  Elegir uno llena el cuadro Estilo con una descripción completa, que luego puedes editar. Los chips de debajo son diez arranques
  rápidos para una canción: warm indie rock, soulful jazz-pop, synthwave, acoustic ballad, heavy rock, modern pop,
  country, hip hop, smooth R&B y dance pop. Consulta [Qué poner en el cuadro Estilo](#what-to-put-in-the-style-box).
- **Escribir estilo.** Escribe una idea breve en el cuadro Estilo y pulsa **Escribir estilo**, junto a **Elegir un estilo…**,
  para ampliarla a un prompt de estilo de YuE2 rico y detallado que cubra subgénero y época, instrumentos específicos y
  técnicas de interpretación, ritmo y groove de bajo, tempo, color armónico, carácter de producción, ambiente e interpretación
  vocal (o instrumentos principales en modo Instrumental). Usa el LLM elegido en Configuración: tu LLM externo se ejecuta de
  inmediato sin esperar a que termine un renderizado, mientras que Gemma local hace cola en la GPU y se descarga al acabar.
  La palabra disparadora de cualquier LoRA de estilo activo se mantiene al principio.
- **Guardar un estilo propio.** **Guardar**, junto a la lista, guarda lo que hay en el cuadro Estilo con un nombre que le
  des. La primera entrada de la lista, **Estilos guardados**, abre los que guardaste; la papelera junto a uno lo borra, y la
  búsqueda de la lista los encuentra junto con los 200. Guardar con un nombre ya usado sustituye ese estilo. La palabra disparadora de una
  LoRA de estilo no se guarda, y se vuelve a poner para el LoRA que esté elegido cuando uses el estilo.
- **Un tempo en el estilo es solo una pista.** El planificador suele elegir el suyo. Para fijar el tempo, usa **Fijar tempo** en
  Avanzado.
- **Voz.** Los chips escriben una voz (femenina, masculina, dúo y un carácter) en el estilo por ti.
- **LoRA de estilo.** Bajo la columna del sonido. Consulta [LoRA de estilo](#style-loras).

### La letra {#the-words}

**La estructura.** Encima del cuadro de la letra, mientras no tenga palabras, hay una lista de secciones: el orden que
seguirá la canción. Cada fila se puede cambiar a otra sección, subir o bajar (o arrastrar), o quitar, y los
chips bajo la lista añaden una sección. Las secciones son intro, estrofa, preestribillo, estribillo, puente, interludio y outro.
Un **interludio** es un pasaje instrumental: no tiene palabras, y el planificador lo toca con la voz instrumental.
(`solo` no es una sección que el planificador conozca; el interludio es la forma de pedir uno.)

**Empezar con…** llena la lista con una forma habitual. Pasa el ratón por una opción para ver a qué se adapta:

| Forma | Secciones | Se adapta a |
|---|---|---|
| Estrofa, estribillo, puente | estrofa, estribillo, estrofa, estribillo, puente, estribillo | la canción clásica: pop, rock, country |
| Corta | estrofa, estribillo, estrofa, estribillo | folk, punk, primer rock and roll |
| Intro y outro | intro, estrofa, estribillo, estrofa, estribillo, outro | baladas, soft rock, cantautores |
| Historia | estrofa, estrofa, estribillo, estrofa, estribillo, outro | canciones narrativas, folk, country |
| Pop con preestribillo | estrofa, preestribillo, estribillo, estrofa, preestribillo, estribillo, puente, estribillo | pop moderno, dance-pop, pop rock |
| Gancho primero | estribillo, estrofa, estribillo, estrofa, estribillo, puente, estribillo | pop de la era del streaming, indie pop |
| Corta y sencilla | estrofa, estribillo, estrofa, estribillo, estribillo | punk, garage rock, rockabilly |
| Hip-hop | intro, estrofa, estribillo, estrofa, estribillo, estrofa, outro | rap, hip-hop, trap, R&B |
| Doble puente | estrofa, estribillo, estrofa, estribillo, puente, puente, estribillo, estribillo | power ballads, rock progresivo y sinfónico |
| Interludio | estrofa, estribillo, interludio, estrofa, estribillo, puente, estribillo | rock, pop rock, indie |
| Todas las partes | intro, estrofa, preestribillo, estribillo, interludio, estrofa, preestribillo, estribillo, outro | pop, dance-pop |

**Cuántas secciones.** El planificador suele escribir de 8 a 10 secciones pida lo que pida la letra, así que una lista de más
de 10 se condensa y las palabras de las secciones que descarta no se cantan. El constructor lo avisa cuando la lista es
así de larga. Una canción no se alarga añadiendo secciones; cada una simplemente se acorta. Consulta
[Alargar la canción](#making-the-song-longer).

**Poner secciones en el cuadro de la letra** inserta las secciones como etiquetas vacías, listas para escribir debajo a mano. En cuanto el cuadro tiene
palabras, se canta la letra, y el constructor se aparta.

**Escribir letra.** Describe de qué trata la canción y un modelo escribe palabras para las secciones que construiste. Pide
tres cosas:

- **Versos por estrofa o estribillo** (4, 6 u 8; 6 por defecto). Más líneas en una sección dan una canción más larga,
  porque el planificador escribe más o menos tanta música como palabras hay. Una intro, un puente o un outro se quedan en 2 a 4 líneas,
  y un interludio no tiene ninguna.
- **Cómo suenan los versos.** La lista muestra las sílabas que busca cada línea. El antiguo autor producía casi siempre las mismas
  líneas rimadas de ocho sílabas, y esto lo cambia:

| Opción | Busca | Lo que obtienes |
|---|---|---|
| Natural (por defecto) | 3-13 sílabas | Una mezcla de líneas cortas y largas, algunas rimas, sin pulso fijo |
| Rima regular | 6-10 sílabas | Líneas iguales que riman de dos en dos: la forma tradicional, y lo que hacía antes el autor |
| Ritmo hablado | 5-14 sílabas | Conversacional y rítmico, como el habla o el rap, con rimas internas |
| Rima suelta | 4-13 sílabas | Algunas rimas, algunas asonantes, algunas ninguna, y líneas de distinta longitud |
| Corto y contundente | 3-6 sílabas | Líneas cortas y frases repetidas |
| Largo y fluido | 10-14 sílabas | Líneas largas que fluyen como un pensamiento |

  Se recuerda la última opción. Son objetivos, no garantías: un modelo de lenguaje los sigue de cerca en los
  extremos (corto y contundente, largo y fluido) y con más holgura en los matices.
- **El encargo** en sí, con tus propias palabras, y el estilo de arriba, que marca el ambiente. El encargo se guarda con la toma,
  así que abrir una toma y pulsar **Escribir letra** muestra de qué se pidió que tratara, listo para cambiarlo y volver a escribir.

El borrador llega al cuadro de la letra, y la ventana se cierra en cuanto empieza. Es un primer borrador: léelo y hazlo
tuyo.

**Seguir esta estructura exactamente** (la casilla bajo el cuadro de la letra, desactivada por defecto). El planificador toma las etiquetas
de sección de la letra como orientación, y a su aire escribe su propia forma: a menudo añade una intro y un outro,
cambia un puente por un interludio y una estrofa, o condensa una lista larga. Con esto activado, el plan escribe exactamente las
secciones que nombra la letra, en ese orden, y ninguna más. No puede añadir una intro o un outro que no
hayas puesto. El planificador sigue decidiendo cómo es la música y cuándo empieza cada sección. Solo se aplica a canciones.

**Quién canta cada línea: indicaciones de voz.** Una línea sola entre corchetes que nombra una voz dice quién canta las
líneas siguientes, hasta la próxima indicación o la próxima sección:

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

Escribe una indicación como `[male voice]`, `[female voice]` o `[both voices]`, cada una en una línea propia entre corchetes.

- El editor de letras ampliado tiene los botones **+ Hombre**, **+ Mujer** y **+ Ambas** en su cabecera para insertarlas en el cursor.
- Son las formas con las que se probó la función, junto con `vocal` por `voice` (`[female vocal]`) y `[male and female voices]` para ambas.
- Puedes añadir palabras propias después de una coma, como en `[female voice, soft and close]`; no cambian quién canta.
- Una sección sin indicación se deja al planificador.
- También se leen otras formas, para que no se ignoren letras escritas en otra parte: `[man]`, `[woman]`, `[duet]`, una indicación dentro de la etiqueta de una sección como `[Verse 2 - female vocal]`, y una indicación entre paréntesis, `(female voice)`. Los corchetes son la costumbre más segura: las palabras entre paréntesis suelen ser coros, y puede que se canten.

**Una indicación sola no decide la voz.** Quién canta depende sobre todo de lo aguda que esté escrita la melodía: el mismo verso una octava más arriba lo canta una mujer, y al planificador le gusta escribir una estrofa en dos octavas, cambiando cada cuatro versos o así, sea quien sea el indicado.

- **Las voces siguen las indicaciones** (una casilla bajo el cuadro de la letra, visible en cuanto la letra tiene una indicación; activada en una toma nueva) mantiene las indicaciones: al escribir el plan, cada tramo indicado de la melodía se mueve por octavas enteras hasta donde canta esa voz, grave para un hombre y aguda para una mujer. Nada más cambia en el plan.
- Se vuelve a hacer antes de cada renderizado, así que sigue un cambio en la letra o en la partitura.
- En la página de la partitura, **Voces según indicaciones** hace lo mismo una vez con la partitura del cuadro, para una toma hecha sin la casilla; guarda la partitura y renderízala.

Tres cosas que conviene saber:

- **Quién canta una línea sigue siendo en parte azar.** Con la melodía en su sitio, la mayoría de las líneas van a la voz
  indicada, pero un render puede aun así dar una a la otra voz. Vuelve a renderizar con otra semilla, o usa
  **Probar más**.
- **Ambas** pone la línea donde canta una mujer y deja la segunda voz al render, que a menudo mete una
  en un estribillo. Pide un dúo más que crearlo: cuánto oyes de la segunda voz varía de un
  render a otro. Aún no hay forma de escribir dos cantantes en una línea sin que la letra sufra.
- Una toma hecha antes de que existiera esta casilla conserva su partitura tal cual; márcala, o usa **Voces según indicaciones**, para ajustarla.

**Escribir a mano.** El botón Expandir abre un editor a tamaño completo con botones para intro, estrofa, preestribillo,
estribillo, puente, interludio, outro e instrumental. Una sección es una línea como `[Verse]` seguida de sus líneas; una
etiqueta sin líneas debajo, como `[Interlude]`, es un pasaje instrumental.

### El sonido {#the-sound}

- **Armonía** (el deslizador): lo atrevidos que son los acordes. Una canción nueva empieza en **Variada**, con la interpretación
  en **Amplia** (y **Estándar** para versiones): en nuestras propias pruebas esa combinación dio las interpretaciones más
  interesantes desde el punto de vista musical, así que es un buen punto de partida. Mueve
  cualquiera de los dos a tu gusto. Las tomas existentes conservan aquello con lo que se hicieron. A su aire, el planificador tiende a escribir un bucle de
  cuatro acordes y usarlo en cada sección, y cada nivel lo aleja un poco más de eso. Los niveles se suman unos
  a otros:

  | Nivel | Qué hace con los acordes | Elígelo cuando |
  |---|---|---|
  | Familiar | Nada: los acordes de YuE2, a menudo un solo bucle para toda la canción | Te gusta la primera idea del planificador, o quieres el acompañamiento más sencillo |
  | Variada | Desalienta repetir exactamente los acordes que acaba de usar, así que los recolorea (un F, luego un Fmaj7) pero se queda en la tonalidad | El bucle suena demasiado igual y quieres que la canción siga siendo convencional |
  | Colorida | Lo mismo, con más fuerza: estrofa y estribillo se separan, con acordes más ricos. Una sección tampoco puede empezar con los mismos acordes que la anterior, así que un estribillo ya no empieza como su estrofa | Quieres que el estribillo sea un impulso, no una repetición. Un buen primer paso |
  | Aventurera | Desalienta las *fundamentales* usadas hace poco, no solo las grafías, así que la armonía tiene que viajar, y toma acordes prestados de fuera de la tonalidad | Quieres movimiento y sorpresa, y estarás atento a un acorde que suene raro |
  | Fuera de tono | Atrevida, con una atracción hacia acordes fuera de la tonalidad | Experimentos. Cuenta con descartar algunos planes |

  A partir de Colorida, las elecciones de acordes salen más distintas de una sección a otra: más acordes diferentes en una
  canción, más patrones de cuatro compases que no se repiten, y menos estribillos que copian el comienzo de la estrofa. El plan sigue
  siendo una canción normal, así que vale la pena probar uno o dos niveles más antes de recurrir a una Variedad del plan más salvaje.
  En **Avanzado**, **Las secciones empiezan distinto** se puede poner en *Siempre* o *Nunca* para probar un plan con y sin
  la regla del estribillo; el valor por defecto, *Seguir la armonía*, está activo a partir de Colorida. Un estilo como el trap o el ambient suele
  basarse en bucles por naturaleza, así que espera un cambio menor que en pop o rock. Consulta [Armonía](#harmony) para las mediciones.
- **Variedad del plan.** Con cuánta libertad escribe el planificador todo lo demás. Consulta [Variedad del plan](#plan-variety).
- **Interpretación.** Cómo se interpretan las notas al renderizar. Consulta [Interpretación](#interpretation).
- **Límite de duración.** Lo más tarde que puede terminar la canción. Consulta [Duración](#length).
- **Modo.** *Completo* conserva los acordes del plan; *melodía* deja libre el acompañamiento. *Sin partitura*, para canciones, no escribe
  ningún plan: consulta [Una canción sin partitura](#a-song-with-no-score).
- **Semilla**, y **conservar esta semilla**. Consulta [La semilla, y reproducir una toma](#seed-and-reproducing-a-take).
- **Pulido de producción** y **Normalizar el volumen.** Consulta [Pulido de producción](#production-polish).
- **Renderizar en cuanto el plan esté listo**, junto al botón al pie de la ventana, hace el plan y el render
  sin parar entre medias. Está marcado al principio, y el editor recuerda tu elección. Desmárcalo para leer el
  plan primero.
- **Avanzado** (el botón de la cabecera): pasos de difusión, Seguir el estilo/CFG, Evitar, Fijar tonalidad, Fijar tempo, la partitura más larga,
  límite de permanencia en un acorde, bonificación de armonía externa, Secciones que empiezan distinto, sonoridad objetivo y el fundido final. Consulta
  [Ajustes avanzados](#advanced-settings).
- **Masterización** (el botón a su izquierda, o pulsa **M**, cuando la toma tiene sonido) abre el rack de masterización sobre el editor para la toma que contiene. El botón está en verde mientras el rack cambia cómo suena la toma. Cambia entre los buses **Master** y **Voz** en la barra bajo la cabecera para moldear toda la mezcla o procesar la voz aislada por separado con controles en directo de **Nivel de la voz** (-12 a +12 dB), **Fondo** (-12 a +6 dB) y **Solo** únicamente en reproducción (las tomas con voz grabada, incluidas las tomas con armonía vocal, conservan automáticamente sus mitades de voz y acompañamiento previas a la mezcla; las demás tomas cantadas usan stems separados u ofrecen **Crear stems**). Los módulos del rack, en orden:

  1. **Supresor de ruido y puerta DS-201** (abajo)
  2. Un ecualizador estilo 1073
  3. Un ecualizador paramétrico
  4. Un compresor
  5. **501 Chorus Echo** (abajo)
  6. Un ampliador estéreo (bus Master)
  7. **Reverb de mastering 480L** (abajo)
  8. **Espacio 3D** (bus Master, abajo)
  9. Un limitador

  Cada módulo se pliega a su barra con la flecha de su izquierda, y la toma recuerda cuáles están plegados. Los mandos y faders se ajustan haciendo clic y arrastrando en vertical (**Mayús** para control fino, doble clic para restablecer), de modo que el desplazamiento con dos dedos en el trackpad siempre recorre el rack con limpieza.

  **Motor DSP (`WEBAUDIO | WASM`).** El selector de la cabecera del rack viene en **WASM** por defecto y ejecuta toda la cadena de mastering (supresor de ruido y puerta DS-201, ecualizador 1073 y paramétrico de 7 bandas en 64 bits con sobremuestreo 2x, compresor FET 76-LN de latencia cero, 501 Chorus Echo, ampliador estéreo vintage, reverb algorítmica 480L y limitador brickwall true-peak 670 con sobremuestreo 4x y medición LUFS y true-peak ITU-R BS.1770-4) dentro de una única pasada AudioWorklet en Rust WebAssembly. Puedes volver a **WEBAUDIO** en cualquier momento para comparar; sobre HTTP remoto sin cifrar (donde los navegadores desactivan AudioWorklet), el rack recurre automáticamente a Web Audio.

- **Supresor de ruido y puerta DS-201**, el primero de la cadena tanto en el bus Master como en el bus Voz (tanto en WASM como en Web Audio), combina dos etapas independientes de control de ruido con 6 preajustes de fábrica:
  - **DE-NOISER:** un reductor de ruido adaptativo de banda ancha respetuoso con la música para siseo continuo, zumbido y aire de sala, con modos de enfoque **BROAD** (espectro completo), **HISS** (siseo de alta frecuencia de cinta, micrófono y aire) y **HUM+HISS** (zumbido de red de 50/60 Hz, retumbo y siseo agudo protegiendo el núcleo de la voz), profundidad **SUPPRESS** (`0-100%`), techo de sensibilidad **FLOOR** (de `-75` a `-20 dB`) y un medidor LED en directo de reducción en dB.
  - **KEY FILTER:** moldea la señal de disparo sidechain con **LO CUT** (de `20 Hz` a `2 kHz`, para rechazar la filtración de bombo y bajo) y **HI CUT** (de `500 Hz` a `20 kHz`, para rechazar la filtración de charles y platos), además de **KEY LISTEN** solo en escucha directa para aislar la señal filtrada mientras ajustas los cortes (nunca se graba en las exportaciones).
  - **DYNAMICS:** alterna entre un **EXPANDER** descendente suave de curva blanda y una puerta **GATE** con histéresis de doble umbral, con **THRESH**, **RATIO / HYST**, **RANGE** (suelo de atenuación de `-80` a `0 dB`), **ATTACK**, **HOLD**, **RELEASE**, testigos luminosos tipo semáforo **CLOSED / HOLD / OPEN** y un medidor de atenuación en directo.

  **El ecualizador paramétrico.** Cada una de sus siete bandas es un punto en la gráfica:

  - Arrastra un punto en horizontal para su frecuencia, y arriba o abajo para su ganancia.
  - Gira la rueda sobre él para su anchura; haz doble clic para devolverlo a su sitio.
  - La franja bajo la gráfica fija el tipo de la banda elegida (corte de graves, estante de graves, campana, muesca, estante de agudos, corte de agudos) y la activa o desactiva.
  - **Plano** devuelve todas las bandas a 0 dB, y el botón de la esquina de la gráfica cambia cuántos decibelios muestra.

  **Teclas.** Con el rack abierto, la barra espaciadora reproduce y pausa la toma, **M** cierra el rack y las flechas se mueven por ella y ajustan el volumen, como en la página principal. Escape cierra el rack, y otra vez cierra el editor.

- **501 Chorus Echo**, entre el compresor y el ampliador/la reverb tanto en el bus Master como en el de Voz, modela una unidad clásica de eco de cinta, chorus estéreo BBD y reverb de 3 muelles:
  - Pulsador **CHORUS** + mando **INTENSITY**: chorus estéreo suave de doble fase.
  - Pulsadores **ECHO** y **S on S**: delay de cinta de 4 cabezales (**MODE** de 1 a 6: `PB1`, `PB2`, `PB3`, `PB1+PB3`, `PB2+PB3`, `PB1+PB2+PB3`) más el cabezal extra largo Sound-on-Sound (de `0,55 s` a `1,8 s`), con saturación de cinta, atenuación de agudos en la realimentación, sutil fluctuación y trémolo de cinta (wow y flutter), **REPEAT / SINGLE** (realimentación frente a slapback único), **DIRECT ON/OFF** (kill-dry) y **SYNC** opcional ajustado al BPM detectado de la toma (de `1/16` a `1/2`).
  - **REVERB** (**VOLUME** de `OFF` a `100%`): reverb de tanque de 3 muelles, además de **TONE** solo para la señal wet (**BASS** y **TREBLE**, ±10 dB), barra LED de nivel de entrada y 8 preajustes de fábrica.

- **Reverb de mastering 480L**, entre el ampliador y Espacio 3D, añade un espacio de estudio vintage pensado para masterización: 6 algoritmos base (*Large Hall*, *Medium Hall*, *Small Hall*, *Plate*, *Ambient Space* y *Room*), 32 preajustes clásicos del banco 480L v3.0 y de masterización con selectores <strong>&lt;</strong> / <strong>&gt;</strong>, filtros HPF y LPF previos a la reverb con pendiente conmutable de 12/24 dB/oct, matrices de entrada y salida Mid/Side, un **Ducker dinámico wet** controlado por la señal seca con medidor de reducción de ganancia de 8 LED, anchura estéreo (0–150 %) y un **Mono-Maker** de 24 dB/oct, mezcla Dry/Wet de fase lineal con **Escala Mastering** (recorrido fino de 0–10 %), **Delta (Solo Wet)** y cambio entre la vista clásica **LARC** de 6 faders y la **Vista Mastering** todo en uno.

- **Espacio 3D**, un módulo del rack entre la reverb y el limitador, coloca la toma a tu alrededor para auriculares, de una de dos maneras:

  | Desde | Qué ajustas |
  |---|---|
  | **Mezcla** | Dos altavoces virtuales delante (**Anchura**) y dos detrás (**Trasero**), con **Envolvente** fijando cuánto de la anchura y el ambiente de la mezcla suena desde los de detrás; arrastra también los altavoces por el círculo. **Altura** los eleva todos y **Sala** añade una sala corta. |
  | **Stems** | Cada stem de la toma se coloca por separado: elige uno bajo el círculo, arrastra luego alrededor del círculo para colocarlo, y la rueda lo abre. **Crear stems** abre la ventana Stems cuando la toma no tiene. |

  **Delante**, **Amplia** y **Alrededor** lo ajustan todo de una vez. Lo que oyes es para auriculares y nunca forma parte del archivo de la toma. Para conservarlo:

  - **Descargar**, en Auriculares, lo guarda como WAV.
  - **FLAC** y **AC-3**, en Altavoces 5.1, guardan la toma para altavoces envolventes (desde stems, cada uno va a los altavoces a ambos lados de donde está colocado).
  - La ventana Guardar de la toma ofrece las mismas descargas mientras su Espacio está activo.

### Alargar la canción {#making-the-song-longer}

La duración de una canción la fija su plan, y el render sigue la duración del plan. Esto es lo que la mueve:

| Para conseguir… | Haz esto |
|---|---|
| Una canción más larga | Da más líneas a cada sección (**Versos por estrofa o estribillo**: 6 u 8) |
| Una canción más lenta y más larga | Pon un **Fijar tempo** en Avanzado. El mismo plan a menos BPM dura más |
| Una canción más larga añadiendo secciones | No funciona: un plan tiene unas 8 a 10 secciones, así que más solo se acortan o se condensan |
| Más de lo que permite el plan | Escribe un plan nuevo; las duraciones varían mucho entre ejecuciones con la misma letra |
| Una canción que termine al final de su letra | Sube el límite de duración solo si se corta; el límite es un tope, no un objetivo |

### Después del plan {#after-the-plan}

- **Renderizar esta partitura** crea una toma nueva siempre que la toma abierta ya tiene audio, así que un render nunca sobrescribe una
  que quieras comparar. Una toma que aún no tiene audio se completa.
- **Conservar esta melodía** (tras cambiar la letra de una toma): canta la partitura de la toma con la nueva letra, como toma nueva. La
  melodía no puede ganar secciones ni notas, así que si tu letra tiene más secciones que la melodía, o muchas más o muchas menos
  sílabas que notas tiene (líneas largas en una melodía hecha para cortas, o cortas en una hecha para largas), la
  casilla se desmarca sola y se escribe un plan nuevo, con una línea que dice por qué. Consulta [Misma melodía, nueva letra](#same-tune-new-words).
- **Filtrar la biblioteca.** Los interruptores **Canción**, **Versión** e **Instrumental** junto a los filtros muestran solo esos
  tipos en el espacio abierto; elige más de uno, o ninguno para todos los tipos.

---

## Leer y corregir el plan {#reading-and-fixing-the-plan}

El plan está escrito en **notación ABC**: música como texto plano, letras en lugar de puntos en un pentagrama.
Chris Walshaw la ideó a principios de los noventa para enviar melodías folk por correo electrónico, y se quedó.

No necesitas leerla. La aplicación muestra el mismo plan como **cifrado de acordes** y como **notación
en pentagrama** real bajo el editor, y **Piano roll** lo abre todo a tamaño completo. Pero el texto es lo que YuE2
escribió y a partir de lo que renderiza, así que vale la pena saber moverse por él.

### Leer un plan {#reading-a-plan}

Un plan empieza con una cabecera, una letra y dos puntos por línea:

```
X:1
M:4/4
L:1/32
Q:1/4=120
V: Vocal clef=treble name="Vocal Melody"
V: Ins   clef=treble name="Ins Melody"
K:D#m
```

| Línea | Significa |
|---|---|
| `X:1` | el número de la melodía. Todo archivo ABC empieza con uno |
| `M:4/4` | el compás — cuatro tiempos por compás |
| `L:1/32` | la duración unitaria: una letra sola dura una fusa |
| `Q:1/4=120` | el tempo — una negra a 120 pulsaciones por minuto |
| `V:` | declara una voz. YuE2 escribe dos, una línea vocal y una instrumental |
| `K:D#m` | la tonalidad, re sostenido menor. `K:` siempre va al final de la cabecera |

Después, la música en sí:

```
% intro
V: Vocal
z24z4"D#m"z4|"D#m"z32|
V: Ins
Z|d16a16-|a16g8a8|
```

- **Las notas son letras.** `d16` es un re que dura 16 unidades. Las minúsculas suenan una octava por encima de las mayúsculas,
  y `'` o `,` las desplazan más.
- **`-` liga** una nota con la siguiente, para que suenen como una.
- **`z` es un silencio**, con una duración como una nota. Una `Z` mayúscula es un silencio de compás entero.
- **Los acordes van entre comillas dobles**, como `"D#m"`, y se colocan delante de la nota en la que empiezan. Esto
  es lo que edita **buscar y reemplazar**.
- **`|` es una barra de compás**, y **`%` abre un comentario** — así se marcan las secciones:
  `% intro`, `% verse`, `% chorus`.

Así que ese fragmento dice: re sostenido menor, cuatro por cuatro, 120 pulsaciones por minuto, y durante la intro la
voz calla mientras lleva el acorde, mientras el instrumento toca un re y un la ligados, y luego sol y la.

Dos consecuencias prácticas. **Editar los acordes es seguro** aunque las notas parezcan opacas — son solo
las partes entre comillas, y todo lo demás se puede dejar como está. Y **si editas el plan, el render
usa lo que editaste**, así que arreglar uno suele ser más rápido que volver a tirar hasta que salga uno bueno.

### Escucharlo {#hearing-it}

La pestaña **Notación** tiene un reproductor encima de los pentagramas. Pulsa **Reproducir** para oír el plan tal como lo tiene el
cuadro, con ediciones y todo, para juzgar de oído una melodía de la que dudas antes de gastar un render en
ella. Las notas que toca se resaltan sobre la marcha, y su control de tempo cambia solo la vista previa,
no la partitura. Reproducirlo detiene lo que tuviera la barra del reproductor, porque dos cosas a la vez no le
sirven a nadie, y cerrar la ventana — o pasar a Cifrado o Letra — también lo detiene, para que nada quede
sonando sin un control a mano.

**Instrumentos** toca cada voz con un instrumento que nombra el estilo, en lugar de un piano todo el rato:

- Un estilo que dice *electric guitar, drums* se oye con una guitarra, sus acordes tocados por otra, y un bajo debajo. Una línea cantada se sustituye por una voz, y la melodía de una instrumental no.
- Un estilo que nombra batería recibe también una parte de batería, escrita sobre el compás de la partitura — un backbeat para el rock, el cuatro por cuatro para la música de baile, un ride para el jazz, algo más escaso para una balada — y suena de principio a fin, ya que la partitura no tiene secciones en las que pueda callar.
- La línea junto al reproductor dice qué eligió, y desmarcarlo vuelve al piano que oirías de otro modo.

Es una lectura del estilo, no del renderizado: YuE2 decide la interpretación real y añade partes que la partitura nunca tuvo, así que tómalo como el plan tocado con los colores adecuados y no como lo que sonará la toma.

**Descargar MIDI** guarda la partitura para un DAW:

- Cada parte es una pista propia, en su propio canal, con el instrumento que usó la vista previa en ese canal: la línea vocal, la línea instrumental y, salvo que desmarques **Acordes**, los cifrados como una parte de acordes con su bajo al lado (el único lugar donde la armonía se escribe como notas), y batería en el canal 10 cuando el estilo la pide.
- Los instrumentos son números de programa General MIDI, así que tu DAW los toca con sus propios sonidos, y el tempo y el compás están en el archivo.
- Un plan que cambia de compás a mitad se escribe en el compás con el que empieza — solo ese queda registrado — mientras las notas conservan sus duraciones.

Hacer clic en una nota del pentagrama pone el cursor en el ABC que la escribió.

**Fuera de registro.** Una partitura con una nota por encima o por debajo de lo que pueden tocar estos instrumentos se toca desplazada por octavas enteras hasta que cabe, y la línea junto al reproductor dice cuánto; el pentagrama, el archivo MIDI y la propia partitura no cambian. Los instrumentos no tienen todos el mismo tamaño — un bajo llega mucho más abajo que un piano —, por eso está la línea cuando se desplaza una partitura. Una partitura sin notas no tiene nada que tocar y lo dice.

**Los sonidos.** El reproductor necesita sus muestras de notas, que no forman parte de la app: cada instrumento ocupa unos 7 MB, se descarga de su origen la primera vez que una vista previa lo usa y se guarda en la biblioteca, así que después funciona sin conexión. **Reproducir** descarga lo que necesita la partitura actual y luego empieza, y **Obtener los sonidos** descarga lo mismo sin reproducir, para quien prefiera tenerlo listo antes.

### El piano roll {#the-piano-roll}

Haz clic en **Piano roll**, en la parte superior del editor, para ver y dar forma a la melodía en una cuadrícula de altura y tiempo en lugar de editar letras ABC. **Hecho** lo cierra.

La partitura se muestra en capas: **Voz** (la melodía cantada, azul cielo), **Instr.** (el instrumento, ámbar), **Armonía** (verde) y **Acordes** (tenues, detrás de la melodía). **Capa**, arriba a la izquierda, elige en qué trabajas. En **Todos** puedes seleccionar y editar todo, y una nota nueva va a la capa de la última nota en la que hiciste clic. En cualquier otra, solo se puede seleccionar esa capa, las notas nuevas van a ella y el resto se ve atenuado. El ojo junto a una capa la oculta y el altavoz la silencia. Elegir una capa no cambia ninguna nota: **Mover a…** pone las notas seleccionadas en otra.

El carril **Vocal** es una sola línea cantada: un render canta su melodía, así que las notas apiladas ahí (una armonía escrita sobre la melodía) no se cantan, y el rollo lo indica junto a la tonalidad y el tempo. Una nota apilada no recibe palabra propia y las palabras siguientes se quedan en su sitio. Para armonías, pídelas en el estilo (por ejemplo «vocal harmonies» o «backing vocals»).

El carril **Harmony** (verde) guarda la armonía que escribes tú, solo en las palabras que elijas: hasta tres notas apiladas sobre la melodía. Se guarda en la partitura pero nunca se envía a YuE2: cuando la toma está renderizada, la canta la propia voz de la toma, una copia de la voz principal reafinada a cada nota escrita (consulta [Armonía vocal](#vocal-harmony)). Una nota escrita solo suena mientras canta la voz principal, con su ritmo y sus palabras. **Mover a Armonía**, junto al aviso de notas apiladas, deja la melodía en el carril Vocal y mueve las notas apiladas sobre ella al carril Harmony.

#### Editar notas {#editing-notes}

- **Añadir una nota:** Haz clic en un lugar vacío de la cuadrícula. La nota suena al momento y dura lo mismo que la última que alargaste o acortaste, o si no un paso de **Ajuste**.
- **Seleccionar notas:** Haz clic en una nota, o mantén <kbd>Shift</kbd> o <kbd>Ctrl</kbd>/<kbd>Cmd</kbd> y haz clic en varias. Arrastra un recuadro sobre un espacio vacío para seleccionar un pasaje. <kbd>Ctrl</kbd>+<kbd>A</kbd> (<kbd>Cmd</kbd>+<kbd>A</kbd> en macOS) o **Seleccionar todo** selecciona todo lo de la capa en la que trabajas, o toda la partitura en **Todos**. <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>A</kbd>, <kbd>Alt</kbd>+<kbd>A</kbd> o **Desde el cursor ▶** selecciona desde el cabezal hasta el final.
- **Mover notas:** Arrastra una nota seleccionada hacia los lados para cambiar cuándo suena, o arriba y abajo para cambiar su altura. Todo lo seleccionado se mueve con ella, incluida la letra. <kbd>Shift</kbd>+<kbd>↑</kbd>/<kbd>↓</kbd> mueve las notas seleccionadas un semitono, y <kbd>Ctrl</kbd>+<kbd>↑</kbd>/<kbd>↓</kbd> (<kbd>Cmd</kbd> en macOS) una octava.
- **Cambiar la duración:** Arrastra el borde derecho de una nota. Si hay varias seleccionadas, todas se alargan o se acortan lo mismo. **Ajuste** (nota de 1/32, 1/16, 1/8 o 1/4) es el paso con el que las notas se mueven y se estiran.
- **Eliminar notas:** Haz clic derecho o doble clic en una nota. Para eliminar varias, selecciónalas y pulsa <kbd>Delete</kbd> o <kbd>Backspace</kbd>. Si en **Todos** eliminas el final de una canción, también se van los acordes y los nombres de sección de los compases que quedan vacíos.
- **Copiar, cortar, pegar y repetir:** Selecciona unas notas, que se vuelven blancas, y pulsa <kbd>Ctrl</kbd>+<kbd>C</kbd> (<kbd>Cmd</kbd>+<kbd>C</kbd>) o **Copiar**. <kbd>Ctrl</kbd>+<kbd>X</kbd> las corta. <kbd>Ctrl</kbd>+<kbd>V</kbd> o **Pegar** las pone desde el compás en el que está el cabezal, sobre lo que hubiera, y <kbd>Ctrl</kbd>+<kbd>D</kbd> las repite justo después. Su letra va con ellas, y en **Todos** también sus acordes. Una sección entera conserva su nombre donde la pegas. Si la pegas al final de la canción, sus palabras se añaden también al final de la letra.
- **Deshacer y rehacer:** cada edición, movimiento, cambio de tamaño, adición y borrado de una nota queda en el historial. Pulsa <kbd>Ctrl</kbd>+<kbd>Z</kbd> (<kbd>Cmd</kbd>+<kbd>Z</kbd>) para deshacer, y <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd> o <kbd>Ctrl</kbd>+<kbd>Y</kbd> para rehacer.
- **Escuchar teclas:** haz clic en una tecla del teclado de piano de la izquierda para oír su altura.
- **Maximizar:** haz clic en **Maximizar** en la barra superior para extender el piano roll a todo el ancho de la ventana del navegador.

#### Línea de tiempo, secciones y acordes {#timeline-sections-and-chords}

Arriba están los números de compás con las secciones, y debajo los acordes. Haz clic o arrastra en cualquiera de las dos filas para mover el cabezal.
- **Nombrar una sección:** Haz clic derecho o doble clic en la fila de los números de compás, escribe su nombre (`intro`, `verse`, `chorus`, etc.) y pulsa <kbd>Enter</kbd>.
- **Añadir o cambiar un acorde:** Haz clic derecho o doble clic en la fila de los acordes y escribe su nombre, por ejemplo `Am7` o `G/B`. <kbd>Enter</kbd> lo guarda, <kbd>Tab</kbd> pasa al acorde siguiente y <kbd>Escape</kbd> lo deja como estaba.
- **Mover un acorde:** Elige **Acordes** como capa. Cada acorde se selecciona, arrastra, copia y elimina entero.
- **Armonizar compases vacíos (Rellenar huecos):** haz clic en **Rellenar huecos** en la barra de herramientas para rellenar los compases vacíos del acompañamiento instrumental con notas generadas a partir de la progresión de acordes.
- **Quitar compases vacíos (Compactar huecos):** haz clic en **Compactar huecos** para quitar los compases vacíos y en silencio en ambas voces, desplazando a la izquierda las notas y acordes siguientes para eliminar huecos no deseados en el arreglo.

#### Tocar una melodía {#playing-a-tune-in}

- **Un piano en el teclado del ordenador:** Pulsa **Teclado**. La fila central de letras toca las teclas blancas, la de encima las negras, y <kbd>Z</kbd> y <kbd>X</kbd> bajan y suben una octava. Las letras se muestran en el piano de la izquierda. Pulsa **Teclado** otra vez para recuperar los atajos.
- **Un teclado MIDI:** Conéctalo, pulsa **MIDI** y permítelo si el navegador lo pregunta. Toca y graba igual que las letras, con su pedal de sustain, y se encuentra solo la próxima vez. El botón aparece en Chrome, Edge y Firefox, en el PC en el que funciona Yeufonic.
- **Grabar:** Pulsa el botón de grabación junto a **Reproducir**. Tras un compás de clics, lo que tocas se escribe desde el cabezal, en el paso de **Ajuste** más cercano. El botón nombra la capa a la que va: **● Grabar Voz** para la melodía cantada, **● Grabar Instr.** para un instrumento. Ocupa el lugar de lo que esa capa tenía ahí, y un solo Deshacer lo quita.
- **Lo que la toma hace con ello:** El canto sigue la melodía de **Voz**. Lo que hay en **Instr.** es una guía: YuE2 elige el instrumento y lo toca a su manera, y una línea sencilla se oye con más claridad que muchas notas a la vez. **Armonía** la canta la propia voz de la toma, así que solo se oye mientras hay canto.

#### Empezar con tu propia melodía {#starting-from-your-own-tune}

Abre el piano roll en una canción o un instrumental nuevos que aún no tengan partitura, y dibuja o graba una melodía. Pulsa **Hecho** y luego **Renderizar esta partitura**: la toma conserva tu melodía, y una canción canta tu letra con ella. En una canción, deja uno o dos compases antes del canto, porque YuE2 suele tararear o saltarse las primeras palabras cuando se canta desde el primer tiempo.

#### Dejar que YuE2 escriba el resto {#letting-yue2-write-the-rest}

**Continuar** conserva todo lo que hay antes del compás del cabezal, nota por nota, y hace que YuE2 escriba el resto de la partitura, hasta el final de tu letra o de la estructura de un instrumental. Haz clic arriba para elegir el compás. Púlsalo otra vez para tener otra versión, o deshaz para volver atrás. Oyes el resultado cuando renderizas la partitura.

- **Para terminar una melodía empezada:** escribe antes toda la letra, con sus etiquetas de sección, para que YuE2 sepa lo que falta.
- **Para alargar una canción terminada:** añade las secciones nuevas a la letra, elimina el final instrumental si lo tiene y pulsa **Continuar**.
- **Escucha la parte nueva:** sus palabras no siempre salen claras. En ese caso, prueba otra versión.

#### Letra y seguimiento karaoke {#lyrics-and-karaoke-tracking}

En la parte inferior del piano roll, una pista de letra propia alinea cada sílaba con la melodía vocal:
- **Control unificado Emparejar letra:** El botón dividido **Emparejar letra** selecciona automáticamente la mejor fuente para la partitura actual: **Ajustar a la grabación** para una versión cuya grabación ya tiene palabras detectadas, **Ajustar a la toma** para una toma renderizada a partir de un prompt, o **Ajustar a la melodía** cuando no hay referencia de audio. Haz clic en la flecha **▾** junto al botón para elegir manualmente **Ajustar a la grabación**, **Ajustar a la toma** o **Ajustar a la melodía** en cualquier momento.
- **Alternar y restaurar:** Una vez aplicado, el botón se resalta y cambia a **Ajustado a la grabación**, **Ajustado a la toma** o **Ajustado a la melodía**. Al hacer clic de nuevo (o elegir **Restaurar original** en el menú **▾**), la letra vuelve a su estado anterior.
- **Ajustar a la grabación:** Coloca cada palabra en la nota en que la canta la grabación usando los tiempos detectados y la cuadrícula de pulsos (incluidos cambios de compás, intros vacías e interludios largos). Las palabras perdidas se sitúan entre anclajes cercanos y las no cantadas se omiten para no desplazar el resto.
- **Ajustar a la toma:** Coloca cada palabra en la nota que canta realmente la toma renderizada, usando los pulsos de la toma y anclajes por tramos tras interludios largos. La primera vez separa la voz y la escucha, lo que puede tardar unos minutos; después es rápido. Los tramos improvisados u omitidos se dejan en blanco en lugar de esparcir palabras sueltas. Requiere una toma con audio en un idioma que Whisper entienda.
- **Ajustar a la melodía:** Alineación melódica sensible a las frases que distribuye la letra sin usar tiempos de audio, respetando silencios y dividiendo limpiamente palabras polisílabas.
- **Coros y ecos entre paréntesis:** Las frases entre paréntesis cantadas sobre notas vocales transcritas se muestran entre paréntesis en el piano roll para poder verlas y editarlas; las líneas habladas sobre silencios se omiten.
- **Editar sílabas:** Haz clic en una palabra de la tira (o selecciona una nota cantada y pulsa <kbd>L</kbd>) y escribe. <kbd>Tab</kbd> pasa a la nota siguiente. Varias palabras, o sílabas con guiones (`Hel- lo world`), llenan también las notas siguientes.
- **Resaltado al pasar el ratón:** pasar el ratón por una etiqueta de letra resalta la nota correspondiente en la cuadrícula, y pasarlo por una nota vocal resalta su etiqueta debajo.
- **Bola de karaoke:** durante la reproducción, una bola animada salta por cada nota mientras se canta, y la sílaba activa y la nota de la cuadrícula se iluminan en tiempo real.
- **Las palabras tal como se cantan:** Mientras reproduces **Con la toma**, la tira muestra cada palabra cuando se oye en la toma, con la que se canta iluminada. La primera vez se escucha la toma, como en **Ajustar a la toma**. Al detener, vuelven las palabras de las notas.

#### Reproducción y acompañamiento armónico {#playback-and-harmony-accompaniment}

Pulsa <kbd>Space</kbd> o haz clic en **▶ Reproducir** para empezar a reproducir desde el cursor. La línea de reproducción barre la cuadrícula, actualizando el compás, el tiempo y el contador de tiempo transcurrido.

- **Clic audible (metrónomo):** la reproducción incluye por defecto un clic audible, con un golpe de woodblock acentuado en el primer tiempo de cada compás y clics más suaves en los demás. Pulsa <kbd>C</kbd> o <kbd>M</kbd> (o haz clic en **Clic** en la barra de transporte) para activar o desactivar el metrónomo en cualquier momento.
- **Acompañamiento armónico de acordes:** la reproducción sintetiza cálidos colchones de acordes polifónicos directamente a partir de la progresión de acordes de la partitura. Incluso cuando las pistas vocal o instrumental callan, el espacio armónico sigue siendo musical y cálido en lugar de caer en un silencio muerto. Pulsa <kbd>H</kbd> (o haz clic en **Acordes** en la barra de transporte) para activar o desactivar el acompañamiento de acordes.
- **Avanzar por compases:** pulsa <kbd>Flecha izquierda</kbd> y <kbd>Flecha derecha</kbd> para retroceder y avanzar compás a compás, o <kbd>Home</kbd> para volver directamente al principio.
- **Reproducir con:** el desplegable junto a **Chords** reproduce audio junto con el piano roll desde el cursor. **Con la toma** reproduce la propia toma; **Con la grabación** reproduce la grabación de la que salió un cover o instrumental, siguiendo sus propios pulsos para que un tempo tocado a mano no se desfase. Útil con una canción que no conoces.
- **Separar I/D:** Junto al desplegable **Reproducir con**, alterna el estéreo separado al reproducir **Con la toma** o **Con la grabación**. Al activarlo, las notas MIDI, el clic y los acordes del piano roll se envían al canal izquierdo y el audio de la toma o la grabación al canal derecho, lo que facilita comprobar de oído cómo encajan partitura y letra. Puede alternarse en directo durante la reproducción.
- **Sonido del roll:** el menú de arriba elige el instrumento con el que suena el piano roll. La primera vez se obtienen sus sonidos (menos de 10 MB) y se guardan.

#### Atajos de teclado {#keyboard-shortcuts}

| Tecla | Acción |
|---|---|
| <kbd>Space</kbd> | Reproducir / pausar |
| <kbd>Flecha izquierda</kbd> | Retroceder un compás |
| <kbd>Flecha derecha</kbd> | Avanzar un compás |
| <kbd>Home</kbd> | Volver al principio (compás 1) |
| <kbd>C</kbd> o <kbd>M</kbd> | Activar / desactivar el clic audible (metrónomo) |
| <kbd>H</kbd> | Activar / desactivar el acompañamiento de acordes |
| <kbd>Delete</kbd> / <kbd>Backspace</kbd> | Borrar las notas seleccionadas |
| Clic derecho | Eliminar la nota que está bajo el puntero |
| <kbd>Shift</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | Subir o bajar un semitono las notas seleccionadas |
| <kbd>Ctrl</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | Subir o bajar una octava las notas seleccionadas |
| <kbd>Ctrl</kbd>+<kbd>C</kbd> / <kbd>Ctrl</kbd>+<kbd>X</kbd> / <kbd>Ctrl</kbd>+<kbd>V</kbd> | Copiar, cortar o pegar las notas seleccionadas |
| <kbd>Ctrl</kbd>+<kbd>D</kbd> | Repetir las notas seleccionadas justo después |
| <kbd>Ctrl</kbd>+<kbd>Z</kbd> / <kbd>Cmd</kbd>+<kbd>Z</kbd> | Deshacer la última edición |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd> / <kbd>Ctrl</kbd>+<kbd>Y</kbd> | Rehacer |
| <kbd>Ctrl</kbd>+<kbd>A</kbd> / <kbd>Cmd</kbd>+<kbd>A</kbd> | Seleccionar todo lo de la capa |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>A</kbd> / <kbd>Alt</kbd>+<kbd>A</kbd> | Seleccionar todo lo de la capa desde el cabezal |
| <kbd>+</kbd> o <kbd>=</kbd> | Ampliar la escala horizontal |
| <kbd>-</kbd> o <kbd>_</kbd> | Reducir la escala horizontal |
| <kbd>0</kbd> | Desplazarse a las notas (ajustar vista) |
| <kbd>L</kbd> | Editar la letra de la nota vocal seleccionada |
| <kbd>Escape</kbd> | Quitar la selección, o cerrar la ventana de la partitura |

### Armonía {#harmony}

A su aire, YuE2 tiende a escribir un bucle de cuatro acordes y quedarse ahí. El deslizador **Armonía** lo aleja
de los acordes que acaba de usar, sin romper la estructura de la canción.

| Nivel | Lo que obtienes |
|---|---|
| Familiar | Los acordes de YuE2. A menudo un solo bucle para toda la canción |
| Variada | Evita repetir los mismos acordes. Se queda en la tonalidad |
| Colorida | Estrofa y estribillo reciben progresiones distintas, con acordes más ricos. Una sección no puede empezar como la anterior |
| Aventurera | Mantiene la armonía en movimiento y toma acordes prestados de fuera de la tonalidad |
| Fuera de tono | Atrevida, y se aleja más de la tonalidad |

**Escribir un plan nuevo** usa la posición actual del deslizador, así que puedes volver a tirar con la misma letra y acordes más
atrevidos y comparar.

Esto se midió en lugar de suponerse — una sola letra, dos estilos, tres semillas cada uno:

| | Familiar | Variada | Colorida | Aventurera | Fuera de tono |
|---|---|---|---|---|---|
| Acordes distintos en una canción | 4.7 | 6.3 | 8.7 | 9.0 | 10.3 |
| Compases con un acorde de fuera de la tonalidad | 0% | 0% | 0% | 13% | 24% |
| Patrones de cuatro compases que no se repiten | 29% | 38% | 50% | 63% | 64% |

Cada plan, en cada nivel, mantuvo sus secciones y acordes válidos. Pedir una armonía atrevida en el
texto del estilo en su lugar — «jazz harmony», «borrowed chords» — no tuvo ningún efecto medible.

### Variedad del plan {#plan-variety}

En *Avanzado*, **Variedad del plan** fija con cuánta libertad escribe el planificador. Donde la Armonía actúa sobre los
acordes, esto actúa sobre todo: melodía, estructura y duración.

- **Tranquila:** la más estable. Pocos acordes, y una melodía que no se aleja.
- **Normal:** la de por defecto.
- **Animada:** algunos acordes y giros más.
- **Audaz:** una armonía más rica, unas tres veces el vocabulario de acordes normal, mientras la melodía sigue siendo
  reconociblemente del mismo tipo.
- **Peculiar:** inquieta. Los acordes no paran de cambiar, y la melodía salta entre registros de una
  sección a la siguiente. Para canciones raras y estrafalarias.
- **Salvaje:** la más inquieta de todas, y puede cambiar de tonalidad a mitad.

### Una canción sin partitura {#a-song-with-no-score}

**Sin partitura**, la tercera opción de **Modo**, canta la letra sin ningún plan: YuE2 escribe la melodía y
los acordes mientras canta, como hacía el YuE original, y la canción se renderiza enseguida con **Cantar sin partitura**.
A menudo suena bastante distinta de una canción planificada.

Lo que orienta un plan no tiene aquí sobre qué actuar, así que **Armonía**, **Variedad del plan**, **Conservar esta melodía** y **Seguir esta estructura exactamente**
se atenúan mientras está elegida, y no hay partitura que leer ni editar. YuE2 decide
la duración, hasta el límite. Fijar tonalidad y Fijar tempo solo le llegan como palabras en el estilo. Cantar de nuevo,
Variaciones, Probar más y la nueva letra funcionan todos, cada uno cantado otra vez sin partitura. **Escribir un plan nuevo** da a la toma una
partitura, y Modo vuelve a *completo*. Es solo para canciones a partir de un prompt: una versión es la partitura de su grabación, y un
instrumental necesita una para mantener fuera su voz. Ambos motores pueden hacerlo.

---

## Renderizar {#rendering}

### Interpretación {#interpretation}

La partitura fija las notas. La **interpretación** fija cómo se tocan.

| Interpretación | Lo que oyes |
|---|---|
| Estándar | La lectura habitual de YuE2 |
| Ajustada | más controlada y pulida |
| Suelta | más áspera y espontánea |
| Asentada | libre de repetir una figura y quedarse en un groove |
| Inquieta | mantiene las partes en movimiento, evita repetirse |
| Amplia | busca sonidos menos obvios |

### Variaciones {#variations}

El botón de destello de una tarjeta renderiza **la misma partitura y la misma semilla** en las otras
interpretaciones. Como solo cambia la interpretación, lo que oyes entre ellas es la
interpretación — no otra tirada de dados. Cada una es una toma propia, titulada
*Night drive · Loose* y guardada dentro de la toma de la que salió (consulta **Tomas dentro de una toma**,
en La biblioteca). La ventana tiene su propio límite de duración, que parte del del editor y solo se aplica
a estas tomas. Si la toma tiene valores de la etapa musical puestos en Avanzado → Muestreo, una casilla los mantiene en cada variación, por encima de los de cada interpretación; sin marcarla, cada una suena solo con su interpretación.

### Probar más {#try-more}

El botón del dado de una tarjeta renderiza **la misma partitura y la misma letra otra vez como varias tomas nuevas**, para
escucharlas juntas. Variaciones solo cambia la interpretación y conserva la semilla; esto cambia la
tirada:

- **Semillas nuevas:** una semilla nueva para cada una, todo lo demás igual.
- **Intensidades del Planificador:** para una toma con un LoRA de estilo que tiene mitad de planificador, la misma semilla con
  otras fuerzas de Planificador (se excluye la suya). El planificador cambia la interpretación en sí, no solo
  la voz, así que funciona como otra semilla.

Las tomas nuevas se titulan *Night drive · try 1* o *Night drive · planner 0.60* y se guardan dentro de
la toma de la que salieron, cuyo panel se abre para mostrarlas a medida que terminan. Para oírlas unas contra
otras, pulsa **Seleccionar todo** mientras el panel está abierto y luego **Comparar**. La ventana tiene su
propio límite de duración, que parte del de la toma.

### La semilla, y reproducir una toma {#seed-and-reproducing-a-take}

Cada toma registra su semilla y cada ajuste que le dio forma. La tarjeta los nombra, hacer clic en una tarjeta
los muestra en el panel de la toma, y abrirla en el editor lo vuelve a cargar todo. **Otra vez** abre el
editor con exactamente eso, semilla incluida, para reproducir una toma que te gustó, y ajustar un ajuste cada vez una toma que casi
te gustó.

En los menús del editor, pasar el ratón por una interpretación muestra lo que hace.

Marca **conservar esta semilla** para mantener la misma semilla entre renders; sin marcar, cada render tira una
nueva. Cuando la has marcado o desmarcado, se queda así en todas las tomas que abras o empieces.

Un render usa lo que muestra el editor: su estilo, el LoRA de estilo y sus fuerzas, el límite de duración, el modo,
la interpretación y la semilla, incluso al volver a renderizar la propia partitura de una toma.

### Misma melodía, nueva letra {#same-tune-new-words}

El planificador lee toda la letra antes de escribir una nota, así que la misma semilla da el mismo plan solo
con la misma letra. Cambia una línea y el siguiente plan es una melodía nueva: otra melodía, a menudo otra
tonalidad y otro tempo, y la voz cambia con ellos.

Para conservar una melodía que te gusta:

1. Abre la toma y cambia su letra. **Conservar esta melodía** aparece marcada bajo la letra, y el botón principal pasa a ser **Cantar con la letra nueva**.
2. Cambia antes todo lo demás que quieras: el estilo, el LoRA y sus intensidades, el límite de duración, la interpretación. Deja marcada la semilla para que la voz se parezca lo más posible.
3. Pulsa **Cantar con la letra nueva**. La partitura de la toma se canta con la letra nueva, como una toma nueva junto a la original, que se queda como está.

Desmarca **Conservar esta melodía** para escribir en su lugar un plan nuevo, y una melodía nueva, para la letra.

Una letra nueva que mantiene el número de sílabas de los versos anteriores encaja mejor con la melodía. Cuando no encaja, **Conservar esta melodía** se desmarca sola con una línea que explica por qué, y se escribe un plan nuevo para la letra. Márcala de nuevo para cantar la melodía de todos modos. La letra no encaja cuando hay:

- **Más secciones, o muchas más sílabas que notas tiene la melodía:** versos largos sobre una melodía hecha para cortos salen repetidos o recortados.
- **Muchas menos sílabas:** versos cortos sobre una melodía hecha para largos dejan notas sobrantes, que quien canta llena con palabras propias.

### Armonía vocal {#vocal-harmony}

YuE2 canta una sola línea. **Armonía vocal**, en la página Partitura del editor de una canción o versión terminada,
añade voces de armonía a las secciones que elijas, cantadas por la propia voz de la toma:

1. Elige voces para una sección: **Tercera arriba**, **Tercera abajo**, **Sexta abajo**, **Quinta arriba**,
   **Octava abajo** o **Doblaje** (la misma línea cantada otra vez, como una voz doblada: la propia voz principal, un poco más tarde y oscilando en tiempo y afinación como una copia en cinta, para que se oiga como una segunda voz en lugar de fundirse con la principal). Hasta tres por sección (o las que permita **Voces de armonía por sección** en Ajustes, de una a seis); una tercera arriba y una
   sexta abajo en los estribillos es un buen comienzo.
2. Cada voz elegida tiene un **Nivel** frente a la voz principal y un **Panorama**, su lugar de izquierda a derecha.
   Valen en cada sección donde canta esa voz; haz doble clic en un control para devolverlo a su valor. Si sueltas uno
   mientras suena una audición, sigue con la nueva mezcla.
3. **Voz principal**, sobre las voces, es la voz de la propia toma en la toma nueva. Su **Nivel** la baja (hasta
   −6 dB) o la sube (hasta +3 dB), y sus armonías con ella, para una toma cuya voz queda demasiado adelante; su
   **Panorama** la mueve del centro.
4. Una sección con **Doblaje** tiene una **Apertura**: cuánto se separan ahí la voz principal y el doblaje. Al 0 % el
   doblaje está con la voz principal; al subirla, la principal se va a la izquierda y el doblaje a la derecha, hasta
   totalmente a la izquierda y a la derecha al 100 %, como en muchos discos de los sesenta. Se abren desde donde el
   **Panorama** de la voz principal la ponga, así que el doblaje no tiene Panorama propio.
5. En una toma con audio, **Escuchar** reproduce una sección con su armonía tal como la tendrá la toma nueva (la
   primera vez espera a que se separe la voz), o sin armonía cuando no hay voces elegidas para que puedas compararla con la
   original (activar o desactivar voces mientras escuchas cambia en directo en la misma posición). **Crear toma con nuevas armonías** crea la toma nueva, una toma propia en el
   mismo espacio, y esta queda como está. **Renderizar esta partitura**, **Cantar con la letra nueva** y **Escribir un plan nuevo**
   también llevan las armonías de sección elegidas a la toma nueva (las selecciones palabra por palabra se reinician para la nueva sincronización; usa
   **Quitar todo** para dejarlas fuera). Como con **Renderizar esta partitura**, el editor se cierra y la toma nueva queda elegida en la biblioteca mientras se crea; edítala para cambiar sus armonías otra vez. Una sección con armonía queda marcada; su **Vaciar** le quita la armonía,
   y **Quitar todo** se la quita a todas las secciones.

**Elegir las palabras.** En una toma con audio, una voz puede cantar solo algunas palabras de una sección:

1. Pulsa el botón **Letra** de una sección (antes de elegir voces, para preseleccionar qué palabras cantarán las armonías que
   apliques, o después de elegir voces para ajustar cada voz por separado). La primera vez se escucha la toma (después de
   separar su voz) para encontrar dónde se canta cada palabra, y el recuadro lo indica mientras espera.
2. La letra de la sección aparece en sus líneas, con una fila por cada una de sus voces, del color de esa voz. Una
   palabra encendida es una que la voz canta.
3. Pulsa una palabra para activarla o desactivarla en esa voz, o arrastra por una fila para hacer lo mismo con cada
   palabra por la que pases. **Todos** y **Ninguno** ajustan la fila entera.
4. **Escuchar** reproduce la sección con las palabras elegidas, y **Crear toma con nuevas armonías** crea la toma con
   ellas.

Hasta que cambies una fila, su voz canta la sección entera, y una fila sin palabras encendidas deja la voz en silencio
ahí. Así una voz puede llevar todo un estribillo mientras otra entra solo en los finales de verso. Las palabras siguen el
canto y no la partitura, y siempre aparecen como las escribe tu letra; si cambias la letra, se vuelven a emparejar.
Una sección donde no se canta nada dice *Aquí no se canta* en lugar de las voces, y una sin letra no tiene botón
**Letra**.

**Una toma aún por renderizar** recibe su armonía al renderizarse, en la misma toma: una canción o versión nueva, o
una toma con su plan escrito. Elige las voces antes de pulsar el botón principal. Con una partitura en el editor (la
de una versión o un plan escrito) eliges por sección de la partitura; con el plan aún por escribir, por sección de la
letra, a partir de sus encabezados ([verse], [chorus], etc.), y una armonía en *Chorus 2* va en el segundo estribillo
que escriba el plan. Si el plan no tiene esa sección, o no se pudo añadir la armonía, lo dice la tarjeta de la toma.
Sin partitura, la armonía va en toda la canción.

**Notas escritas en el piano roll.** Una sección cuyo [carril Harmony](#the-piano-roll) tiene notas muestra *Notas escritas en el piano roll* en lugar de las voces: allí se cantan las notas escritas en su lugar, con el nivel y el paneo de **Notas escritas**. En una toma con audio, escríbelas en el piano roll, escucha una sección con **Audición**, y **Crear toma con nuevas armonías** crea la toma nueva, que las conserva en su partitura; si la partitura tiene también otros cambios, se cantan cuando se renderice. Una toma aún por renderizar las canta al renderizarse, sin voces que elegir.

**Quién la canta.** En una toma cantada con una voz grabada, marcar **Cantar la armonía con la propia voz de YuE2** hace
que YuE2 cante la armonía, desde su render anterior a la voz grabada, para otro cantante detrás de la voz principal. No
hay nada más que elegir sobre la voz de la armonía: depende de su altura.

La armonía parte de la voz de la toma: en una toma cantada con una voz grabada, la voz que cantó esa voz, tal como
está en la mezcla; en cualquier otra, la voz separada de la canción. Una copia se reafina nota a nota a la armonía,
con los intervalos en la tonalidad de la canción. Solo las frases cantadas de las secciones elegidas reciben armonía,
algo separada de la voz principal para que suene como un segundo cantante con la misma voz. Una armonía sigue el ritmo
y la letra de la voz principal: no puede cantar otra línea. En una toma que terminó bastante antes que su partitura,
las últimas secciones pueden no coincidir con el audio. Una toma con armonía se abre con las opciones con que se hizo,
y otra armonía hecha a partir de ella vuelve a empezar desde la toma sin armonía. Donde no se puede seguir la línea
cantada (una parte con varias voces, o una toma áspera), la armonía se deja fuera ahí en lugar de reafinarse a una
nota equivocada, y la tarjeta de la toma dice dónde. Con una voz grabada, una armonía solo es tan limpia como el canto
de esa voz: una voz entrenada con grabaciones claras da una armonía limpia, y cualquier aspereza pasa a la armonía,
donde un nivel más bajo oculta la mayor parte.

**Stems de armonía.** En una toma con una armonía hecha aquí, la ventana **Extraer stems** tiene **armonías**,
marcada: cada voz de armonía pasa a ser un stem propio (*harmony-third-above* y demás, y *harmony-lane-1* para una
línea del carril Harmony), de toda la duración de la canción y en silencio donde no canta, con su nivel y paneo, en
seco: sin reverberación, para tus propios efectos. El stem de voz es entonces solo la voz principal, separada de la
toma antes de su armonía, así que los stems juntos forman la toma, listos para un DAW: en el zip y en la descarga para
DAW.

### Pulido de producción {#production-polish}

**Pulido de producción** aplica el LoRA de decodificador Realaudio de Mothersuperior. YuE2 tal cual suele sonar encajonado
en los medios; esto separa con más limpieza instrumentos y voces. Activado por defecto.

### Duración {#length}

El límite de duración es un tope firme, no un objetivo. YuE2 decide cuándo termina una canción, y suele terminar
sola; el límite detiene la que no lo hace. Empieza en 360 segundos, o en lo que diga **Límite de duración de una toma nueva**
en Configuración. Después hace sitio a la música, para que una canción larga no se corte:

- A una **canción o instrumental a partir de un prompt** se le sube el límite cuando se escribe su plan, si el plan
  es más largo: a la duración del plan con unos diez segundos de margen. Nunca se baja.
- Con una **grabación** elegida, para una versión o un instrumental, el límite sigue la partitura de la grabación,
  redondeado hacia arriba del mismo modo.
- Una **partitura que escribes, pegas o editas tú mismo** se mide igual al renderizarla, y el límite sube para que quepa.

Un límite que escribes tú se queda como lo pusiste, y la página de la partitura avisa entonces cuando un plan es más largo.

Cuando una canción no termina como debería:

- **Un plan mucho más largo que su límite** (más de un tercio por encima, y de más de ocho minutos) no se toma como canción y se vuelve a escribir.
- **Un renderizado que sigue más allá de su partitura** hasta el límite se desvanece en sus últimos segundos en lugar de cortarse, y su tarjeta dice que llegó al límite.
- **Un renderizado que termina antes de que empiece la última sección de su partitura** (más raro aún) se renderiza otra vez con una semilla nueva antes de darse por terminado. Si ese también se queda corto, la tarjeta dice que se detuvo antes de la última sección: pulsa **Renderizar** de nuevo para otro intento.

---

## Hacer una versión de una grabación {#covering-a-recording}

1. Suelta un archivo de audio, de hasta 2 GB. Se guarda una vez y se calcula su hash, así que el mismo archivo nunca se
   guarda dos veces. Un archivo de vídeo (MP4, MOV, MKV, WebM y similares) también vale: solo se conserva su sonido, como FLAC.
2. Pulsa **Transcribir**. SheetSage2 escribe la melodía y los acordes en el cuadro de la partitura. Esto se
   guarda en caché por grabación, así que hacer otra versión de la misma canción se lo salta.
3. Corrige lo que haya oído mal.
4. Añade una letra, elige un estilo, pulsa **Crear versión**.

Para versionar una grabación que ya tienes, abre la lista de grabaciones y escribe parte de su nombre: la búsqueda encuentra grabaciones y canciones de corpus por igual, e Intro elige la primera.

**Tempo**, debajo de la grabación, es la velocidad de la versión. Empieza con el de la grabación, y el que escribas solo vale para
la próxima versión: **Volver a … BPM** vuelve al de la grabación. Si la partitura dura mucho más o mucho menos que la grabación,
probablemente se leyó mal el tempo, y **Usar … BPM** lo corrige de forma permanente.

Una versión sigue la melodía y los acordes del original mientras el estilo decide todo lo demás, que es
lo que la convierte en una versión y no en una copia.

### Grabar una melodía propia {#recording-a-tune-of-your-own}

> [!NOTE]
> Lo bien que se detecta una melodía depende de la grabación, y un plan construido a su alrededor puede aun así fallar o
> divagar: escribe un plan nuevo, o vuelve a grabar la melodía.

En el modo **Versión**, **Grabar melodía** abre la grabadora. Elige qué estás grabando en **Entrada**:

- **Voz:** canta o tararea a un micrófono. **Autotune** puede ajustar la toma a una tonalidad y una escala; el
  botón de una toma alterna entre la versión afinada y la original para que oigas lo que hizo.
- **Instrumento:** toca la melodía con un instrumento, por ejemplo una guitarra conectada a una interfaz de audio.
  Tócala **nota a nota**: la línea que tocas se convierte en la melodía que se canta, y los acordes
  rasgueados no dan melodía que cantar. Elige la interfaz en **Dispositivo**, y en **Canal** el lado
  en el que está conectado tu instrumento (la entrada 1 de una interfaz suele ser **Izquierda**). Sube **Ganancia de entrada**
  para un instrumento flojo, manteniendo el medidor fuera de CLIP. No se ofrece autotune: un instrumento ya
  está afinado. Yeufonic recuerda estas opciones en este navegador.

El metrónomo, la cuenta atrás y la escucha por auriculares funcionan igual para ambos. **Usar como versión** guarda la
toma como grabación, marcada **MIC** o **INST** en la lista. Transcríbela como cualquier grabación; una
melodía grabada se transcribe solo como melodía, porque unos acordes adivinados a partir de una melodía suelta se mantendrían en
cada estribillo de una canción hecha con ella (una grabación transcrita antes de esto conserva sus acordes hasta que se
vuelva a transcribir). De diez a treinta segundos de melodía son más que suficientes.
**Extraer la letra** no se ofrece para una toma de instrumento, porque no tiene palabras que oír: usa
**Escribir letra**.

**¿Te oyes con retraso?** El navegador añade un pequeño retardo entre lo que cantas o tocas y lo que
oyes en los auriculares. Si tu interfaz de audio tiene escucha directa (sin latencia), úsala
y apaga el **Monitor** de la grabadora, para oírte directamente desde la interfaz, y una sola
vez. Usa auriculares con cable: el Bluetooth añade su propio retardo.

#### Ampliar a canción completa {#expand-to-full-song}

Una melodía grabada suele durar solo unos compases. **Desarrollar en canción completa** hace que YuE2 planifique una canción entera
con tu melodía dentro: el plan está en la tonalidad, el compás y el tempo de tu melodía, cada estribillo (o cada estrofa,
si lo eliges) contiene tu melodía, y el resto de la canción se escribe a su alrededor. Después se renderiza
como una versión de tu grabación.

- **Tomar la melodía de:** una grabación corta se usa entera. En una más larga, la melodía es su propio estribillo (o su
  estrofa), si la partitura marca sus secciones. Puedes elegir otra sección o toda la grabación.
- **Cantada por:** un hombre o una mujer. Tu melodía se mueve por octavas enteras a donde canta esa voz,
  porque la octava en que está escrita la melodía decide quién la canta. Si el estilo no nombra a ningún cantante,
  se le añade la voz.
- **Acordes:** una melodía sola suele volver del transcriptor sin acordes. Yeufonic le da entonces
  acordes a partir de sus propias notas, para que el planificador tenga una armonía que seguir. Los acordes que escribas en
  la partitura de la grabación se conservan.
- **Tu melodía** es siempre la partitura de la grabación, aunque el editor esté mostrando una toma hecha a partir
  de ella.
- **Estructura de la canción:** se usa cuando el cuadro de la letra está vacío. Con palabras en el cuadro, sus secciones son
  la estructura, y necesitan un **[Chorus]** (o un **[Verse]**) donde poner tu melodía.
  La ventana dice cuánto duraría la canción, más o menos.
- **Letra:** un tarareo se puede planificar sin letra. Una melodía tocada con un instrumento necesita letra para
  cantarse, así que escríbela primero: **Escribir letra** la redacta por ti.
  Si en el cuadro solo está la letra de tu melodía, sigues eligiendo la estructura, y **Escribir el resto** prepara un borrador para las
  demás secciones, para que lo leas y lo cambies.
- **Estilo y ajustes:** el estilo empieza siendo el del editor, y el que elijas aquí es solo para esta canción. Todo lo demás
  sigue los ajustes de la página Versión, como un LoRA de estilo, una voz grabada o Avanzado+.

### Archivos MIDI y versiones {#midi-files-and-covers}

> [!NOTE]
> Los archivos MIDI están pensados para generar tomas distintas, a menudo estrafalarias, de melodías originales.

Además de archivos de audio grabados, puedes soltar o subir archivos MIDI estándar (`.mid`, `.midi`) directamente en el modo **Versión**.

Cuando se sube un archivo MIDI:
- **Transcripción automática de la partitura:** Yeufonic analiza pistas y canales para identificar la melodía vocal principal, el acompañamiento y la progresión de acordes, los transcribe a notación ABC y los carga directamente en el piano roll. Los leads de sintetizador o las melodías vocales secuenciadas en registros más graves se transponen automáticamente a una octava natural para cantar.
- **Letra incrustada:** los eventos de letra o texto incrustados en la secuencia MIDI se extraen y se alinean con las sílabas de la melodía.
- **Dónde caen los compases:** un archivo MIDI no tiene barras de compás propias, y algunos empiezan con la primera palabra en el tiempo *anterior* al tiempo fuerte. Yeufonic lee la batería y el bajo para encontrar la barra de compás real y, cuando el archivo empieza con esa anacrusa, pone las primeras palabras en un compás corto propio para que los acordes y las marcas de compás caigan donde caen los de la canción. Un archivo sin un patrón claro de batería y bajo se deja como está.
- **Letra pegada:** las palabras que pegas se ajustan a toda la melodía de una vez, una sílaba por nota, y las notas sobrantes se mantienen en la sílaba anterior. Las líneas terminan donde la melodía hace silencio y empiezan donde empieza una frase, así que una sección más larga o más corta que los títulos de la letra ya no desplaza el resto. Si las palabras son más largas de lo que puede llevar la melodía, se dejan fuera las últimas líneas.
- **Escucha completa con SoundFonts:** el reproductor sintetiza el arreglo MIDI en audio de alta fidelidad con **FluidSynth** y SoundFonts General MIDI (`.sf2`). La salida se normaliza a pico para que grabaciones MIDI multipista flojas se escuchen con presencia y claridad sin distorsión.
- **Elegir SoundFonts:** en **Configuración** puedes elegir tu banco SoundFont `.sf2` activo preferido (como *Arachno SoundFont 1.0* o *JNS-GM 2.0*). Los archivos `.sf2` adicionales que pongas en `data/models/soundfonts/sf2/` se detectan automáticamente.
- **Retoques en el piano roll:** abre el **Piano roll** para revisar o modificar notas, elegir qué pista hace de melodía vocal principal, armonizar huecos del acompañamiento con **Rellenar huecos**, o alinear una letra recién pegada con **Emparejar letra**.

### Hacer una versión de una canción de un corpus {#covering-a-song-from-a-corpus}

El análisis de un corpus ya ha hecho lo que necesita una versión: la partitura, las palabras oídas en la canción y
su voz separada. Así que, debajo de tus grabaciones, la lista ofrece **De tus corpus**, plegada por
corpus, con la tonalidad y el tempo de cada canción, y un filtro para uno grande. Elige una canción y se convierte al instante en una
de tus grabaciones, con su partitura y su letra, y no se vuelve a ejecutar nada. Las palabras se colocan
bajo las secciones de la partitura, como las coloca **Extraer la letra**, salvo que las hayas revisado en el corpus,
en cuyo caso llegan como las dejaste. Van al cuadro de la letra, sustituyendo palabras que venían de
otra grabación; las palabras que escribiste o editaste allí solo se sustituyen si lo dices. El cuadro Estilo toma el
estilo con el que la canción se aprendió en el corpus, el mismo que su chip bajo un LoRA entrenado con él.

El archivo se enlaza en lugar de copiarse cuando el disco lo permite, así que no ocupa más espacio, y se queda
si se borra el corpus. Algunas canciones están marcadas *score: melody only* o *score: first 4 min*: su
transcripción completa falló durante el análisis, lo cual basta para el entrenamiento. Pulsa **Transcribir** para la
partitura completa con sus acordes.

**Con un LoRA.** Aquí es donde más sirven las canciones de un corpus: una canción y un LoRA hechos de la misma
obra, o de obras distintas.
1. En el modo **Versión**, abre la lista de grabaciones y elige la canción en **De tus corpus**. Su
   partitura fija la melodía y los acordes, y su letra está en el cuadro.
2. Elige un **LoRA de estilo**. El LoRA del propio corpus hace que su cantante versione su propia canción, lo más cerca del
   original. El LoRA de otro corpus la versiona en ese otro estilo y esa otra voz.
3. Ajusta las fuerzas como para cualquier versión: la grabación ya fija la melodía, así que mantén **Sonido**
   cerca de **0.50**, y súbelo para más voz y sonido del LoRA.
4. El cuadro Estilo ya contiene el estilo propio de la canción, y elegir un LoRA pone su palabra disparadora
   delante. Eso mantiene el género y el ambiente de la canción; otro chip, o las etiquetas del filtro, la llevan
   a otra parte. El tempo y la tonalidad vienen de la partitura, diga lo que diga el estilo.
5. Pulsa **Crear versión**. **Variaciones** la renderiza después en las otras interpretaciones, y
   **Cantar de nuevo** da otra voz sobre la misma partitura, como con cualquier toma.

### Versionar una de tus tomas {#covering-one-of-your-own-takes}

También puedes versionar una toma: en su ventana **Guardar**, **Usar como grabación** la convierte en una grabación, tal como suena, con su partitura y su letra, sin volver a ejecutar nada. Aparece en **De tomas** en el selector de grabaciones, para una versión o un instrumental, lista al momento. Cántala en otro estilo, con un LoRA, una voz grabada o letra nueva sobre la misma melodía. La toma y la grabación comparten un archivo, así que no ocupa más espacio, y borrar una deja la otra. Una toma cantada sin partitura no tiene una que aportar: pulsa antes **Transcribir**.

También funciona a la inversa: haz clic en **Añadir a la biblioteca** en la barra de Grabación de origen para añadir cualquier grabación subida a la biblioteca como una toma **Original** (filtrable con el chip de tipo **Original**), o haz clic en **Masterizar original** en el panel de una toma de Versión o en la cabecera del Rack de masterización para abrir la grabación original de esa versión directamente en el Rack de masterización. Las grabaciones FLAC se enlazan mediante enlace duro sin ocupar espacio adicional en disco (los demás formatos se convierten sin pérdida a FLAC), borrar la toma Original deja intacta la grabación de origen y el bus **Voz** del Rack de masterización reutiliza automáticamente los stems que ya se hayan separado en la grabación de origen. Las tomas Original conservan las partituras transcritas y las letras, por lo que funcionan en el Rack de masterización, Refinar, Stems, Jam, Listas, el Estudio de artwork y las exportaciones de Guardar.

### Pistas de karaoke (experimental) {#karaoke-backing-tracks-experimental}

Puedes crear una pista de karaoke de dos maneras:

- **En modo Versión:** activa el botón **Pista de karaoke** para renderizar un acompañamiento sin voz principal con el adaptador instrumental, manteniendo intactas la letra y las notas vocales en el piano roll y el visualizador. Elige cuánto guía la línea vocal original al acompañamiento con **Guía melódica de karaoke**:
  - **Realce de bajo y estribillo:** acompañamiento anclado en el bajo con más empuje en los estribillos y sin golpes repetitivos de la melodía principal.
  - **Bajo constante:** acompañamiento constante de bajo sin golpes de la melodía principal.
  - **Solo acordes:** acompañamiento guiado por acordes sin guía de melodía vocal.
  - **Constante:** acompañamiento uniforme y relajado de principio a fin.
  - **Natural (melodía):** traslada toda la melodía vocal a un instrumento (los riffs instrumentales existentes permanecen intactos).
- **Desde stems extraídos:** separa cualquier canción o versión terminada (consulta [Stems](#stems)) y haz clic en **Crear toma karaoke** en su fila de stems terminada. Esto promueve el stem `instruments` a una toma de karaoke independiente, conservando la letra, la partitura ABC, la portada, la normalización de sonoridad, el mapa de pulsos, la sincronización de letra en caché y la voz guía alineada a nivel de muestra de la toma original.
- **Filtro:** las pistas de karaoke aparecen bajo el filtro **Karaoke** en la biblioteca (separadas de las tomas normales de **Canción** y **Versión**), en el espacio actual y en todos los espacios.
- **Sincronización de letra con la forma de onda (`Sync to audio`):** haz clic en **Sincronizar con el audio** en la barra de herramientas del visualizador Karaoke, en la barra de **Letra** de la página **Editar** o desde el cuadro de diálogo **Guardar como Vídeo de karaoke** para alinear de forma forzada tu letra directamente con la forma de onda vocal (usando el modelo multilingüe **MMS-FA** de Meta con **uroman**, compatible con más de 1130 idiomas en GPU o CPU). En las versiones karaoke generativas cuya intro o puente difieren en duración respecto a la grabación fuente, la alineación cromática armónica por compás mantiene tanto la letra sincronizada como la **Voz guía** perfectamente ajustadas a la música. Mientras se ejecuta la sincronización, la píldora de progreso del encabezado muestra **Sincronizando letra** con el progreso en directo y un botón **Detener**; si se omitió la descarga del modelo de 1,2 GB durante la instalación, Yeufonic pregunta antes de descargarlo.
- **Vista para cantar y voz guía:** abre el visualizador a pantalla completa (`V`) y elige la escena **Karaoke** para ver la letra sincronizada sobre la pista de acompañamiento. Cuando existe una voz original (de un conjunto de stems promovido o de la grabación fuente de una versión, incluidas las versiones creadas mediante **Usar como grabación**), aparece un interruptor **Voz guía** en la barra superior derecha para reproducirla suavemente como referencia; pasa el cursor sobre el botón para abrir un fader vertical tipo mesa de mezclas (33 % por defecto, doble clic para restablecer).
- **Guardar como Vídeo de karaoke (MP4):** en cualquier toma de karaoke, abre **Guardar** y elige **Vídeo de karaoke** para exportar un MP4 con letra sincronizada incrustada (usando los tiempos alineados con la forma de onda cuando ya está sincronizada, con un aviso en un clic de **Sincronizar con el audio** si todavía no lo está), título de la canción y temporizador de cuenta atrás final opcionales, resolución 1080p o 720p y el fondo que prefieras (**Animación de fondo**, **Portada de la toma**, cualquier escena del **Visualizador** o **Ninguno** para negro puro). Cuando el Rack de masterización de la toma está activo, el vídeo exportado utiliza el audio masterizado.

### Extraer la letra {#extracting-the-lyrics}

**Extraer la letra**, junto a *Transcribir*, escribe lo que canta la grabación: separa la voz, la escucha y coloca los versos bajo las secciones de la partitura. Se hace cuando lo pides en vez de con cada transcripción, porque tarda un par de minutos donde transcribir una partitura tarda segundos.

- **Dónde se ejecuta.** La voz se separa, y sus palabras se oyen, en la GPU cuando el motor tiene Demucs y Whisper, y en la CPU si no (Configuración, **Usar la GPU para stems y letras**). La barra dice en cuál de las dos etapas está. Whisper en la GPU y en la CPU no siempre escribe las mismas palabras para la misma voz, ya que ninguno es exacto: una voz difícil, como coros sobre una voz principal, puede diferir en una quinta parte de sus palabras.
- **Repetirlo.** La voz separada se guarda, así que extraer de nuevo la misma grabación pasa directamente a la escucha, lo que ahorra la mayor parte de la espera.
- **La letra se guarda con la grabación.** Pulsa **Extraer la letra** otra vez y vuelve directamente al cuadro, y se te pregunta si quieres extraerla de nuevo, lo que vale la pena tras cambiar el método en Configuración. Elegir otra grabación recoge su letra del mismo modo, y una grabación sin letra borra la de la anterior. Las palabras que escribiste o editaste se quedan salvo que aceptes reemplazarlas.
- **Una grabación hecha a partir de una toma** ya tiene su letra exacta, así que **Extraer la letra** la pone en el cuadro.
  Después pregunta si prefieres que se escuche la grabación, lo que puede dar errores: pulsa **Conservar la letra exacta** para quedarte con ella.
- **Letras de estudio en línea (LRCLIB) y propuesta de estilo.** Cuando **Búsqueda de letras de estudio (LRCLIB)** está activada en Ajustes, Yeufonic consulta la base de datos en línea LRCLIB por artista, título y duración, verifica las palabras con Whisper e inserta los estribillos cantados que LRCLIB omitió cuando Whisper y la partitura vocal los confirman. Para mejorar la búsqueda, nombra el archivo de grabación como `Artista - Título de la canción` (por ejemplo, `The Harbour Band - Glass Orchard.flac`) o rellena sus etiquetas de artista y título. Si se encuentra la canción en LRCLIB y hay un redactor de estilo disponible (Gemma local o LLM externo), Yeufonic pregunta si quieres usar **Escribir estilo** automáticamente con el artista y el título encontrados para rellenar el cuadro de estilo.

Espera un buen borrador más que una transcripción. Comparado con la letra real de dos canciones, Whisper se equivocó en el **1,5 % de las palabras** en una y en el **25 %** en la otra, donde la voz principal y los coros se superponen en el último estribillo. Escucha toda la voz: antes se saltaba lo que su detector de voz tomaba por silencio, que en voces cantadas era casi toda la canción. Lee el borrador y corrige lo que oyó mal, sobre todo donde las voces se superponen.

**Dejar que escuche un LLM externo.** Si un [LLM externo](#external-llm) es tu proveedor, Configuración tiene una opción en *Letra de una grabación*. Ponla en **LLM externo** y la voz separada se envía al modelo para que oiga las palabras, mientras Whisper sigue calculando cuándo se canta cada verso.

- Necesita un modelo que acepte audio, como Gemini. En las mismas dos canciones Gemini obtuvo **1,5 % y 23 %**, así que los dos están cerca; prueba ambos con una canción que a Whisper se le resista.
- Cuando la respuesta del modelo parece una letra, se usan sus palabras, incluso donde difieren bastante de las de Whisper: una voz enterrada en una mezcla es donde Whisper más sufre, y el modelo no.
- Si el modelo rechaza el audio, se contiene (recortando versos, o remitiéndote a una web de letras, como puede hacer un modelo con una canción que reconoce) o devuelve casi nada, recibes la versión de Whisper.
- El mensaje al terminar dice quién oyó las palabras.
- Para esto la voz sale de tu equipo; Whisper la mantiene aquí.

**En una canción de corpus se guardan ambas versiones.** Cuando existen las dos, el panel de revisión de la canción muestra **Palabras de** con cada versión y su número de palabras, la del modelo externo en uso por defecto. Elige la otra y sus palabras van al cuadro. La primera vez que se elige una versión se redacta su letra, lo que marca sus secciones con el modelo externo; después cada versión guarda sus propias palabras, ediciones y casilla **revisada**, así que cambiar entre ellas es inmediato y no llama al modelo. En los versos propios de Whisper, cualquier palabra que repitió más de ocho veces seguidas, como un «la» sostenido que escribió cientos de veces, se recorta a ocho.

**Las líneas habladas van entre paréntesis.** Whisper transcribe lo hablado igual que lo cantado, así que una introducción hablada o una conversación de un videoclip pueden acabar en la letra de un cover. Una línea oída sin ninguna nota cantada cerca en la partitura transcrita se pone entre paréntesis, y las palabras entre paréntesis no se asignan a notas. Revísalas: borra una línea que fue hablada, o quita los paréntesis de una que se cantó.

### Extraer el estilo {#extracting-the-style}

**Extraer el estilo**, junto a **Extraer la letra**, escucha la grabación y escribe su estilo en la casilla Estilo: el tipo de música, quién canta, los instrumentos, el ambiente y el tempo. Sirve para una versión y para un instrumental hecho de una grabación.

- La escucha se hace en tu propio PC. La primera vez se obtiene un modelo pequeño (25 MB).
- Deja fuera lo que no tiene claro, y puede equivocarse, así que léelo y cambia lo que quieras. **Escribir estilo** puede convertirlo en una descripción más completa.
- Pregunta antes de reemplazar un estilo que hayas escrito.
- Para usar el estilo en una canción nueva, pulsa **Canción** en la parte superior del editor: se queda en la casilla.

---

## Instrumentales {#instrumentals}

El tercer modo escribe una pieza sin voz. En lugar de letra, toma una **estructura**:

| Estructura | Lo que recibe YuE2 | Quién decide |
|---|---|---|
| Dejar que YuE2 decida | `[instrumental]` | YuE2 elige las secciones y su duración |
| Secciones | `[intro] [verse] [chorus] …` | tú eliges las secciones, YuE2 su duración |
| Secciones con tiempo | `[intro 0:00-0:15] …` | tú eliges ambas |

Añade secciones con los chips **+**, reordénalas con las flechas, y dale una duración a cada una en modo con tiempos.
**Enviado a YuE2:** muestra exactamente lo que recibe el modelo. El plan escribe las secciones que indicas, en ese orden y ninguna otra; YuE2 decide cuánto dura cada una, así que los tiempos son una guía, y una estructura muy larga puede terminar antes, donde el planificador llega a lo máximo que puede escribir en un plan. El límite de duración es el tope firme.

Cuando un instrumental ya tiene un plan, la estructura muestra las secciones de su partitura, para moverlas, copiarlas o quitarlas. **Escribir una estructura nueva**, debajo de la lista, te devuelve la estructura editable, a partir de las secciones de la toma: cámbiala y **Escribir plan de partitura** escribe un plan nuevo en una toma nueva; la que estaba abierta queda como estaba.

### Un instrumental a partir de una grabación {#an-instrumental-from-a-recording}

**A partir de una grabación (opcional)** en la parte superior del editor toma una de tus grabaciones, como una versión. Su
transcripción es la partitura, así que no hay plan que escribir, y el render toca su melodía y sus
acordes con el LoRA instrumental.

Las secciones también vienen de la partitura: una por cada sección de la partitura, con los nombres que conoce el LoRA (un *interludio* pasa a ser un puente). Un renderizado empareja cada sección de la estructura con una de la partitura, por eso el constructor se aparta ante ellas.

**Reorganizar la canción.** Cada cambio reescribe la partitura (la ventana Partitura lo muestra):

- Arrastra una sección a otro lugar, o muévela con las flechas.
- Añade una **copia** de una sección tras ella misma.
- Quita una sección con la **✕**.
- **Restablecer**, junto al título Estructura, deshace la reorganización: aparece en cuanto se mueve, copia o quita una sección, y vuelve a poner las secciones como las abrió el editor. Una reorganización no se guarda sobre la grabación; va a la versión o el instrumental que se haga con ella.
- En una versión, la letra de una sección la acompaña al moverla, copiarla o quitarla. Una sección sin notas cantadas, como una intro, no tiene.

**Seguir la canción.** Mientras la toma suena en el editor, la sección en la que está se ilumina, y hacer doble clic en una sección salta a ella. Los tiempos salen de los compases y el tempo de la partitura, que el renderizado sigue de cerca en la primera parte de una toma y en una que se renderiza completa. Un renderizado que termina bastante antes que su partitura ha tocado menos música de la que contiene la partitura, así que la lista puede desfasarse del audio a medida que avanza la canción; una línea bajo la lista lo dice, y en cuánto.

**La letra y la duración.** Una versión muestra la misma lista bajo su letra, y su letra se asigna a las secciones en orden, así que cámbiala a tu gusto: la lista dice lo que necesita después de añadir, quitar o reordenar secciones. La lista también muestra el total frente al límite de duración, y ofrece subir el límite cuando una canción más larga quedaría cortada. Pulsa **Crear instrumental** para renderizar.

Un instrumental escrito a partir de una estructura también tiene partitura, y una vez planificado sus secciones se listan del mismo modo. El
constructor de estructura es el encargo de un plan aún no escrito, así que cede el paso a la lista. Reordena las secciones y pulsa
**Renderizar esta partitura**: las etiquetas de sección del render siguen la partitura editada. Una toma que ya tiene audio se renderiza como una
toma nueva a su lado, cambies lo que cambies, así que la original conserva la suya. **Escribir un plan nuevo** (bajo la partitura) sigue pidiendo
una melodía distinta a partir de la estructura con la que se escribió la toma.

**También funciona una canción con voz.** Su partitura tiene la melodía cantada en la parte vocal, que saldría
cantada, así que la melodía se da a un instrumento: donde no toca ningún instrumento, las notas cantadas
pasan a uno, y la parte vocal se queda solo con sus acordes. El editor lo indica bajo la grabación. Para una canción
suele ser la mejor opción: sin su voz, el transcriptor tiende a perder la
diferencia entre estrofa y estribillo, y oye toda la canción como un solo bucle de acordes. El LoRA
la arregla como instrumental, así que espera partes propias, como guitarra de más.

Elige **Sin grabación: escribir un plan de partitura** en la lista para volver a escribir un plan.

### Cuando un instrumental canta {#when-an-instrumental-sings}

De vez en cuando el modelo mete una voz en un instrumental. Es un fallo del modelo, no un ajuste
que hayas puesto mal. Antes de renderizar, si el plan pone notas en la voz vocal, un diálogo ofrece un plan
nuevo, una semilla nueva, o renderizar de todos modos. Una toma terminada no se comprueba: escúchala.

### Un instrumental a partir de la partitura de una canción {#an-instrumental-from-a-song-s-score}

**Hacer un instrumental**, bajo la partitura de una canción o de una versión en la página Partitura del editor (junto a **Renderizar esta partitura**
en una canción), hace de la
misma partitura un instrumental, en una toma nueva: la original queda como estaba. La melodía cantada pasa
a un instrumento, solo se envían al modelo las etiquetas de sección de la partitura en lugar de la letra, se
usa el LoRA instrumental, y el estilo pierde las etiquetas que describen una voz («soft male vocal»).
Es la forma de conseguir «esta melodía, sin voz». Vaciar a mano la parte Vocal de la partitura de una canción no
basta: el render de una canción sigue cantando las palabras que recibe.

---

## Jam {#jam}

Jam sirve para probar otras tomas de una canción que ya tienes sin parar la música: cambia su sonido, su ambiente, su
tempo o su voz, haz una pasada corta, escúchala y haz otra.

![Jam: la semilla y tres pasadas en Roll History, la segunda la base sobre la que se construye la siguiente](../guide-images/es-ES/jam.webp)

**Abrirlo.** Pulsa **Jam** en el panel de la toma, o **J** con una toma elegida o sonando. Esa toma es la **Semilla**:
queda arriba del **historial de Rolls** y empieza a sonar. Si vuelves a abrir Jam en la misma toma, sigues donde lo
dejaste. **Jam nueva** vuelve al sonido de la Semilla y elimina las pasadas.

**Los controles.**

- **Sonido y elementos** son las palabras que describen el sonido: géneros, instrumentos, producción y ritmo. Haz clic
  en una etiqueta para añadirla o quitarla, o escribe la tuya en el buscador. Arrastra las cuatro barras de un
  elemento para decir cuánto cuenta, de sutil a protagonista. **Elegir un estilo…** toma los elementos de un
  estilo guardado en el editor o de uno integrado. El selector de **LoRA de estilo** es el del editor, con sus
  intensidades de sonido y partitura, y un LoRA entrenado con un corpus muestra las canciones que aprendió: haz clic en
  una para tomar su sonido. Ninguno cambia el tempo: una pasada mantiene el de la Semilla. Los instrumentos están en grupos como Sintes, Cuerdas y Metales: haz clic en uno para abrirlo.
- **Ambiente** es el panel de Oscuro a Luminoso y de Tranquilo a Enérgico. Cuanto más lejos del centro está el punto,
  más palabras de ambiente, dinámica e interpretación añade al estilo, más cosas añade para evitar y más se ciñe el
  modelo a ellas.
- **Tempo**, en pulsaciones por minuto, de 40 a 240. Una Jam empieza con el tempo de la Semilla.
- **Voz**: Instrumental, Femenina, Masculina o una de tus voces grabadas, con hasta tres palabras de timbre más un desplegable **Personalizado** de timbre vocal (48 timbres, por defecto **Ninguno** y recordado, colocado al principio del estilo enviado), y un botón **Letra** justo al lado. La voz del Seed canta en la octava del Seed. Con la otra voz, la melodía cantada se mueve octavas enteras si queda fuera del registro de esa voz (los acordes, el acompañamiento y la letra siguen en su sitio, y las indicaciones `[male]`/`[female]` de la letra siguen mandando). Al hacer clic en **Letra** se abre la ventana completa del editor de letras (con etiquetas de sección, recuento de palabras y **Restablecer a la Semilla**) para ajustar manualmente la letra de la siguiente pasada sin salir de Jam ni cambiar la Semilla en tu biblioteca. Los pequeños cambios de versos o palabras que encajan con la cadencia existente mantienen la melodía en **Roll**, mientras que las reescrituras completas pueden producir voces distorsionadas en un **Roll** bloqueado y requerir **Plan & Roll** (que escribe una variante melódica más amplia de la Semilla; o inicia en su lugar una toma nueva en el editor principal). Cada pasada conserva su propia letra: hacer clic o reproducir una tarjeta en el historial de Rolls restaura la letra de esa pasada, y **Canción completa** usa la letra de la pasada que promociones. También puedes hacer clic en **Letra** en una Semilla instrumental para escribir palabras, elegir una voz y lanzar una pasada cantada. Cuando se elige una voz grabada, **Ajustes de la voz**, justo debajo de *Timbre:*, abre los trece ajustes de voz (incluidos **Puerta final**, **Detección** y **Tono mínimo**) para la Jam, con **Restablecer valores** en la misma fila de cabecera.
- **Sensación** (plegable) afina lo que el panel deja suelto. **Tonalidad** lleva la melodía y los acordes a otra tonalidad; **Empezar en** hace que una pasada corta suene desde una sección, como el estribillo, en vez de desde el principio; **Interpretación** y **Apego al estilo** sustituyen la elección del panel sobre la soltura al tocar y el apego al estilo; **Acabado** usa por defecto *Pulido (32 pasos)* (con *Borrador (24 pasos)* opcional para bocetos más rápidos); **Acordes** fija lo atrevidos que son los acordes de un plan nuevo, para Plan & Roll. **Misma semilla** (activada por defecto) hace la próxima pasada con la semilla de su base, para que solo cambie lo que modificaste. **Restablecer valores** devuelve toda la tarjeta a su estado inicial. También puedes arrastrar los divisores verticales entre los tres paneles de Jam para ensancharlos o estrecharlos (doble clic para restablecer).

Bajo los controles, **Estilo enviado** muestra el estilo que enviará un Roll y lo que evita.

**Hacer Roll.** **Roll** crea la siguiente pasada. Mantiene la melodía y los acordes de la pasada de la que parte y los
renderiza con tus ajustes: la misma canción con otro sonido. Una pasada es un fragmento corto; su duración está en
**Duración de una pasada de Jam** en Configuración, en Audio, tomas y stems. La pasada que suena se repite mientras se
crea la siguiente, y la nueva entra con un fundido cuando está lista. El número de **Roll** dice cuántas cosas has
cambiado. Toca la melodía que oyes en el Seed: un cambio en su partitura que no hayas renderizado queda fuera.

**Plan & Roll** escribe primero un plan nuevo a partir de la letra de la Semilla: acordes, groove y estructura nuevos.
Úsalo cuando el cambio va más allá del sonido, como otro género u otra sensación. Tarda más que **Roll** y puede cambiar
mucho la canción. El siguiente **Roll** vuelve a mantener la melodía y los acordes.

**Partir de una pasada.** Haz clic en una tarjeta del historial de Rolls, o reprodúcela, para convertirla en la **Base**; una pasada nueva pasa a ser la base cuando entra con el fundido. Sus ajustes
vuelven a los controles y el próximo Roll parte de ella. La tarjeta muestra **Base**, y el reproductor y el pie de la
ventana dicen de qué pasada partes. Cada pasada nueva nombra aquella de la que viene y muestra qué cambió. **Espacio**
reproduce o pausa la base. La estrella de una pasada la marca como favorita, para encontrarla fácilmente entre muchas; es una marca propia de la Jam, no la estrella de la biblioteca. **Sincronizar** en la cabecera del **Historial de Rolls** decodifica la semilla y cada pasada terminada en memoria para que pulsar **Reproducir** en cualquier tarjeta — o usar **Anterior / Siguiente** en el reproductor (**Mayús+Izquierda / Mayús+Derecha**) — cambie al instante en el mismo punto de la reproducción, igual que **Comparar**. También puedes combinar **Sincronizar** con el bucle **A–B** del reproductor para repetir una sección concreta (como una estrofa o estribillo) mientras alternas entre pasadas.

**Quedarte con una.** Las pasadas se guardan fuera de tus espacios. **Canción completa** en una pasada renderiza la
canción entera con los ajustes de esa pasada, como toma nueva en el espacio desde el que se abrió la Jam; antes pide confirmación y deja cambiar el nombre de la toma nueva. El interruptor **Bucle rápido** / **Canción completa** de arriba hace que **Roll** renderice canciones
enteras en vez de pasadas. **Eliminar** quita una
pasada para siempre. Las pasadas quedan hasta que las eliminas, aunque cierres la Jam: Configuración → Almacenamiento
las muestra como **Pasadas de Jam** y puede vaciarlas todas.

**De la pasada a la canción completa.** **Canción completa** empieza igual que la pasada y continúa desde ahí, así que su comienzo es el que has oído. Aun así, el sonido se forma teniendo en cuenta toda la canción, por lo que la mezcla puede cambiar un poco, y todo lo que viene después de la pasada es nuevo: un efecto o un instrumento que te gustó puede no continuar. Una pasada que usó **Empezar en** es distinta: su canción completa empieza por el principio de la partitura y se interpreta de nuevo. Las pasadas más largas (como 60s o 90s) te dejan oír más de la canción antes de elegir.

**Reproducción y valores predeterminados.** Jam comparte el reproductor persistente en la parte inferior de la pantalla: abrir o cerrar Jam nunca detiene la reproducción. **Misma semilla** está activada por defecto. Hacer clic en el enlace del título que pulsa abajo a la izquierda siempre te lleva directamente a la toma que está sonando o vuelve a abrir la página de Jam donde se creó el pase en reproducción.

**Semillas nuevas, Sync y letra nueva.** El dado junto a **Roll** hace un Roll con una semilla nueva, con todos los ajustes: la pasada muestra **Nueva semilla**, y la información de cada tarjeta da su semilla. **Sync** está activado por defecto en cuanto hay dos pistas entre las que cambiar; si lo desactivas, se queda desactivado. **Escribir letra** en la ventana **Letra** redacta una letra completamente nueva, como en el editor. **Roll** ajusta la letra nueva a la melodía que mantiene, y puede no encajar: si sale deformada, úsala con **Plan & Roll**, que escribe una melodía para ella. La ventana lo advierte.

**Una pasada en el editor.** **Editor** en una pasada abre el editor con ella, con todos los ajustes con que se hizo, su partitura y el límite de duración de Ajustes, para cambiar lo que quieras antes de hacer una toma con ella. Su botón principal es **Renderizar esta partitura**, que mantiene la melodía y los acordes de la pasada como **Canción completa**; **Escribir un plan nuevo** en la página Partitura escribe otra canción. Lo que hagas allí es una toma nueva en el espacio de la Jam; la pasada se queda como está en el historial, y cerrar el editor, se haga la toma o no, vuelve a la Jam tal como la dejaste. En la Jam de una versión, las pasadas no tienen **Editor**: son canciones sobre su melodía, no versiones.

**Teclas:** **Espacio** reproduce o pausa, **Izquierda / Derecha** avanza o retrocede 5 segundos, **Mayús+Izquierda / Mayús+Derecha** recorre los pases del historial, **Arriba / Abajo** ajusta el volumen, **M** abre o cierra el rack de masterización, **F** alterna pantalla completa, **V** abre o cierra el visualizador, **L** abre los registros, **?** muestra los atajos y **Esc** cierra primero cualquier ventana superpuesta y después Jam. Con **Sync** activo, **0** salta directo a la Semilla y **1–9** al pase #1–#9. El botón **Lyrics** en la fila **Vocals** abre el editor de letra para el próximo pase (los cambios pequeños que respetan la métrica conservan la melodía con **Roll**; las reescrituras completas pueden producir voces ininteligibles en un **Roll** bloqueado y suelen necesitar **Plan & Roll**, lo que genera una variante melódica más libre de la Semilla). Con más de nueve pasadas, **Mayús+0** a **Mayús+9** saltan a las pasadas #10 a #19.

---

## Voces {#voices}

Los chips **Voz** fijan el sexo y el carácter del cantante escribiendo en el estilo, para toda la canción.

Para un dúo, o un cantante para las estrofas y otro para el estribillo, pon indicaciones de voz en la letra y marca
**Las voces siguen las indicaciones**: consulta [La letra](#the-words) en «Escribir una canción a partir de un prompt». También funciona para la letra
de una versión.

## Corpus y entrenar un LoRA {#corpora-and-training-a-lora}

Un **corpus** es una carpeta de canciones, preparada como conjunto de entrenamiento para un LoRA de estilo: normalmente un
artista, un género o unos cuantos artistas parecidos.
Abre **Corpus** desde el menú. Está activado por defecto; `TRAINING_ENABLED=0` para la aplicación, o un
motor construido con `WITH_TRAINER=0`, lo quita.

**Sin entrenamiento.** Con el motor yue2.cpp, o con el entrenamiento desactivado, **Corpus** lista en su lugar los LoRA de estilo instalados: importa uno compartido, mira los estilos que aprendió cada uno (**Usar en una canción nueva**, **Guardar como estilo**), descarga uno para compartirlo o bórralo.

**Los LoRA en la página.** Aparecen todos los LoRA de estilo instalados, en dos secciones: los tuyos (entrenados aquí, o añadidos con **Importar LoRA**) y los de terceros (instalados con el Starter Pack, o puestos a mano en la carpeta de LoRA). Con entrenamiento, los tuyos están junto a los corpus, y uno entrenado aquí se abre desde su corpus. La página de un LoRA lista sus estilos aprendidos, con **Descargar LoRA** y **Borrar LoRA**.

**Lo que necesita el entrenamiento.** Es lo más exigente que hace la app:

- **El modelo de calidad completa (BF16)**, el recomendado, necesita al menos unos 12,5 GB de memoria de GPU (con un corte de 3½ minutos; un corte más largo necesita más), casi toda mientras prepara las canciones. Así que una tarjeta de 16 GB es el mínimo práctico, con 32 GB de RAM: ComfyUI carga los pesos completos de YuE2 y las cachés del conjunto de datos en la memoria del sistema (en WSL2, pon `memory=32GB` en `.wslconfig`).
- **El modelo de poca memoria (INT8)** permite entrenar con una tarjeta de 8 GB.
- **Una tarjeta que no puede entrenar** puede usar igualmente LoRAs entrenados en otra parte (**Instalar un LoRA**).
- La ventana Entrenar avisa cuando hay menos memoria de GPU o del sistema disponible, así que cierra antes todo lo demás que use la GPU.

**Los pasos:**

1. **Corpus nuevo.** Dale un nombre y una **palabra activadora**, di si la voz es masculina o femenina (**ninguna** para canciones sin voz: ver abajo), describe el sonido que comparten todas las canciones y abre la carpeta que las contiene. Confirma que tienes derecho a entrenar con ellas y pulsa **Examinar la carpeta**. La carpeta solo se lee.

   **Un corpus sin voz.** Elige **ninguna** en **Voz** cuando las canciones son instrumentales, como la música de baile y electrónica:

   - La app no separa ninguna voz ni escucha palabras, así que nada inventa palabras sobre los sintetizadores.
   - La letra de cada canción son las etiquetas de sección de su partitura (o `[instrumental]` cuando no tiene), la descripción omite la parte de la voz y no hay revisión de la letra: el cuadro **Secciones** puede editarse, y una edición se conserva.
   - El sonido de cada canción lo describe el modelo local cuando está instalado, ya que el externo solo tendría un título.
   - Un LoRA entrenado así puede escribir notas en la parte Vocal de un plan, lo que hace que un renderizado cante o tararee; el aviso «puede cantar» de un plan lo muestra.
   - Cambiar la Voz de un corpus ya analizado cambia su letra en consecuencia.
2. **Elegir las canciones.** Desmarca las que quieras dejar fuera.
   - Cuando se prepara una canción, la app guarda su propia copia de la grabación completa en el almacenamiento interno de corpus, así que un corpus sigue intacto aunque su carpeta de origen se vacíe o se mueva más tarde.
   - Una grabación de más de 25 minutos se deja fuera, ya que lo más probable es que sea un álbum o un concierto entero en un archivo. Si hay una hoja `.cue` a su lado, **Dividir en pistas** la corta en sus canciones, que ocupan su lugar en el corpus. Las pistas van a la carpeta propia de la app; la tuya no se cambia.
   - Las canciones más largas que el límite de GPU del entrenador, como pistas de 15 minutos, se cortan y desvanecen con seguridad en un límite de sección musical al exportar.
3. **Analizar.** Se separa la voz de cada canción, se hallan su tonalidad, tempo y secciones, y se redacta su letra, etiquetada por sección.
   - Con un LLM externo configurado, las secciones se marcan a partir de las palabras oídas: los estribillos porque sus palabras vuelven, las secciones nuevas por las pausas. Solo se envían los versos y sus tiempos, y las palabras y su orden nunca se cambian. Sin uno, o si su respuesta no contiene todos los versos, las etiquetas salen del análisis musical.
   - **Reesbozar**, junto a Guardar en la revisión de una canción, vuelve a marcar las secciones del mismo modo sin volver a oír la canción, para una canción redactada antes, y reemplaza lo que hay en el cuadro.
   - Una línea bajo los botones dice qué se está ejecutando, y el análisis activo aparece en la tarjeta de trabajos y la cola de la pantalla principal. **Detener** lo termina. Los pasos acabados se conservan, así que **Analizar** sigue donde se quedó.
   - **Volver a analizar.** Cuando todas las canciones están analizadas, el botón muestra **Analizado ✓**. Al hacer clic pregunta si quieres volver a analizar las sugerencias de estilo de todas las canciones con las indicaciones y la configuración de LLM más recientes (útil tras renombrar un corpus o cambiar de proveedor). Mayús-clic en **Analizado ✓** ofrece un análisis completo desde cero (separación de stems, tonalidad, tempo, transcripción y estilos de nuevo). Cada canción puede volver a estilizarse con **Volver a analizar** en su revisión.
4. **Revisar.** Abre una canción para comprobar su letra y marcar **revisada**, y para describir su sonido donde difiera del resto. La descripción de estilo muestra lo que leerá el entrenador.
   - **La sugerencia de estilo** es el estilo que el análisis escuchó en la canción: género, época, instrumentos y ambiente. Debajo, **Usar en una canción nueva** abre + Canción con ese estilo en el cuadro Estilo, y **Guardar como estilo** lo guarda en la lista de estilos (en Estilos guardados) con el nombre que le des, para cualquier canción o versión. Así, un corpus de una sola canción sirve para obtener el estilo de un tema que te gusta.
5. **Exportar el conjunto de entrenamiento.** Escribe el audio, la letra y la descripción de cada canción. Una línea bajo los botones muestra cuánto lleva.
   - El entrenador toma solo una parte de cada canción, que la app calcula a partir de la memoria libre de tu tarjeta gráfica (unos 5½ minutos en una tarjeta de 16 GB; la ventana de registros dice qué eligió).
   - Una canción más larga se corta al final de su última sección dentro de ese tiempo, se desvanece y conserva solo las palabras que aún se cantan. Su fila dice «primeros 3:12 entrenados».
   - Si el entrenamiento se queda sin memoria, pon el ajuste de entorno `TRAIN_MAX_MINUTES` en un número más bajo, como 3.5: ver el README.
6. **Entrenar un LoRA.** Tarda mucho, y la GPU no está disponible para la app hasta que termina.
   - El progreso aparece bajo los botones y en la pantalla principal, donde puedes detenerlo, y la insignia del corpus en lo alto de la página late mientras entrena.
   - Entrenar de nuevo conserva el LoRA de la última ejecución con un nombre fechado, en **Ejecuciones anteriores**, o lo elimina, como elijas.

### Una ejecución que termina antes de tiempo {#a-run-that-ends-early}

Una ejecución puede terminar antes de su último paso: **Detener**, un fallo o la GPU sin memoria. La línea bajo los botones dice entonces cuándo y por qué, y tras qué paso. Casi todo el trabajo suele seguir ahí: por el camino el entrenador guarda un checkpoint cada 50 pasos, y conserva una copia del mejor hasta el momento según su pérdida de planificador.

- **Terminar con lo que guardó** hace lo que hace una ejecución completa, a partir de esos archivos: la mejor copia, o si no el último checkpoint, pasa a ser el LoRA con el nombre del corpus, con su palabra activadora, y los checkpoints se pliegan bajo él en la lista de LoRAs de estilo. Tarda segundos y nada de tiempo de GPU.
- Los últimos pasos de una ejecución son los que menos cambian el LoRA, así que uno terminado así suele estar cerca de una ejecución completa; **Checkpoints** renderiza una canción una vez en cada paso si quieres comparar de oído.
- Para entrenar de nuevo toda la ejecución, pulsa **Entrenar un LoRA**.

### Ejecutar todo {#run-all}

**Ejecutar todo**, junto a los tres, hace Analizar, Exportar y Entrenar uno tras otro, para un corpus que prefieres no esperar: uno grande tarda horas en analizarse. Pregunta primero qué hacer con un LoRA anterior y luego sigue con la página cerrada.

- Solo analiza lo que aún lo necesita. Una canción cuyo análisis falla queda fuera del conjunto de entrenamiento y se nombra bajo los botones, y las letras que nadie ha revisado se usan tal como se redactaron.
- Espera a cualquier cosa que ya esté usando el motor antes de entrenar.
- **Detener** lo termina donde está, conservando lo acabado; detenido mientras exporta, termina primero el conjunto de entrenamiento.
- Un reinicio de la app lo termina, y **Ejecutar todo** de nuevo continúa.

### Cuando se acaba la memoria de la GPU {#running-out-of-gpu-memory}

Un trabajo que se queda sin memoria de GPU lo dice, con qué probar: cierra otros programas que usen la GPU,
baja el límite de duración, o, para entrenar, deja fuera las canciones más largas. Si el motor falla y
se reinicia, el trabajo que estaba ejecutando se pierde, y también lo dice.

### El LoRA entrenado {#the-trained-lora}

Cuando termina el entrenamiento, el LoRA aparece en la lista **LoRA de estilo** con su palabra activadora.

- **Sus canciones.** Al elegirlo aparece una ficha por cada canción de la que aprendió, bajo el cuadro de estilo, y al hacer clic en una se pone el estilo de esa canción en el cuadro. A partir de una docena de canciones, un cuadro de filtro y una fila de las etiquetas que se repiten en el corpus (sus géneros, ambientes e instrumentos) las acotan; haz clic en dos etiquetas para encontrar canciones con ambas. La lista muestra su primera docena hasta **Mostrar todo**.
- **Intensidades iniciales:** ver **Equilibrar Planificador y Sonido** abajo.
- **Compartirlo:** pulsa **Descargar LoRA** en la página del corpus, o **Descargar** bajo el selector; ver **Compartir un LoRA** abajo.
- **Un LoRA de otra persona:** pulsa **Importar LoRA** junto a **Corpus nuevo** y elige su zip.
- **Un LoRA entrenado en otra parte con el conjunto exportado:** pulsa **Instalar un LoRA** y elige el archivo. Se añade a la lista de LoRAs de estilo con la palabra activadora de este corpus.

**Borrar un corpus** quita las copias de sus canciones que hizo la aplicación, las voces separadas, las letras y
las partituras. La carpeta que le indicaste, y cualquier LoRA hecho con él, no se tocan.

---

## Derechos de autor y consentimiento {#copyright-and-consent}

Con qué entrenas, y qué haces con el resultado, es responsabilidad tuya según la ley del lugar donde
vives. La aplicación te pide que lo declares y no lo comprueba: crear un corpus exige que confirmes
que tienes derecho a entrenar con esas grabaciones.

Conviene saber dos cosas:

- Los pesos de YuE2 están bajo **CC BY-NC 4.0** — uso no comercial, entrenes lo que entrenes a partir de ellos.
- Entrenar en privado con un corpus y publicar el LoRA o lo que produce son actos distintos. El segundo
  es el que suele necesitar permiso: de quien tenga los derechos de las grabaciones, y para
  una voz reconocible, del cantante.

Los LoRA que no entrenaste tú llevan sus propias licencias: léelas en la página de donde viene cada uno
(consulta **Dónde encontrar LoRA de estilo** en LoRA de estilo).

## LoRA de estilo {#style-loras}

Un LoRA es un archivo pequeño que inclina el modelo hacia un sonido. Pon uno en `models/loras/` y pulsa
**Volver a buscar** bajo el selector, o usa **Instalar**, y aparece en la lista **LoRA de estilo**.

Un LoRA de estilo puede tener dos mitades, y el selector muestra cuáles tiene un archivo:

- **Planificador** da forma a lo que se toca — el plan de partitura (forma, armonía, fraseo), y después la música
  que el render escribe a partir de esa partitura. Actúa en los dos pasos.
- **Sonido** da forma al audio — timbre y producción.

Una fuerza que el archivo no puede usar aparece atenuada, y un archivo que este motor no puede cargar en absoluto se señala
como tal en lugar de fallar en silencio dentro de un render.

### Dónde encontrar LoRA de estilo {#where-to-find-style-loras}

Lo más rápido es al instalar: marca **LoRA de estilo** en la página de componentes del instalador (o, con Docker, ejecuta
`sh scripts/fetch-models.sh --loras`; en Linux, elige los LoRA de estilo en `yeufonic setup` o ejecuta `yeufonic setup --loras`). Eso descarga 41 LoRA de estilo de sus autores, 4,2 GB en total, cada uno con una
descripción que da su palabra disparadora y las fuerzas sugeridas: los conjuntos de abajo, dos de atomtanstudio (dream pop
y hip-hop old school), y dieciséis deslizadores de concepto de ntc-ai, que solo dan forma a la partitura (Sonido no hace nada,
y no necesitan palabra disparadora). Están reunidas, sin cambios, en
[pshields/yue2-style-loras](https://huggingface.co/pshields/yue2-style-loras), cuyo README da crédito a cada autor
y enlaza la página de origen. Un LoRA que ya esté en tu carpeta con el mismo nombre se deja como está.

Hay más en Hugging Face. Estos son los conjuntos reunidos allí, cada uno en la página de su autor:

- [Militant reggae](https://huggingface.co/becausereasons/yue2-mltnt-militant-reggae)
- [Chanson française](https://huggingface.co/becausereasons/yue2-chnsn-chanson-francaise)
- [Canzone italiana](https://huggingface.co/becausereasons/yue2-cnzn-canzone-italiana)
- [Bulgarian voices](https://huggingface.co/becausereasons/yue2-blgr-bulgarian-voices)
- [Qawwali, sufi and tabla](https://huggingface.co/becausereasons/yue2-qwwl-qawwali-sufi-tabla)
- [J-pop](https://huggingface.co/storagejuju/yue2-jpop-t4-lora), un único LoRA con solo la mitad de Sonido
- [Instrumental árabe](https://huggingface.co/akbargherbal/arabic-instrumental-yue2-lora) y [rock de maqam árabe](https://huggingface.co/akbargherbal/arabmaqamrock-yue2-lora), cuyas mitades de Planificador y Sonido, publicadas como dos archivos para `audio.cpp`, se unen en un solo archivo cada una

Para añadir uno, descarga su archivo `.safetensors` desde la pestaña **Files** del repositorio, ponlo en `models/loras/`
y pulsa **Volver a buscar**, o pulsa **Instalar** y elige el archivo. La página del repositorio da la
palabra disparadora y las fuerzas sugeridas de cada LoRA: escríbelas en un `.txt` junto al archivo (consulta **Descripciones** más abajo) y
el selector las muestra, y pone la palabra disparadora al principio del Estilo por ti. Un LoRA de otra parte
puede estar guardada en un formato que este motor no sabe cargar: el selector la señala como tal, y no hace ningún daño.

Los LoRA publicados para `audio.cpp` vienen en dos archivos `.safetensors`, las mitades del Planner (`-ar`) y del Sound (`-nar`): elige ambos a la vez en **Instalar** (o uno tras otro, o un zip con los dos) y se convierten y fusionan en un solo LoRA. **Corpus → Importar LoRA desde URL** acepta el enlace de un repositorio de Hugging Face, o una dirección directa a un `.safetensors` o `.zip`, y los descarga, convierte y fusiona por ti.

Cada LoRA lleva la licencia de su autor, que estos conjuntos dan como CC BY-NC 4.0: uso personal y no
comercial, igual que los propios pesos de YuE2. Lee la licencia en la página de un LoRA antes de usarlo, o de compartir lo que
produce.

### Equilibrar Planificador y Sonido {#balancing-planner-and-sound}

- **Corpus cohesionados:** un LoRA entrenado con un solo álbum o un sonido acústico unificado (p. ej., folk rock de los años sesenta) admite fuerzas más altas, normalmente en torno a **Planificador ~0.85 / Sonido ~0.80**.
- **Corpus diversos:** si el corpus de entrenamiento abarca varios géneros, estilos de producción o épocas (p. ej., folk acústico, rock y synth-pop), pesos altos de Sonido pueden causar choques acústicos. Hasta unos **Planificador 0.70 / Sonido 0.70** el audio se mantiene limpio conservando el fraseo melódico y el carácter vocal del artista.
- **Versiones:** tu grabación fija la melodía, así que el LoRA tiene menos que moldear y la mitad de Sonido se fuerza más. Mantén Sonido cerca de **0.50**.
- **Variedad del plan:** con un LoRA entrenado a partir de un corpus, **Tranquila** o **Normal** dan el resultado más reconocible. **Tranquila** puede entrar en bucle con un LoRA de estilo y un estilo corto, y el plan dura entonces
  minutos con largas intros repetidas, o sin nada cantado. Describe el estilo con más detalle (género, instrumentos y sensación), o usa **Normal**. Un plan así, o uno mucho más largo que una canción, se vuelve a escribir una vez
  con una semilla nueva, y la toma falla con un consejo si el segundo sale igual.
- **Encontrar una buena toma:** el carácter del LoRA depende de la tirada tanto como de las fuerzas.
  Entre 0.3 y 0.6 aproximadamente, **Sonido** cambia poco la voz, así que no hace falta subirlo.
  **Planificador** cambia la interpretación en sí, no solo la voz, así que un valor que va bien a una canción
  puede ser el más flojo para otra. Trátalo como la semilla: prueba unos cuantos (por ejemplo 0.6, 0.8 y 1.0) y unas
  cuantas semillas con **Cantar de nuevo**, y quédate con la toma que te guste.
- **Guardar intensidades:** cuando encuentres la pareja adecuada para un LoRA, pulsa **Guardar intensidades** bajo el
  selector. Elegir ese LoRA empezará entonces en ellas, y viajan con él cuando lo compartes.

### Palabras disparadoras {#trigger-words}

La mayoría de los LoRA de estilo se entrenan con descripciones que **empiezan** por una palabra disparadora, y hacen muy poco
sin ella. La aplicación se encarga: elegir un LoRA pone su disparadora al principio del Estilo,
cambiar a otro la sustituye, elegir Ninguno la quita, y un render la vuelve a poner si se
borró. Verás aparecer la palabra en el cuadro Estilo — puedes editarla o moverla.

### Descripciones {#descriptions}

La lista está agrupada por conjuntos. Haz clic en un título para abrirlo o plegarlo; el selector recuerda cuáles
dejaste abiertos, y el grupo con tu elección actual se abre siempre con él.

Pasa el ratón por una entrada para leer qué es, con las palabras de su autor, y sus fuerzas sugeridas. Esas
descripciones vienen de un archivo de texto junto al LoRA:

```
CHNSN Rive Gauche
Trigger: chnsn
Step 200, the decoder-loss minimum. The more supple of the two: acoustic
narrative, yé-yé, female leads, waltz meters.
```

La primera línea le da nombre, una línea `Trigger:` se convierte en la palabra disparadora, y el resto es la
descripción. Un LoRA tuyo tiene una si escribes un `.txt` a su lado. `families.txt` en la misma
carpeta da a los grupos sus títulos, un `prefix = label` por línea.

### LoRA entrenados a partir de un corpus {#loras-trained-from-a-corpus}

Un LoRA entrenado a partir de uno de tus corpus es un LoRA de estilo corriente: aparece en esta lista con las
demás, con su palabra disparadora al lado, y se aplican las mismas dos fuerzas.

### Probar los checkpoints {#trying-the-checkpoints}

Una ejecución de entrenamiento guarda un checkpoint cada 50 pasos: cada uno es el LoRA tal como estaba en ese punto del entrenamiento. Suenan más o menos igual de bien, pero cada uno pondera de forma distinta lo que aprendió, así que cada uno tiene su propio gusto sin perder el estilo y el sonido característico con el que se entrenó el LoRA.

**Dónde están.** Se guardan bajo su LoRA en el selector: **▸ 9 pasos** junto al nombre del LoRA los abre (Configuración puede eliminarlos en su lugar, para ahorrar espacio). Un checkpoint cuyo LoRA se eliminó queda en **Checkpoints de entrenamiento**.

**Quitar algunos.** Pulsa **Editar** en el corpus: **Checkpoints de entrenamiento** allí enumera los de cada ejecución, esta y las anteriores, con sus tamaños. Marca los que sobran y pulsa **Eliminar**. El LoRA terminado no aparece; tiene su propio **Eliminar LoRA**.

**Escucharlos uno junto a otro:**

1. Elige el LoRA y prepara el editor como lo harías para una toma.
2. Pulsa **Checkpoints**, junto a **Eliminar LoRA** (en gris para un LoRA sin checkpoints).
3. Marca los pasos que quieres, pon un límite de duración para estas tomas si quieres, y pulsa **Renderizar**.

La propia acción del editor se ejecuta una vez en cada checkpoint, todas con una semilla, y cada toma lleva el nombre de su paso: *Night drive · step 250*, *Night drive · full*. Se guardan dentro de la toma abierta en el editor o, para una canción nueva, dentro de la última de ellas (ver **Tomas dentro de una toma**, en La biblioteca). El editor se cierra, así que vuelves a la biblioteca donde se están haciendo las tomas. Una canción o una instrumental escribe su plan y pasa directamente a renderizar.

En una canción o un instrumental, el LoRA escribe la melodía además de dar forma al sonido, así que la misma
semilla no da la misma canción: cada checkpoint escribe su propia melodía y estructura. La semilla
elige entre lo que el modelo considera probable, y cada checkpoint piensa un poco distinto desde la
primera nota, así que los planes se separan en pocos compases. Lo que queda es el sonido. Para comparar solo el
sonido, carga un plan con **Partitura** y pulsa **Renderizar esta partitura** con cada checkpoint por turnos.

Los archivos nuevos aparecen cuando el motor ha vuelto a mirar `models/loras/`, cosa que hace cuando se recargan las
opciones.

### Compartir un LoRA {#sharing-a-lora}

Elige un LoRA y pulsa **Descargar** bajo el selector: obtienes un zip con el LoRA y su nota.
Para un LoRA entrenado a partir de un corpus, la nota lleva sus estilos aprendidos, así que los chips van con ella.

Para añadir una que te hayan enviado, pulsa **Instalar** y elige su zip, o un archivo `.safetensors`
suelto. Va a `models/loras` bajo el título **Instalados**, con su nombre, su palabra disparadora y sus
chips. **Eliminar LoRA** quita el LoRA elegido, su nota y su línea de grupo; **Volver a buscar** vuelve a leer la carpeta
después de que añadas un archivo a mano.

---

## Stems {#stems}

Pulsa **Stems** en cualquier toma. Elige un modelo, marca las partes que quieras (voz, batería, bajo, otros,
y guitarra y piano en algunos modelos) y ejecuta. Mientras la separación está en marcha, la píldora de progreso del encabezado muestra
**Separando** con el porcentaje en directo, el tiempo transcurrido y un botón **Detener**.

**Motor de separación de pistas (Configuración → Audio, tomas y stems):** elige entre **Demucs (clásico)** (el
separador multipista predeterminado) y **RoFormer**, que utiliza **BS-RoFormer** para separaciones más limpias de voz e instrumentos
y **Mel-Band RoFormer Karaoke** para conservar los coros en la pista instrumental eliminando solo la voz principal
(además de preajustes híbridos de 4 y 6 stems que combinan BS-RoFormer con Demucs). Los pesos de RoFormer son un complemento opcional del instalador (reutilizan el checkpoint de BS-RoFormer de Voces grabadas si ya está instalado); si todavía no están en el disco, Yeufonic solicita confirmación indicando el tamaño de la descarga antes de obtenerlos.

La separación se hace en la **GPU** cuando el motor admite el modelo seleccionado, como un trabajo en la cola del motor: espera a un
render en curso, luego va rápido, y un render en cola detrás de ella espera a su vez. Un motor construido antes de
esto, un LoRA en entrenamiento (que ocupa la GPU), **Usar la GPU para stems y letras** en No en Configuración, o `STEMS_ON_GPU=0` la deja en la **CPU**, que es más lenta
y nunca retrasa un render. *Ajustado* ejecuta cuatro modelos seguidos para una mejor separación y tarda unas cuatro veces
más.

Para una pista de acompañamiento, elige **Voz e instrumentos** (o **BS-RoFormer** / **BS-RoFormer + Mel-Band Karaoke** con RoFormer). Parte la canción en dos: la voz, y
los **instrumentos**, todo lo demás como un solo stem. Desmarca **voz** para quedarte solo con los instrumentos.

Los stems van a `data/stems/<title>-<id>/`, se reproducen desde los chips de la tarjeta (manteniendo la letra de la toma original sincronizada en el visualizador Karaoke al escuchar los stems), y se descargan uno a uno o en
zip. En cualquier conjunto de stems terminado que incluya un stem `instruments`, haz clic en **Crear toma karaoke** para promoverlo directamente a una toma de karaoke independiente con su letra, partitura, portada, sincronización de pulsos y voz guía intactos. Se quedan hasta que los borres.

---

## Refinar {#refine}

Un render neuronal puede dejar artefactos en su sonido: chirridos y gorjeos cortos, un silbido fino sobre toda la
canción, un brillo vidrioso en los agudos, un manto de siseo. **Refinar** los quita de una toma. Ábrelo con el botón
**R** de la tarjeta de la toma, la **R** junto a la **J** en el reproductor, o la tecla **R**. Si esa toma ya está
sonando en el reproductor principal, Refinar toma el relevo de la reproducción sin cortes en la posición actual, y
cerrar Refinar mientras está reproduciendo (**R**, **Esc** o el botón de cierre) devuelve la reproducción sin cortes al
transporte principal.

- **De oído:** activa los problemas que oyes y ajusta cuánto actúa cada corrección. Por encima del 100 % una corrección
  va más allá de lo previsto, para que oigas lo que atrapa. **Canción completa** tiene cuatro preajustes, Suave,
  Equilibrado, Firme y Extremo, que fijan los controles de De oído para afinarlos después.
- **Cortes dirigidos:** para quitar un tono molesto o una resonancia en un tramo y una banda de frecuencias concretos sin
  tocar el resto de la mezcla, cambia la píldora de herramienta sobre el espectrograma de **Bucle** a **Seleccionar** (o
  mantén **Mayús** y arrastra en cualquier momento) y dibuja un rectángulo encima. Se pueden colocar hasta 16 recuadros
  objetivo por toma. Arrastra cualquier borde de un recuadro en el espectrograma para ajustar sus límites de frecuencia o
  de tiempo, arrastra el propio rectángulo para recolocarlo mientras escuchas en directo, o afina los valores exactos de
  **Lo / Hi Hz**, **Profundidad** (0 a -36 dB), **Todos** (aplicar a toda la canción en lugar de solo al tramo de tiempo
  dibujado) y los interruptores de encendido/apagado en la lista **Cortes dirigidos** de la barra lateral.
- **Original, Refinado y Quitado** (teclas 1, 2 y 3) suenan a la par, así que cambiar entre ellos es instantáneo.
  Quitado es solo lo que se quitó: si la voz o la batería se oyen claras en él, las correcciones son demasiado fuertes.
  Refinar iguala 1:1 la sonoridad de reproducción normalizada de la toma (con una protección de picos transparente a
  -1 dBFS) para que entrar o salir de Refinar no produzca ningún salto de volumen. **Mismo volumen** reproduce Original
  y Refinado al mismo nivel, y **Subir Quitado** reproduce Quitado 12 dB más alto. En una toma con mastering, **Con el
  mastering** reproduce Original y Refinado a través de la cadena de mastering activa en Rust WASM o Web Audio y se
  actualiza en directo cuando ajustas controles en una ventana abierta del Rack de masterización de la misma toma.
- **Transporte y atajos:** los botones junto a Reproducir y los atajos de teclado coinciden con los del reproductor
  principal: **Espacio** reproduce o pausa, **Inicio** vuelve al principio del bucle activo, del recuadro seleccionado o
  de la toma, **Fin** salta al final, las flechas **Izquierda / Derecha** retroceden o avanzan 10 segundos (**Mayús +
  Flecha** en pasos de 2 segundos) y las flechas **Arriba / Abajo** ajustan el volumen. Hacer clic en cualquier punto de
  la barra **Quitado** salta directo a ese punto de la canción.
- **El espectrograma** muestra la versión que oyes, con la franja **Quitado** debajo que marca dónde se quitó más. Su
  canal, escala de frecuencias, rango, suelo y colores se pueden cambiar. En modo **Bucle**, arrastra sobre el
  espectrograma para repetir un tramo en bucle: el bucle sigue los ajustes en directo mientras los cambias, y la imagen
  se acerca a él. **Canción completa** limpia el bucle.
- Refinar trabaja sobre la toma tal como se renderizó, antes del mastering y la normalización. La toma guarda sus
  controles deslizantes y sus cortes dirigidos, y su **R** se ilumina mientras los tenga.
- **Guardar como toma nueva** renderiza la toma completa en el servidor exactamente con las mismas correcciones y cortes
  dirigidos, la añade junto a la original y cierra Refinar. La original queda como está.

La escucha en directo y el redibujado del espectrograma se ejecutan en WebAssembly en la CPU del navegador (con respaldo
en el servidor sobre HTTP remoto sin cifrar); no se descarga nada adicional, y Refinar no necesita GPU.

---

## Videoclips {#music-videos}

Yeufonic puede hacer un videoclip de una toma. Un cantante la interpreta, con labios que siguen la letra, las escenas
cuentan una historia a su alrededor y los cortes caen a tiempo con la música. Tú eliges quién canta y qué aspecto debe
tener, y la aplicación hace el resto. Hay ejemplos en [yeufonic.com/videos](https://yeufonic.com/videos/).

Un vídeo se compone de muchos planos cortos, uno tras otro, que después se montan. Tarda mucho más que la canción, así
que empiézalo cuando no necesites el ordenador durante un rato. Todo funciona en tu propio PC.

### Qué necesitas para los videoclips {#what-you-need-for-music-videos}

- **Una tarjeta gráfica NVIDIA.** Probado en una tarjeta con 16 GB de memoria de vídeo, en un PC con 64 GB de RAM. El
  modelo de vídeo es mayor que la memoria de la tarjeta, así que una parte espera en la RAM del PC. Las tarjetas más
  pequeñas también pueden con él, pero mucho más despacio: un usuario ha hecho vídeos de canciones completas en una
  RTX 4060 con 8 GB, en un PC con 32 GB de RAM.
- **El motor ComfyUI**, en Windows, Linux o Docker. Los videoclips no funcionan en un Mac ni con yue2.cpp.
- **Unos 60 GB libres en el disco:** 40 GB para el modelo de vídeo y el resto para los vídeos.
- **Algo con lo que escribir y dibujar.** La historia la escribe el modelo de borradores de letra (Gemma) o un LLM
  externo, y el cantante y las escenas los dibuja FLUX.2 klein o un modelo de imagen externo: consulta [Una imagen
  para cada toma](#a-picture-for-each-take). Sin ellos también puedes hacer un vídeo, pero sigue la imagen de la toma
  y no tiene historia propia.

### Añadir el modelo de vídeo {#adding-the-video-model}

El modelo de vídeo es LTX-2.5, de Lightricks, una descarga de 40 GB. El instalador lo añade por ti, pero lo deja fuera
si no lo eliges. Si ya tienes Yeufonic, elígelo la próxima vez que actualices o ejecuta el instalador de nuevo:

- **Windows:** marca **Music videos (LTX-2.5)** en la página de componentes del instalador.
- **Linux:** ejecuta `yeufonic setup` y responde que sí a **Music videos**, o ejecuta `yeufonic setup --videos`.
- **Docker:** ejecuta `sh scripts/fetch-models.sh --videos` y luego reinicia Yeufonic.

Esto también añade Gemma y FLUX.2 klein si no los tienes, para que la aplicación pueda escribir la historia y dibujar
las escenas. Lo que ya tienes se queda como está. LTX-2.5 tiene su propia licencia, la
[LTX-2.x Community License](https://huggingface.co/pshields/yeufonic-video-models/blob/main/LICENSE), que aceptas al
añadirlo.

Ahora aparece un botón **Vídeo** en el panel de la toma. Si falta un archivo, la pestaña **Vídeo** del Estudio de
artwork dice cuál es: ejecuta el instalador de nuevo y descargará lo que falte.

### Tu primer vídeo {#your-first-video}

Elige una toma y pulsa **Vídeo** en el panel de la toma. La toma necesita antes una imagen, porque el vídeo parte de
ella. Deja **Guiado** activado: te lleva por cinco pasos, y no se hace nada hasta que pulsas el botón de abajo.

1. **Cantante.** Di quién canta: una foto, alguien que la aplicación dibuja para ti, la persona de la portada o nadie.
   Un instrumental se salta este paso.
2. **Estilo.** Elige un estilo y un formato: horizontal para la tele o YouTube, vertical para el móvil, o cuadrado.
   Luego pulsa **Escribir la historia**.
3. **Historia.** Léela y cambia las palabras que quieras. **Escribir otra** te da otra distinta. Cuando te guste,
   pulsa **Dibujar las escenas**.
4. **Escenas.** Ahora hay una imagen para cada plano. Es el mejor momento para corregir cosas, porque una imagen se
   vuelve a dibujar rápido y un plano no. Haz clic en una para oír su parte de la canción, cambiar lo que pasa en ella
   o dibujarla otra vez. Luego pulsa **Hacer el vídeo**.
5. **Vídeo.** Los planos se hacen uno a uno, y puedes ver cada uno en cuanto está listo. Después del último se montan
   y el vídeo se reproduce.

Puedes cerrar la ventana y seguir usando la aplicación: el indicador de la barra superior muestra por dónde va el
vídeo. Las canciones que empieces mientras tanto esperan a que termine. **Detener** conserva los planos ya hechos, y
**Continuar** hace el resto más tarde.

Para volver a un paso anterior, haz clic en su nombre arriba. Volver no cambia nada hasta que pulses el botón de ese
paso.

### Elegir al cantante {#choosing-the-singer}

- **Una foto** funciona mejor si es nítida y está bien iluminada, con una sola persona mirando a la cámara. Añade una
  con **+**, o elige una que ya hayas usado. **Todos los retratos** muestra las de tus otras tomas.
- **Varias fotos de la misma persona** ayudan a que el cantante se vea bien desde todos los lados. Añade hasta diez: con
  una elegida, pulsa el pequeño **+** de cada una de las demás. Incluye una que muestre bien la cara de frente. Lo mejor
  es de cintura para arriba.
  La primera vez que pulsas el pequeño **+** se te pregunta **¿Quién es?** Elige **El mismo cantante**.
- **Dibujar a alguien** crea un cantante a partir de unas palabras, como *una mujer de unos treinta años, pelo corto y
  oscuro, cazadora vaquera*. **Enriquecer con LLM** las convierte antes en una descripción completa, lo que suele dar
  una imagen mejor.
- **Una imagen de otra aplicación** es una buena opción para un personaje concreto o un estilo dibujado. Hazla con la
  herramienta de imagen que quieras y añádela con **+** como una foto.
- **Dos cantantes:** cuando la letra marca líneas con `[male vocal]` y `[female vocal]`, el paso pregunta quién canta
  cada una. Las líneas marcadas con `[both vocals]` los muestran a los dos juntos.
  En una escena, escribe *el cantante*, *la cantante* o *ambos cantantes* para elegir quién sale.
  Una letra que no marca a nadie también puede tener dos cantantes: pulsa **Añadir un segundo cantante** y cada línea va
  al hombre o a la mujer, según a quién se oiga. Si están al revés, pulsa **Intercambiar las voces**.
  También puedes pulsar el pequeño **+** de un retrato y elegir **Segundo cantante**. Si la historia ya estaba escrita, pulsa
  **Escribir otra** en el paso **Historia** para que salgan los dos.
- **Detalles,** debajo de la imagen del cantante, hace que se vea igual en todas las escenas. Elige el pelo, la barba,
  las gafas y la ropa, o descríbelos tú con **Personalizado…**, y añade lo que quieras, como una cicatriz. Lo que se
  queda en **Como en la imagen** sigue la foto. Con **Rellenar a partir de la imagen**, Gemma mira la imagen y rellena
  lo que no hayas elegido.
- **Ánimo del cantante** también está en **Detalles**: feliz, triste, enfadado, neutro, entusiasmado o relajado. Es la
  expresión que tiene al cantar. Un plano puede tener su propio ánimo: consulta [Cambiar un plano](#changing-a-shot).
- **Tus cantantes se dibujan una sola vez** para cada lugar y estilo. Si vuelves a dibujar las escenas, o regresas a un estilo
  anterior, se usan las mismas imágenes.

### Elegir un estilo {#choosing-a-look}

El estilo decide el lugar, la luz y cuánta historia hay. La historia en sí se escribe para tu canción cada vez, así
que el mismo estilo da un vídeo distinto para cada canción.

| Estilos | Qué obtienes |
|---|---|
| **Como la portada** | El mundo de la imagen de la toma |
| **Interpretación**, **En vivo** | Sobre todo al cantante. En vivo es un concierto, filmado de una docena de formas distintas, con cortes más rápidos donde la música sube |
| **Historia**, **Viaje por carretera**, **Misterio** | Un cortometraje con tu cantante dentro |
| **Historia de amor**, **Desamor**, **Fiesta en casa**, **Vídeos caseros**, **Mundo diminuto** | Un cortometraje con sus propios personajes. Tu cantante solo sale en los planos cantados. Con dos cantantes, **Historia de amor** trata de ellos |
| **Animación**, **Anime**, **Cuento ilustrado** | Dibujado o pintado, con tu cantante en la historia |
| **Onírico**, **Ciudad de neón**, **Campo abierto** | Un lugar y una atmósfera más que una historia |
| De **Años 60** a **Años 2000** | El estilo de una década, de la psicodelia al hip-hop |

### Cambiar un plano {#changing-a-shot}

De vez en cuando un plano sale mal: una mano extraña, una cara que no acaba de estar bien. No hace falta volver a
hacer todo el vídeo.

1. Haz clic en el plano, en la fila de debajo del vídeo.
2. Elige qué hacer: **Volver a hacer este plano**, cambiar sus palabras y pulsar **Usar estas palabras**, convertirlo en
   una escena o en un plano del cantante, **Cambiar el cantante**, o elegir otro **Ánimo del cantante**.
3. Haz lo mismo con otros planos y luego pulsa **Hacer los cambios**.
4. Cuando te guste lo que ves, pulsa **Montar el vídeo** para hacer el vídeo final.

Algunos planos continúan el anterior, así que al cambiar uno cambia también el siguiente; la aplicación te avisa.
**Volver al anterior** deshace un cambio que no te gusta.

### Ver y guardar un vídeo {#watching-and-saving-a-video}

- **Descargar** guarda el vídeo como MP4, listo para compartir. Si has masterizado la canción, el vídeo lleva el
  sonido masterizado. **Guardar** en la tarjeta de la toma también puede hacer uno: elige **Vídeo** y marca **con el
  videoclip**.
- Una toma con vídeo tiene un botón de vídeo en su tarjeta.
- **Listas → Vídeos** muestra todas las tomas que tienen uno y los reproduce uno tras otro.
- En el **Visualizador** (V), la escena **Vídeo** lo reproduce a pantalla completa.
- **Una toma puede tener varios vídeos.** Hacer otro conserva los que tienes. La lista **Vídeos** de la pestaña Vídeo
  muestra cada uno con su tamaño: haz clic en uno para verlo, o pulsa **Usar esto** para que lo usen la tarjeta, el
  Visualizador y **Guardar**.
- **Para liberar espacio,** elimina un vídeo con **×**, o pulsa **Quitar** junto a sus planos. El vídeo se sigue
  reproduciendo sin ellos, pero sus planos ya no se pueden cambiar uno a uno.
- **Un vídeo que nunca se terminó** también está en la lista, y **Recuperar** lo devuelve para que puedas continuar. Se
  conservan los tres últimos de cada formato.

### Control total {#full-control}

**Control total** muestra todos los ajustes a la vez, para cuando sabes lo que quieres. No hace falta para hacer un
buen vídeo, y puedes pasar de uno a otro cuando quieras. **Guiado** enumera lo que has cambiado allí y puede
devolverlo a su sitio.

- **Calidad:** *Borrador rápido* es pequeño, para juzgar los planos antes de terminar el vídeo en alta calidad. *Alta
  calidad* es la que usa el modo guiado. *Máxima calidad* tiene más detalle, sobre todo en las caras, tarda más y
  necesita una tarjeta de 16 GB.
- **Ritmo de los cortes:** cada cuánto cambia la imagen.
- **Escenas sin el cantante:** qué parte de la canción muestra la historia y qué parte al cantante.
- **Entre escenas:** un corte simple, un encadenado, un fundido y otros, o una mezcla.
- **Grano de película:** un grano ligero, como el del cine. El archivo ocupa varias veces más.
- **Duración:** la canción entera o un fragmento. **Vista previa** hace unos segundos para juzgar los ajustes.
- **Storyboard:** una ventana para planificar el vídeo parte por parte: el lugar, el ambiente, la luz y lo que pasa en
  cada sección de la canción. Haz clic en un plano del cantante para darle su propio **Ánimo del cantante**.

### Compartir un vídeo {#sharing-a-video}

Di que el vídeo está hecho con IA cuando lo compartas. Muchos sitios lo piden, y también la licencia del modelo de
vídeo. Pregunta antes de usar la foto de una persona real: es su cara. Consulta [Derechos de autor y
consentimiento](#copyright-and-consent).

### Si un vídeo sale mal {#if-a-video-goes-wrong}

- **Se quedó sin memoria o se paró a medias.** Los planos terminados se conservan. Cierra otros programas que usen la
  tarjeta gráfica, abre de nuevo la pestaña **Vídeo** y pulsa **Continuar**. Si sigue pasando, usa *Alta calidad* y no
  *Máxima calidad*.
- **Los labios no coinciden con la letra.** Comprueba que la letra es la que de verdad se canta y vuelve a hacer ese
  plano. El plano sigue la letra tal como está escrita.
- **Un plano se ve deformado.** Vuelve a hacerlo. Si sale igual, usa palabras más sencillas, con una sola cosa que
  pase.
- **Las escenas no van con la canción.** Vuelve a **Historia** y cambia allí las palabras, o pulsa **Escribir otra**.
- **Aparece alguien que no es tu cantante.** Pasa menos si una de las fotos muestra bien la cara de frente. Vuelve a
  hacer el plano, o pon a la persona correcta con **Cambiar el cantante**.
  En una escena, menciona al cantante en sus palabras para que salga el tuyo. Puedes escribir en tu idioma.
- **El cantante cambia de una escena a otra,** con barba en una y sin ella en la siguiente. Abre **Detalles** debajo de
  su imagen, elige cómo debe verse y vuelve a dibujar las escenas.
- **Los vídeos ocupan mucho.** Cada vídeo terminado se conserva hasta que lo eliminas. [Almacenamiento](#storage)
  enumera los vídeos de todas tus tomas y puede quitar muchos a la vez, o solo sus planos.

---

## Detener, borrar y empezar de nuevo {#stopping-deleting-and-starting-again}

En qué está trabajando el motor se ve en la barra superior, junto al nombre: una píldora con el trabajo, su tiempo, una línea
en su base que indica cuánto lleva, y cuántos trabajos esperan detrás. No cambia nada más de la página cuando un
trabajo empieza o termina. Haz clic en ella para la tarjeta del trabajo: la etapa, **detener**, y **A continuación**, los trabajos en espera, cada uno con
**cancelar**.

Una toma en cola o en curso muestra **Cancelar** en su tarjeta, y **detener** en la tarjeta del trabajo detiene aquello en
lo que esté trabajando el motor. El título de una toma en la tarjeta del trabajo, en su lista **A continuación**, o en el reproductor al
pie de la página te lleva a la toma: a su espacio, quitando cualquier búsqueda o filtro que la oculte. Borrar una toma detiene su trabajo y quita sus stems. **Eliminar** junto a una
grabación quita el archivo y sus stems; las versiones hechas a partir de ella conservan su audio y su partitura, pero no se pueden
volver a renderizar.

**+ Canción**, **+ Versión** e **+ Instrumental** en el panel de la toma, o **Canción nueva** junto al
título del editor, empiezan de nuevo a partir de la toma mostrada. Borran el título, la letra y la partitura,
y parten de los valores por defecto: un estilo vacío (con la palabra disparadora de un LoRA elegido), el límite de duración
habitual, Armonía Variada, variedad del plan normal, interpretación Amplia (Estándar para versiones), pulido de producción activado,
normalización desactivada, y una semilla nueva no fijada. Un LoRA elegido y una grabación elegida siguen elegidos.
La toma mostrada suelta el editor, para que Renderizar no pueda actuar sobre ella por error.

Las palabras que habías escrito pero no usaste no se tiran: una barra ofrece restaurarlas.

## La biblioteca {#the-library}

### Espacios {#spaces}

Las tomas viven en **espacios**: un espacio por canción, por álbum o para bocetos. El nombre del espacio sobre las tomas es el que se muestra, y todo lo que haces va allí.

- **Elegir uno:** haz clic en el nombre para ver la lista de espacios. Escribe para encontrar uno por nombre, o elígelo con las flechas e Intro. Los cinco que usaste por última vez van primero, luego todos los espacios, cada uno con cuántas tomas tiene.
- **Espacio nuevo**, **Renombrar este espacio**, **Importar toma** y **Eliminar este espacio** están al pie de la lista. Al eliminar una toma o un espacio, sus tomas pasan a **Trash**, al final de la lista de espacios, donde puedes restaurarlas o moverlas de vuelta. Eliminar una toma desde **Trash**, pulsar **Vaciar Papelera** o liberar Trash en **Configuración → Almacenamiento** borra sus archivos del disco permanentemente.
- **Mover una toma:** el botón de carpeta de una tarjeta mueve esa toma a otro espacio, con las tomas que contenga.
- **Starter Pack:** una biblioteca opcional y seleccionada de tomas listas para reproducir y editar que se instala en un espacio **Starter Pack** con sus portadas, ajustes de masterización, grabación de versión, voz y LoRA de estilo (omitiendo cualquier LoRA o voz ya presentes y sin sobrescribir nunca tomas existentes). Activada por defecto en instalaciones nuevas de Windows, Linux nativo y macOS y omitida por defecto al actualizar instalaciones existentes; puedes añadirla en cualquier momento con `sh scripts/fetch-models.sh --demos` (Docker), `yeufonic setup --demos` (Linux nativo), `setup.sh --demos` (macOS) o marcando **Starter Pack (demo songs)** en el instalador de Windows. Añadir `--reinstall` después de `--demos`, o volver a marcarla en el instalador de Windows, recupera las tomas de demostración que hayas borrado (o el espacio entero); las que siguen en un espacio, editadas o no, se quedan como están.
- Las grabaciones son comunes a todos los espacios, así que una grabación puede versionarse en varios.

### Tomas dentro de una toma {#takes-inside-a-take}

**Variaciones**, **Probar más** y **Checkpoints** hacen cada uno varias tomas de una canción. Se guardan
**dentro** de la toma de la que salieron, para que el espacio liste tus canciones y no cada render de cada una.
Checkpoints se pulsa en el editor: con una toma abierta allí, sus tomas van dentro de esa toma; para
una canción nueva, que aún no tiene toma, la toma del último checkpoint marcado (el LoRA terminado, cuando
está entre ellos) contiene las demás.

- **El botón Dentro** aparece entre los botoncitos de la parte superior de una tarjeta cuando su toma contiene
  tomas, terminadas o aún en proceso, y está **iluminado en naranja**. Pasa el ratón por encima para leer cuántas están
  hechas y cuántas faltan. La propia tarjeta es claramente más clara que las demás (en el
  tema claro, un tono cálido), para que una toma con tomas dentro destaque en una lista. (El botón del rack de masterización a su lado se ilumina en verde de
  la misma manera cuando la toma está masterizada.)
- **Haz clic en él** y se abre un panel bajo la tarjeta con las tomas que contiene, cada una en su propia tarjeta. Una
  toma aparece allí cuando está terminada; mientras se hace, solo se muestra la toma a la que pertenece.
  Haz clic otra vez en el botón, o en **Cerrar**, para cerrarlo.
- **Una toma dentro de otra es una toma como cualquier otra.** Reprodúcela, márcala con estrella, guárdala, sepárala en
  stems, renómbrala, y haz doble clic para abrir su canción y su partitura.
- **Un solo nivel.** Una toma dentro de otra no contiene ninguna, así que su tarjeta no tiene Variaciones ni Probar
  más, y **Checkpoints** en el editor se atenúa mientras sea la toma abierta allí. **Sacar** (la flecha que sale de una caja) la convierte en una toma propia en la lista del espacio, y entonces sí puede.
- **Las herramientas de la lista siguen al panel.** Mientras hay uno abierto, **Seleccionar todo**, **Favoritas**, los botones
  de tipo, **Comparar**, **Eliminar** y anterior y siguiente del reproductor actúan sobre las tomas del
  panel. La toma cuyo panel está abierto se queda en la página digan lo que digan los filtros.
- **Lo que suena dentro se ve fuera.** Si cierras el panel mientras suena una de sus tomas,
  el botón Reproducir de la toma que la contiene brilla en dorado, para que veas de dónde viene el
  sonido. El verde sigue indicando que es esa misma toma la que suena.
- **La búsqueda las encuentra** como a cualquier otra toma, estén donde estén. Mientras hay una búsqueda, lo que
  encuentra se muestra como tarjetas sencillas, y una toma que está dentro de otra dice en cuál.
- **Borrar una toma borra las tomas que contiene.** El aviso dice cuántas. Saca antes las que quieras
  conservar.

Las tomas hechas antes de que existiera esto se quedan donde están, una al lado de otra en la lista.

### Tarjetas {#cards}

Cada tarjeta nombra los ajustes que dieron forma a la toma — Armonía, Interpretación, la voz grabada, Variedad del plan, el LoRA y sus intensidades, la semilla, el motor que la renderizó y su antigüedad —, así que una tarjeta se lee como la receta que la hizo. Un título se queda siempre en una línea y termina en … cuando es largo; pasa el puntero por el título, los ajustes o el estilo de una tarjeta para leerlo entero.

**Las tomas con el mismo nombre van numeradas.** Las versiones llevan el nombre de su grabación, así que la segunda toma de un
nombre muestra **#2**, la tercera **#3**, y así sucesivamente. Una toma conserva su número cuando se elimina otra.

**Nota**, el lápiz entre los botones pequeños de una tarjeta y en la fila superior del editor, guarda unas palabras tuyas sobre la toma: para qué es, la parte que se queda, lo que hay que cortar. El lápiz se ilumina mientras la toma tiene una nota, y al pasar el ratón por encima se muestra la nota. **Buscar tomas** también encuentra tomas por sus notas, y el archivo de receta de la toma (Guardar → Toma) lleva su nota. Una toma hecha a partir de ella empieza sin nota.

**Guardar** pregunta en qué formato descargar la toma. Empieza con lo que guardaste la última vez, y sin nada elegido la primera vez.

- **FLAC, WAV o MP3:** el audio. Un FLAC o un MP3 lleva además el tempo y la tonalidad de la partitura de la toma, que leen los DAW y los programas de DJ. Un FLAC o un MP3 lleva también la imagen de la portada y su línea de artista (de la pestaña Texto del estudio de arte); un WAV, el artista.
- **Para un DAW:** un zip con la toma en WAV de 24 bits, sus stems si los tiene, la partitura en MIDI y ABC, una hoja de acordes con el tempo y la tonalidad, y la receta. Con el rack de masterización activo, el WAV sale masterizado.
- **Vídeo**, para una toma con imagen: un MP4 de la canción que muestra la imagen que muestra su tarjeta (vídeo H.264, audio AAC a 192 kbps). Las apps de mensajería como WhatsApp lo envían y reproducen como vídeo, donde un archivo de audio va como documento.
- **Incluir pista de clic:** una casilla debajo de los formatos que añade una pista de clic en MP3 con seguimiento de pulso que sigue el ritmo real de la toma desde 0:00 (con los tiempos fuertes acentuados). Con FLAC, WAV, MP3 o Vídeo elegido, empaqueta ambos en un solo zip; con **Para un DAW** mete la pista de clic directamente dentro del zip del DAW; sin ningún formato elegido, guarda el MP3 del clic por sí solo (o en zip con **Toma**). Usa Beat This! en la CPU y guarda en caché los pulsos detectados junto al audio.
- **Toma**, junto a ellos: la receta de la toma, para guardarla, compartirla o importarla. Consulta [Archivos de toma: guardar e importar](#take-files-saving-and-importing).
- Con el rack de masterización activo, todos los formatos tienen el sonido masterizado.

**Buscar tomas** encuentra las tomas que tienen cada palabra que escribes en algún lugar del título, el estilo, la letra o el nombre del LoRA, sin distinguir mayúsculas. Busca en el espacio mostrado; **Todos los espacios**, a su lado en cuanto escribes, busca en todos, y una tarjeta de otro espacio dice de cuál. × o Escape lo vacían. El cuadro empieza vacío cada vez que se abre la página, y ofrece tus últimas búsquedas que encontraron algo: haz clic en una, o elígela con las flechas e Intro.

**Elegir qué se muestra y cómo:**

| Control | Qué hace |
|---|---|
| **Canción**, **Versión**, **Instrumental** | Muestran tomas de esos tipos: enciende uno o varios, o ninguno para todos. |
| **Favoritas** | Muestra solo las tomas marcadas con estrella; haz clic otra vez para verlas todas. |
| Los iconos de diseño | Tarjetas **cómodas** más anchas con más del prompt, o **compactas** más estrechas; **todo el ancho** de la ventana o una columna centrada; cada toma **plegada** a su línea de cabecera. Los que están en uso se iluminan en verde; pasa el puntero por un icono para leer qué hace un clic. |

Mientras las tomas están plegadas, el botón de arriba a la derecha de una tarjeta abre solo esa tarjeta, y un clic en cualquier sitio fuera de ella la vuelve a plegar. Una tarjeta plegada con stems muestra una pastilla **Stems**, que la abre del mismo modo.

**Seleccionar tomas.** Marca tomas y la fila ofrece lo que se puede hacer con ellas, en lugar de los tipos y el diseño: cuántas hay elegidas, **Comparar**, **Eliminar** y **Hecho**, que las desmarca. **Seleccionar todo**, al final de la fila, marca todas las tomas mostradas.

### Archivos de toma: guardar e importar {#take-files-saving-and-importing}

Un archivo de toma es la receta de una toma: todo lo que la hizo salvo su audio, en un archivo pequeño (`<title>.yeufonic.json`), para guardarla, compartirla con otra persona que use Yeufonic o importarla de nuevo. Una toma hecha a partir de una grabación puede llevar esa grabación, y cualquier toma su audio, para que llegue completa.

**Guardar.** En **Guardar**:

- **Toma**, junto a ellos: la receta de la toma, un archivo pequeño (`<title>.yeufonic.json`) con su letra, estilo y partitura, sus semillas y ajustes, sus LoRAs por nombre y los ajustes del rack de masterización, pero no su audio. Con un formato elegido también, ambos llegan en un zip; pulsa otra vez el formato elegido para guardar solo la receta. El archivo no contiene nada de tu instalación (ni rutas, ni ids, ni claves), así que puede guardarse o compartirse con otra persona que use Yeufonic.
- **con su grabación**, una casilla bajo Toma para una toma hecha a partir de una grabación (una versión, o un instrumental a partir de una grabación): la grabación, tal como se subió, va también, en `recording/` dentro del zip, para poder importar la toma completa.
- **Usar como grabación**, bajo Guardar: la toma, tal como suena, se convierte en una grabación con su partitura y su letra, que aparece en **De tomas** al elegir una grabación para una versión o un instrumental. No se descarga nada y no ocupa espacio extra: la toma y la grabación comparten un archivo, y borrar una deja la otra.

**Importar.** **Importar toma**, en la lista de espacios, crea una toma nueva en el espacio mostrado a partir de un archivo así; soltar el archivo en la biblioteca hace lo mismo. La toma contiene el plan, listo para renderizar, así que puede revisarse o cambiarse antes.

| La importación contiene | La toma llega como |
|---|---|
| Solo el archivo de toma | la toma con su plan, lista para renderizar; una versión sigue siendo una versión, renderiza su propia partitura y se vincula a su grabación cuando esta está en la biblioteca |
| El archivo de toma y su grabación | la versión completa, vinculada a su grabación |
| El archivo de toma y su audio | la toma ya terminada, lista para escuchar |
| Las tres cosas | la versión completa, terminada |

- Cualquiera de los dos motores puede renderizarla: la misma partitura y semilla en el mismo motor dan una toma muy parecida, en el otro motor una distinta.
- Un LoRA que nombra y no está instalado aquí se nombra al importarla, para que puedas instalarlo o elegir otro antes de renderizar.
- Una toma llega como el tipo con que se guardó, con todos sus ajustes. Importa un zip guardado con su audio, su grabación o ambos, o elige el archivo de toma junto con su grabación: la grabación entra en la biblioteca (o se usa la misma que ya estaba) y la toma se vincula a ella; con su audio, la toma llega terminada, lista para escuchar. Una versión importada sin su grabación renderiza su propia partitura y se vincula a su grabación en cuanto esta se importa o se elige para ella en el editor.
- **Su armonía vocal** viene también, por sección de la letra (el segundo estribillo, por ejemplo), con el nivel y el lugar de cada voz. Importada sin su audio, la armonía se añade al renderizar la toma. Importada con él, la armonía está en ese audio, así que una armonía nueva vuelve a renderizar la toma en lugar de ponerse encima.

### Una imagen para cada toma {#a-picture-for-each-take}

Cada toma nueva recibe una imagen de la canción.

- **Dónde se muestra:** tenue detrás de la tarjeta de la toma, en lo alto del panel de la toma cuando la eliges, y detrás del editor cuando la toma está abierta allí.
- **Cuándo se hace:** dibujada en este PC, espera a que no se esté haciendo ninguna canción, así que nunca retrasa un plan ni un renderizado, y aparece poco después de que la canción termine. Dibujada por un LLM externo, se hace mientras la toma se renderiza.
- **Cómo se hace,** en dos pasos: el título, el estilo y las primeras palabras de la toma se convierten en una **descripción** de una imagen, luego un modelo de imagen la **dibuja** sobre blanco, y el blanco se quita, dejando la imagen con fondo transparente.
- **Una toma hecha dentro de otra** (Probar más, Variaciones, Checkpoints) muestra la imagen de la toma en la que está en lugar de tener una propia.
- Un modelo de imagen no dibuja un grupo ni una persona reales, así que la descripción deja fuera los nombres; y las letras propias de la imagen se mantienen suaves, para que no compitan con las de la tarjeta.

#### Dos formas de dibujar: FLUX.2 klein en este PC, o un LLM externo {#two-ways-to-draw-flux-2-klein-on-this-pc-or-an-external-llm}

Las imágenes necesitan algo que sepa dibujar. Hay dos, y puedes tener uno, los dos o ninguno.

| | FLUX.2 klein, en este PC | El modelo de imagen de tu LLM externo |
|---|---|---|
| Qué es | un modelo de imagen pequeño que funciona en el motor, junto a YuE2 | el propio modelo de imagen del proveedor, como el de Gemini |
| Cuánto cuesta | nada; unos 8 GB de disco | cada imagen es una petición al proveedor, que puede cobrarse |
| Qué sale del PC | nada: la descripción la escribe Gemma en este PC, o se hace a partir de la propia toma | el título, el estilo y las primeras palabras de la toma, y la descripción |
| Cuándo funciona | en la GPU cuando no se está haciendo ninguna canción: después de tu canción, nunca en su camino | junto a los renders, mientras se ejecutan |
| Qué configuras | una opción de instalación | el LLM externo en Configuración, con un proveedor que ofrezca un modelo de imagen |

**Para dibujar en este PC, instala FLUX.2 klein.**

- **Windows:** marca **FLUX.2 [klein]** en la página de componentes del instalador. No está marcado
  a menos que lo elijas. Una aplicación instalada recibe la misma página al actualizarse, o vuelve a ejecutar el instalador
  desde la página de la versión: la casilla se recuerda después, y una actualización nunca lo descarga dos veces. Son
  tres archivos, unos 8 GB en total.
- **Mac:** responde que sí cuando lo pregunte la ventana de configuración, o cierra Yeufonic y ejecuta `setup.sh --pictures`.
- **Linux:** elige **FLUX.2 klein 4B** durante la configuración (o ejecuta `yeufonic setup --picture-model 4b`).
- **Docker:** ejecuta `sh scripts/fetch-models.sh --pictures`, que pone los tres archivos en `models/`
  (`diffusion_models`, `text_encoders` y `vae`) y comprueba cada uno, y luego reinicia la aplicación con
  `docker compose restart app` para que los encuentre.

**Instalar modelos de imagen opcionales manualmente (FLUX.2 klein 9B y FLUX 3 klein).** Yeufonic nunca descarga automáticamente modelos FLUX con acceso restringido o licencia no comercial; descarga sus archivos una vez y colócalos en tu carpeta de modelos. Instala primero **FLUX.2 klein 4B** (arriba): ambos modelos comparten su VAE (`flux2-vae.safetensors`) y, en `yue2.cpp`, ese paso también configura el servidor de imágenes.

Dónde está la carpeta de modelos (tanto **ComfyUI** como **yue2.cpp** leen exactamente la misma carpeta en cada plataforma):

| Plataforma | Carpeta de modelos | Cómo reiniciar Yeufonic tras copiarlos |
|---|---|---|
| **Windows** | `%LOCALAPPDATA%\Programs\Yeufonic\engine\ComfyUI\models\` (o `<carpeta de instalación>\engine\ComfyUI\models\`) | Haz clic derecho en el icono de Yeufonic en la bandeja del sistema → **Salir**, y vuelve a abrir Yeufonic |
| **Linux** | `~/.local/share/yeufonic/engine/ComfyUI/models/` (o `$YEUFONIC_HOME/engine/ComfyUI/models/`) | Ejecuta `yeufonic stop` y luego `yeufonic start` (o cierra y vuelve a abrir desde el menú de aplicaciones) |
| **Mac** | `~/Library/Application Support/Yeufonic/engine/ComfyUI/models/` | Cierra Yeufonic (`⌘Q`) y vuelve a abrirlo |
| **Docker** | `models/` dentro de tu carpeta de Yeufonic | Ejecuta `docker compose restart app` |

Dentro de esa carpeta de modelos, coloca los modelos de imagen en `diffusion_models/` y los codificadores de texto en `text_encoders/` (crea la subcarpeta si aún no existe). Conserva cada nombre de archivo **exactamente como se descargó**: Yeufonic detecta cada modelo solo por esos nombres exactos.

**FLUX.2 klein 9B, si tienes la tarjeta gráfica adecuada.** klein viene en una versión más grande y con más detalle (especialmente en manos y rostros), pensada para tarjetas con más memoria de vídeo. Sus archivos están restringidos en Hugging Face bajo la **licencia no comercial** de Black Forest Labs.

- **Disco:** unos 18 GB para el par habitual de ComfyUI (modelo FP8 + codificador FP8; 16 GB con FP4), o unos 14,4 GB con yue2.cpp (modelo FP8 + codificador GGUF Q4_K_M), además de los archivos de 4B. Necesita el VAE de 4B (`vae/flux2-vae.safetensors`), así que instala primero 4B.
- **Memoria de vídeo:** funciona en una tarjeta de 16 GB, aunque ocupa casi toda mientras dibuja. Las imágenes esperan a que termine cualquier canción; con menos memoria sigue funcionando más lento, donde 4B es mejor opción.
- **Motor:** tanto ComfyUI como yue2.cpp (cada uno usa su propio codificador de texto abajo).

1. **Descarga el modelo en `diffusion_models/`:** inicia sesión en Hugging Face, acepta la licencia en [black-forest-labs/FLUX.2-klein-9b-fp8](https://huggingface.co/black-forest-labs/FLUX.2-klein-9b-fp8) y descarga `flux-2-klein-9b-fp8.safetensors` (9,4 GB, para NVIDIA en ComfyUI o yue2.cpp). En Mac, descarga `flux-2-klein-9b.safetensors` de precisión completa desde [black-forest-labs/FLUX.2-klein-9B](https://huggingface.co/black-forest-labs/FLUX.2-klein-9B).
2. **Descarga su codificador de texto en `text_encoders/`:**
   - **Con ComfyUI:** desde [Comfy-Org/Flux-2-Klein-9B](https://huggingface.co/Comfy-Org/Flux-2-Klein-9B/tree/main/split_files/text_encoders) (sin iniciar sesión), descarga `qwen_3_8b_fp8mixed.safetensors` (8,7 GB, opción habitual para NVIDIA), `qwen_3_8b_fp4mixed.safetensors` (6,8 GB, más pequeño) o `qwen_3_8b.safetensors` (16,4 GB, precisión completa para Mac).
   - **Con yue2.cpp (Windows, Linux o Docker):** el servidor de imágenes no puede leer los codificadores FP8/FP4 de ComfyUI; descarga `Qwen3-8B-Q4_K_M.gguf` (5,0 GB, recomendado) o `Qwen3-8B-Q8_0.gguf` (8,7 GB) desde [unsloth/Qwen3-8B-GGUF](https://huggingface.co/unsloth/Qwen3-8B-GGUF).
3. **Reinicia Yeufonic y selecciónalo:** reinicia Yeufonic según la tabla anterior, abre **Ajustes → Imágenes de tomas: modelo** y elige *FLUX.2 klein 9B*. La nota de la imagen en el editor indicará *drawn by FLUX.2 klein 9B on this PC*.

**FLUX 3 klein, para rotulación y tarjetas de 12 GB o más.** FLUX 3 Image Klein de Black Forest Labs dibuja a partir de una descripción completa de la escena (como las que genera Gemma o el LLM externo) y rotula texto con nitidez, ideal para **Título de la canción en la imagen**. Sus pesos están bajo la **FLUX Kommunity License** (uso no comercial y uso comercial de las imágenes generadas por debajo del límite de ingresos de la licencia; léela antes de usarla).

- **Disco:** unos 11 GB para el par int8 de ComfyUI, o unos 8,7 GB para el par GGUF Q8_0 de yue2.cpp (menos con cuantizaciones menores), además de los archivos de 4B. Necesita el VAE de 4B (`vae/flux2-vae.safetensors`), así que instala primero 4B.
- **Memoria de vídeo:** unos 11 GB en ComfyUI, o unos 7–10 GB en yue2.cpp según el tamaño del GGUF. Usa 16 pasos (frente a 4 en FLUX.2 klein), por lo que cada imagen tarda un poco más.
- **Motor:** tanto ComfyUI como yue2.cpp. ComfyUI usa los archivos safetensors de abajo; yue2.cpp usa archivos GGUF.

1. **Con ComfyUI (Windows, Linux, Mac o Docker):**
   - Inicia sesión en Hugging Face y acepta la licencia en [black-forest-labs/flux-3-image-klein-comfy](https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy).
   - **Modelo en `diffusion_models/`:** `flux3-image-klein-int8-convrot.safetensors` (5,8 GB, opción habitual para NVIDIA), `flux3-image-klein-nvfp4.safetensors` (5,3 GB, para RTX serie 50) o `flux3-image-klein-bf16.safetensors` (11,1 GB, precisión completa para Mac).
   - **Codificador de texto en `text_encoders/`:** `qwen3vl_4b_int8_convrot.safetensors` (4,9 GB, para NVIDIA) o `qwen3vl_4b_bf16.safetensors` (8,9 GB, para Mac).
2. **Con yue2.cpp (Windows, Linux o Docker):** el servidor de imágenes no puede leer el modelo int8 de ComfyUI; descarga en su lugar los archivos GGUF sin restricción de acceso. También puedes descargarlos automáticamente con el asistente de Yeufonic (**Docker:** `sh scripts/fetch-models.sh --cpp --flux3`; **Linux:** `yeufonic setup --engine yue2cpp --picture-model flux3`; **Windows:** `setup.ps1 -InstallDir <carpeta de instalación> -Engine yue2cpp -Flux3`):
   - **Modelo en `diffusion_models/`:** `flux3-image-klein-Q8_0.gguf` (6,2 GB, recomendado) desde [leejet/flux-3-image-klein-GGUF](https://huggingface.co/leejet/flux-3-image-klein-GGUF) (`flux3-image-klein-Q6_K.gguf`, `Q5_K`, `Q4_K` y `Q4_0` también funcionan en tarjetas más pequeñas).
   - **Codificador de texto en `text_encoders/`:** `Qwen3VL-4B-Instruct-Q4_K_M.gguf` (2,5 GB, recomendado) desde [Qwen/Qwen3-VL-4B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct-GGUF) (`Qwen3VL-4B-Instruct-Q8_0.gguf`, 4,3 GB, o `Qwen3-VL-4B-Instruct-*.gguf` desde [unsloth/Qwen3-VL-4B-Instruct-GGUF](https://huggingface.co/unsloth/Qwen3-VL-4B-Instruct-GGUF) también funcionan). Si ya tienes `qwen3vl_4b_int8_convrot.safetensors` de ComfyUI (de FLUX 3 o FIBO 2.0), el servidor también puede usarlo, aunque el GGUF Q4 consume menos memoria.
3. **Reinicia Yeufonic y selecciónalo:** reinicia Yeufonic según la tabla anterior, abre **Ajustes → Imágenes de tomas: modelo** y elige *FLUX 3 klein*. La nota de la imagen en el editor indicará *drawn by FLUX 3 klein on this PC*.

**FIBO 2.0, para el aspecto de una fotografía y una tarjeta de 16 GB.** FIBO 2.0 de Bria dibuja lo más parecido a una
fotografía real de las fundas de disco en las que se inspiran las imágenes: detalles más nítidos, una profundidad de
campo natural, los colores de la película y más de lo que pide la descripción. Es una opción de instalación opcional
(no viene marcada por defecto). **Su licencia es CC BY-NC 4.0: solo uso no comercial.** La licencia de FLUX 3 permite
a quien está por debajo de su límite de ingresos usar comercialmente lo que dibuja; con FIBO, cualquier uso comercial,
incluida la portada de una canción que vendas, necesita un acuerdo con Bria. Lee la licencia antes de usarlo.

- **Para instalarlo:**
  - **Windows:** marca **FIBO 2.0 (take pictures)** en la página de componentes del instalador (o ejecuta `setup.ps1 -Fibo`).
  - **Linux:** elige **FIBO 2.0** cuando lo pregunte `yeufonic setup` (o ejecuta `yeufonic setup --picture-model fibo2`).
  - **Mac:** responde que sí cuando la configuración pregunte por FIBO 2.0, o ejecuta `setup.sh --fibo` (precisión completa BF16, ~28 GB, requiere 32 GB+ de memoria).
  - **Docker:** ejecuta `sh scripts/fetch-models.sh --fibo` y luego `docker compose restart app`.
- **Disco:** unos 15,6 GB en NVIDIA (modelo, complemento turbo, codificador de texto Qwen3-VL y VAE de FLUX.2 — unos 10,4 GB si el codificador de FLUX 3 y el VAE del 4B ya están instalados). Unos 28 GB en precisión completa en un Mac.
- **Memoria de vídeo:** unos 12,5 GB mientras dibuja, así que una tarjeta de 16 GB. Una tarjeta más pequeña descarga una
  parte, lo que es mucho más lento.
- **Tiempo:** con el complemento turbo, más o menos lo mismo que FLUX 3. Sin él, FIBO dibuja con sus propios ajustes,
  unas ocho veces más.
- **La funda:** dibujada por FIBO, el borde alrededor de la fotografía no tiene la fina línea oscura, que FIBO dibujaba
  como barras gruesas y un recuadro alrededor del título.
- **Motor:** solo el motor ComfyUI.

1. **El modelo,** de [Comfy-Org/Fibo-2.0](https://huggingface.co/Comfy-Org/Fibo-2.0), sin iniciar sesión, en la carpeta
   `diffusion_models`: `fibo2_dev_int8_convrot.safetensors` (8,4 GB, la opción habitual en una tarjeta NVIDIA) o
   `fibo2_dev_bf16.safetensors` (16,5 GB, precisión completa, para un Mac).
2. **Su complemento turbo,** de la misma página, en la carpeta `loras`:
   `fibo_2.0_turbo_lora_avg_rank_270_bf16.safetensors` (2 GB). No es un LoRA de estilo y no se ofrece como tal.
3. **Su codificador de texto,** si FLUX 3 no está instalado: `qwen3vl_4b_int8_convrot.safetensors` (4,9 GB) o
   `qwen3vl_4b_bf16.safetensors` (8,9 GB, para un Mac), de la misma página, en la carpeta `text_encoders`.
4. **Deja que la app los vea, y elígelo:** reinicia Yeufonic (con Docker, `docker compose restart app`) y después pon
   **Imágenes de las tomas: modelo** en Ajustes en *FIBO 2.0*. La nota de la imagen en el editor dice *drawn by
   FIBO 2.0 on this PC*.

**Para dibujar con un LLM externo,** abre Configuración y pon **LLM para escribir letras y etiquetas de estilo** en el
[LLM externo](#external-llm), con su **URL de la API**, su **clave de API** y su **modelo**, como para las letras. El proveedor debe tener un modelo
de imagen: Gemini lo tiene (se usa `gemini-3.1-flash-image` salvo que nombres otro), y a un proveedor compatible con OpenAI
se le pide `gpt-image-1`. La aplicación pide al proveedor su lista de modelos, en segundo plano,
al arrancar, cuando cambian estos ajustes y cada pocas horas, y solo dibuja allí cuando la lista
tiene el modelo de imagen.

Sin ninguno de los dos, **Imágenes de las tomas** en Configuración dice **Sin imágenes: el fondo por defecto**, con una línea sobre cómo
tenerlas, y la opción de hacerlas no se puede elegir.
Configura cualquiera de los dos y se activan: a partir de entonces se hacen imágenes para las tomas que crees.

#### Gestionar las imágenes en Configuración {#managing-pictures-in-settings}

| Ajuste | Hace |
|---|---|
| **Imágenes de las tomas** | *Hacer una para cada toma nueva* (por defecto cuando algo puede dibujar), o *Solo cuando se pida*, donde una toma mantiene el fondo por defecto hasta que hagas una desde su cuadrado o el botón Imagen del editor. Los ajustes de abajo dan forma a una imagen hecha de cualquiera de las dos maneras. Es *Sin imágenes* mientras nada aquí pueda dibujar. |
| **Imágenes de las tomas: dibujadas por** | *Este PC si klein está instalado, si no el LLM externo* (por defecto), *Este PC (el modelo de abajo)* o *El modelo de imagen del LLM externo*. Qué klein dibuja en este PC (FLUX.2 klein 4B o 9B, o FLUX 3 klein) se elige en **modelo**. FIBO 2.0 también se elige ahí. |
| **Imágenes de las tomas: modelo** | *FLUX.2 klein 4B* (por defecto), *FLUX.2 klein 9B*, *FLUX 3 klein*, *FIBO 2.0*, o *9B donde estén instalados sus archivos, si no 4B*. Solo para imágenes dibujadas en este PC. El 9B y FLUX 3 nunca se instalan por ti; *FIBO 2.0* es una opción de instalación (solo para uso no comercial): consulta [FLUX.2 klein 9B y FLUX 3 klein](#two-ways-to-draw-flux-2-klein-on-this-pc-or-an-external-llm) más arriba. Si el pedido no está, dibuja otro, y Configuración dice cuál. |
| **Imágenes de las tomas: descritas por** | quién escribe el prompt de imagen, a partir del título de la toma, el estilo artístico de abajo, su estilo y su letra (hasta 50 líneas). *Gemma local si está instalado, si no la propia toma* (por defecto), dibuje quien dibuje. *Gemma local*: escrito en este PC; necesita la opción Borradores de letra. *A partir de la propia toma*: sin LLM; una descripción hecha con el título, el estilo y las primeras palabras de la toma, la más rápida, y no se envía nada. O el *LLM externo*, una petición por imagen; cuando no está disponible, o pasas a LLM locales para la sesión, Gemma las escribe en su lugar si está instalado. |
| **Imágenes de las tomas: estilo artístico** | cómo debe verse la imagen, dado al LLM que escribe el prompt de imagen (atenuado cuando la toma se describe a sí misma). Por defecto un diseño abstracto y surrealista al estilo de las portadas de los años setenta y ochenta, sin texto ni personas. Cuando escribes un estilo artístico personalizado, se omiten las instrucciones integradas de Hipgnosis y de desgaste de vinilo para que tu estilo guíe toda la imagen. Vaciado, vuelve al valor por defecto. |
| **Imágenes de las tomas: tu propio prompt** | palabras para el prompt de imagen de cada imagen, como *salt marsh, overcast*, hasta 512 caracteres. Vacío (por defecto): ninguna. |
| **Imágenes de tomas: cómo se usa tu prompt** | cómo se emplea **tu propio prompt**: *Prefijo* (por defecto, antepuesto al prompt del LLM) o *Reemplazar* (enviado directamente al modelo de imagen tal cual está escrito, omitiendo el LLM, el estilo artístico y el desgaste). |
| **Imágenes de las tomas: título de la canción en la imagen** | *No* (por defecto) o *Sí*: el título de la canción se rotula en negrita en la portada, en mayúsculas o minúsculas, tal como lo escribiste, incluso cuando es el nombre de un artista (la imagen en sí se sigue describiendo sin él). Casi siempre la imagen va enmarcada por una fina línea oscura dentro de un borde blanco roto, como en muchas portadas de los setenta, con el título centrado en una banda más ancha arriba o abajo. Más o menos una de cada cinco no tiene borde: el título va sobre la imagen, en una esquina o centrado arriba o abajo, en un color apagado sacado de la imagen, y se pide al LLM que deje esa parte de la imagen despejada para él. Todo esto se elige al azar para cada imagen. FLUX.2 klein puede escribirlo con alguna errata. Solo cuando un LLM escribe el prompt de imagen. |
| **Imágenes de las tomas: modelo de imagen** | cuál de los modelos del proveedor dibuja. Solo para imágenes dibujadas por el LLM externo (elígelo en **Dibujado por**; atenuado si no), y vacío para el habitual del proveedor, que es casi siempre lo que quieres. |

Así que con FLUX.2 klein instalado y los ajustes como vienen, las imágenes se hacen enteramente en este PC, incluso
cuando el LLM externo escribe tus letras: Gemma escribe cada prompt de imagen donde están instalados los Borradores de letra, y
sin él la descripción se hace a partir de la propia toma, sin LLM, lo que no lleva tiempo. Elige *El modelo de imagen del
LLM externo* para que las dibuje el proveedor, o pon **descrito por** en *A partir de la propia toma* para las
imágenes más rápidas, o en *LLM externo* (una petición por imagen).

#### La imagen de una toma en el editor {#a-take-s-picture-in-the-editor}

El icono **Imagen** en la fila superior de la ventana del editor, junto a los demás botones de la toma, muestra la imagen con dos opciones:

- **Hacer una imagen nueva** la vuelve a hacer en segundo plano.
  - **Hacer una imagen nueva con un prompt nuevo**, junto a ella aquí, bajo la imagen completa, en el menú de imagen del visualizador y en una tarjeta sin imagen, usa por defecto **Dibujar este prompt directamente** (enviado tal cual al modelo de imagen, omitiendo el LLM, el estilo artístico y el prompt de Configuración), con un interruptor para **Usar como estilo artístico** en su lugar (empleado en vez de *Imágenes de las tomas: estilo artístico* de Configuración solo para esta imagen, sin cambiar la Configuración).
- **Usar el fondo por defecto** la quita para siempre: no se vuelve a hacer ninguna imagen para esa toma salvo que la pidas. La imagen que tenía se queda entre las portadas anteriores de la toma, para poder recuperarla.

Haz clic en la imagen allí para verla entera, tan grande como permite la ventana; un clic en cualquier sitio o Escape la quita y deja el editor como estaba. La imagen entera tiene las mismas dos opciones debajo: elige allí **Hacer una imagen nueva** y la imagen se queda mientras se hace la nueva, con lo que está pasando entre los botones, y luego cambia a la nueva cuando está lista.

En la tarjeta de una toma, el cuadrado de arriba a la izquierda muestra la imagen cuando pasas el puntero por encima. Una toma sin imagen ofrece ahí **Hacer una imagen nueva**, donde este PC puede hacer imágenes.

#### El estudio de artwork {#the-artwork-studio}

El estudio de artwork da forma a la imagen de una toma: a partir de qué se dibuja, el texto que lleva encima, quién la dibuja y las imágenes anteriores de la toma. Ábrelo con **A** sobre una toma elegida, con **Estudio de artwork (A)** en el menú Imagen del editor o con **Afinar (A)** bajo la imagen de una tarjeta. **A**, Esc, × o un clic fuera lo cierra. Si has puesto texto en la portada y no lo has guardado, pregunta antes. Esc en un cuadro de texto solo sale del cuadro.

La imagen ocupa el centro de la ventana. Haz clic en ella para verla entera; mientras tenga texto sin guardar, la vista completa la muestra como el estudio. La insignia junto al nombre de la toma dice cómo está la portada: **Listo** tal como se hizo o se subió, **Editada** con texto guardado, **Heredada** de la toma que la contiene, **Predeterminado** para el fondo por defecto, **Vacía** si aún no hay ninguna. Arriba, **Subir** convierte un archivo de imagen en la portada, **Descargar** guarda la portada tal como la ves en PNG, y **Fondo por defecto** quita la imagen de la toma.

La pestaña **Prompt** dice a partir de qué se dibuja la imagen, de una de dos maneras:

- **Guiado** construye el prompt por ti:
  - **Estilo Hipgnosis por defecto** dibuja en el estilo de funda de disco de la app, o en el tuyo si Configuración tiene uno (la pestaña muestra cuál). Desactívalo para escribir **Tu estilo artístico**, o déjalo vacío y la imagen sigue solo a la canción.
  - **Dejar que el título inspire la imagen**, **Incluir el estilo de la canción** e **Incluir la letra** eligen de qué se hace la descripción.
  - **Indicaciones visuales adicionales** añade detalles tuyos: una paleta, un ángulo de cámara, objetos.
  - **Redactar el prompt para revisarlo y editarlo** escribe el prompt sin dibujarlo y lo pasa a Directo, para cambiarlo antes de dibujar.
- **Directo** envía tu prompt al modelo de imagen tal cual. **Redactar desde la toma** escribe uno para empezar, **Cargar el último** recupera el prompt de la imagen actual, y **Vaciar** vacía el cuadro. Cada uno se puede deshacer.

Debajo de ambos, **Rotulado por el modelo de imagen** pide al modelo que dibuje un título en la imagen, donde elijas, con las palabras que des. El modelo dibuja las letras, así que pueden salir mal escritas: para palabras exactas, usa la pestaña Texto. **Desgaste de funda** da a la imagen el aspecto de una funda de disco gastada. Guiado tiene además **Auto**, gastada cuando la canción suena a disco viejo; Directo solo tiene Desactivado y Activado, ya que tu prompt se usa tal cual.

La pestaña **Texto** pone texto sobre la imagen sin volver a dibujarla. Sus pestañas tienen el **Título** y la línea **Artista**, y **+** añade más líneas; da a cada una fuente, tamaño, espaciado, color, sombra, contorno y fondo. Los **Diseños rápidos** colocan las dos líneas por ti (Clásico, Franja de funda, Mínimo; Vaciar quita el texto), cada uno se puede deshacer, y al volver a un diseño lo encuentras como lo dejaste. Una línea Título o Artista vacía ofrece el título de la toma o el último artista que escribiste; haz clic en ella para usarlo y edítalo desde ahí. Arrastra el texto sobre la imagen, o elige uno de los nueve puntos de anclaje. **Borde de funda** enmarca la imagen en una funda blanco roto de los 70 o en un marco de galería oscuro. Encima de la imagen, **Con texto** e **Imagen limpia** cambian entre las dos. Cada cambio pasa a la portada en cuanto lo haces; la imagen limpia y el diseño se conservan, así que el texto se puede volver a cambiar o quitar con **Volver a la imagen limpia**. En una toma sin imagen, el texto se guarda como diseño y va sobre la imagen cuando se crea o se sube una. Con **Imagen limpia**, **Descargar** guarda la imagen sin el texto. **Usar en otras tomas…** pone este texto en las otras tomas del espacio que marques, cada una con su propio título. A las tomas sin marcar se les quita el texto, tras preguntar; **Todos** y **Ninguno** marcan o desmarcan todas.

Una imagen nueva recibe el texto que tenías en el estudio; quítalo en la pestaña Texto si quieres la imagen sin texto.

La pestaña **Modelo** elige quién escribe el prompt y quién dibuja, para esta imagen: **Redactor de prompts (LLM)**, **Generador de imágenes**, el modelo de dibujo local o el modelo de imagen externo, y una **Semilla**. Una semilla que escribas se usa en cada imagen hasta que la borres: el mismo prompt da entonces la misma imagen, como recuerda la línea bajo **Generar artwork**. **Última** vuelve a poner la semilla de la imagen actual. **Recortar el borde blanco liso** quita los márgenes blancos uniformes de un recorte. **Hacer de esto el valor por defecto para cada toma** guarda en Configuración el redactor de prompts, el generador de imágenes y los modelos.

**Generar artwork** dibuja una imagen nueva con todo esto. Cuando nada puede dibujar, la línea de debajo dice por qué.

**Portadas anteriores**, abajo, guarda las imágenes anteriores de la toma, la más reciente primero. Señala una para verla más grande, y haz clic en ella para volver a hacerla la portada: la que sustituye se une a las demás, con su texto guardado aún editable. La × quita una, con unos segundos para deshacerlo. Se guardan hasta doce; a partir de ahí, la más antigua se va. Una imagen nueva, una subida, una portada restaurada y **Fondo por defecto** guardan todos aquí la portada que sustituyen.

### Comparar tomas {#comparing-takes}

Marca de dos a seis tomas y pulsa **Comparar** (aparece junto a Seleccionar todo en cuanto hay dos marcadas, y espera a las tomas que aún se renderizan). Las tomas se apilan en una ventana sobre una posición compartida:

- Pulsa **1** a **6**, o haz clic en una, para cambiar: sigue desde el mismo momento de la canción, sonando o en pausa.
- La **barra espaciadora** reproduce y pausa, y las flechas avanzan 5 segundos.
- La estrella marca la que prefieres.
- **Igualar el volumen** baja las tomas más fuertes al nivel de la más baja, ya que una toma más fuerte tiende a sonar mejor.
- **Ocultar nombres** baraja las tomas y las llama Toma A, B, C para una escucha a ciegas.
- Cada toma se carga entera antes de que **Reproducir** esté listo, así que el cambio es instantáneo, sin hueco.

### El reproductor {#the-player}

La barra del reproductor permanece visible en la parte inferior en la biblioteca, listas, el editor y Jam: abrir o cerrar el editor o Jam nunca detiene la reproducción. Haz clic o arrastra en la forma de onda para desplazarte. Anterior y siguiente recorren las tarjetas en el orden mostrado (o los pases del historial cuando Jam está abierto).

**Reproducir mientras se renderiza.** Una canción nueva, o una pasada de Jam, empieza a sonar mientras el resto aún se está creando, así que puedes detener la que no te guste sin esperar a que termine. Si ya está sonando otra cosa, sigue sonando, y la canción nueva espera con **Reproducir** en su tarjeta. Puedes moverte por la parte que ya está hecha, y su duración es una estimación (~) hasta que termina. Se desactiva en **Configuración**, en **Audio, tomas y stems**. La voz grabada y la armonía vocal se añaden al final, así que las oyes cuando la canción está terminada.

**Ir a lo que está sonando.** Hacer clic en el enlace del título abajo a la izquierda siempre te lleva directamente a la toma que está sonando en su espacio (cerrando el editor o Jam si están abiertos), o vuelve a abrir la página de Jam donde se creó el pase en reproducción. Mientras suena audio, el enlace pulsa suavemente para indicar que se puede hacer clic.

**Repetir una parte.** Pulsa **A–B** al principio de una parte, como un estribillo, y otra vez al final: la parte se sombrea en la forma de onda y suena una y otra vez. Pulsa **A–B** una vez más para soltarla. Otra toma empieza sin ninguna parte marcada.

**C, J y A.** Cuando eliges una toma, **C**, **J** y **A** aparecen abajo a la izquierda junto a **?**, **M** y **V**: **C** activa o desactiva un clic de caja china en directo con seguimiento de pulso sobre la reproducción (siguiendo el pulso real del audio en la CPU, con **Volumen de la pista de clic** del 20 % al 200 % en Configuración, en Audio, tomas y stems), **J** abre la toma en Jam y **A** en su estudio de arte, como las teclas. **C** se ilumina mientras el clic está activo, **J** cuando la toma tiene pasadas de Jam y **A** cuando tiene imagen.

**Cómo suena el clic.** Todos los clics suenan igual. **Acentos de la pista de clic**, en el mismo grupo de Ajustes, da al primer tiempo de cada compás un clic más agudo; los compases se detectan sin conocer el compás de la canción, así que pueden caer en el lugar equivocado. **Clics por tiempo** en dos añade un clic a mitad de camino entre cada par de tiempos, para una canción lenta o un pulso detectado a media velocidad. Ambos se aplican también a una pista de clic guardada.

**Fundido de salida.** Cuando una toma se corta de golpe, pulsa el botón de fundido a la derecha del reproductor: la toma se funde en sus últimos segundos, con la duración fijada en Ajustes → Audio, tomas y stems (**Duración del fundido final**). Se abre una ventanita para cambiar la duración, o desmarca **Fundido** para quitarlo. Cada toma guarda el suyo. No se escribe nada en el audio de la toma: oyes el fundido al reproducir, y un archivo guardado como FLAC, WAV, MP3, vídeo o para un DAW lo lleva.

| Tecla | Hace |
|---|---|
| Espacio | reproducir o pausar |
| Izquierda, Derecha | retroceder o avanzar cinco segundos |
| Mayús+Izquierda, Mayús+Derecha | la toma anterior o siguiente; en la vista Listas, la canción anterior o siguiente de la lista |
| Arriba, Abajo | volumen |

Las teclas multimedia del sistema también funcionan. Las teclas propias de la toma están en [Atajos de teclado](#hot-keys).

### El visualizador de audio y la letra sincronizada {#the-audio-visualizer-and-synced-lyrics}

Pulsa **Visualizador** en la barra de transporte (o **V**) para abrir el escenario del visualizador a pantalla completa.

El escenario muestra visualizaciones de audio en tiempo real sincronizadas con la reproducción:

- **Modos del visualizador:** elige entre doce visualizadores en la barra superior:
  - *Yeufonic:* el propio logotipo, respirando — la baldosa brilla con los graves y se expande con el pulso, cada brazo de la horquilla es un medidor con su mitad del espectro, y el punto verde se enciende con el pulso.
  - *Cinta de onda:* dos cintas armónicas flotantes que reaccionan al sonido.
  - *Aurora boreal:* cortinas ondulantes de aurora etérea que reaccionan a medios y agudos.
  - *Nebulosa cósmica:* un campo de estrellas y una nebulosa de partículas interestelares que gira y late al ritmo.
  - *Caleidoscopio:* simetrías geométricas radiales que laten con el tempo.
  - *Rejilla neón:* un plano de alambre synthwave retrofuturista en perspectiva que ondula con las líneas de bajo.
  - *Distorsión líquida:* una superficie fluida desplazada por ondas armónicas.
  - *Enjambre de partículas:* cúmulos de partículas gravitatorios que se dispersan con los golpes de percusión.
  - *Barras de espectro hi-fi:* un analizador de espectro multibanda con picos flotantes que caen.
  - *Portada:* la imagen de la toma, en grande, con su título debajo, sobre una copia difuminada de sí misma que se mueve con la música. Una toma sin imagen muestra la escena Yeufonic hasta que se haga una.
  - *Vídeo:* el [videoclip](#music-videos) de la toma, cuando tiene uno. Una barra debajo muestra por dónde va; haz clic en ella para saltar ahí.
  - *Ninguno:* solo la imagen de la toma, quieta, sobre un fondo oscuro, o el símbolo de Yeufonic si no tiene. Nada se mueve: para un ordenador al que las demás escenas le cuestan.
- **Detrás de las escenas:** las escenas Portada, Yeufonic, Mandala, Rejilla, Líquido y Barras suenan sobre la imagen de la toma, que se mueve suavemente con la música, cuando la toma tiene una. Encima también puede moverse algo, en los colores de la imagen: *Respiración* (la imagen sola), *Rayos de luz* que giran desde el centro, *Ondas* lanzadas con el pulso, *Color a la deriva*, *Profundidad* (más copias de la imagen que giran unas contra otras) o un *Halo espectral*. Cada escena empieza con el suyo (color a la deriva detrás de Portada, el halo detrás de Mandala, rayos detrás de Rejilla, ondas detrás de Líquido, la imagen sola detrás de Yeufonic y Barras); pulsa **B** para recorrerlos, y la escena recuerda tu elección.
- **La forma de onda:** bajo las escenas Yeufonic y Portada, la forma de onda de la toma muestra cuánto ha sonado la canción; haz clic en ella para saltar ahí.
- **Portada y dinámica del vinilo:** muestra la portada de la toma al estilo Hipgnosis en una funda 3D interactiva que se inclina y gira con el puntero. Un disco de vinilo realista gira a 33⅓ RPM y sale de la funda con los golpes de bajo, con un brillo holográfico y anillos de onda expansiva que reaccionan al ritmo. Cambia de modo con el botón **Portada**: *Funda*, *Aura* (fondo difuminado) o *Desactivado*.
- **Una imagen nueva:** hacer clic en el botón de imagen arriba a la derecha, en cada escena, abre un menú con las mismas tres opciones que la vista completa (**Hacer una imagen nueva**, **Hacer una imagen nueva con un prompt nuevo** y **Usar el fondo por defecto**). Muestra el estado en directo mientras se genera, late hasta que la nueva imagen toma el relevo, funciona en pantalla completa y borra al instante la portada al restablecer el fondo por defecto.
- **Letra en pantalla:** pulsa **Shift+L** o haz clic en **Letra** para mostrar u ocultar el panel de letra independiente y desplazable. Arrástralo por la barra de arriba para apartarlo; se queda donde lo pongas, y un doble clic en la barra lo devuelve a su sitio.
- **Cinta del minirreproductor:** mientras el visualizador completo está cerrado, un minivisualizador reactivo de doble onda suena dentro de la barra de transporte inferior. Se activa o desactiva en **Configuración → Apariencia**.
- **Rack de masterización en el visualizador:** pulsa **M** en cualquier momento dentro del visualizador para abrir o cerrar el rack de masterización sobre el escenario; pulsar **Escape** cierra el rack antes de cerrar el visualizador.
- **Visualizador Karaoke y panel de letras sincronizadas:** elige **Karaoke** en la barra superior para un escenario de 3 líneas con fundido suave de entrada y salida en la línea activa, barra de progreso y cuenta atrás de 4 puntos. Funciona tanto en pistas de karaoke como en canciones y versiones con voz. Haz clic en **Sincronizar con el audio** en la barra superior derecha (o en la barra de **Letra** de la página **Editar**) para alinear de forma forzada la letra directamente con la forma de onda vocal en más de 1130 idiomas (pidiendo confirmación antes de descargar el modelo MMS-FA de 1,2 GB si aún no está instalado); si una toma tiene letra y partitura pero aún no tiene tiempos sincronizados, un botón **Emparejar letra** en la misma vista los alinea en segundo plano. Cuando existe una voz guía (de una toma de karaoke promovida desde stems, al escuchar un stem `instruments` o de la voz original de una versión karaoke), aparece un interruptor **Voz guía** en la barra superior derecha con un fader de balance tipo mesa de mezclas al pasar el cursor (33 % por defecto, doble clic para restablecer) para mezclar la voz original como referencia al cantar. En las demás escenas, el panel flotante de **Letra** también resalta y sigue la voz automáticamente.

### Listas de reproducción y favoritas {#playlists-liked-songs}

Haz clic en **Listas** en la barra superior para pasar a la vista Listas.

- **Disposición en dos columnas:** la columna izquierda lista tus listas junto a las listas de sistema fijadas, **Me gusta** y, una vez configurados los videoclips, **Vídeos**, con el número total de canciones. La columna principal muestra la cabecera de la lista activa (portada en alta resolución, título, descripción, total de canciones y duración) y la tabla de pistas.
- **Sincronización automática de favoritas:** cualquier toma marcada con estrella en la biblioteca, en cualquier espacio, aparece automáticamente en la lista de favoritas. Quitar la estrella la quita de esa lista.
- **Vídeos:** toda toma con un [videoclip](#music-videos) está en la lista **Vídeos**, que reproduce los propios vídeos. Arrastra el borde de la imagen para hacerla más grande o más pequeña, y pulsa **V** para seguir en el visualizador desde el mismo momento.
- **Añadir a una lista:** pulsa **P** o haz clic en el icono **Lista** de cualquier tarjeta para abrir el selector de listas, marcar o desmarcar la pertenencia a listas, o crear una nueva. **Escape** cierra el selector.
- **Orden y búsqueda interactivos:** haz clic en un encabezado de columna (**Título**, **Duración** o **Añadida**) para ordenar con indicador de sentido e invertir el orden con un clic, y filtra las pistas con el cuadro de búsqueda junto a **Aleatorio**.
- **Ir al espacio en la biblioteca:** haz clic en el título de una canción en la tabla de pistas para pasar al instante a la vista Biblioteca, abrir el espacio donde vive esa toma y resaltar su tarjeta.
- **Atajos en las listas:** los atajos propios de las tomas se ignoran en la vista Listas para evitar cambios involuntarios, salvo **M** (rack de masterización), que actúa sobre la pista que suena o está cargada, además de los controles de transporte habituales (**Espacio**, flechas, **?** y **L**).
- **Reproducción continua y aleatoria:** haz clic en **Reproducir** en la cabecera de la lista para escuchar desde la pista 1, o en **Aleatorio** para un orden aleatorio. La reproducción pasa automáticamente a la siguiente pista de la lista cuando termina cada canción.

### Ventanas de escritorio {#desktop-windows}

Cada editor, estudio y cuadro de diálogo de utilidades (Editor, Editor de partitura, Jam, Estudio de artwork, Refinar, Grabador, Rack de masterización, Constructor de temas personalizados, Registros del sistema, Configuración, Almacenamiento y más) se comporta como una ventana de escritorio flotante sobre la barra persistente del reproductor:

- **Mover y redimensionar:** arrastra cualquier ventana por su barra de título superior resaltada, o redimensiónala desde cualquiera de los ocho bordes y esquinas. Los espacios de trabajo de varias columnas se reorganizan automáticamente al estrecharse.
- **Acoplar y maximizar:** arrastra una ventana al borde izquierdo o derecho de la pantalla para acoplarla a media anchura, arrástrala al borde superior (o haz doble clic en su barra de título) para maximizarla sobre el reproductor, y aparta una ventana maximizada o acoplada para restaurar su tamaño anterior.
- **Controles de ventana uniformes:** cada ventana tiene tres botones circulares en su esquina superior derecha: **Minimizar** (`-` ámbar), **Maximizar / Restaurar** (`□` verde) y **Cerrar** (`×` rojo). Cuando una ventana se ha movido o redimensionado, aparece junto a ellos un pequeño icono de **Restablecer** para restaurar su colocación predeterminada; las posiciones y tamaños se recuerdan automáticamente en el almacenamiento del navegador.
- **Cambio entre varias ventanas:** varias ventanas (como **Refinar** y el **Rack de masterización**, o el **Editor** y el **Editor de partitura**) pueden permanecer abiertas a la vez. Hacer clic en cualquier parte de una ventana la trae al frente, y justo encima del reproductor aparece una barra de cambio de ventanas alineada a la izquierda siempre que haya dos o más ventanas abiertas o alguna esté minimizada (haz clic en una pestaña en segundo plano o minimizada para traerla al frente, o haz clic en la pestaña activa para minimizarla). Pulsar **M**, **R**, **J**, **A** o **L** (o hacer clic en el botón correspondiente de la barra del reproductor) trae primero al frente una ventana ya abierta en segundo plano y la cierra al volver a pulsarlo mientras está delante.

### Atajos de teclado {#hot-keys}

En la página principal, las teclas sueltas actúan sobre la **toma elegida**: la del panel izquierdo. Haz clic en su tarjeta para
elegirla. Cada tecla hace lo que hace su botón, así que una tecla que borraría pregunta antes, y una toma
que no puede hacer lo que pide una tecla (Variaciones en una toma sin partitura, por ejemplo) deja una línea en la barra
de estado que dice por qué.

| Tecla | Hace |
|---|---|
| Espacio | reproducir o pausar |
| Izquierda, Derecha | retroceder o avanzar cinco segundos |
| Mayús+Izquierda, Mayús+Derecha | la toma anterior o siguiente; en la vista Listas, la canción anterior o siguiente de la lista |
| Arriba, Abajo | volumen |
| M | abrir el rack de masterización de la toma (funciona en la biblioteca, las listas de reproducción, el editor, Jam y el visualizador); otra vez para cerrarlo |
| E | abrir la toma en el editor |
| J | abrir la toma en Jam |
| R | abrir la toma en Refinar (trae Refinar al frente si está abierto detrás de otra ventana, o lo cierra cuando está delante) |
| A | abrir el estudio de artwork de la toma; otra vez para cerrarlo |
| I | los detalles de la toma: todo aquello con lo que se hizo, en palabras, con **Copiar** |
| N | normalizar la toma, o deshacerlo si está normalizada |
| V | abrir o cerrar el visualizador |
| Shift+V | Variaciones |
| T | Probar más |
| S | poner o quitar la estrella a la toma |
| P | añadir la toma a una lista |
| D | borrar la toma, tras preguntar, como su papelera |
| L | los registros; otra vez para cerrarlos |
| Shift+L | la letra en el visualizador |
| B | en el visualizador, lo que se mueve detrás de una escena sobre la imagen de la toma |
| F | pantalla completa |
| ? | mostrar u ocultar los atajos; otra vez para cerrar |
| Escape | cerrar la ventana de delante: el rack de masterización (también sobre el visualizador o el editor), el visualizador, los registros, y después el editor o cualquier otra ventana |

Las teclas de letra no hacen nada mientras escribes en un cuadro, mientras hay una ventana abierta delante, o con Ctrl,
Alt o la tecla Windows o Comando pulsada, para que los atajos del propio navegador (Ctrl+L, Ctrl+S y los demás)
sigan funcionando. La descripción emergente de un botón nombra su tecla, como en **Variaciones (Shift+V)**. Pulsa **?** en cualquier momento para ver la lista de atajos.

Tanto el editor como Jam comparten el reproductor inferior persistente: **Espacio**, las flechas, **M** (Rack de masterización, que también funciona dentro del visualizador), **F** (pantalla completa), **V** (visualizador), **L** (registros) y **?** (atajos) funcionan allí (incluso con el rack de masterización abierto), mientras que las demás teclas de letra específicas de tomas siguen siendo solo de la página principal y nunca interfieren al escribir en un cuadro. En Jam, **Mayús+Izquierda / Mayús+Derecha** recorre los pases del historial. Con **Sync** activado, **0** y **1-9** saltan a la Semilla y a las pasadas #1-#9, y **Mayús+0-9** a las pasadas #10-#19. El piano roll tiene sus propias teclas: consulta [El piano roll](#the-piano-roll).

---

## Configuración {#settings}

Pulsa **Yeufonic** arriba a la izquierda. La configuración se guarda en el servidor, así que te sigue a cualquier
navegador y sobrevive a una reconstrucción: el formato de audio de salida para los stems y para guardar una toma, el
modelo de separación, dónde se escriben los stems, si se conservan los checkpoints de entrenamiento, y cómo se
comprueba que los instrumentales no canten.

### Almacenamiento {#storage}

**Configuración → Almacenamiento** muestra a dónde va el espacio en disco de Yeufonic y te deja recuperar parte. Entrenar un
corpus deja muchos archivos que no vuelven a hacer falta: copias hechas para el motor mientras se analizaban las canciones,
el conjunto de entrenamiento (cada canción reescrita como FLAC sin pérdida, más grande que el original), y los checkpoints
guardados por el camino. La ventana lista cada uno con su tamaño, **qué es** y **qué cuesta
quitarlo**, y quita solo lo que marques, tras una última confirmación. **Marcar los que no cuestan nada** marca
las copias que simplemente se vuelven a hacer cuando hacen falta.

Las canciones analizadas a partir de ahora guardan su voz separada como FLAC, el mismo audio en más o menos la mitad de espacio. La
ventana puede **convertir las voces WAV que ya tienes**: cada una se convierte, se comprueba que se decodifica exactamente en el mismo
audio, y solo entonces se quita el WAV. Se ejecuta en segundo plano y se puede detener.

Los checkpoints de entrenamiento merecen una segunda mirada antes de irse: cada uno es una entrada de la lista de LoRA de estilo que
puedes elegir para tomas nuevas, así que quitar los checkpoints de un corpus saca esas entradas de la lista para siempre. Su
LoRA terminado se queda y sigue funcionando. El conjunto de entrenamiento de un corpus es distinto: quitarlo deja el LoRA y sus
checkpoints en la lista, y solo volver a entrenar ese corpus lo necesita.

**Videoclips** enumera cada vídeo de cada toma, los más grandes primero, con el tamaño del vídeo y de sus planos. Marca los que quieras, o pulsa **Marcar los que no están en uso**, y luego **Quitar los vídeos**, o **Quitar sus planos** para conservar los vídeos. Un vídeo se sigue reproduciendo sin sus planos, pero ya no se pueden cambiar uno a uno. Un vídeo terminado solo se quita si lo quitas tú. La lista de arriba ofrece los planos de todos los vídeos terminados a la vez, lo que dejaron los que no se terminaron y las imágenes dibujadas para escenas que ninguna toma usa ya.

Tus tomas, canciones, LoRA terminados y modelos nunca aparecen para quitar. Las mitades de voz y acompañamiento previas a la mezcla conservadas para las tomas con voz grabada (usadas por el bus Voz del rack de masterización) se pueden recuperar aquí sin afectar a tus tomas guardadas ni a tus exportaciones con armonía vocal. Todo lo que pertenece a un corpus que se está
entrenando, exportando o analizando se muestra atenuado y no se puede tocar hasta que termine.

Debajo, **Ordenar automáticamente** elige lo que Yeufonic quita por ti: las copias de trabajo de cada canción
cuando termina su análisis (activado por defecto), el conjunto de entrenamiento cuando un LoRA se ha entrenado (desactivado por defecto; el corpus
necesita entonces otro **Exportar** antes de poder entrenar de nuevo), y los checkpoints de entrenamiento (se conservan por defecto).

Las imágenes y la caché de compilación de Docker están fuera de Yeufonic y no se cubren aquí; `docker system df` las muestra.

### El modelo YuE2 {#the-yue2-model}

YuE2 viene en dos tamaños, y una instalación tiene uno: **calidad completa**, que recomendamos, o **poca
memoria**, una copia más pequeña para tarjetas gráficas con poca memoria de vídeo. **Acerca de**, en el mismo menú,
dice cuál tienes. Se elige al instalar Yeufonic, no aquí:

- **En Windows**, vuelve a ejecutar el instalador. Su página de componentes ofrece los dos tamaños y marca los
  ya descargados. Cambiar descarga el otro la primera vez y conserva los dos, así que volver atrás
  no descarga nada.
- **Con Docker**, `sh scripts/fetch-models.sh` descarga la calidad completa y
  `sh scripts/fetch-models.sh --int8` el de poca memoria. Con los dos archivos en `models/checkpoints`, la
  aplicación usa la calidad completa salvo que `YUE2_CHECKPOINT=int8` esté en `.env`.
- **En Linux (nativo, sin Docker)**, ejecuta `yeufonic setup` de nuevo (o `yeufonic setup --int8` / `--bf16`, o `--cpp-model bf16` con yue2.cpp).

Prueba el de poca memoria si los renders son muy lentos o el motor se queda sin memoria de GPU. Entrenar un LoRA funciona
con ambos tamaños de modelo. El ajuste **Entrenamiento con el modelo de poca memoria (int8)** elige cuál: desactivado, el entrenamiento usa
el modelo de calidad completa; activado, usa el modelo con el que renderiza la aplicación. Empieza activado cuando solo está instalado el modelo de poca
memoria. El README en GitHub tiene una sección, *Choosing a model size*, con lo que cabe esperar de cada uno.

Yeufonic también puede usar el motor **yue2.cpp** en lugar de ComfyUI, para tarjetas gráficas con menos memoria,
elegido al configurarlo: en la página de componentes del instalador de Windows, o con Docker mediante
`sh scripts/fetch-models.sh --cpp`. **Acerca de** dice qué motor está funcionando, y la tarjeta de una toma qué motor la renderizó. Hace canciones, versiones e
instrumentales y transcribe grabaciones, con tus LoRA de estilo; Gemma puede redactar letras y describir imágenes
a su lado (con Docker, `--gemma`), y FLUX.2 klein dibujarlas (`--pictures`). Entrenar necesita el motor
ComfyUI: con yue2.cpp no se ofrecen los corpus ni el entrenamiento. La página
[Choosing an engine](https://github.com/yeufonic/yeufonic/blob/main/docs/ENGINES.md) en GitHub tiene la
lista completa, y cómo cambiar.

**Buscar una versión nueva** es lo único de aquí que usa internet por su cuenta: cada
cuatro horas la aplicación pregunta a yeufonic.com si ha salido una versión posterior, y lo indica con una píldora junto a la
versión arriba a la derecha. Esa píldora te da el instalador, o, para una copia Docker, los dos comandos
que la actualizan. Es una petición y nada más sale del ordenador; **No comprobar** lo
desactiva. **Buscar actualizaciones** en el menú pregunta en el acto, esté esto activado o no, y responde en
el menú: qué versión tienes, y si es la última.

Cuando hay una más nueva, el menú ofrece **Obtener x.y.z**, que descarga el instalador en una instalación de Windows o pone los dos comandos en el portapapeles para una copia Docker.

**Tema** fija el aspecto de la app. Cambia al instante, y cada navegador lo recuerda para que la página se abra con él.

| Tema | Aspecto |
|---|---|
| **Estudio** | La opción por defecto. Un oscuro cálido con ámbar. |
| **Oscuro** | El aspecto oscuro propio de la app. |
| **Claro** | Paneles claros; los paneles del rack de masterización son de plata cepillada, mientras sus mandos, ventanas de medidores e indicadores mantienen el aspecto oscuro del hardware. |
| **Como el ordenador** | Sigue el claro u oscuro de tu sistema, y cambia con él. |
| **Alto contraste** | Blanco y negro, con contornos marcados. |

La ventana de registros se queda oscura en todos los temas, como una terminal, y el rack de masterización también sigue el tema.

**Estilo de la interfaz** define el aspecto del editor y de las páginas Corpus y Voces, con cualquier tema:

- **Estudio Pizarra** (la opción por defecto) da a cada una de las tres columnas del editor un color propio y muestra Corpus y Voces como tarjetas con un cuadro de filtro: cada corpus con una barra de cuántas de sus canciones están incluidas, cada voz marcada con su origen (grabada aquí, de un corpus o importada) y si ya está entrenada.
- **Clásico** conserva el aspecto anterior de la app.

**Color de fondo**, bajo Tema, tiñe la página detrás de las tomas con un color que elijas: marca **Tinte**, luego
mueve **Tono** por la rueda de colores y **Intensidad** de un leve velo a un color intenso. La página cambia mientras
arrastras, y la elección se guarda al soltar. Las tarjetas de las tomas, los paneles y las ventanas conservan sus propios
colores, y el tema de alto contraste sigue negro.

**Temas personalizados**, bajo Tema, abre el **Constructor de temas personalizados**: parte de cualquier tema integrado,
ajusta individualmente los colores de superficie, acento, texto, borde y botón de reproducción (incluidos tintes, sombras
y degradados de superficie por color) y previsualiza tus cambios en directo en las vistas **Principal**, **Editor** y
**Jam**, reflejando 1:1 los modos Pizarra y Fondo. Los temas personalizados guardados aparecen en el selector de Tema y
pueden exportarse a JSON o importarse en otra instalación.

### LLM externo {#external-llm}

Yeufonic puede escribir borradores de letra, transcribir grabaciones, marcar las secciones de las canciones y analizar los estilos de los corpus con un LLM externo en lugar del modelo Gemma local.

Usar un LLM externo tiene dos ventajas claras:
- **Ahorra memoria de GPU:** evita cargar el modelo Gemma 4 en la VRAM de la GPU (ahorrando unos 8 GB de memoria de vídeo), dejando tu tarjeta gráfica totalmente libre para la planificación y el render de audio de YuE2.
- **Borradores y análisis más ricos:** los modelos grandes en la nube suelen redactar letras con más matices y producir etiquetas de estilo detalladas para tus corpus.

**Proveedor recomendado:** recomendamos elegir un proveedor de LLM externo cuya API no tenga facturación, si lo tienes disponible — **Google Gemini** es un buen ejemplo. La API de Gemini (a través de Google AI Studio) ofrece un nivel gratuito generoso sin facturación, admite los endpoints estándar compatibles con OpenAI (`https://generativelanguage.googleapis.com/v1beta/openai/`) y acepta audio directamente para transcribir grabaciones.

Si usas una API medida o de pago por token (como los niveles de pago de OpenAI o Anthropic), analizar un corpus entero con docenas de canciones o generar descripciones para muchas tomas puede consumir rápidamente créditos de API o activar límites de gasto. Si una API externa devuelve un error de cuota o de límite de frecuencia (HTTP 429), Yeufonic muestra un aviso y te deja pasar a modelos locales para el resto de la sesión, para que los demás trabajos sigan sin interrupción. Un proveedor sin facturación evita costes inesperados.

**Configurarlo:**
1. Abre **Yeufonic → Configuración → LLM externo y letra**.
2. Pon **LLM para escribir letras y etiquetas de estilo** en **LLM externo (API compatible con OpenAI)**.
3. Escribe la **URL de la API**, la **clave de API** y el **modelo** de tu proveedor (por ejemplo, el modelo `gemini-2.5-flash` o `gemini-1.5-flash` con la URL base compatible con OpenAI de Google Gemini `https://generativelanguage.googleapis.com/v1beta/openai/`).
4. Haz clic en **Probar la conexión con el LLM** para comprobar tus credenciales.
5. Si el modelo elegido admite entrada de audio (como Gemini), también puedes poner **Letra a partir de una grabación** en **LLM externo** para que escuche las voces separadas.

---

## Usar Yeufonic desde un agente de IA (MCP) {#using-yeufonic-from-an-ai-agent-mcp}

Yeufonic puede funcionar como **servidor MCP**. Eso permite que un agente de IA en el mismo ordenador, como Claude Code o Cursor, lo use por ti:
pedir una canción, una versión o un instrumental, esperarlo, reproducirlo, probarlo de otra manera, darle una imagen, ponerlo en una lista y
ordenar la biblioteca, todo con tus propias palabras («haz un instrumental EDM de un minuto en el espacio EDM y reprodúcelo»). El agente hace lo que hace la página, por las mismas rutas, así que una toma que empieza es una
toma corriente de tu biblioteca.

### Configurarlo {#setting-it-up}

1. **Actívalo.** Abre Configuración y pon **Servidor MCP** en **Activado**. Está desactivado por defecto, porque una petición puede iniciar trabajo en la GPU.
2. **Conecta tu agente** a la dirección de la aplicación con `/mcp` al final: la dirección en la que abres Yeufonic, por ejemplo
   `http://localhost:8090/mcp`. En Claude Code:

   ```
   claude mcp add --transport http yeufonic http://localhost:8090/mcp
   ```

   Otros clientes toman la misma dirección como servidor HTTP. Los que leen un archivo de configuración suelen querer algo como
   `{"mcpServers": {"yeufonic": {"url": "http://localhost:8090/mcp"}}}`. No hace falta inicio de sesión ni clave.
3. **Pide.** Arranca tu agente desde cualquier carpeta y describe lo que quieres.

**¿Qué dirección?** Es la dirección en la que abres Yeufonic, con `/mcp` al final.
- **Docker:** `http://localhost:8090/mcp`.
- **La instalación de Windows:** el puerto de la aplicación está en `settings.ini` (`app_port`, 8090 salvo que lo cambiaras, por ejemplo para funcionar junto a
  una copia Docker). Con `app_port = 8091` es `http://localhost:8091/mcp`.
- **Agente en WSL, aplicación en Windows:** esto no conecta. La aplicación de Windows solo escucha en la dirección de bucle local propia de Windows, a la que WSL no puede
  llegar (Docker dentro de WSL va bien, porque también está en WSL). Ejecuta el agente desde Windows (PowerShell o la versión de Windows de
  tu agente), o activa la red en espejo de WSL (`networkingMode=mirrored` bajo `[wsl2]` en `.wslconfig`, y luego `wsl --shutdown`),
  que hace que `localhost` sea el mismo en ambos lados.

Si tu agente dice que el servidor **necesita autenticación**, casi siempre es porque el ajuste sigue desactivado: actívalo, y luego
vuelve a conectar el agente (en Claude Code, `/mcp`). Vuelve a conectar también después de reiniciar Yeufonic, porque un reinicio corta la conexión.

### Qué puedes pedir {#what-you-can-ask-for}

| Pide | Qué pasa |
|---|---|
| «Lista mis últimas tomas», «muestra las tomas del espacio EDM» | Lista las tomas, las más recientes primero, con un id corto, cuándo se hizo cada una, su duración y su estilo |
| «Haz un instrumental de un minuto en estilo synthwave» | Planifica y renderiza un instrumental. Se pueden nombrar una duración, un espacio y una [LoRA de estilo](#style-loras) |
| «Haz una canción en estilo folk con esta letra» | Lo mismo para una canción, a partir de la letra que des |
| «…con armonía atrevida, interpretación ajustada, en fa sostenido, a 100 BPM» | Cualquier ajuste de una toma nueva con los nombres que usa la página: [Armonía](#harmony), [Variedad del plan](#plan-variety), la [interpretación](#interpretation), fijar tonalidad y tempo, y para una canción **Seguir esta estructura exactamente** y **Las voces siguen las indicaciones**. Si no se dice, una toma nueva empieza donde empieza la de la página: Variada y Amplia (Estándar para versiones) |
| «Escribe una letra sobre un tren nocturno, en tono hablado» | El **Escribir letra** de la propia aplicación, con sus formas de canción, líneas por sección y tonos. El agente también puede escribir la letra por su cuenta |
| «Haz una versión de *la grabación* en estilo jazz» | Hace una versión a partir de una grabación que ya está en tu biblioteca. Necesita una partitura (transcríbela antes en la aplicación). Sin letra tuya, usa las palabras oídas en la grabación |
| “¿Qué voces tengo?”, “cántala con mi voz Night Singer, un poco más grave” | Lista tus voces grabadas y hace una canción o versión cantada con una, o vuelve a renderizar una toma con una, con ajustes propios para esa toma (formante, mezcla, parecido y el resto), como los **ajustes** de la voz en el editor |
| «Añade una tercera arriba en los estribillos», «…y un doblaje en el último» | **Armonía vocal**: en una toma terminada, una toma nueva con las voces, y la original queda como está; pedida con una canción o versión nueva, o al renderizar, se añade al renderizar la toma. Las secciones se nombran como las nombra la letra («chorus 2»), o por tipo para todas las de ese tipo |
| «Reprodúcela» | Abre la toma en tu navegador, donde suena |
| «Ponle estrella a esa», «llámala Sunrise», «muévela al espacio Folk» | Pone estrella, renombra o mueve una toma |
| «Vuelve a renderizarla con una semilla nueva», «para eso» | Vuelve a renderizar una toma, o cancela una en curso |
| «Dame unas cuantas más como esa» | Vuelve a renderizar la toma con semillas nuevas, como varias tomas nuevas para escuchar juntas |
| «Cántala otra vez», «pruébala en cada interpretación» | **Cantar de nuevo** (una voz nueva para la misma partitura) o **Variaciones** (la misma partitura y semilla, tocadas de cada manera). Las variaciones se guardan dentro de la toma, como Probar más |
| «Haz una Jam: un sonido synthwave, un poco más rápido», «haz de esa pasada una canción completa» | **Jam**: una pasada corta de la toma con un sonido nuevo, manteniendo melodía y acordes, guardada en el espacio de Jam y listada con las demás pasadas; con «un arreglo nuevo», primero un plan nuevo; y una pasada que guste convertida en canción completa con su semilla, como toma en el espacio. Las pasadas hechas así no aparecen en el historial de Rolls de la ventana de Jam |
| «Canta esa melodía con esta letra» | **Nueva letra**: la misma melodía, tonalidad y tempo con otra letra, como toma nueva |
| «Haz un instrumental con ella» | La misma partitura con la melodía en un instrumento y sin canto, como toma nueva |
| «Escríbele un plan nuevo, más animado» | Un plan nuevo para una toma que aún no tiene audio (planificada sin renderizar, o cuyo plan falló). Una toma con audio no se toca: pide una toma nueva en su lugar |
| «Deja la suelta aparte» | **Sacar**: una toma guardada dentro de otra pasa a ser una toma propia |
| «Dale una imagen» | Hace una imagen nueva para la toma, como el botón **Imagen** del editor, y da un enlace que la abre. Una imagen dibujada en este ordenador espera a que no se esté haciendo ninguna canción |
| «Pon las tres mejores en una lista llamada Road trip» | Crea listas, muestra lo que tienen, y añade o quita tomas. Poner una toma en **Me gusta** le pone estrella |
| «Búscame un estilo synthwave», «guarda ese estilo como Night drive» | Busca entre tus estilos guardados y los incorporados, y guarda un estilo con un nombre para el menú de estilos |
| «Crea un espacio llamado Drafts» | Crea un espacio nuevo para guardar tomas |
| «Transcribe *la grabación*» | Transcribe una grabación a partitura, para poder hacer una versión. Deja en paz una grabación que ya tiene partitura salvo que se pida |
| «Separa eso en voz e instrumentos» | Separa una toma terminada en sus partes (cuatro, seis, o solo voz e instrumentos) y te da un enlace a cada archivo y otro al conjunto entero en zip |
| «Guarda la receta de esa toma», «…y la toma con ella en un zip MP3» | Da la receta de la toma (lo que la hizo, no su audio) para mostrarla, cambiarla o guardarla como archivo, con enlaces para descargarla sola o con el audio en un solo zip |
| «Importa *Night Ferry.yeufonic.json* en Drafts y renderízalo» | Una toma nueva desde un archivo de toma, con el plan, renderizada cuando lo pidas. Dice qué LoRAs nombrados en el archivo no están instaladas, y cuándo una versión llegó como canción |
| «Impórtala otra vez en estilo dream pop, misma partitura y semilla» | Cambia la receta antes de importarla, así solo cambia lo que nombras |
| «¿Qué motor hizo esa toma?», «¿qué motor está funcionando?» | Dice qué motor renderizó una toma, y cuál usa ahora Yeufonic (ComfyUI o yue2.cpp) |
| «¿Está ocupado Yeufonic?» | Dice si el motor está listo, qué se está ejecutando y con qué progreso, qué espera, y si se está entrenando un LoRA |
| «Borra esa toma» | Muestra lo que se iría y te pregunta antes; ver más abajo |

Hacer una toma lleva minutos. El agente la empieza y espera, informando del progreso, así que puedes pedir lo siguiente mientras tanto.

### Cómo puede ir: un ejemplo {#how-it-can-work-an-example}

Una conversación, de una idea a una lista. Tú hablas; el agente elige las herramientas (la columna del medio solo está para mostrar lo que
pasa) y te dice lo que volvió.

| Tú dices | El agente | Lo que obtienes |
|---|---|---|
| «Escribe una letra sobre la última noche de un farero, estilo folk, forma de historia. Luego haz una canción con ella en un espacio nuevo llamado Coast.» | `write_lyrics`, `create_space`, `make_song`, luego `wait_for_take` hasta que termina | La letra, titulada *The Last Light*, que se te muestra; un espacio llamado Coast; una canción planificada y renderizada allí, con el progreso sobre la marcha |
| «Reprodúcela.» | `get_take`, luego abre su `listen_url` | Suena en tu navegador |
| «Buena melodía. Pruébala más suelta e inquieta, y dame una sin canto.» | `make_variations` con suelta e inquieta, `instrumental_from_take` | Dos tomas dentro de la canción, y un instrumental a su lado |
| «Enséñame lo que tenemos.» | `list_takes` en Coast, y con `inside` para la canción | Una lista con un id corto para cada una, para que puedas decir «3f9a» en lugar de un título |
| «Deja 3f9a aparte, ponle estrella y dale una imagen.» | `take_out`, `star_take`, `make_picture` | La suelta como toma propia, con estrella (así que también en favoritas), con un enlace a su imagen |
| «Pon esa y el instrumental en una lista llamada Coast demos.» | `create_playlist`, `add_to_playlist` | Una lista con las dos |
| «Guarda el estilo como Coastal folk.» | `save_style` | **Coastal folk** en el menú de estilos de la aplicación, listo para la próxima vez |
| «Ahora un dúo: esta letra, con indicaciones [male voice] y [female voice], cada sección tal como está escrita.» | `make_song` con `follow_structure` (un plan nuevo, porque cambian las secciones) | Una canción nueva que planifica exactamente tus secciones, en orden, con cada línea indicada movida a donde canta esa voz |

Todo lo que hizo está en la biblioteca como si lo hubieras hecho en la página: abre cualquier toma en el editor, masterízala, o sigue allí.
Cuando un paso no se puede hacer, el agente recibe el motivo de la propia aplicación («this take is an instrumental already», «nothing here can draw a
picture») y lo transmite, así que oyes la misma respuesta que daría la página.

### Todo lo que puede hacer {#everything-it-can-do}

No necesitas estos nombres: pides con tus propias palabras y el agente elige. Están aquí para que veas lo que existe, y para que puedas
decirle a tu agente cuál quieres.

| Herramienta | Qué hace |
|---|---|
| `list_takes` | Lista las tomas, las más recientes primero, opcionalmente solo las que coinciden con unas palabras, en un espacio nombrado, o con estrella. Muestra un id corto |
| `get_take` | Una toma completa: cómo se hizo, su estado, cualquier error y, cuando tiene audio, un enlace que la reproduce. Puede incluir la partitura |
| `wait_for_take` | Espera (hasta un minuto cada vez, más o menos) a una toma que se está haciendo, y dice si ha terminado |
| `make_instrumental` | Planifica y renderiza un instrumental a partir de un estilo, con una duración, un espacio y un LoRA de estilo si los nombras, y secciones si las das |
| `make_song` | Lo mismo para una canción, a partir de una letra |
| `make_cover` | Una versión a partir de una grabación de la biblioteca, con su partitura y, salvo que des otras, su letra |
| `try_more` | Varias tomas más a partir de una existente, con semillas nuevas |
| `sing_again` | La misma partitura cantada otra vez con una semilla nueva: una voz nueva, como toma nueva |
| `make_variations` | La misma partitura y semilla en cada interpretación nombrada (o en todas), guardadas dentro de la toma |
| `jam_roll` | Una pasada corta de Jam de una toma con un sonido nuevo, manteniendo melodía y acordes (o primero con un plan nuevo), en el espacio de Jam; o, desde una pasada, la canción completa con la semilla de esa pasada como toma en el espacio |
| `list_jam_passes` | Las pasadas de Jam, de la más reciente, con el espacio del que viene cada Jam |
| `new_words` | La misma partitura cantada con otra letra, como toma nueva |
| `instrumental_from_take` | La misma partitura como instrumental, como toma nueva |
| `replan_take` | Un plan nuevo para una toma sin audio, opcionalmente con otra Armonía, Variedad del plan, tonalidad o tempo |
| `take_out` | Convierte una toma guardada dentro de otra en una toma propia |
| `write_lyrics` | Una letra a partir de un encargo, con una forma y un tono de canción, escrita como lo hace Escribir letra en la página |
| `render_take` | Renderiza una toma planificada, o vuelve a renderizar una terminada (con una semilla nueva si se pide) |
| `cancel_take` | Detiene una toma en cola o en curso |
| `make_stems`, `get_stems` | Separa una toma en partes, y luego lista las partes con un enlace a cada una y al conjunto entero en zip |
| `list_recordings`, `transcribe_recording` | Muestra las grabaciones de la biblioteca y si cada una tiene partitura; transcribe la que no la tiene |
| `list_style_loras` | Los LoRA de estilo instalados, con sus palabras disparadoras y las fuerzas guardadas con ellas |
| `list_voices` | Tus voces grabadas, si cada una está lista y sus ajustes por defecto. `make_song`, `make_cover` y `render_take` toman una por su nombre, con ajustes propios para esa toma; `get_take` dice qué voz cantó una toma |
| `add_vocal_harmony` | Voces de armonía en las secciones nombradas de una toma terminada, como toma nueva. `make_song`, `make_cover` y `render_take` aceptan `vocal_harmony` para añadirlas al renderizar; `get_take` lista las secciones de una toma y la armonía que tiene |
| `list_spaces`, `move_take`, `create_space` | Los espacios y lo que contiene cada uno; mueve una toma a otro; crea un espacio nuevo |
| `list_playlists`, `create_playlist`, `add_to_playlist`, `remove_from_playlist` | Las listas y las tomas de una; crea una; mete o saca tomas |
| `make_picture` | Una imagen nueva para una toma, con un enlace que la abre. `get_take` también da el enlace a la imagen de una toma |
| `list_styles`, `save_style` | Tus estilos guardados y los incorporados, buscados por palabras; guarda un estilo con un nombre |
| `star_take`, `rename_take` | Pone o quita la estrella de una toma; cambia su título |
| `delete_take` | Borra una toma para siempre, tras mostrártela y recibir tu visto bueno |
| `save_take_recipe` | La receta de una toma, con enlaces para descargarla sola o con el audio en un solo zip, en el formato pedido |
| `import_take` | Una toma nueva desde una receta, en un espacio si se nombra, lista para renderizar; dice qué LoRAs no están instaladas y cuándo una versión llegó como canción |
| `status` | Si el motor está listo, qué se ejecuta y qué espera, y si se está entrenando un LoRA; nombra el motor en uso (ComfyUI o yue2.cpp) |

### Ideas para usarlo {#ideas-for-using-it}

- **Un lote de ideas, y luego elegir.** «Haz cinco instrumentales EDM de un minuto en estilos distintos, en el espacio EDM.» Los empieza uno tras
  otro y te avisa según termina cada uno. Escuchas, y luego dices «pon estrella al segundo y al cuarto y borra el resto».
- **Iterar sobre una idea.** «Haz un instrumental en un estilo de sintetizador soñador y reprodúcelo», luego «ahora lo mismo con más batería», y
  «dame cuatro más como el segundo». El agente lleva la cuenta de qué toma es cuál, así que puedes hablar de ellas por posición o
  por lo que dijiste de ellas.
- **Versiones sin ir haciendo clic.** «Transcribe *la maqueta*, y luego haz tres versiones: folk, synthwave y jazz.» Transcribe
  primero la grabación si no tiene partitura, y luego hace las versiones en el espacio que nombres.
- **Trabajar con un LoRA.** «Lista mis LoRA de estilo, y luego haz un instrumental con el de jazz.» La palabra disparadora y las fuerzas guardadas se
  gestionan por ti, cosa fácil de hacer mal a mano.
- **Letra del agente, o de la aplicación.** El agente puede escribir la letra por su cuenta: «Escribe una letra sobre un tren nocturno y haz una canción
  con ella en estilo folk.» Yeufonic solo ve la letra terminada. O pide la de la aplicación: «usa el autor de letras de Yeufonic, forma hip-hop,
  tono hablado», que la escribe como lo hace **Escribir letra** en la página y la devuelve para una canción.
- **Misma melodía, otra letra.** «Canta esa otra vez con esta letra para la segunda estrofa»: `new_words` conserva la melodía, la tonalidad y el tempo,
  donde una canción nueva a partir de la letra escribiría una melodía nueva.
- **Comparar ajustes.** «Haz la misma canción dos veces, una con armonía Conocida y otra con Atrevida, con la misma semilla», y luego
  «ahora dale a la mejor cada interpretación». Los ajustes se piden por su nombre, así que puedes diseñar una pequeña prueba en una frase.
- **Listas a partir de la escucha.** «Pon todas las tomas con estrella de esta semana en una lista llamada Week 43», o «saca los instrumentales de
  Road trip». Favoritas son las tomas con estrella, así que la estrella y las favoritas son siempre la misma lista.
- **Stems para todo un lote.** «Separa mis cinco tomas más nuevas en voz e instrumentos y dame los enlaces.» Se ponen en cola una detrás
  de otra, y detrás de cualquier render que esté ejecutando la GPU.
- **Orden en la biblioteca.** «Encuentra las tomas con el mismo título, dime cuál es la más nueva, y borra las más antiguas», o «mueve todo
  lo que hice hoy a un espacio llamado Drafts». Trabaja con ids y pregunta antes de borrar.
- **Comprobar antes de un trabajo largo.** «¿Está ocupado Yeufonic?» antes de poner en cola un render largo o un lote, para no quedarte detrás de un entrenamiento.
- **Parte de una tarea más grande.** Como es una herramienta a la que el agente puede llamar, puede formar parte de algo mayor: hacer una pista para un vídeo y
  escribir la nota que la acompaña, o montar un lote del tamaño de una lista y nombrar las tomas según una lista.

El agente no puede oír una toma, así que no puede juzgar cómo suena: tú escuchas, y él hace el trabajo pesado. Tampoco es un
atajo para saltarse el motor: la GPU sigue haciendo un trabajo cada vez, así que un lote grande es una cola larga.
- **Compartir una toma.** «Guarda mi toma con estrella con su receta en un zip FLAC» da un archivo que otra persona puede escuchar y rehacer:
  pide a su agente que «importe este archivo de toma y lo renderice». O «impórtala otra vez con el LoRA de jazz, misma partitura y
  semilla», para oír el mismo plan de otra manera.

### Conviene saber {#things-to-know}

- **Las tomas pueden compartir título,** así que el agente trabaja con el **id** de una toma y muestra uno corto (la columna `short_id`) cuando lista tomas.
  Puedes nombrar una toma por el comienzo de su id, cuatro caracteres o más, siempre que solo una toma empiece así. Si son dos, te lo dice
  y pide más.
- **Borrar pregunta dos veces.** El agente te muestra primero lo que borraría, incluida cualquier otra toma con el mismo título, y solo borra
  cuando dices que sí. Una toma con estrella necesita que lo digas explícitamente. Una toma borrada, con su audio, no se puede recuperar.
- **Los espacios y los LoRA de estilo se nombran,** no se numeran: «en el espacio EDM», «con el LoRA de jazz». Un nombre que no coincide con nada recibe la lista de
  lo que hay, y no se crea nada. La palabra disparadora de un LoRA se añade al estilo por ti, ya que un LoRA hace muy poco sin ella.
- **Una toma nueva empieza donde empieza la de la página:** Armonía en Variada y la interpretación Amplia para canciones e instrumentales (Estándar para versiones), salvo que nombres otras. En un motor
  sin el nodo de armonía empieza en Conocida, ya que la Armonía no puede subir más allí.
- **Las imágenes y las letras esperan su turno.** Una imagen dibujada o descrita en este ordenador espera a que no se esté haciendo ninguna canción, y las letras
  escritas en este ordenador hacen cola con el resto del trabajo de GPU, así que el agente puede decir «aún se está haciendo» y volver a mirar después.
- **Un instrumental siempre se planifica con una estructura con tiempos,** calculada a partir de la duración que pides (unos dos minutos y medio
  si no dices nada). Sin tiempos, el planificador escribe planes demasiado largos para usarse. Nombra tus propias secciones y se usan tal cual.
- **Solo en este ordenador.** Se aplican las mismas comprobaciones de nombre de host y de origen que en la página, y no hay inicio de sesión, así que desactiva el ajuste
  cuando no lo uses, y no expongas el puerto a una red en la que no confíes.

## Registros del sistema {#system-logs}

La aplicación escribe un registro consolidado en tiempo real de cada acción importante — planificación de partitura, render, transcripción de audio, separación de stems y entrenamiento de LoRA — con los prefijos `INFO`, `WARN` y `ERROR`.

- **Consola en el navegador:** haz clic en el botón **Registros** de la barra superior (o pulsa **L**) para abrir una consola flotante, que se puede arrastrar y cambiar de tamaño. Se queda abierta sin bloquear la página, lo que te permite poner tomas en cola y seguir la generación en tiempo real.
- **Ventana aparte:** haz clic en **↗ Separar** en la cabecera de la consola (o ve directamente a `/logs`) para abrir una ventana dedicada a los registros.
- **En el terminal:** los registros rotan automáticamente en `data/logs/yeufonic.log` en el anfitrión, donde puedes seguirlos en directo:
  ```bash
  tail -f data/logs/yeufonic.log
  ```

## La página propia del motor {#the-engine-s-own-page}

El motor es ComfyUI (salvo que esta instalación use yue2.cpp, cuya página es un simple banco de pruebas), y su propia interfaz es accesible: <http://localhost:8189> con Docker, o
<http://localhost:8188> con la instalación de Windows (el `engine_port` en `settings.ini`). Solo responde
en esta máquina, sin inicio de sesión.

- **Es el mismo motor y la misma GPU que la aplicación.** Un trabajo ejecutado allí aparece en la cola de la aplicación como venido
  de fuera, y los trabajos de la propia aplicación lo esperan.
- **Su historial muestra cada grafo que envió la aplicación**: el plan, el render y las transcripciones, con
  cada ajuste tal como lo recibió el motor. Es un buen sitio para ver exactamente a partir de qué se hizo una
  toma.

---

<a id="native-linux"></a>

## Linux nativo {#native-linux}

En un PC Linux con una tarjeta gráfica NVIDIA (`x86_64`, glibc 2.28 o posterior), Yeufonic se instala y funciona
sin Docker ni `sudo`. Todo vive en una carpeta, `~/.local/share/yeufonic`, con el comando `yeufonic` en
`~/.local/bin`.

**Instalar:** descarga `yeufonic-<version>-linux-x86_64.run` de la [última versión](https://github.com/yeufonic/yeufonic/releases/latest) y ejecútalo. Comprueba
el PC y luego pregunta qué motor, qué tamaño de modelo y qué complementos quieres:

```sh
chmod +x yeufonic-<version>-linux-x86_64.run
./yeufonic-<version>-linux-x86_64.run
```

- **Actualizar:** descarga el `.run` más nuevo y ejecútalo igual. Tu biblioteca, ajustes, modelos y elecciones se
  conservan, y solo se descarga lo que ha cambiado.
- **Cambiar el motor, el tamaño del modelo o los complementos:** cierra Yeufonic y ejecuta `yeufonic setup`. Hace
  las mismas preguntas, con tus elecciones actuales como respuestas.
- **Iniciar y detener:** `yeufonic` lo inicia (Ctrl+C lo detiene); luego abre <http://localhost:8090>.
- **Quitar:** `yeufonic uninstall`, que ofrece conservar tu biblioteca y tus modelos.

[linux/README.md](https://github.com/yeufonic/yeufonic/blob/main/linux/README.md) enumera todas las opciones: por ejemplo `yeufonic setup --engine yue2cpp`, `--cpp-model q6`
o `--low-vram` (para una tarjeta gráfica más pequeña) hacen un cambio sin las preguntas, y `yeufonic start -d` lo
ejecuta en segundo plano.

---

## Cuando algo va mal {#when-something-is-wrong}

**La cabecera dice que falta el motor.** La aplicación funciona sin él y lo dice. Los renders esperan.
Comprueba que el contenedor del motor está en marcha.

**Una canción no termina.** Normalmente demasiada fuerza de planificador. Baja el Planificador del LoRA a 0.5. El
límite de duración la detendrá de todos modos.

**Un LoRA parece no hacer nada.** Comprueba que la palabra disparadora está en el Estilo, y que la fuerza que
subiste es una que el archivo tiene de verdad — el selector atenúa la otra.

**Una toma dice *Render débil*.** Salió mucho más baja de lo normal de principio a fin. Algunas tomas
así solo son bajas; otras suenan finas o distorsionadas. Haz clic en el aviso para normalizarla, lo que
la sube a la sonoridad habitual y enciende en azul su botón del altavoz. Si sigue sonando mal, prueba otra
semilla, y mantén el Sonido de ese LoRA en 0.5 o menos. Pasa sobre todo en versiones a través de un LoRA de estilo
entrenado aquí.

**Normalizar el volumen.** Márcalo en el editor y cada toma hecha mientras esté marcado se lleva a la
sonoridad habitual al terminar, y su botón del altavoz se enciende en azul. Una toma hecha sin él se puede normalizar
después con el botón del altavoz en la parte superior de su tarjeta. El archivo tal como se renderizó se guarda a su lado, y
hacer clic en el botón encendido vuelve a él. Lo fuerte que se hace se fija en Configuración, en *Normalizar a*.
Sin marcar, una toma conserva el nivel con el que se renderizó.

**Un instrumental cantó.** Consulta *Cuando un instrumental canta* más arriba. Es un fallo del modelo; una semilla nueva
suele arreglarlo.

**Una toma no se vuelve a renderizar.** Puede que se haya borrado su grabación. Las versiones conservan su audio y su
partitura, pero no se pueden volver a renderizar a partir de una grabación que ya no existe.

**No suena nada, pero la forma de onda se mueve.** Comprueba el control de volumen y que no esté seleccionado un stem —
el reproductor sigue lo último en lo que se hizo clic.
