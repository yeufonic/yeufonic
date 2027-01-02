<p align="center">
  <img src="docs/readme/banner.svg" alt="Yeufonic" width="100%">
</p>

<p align="center"><b>Músicas inteiras com uma partitura editável, feitas com o YuE2 na sua própria GPU.</b></p>

<p align="center">
  <img src="docs/readme/chips-pt.svg" alt="músicas a partir de um prompt · covers das suas gravações · instrumentais · LoRAs de estilo: treine as suas ou importe · vozes: treine as suas ou importe · stems e masterização" width="100%"><br>
  <img src="docs/readme/chip-engines-pt.svg" alt="dois motores: ComfyUI ou yue2.cpp" width="50%"><a href="https://yeufonic.com/examples/"><img src="docs/readme/chip-examples-pt.svg" alt="exemplos em yeufonic.com" width="50%"></a><br>
  <a href="app/static/guides/pt-BR.md#jam-jam"><img src="docs/readme/chip-jam-pt.svg" alt="jam: experimente outros estilos ou vozes no seu take e alterne entre eles na hora" width="50%"></a><a href="app/static/guides/pt-BR.md#harmonia-vocal-vocal-harmony"><img src="docs/readme/chip-harmony-pt.svg" alt="harmonias: até 6 harmonias em camadas em qualquer take com voz" width="50%"></a><br>
  <a href="app/static/guides/pt-BR.md#bases-de-karaok%C3%AA-experimental-karaoke-backing-tracks-experimental"><img src="docs/readme/chip-karaoke-pt.svg" alt="karaokê: tire a voz principal e cante junto com a letra na tela" width="50%"></a><a href="https://yeufonic.com/videos/"><img src="docs/readme/chip-video-pt.svg" alt="clipes: um cantor interpreta o seu take em cenas que contam uma história" width="50%"></a>
</p>

<p align="center">
  <a href="https://github.com/yeufonic/yeufonic/releases/latest"><img src="docs/readme/windows.svg" alt="Windows" height="44"></a>
  <a href="https://yeufonic.com/macos/"><img src="docs/readme/macos.svg" alt="macOS" height="44"></a>
  <a href="#quick-start"><img src="docs/readme/docker.svg" alt="Docker" height="44"></a>
  <a href="https://yeufonic.com"><img src="docs/readme/website.svg" alt="yeufonic.com" height="44"></a>
</p>

<p align="center">
  <a href="https://github.com/yeufonic/yeufonic/releases/latest"><img src="https://img.shields.io/github/v/release/yeufonic/yeufonic?style=flat-square&label=vers%C3%A3o&labelColor=17121f&color=7b5cff" alt="versão"></a>
  <a href="https://github.com/yeufonic/yeufonic/releases"><img src="https://img.shields.io/github/downloads/yeufonic/yeufonic/total?style=flat-square&label=downloads&labelColor=17121f&color=b04dff" alt="downloads"></a>
  <a href="https://github.com/yeufonic/yeufonic/stargazers"><img src="https://img.shields.io/github/stars/yeufonic/yeufonic?style=flat-square&label=estrelas&labelColor=17121f&color=d94dc4" alt="estrelas"></a>
  <a href="https://github.com/yeufonic/yeufonic/commits/main"><img src="https://img.shields.io/github/last-commit/yeufonic/yeufonic?style=flat-square&label=%C3%BAltimo%20commit&labelColor=17121f&color=ff4d94" alt="último commit"></a>
  <a href="LICENSE.md"><img src="https://img.shields.io/badge/licen%C3%A7a-pessoal%2C%20n%C3%A3o%20comercial-fb923c?style=flat-square&labelColor=17121f" alt="licença: pessoal, não comercial"></a>
</p>

<p align="center"><a href="README.md">English</a> · <a href="README.de.md">Deutsch</a> · <a href="README.es.md">Español</a> · <a href="README.fr.md">Français</a> · <a href="README.it.md">Italiano</a> · <a href="README.nl.md">Nederlands</a> · <b>Português</b> · <a href="README.ru.md">Русский</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ar.md">العربية</a></p>

<p align="center">
  <a href="https://www.youtube.com/watch?v=Q9knHkpo5Co">
    <img src="docs/readme/video-tour.jpg" alt="Assista ao tour de 4 minutos pelo Yeufonic no YouTube" width="840">
  </a>
  <br>
  <sub><a href="https://www.youtube.com/watch?v=Q9knHkpo5Co">Assista ao tour de 4 minutos por todos os recursos no YouTube (1440p)</a> — toda a música do vídeo foi criada localmente no Yeufonic.</sub>
</p>

<p align="center">⭐ <b>Gostando do Yeufonic?</b> <a href="https://github.com/yeufonic/yeufonic">Dê uma estrela no GitHub</a>: isso ajuda outras pessoas a encontrá-lo.</p>

---

> Esta página é uma tradução automática do [README em inglês](README.md). O guia está disponível em português no app (Menu → Guia) e aqui: **[guia em português](app/static/guides/pt-BR.md)** ([Portugal](app/static/guides/pt-PT.md)). As capturas de tela mostram o app em inglês.

Uma interface web para o [YuE2](https://github.com/multimodal-art-projection/YuE), o modelo musical
aberto. Escreva uma música a partir de um prompt, ou faça um cover da sua própria gravação. Crie um LoRA local treinado num
corpus de músicas. Nos dois casos, edite a partitura e depois extraia os stems do resultado.

- **Música a partir de um prompt:** escreva um plano de partitura a partir de um estilo e de uma letra, edite e renderize.
- **Escolha o seu motor:** ComfyUI com os nós do YuE2, ou yue2.cpp (GGUF) para GPUs menores.
- **Cover de uma gravação:** transcreva a sua música, mude a melodia e os acordes, renderize uma versão nova. Ou faça cover de um dos seus próprios takes, com a partitura e a letra dele.
- **Instrumentais:** monte a estrutura seção por seção, ou toque a partitura de uma gravação.
- **Grave uma melodia:** cante, cantarole ou toque uma num instrumento, e desenvolva alguns compassos numa música inteira.
- **Importação de MIDI para covers e instrumentais:** edição de MIDI com piano roll e sf2.
- **Piano roll:** desenhe uma melodia ou toque-a em um teclado MIDI ou no do computador, edite a melodia, o instrumento e os acordes em camadas, e deixe o YuE2 escrever o resto da música.
- **Um estilo a partir de uma gravação:** **Extrair o estilo** ouve o gênero, os instrumentos, o clima e o andamento de uma música e escreve o estilo para você.
- **LoRAs de estilo:** use LoRAs publicados ou, com o motor ComfyUI, treine os seus a partir de uma pasta de músicas.
- **Vozes gravadas:** treine uma voz a partir do seu próprio canto ou do cantor de um corpus, e faça qualquer take ser cantado com ela (Docker e Windows); veja [Vozes gravadas](#recorded-voices).
- **Jam:** dê outra volta nos seus takes sem parar a música: mude o som, o clima, o andamento ou quem canta, gere passagens curtas que mantêm a melodia e os acordes da música, e fique com a que você gostar; veja [Jam](#jam).
- **Tocar durante a renderização:** uma música nova começa a tocar enquanto o resto ainda está sendo criado, para que você possa parar a que não agradar sem esperar.
- **Refinar:** tire de qualquer take os artefatos que um render neural pode deixar (guinchos, assobios, um brilho vítreo, chiado), e compare o original, o take refinado e o que foi retirado, com um espectrograma e loops que seguem os ajustes enquanto você os muda; veja [Refinar](app/static/guides/pt-BR.md#refinar-refine).
- **Karaokê (experimental):** gere bases de acompanhamento de covers sem voz principal ou promova qualquer stem `instruments` separado a um take de karaokê, filtre-os separadamente na biblioteca, alinhe as letras diretamente à forma de onda vocal em mais de 1.130 idiomas com **Sincronizar com o áudio** (MMS-FA + uroman), cante junto com o visualizador **Karaokê** (incluindo uma guia opcional de **Voz guia** com um fader de balanço estilo mesa de som ao passar o cursor) e exporte **vídeos MP4 de karaokê** sincronizados com fundos personalizados, títulos e contagens regressivas; veja [Bases de karaokê](app/static/guides/pt-BR.md#bases-de-karaok%C3%AA-experimental-karaoke-backing-tracks-experimental).
- **Letras:** rascunhe a partir de uma frase, ou extraia de uma gravação.
- **Duetos:** indique um homem, uma mulher ou os dois para quaisquer versos da letra, e a melodia é escrita onde aquela voz canta.
- **Clipes:** faça um vídeo para qualquer take: um cantor cujos lábios seguem a letra, cenas que contam uma história e cortes no ritmo da música, tudo feito no seu próprio PC (placa NVIDIA, motor ComfyUI); veja [Clipes](#music-videos).
- **Idiomas:** o app e o guia do usuário em quinze idiomas, traduzidos automaticamente: inglês (EUA e Reino Unido), chinês simplificado e tradicional, japonês, coreano, alemão, holandês, francês, italiano, russo, espanhol (Espanha e América Latina) e português (Brasil e Portugal).
- **Rack de masterização vintage:** um channel strip esqueuomórfico com barramentos **Master** e **Vocal** (equilíbrio de volume ao vivo entre vocal e acompanhamento e botão Solo, reutilização automática das metades guardadas de vozes gravadas ou de stems separados), um EQ no estilo 1073, um equalizador paramétrico de sete bandas sobre um espectro ao vivo, compressor 76-LN, **501 Chorus Echo** (delay de fita multicabeça com Sound-on-Sound e BPM Sync, chorus estéreo BBD e reverb de tanque de 3 molas), stereo imager, **480L Mastering Reverb** e limitador 670 com calor valvulado.
- **Espaço 3D:** um módulo do rack de masterização que posiciona um take ao seu redor nos fones de ouvido, a partir da mixagem ou stem por stem, e o salva para fones ou em 5.1 (FLAC ou AC-3) para caixas surround.
- **Um servidor MCP (desligado por padrão):** deixe um agente de IA como o Claude Code fazer músicas, covers e instrumentais, cantá-los nas suas vozes gravadas, adicionar harmonia vocal, tentá-los de outras formas, fazer jam com eles, dar imagens a eles, reuni-los em playlists e organizar a biblioteca, com as suas próprias palavras. Veja [Usar o Yeufonic a partir de um agente de IA](app/static/guides/pt-BR.md#usar-o-yeufonic-a-partir-de-um-agente-de-ia-mcp-using-yeufonic-from-an-ai-agent-mcp).
- **Stems:** divida qualquer take em vocal, bateria, baixo e mais, ou em vocal e uma faixa de acompanhamento, usando o Demucs clássico ou o **RoFormer** opcional (BS-RoFormer e Mel-Band RoFormer Karaoke para manter os backing vocals), e promova um stem `instruments` diretamente a um take de karaokê.
- **Para uma DAW:** salve um take como um único zip com o áudio, os stems, o MIDI, a partitura e a cifra.
- **Uma biblioteca:** espaços, estrelas e as configurações de cada take guardadas para que ele possa ser feito de novo.
- **Um painel do take e um editor:** o painel da esquerda mostra como o take selecionado foi feito, e uma janela
  grande, em três colunas ou em etapas, é onde os takes são feitos e alterados.
- **Arte da música:** crie a arte da música ou do álbum com modelos locais (Flux.2, Gemma) ou, para mais qualidade, conecte a sua própria API de LLM externo
- **Windows sem Docker:** um instalador que configura tudo de forma nativa, para quem
  prefere não usar Docker.
- **macOS:** uma imagem de disco para Macs com Apple silicon que configura tudo de forma nativa, rodando na
  GPU do Mac via Metal, com qualquer um dos motores, treino de LoRA, LoRAs de estilo e vozes gravadas. É bem
  mais lento que uma placa NVIDIA: veja
  **[yeufonic.com/macos](https://yeufonic.com/macos/)**.
- **Linux nativo:** instale o Yeufonic sem Docker. Veja **[Linux nativo](app/static/guides/pt-BR.md#native-linux)**.
- **Docker (Linux e Windows WSL2):** instale e rode o Yeufonic no Docker. Veja **[Início rápido](#quick-start)**.
- **[Instalar, atualizar, mudar](#install-update-change):** o passo único para cada um, em todas as plataformas.
- **Exemplos de LoRAs e de músicas geradas com o Yeufonic:**  **[exemplos](https://yeufonic.com/examples/)**

Tudo roda numa única máquina, em duas partes: o app e o motor. Com Docker são dois
contêineres; o instalador do Windows roda os mesmos dois de forma nativa. Sem nuvem e sem contas; um
LLM externo para letras é opcional.

    navegador  ->  app  (este projeto)                http://localhost:8090
                     |
                     v
                   motor  (ComfyUI + os nós do YuE2, ou yue2.cpp)  dono da GPU

<a id="install-update-change"></a>
## Instalar, atualizar, mudar

| | Instalar | Atualizar | Mudar o motor, o tamanho do modelo ou os complementos |
|---|---|---|---|
| **Windows** | Execute `Yeufonic-Setup-<version>.exe` da [versão mais recente](https://github.com/yeufonic/yeufonic/releases/latest) ([mais](#on-windows-without-docker)) | Execute o instalador mais novo. O app o oferece quando existe um | Execute o instalador de novo e escolha diferente |
| **Linux nativo** | Execute `yeufonic-<version>-linux-x86_64.run` da [versão mais recente](https://github.com/yeufonic/yeufonic/releases/latest) ([mais](app/static/guides/pt-BR.md#native-linux)) | Execute o `.run` mais novo | `yeufonic setup` |
| **Mac** | Arraste `Yeufonic.app` da imagem de disco para Aplicativos ([mais](https://yeufonic.com/macos/)) | Arraste o app mais novo por cima | Saia do Yeufonic e depois rode `bash /Applications/Yeufonic.app/Contents/Resources/setup.sh` com o que quer mudar, como `--engine yue2cpp` |
| **Docker** | `git clone`, `sh scripts/fetch-models.sh`, `docker compose up -d --build` ([mais](#quick-start)) | `git pull && docker compose up -d --build` | `sh scripts/fetch-models.sh` com o que quer mudar, como `--cpp` ou `--low-vram`, depois `docker compose up -d --build` |

Uma atualização mantém a sua biblioteca, configurações, LoRAs, modelos e escolhas, e baixa só o que mudou.

Se você gosta de usar este app, dê uma ⭐️ a ele, e se quiser me pagar um café, use o [Buy Me a Coffee](https://buymeacoffee.com/dynamohum).

<a id="what-it-looks-like"></a>
## Como ele é

Fazendo cover de uma gravação: a janela do editor na página Partitura, com a partitura transcrita e a
cifra:

[![Fazer cover de uma gravação](docs/screenshots/cover-a-recording.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/cover-a-recording.png)

A biblioteca na largura total da janela com cartões confortáveis, e o painel do take à esquerda mostrando como o take
selecionado foi feito. Os cartões são mais largos, com espaço para mais do título e do prompt; passe o mouse sobre o título, as configurações ou
o prompt de um cartão para ler tudo. Você começa com cartões compactos, e a seta ao lado do painel
o recolhe:

[![Layout confortável](docs/screenshots/comfy-layout.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/comfy-layout.png)

O mesmo no tema **Claro**, um dos cinco em Configurações → Tema:

[![Tema claro](docs/screenshots/light-theme.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/light-theme.png)

Escrevendo uma música a partir de um prompt, nas três colunas do editor:

[![Escrever uma música](docs/screenshots/write-a-song.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/write-a-song.png)

Escrevendo um instrumental, com a estrutura montada seção por seção:

[![Instrumental](docs/screenshots/instrumental.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/instrumental.png)

Masterizando um take:

[![Masterizando um take](docs/screenshots/mastering-take.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/mastering-take.png)

Harmonia vocal nas palavras que você escolhe: uma terça acima na maior parte de um refrão, uma terça abaixo só no fim dos
versos:

[![Harmonia vocal em palavras escolhidas](docs/screenshots/harmony-words.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/harmony-words.png)

Organizando playlists e músicas curtidas: reúna takes favoritos em coleções personalizadas, navegue pelas faixas com estrela, ordene as colunas clicando nos cabeçalhos e vá direto ao espaço de qualquer faixa na biblioteca:

[![Playlists](docs/screenshots/playlists.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/playlists.png)

Para ouvir o que ele faz, há músicas de exemplo em **[examples](examples/)**, feitas com LoRAs de estilo
treinados no app. Elas tocam naquela página, e os MP3 podem ser baixados.

<a id="what-it-does"></a>
## O que ele faz

- **Fazer cover de uma gravação.** Envie uma música, transcreva-a uma vez, edite a melodia e os acordes, renderize.
  Ou escolha uma música de um dos seus corpus: a análise dela já tem a partitura e a letra.
  Ou um dos seus próprios takes (Salvar → **Usar como gravação**), com a partitura e a letra dele, sem ocupar espaço extra.
  Um arquivo de vídeo também serve: o som dele é guardado como a gravação.
  A transcrição fica em cache por gravação, então renderizar de novo vai direto para a música.
- **Ouvir o que a gravação canta.** Um cover precisa de letra. **Extrair a letra** separa o vocal,
  escuta-o e coloca os versos sob as seções da partitura. Isso é feito quando você pede, não
  toda vez. O vocal é separado, e as palavras dele ouvidas, na GPU quando o motor tem Demucs e Whisper; caso contrário, na CPU.
  Configure o Yeufonic para usar um LLM externo para ter ainda mais precisão.
- **Música a partir de um prompt.** Escreva um plano de partitura a partir do estilo e da letra, leia, corrija, renderize.
  Um plano novo custa segundos, então descartar uma melodia ruim sai barato.
- **Jam.** Experimente outros takes de uma música pronta sem parar a música: mude o som, o clima, o andamento ou
  quem canta, gere passagens curtas que mantêm a melodia e os acordes, e fique com a que você gostar. Veja [Jam](#jam).
- **Mesma melodia, letra nova.** Mude a letra de um take de que você gosta, deixe **Manter esta melodia** marcado,
  e a partitura dele é cantada com a letra nova como um take novo com a mesma seed. Um plano novo seria uma melodia nova.
- **Ou nenhuma partitura.** O *sem partitura* do Modo canta a letra sem plano: o YuE2 escreve a melodia e os acordes
  enquanto canta, como o YuE original fazia, para uma música que se move de um jeito diferente de uma planejada.
- **Harmonia vocal.** O YuE2 canta uma linha só. Escolha vozes de harmonia para as seções que quiser (uma terça acima nos
  refrões, por exemplo, e uma sexta abaixo), defina o nível de cada voz e onde ela fica da esquerda para a direita, ouça uma seção antes
  de mantê-la e, num take pronto, escolha exatamente as palavras que cada voz canta. *Dobra* é a voz principal gravada duas vezes, como
  seria uma cópia em fita, e uma seção pode abrir as duas, a principal à esquerda e a dobra à direita; a própria voz principal pode ser
  abaixada ou aumentada e movida para a esquerda ou para a direita. Uma música ou um cover novo as recebe ao ser
  renderizado; um take pronto ganha um take novo com elas. Elas são
  cantadas pela própria voz do take ou, num take com uma voz gravada, pela do YuE2. Ou escreva a harmonia nota por nota na
  faixa Harmonia do piano roll, só nas palavras que quiser. Cada voz de harmonia pode ser um stem próprio, para uma
  DAW. Veja *Harmonia vocal* no guia.
- **Escolha o quanto os acordes são ousados.** O YuE2 tende a escrever um único loop de quatro acordes para uma música
  inteira. O controle Harmonia, de Familiar a Fora do tom, empurra o planejador para acordes que ele não acabou
  de usar, sem quebrar a estrutura da música.
- **Instrumentais.** Um terceiro modo: entra estilo e estrutura, sai uma música sem vocal. Monte a
  estrutura seção por seção, defina o tempo de cada seção ou deixe o YuE2 decidir. Usado em combinação com o
  LoRA ar_lora_inst_v3abc_comfyui.safetensors de Mothersuperior. Ou escolha uma gravação, e a
  partitura dela é tocada, com seções e tudo, com qualquer melodia cantada tocada por um instrumento.
- **Rascunhe letras e estilos com um LLM.** Diga do que a música fala e escolha uma estrutura para **Escrever letra**,
  ou digite uma ideia breve na caixa Estilo e aperte **Escrever estilo** para expandi-la em um prompt de estilo musical
  rico e detalhado (subgênero, instrumentos, ritmo, andamento, produção, clima e vocal). Os dois usam o Gemma 4
  localmente ou o LLM externo configurado em Configurações.
- **Escolha a interpretação.** Seis formas de renderizar a mesma partitura, de Precisa a Ampla, e
  **Variações** renderiza um take nas outras, para você compará-las de ouvido.
- **Escolha a voz.** Chips definem feminino, masculino ou dueto e um caráter de voz. O YuE2 não tem parâmetro
  de voz, então os chips escrevem no texto do estilo, e o take guarda a escolha.
- **Ajuste fino de um take.** Um painel **Avançado** no editor define, por take, o tom e o andamento para os quais o
  plano é movido, os passos de difusão do render, os hábitos de acordes do planejador, e o volume e o
  fade do arquivo final. **Restaurar padrões** volta tudo ao normal.
- **Treine um LoRA com as suas próprias músicas.** Prepare um corpus a partir de uma pasta de músicas, de um artista,
  de um gênero ou de alguns artistas parecidos, e treine um LoRA de estilo com ele. Funciona melhor numa
  música a partir de um prompt, onde o LoRA escreve a melodia. Veja Treinar um LoRA abaixo.
- **Cante um take numa voz gravada.** Treine uma voz a partir de gravações de alguém cantando — você, cantando no
  gravador embutido, ou o cantor de um corpus — e um take que a usa é renderizado normalmente; depois o vocal dele é
  separado e cantado de novo nessa voz sobre o resto. Opcional: roda num contêiner próprio (veja Vozes
  gravadas abaixo).
- **Ouça cada etapa do treino de um LoRA.** Um treino guarda um checkpoint a cada 50 passos.
  **Checkpoints** renderiza a mesma música uma vez em cada um deles, com uma seed, como takes com o nome
  do passo. Cada um tem o seu próprio gosto de melodia e estrutura, mantendo o estilo e o som
  com que o LoRA foi treinado.
- **Apoie-se num LoRA de estilo.** Coloque arquivos treinados por outras pessoas em `models/loras/` e escolha um
  de uma lista, com intensidades separadas para a partitura e para o som. Veja LoRAs de estilo abaixo.
- **Leia a partitura de três formas.** Expandir abre um editor em tamanho cheio, com localizar e substituir acordes
  ao lado, e três visualizações embaixo: uma cifra, notação em pauta de verdade, e a letra com os acordes de cada
  seção. Os símbolos de acordes ficam entre aspas duplas. Corrija um em todo lugar com localizar e
  substituir, ou edite qualquer acorde à mão na partitura.
- **Ouça um plano e exporte-o.** A aba **Notação** da janela Partitura toca o plano como você o
  editou, destacando a nota em que está, com cada linha tocada por um instrumento que o estilo
  cita — um violão, um piano, cordas, um sintetizador — e bateria quando o estilo pede. **Baixar
  MIDI** salva a partitura para uma DAW, uma faixa para cada parte: as linhas de vocal e de instrumento, os
  acordes com o baixo, e a bateria quando o estilo pede, cada uma com o seu instrumento General MIDI.
- **Grave uma melodia sua.** Cante ou cantarole num microfone (com autotune opcional), ou toque uma
  melodia num instrumento, como um violão, numa interface de áudio, com metrônomo, contagem inicial e
  retorno no fone (para o menor atraso, use o monitoramento de latência zero da sua interface de áudio
  em vez disso). **Desenvolver em música completa** faz o YuE2 escrever uma música inteira em volta desses poucos compassos,
  com a sua melodia em cada refrão, cantada pela voz que você escolher, com a letra que você escrever ou rascunhar.
- **Importação e audição de MIDI.** Solte um arquivo Standard MIDI (`.mid`, `.midi`) no modo Cover
  para gerar takes diferentes, muitas vezes inusitados, de melodias originais. O app separa as faixas em
  melodia vocal, acompanhamento e acordes, extrai a letra embutida e oferece audição de áudio em alta
  fidelidade via FluidSynth e SoundFonts General MIDI incluídos (`.sf2`).
- **Stems.** Extraia vocal, bateria, baixo, outros e, opcionalmente, guitarra e piano, na GPU, na
  fila do motor, quando ele tem Demucs; caso contrário, na CPU. Ou divida só em vocal e
  instrumentos, para uma faixa de acompanhamento.
  Baixe-os um a um ou num zip.
- **Espaços.** Separe os takes por projeto: um espaço por música, por álbum ou para esboços. Crie,
  renomeie e exclua espaços, e mova um take de um para outro.
- **Valores de amostragem por número.** A Variedade do plano e a Interpretação definem a amostragem do modelo para você; Avançado+ →
  Amostragem permite definir temperature, top_p, top_k e repetition_penalty à mão para qualquer uma das etapas, um valor de cada vez.
- **Notas nos takes.** Guarde algumas palavras suas em qualquer take: para que serve, a parte a manter, o que cortar. A
  busca encontra takes pelas notas, e o arquivo de receita de um take leva a nota dele.
- **A receita de um take como arquivo.** Salve a letra, a partitura, as seeds e as configurações de um take num arquivo pequeno, sozinho ou junto
  com o áudio e, para um cover, com a gravação dele, e importe-o como o mesmo take em qualquer um dos motores: para guardar uma receita, ou
  para compartilhá-la com outra pessoa que usa o Yeufonic. Um cover salvo com a gravação chega inteiro, ligado a essa gravação,
  e a harmonia vocal de um take vem junto.
- **Salve um take como vídeo.** Um take com imagem pode ser salvo como um MP4 que mostra a imagem durante toda a
  música, que apps de mensagem como o WhatsApp enviam e tocam como vídeo, e não como arquivo.
- **Salve um take para uma DAW.** Um zip com o take em WAV de 24 bits, os stems, a partitura em MIDI e ABC, uma
  cifra com o andamento e o tom, e a receita, para continuar numa DAW.
- **Faixa de clique com detecção de batidas (C).** Ligue ou desligue **C** ao lado do player (ou aperte **C**) para
  ouvir um clique de woodblock ao vivo acompanhando o tempo real do take (com tempos fortes acentuados), ou marque
  **Incluir faixa de clique** em **Salvar** para incluir um MP3 alinhado em 0:00 no seu download (em um zip junto com
  FLAC, WAV, MP3 ou Vídeo, adicionado diretamente ao zip de **Para uma DAW**, ou salvo sozinho quando nenhum formato
  está selecionado). Roda na CPU usando o Beat This! (MIT), resolve ambiguidade de andamento 2× / ½× usando o cabeçalho
  `Q:` da partitura quando presente e guarda as batidas em cache ao lado do áudio. Ajuste o nível (20%–200%) em
  **Configurações → Áudio, takes e stems**.
- **Tentar mais, e Comparar.** Renderize um take de novo como um conjunto de seeds novas, ou com outras intensidades
  do planejador do LoRA, depois toque os que você marcar uns contra os outros a partir do mesmo ponto da música, com
  volume igualado e uma audição às cegas opcional.
- **Takes guardados dentro do take de onde vieram.** Os takes que Variações, Tentar mais e Checkpoints
  fazem ficam guardados dentro do take a partir do qual foram feitos, então um espaço lista músicas, e não cada
  render de cada uma. Um botão que aparece no cartão quando o take tem algum abre-os num
  painel embaixo dele, onde cada um é um take como qualquer outro e pode ser tirado para ficar sozinho.
- **Uma imagem para cada take.** Cada take novo ganha uma imagem da música, mostrada atrás do cartão do take,
  no topo do painel do take e atrás do editor (desenhada neste PC, ela espera até a música ficar pronta, então nunca
  a atrasa): uma descrição é feita a partir do título, do estilo e das primeiras palavras, sem LLM, e então
  o FLUX.2 klein, o FLUX 3 klein ou o FIBO 2.0 a desenha neste PC em poucos segundos (opções de instalação ou comandos auxiliares; o FLUX.2 klein 9B e o
  FLUX 3 klein do ComfyUI podem ser adicionados à mão com instruções passo a passo no guia), ou o modelo de imagem do LLM externo a desenha, e o fundo dela é removido. O botão **Imagem** do editor faz uma nova ou volta
  ao fundo simples. Sem nenhuma forma de desenhar, não há imagens.
- **O estúdio de artwork (A).** Molde a imagem de um take: um prompt guiado (o estilo padrão ou o seu, o título,
  o estilo e a letra de onde partir, um título escrito pelo modelo, desgaste de capa de disco) ou o seu próprio prompt enviado como está; texto
  sobre a imagem (um título, uma linha de artista e mais), com fontes, cores, borda de capa e arrastar para posicionar,
  que continua editável depois de salvo e pode ser usado nos outros takes de um espaço; o gerador de prompt, o gerador de imagem e a
  seed desta imagem; enviar ou baixar a capa, com ou sem o texto. As imagens anteriores ficam em
  **Capas anteriores**, até doze, para ver e trazer de volta, com texto e tudo. Um FLAC ou MP3 salvo a partir do take
  leva a capa e o artista.
- **Uma biblioteca.** Cada take guarda a partitura, o estilo, a letra, a seed e as configurações, para que possa ser
  reproduzido, retrabalhado, marcado com estrela ou excluído. Busque por título, estilo, letra ou LoRA, num espaço ou
  em todos. Marque vários cartões e um botão apaga todos eles. Teclas únicas agem sobre o take escolhido:
  masterização, editar, detalhes, normalizar, Variações, Tentar mais, estrela e excluir.
- **Um player persistente em todas as telas.** Uma forma de onda de verdade em que você clica para pular, anterior e próximo pela
  biblioteca (ou pelas passagens do Histórico de Rolls no Jam), saltos de dez segundos, repetir, loop A–B, velocidade e volume, e um fade-out para um take que termina de forma abrupta (ouvido enquanto toca, gravado num arquivo salvo), com atalhos de teclado. O player de baixo continua visível e sem interrupção quando você abre ou fecha o Jam ou o editor, e clicar no título que está tocando, no canto inferior esquerdo (que pulsa enquanto há áudio tocando), sempre leva direto ao take que está tocando — ou reabre a página do Jam dele quando uma passagem do Jam está tocando. Os botões **C**, **J** e **A** ao lado dele ligam ou desligam a faixa de clique com detecção de batidas ou abrem o take escolhido no Jam ou no estúdio de artwork, acesos quando está ativa ou quando o take tem passagens do Jam ou uma imagem.
- **Playlists e Curtidas.** Agrupe takes em playlists personalizadas e navegue pelas suas músicas com estrela numa
  tela dedicada. Ordene por título, duração ou data de inclusão, clique no título de qualquer música para ir direto ao
  espaço dela na biblioteca, e toque faixas diretamente com controles que aparecem ao passar o mouse sobre a arte.
- **Visualizador de áudio e exibição da letra.** Um visualizador expansível mostra barras de frequência
  em tempo real, osciloscópio de forma de onda ou displays circulares de frequência ao lado de uma letra rolável,
  com temas de cores configuráveis — ou a própria marca do Yeufonic, respirando com a música. **Nenhum**
  mostra só a imagem do take, parada, para um computador que não dá conta das cenas em movimento.
- **Avisado quando sai uma versão nova.** A cada quatro horas o app pergunta ao seu próprio site se existe uma versão
  mais recente — uma requisição, nada mais sai do computador. Quando existe, uma pílula discreta ao lado da
  versão e **Procurar atualizações** no menu oferecem o instalador (Windows) ou os dois comandos
  que atualizam uma cópia Docker. Qualquer um dos dois pode ser desligado em Configurações.

<a id="jam"></a>
## Jam

O Jam serve para experimentar outros takes de uma música que você já tem, sem parar a música. Abra-o a partir de um take (**Jam** no
painel do take, ou **J**), e esse take é o **Seed**. O Jam compartilha o player persistente de baixo — abrir ou fechar o Jam nunca interrompe a reprodução, e clicar no título pulsante de uma passagem que está tocando, no canto inferior esquerdo, leva você de volta direto à página do Jam dela de qualquer lugar do app. Mude o som (gêneros, instrumentos, produção e ritmo,
cada um com a sua intensidade, ou um estilo salvo ou um LoRA), o clima num painel de Escuro a Claro e de Calmo a Energético, o
andamento, quem canta (com um botão **Letra** na linha Vocal para ajustes de palavras por passagem, ou **Escrever letra** para uma letra nova), e aperte **Roll**, ou o dado ao lado dele para uma seed nova com todas as configurações mantidas. Uma passagem curta mantém a melodia e os acordes da música e os toca com o som
novo, trocando enquanto a anterior fica em loop. **Plan & Roll** escreve um arranjo novo em vez disso, para uma mudança maior que
o som. **Sincronizar** no **Histórico de Rolls** (ligado por padrão quando há duas faixas) alterna instantaneamente entre o Seed e qualquer passagem exatamente no mesmo ponto da reprodução (usando o botão **Tocar** de cada cartão, os botões **Anterior / Próximo** do player, **Shift+Esquerda / Shift+Direita**, ou **0** para o Seed, **1–9** para **Passagem #1–#9** e **Shift+0–9** para **Passagem #10–#19** — e combine com o loop **A–B** do player para comparar uma única seção). Clique em qualquer passagem para construir a próxima sobre ela, abra uma no editor para ajustá-la até virar um take próprio, e renderize a que você gostar como uma música completa no seu espaço:

[![Jam](docs/screenshots/jam.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/jam.png)

O [guia do usuário](app/static/guides/pt-BR.md#jam-jam) tem os detalhes.

<a id="music-videos"></a>
## Clipes

Transforme um take em um clipe. Diga quem canta, escolha um visual, e o app escreve uma história para a música,
desenha as cenas e as filma plano a plano, com os lábios do cantor seguindo a letra. Você pode ler a história, revisar
cada cena antes de filmar qualquer coisa e refazer um só plano sem repetir o resto. Há exemplos em
**[yeufonic.com/videos](https://yeufonic.com/videos/)** e no [YouTube](https://www.youtube.com/playlist?list=PLFbuXKGrUf8M).

Precisa do motor ComfyUI e de uma placa de vídeo NVIDIA, no Windows, Linux ou Docker, e de cerca de 60 GB livres no
disco. Foi testado em uma RTX 4070 Ti SUPER com 16 GB de memória de vídeo, em um PC com 64 GB de RAM. O modelo de
vídeo é maior que a memória dessa placa, então o ComfyUI mantém parte dele na RAM do PC. Placas menores também
conseguem, mas bem mais devagar: um usuário fez vídeos de músicas inteiras em uma RTX 4060 com 8 GB, em um PC com 32
GB de RAM. Como referência, o vídeo de uma música de 3 minutos leva cerca de 30 a 40 minutos na placa de 16 GB,
enquanto a de 8 GB levou cerca de 30 minutos para cada minuto de música.

O modelo de vídeo, o LTX-2.5 da Lightricks, é um download opcional de 40 GB que o instalador adiciona: marque
**Music videos (LTX-2.5)** no Windows, escolha-o em `yeufonic setup` no Linux ou execute
`sh scripts/fetch-models.sh --videos` com o Docker. O guia explica isso e um primeiro vídeo passo a passo:
[Clipes](app/static/guides/pt-BR.md#clipes-music-videos).

<a id="style-loras"></a>
## LoRAs de estilo

Um LoRA é um arquivo pequeno que inclina o YuE2 para um som: um gênero, uma tradição, um estilo de produção.
Coloque um em `models/loras/` e aperte **Ler de novo**, ou use **Instalar**, e ele aparece na lista **LoRA
de estilo** nas configurações de som do editor, nos três modos. **Baixar** entrega um a outra
pessoa. Aqui está ele no editor, escolhido, com as intensidades e a palavra-gatilho no estilo:

[![LoRA de estilo](docs/screenshots/style-lora.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/style-lora.png)

Normalmente são arquivos que outras pessoas publicaram, por exemplo no Hugging Face, e
o trabalho do app é torná-los utilizáveis sem que você precise saber como são montados:

- **Duas intensidades, porque um LoRA tem duas metades.** *Planejador* molda o que é tocado: o plano
  da partitura — forma, harmonia, fraseado — e depois a música que um render escreve a partir dele. *Som* molda o áudio. Um arquivo que
  tem só uma metade deixa a outra intensidade acinzentada, e um arquivo que este motor não consegue carregar
  aparece assim na lista, em vez de falhar em silêncio dentro de um render.
- **A palavra-gatilho é cuidada por você.** A maioria desses arquivos faz muito pouco se o texto do estilo
  não começar com a palavra com que foram treinados. Escolher um LoRA coloca o gatilho dele no início do
  Estilo, trocar o substitui, e Nenhum o remove.
- **Cada um diz o que é.** A lista é agrupada por publicador, e cada entrada traz a
  descrição do próprio autor e as intensidades sugeridas, na opção e numa dica. Um LoRA seu
  ganha o mesmo com um `.txt` ao lado dele: na primeira linha o nome, uma linha `Trigger:`, depois a
  descrição.

O [guia do usuário](app/static/guides/pt-BR.md#loras-de-estilo-style-loras) tem os detalhes, incluindo links para LoRAs de terceiros
que você pode importar no Yeufonic.

<a id="recorded-voices"></a>
## Vozes gravadas

Uma voz gravada é a voz de um cantor, treinada a partir de gravações dele cantando: você, ou o cantor de um corpus. Abra
**Vozes** no menu para criar uma, depois escolha-a no campo **Voz gravada** do editor, nos três modos. Um
take que a usa é renderizado normalmente; depois o vocal dele é separado do acompanhamento, cantado de novo nessa voz e
mixado de volta. Aqui está uma voz feita das gravações de alguém, treinada, com as configurações e aquilo com que aprendeu:

[![Vozes gravadas](docs/screenshots/voices.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/voices.png)

É opcional. Com Docker, roda num contêiner próprio ao lado do motor:

```sh
sh scripts/fetch-models.sh --voice      # about 1.1 GB into models/voice/
echo COMPOSE_PROFILES=voice >> .env
docker compose up --build
```

- **A sua própria voz, ou o cantor de um corpus.** **Nova voz** cria uma voz de gravações ou uma treinada com as
  músicas de um corpus. Uma voz de gravações reúne as gravações na página dela: **Gravar…** abre o gravador embutido e adiciona
  cada take à medida que é cantado, nunca com autotune; **Enviar…** aceita arquivos de áudio; **Da biblioteca…** adiciona gravações
  que você já tem, como um vocal que gravou para um cover, sem copiá-las. Uns dez minutos de canto
  cobrindo a sua extensão bastam, e a página vai somando.
- **Só é separado o que precisa ser separado.** Cada gravação diz se é uma voz sozinha ou uma música com
  acompanhamento. Uma voz sozinha, como uma cantada no gravador, é usada como está, o que é mais rápido e dá uma
  voz mais limpa; uma música é separada antes com o BS-Roformer.
- **Configurações que pertencem à voz, e ao take.** **Oitava** sobe ou desce a voz para um cantor cuja
  extensão fica longe da do take, **Nível do vocal** e **Nível dos instrumentos** definem o equilíbrio da remixagem, e
  **Semelhança** o quanto ela se mantém fiel aos sons do próprio cantor (mais alto soa mais como ele, e pode soar mais
  processado; em 100%, palavras que o cantor nunca foi ouvido cantando podem sair embaralhadas, e uma linha embaixo avisa).
  **Gate final** atenua suavemente caudas baixas de reverberação e vazamentos no fim das frases, **Detecção** define o quanto o rastreador de afinação
  precisa estar confiante antes de cantar um quadro como nota afinada, e **Tom mínimo** marca as frequências abaixo da nota mais grave do
  cantor como não vozeadas — subir **Gate final** (*Firme* / *Precisa*) e **Detecção** (*Rigoroso* / *Muito rigoroso*) remove
  artefatos graves parecidos com gemidos no fim dos versos cantados. Elas são os padrões da voz na página dela; tanto o editor quanto o
  **Jam** mostram as treze configurações sob a voz escolhida para mudar num take, e um arquivo de take as leva junto.
- **Ouça antes de o take ser feito.** **Formante** deixa a voz maior e mais grave ou menor e mais brilhante, mantendo a
  afinação, e **Mistura** a combina com o vocal renderizado de onde ela foi feita. No editor, **Configurações** ao lado da
  voz escolhida abre tudo isso, e **Ouvir** toca a voz cantando um loop curto, de homem ou de mulher, feito
  com o Yeufonic, em repetição enquanto as configurações mudam. **Salvar como nova voz…** guarda o que você ouve como uma voz
  própria, compartilhando o modelo. Instalações Docker reconstroem o serviço de voz para isso (`docker compose up -d --build`).
  Loops seus se juntam aos dois: uma gravação curta de uma voz cantando sozinha e seca, de 15 a 30 segundos, colocada na
  pasta `voice-loops` da biblioteca (aqui `data/voice-loops`; na instalação do Windows, dentro da pasta `data` dela, a menos que
  `data_dir` indique outra), é listada pelo nome do arquivo (FLAC, WAV, MP3, M4A, OGG ou Opus).
- **O treino espera a vez dele na GPU**, como o de um LoRA, e mostra o progresso na pílula de tarefas. Configurações →
  *Treinamento de vozes* define com quanto canto uma voz aprende, por quantas passagens e a arquitetura do treinador (**RefineGAN**
  por padrão, pedindo confirmação antes de baixar os pesos se forem ignorados na instalação, ou **HiFi-GAN**); o lote acompanha a
  memória da GPU. **Baixar voz** salva uma voz treinada para dar a alguém, e **Importar uma voz…** adiciona uma, ou um modelo RVC/Applio
  de outro lugar (o zip dele, ou o `.pth` e o `.index` escolhidos juntos). Uma voz importada sem o índice
  pode recebê-lo depois com **Adicionar o índice…**, já que a Semelhança se apoia nele.
- **Vozes prontas.** Vozes de IA de exemplo, modelos RVC feitos por outras pessoas, podem ser obtidas em sites como
  [voice-models.com](https://voice-models.com/). **Importar uma voz…** aceita o zip do jeito que foi baixado.

O resultado é um vocal convertido sobre um acompanhamento separado, então não soa tão integrado quanto um vocal que o próprio YuE2
cantou; gravações limpas e secas dão a voz mais limpa. Na instalação do Windows é um componente do instalador,
**Recorded voices**, e não um contêiner, e no Mac uma opção da configuração (`setup.sh --voices`), onde uma
voz treina e canta na GPU do Mac.

<a id="training-a-lora"></a>
## Treinar um LoRA

Abra **Corpus** no menu. O app prepara um **corpus**: uma pasta de músicas. Normalmente seria
de um artista ou de um gênero para usar no treino do seu LoRA. Cada faixa tem o vocal
separado, o tom, o andamento e as seções encontrados e a letra rascunhada. Depois você o exporta como um
conjunto de treino e treina um LoRA de estilo com ele. **Executar tudo** faz as três coisas uma após a outra, para
um corpus grande pelo qual você prefere não esperar. O treino ocupa a GPU até terminar, e o
LoRA aparece na lista LoRA de estilo, com um chip de estilo para cada música com que aprendeu. O treino
também salva um checkpoint a cada 50 passos, agrupado sob o LoRA na lista, e o formulário **Editar** de um corpus
os lista execução por execução, com os tamanhos, para excluir os que você não precisa. Cada um dá a sua própria
leitura do estilo. Com o LoRA escolhido, **Checkpoints** ao lado de **Excluir LoRA** faz o que o
painel faria uma vez em cada um deles, com uma seed, para você compará-los de ouvido. Para economizar
espaço, **Checkpoints de treino** em Configurações pode excluí-los quando o treino termina. Para compartilhar um LoRA, aperte **Baixar** sob o seletor: o zip leva
os chips dele, e a outra pessoa o adiciona com **Instalar**.

Os seus corpus, um corpus por artista ou gênero:

[![Corpus](docs/screenshots/corpora.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/corpora.png)

Um corpus, analisado, exportado e treinado, com o tom e o andamento de cada música:

[![Um corpus](docs/screenshots/corpus.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/corpus.png)

Ele faz mais numa música a partir de um prompt, onde o LoRA escreve a melodia. Normalmente funciona melhor com Planejador e Som em até
cerca de 0,70, mas experimente para achar o ponto ideal e salve-os como padrão para o LoRA. Num cover a sua gravação define a melodia, então
você pode manter o Som mais perto de 0,50. O [guia do usuário](app/static/guides/pt-BR.md#corpus-e-treinar-um-lora-corpora-and-training-a-lora) explica
passo a passo.

Toda música analisada nos seus corpus está pronta para cover: escolha-a na lista de gravações, escolha um
LoRA e renderize, sem transcrição nem extração de letra para esperar. O estilo é preenchido com
aquele com que a música foi aprendida. Veja
[Fazer um cover de uma música de um corpus](app/static/guides/pt-BR.md#fazer-um-cover-de-uma-m%C3%BAsica-de-um-corpus-covering-a-song-from-a-corpus).

Treinar com o modelo recomendado de qualidade total (BF16) precisa de cerca de 12,5 GB de memória de GPU, a maior parte
enquanto prepara as músicas (o modelo INT8 de pouca memória treina com cerca de 6 GB), e a janela Treinar
avisa quando há menos livre.

Quantos passos uma execução treina, e o quanto ela pode aprender, pode ser mudado: veja
[Variáveis de ambiente](#training).

Vem ligado por padrão. `TRAINING_ENABLED: "0"` no app o remove, e `WITH_TRAINER=0` deixa
o treinador fora da imagem do motor.

<a id="on-windows-without-docker"></a>
## No Windows, sem Docker

Um instalador pequeno configura o Yeufonic de forma nativa no Windows.
Ele não precisa de Docker, nem de WSL, nem de direitos de administrador. Executar um instalador mais novo atualiza automaticamente uma
instalação existente, e executá-lo de novo também é a forma de mudar o tamanho do modelo (abaixo).

**Você precisa de:**

- Windows 10 22H2 ou Windows 11, 64 bits.
- Uma placa de vídeo NVIDIA, série RTX 30 ou mais nova, com um driver recente. 12 GB de memória de vídeo são
  recomendados, e 8 GB funcionam para fazer músicas. Com 6 GB ou menos, escolha um modelo menor: o modo de pouca VRAM
  do ComfyUI, ou o tamanho Compact ou Low-VRAM do yue2.cpp, que roda numa placa de 4 GB (veja
  [Escolher um tamanho de modelo](https://github.com/yeufonic/yeufonic#choosing-a-model-size)). Treinar um LoRA pode
  precisar de mais VRAM: cerca de 12,5 GB livres enquanto prepara as músicas, então 16 GB é o mínimo prático
  ao usar o modelo BF16 recomendado. Uma placa de 8 GB pode ser usada para treino se o modelo INT8 for
  escolhido na instalação. Placas AMD e Intel não são suportadas.
- 16 GB de RAM e cerca de 30 GB livres em disco, mais à medida que a sua biblioteca cresce.
- Uma conexão com a internet para cerca de 27 GB de downloads (23 GB com o modelo menor de pouca memória, veja
  [Escolher um tamanho de modelo](#choosing-a-model-size)), a maior parte modelos. A prévia da partitura
  baixa as próprias amostras de notas à medida que são tocadas, cerca de 7 MB para cada instrumento.

O instalador verifica tudo isso antes de baixar qualquer coisa.

**Instalando:**

| | |
|---|---|
| [![Welcome: a placa de vídeo e os termos](docs/screenshots/installer-welcome.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-welcome.png) | [![Setup: o motor, o tamanho do modelo e os complementos](docs/screenshots/installer-setup.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-setup.png) |
| [![Install: o progresso e o log da instalação](docs/screenshots/installer-install.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-install.png) | [![Done](docs/screenshots/installer-done.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/installer-done.png) |

1. **Baixe** `Yeufonic-Setup-<version>.exe` da
   [versão mais recente](https://github.com/yeufonic/yeufonic/releases/latest).
2. **Execute-o.** O instalador ainda não é assinado, então o Windows pode dizer *Windows protected your PC*.
   Escolha *More info*, depois *Run anyway*.
3. **Escolha as suas opções.** O instalador abre em **Welcome**, que mostra a sua placa de vídeo e recomenda um
   motor e um tamanho de modelo para ela. Depois:
   - Aceite os termos e aperte **Next** para ir a **Setup**.
   - Escolha o **motor**: *ComfyUI* (o padrão) faz tudo, incluindo o treino de LoRA; *yue2.cpp*
     é menor, para placas de vídeo com menos memória, e não treina LoRAs (o Corpus dele lista os LoRAs
     instalados, para importar, examinar e excluir).
     [Escolher um motor](#choosing-an-engine) explica como decidir. Para trocar depois, execute o instalador
     de novo e escolha o outro: a sua biblioteca, configurações e LoRAs são mantidos.
   - Escolha o **tamanho do modelo YuE2**: *Full quality* (o padrão, e o que recomendamos) ou *Low
     memory*, um modelo menor para placas de vídeo com pouca memória de vídeo. Para mudar de ideia depois,
     execute o instalador de novo e escolha o outro nesta página; ele baixa o novo e mantém o
     antigo, então voltar não baixa nada. O ComfyUI também tem o *Low-VRAM mode*, para placas de 6 a 8 GB.
     Com o yue2.cpp a mesma escolha são os tamanhos do próprio yue2.cpp: *Standard* (Q8), marcado de início,
     *Full quality* (BF16, 7,2 GB, cerca do dobro de memória de vídeo), e dois para placas menores, *Compact* (Q6)
     e *Low-VRAM* (Q5), que comportam músicas mais curtas. [Escolher um tamanho de modelo](#choosing-a-model-size) explica como decidir.
   - Escolha se quer incluir **Lyric drafts (Gemma 4)**. Deixe de fora se for configurar um
     LLM externo; isso economiza um download de 8 GB (6 GB com o yue2.cpp).
   - Escolha se quer incluir **FLUX.2 [klein]**, desmarcado de início. Ele desenha uma
     imagem de cada take neste PC, cerca de 8 GB para baixar. Deixe de fora se o seu LLM externo puder
     desenhá-las (o Gemini pode), ou se você não quiser imagens.
   - Escolha se quer incluir **FIBO 2.0 (take pictures)**, desmarcado de início: imagens fotográficas
     dos takes com o complemento turbo dele (só ComfyUI, placa de 16 GB recomendada, CC BY-NC 4.0,
     só para uso não comercial, cerca de 15,6 GB para baixar).
   - Escolha se quer incluir **Style LoRAs**, desmarcado de início: 41 LoRAs de estilo dos seus
     autores (chanson, canzone, vozes búlgaras, qawwali, reggae militante, J-pop, dream pop, hip-hop old
     school, instrumental árabe, rock de maqam árabe e 16 concept sliders), cada um com a palavra-gatilho e as intensidades sugeridas, 4,2 GB para
     baixar. São CC BY-NC 4.0; [o repositório deles](https://huggingface.co/pshields/yue2-style-loras)
     credita cada autor.
   - Escolha se quer incluir **Music videos (LTX-2.5)**, desmarcado de início: o modelo que filma os
     [clipes](#music-videos) (só ComfyUI, LTX-2.x Community License, cerca de 40 GB para baixar).
     Marcá-lo marca também o Gemma e o FLUX.2 klein, que escrevem a história e desenham as cenas.
   - Escolha se quer incluir **Recorded voices**, marcado de início: treine a voz de um cantor a partir de
     gravações, suas ou das músicas de um corpus, e faça um take ser cantado com ela (veja [Vozes gravadas](#recorded-voices)).
     Cerca de 4 GB para baixar; desmarque se não for usar.
   - Mantenha ou mude a pasta. O padrão é `%LOCALAPPDATA%\Programs\Yeufonic`. Cada parte diz se já está
     instalada, e o rodapé da página o que será baixado.
4. **Espere a instalação.** **Install Now** executa a instalação dentro da janela do instalador, com o progresso e,
   em **Show install log**, tudo o que ela faz: verifica o PC, depois baixa cada parte do seu próprio
   publicador e a confere com o checksum publicado. Se um download for interrompido, execute o instalador de novo:
   ele continua de onde parou. **Cancel** para tudo.
5. **Inicie o Yeufonic** na página **Done** (marque *Launch Yeufonic when I click Finish*), no menu Iniciar ou na área de trabalho. Ele abre numa janela própria em
   poucos segundos, enquanto o motor termina de iniciar. O ícone dele fica perto do relógio: clique nele para abrir
   a janela, e clique com o botão direito para sair. Fechar a janela deixa o Yeufonic rodando ali, então
   um render ou um treino continua. *Yeufonic (with console)* no menu Iniciar o inicia com uma
   janela que vai relatando o que faz, para quando algo precisa de diagnóstico.

**Portas e pastas:** um `settings.ini` na pasta de instalação as muda. Crie-o com uma
seção `[yue2]` e só as linhas de que precisar, depois inicie o Yeufonic de novo:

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

`engine_args` acrescenta opções ao comando que inicia o motor (ComfyUI), para quando ele se comporta mal num PC específico;
o próprio `--help` dele as lista. Deixe de fora a menos que precise. `cpp_engine_args` faz o mesmo para o yue2.cpp, cujas
opções são diferentes: uma instalação que trocou do ComfyUI mantém o `engine_args` dela para voltar, e o yue2.cpp
não o vê.

`unload_when_idle` diz quando o motor é chamado a liberar a memória da placa de vídeo. `auto` (o padrão)
a libera depois da imagem de um take, para que o FLUX.2 klein não fique carregado embaixo das suas músicas e de outros programas;
`1` também a libera sempre que o trabalho do motor acaba, ao custo de carregar o modelo de música de novo para o
próximo take; `0` nunca a libera.

`data_dir` é onde fica a biblioteca (por padrão, `data` na pasta de instalação). `import_roots`
são as pastas a partir das quais um corpus pode ser montado, separadas por vírgulas (por padrão, a sua pasta de usuário).
A janela é o modo de app do seu navegador padrão quando ele tem um (Chrome, Edge, Brave ou Vivaldi),
e caso contrário o do Microsoft Edge, que vem com o Windows. De qualquer forma ela usa um perfil próprio,
então nada da sua navegação entra nela. `window = browser` abre o Yeufonic como uma aba comum no
seu navegador padrão.
As outras configurações são variáveis de ambiente: veja [Variáveis de ambiente](#environment-variables).

**Atualizando:** execute o instalador mais novo. O app avisa quando existe um: a pílula ao lado da versão o baixa
para você. A sua biblioteca, configurações e modelos são mantidos, e só o que mudou é baixado.

**Mudando o motor, o tamanho do modelo ou os complementos:** execute o instalador de novo (o que você tem, ou um mais novo) e escolha
diferente na página Setup dele.

**Desinstalando:** use *Configurações → Aplicativos*. Ele pergunta duas coisas:
- **Manter a sua biblioteca?** As suas músicas, takes, corpus e LoRAs. Sim, a menos que você diga o contrário.
- **Manter também os modelos baixados?** Ele mostra o tamanho deles. Não, a menos que você diga o contrário, para que o
  espaço seja liberado.

O que for mantido fica na pasta de instalação, e instalar de novo o encontra lá, então os modelos mantidos
não são baixados outra vez. Excluir essa pasta o remove.

**Se algo der errado:**
- **Logs:** a pasta `logs` dentro da pasta de instalação tem `install.log`, `engine.log` e
  `app.log`, e com o yue2.cpp `gemma.log` e `pictures.log` para os complementos dele.
- **Reparar:** *Repair Yeufonic* no menu Iniciar executa a instalação de novo.
- **Docker ao mesmo tempo:** uma cópia Docker do Yeufonic usa as mesmas portas e a mesma GPU,
  então pare uma antes de iniciar a outra.

<a id="requirements"></a>
## Requisitos

- No Windows ou no Linux, recomenda-se uma GPU NVIDIA com 12 GB de VRAM ou mais, com 16 GB de RAM no sistema. Vale a pena
  tentar uma placa de 8 GB: o ComfyUI move o que não cabe para a RAM do sistema, então ainda funciona, embora
  placas menores costumem ter chips mais lentos e os renders demorem mais. Treinar um LoRA localmente precisa de
  mais: com BF16, cerca de 12,5 GB de VRAM livres enquanto prepara as músicas, então 16 GB de VRAM na GPU
  e 32 GB de RAM no sistema são o mínimo prático (o motor coloca os pesos de 11,5 GB do YuE2
  e os caches do dataset na memória do host; no WSL2, defina `memory=32GB` no `.wslconfig`). Uma placa de 8 GB
  pode ser usada para treinar LoRAs se você usar o modelo INT8. De qualquer forma, você sempre pode usar
  LoRAs treinados em outro lugar. Esses números são do ComfyUI: para uma placa com menos memória,
  o motor yue2.cpp é o que escolher (veja [Escolher um motor](#choosing-an-engine)); o tamanho Low-VRAM dele
  roda numa placa de 4 GB, com músicas mais curtas (veja [Escolher um tamanho de modelo](#choosing-a-model-size)).
- Docker com o NVIDIA container toolkit, para que os contêineres vejam a GPU.
- Um driver NVIDIA que suporte CUDA 13.0: a linha de cima do `nvidia-smi` diz `CUDA Version: 13.0` ou mais.
  Com um driver mais antigo, coloque `TORCH_CUDA=cu128` no `.env` antes de construir o motor. Tudo funciona nele,
  mas o modelo de pouca memória fica bem mais lento (veja [Escolher um tamanho de modelo](#choosing-a-model-size)). Isso vale
  para o ComfyUI: as imagens prontas do yue2.cpp precisam de CUDA 13.0.
- Cerca de 30 GB de disco com o ComfyUI (menos com o yue2.cpp), mais à medida que a sua biblioteca cresce.
- Linux, ou Windows com WSL2 ou Docker Desktop. Foi construído sobre o WSL2; o Windows com
  Docker Desktop precisa de algumas configurações, abaixo.  Como alternativa, no Windows, [o instalador](#on-windows-without-docker) não precisa de nada disso.
- Resolução de tela mínima de 1920x1080, embora o Yeufonic funcione melhor em telas de resolução maior
- A versão para macOS foi testada num Mac mini com M4 e 24 GB de RAM, e num com M4 Pro e 48 GB, que renderiza cerca de duas vezes mais rápido.

<a id="choosing-a-model-size"></a>
## Escolher um tamanho de modelo

O YuE2 vem em dois tamanhos para o ComfyUI (o yue2.cpp tem os seus, descritos em
[docs/ENGINES.md](docs/ENGINES.md)). Uma instalação tem um deles: **qualidade total** (BF16, 7,8 GB), que é o que
recomendamos, ou **pouca memória** (INT8, 4,0 GB), uma cópia menor para placas de vídeo com pouca memória
de vídeo. O instalador do Windows pergunta qual na página Setup; com Docker, `sh scripts/fetch-models.sh`
baixa a qualidade total e `sh scripts/fetch-models.sh --int8` a de pouca memória; o app usa a que estiver
em `models/checkpoints`, e essa é toda a escolha que há. Com os dois arquivos lá ele usa a qualidade total,
e `YUE2_CHECKPOINT=int8` no `.env` escolhe a outra, então uma instalação Docker pode manter as duas e trocar (reinicie
com `docker compose up -d`). No Windows, para mudar depois, execute o instalador de novo e escolha diferente
(a que você deixa é mantida, então voltar não baixa nada). A página de Configurações não faz a troca, e **Sobre** diz qual está em uso.

| | Qualidade total (BF16) | Pouca memória (INT8) |
|---|---|---|
| Download | 7,8 GB | 4,0 GB |
| Memória de vídeo que um render acrescenta | cerca de 8 GB | cerca de 5 GB |
| Treino de LoRA | sim (recomendado) | sim (com o modelo INT8) |
| Som | o modelo como foi lançado | uma cópia comprimida; na nossa audição soou bem, com e sem o decodificador de acabamento de produção |

**O que esperar.** Cronometramos uma música curta num PC: uma RTX 4070 Ti SUPER (16 GB) num link PCIe 3.0 x16
com 64 GB de RAM, usando o motor da instalação do Windows (CUDA 13.0). Para ver o que placas menores fariam,
o resto da memória da placa foi reservado para que só a quantidade abaixo ficasse livre. São execuções
únicas, então leia-as como uma comparação entre as duas colunas, não como números para o seu PC.

| Memória de vídeo livre para o motor | Qualidade total: escrever o plano, depois renderizar | Pouca memória: escrever o plano, depois renderizar |
|---|---|---|
| bastante (cerca de 13 GB) | 10 s, depois 32 s | 10 s, depois 27 s |
| cerca de 6 GB, uma placa de 8 GB com o Windows rodando | 10 s, depois 32 s | 10 s, depois 28 s |
| cerca de 5 GB, uma placa de 6 GB | 182 s, depois 305 s | 10 s, depois 29 s |

- **Uma placa com 8 GB ou mais** rodou o modelo de qualidade total na velocidade máxima aqui. O motor move o que
  não cabe para a RAM do sistema, e um PC com bastante RAM faz isso com pouco custo. Um PC com menos RAM, ou
  RAM mais lenta, pode ficar lento antes.
- **Com cerca de 5 a 6 GB livres** o modelo de qualidade total ficou dez vezes mais lento ou mais, e o de pouca memória
  não. É para isso que ele serve.
- **A velocidade depende do software em volta do modelo.** O modelo de pouca memória precisa do PyTorch construído para
  CUDA 13.0, que tanto a instalação do Windows quanto o motor Docker usam. Num motor construído para CUDA 12.8
  (`TORCH_CUDA=cu128`, para um driver mais antigo) ele renderizou cerca de quatro vezes mais devagar que a qualidade total num
  teste anterior na mesma placa, e **Sobre** avisa.
- **Os LoRAs** (o instrumental, o decodificador de acabamento de produção e os LoRAs de estilo) são aplicados por
  cima de qualquer um dos modelos. Um LoRA de estilo e o decodificador de acabamento rodaram sem erro no modelo de pouca memória;
  não comparamos como soam.

O nosso conselho: use a qualidade total se a sua placa tiver espaço, e experimente a de pouca memória se os renders forem lentos ou
ficarem sem memória.

**Placas menores.** Para uma placa de 6 a 8 GB, o ComfyUI tem um **modo de pouca VRAM**: o modelo de pouca memória com a opção
`--lowvram` do ComfyUI, os modelos descarregados sempre que a fila está vazia, e os stems separados na CPU. Escolha-o
na página Setup do instalador do Windows, com `--low-vram` no Linux, ou com `sh scripts/fetch-models.sh --low-vram`
para Docker (`--no-low-vram` o desfaz). Abaixo disso, use o yue2.cpp, cujos tamanhos **Compact** (Q6) e **Low-VRAM** (Q5)
são feitos para placas de 6 GB e 4 GB: comportam músicas mais curtas, e um plano longo demais para eles diz quanto dele
vai caber. [docs/ENGINES.md](docs/ENGINES.md) tem os detalhes.

**Roda em placas de 4 GB.** Com o motor yue2.cpp e o tamanho Low-VRAM (Q5), o Yeufonic faz músicas, covers e instrumentais numa placa RTX série 30 ou mais nova de 4 GB: músicas de até cerca de dois a três minutos, sem treino de LoRA, e rascunhos de letra e imagens a partir de um LLM externo. Testamos numa placa maior limitada a menos de 3 GB livres; espere que uma placa de 4 GB de verdade seja mais lenta.

**Comparado a um Mac.** Os mesmos testes (uma música de duração completa, um instrumental e um cover de uma gravação de 3 minutos, com as
mesmas entradas e a mesma seed) naquele PC e num Mac mini com M4 Pro (GPU de 20 núcleos, 48 GB), cada um com os dois motores, em
vezes o tempo real: acima de 1, a música é feita mais rápido do que toca. De novo execuções únicas, então leia-as como uma comparação.

| | RTX 4070 Ti SUPER, ComfyUI | RTX 4070 Ti SUPER, yue2.cpp | M4 Pro, ComfyUI | M4 Pro, yue2.cpp |
|---|---|---|---|---|
| Uma música | 1,35x | 2,4x | 0,51x | 0,46x |
| Um instrumental | 0,86x | 1,0x | 0,43x | 0,53x |
| Um cover | 1,9x | 2,9x | 0,47x | 0,44x |

Um M4 básico com 24 GB fez a música a cerca de 0,2x. [yeufonic.com/macos](https://yeufonic.com/macos/) tem o resto.

<a id="choosing-an-engine"></a>
## Escolher um motor

O YuE2 roda num de dois motores, escolhido na instalação. O **ComfyUI** é o padrão e faz tudo o que está
nesta página. O **yue2.cpp**, um motor nativo menor, é para placas de vídeo com menos memória: faz músicas,
covers e instrumentais e, com os complementos, rascunha letras e desenha imagens dos takes no seu PC, mas não
treina LoRAs. [docs/ENGINES.md](docs/ENGINES.md) tem uma tabela do que cada um
faz, como escolher e como trocar: na página Setup do instalador do Windows, ou com Docker
(`sh scripts/fetch-models.sh --cpp`).

<a id="quick-start"></a>
## Início rápido

```sh
git clone https://github.com/yeufonic/yeufonic.git
cd yeufonic
sh scripts/fetch-models.sh          # cerca de 19 GB, e cria as pastas abaixo
# sh scripts/fetch-models.sh --int8   # o modelo menor de pouca memória, em vez disso: veja Escolher um tamanho de modelo
# sh scripts/fetch-models.sh --cpp    # o motor yue2.cpp, em vez disso (5,4 GB): veja Escolher um motor
# sh scripts/fetch-models.sh --low-vram   # uma placa de 6 a 8 GB: veja Escolher um tamanho de modelo (com --cpp, o Q5 do yue2.cpp)
# sh scripts/fetch-models.sh --pictures   # também o FLUX.2 klein (8,3 GB), para desenhar as imagens dos takes aqui
# sh scripts/fetch-models.sh --fibo       # também o FIBO 2.0 (15,6 GB, só ComfyUI, CC BY-NC 4.0)
# sh scripts/fetch-models.sh --loras      # também 41 LoRAs de estilo dos seus autores (4,2 GB, CC BY-NC 4.0)
# sh scripts/fetch-models.sh --videos     # também o modelo de clipes, LTX-2.5 (40 GB, só ComfyUI)
# sh scripts/fetch-models.sh --demos      # também a biblioteca de demonstração Starter Pack (1,7 GB: takes, artwork, masterização, voz e LoRAs)
# sh scripts/fetch-models.sh --demos --reinstall   # o Starter Pack de novo: traz de volta takes de demonstração excluídos ou na Lixeira
docker compose up -d --build
```

Depois abra <http://localhost:8090>.

Com o ComfyUI, a própria página ComfyUI do motor fica em <http://localhost:8189> (no Windows, <http://localhost:8188>),
só nesta máquina e sem login. É o mesmo motor e a mesma GPU que o app usa: uma tarefa executada lá
aparece na fila do app como vinda de fora e atrasa as do próprio app, e o Histórico dela mostra
cada grafo que o app enviou. O guia fala mais sobre isso. Com o yue2.cpp, o mesmo endereço é a página de teste do próprio yue2.cpp.

<a id="build-options"></a>
### Opções de build

Estas precisam de um rebuild, e não de uma configuração.

| Argumento de build | Padrão | O que faz |
|---|---|---|
| `WITH_TRAINER` | `1` | no serviço **engine**. Inclui o treinador de LoRA no build; `0` o deixa de fora, e o Corpus fica oculto. Veja Treinar um LoRA acima |
| `YUE2_TRAINER_REF` | commit fixado | qual commit do ComfyUI-YuE2-Trainer usar, se ele for incluído |
| `COMFYUI_REF` | commit fixado | a partir de qual commit do ComfyUI o motor é construído. Veja Contribuir para saber o quanto ele se distanciou |
| `TORCH_CUDA` | `cu130` | no serviço **engine**: o build CUDA do PyTorch. `cu130` precisa de um driver que suporte CUDA 13.0; `cu128` roda em drivers mais antigos, com o modelo de pouca memória e o Gemma bem mais lentos. Lido do `.env` (`TORCH_CUDA=cu128`), então uma atualização nunca o muda |
| `CUDA_ARCHITECTURES` | todas as placas recentes | só quando os dois servidores do yue2.cpp são construídos aqui em vez de baixados prontos (`YUE2CPP_BUILD=1 sh scripts/fetch-models.sh --cpp`): para quais gerações de GPU NVIDIA construir. O script define `YUE2CPP_CUDA_ARCH` no `.env` para a placa deste PC (`89` para uma RTX 40), o que constrói muito mais rápido que para todas as placas |
| `YUE2CPP_REF` | commit fixado | na imagem **engine-cpp**, construída aqui: qual commit do yue2.cpp construir, com os patches em `engine-cpp/patches` |

Eles são definidos em `build: args:` no `compose.yml`, ou passados na linha de comando:

```sh
docker compose build --build-arg WITH_TRAINER=0 engine
```

O script de download também cria `data/` e `engine-state/output/`. Deixe que ele faça isso, em vez de deixar
para o Docker: uma pasta que o Docker cria para uma montagem pertence ao root, e então o app não consegue gravar a
biblioteca lá. No Linux ele também grava os seus ids de usuário e de grupo no `.env`, como `APP_UID` e
`APP_GID`, e o app roda com eles, então o que ele grava pertence a você. Sem eles roda como
1000:1000. Para defini-los à mão, coloque o seu `id -u` e `id -g` no `.env`:

```sh
APP_UID=1000
APP_GID=1000
```

O app é publicado na porta 8090. Para usar outra, defina `APP_PORT` no mesmo `.env`, por exemplo
`APP_PORT=8095`; o endereço que o motor mostra ao iniciar acompanha.

Uma instalação de antes dessas configurações gravava os arquivos como 1000:1000. Depois de defini-las, passe esses
arquivos para o seu usuário e grupo, e então rode `docker compose up -d`:

```sh
sudo chown -R "$(id -u):$(id -g)" data engine-state/output
```

Os modelos são o YuE2 (planos e renders), o SheetSage2 (transcrição), o Gemma 4 E4B (rascunhos de letra),
o LoRA instrumental do YuE2, e o LoRA decodificador Realaudio e a cabeça do tokenizer; com `--pictures`,
também o FLUX.2 klein 4B com o codificador de texto e o VAE dele; com `--fibo`, o FIBO 2.0 com o complemento turbo,
o codificador de texto e o VAE (só ComfyUI, CC BY-NC 4.0); com `--loras`, os LoRAs de estilo. Baixados depois, o motor os vê na hora:
sem reiniciar.

Só o localhost é publicado, e **não há login**: qualquer um que alcance a porta pode usar o
app. Para acessá-lo de outras máquinas, coloque-o atrás de algo que autentique, e adicione o
nome ou endereço que você usa a `ALLOWED_HOSTS` no compose.yml, senão o app recusa a requisição. Veja
Outras formas de rodá-lo abaixo.

<a id="windows-with-docker-desktop"></a>
### Windows com Docker Desktop

O Docker Desktop roda os contêineres no mesmo sistema Linux WSL2 que o próprio WSL, então o app roda
do mesmo jeito. A configuração em volta exige cuidado:

1. **Use o motor WSL 2.** No Docker Desktop, *Settings → General → Use the WSL 2 based engine*
   precisa estar ligado. O motor Hyper-V mais antigo não alcança a GPU.
2. **Ligue a integração com o WSL** para a sua distribuição, em *Settings → Resources → WSL
   Integration*, depois abra um terminal novo. Sem isso, `docker` num terminal WSL não vê o
   daemon do Desktop. Se o Docker também estiver instalado dentro do WSL, `docker info --format
   '{{.OperatingSystem}}'` diz com qual você está falando: o Docker Desktop se identifica pelo nome, o
   outro mostra o nome da distribuição.
3. **Instale um driver NVIDIA atual** para o Windows. Ele inclui suporte ao WSL; nada é instalado
   dentro do Linux. Confira com `docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi`,
   que deve mostrar a placa, com `CUDA Version: 13.0` ou mais no topo (veja Requisitos se não).
4. **Dê memória suficiente ao WSL.** Ele é limitado a uma parte da RAM do PC: um render precisa de cerca de
   14 GB, e **o treino de LoRA precisa de 32 GB** (para que o motor possa colocar os pesos de 11,5 GB do YuE2
   e os caches de treino na RAM do host sem que o kernel Linux mate o contêiner por falta de memória). Crie
   `%UserProfile%\.wslconfig` com:

   ```ini
   [wsl2]
   memory=32GB
   ```

   Defina pelo menos 14 GB para renderizar ou 32 GB para treinar LoRAs (até a sua RAM menos 2 GB),
   depois rode `wsl --shutdown` e inicie o Docker Desktop de novo.
5. **Clone dentro do WSL, não no C:.** Abra um terminal WSL (o Ubuntu da Store é o mais comum)
   e rode o início rápido lá. Um clone em `C:\` funciona, mas os 19 GB de modelos e a biblioteca
   passam então por uma ponte lenta até o Linux, e o travamento do SQLite é menos confiável através dela.
6. **Rode o script de download nesse terminal WSL**, ou no Git Bash. O PowerShell e o Prompt de Comando
   não conseguem rodar `sh`.

O repositório força finais de linha Unix, então um clone no Windows mantém os scripts executáveis. Se
`sh scripts/fetch-models.sh` ainda mostrar `$'\r': command not found`, o clone foi feito com uma
configuração que se sobrepõe a isso: clone de novo a partir do terminal WSL.

<a id="updating"></a>
## Atualizar

```sh
git pull
docker compose up -d --build
```

No Docker Desktop (Windows), rode isso no seu terminal WSL, dentro da pasta do Yeufonic. Primeiro confira se
`docker info --format '{{.OperatingSystem}}'` diz *Docker Desktop*. Se mostrar a sua distribuição Linux,
o `docker` está falando com outro motor, e a atualização seria reconstruída lá.

O banco de dados se migra sozinho na primeira inicialização. Leia as notas da versão para ver se há algo a fazer
à mão, como uma configuração nova no `compose.yml`.

Para mudar o motor, o tamanho do modelo ou os complementos, rode `sh scripts/fetch-models.sh` com o que quer mudar (o `--help` dele lista
as opções), depois `docker compose up -d --build`. Windows, Linux nativo e Mac: veja
[Instalar, atualizar, mudar](#install-update-change).

<a id="moving-from-yue2-studio"></a>
## Migrar do YuE2 Studio

O Yeufonic é o YuE2 Studio com outro nome, então a sua biblioteca, configurações, LoRAs e modelos vêm
como estão.

**No Windows,** execute o instalador do Yeufonic. Ele encontra o YuE2 Studio e o atualiza onde está,
na própria pasta, e substitui os atalhos e a entrada na lista de Aplicativos por outros do Yeufonic. Nada é
baixado de novo, exceto o que mudou.

**Com Docker,** clone o Yeufonic ao lado da sua pasta do YuE2 Studio e mova as suas coisas:

```sh
cd YuE2gen-studio && docker compose down && cd ..
git clone https://github.com/yeufonic/yeufonic.git
cd yeufonic
sh scripts/migrate-from-yue2studio.sh ../YuE2gen-studio
docker compose up
```

O script move `data/`, `models/`, `engine-state/` e o seu `compose.override.yml`. Ele reaproveita
a imagem do motor em vez de construí-la de novo. Quando o Yeufonic tiver iniciado com a sua biblioteca,
a pasta do YuE2 Studio pode ser excluída.

<a id="using-it"></a>
## Como usar

O **[guia do usuário](app/static/guides/pt-BR.md)** cobre tudo o que o app faz, organizado pelo que você está
tentando fazer: escrever uma música, fazer cover de uma gravação, instrumentais, vozes, LoRAs
de estilo, stems, a biblioteca e o que fazer quando algo dá errado.

Ele também está no próprio app, no menu no canto superior esquerdo, ou em
<http://localhost:8090/guide> — que é onde ele é mais útil, já que palavras-gatilho e intensidades de LoRA
são coisas de que você precisa enquanto trabalha no editor.

Como ele é construído — os dois contêineres, como o app comanda o ComfyUI, o que o YuE2 faz dentro dele, os
LLMs e a API, com diagramas — está em **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)**.

<a id="settings"></a>
## Configurações

Aperte **Yeufonic** no canto superior esquerdo. As configurações ficam guardadas no servidor, então acompanham você em
qualquer navegador e sobrevivem a um rebuild.

| Configuração | O que faz |
|---|---|
| Formato de áudio de saída | FLAC (o padrão), WAV, ou MP3 a 320 kbps. O formato com que os stems começam; eles podem escolher outro na hora. O **Salvar** de um take começa com o que ele salvou por último |
| Idioma | O idioma das palavras do app: o idioma do navegador (o padrão, o mais próximo dos quinze), ou um de English (US), English (UK), 简体中文, 繁體中文, 日本語, 한국어, Deutsch, Nederlands, Français, Italiano, Русский, Español (España), Español (Latinoamérica), Português (Brasil) ou Português (Portugal). As traduções são feitas por máquina. Os seus títulos, estilos e letras ficam como você os escreveu. O guia acompanha o idioma onde foi traduzido, também por máquina. A página recarrega para trocar |
| Tema | Estúdio (quente e escuro, o padrão), Escuro, Claro, Igual ao computador (escuro ou claro, como o sistema estiver) ou Alto contraste |
| Estilo da interface | Estúdio Ardósia (o padrão): as três colunas do editor cada uma com uma cor própria, e Corpus e Vozes como cartões com uma caixa de filtro, uma barra das músicas incluídas de cada corpus, e cada voz marcada com a sua origem. Clássico mantém o visual anterior. Qualquer um combina com qualquer tema |
| Normalizar para | O quão alto um take normalizado fica: −16, −14 (o padrão) ou −11 LUFS |
| Servidor MCP | Desligado por padrão. Ligue-o para deixar um agente de IA neste computador usar o Yeufonic: veja [Usar o Yeufonic a partir de um agente de IA](app/static/guides/pt-BR.md#usar-o-yeufonic-a-partir-de-um-agente-de-ia-mcp-using-yeufonic-from-an-ai-agent-mcp) |
| Modelo de separação de stems | Com qual modelo uma execução começa |
| Usar a GPU para stems e letras | Ligado por padrão. Separar um vocal e ouvir as palavras dele rodam na GPU do motor quando ele tem Demucs e Whisper, na fila dele ao lado dos renders; desligado, ou enquanto um LoRA treina, a CPU faz isso. Com o yue2.cpp é sempre a CPU |
| Pasta onde salvar os stems | Onde os stems são gravados. Ela precisa ficar dentro da pasta de dados |
| Imagens dos takes | Ligado por padrão, onde algo puder desenhá-las: o FLUX.2 klein, escolhido na instalação, ou um LLM externo cujo provedor liste um modelo de imagem. **Desenhadas por** escolhe entre os dois (este PC primeiro, já que não custa nada), **Descritas por** o que escreve o prompt da imagem, a partir do título, do estilo e da letra do take, um **Estilo artístico** e, se quiser, **Seu próprio prompt** para guiá-lo (o Gemma neste PC por padrão onde estiver instalado, senão o próprio take sem LLM; ou o LLM externo), e **Modelo de imagem** qual dos modelos do provedor desenha, quando ele desenha. **Só quando pedido** não faz nenhuma sozinho, e ainda dá para fazer uma para qualquer take; **Sem imagens** onde nada pode desenhar, dizendo como tê-las |
| LLM externo e letras | Escolha entre o Gemma local na GPU ou uma API externa compatível com OpenAI para rascunhar letras, analisar corpus e transcrever áudio. Evita o uso de VRAM da GPU. Uma API sem cobrança ativada (como o nível gratuito do Google Gemini) é recomendada, se disponível, para evitar custos de uso |
| Armazenamento | Abre a janela Armazenamento (abaixo). Ela também tem três configurações: **Checkpoints de treino**, mantidos por padrão ou excluídos quando o treino termina; **Cópias de trabalho das músicas do corpus**, removidas por padrão quando a análise de uma música termina; e **Conjuntos de treino**, mantidos por padrão ou removidos quando o treino termina |

A folha de configurações é gerada a partir de uma especificação no servidor, então uma configuração nova é uma
mudança só do lado do servidor.

<a id="storage"></a>
### Armazenamento

Um corpus ocupa muito espaço, e parte dele não é necessária de novo. **Configurações → Armazenamento** mostra onde está o
espaço (takes, corpus, gravações, stems, vozes, LoRAs, os modelos, as pastas do motor) e, para cada corpus,
o que ele contém. Acima disso lista o que pode ser **devolvido**: arquivos que o Yeufonic fez pelo caminho e pode fazer
de novo. Cada item diz o que é e o que custa removê-lo, e nada é removido até você marcá-lo e
confirmar. O que ele pode listar:

- **Cópias de trabalho feitas ao analisar músicas.** Cópias para o motor ler (a música sem as tags,
  uma cópia com preenchimento para o transcritor, um trecho curto para o estilo dela). Removê-las não custa nada;
  elas são feitas de novo se a música for analisada de novo.
- **Cópias já enviadas ao motor**, e as cópias do motor de conjuntos de treino concluídos. Também
  nada que você notaria.
- **O conjunto de treino de um corpus.** As músicas dele gravadas de novo como FLAC sem perdas, maiores que os originais.
  O LoRA treinado com ele não é afetado e continua na lista LoRA de estilo; só treinar aquele corpus de novo
  precisa do conjunto, então você aperta **Exportar** para gravá-lo de novo antes, o que leva alguns minutos.
- **Os checkpoints de treino de um corpus.** As etapas que um treino salvou pelo caminho. Cada um é uma entrada na
  lista LoRA de estilo que você pode escolher para takes novos. Removidos, essas entradas somem da lista e não podem mais
  ser escolhidas; o LoRA final fica e continua funcionando.
- **Vocais separados salvos como WAV.** As músicas analisadas agora guardam o vocal separado como FLAC, que é o mesmo
  áudio em cerca de metade do espaço. Um botão **Converter para FLAC** faz o mesmo com os WAV que você já tem: ele
  converte cada um, confere se o FLAC decodifica exatamente para o mesmo áudio, e só então remove o WAV
  (um que não confere fica como estava). Roda em segundo plano e pode ser interrompido.
- **Arquivos de trabalho dos clipes.** Cada plano fica guardado ao lado do vídeo pronto para poder ser refeito
  sozinho. Os vídeos têm uma lista própria mais abaixo, **Clipes**: cada vídeo de cada take, com o seu tamanho,
  para remover muitos de uma vez ou só os planos deles. Um vídeo pronto só é removido se você o remover.
- **Aquilo com que uma voz aprendeu.** O vocal separado de cada música e os trechos com que uma voz gravada treinou, guardados
  para ouvir na página dela. A voz não precisa deles; as gravações dela não são tocadas.

Os seus takes, as suas músicas, as suas gravações, os LoRAs finais e os modelos nunca são listados para remoção. Um corpus que está treinando, sendo exportado ou sendo analisado é mostrado, mas não pode ser
mexido até terminar. A janela também deixa você escolher o que é arrumado **automaticamente**: as cópias
de trabalho são removidas quando a análise de cada música termina (ligado por padrão, já que nada as lê de novo), e você pode
fazer o conjunto de treino ser removido quando o treino termina, os checkpoints serem excluídos quando o treino termina, e aquilo com que uma voz
aprendeu ser removido quando ela tiver treinado (tudo desligado por padrão). Uma voz que usa uma gravação da biblioteca aponta para ela
em vez de guardar uma cópia.

O Docker guarda as próprias imagens e o cache de build fora do projeto, então a janela Armazenamento não os cobre;
`docker system df` mostra quanto ocupam.

<a id="things-worth-knowing-about-yue2"></a>
## Coisas que vale saber sobre o YuE2

- **Os dois nós precisam estar no modo `full` para manter uma progressão de acordes.** O modo `melody` do SheetSage2
  remove os símbolos de acordes, e o YuE2 então inventa a sua própria harmonia. `melody` só é melhor quando você
  quer que o acompanhamento siga um estilo novo com liberdade.
- **Tags entre colchetes na caixa da letra guiam o modelo e não são cantadas.** `[Genre: ...]` e
  `[Chorus: bigger]` entram no condicionamento. Medido: adicionar `[Genre: Indie Folk, Chamber
  Pop]` levou um plano de mi menor para mi bemol e mudou os acordes, enquanto a melodia não ganhou
  notas para as sílabas da tag.
- **Mudar uma palavra muda a melodia.** O planejador lê a letra inteira antes de escrever uma nota,
  então uma seed dá o mesmo plano só para a mesma letra. Para manter uma melodia, cante a partitura dela com a
  letra nova em vez de escrever um plano novo.
- **A duração é um limite, não um alvo.** `max_duration` corta; nunca estica. A duração
  real vem da partitura: compassos x tempos por compasso x 60 / andamento previu o render final
  com margem de cerca de 5 por cento em seis takes. O app mostra essa estimativa sob a partitura.
- **Um escritor de partituras vai repetir alegremente quatro compassos por uma música inteira.** Use *Harmonia* para os acordes
  e *Variedade do plano* para a melodia e a estrutura, ou corrija a harmonia à mão.
- **A Variedade do plano é, sobretudo, a penalidade de repetição.** Ela pressiona contra cada token usado recentemente,
  acordes e notas da melodia igualmente. A temperature importa pouco entre 0,55 e 1,0. Medido só
  em planos (8 por etapa, duas músicas inventadas):
  - **De calma a ousada:** o vocabulário de acordes cresce cerca de três vezes, enquanto a melodia fica dentro de duas
    oitavas.
  - **Com uma penalidade de 1,08** a melodia abrange até cinco oitavas e salta de registro entre as seções,
    por isso *excêntrica* e *selvagem* ficam abaixo disso.
  - **Um freio mantém cantáveis os ajustes mais livres** (com o ComfyUI): o planejador escreve com menos frequência uma
    mudança de compasso no meio da música, uma voz com mais de duas oitavas ou muito grave, e acidentes duplos.
  - **Demais quebra a partitura:** os cabeçalhos de voz também são tokens. Uma *selvagem* antiga (temperature
    1,25, penalidade 1,18) quebrou 6 de 6 planos de teste.

  Um plano que sai ilegível (sem parte vocal, um verso abrangendo várias oitavas, uma
  fórmula de compasso que muda o tempo todo, uma música sem nada cantado, ou um plano que segue por minutos) é escrito mais uma vez com uma seed nova. Se isso também falhar, ele é marcado
  como falho, com um motivo, em vez de ser guardado e renderizado.
- **Os modelos têm as suas próprias licenças**, separadas deste código. Veja Licença abaixo.

<a id="layout"></a>
## Estrutura

```
compose.yml            motor + app, a configuração de uma máquina só
compose.cpp.yml        yue2.cpp no lugar do ComfyUI, com Gemma e imagens ao lado
compose.cpp-build.yml  os servidores do yue2.cpp construídos aqui em vez de baixados
compose.override.yml.example
                       as suas próprias configurações e montagens de música: copie para
                       compose.override.yml, que o git ignora
engine/Dockerfile      ComfyUI fixado no commit com que isto foi construído, e o
                       argumento de build WITH_TRAINER, ligado, que inclui o treinador
engine/custom_nodes/   yue2_harmony, o nó por trás do controle Harmonia
engine-cpp/            o servidor do yue2.cpp, fixado, com os nossos patches
engine-pictures/       o servidor do stable-diffusion.cpp, para as imagens dos takes ao lado do yue2.cpp
Dockerfile             o app: FastAPI, uma página estática, demucs
app/                   a aplicação
  main.py              a API HTTP
  jobs.py              as filas de tarefas da GPU e dos stems: enviar, esperar, cancelar, coletar
  lyrics.py            o prompt de letra, e a arrumação do que o modelo escreve
  engine.py            o cliente do ComfyUI, repasse de progresso, validação de templates
  engine_cpp.py        o cliente do yue2.cpp: lê os mesmos grafos, responde como o ComfyUI responderia
  db.py                SQLite: conexão por thread, migrações numeradas, configurações
  library.py           a pasta de dados: nomes, take.json, durações, picos da forma de onda
  stems.py             demucs
  config.py            configurações lidas do ambiente
  templates/           grafos no formato da API: transcribe, song_plan, render
  static/              a página. Sem etapa de build
tests/                 pytest: a API, as filas de tarefas contra um motor falso, migrações
browser-tests/         a página no Chromium contra um motor substituto (Playwright)
scripts/fetch-models.sh
scripts/check-upstream.sh   o quanto o ComfyUI, o treinador e os repositórios de modelos mudaram,
                            e se cada endereço de download ainda responde como fixado
models/                montado no motor (ignorado pelo git)
data/                  a sua biblioteca: fontes, takes, stems, SQLite (ignorado pelo git)
engine-state/          as pastas input, output e user do ComfyUI (ignoradas pelo git)
tools/ui-harness.mjs   roda o app.js real contra uma instância em execução, com um DOM simulado
tools/git-hooks/       o hook pre-push que mantém PDFs da raiz fora do GitHub
requirements-dev.txt   os pacotes do app mais o pytest
eslint.config.mjs      regras de lint para o app.js
```

<a id="where-files-live"></a>
## Onde ficam os arquivos

A pasta de dados dá às coisas nomes de acordo com o que contêm, então dá para lê-la sem o banco de dados.

```
data/
  yue2.sqlite                                    tudo o que o app sabe
  sources/f72ac22518a9ea05-modern-girl.wav       o seu envio, primeiro o hash, depois o nome
  sources/f72ac22518a9ea05-modern-girl.vocals.flac  o vocal dele, guardado depois que a letra é extraída
  takes/modern-girl-take1-329e420d5990/
    modern-girl-take1.flac                       o áudio renderizado
    modern-girl-take1.peaks.json                 a forma de onda que o player desenha, em cache
    take.json                                    título, estilo, letra, seed, partitura, data
  stems/hippie-doodling2-3f35c4d3c286/
    vocals.wav  drums.wav  bass.wav  other.wav
  models/torch/                                  pesos do demucs, baixados no primeiro uso
  tmp/                                           trabalho em andamento, esvaziado a cada inicialização
```

O nome de uma pasta termina com o id do take, o que separa dois takes com o mesmo nome.
`take.json` guarda a seed e a data que o cartão mostra, então uma pasta copiada para fora da biblioteca
ainda diz de onde veio.

<a id="backups"></a>
## Backups

Tudo o que importa está em `data/`: as fontes enviadas, os takes renderizados, os stems
e o banco de dados. Copie essa pasta e você tem a biblioteca. Partituras e configurações ficam no
banco de dados, então um take pode ser reproduzido a partir dele.

`data/tmp/` e `data/models/` podem ficar de fora: um é esvaziado na inicialização e o outro é baixado
de novo. Os arquivos `*.peaks.json` também, que são reconstruídos quando um take é tocado, e os
`*.vocals.flac` ao lado das gravações, que são separados de novo da próxima vez que a letra for extraída. Copie o banco de dados
com o app parado, ou com `sqlite3 data/yue2.sqlite ".backup backup.sqlite"`, para que a cópia
fique consistente.

<a id="other-ways-to-run-it"></a>
## Outras formas de rodá-lo

O app e o motor são serviços separados que conversam por HTTP e WebSocket, então não
precisam ficar na mesma máquina. `ENGINE_URL` é a única configuração que importa (com `ENGINE_KIND=yue2cpp`
para o yue2.cpp).

- **Uma máquina** (este arquivo): o mais simples, e o que o início rápido faz.
- **App num NAS, motor na máquina com GPU**: mantém a biblioteca e a interface sempre ligadas, mesmo quando a
  máquina de render dorme. Use `compose.split.yml` para o app. Na máquina com GPU, publique a
  porta do motor na rede local em vez de em 127.0.0.1, e aponte `ENGINE_URL` para ela. Defina
  `ALLOWED_HOSTS` com os nomes pelos quais você acessa o NAS.
- **Docker Desktop no Windows**: funciona, com as configurações em *Windows com Docker Desktop*
  acima. Ele publica as portas no host Windows, então outros dispositivos podem acessar a interface quando
  `ALLOWED_HOSTS` os incluir.
- **Linux nativo, sem contêineres**: o instalador `.run` (veja [Instalar, atualizar, mudar](#install-update-change)).
  Ou rode à mão a partir de um checkout:
  instale o ComfyUI com os nós do YuE2, ou construa o servidor do yue2.cpp com os patches em
  `engine-cpp/patches` e defina `ENGINE_KIND=yue2cpp`, e aponte `ENGINE_URL` para ele. Instale
  `requirements.txt`, ffmpeg e demucs, depois rode o app a partir do repositório com
  `DATA_DIR=./data VERSION_FILE=./VERSION uvicorn app.main:app --port 8090`. Sem essas duas
  variáveis o app procura `/data` e mostra a versão como desconhecida.

Seja qual for a sua escolha, o app verifica o motor a cada dois segundos, e inicia sem ele. Um
nó ou modelo faltando aparece no cabeçalho em vez de fazer um render falhar.

<a id="environment-variables"></a>
## Variáveis de ambiente

Configurações que não estão no painel de Configurações do app. Com Docker, adicione-as em `environment:` do serviço
**app** no `compose.override.yml`, que as atualizações nunca sobrescrevem, e reinicie.
O jeito mais fácil de começar é o exemplo, que tem todas as configurações abaixo comentadas, com uma linha sobre
cada uma, e exemplos de como montar a sua música:

```sh
cp compose.override.yml.example compose.override.yml
```

Depois descomente o que precisar. Uma configuração sozinha fica assim:

```yaml
services:
  app:
    environment:
      TRAIN_MIN_STEPS: "600"
```

Os valores são lidos uma vez, na inicialização.

**No Windows, sem Docker,** elas são variáveis de ambiente comuns do Windows:

1. Saia do Yeufonic: clique com o botão direito no ícone dele perto do relógio e escolha **Quit**. Fechar a janela o deixa rodando.
2. Abra o Iniciar, digite *variáveis de ambiente* e escolha **Editar as variáveis de ambiente para sua conta**.
3. Em *Variáveis de usuário*, aperte **Novo**. Digite o nome, por exemplo `TRAIN_MIN_STEPS`, e o
   valor, por exemplo `600`, depois **OK** duas vezes.
4. Inicie o Yeufonic de novo pelo menu Iniciar ou pela área de trabalho.

Ou no PowerShell, `setx TRAIN_MIN_STEPS 600`, depois inicie o Yeufonic. Para voltar ao padrão,
exclua a variável. A instalação do Windows define ela mesma a pasta da biblioteca, as pastas a partir das quais um corpus pode ser
montado e as portas: mude essas no `settings.ini` dela (veja
[No Windows, sem Docker](#on-windows-without-docker)). `ENGINE_URL`, `ENGINE_OUTPUT_DIR` e
`TRAINING_ENABLED` são fixos ali.

<a id="the-app"></a>
### O app

| Variável | Padrão | O que faz |
|---|---|---|
| `IMPORT_ROOTS` | `/import` | pastas a partir das quais um corpus pode ser montado, separadas por vírgula, como caminhos dentro do contêiner. Cada uma precisa de uma montagem de volume somente leitura; `compose.override.yml.example` tem exemplos. `./data/corpus` é sempre oferecida |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1,::1` | nomes de host pelos quais a página pode ser acessada. Adicione um nome ou endereço da rede local quando publicar a porta; `*` desliga a verificação |
| `ENGINE_URL` | `http://127.0.0.1:8188` | onde o motor responde. Mude quando o motor roda em outra máquina |
| `ENGINE_KIND` | `comfyui` | qual motor é: `comfyui`, ou `yue2cpp` para o servidor do yue2.cpp (`compose.cpp.yml` o define). Veja Escolher um motor |
| `PICTURES_URL` | não definido | com o yue2.cpp, onde o servidor do stable-diffusion.cpp responde (`compose.cpp.yml` o define). Sem ele, as imagens não são desenhadas neste PC |
| `GEMMA_URL`, `GEMMA_MODEL` | não definido, `gemma4:e4b-it-qat` | com o yue2.cpp, onde o Ollama responde com o Gemma, e qual modelo (`compose.cpp.yml` define o endereço). Sem eles, os recursos do Gemma ficam desligados |
| `ENGINE_OUTPUT_DIR` | não definido | a pasta de saída do motor, montada no app. Os renders são removidos dela quando o app tem a sua cópia |
| `MAX_UPLOAD_MB` | `2048` | a maior gravação que você pode enviar, em megabytes. O motor tem o próprio limite, `ENGINE_MAX_UPLOAD_MB` no serviço do motor, com o mesmo valor: aumente os dois juntos |
| `STEMS_ON_GPU` | `1` | `0` mantém stems, separação de vocal e escuta da letra na CPU, diga o que disser Configurações |
| `STEMS_THREADS` | metade das CPUs | threads do torch para a separação na CPU |
| `STEMS_JOBS` | 4, ou um quarto das CPUs | segmentos do demucs aplicados de uma vez. Um usa cerca de 1,8 GB e 2,5x o tempo real, quatro usam 3,7 GB e 3,6x. O limite de 2 GB da configuração dividida precisa disto em 1, ou do limite aumentado |
| `WEAK_RENDER_DB` | `-24` | o nível médio, em dB, abaixo do qual um take é marcado como *Render fraco* |
| `DEFAULT_CAP` | `360` | o limite de duração, em segundos (10 a 900), com que um take novo começa até que **Limite de duração de um take novo** seja mudado em Configurações. O limite de um take planejado ainda sobe para caber um plano mais longo |
| `PEAK_GUARD` | `1` | com um motor que tem a proteção de picos, um render cujos picos fariam clipping é abaixado em volta deles antes de ser salvo. `0` a deixa de fora |
| `PEAK_CEILING_DB` | `-0.5` | o máximo que um pico pode atingir com a proteção ligada, em dB abaixo da escala cheia |
| `YUE2_CHECKPOINT` | não definido | qual modelo YuE2 o app pede ao motor: `bf16`, `int8`, ou um nome de arquivo. Sem ele, usa o modelo de qualidade total se estiver instalado, senão o de pouca memória. Coloque no `.env` (`YUE2_CHECKPOINT=int8`) ou no `compose.override.yml`. Veja Escolher um tamanho de modelo |
| `UNLOAD_WHEN_IDLE` | `auto` | se o motor é chamado a descarregar os modelos sempre que não há mais trabalho de GPU esperando. `auto` faz isso depois da imagem de um take em qualquer GPU (a menos que outra imagem venha em seguida), para que o FLUX.2 klein não fique na memória de vídeo embaixo das músicas, dos stems do app e de outros programas; e num Mac, onde a GPU compartilha a memória do computador, sempre que o trabalho da GPU acaba. `1` sempre que ele acaba, `0` nunca, nem depois de uma imagem. A próxima tarefa carrega os modelos de novo. Coloque no `.env` (`UNLOAD_WHEN_IDLE=1`) |
| `VOICE_URL` | `http://voice:8190` no `compose.yml` | onde o serviço de voz responde, para as vozes gravadas. Ele só roda com `COMPOSE_PROFILES=voice` no `.env`; enquanto não responde, o app oculta as vozes gravadas. Veja Vozes gravadas |
| `VOICE_WARM` | `1` (configuração do próprio serviço de voz) | o serviço de voz separa e canta o vocal de um take num processo próprio, que fica carregado entre os takes. `0` roda cada um como um script próprio, como antes da 0.0.73: mais lento, e nada do serviço de voz fica na memória entre os takes |
| `VOICE_KEEP_PARTS` | `1` | guarda as duas metades de um take com voz como foram mixadas, o vocal cantado na voz e o acompanhamento embaixo dele, numa pasta `voice` ao lado do áudio do take (`vocal.flac`, `backing.flac`; 24 bits, juntos formam o take final) para que o barramento Vocal do rack de masterização possa moldar o vocal e equilibrar os níveis ao vivo. Defina como `0` para descartá-las após a mixagem, ou recupere o espaço das pastas existentes em Configurações → Armazenamento |
| `TRAINING_ENABLED` | `1` | corpus e treino de LoRA; `0` os tira do app. O treino também precisa de `WITH_TRAINER` no motor. Veja Treinar um LoRA |
| `DATA_DIR` | `/data` | a biblioteca. Só é necessária ao rodar sem os contêineres |

<a id="training"></a>
### Treino

Quanto tempo uma execução treina e quanto ela pode aprender. Um **passo** treina com duas músicas; uma **passagem**
viu cada música do corpus uma vez. Execuções mais longas se ajustam mais ao corpus e, a partir de um ponto,
o copiam em vez de copiar o estilo dele. Os checkpoints são mantidos, então uma execução que foi longe demais pode ser
ouvida de volta num passo anterior com **Checkpoints**.

| Variável | Padrão | O que faz |
|---|---|---|
| `TRAIN_MIN_STEPS` | `500` | o mínimo de passos que uma execução recebe. Corpus pequenos precisam do piso: dez passagens sobre 14 músicas são só 150 passos |
| `TRAIN_PASSES` | `10` | passagens sobre cada música. Um corpus grande o bastante para mais passos que o piso recebe estas: 60 músicas dão 600 |
| `TRAIN_STEPS` | não definido | um número fixo de passos para toda execução, no lugar dos dois acima |
| `TRAIN_CHECKPOINT_EVERY` | `50` | passos entre os checkpoints que uma execução salva |
| `TRAIN_MAX_MINUTES` | `auto` | quanto de cada música é usado no treino, desde o início, em minutos. `auto` calcula a partir da memória livre da placa de vídeo quando um corpus é exportado e quando o treino começa, e nunca fica abaixo de 3,5, acima de 6, ou além da música mais longa: cerca de 5,5 numa placa de 16 GB. Preparar uma música para o treino a mantém inteira na GPU, então se faltar memória, defina um número menor (`3.5`, por exemplo). A janela Registros mostra o que foi escolhido |
| `TRAIN_MAX_TOKENS` | `auto` | o contexto do Planejador: ele aprende cada música inteira, como uma sequência, e deixa de fora qualquer música longa demais para ele. `auto` o dimensiona para a música mais longa depois do corte (no mínimo 8192, no máximo 16384); um número o fixa. Custa pouco por si só: o tempo e a memória acompanham a duração real das músicas |
| `TRAIN_RANK_PLANNER` | `64` | o quanto a metade Planejador, que molda a melodia e a estrutura, consegue guardar. Mais alto pode captar mais, e gera um arquivo maior que sofre overfitting com mais facilidade |
| `TRAIN_RANK_DECODER` | `32` | o mesmo para a metade Som |
| `TRAIN_DECODER_STEPS` | `1000` | passos para a metade Som, seja qual for o tamanho do corpus |

<a id="troubleshooting"></a>
## Solução de problemas

| Sintoma | Causa | Solução |
|---|---|---|
| O cabeçalho diz *Motor offline* | o contêiner do motor não está rodando | `docker compose up -d engine`, depois leia `docker compose logs engine` (com o yue2.cpp o serviço é `engine-cpp`) |
| O cabeçalho diz *O motor não consegue iniciar: driver antigo demais* | o driver NVIDIA não suporta CUDA 13.0, para o qual o motor é construído | atualize o driver, ou coloque `TORCH_CUDA=cu128` no `.env` e rode `docker compose up -d --build` |
| O cabeçalho cita um nó faltando | o ComfyUI foi atualizado e um nó foi renomeado (só ComfyUI) | confira `app/templates/*.json` com `/object_info` |
| O torchaudio não consegue carregar a extensão dele | torch, torchvision e torchaudio ficaram dessincronizados | eles são fixados juntos nos dois Dockerfiles; mantenha assim |
| `docker compose build` trava sem saída | falta o plugin buildx | instale `docker-buildx` para o seu Docker |
| O motor roda mas não vê a GPU | o contêiner não tem acesso à GPU | `docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi` deve mostrar a placa |
| Uma tarefa falha com *the GPU ran out of memory* | outro programa está usando a GPU, a placa é pequena ou a música é longa | feche outros trabalhos na GPU, abaixe o limite de duração, ou para o treino deixe as músicas mais longas de fora; veja Requisitos |
| Uma tarefa falha com *the engine stopped during this job* | o motor travou e reiniciou | `docker compose logs engine` diz por quê |
| **Escrever o plano da partitura** fica acinzentado no Instrumental | o LoRA não está em `models/loras` | `sh scripts/fetch-models.sh`, depois `docker compose restart engine` (o yue2.cpp o vê sem reiniciar) |
| **Escrever letra** fica acinzentado | o Gemma não está em `models/text_encoders`; com o yue2.cpp, o complemento Gemma dele não está configurado | `sh scripts/fetch-models.sh`, depois `docker compose restart engine`; com o yue2.cpp, `sh scripts/fetch-models.sh --cpp --gemma`, depois `docker compose up -d` |
| **Corpus** lista só LoRAs, sem Novo corpus nem treino | `TRAINING_ENABLED` é `0`, ou o motor foi construído com `WITH_TRAINER=0`, ou o motor é o yue2.cpp, que não treina: o Corpus então lista os LoRAs de estilo instalados, para importar, examinar, baixar ou excluir | volte os dois para `1`, reconstrua o motor se foi o segundo caso; veja Treinar um LoRA acima. Para treinar, troque para o ComfyUI |
| O cabeçalho diz que o checkpoint está faltando | nem `yue2_3b_bf16.safetensors` nem `yue2_3b_int8_convrot.safetensors` estão em `models/checkpoints` (ComfyUI; o yue2.cpp sem o modelo dele não inicia, e o log dele avisa) | `sh scripts/fetch-models.sh` (com o yue2.cpp, `--cpp`), depois `docker compose restart engine` |
| **Renderizar esta partitura** e **Escrever um plano novo** ficam acinzentados | não há a partitura de nenhum take no editor | aperte **Partitura** num take da biblioteca, ou escreva um plano |
| O app reinicia, e o log dele diz que não consegue abrir o banco de dados | `data/` pertence ao root, porque o Docker a criou | `sudo chown -R "$(id -u):$(id -g)" data engine-state/output`, com os seus ids como `APP_UID` e `APP_GID` no `.env` |
| A página diz *This host name is not allowed* | você a acessou por um nome que não está em `ALLOWED_HOSTS` | adicione esse nome ou endereço a `ALLOWED_HOSTS` no compose.yml |
| O controle Harmonia fica acinzentado | a imagem do motor é mais antiga que o app e não tem o nó `yue2_harmony` (com o yue2.cpp, sem o patch de harmonia) | `docker compose up -d --build` |
| O instalador para com *Cannot reach https://pypi.org* | o site de pacotes do Python está bloqueado ou muito lento na sua rede | aperte **Retry**; se continuar falhando, defina a variável de ambiente `PIP_INDEX_URL` para um espelho do PyPI antes de executar o instalador (no Windows, em *Editar as variáveis de ambiente do sistema*), e os instaladores nativos baixam os pacotes Python dele |
| Palavras em chinês, japonês ou coreano aparecem como caixas vazias | o navegador não tem fonte para elas: comum num desktop Linux | instale as fontes Noto CJK (`fonts-noto-cjk` no Debian e no Ubuntu, `google-noto-sans-cjk-fonts` no Fedora), depois recarregue a página |

<a id="contributing"></a>
## Contribuir

Vai trabalhar no código, em vez de só rodá-lo? O [CONTRIBUTING.md](CONTRIBUTING.md) (em inglês) tem o
fluxo de trabalho com branches e instância de teste, as verificações a rodar, a fixação do motor e como uma versão é
lançada.

<a id="credits"></a>
## Créditos

- YuE2 do HKUST M-A-P. Pesos CC BY-NC 4.0.
- SheetSage2 e MERT2 da mesma equipe, para a transcrição.
- [LoRA instrumental do YuE2](https://huggingface.co/Mothersuperior/YuE2-instrumental-cot-full-loras), o LoRA
  realaudio e a cabeça do tokenizer, e o pacote de regularizadores de treino, de Mothersuperior. CC BY-NC 4.0. Os instaladores os baixam
  de uma cópia inalterada, [pshields/yue2-mothersuperior-copies](https://huggingface.co/pshields/yue2-mothersuperior-copies),
  com os repositórios do autor como alternativa.
- [Gemma 4](https://huggingface.co/Comfy-Org/gemma-4) do Google, para os rascunhos de letra (com o yue2.cpp, da
  [biblioteca do Ollama](https://ollama.com/library/gemma4)). Apache 2.0.
- [FLUX.2 klein 4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-4b-fp8) da Black Forest Labs, com
  o Qwen3 4B como codificador de texto, para as imagens dos takes, quando escolhido. Apache 2.0.
- [LTX-2.5](https://huggingface.co/Lightricks/LTX-2.5) da Lightricks, para os clipes, quando você o adiciona. LTX-2.x
  Community License.
- Os LoRAs de estilo oferecidos na instalação, de becausereasons, storagejuju, atomtanstudio e ntc-ai, reunidos sem alterações
  em [pshields/yue2-style-loras](https://huggingface.co/pshields/yue2-style-loras), cujo README credita cada um.
  CC BY-NC 4.0.
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI) como motor. GPL-3.0.
- [yue2.cpp](https://github.com/ServeurpersoCom/yue2.cpp) de ServeurpersoCom como o outro motor, com os nossos patches.
  MIT. Os [modelos GGUF do YuE2](https://huggingface.co/Serveurperso/YuE2-GGUF) dele, de Serveurperso, CC BY-NC 4.0, baixados
  primeiro de uma cópia inalterada, [pshields/yue2-gguf-copies](https://huggingface.co/pshields/yue2-gguf-copies).
- [Ollama](https://github.com/ollama/ollama), para rodar o Gemma ao lado do yue2.cpp. MIT.
- [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp) de leejet, para desenhar as imagens dos takes ao lado do
  yue2.cpp, com o [Qwen3 4B em GGUF](https://huggingface.co/unsloth/Qwen3-4B-GGUF) da Unsloth como codificador de texto.
  MIT; o codificador Apache 2.0.
- [Demucs](https://github.com/facebookresearch/demucs) da Meta para os stems. MIT.
- [Applio](https://github.com/IAHispano/Applio) (e a arquitetura RVC, os codificadores de conteúdo Spin-v2/ContentVec/HuBERT, o rastreador de afinação RMVPE e os pesos pré-treinados HiFi-GAN/RefineGAN) para treinamento e conversão de vozes gravadas, espelhados sem alterações em [pshields/yeufonic-voice-models](https://huggingface.co/pshields/yeufonic-voice-models). MIT.
- [pymss](https://github.com/KitsuneX07/pymss) de KitsuneX07, incluído com o RVC, e o modelo vocal BS-Roformer
  de viperx junto com o modelo Mel-Band RoFormer Karaoke de aufr33/viperx para separação vocal e stems de karaokê. MIT.
- [MMS-FA](https://github.com/facebookresearch/fairseq/tree/main/examples/mms) da Meta AI (CC BY-NC 4.0) combinado com
  [uroman](https://github.com/isi-nlp/uroman) de Ulf Hermjakob / USC ISI (Apache 2.0) para alinhamento multilíngue
  de letras pela forma de onda.
- [Discogs-EffNet](https://essentia.upf.edu/models.html) e seus classificadores, do Music Technology Group da Universitat Pompeu Fabra, para ouvir o estilo
  de uma gravação. CC BY-NC-SA 4.0.
- [abcjs](https://github.com/paulrosen/abcjs) de Paul Rosen e Gregory Dyke, para a notação em pauta.
  MIT, incluído em `app/static/` para funcionar offline.

<a id="license--copyright"></a>
## Licença e direitos autorais

Copyright (c) 2026 Paul Shields. Todos os direitos reservados.

O código deste repositório é licenciado para uso pessoal, não comercial e gratuito sob o [Yeufonic Software License Agreement](LICENSE.md). Para licenciamento comercial, entre em contato com yeufonic@paulshields.com.

Os modelos de IA executados por este software não fazem parte deste repositório; eles são baixados diretamente dos seus respectivos criadores e regidos pelas suas próprias licenças e termos de uso (resumidos em [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)). Você é responsável por revisar os termos dos modelos de origem e garantir que o uso deles e qualquer distribuição ou monetização do áudio gerado estejam de acordo com essas licenças.
