# Yeufonic — o guia

Este guia é sobre **usar** a aplicação. A instalação, e tudo o que você precisa antes de ele funcionar, está no
[README](https://github.com/yeufonic/yeufonic#readme).

A aplicação faz músicas com o YuE2, um modelo que trabalha em duas etapas: primeiro escreve um **plano de partitura** —
a melodia, os acordes e as secções, como texto — e depois **renderiza** esse plano em áudio.
Quase tudo o que vem a seguir decorre dessa divisão. Um plano custa segundos e pode ser lido, editado e
descartado; um render custa minutos. Por isso a aplicação deixa você ver o plano primeiro.

---

## Sua primeira música {#your-first-song}

1. Clique em **+ Música** no topo do painel esquerdo. A janela do editor se abre.
2. **Escreva um estilo.** Uma frase, não uma lista de tags: *“warm indie rock, expressive female lead, jangly
   guitars, 96 BPM”*. É o que mais influencia o resultado.
3. **Adicione uma letra**, ou clique em **Escrever letra** e deixe o Gemma rascunhá-la a partir de uma descrição.
4. Clique em **Escrever o plano da partitura**. A janela se fecha e o take aparece no painel esquerdo. Com
   **Renderizar assim que o plano estiver pronto** marcado ao lado do botão, como vem de início, o plano
   segue direto para o render.

Para ler o plano antes de qualquer render, desmarque primeiro **Renderizar assim que o plano estiver pronto**. O
take então para no plano: abra-o, e na página **Partitura** dele, **Escrever um plano novo** joga os dados de novo para uma melodia de que você não
gostou pelo preço de alguns segundos, e **Renderizar esta partitura** a renderiza. Um take que ainda não tem áudio
é completado; um que já tem áudio é renderizado como um take novo ao lado, então um render nunca
sobrescreve um que você queira guardar. **Escrever um plano novo** funciona da mesma forma: num take com áudio, o plano novo é escrito num take novo ao lado (com *new plan* no título), e o take que ouviu mantém a partitura e o áudio.

O take aparece na biblioteca à direita e toca na barra de baixo.

### O painel do take e o editor {#the-take-panel-and-the-editor}

O **painel esquerdo** mostra o último take em que você clicou, só para leitura: o estilo, os ajustes de som, as
primeiras linhas da letra e a partitura como tom, andamento, duração e os acordes de cada secção.
**+ Música**, **+ Cover** e **+ Instrumental** no topo começam algo novo; o do tipo
do take fica em destaque. A seta ao lado do painel o recolhe, para que os takes fiquem com a largura,
e o traz de volta. Teclas simples agem sobre o take que o painel mostra (M para o rack de masterização, E para
o editor e outras): veja [Atalhos de teclado](#hot-keys). Clique no título de um bloco (Estilo, Som, Letra, Partitura) para o recolher até ao título; o painel lembra-se disso neste navegador.

Criar e mudar um take acontece na **janela do editor**. O botão principal dele no painel diz o que
cabe: *Editar*, ou *Revisar o plano e renderizar* quando há um plano a esperar. **Vídeo**, ao lado, abre o [clipe](#music-videos) do take, depois que o modelo de vídeo estiver instalado. Os botões
**Partitura** e **De novo** de um cartão também o abrem, assim como um clique duplo em um cartão. Ele tem três
colunas (a música, a letra e o som), tudo à vista, com a partitura em uma aba própria.

Fechar a janela, com **Fechar**, o X ou Esc, mantém o que você escreveu.

O botão depois de **Fechar**, no canto superior direito, faz a janela ocupar toda a janela do navegador, e
um segundo clique a devolve ao tamanho habitual. A janela abre como você a deixou da última vez. A ocupar a janela toda,
a coluna da letra ganha toda a altura: a caixa da letra (quando já tem palavras) e a estrutura crescem no
espaço, e o player fica no pé da coluna.

A linha de cima da janela tem, maiores, os botõezinhos do cartão do take: Cantar de novo, Variações,
Tentar mais, Dentro, Tirar, Normalizar e Mover, cada um onde o cartão o mostraria. Normalizar fica azul
enquanto o take está normalizado, e um clique então o devolve ao nível em que foi renderizado; Dentro
acende enquanto o take contém outros, e fecha a janela para mostrá-los sob o take.

### Uma voz gravada {#a-recorded-voice}

Um take pode ser cantado com uma voz treinada a partir de gravações de alguém a cantar: a sua, ou a de quem canta num corpus. O take é renderizado como sempre; depois o vocal é separado, cantado de novo com a voz e mixado de volta sobre o resto. As vozes são criadas e geridas na página **Vozes**, pelo menu. É preciso o serviço de voz opcional (no README, “Recorded voices”); sem ele, os campos de voz ficam ocultos.

#### Criar uma voz {#making-a-voice}

**Nova voz** cria uma voz a partir das suas próprias gravações, ou uma treinada com as músicas de um corpus. Uma voz de gravações começa vazia, e a página dela as reúne:

- **Gravar…** abre o gravador. Cada take que você guarda vai para a voz do jeito que foi cantado, nunca afinado automaticamente.
- **Carregar…** aceita ficheiros de áudio.
- **Da biblioteca…** adiciona gravações que você já tem, como um vocal gravado para um cover. Cada uma tem um player para ouvir antes, e é ligada, não copiada.

Cada gravação diz se é uma voz sozinha (**só voz**, marcado no que você gravou aqui) ou uma música, que é separada primeiro. A página conta o canto: uns dez minutos ao longo da sua extensão são de sobra, e uma gravação curta já dá uma voz reconhecível. Depois prima **Treinar**.

O treino espera a vez na GPU e mostra o progresso no indicador de tarefas e no registo. **Treinar de novo** treina outra vez com as gravações como estão agora, ou com as músicas do corpus. **Do que aprendeu** guarda o vocal separado de cada música e os trechos treinados, para ouvir. Definições → *Treinamento de vozes* define de quanto canto uma voz aprende, com quantas passadas e qual a arquitetura de treino (**RefineGAN 32k + Spin-v2** por predefinição, marcado nos instaladores e pedindo confirmação antes de transferir caso seja ignorado, ou **HiFi-GAN 48k + ContentVec** no motor Applio).

#### Definições de uma voz {#settings-for-a-voice}

São os padrões da voz, definidos na página dela. Um take pode ter os próprios (abaixo).

| Definição | O que faz |
|---|---|
| **Oitava** | Sobe ou desce a voz uma oitava inteira, para quem canta numa extensão longe da do take. |
| **Nível do vocal**, **Nível dos instrumentos** | O equilíbrio do remix. |
| **Semelhança** | Quanto a voz se mantém nos sons próprios de quem canta. Mais alto soa mais parecido, e pode soar mais processado. Em 100% a voz pode perder a letra: palavras que ela nunca ouviu cantadas podem sair embaralhadas, e o editor avisa. |
| **Formante** | O tamanho da voz, com a mesma altura: *Mais grave* soa maior, *Mais brilhante* menor. |
| **Mistura** | Quanto do vocal a voz canta; o resto é o vocal renderizado de onde ela saiu. |
| **Sala** | Uma sala curta sob o vocal convertido (*Seca*, *Subtil* ou *Mais*), para ele se assentar na mixagem. |
| **Brilho** | *Auto* levanta a parte aguda até igualar a do vocal renderizado; *Desligado* deixa como saiu da conversão. |
| **Respirações e consoantes** | Quanto elas mantêm os sons do vocal renderizado: *Mantidas* ficam nítidas mas carregam um traço dele, *Convertidas* podem rasgar. |
| **Dinâmica** | De quem o vocal segue o volume de frase em frase: do take, como renderizado, ou das próprias variações da voz. |
| **Gate final** | Atenua suavemente caudas baixas de reverberação e fugas subtis no fim das linhas cantadas, tanto antes como depois da conversão (*Desligado*, *Suave*, *Padrão*, *Firme* ou *Precisa*). Suba para *Firme* ou *Precisa* se ouvir gemidos graves no fim das frases; baixe para *Suave* ou *Desligado* se finais suaves e sussurrados parecerem cortados. |
| **Deteção** | Quão confiante o rastreador de afinação precisa de estar antes de cantar um fotograma como nota afinada (*Sensível*, *Equilibrado*, *Rigoroso* ou *Muito rigoroso*). Opções mais rigorosas tratam respirações incertas e caudas em decaimento como não vocalizadas para que o modelo de voz pare de as cantar como gemidos graves. |
| **Tom mínimo** | Afinação cantada mais grave (*50 Hz* a *140 Hz*, predefinição *75 Hz*). Tudo abaixo desta frequência é tratado como não vocalizado em vez de cantado; elevá-lo mais perto da nota real mais grave de quem canta evita estalidos suboitavados e gemidos no fim das frases. |

#### Usar uma voz num take {#using-a-voice-in-a-take}

No editor, escolha a voz em **Voz gravada**. **Definições**, ao lado, abre todas as treze definições acima só para este take; o take mantém-nas, e o botão indica *definições próprias* quando elas diferem das da voz. O mesmo painel recolhível **Ajustes da voz** está disponível no **Jam** em **Voz → Tone:** quando uma voz gravada é escolhida (e **Música completa** guarda todas as treze definições no take criado).

#### Ouvir uma voz antes de usá-la {#hearing-a-voice-before-you-use-it}

**Ouvir**, nessas definições, toca a voz a cantar um loop curto, *Um homem a cantar* ou *Uma mulher a cantar*, sem parar enquanto você muda as definições, assim você ouve cada mudança ao fazê-la. **Guardar como nova voz…** guarda o que você ouve como uma voz própria, no mesmo modelo.

**Seus próprios loops.** Os dois loops vêm com a aplicação; você pode adicionar os seus:

1. Encontre ou grave de 15 a 30 segundos de uma só voz a cantar sozinha: seca, sem acompanhamento, reverberação nem harmonias.
2. Guarde como FLAC, WAV, MP3, M4A, OGG ou Opus, com o nome que quer ver na lista.
3. Coloque na pasta *voice-loops* da biblioteca: `data/voice-loops` com Docker; no Windows, dentro da pasta `data` da instalação, a menos que `data_dir` em `settings.ini` indique outra pasta de biblioteca.
4. Abra **Definições** de novo: ele aparece pelo nome do ficheiro.

#### Partilhar e importar vozes {#sharing-and-importing-voices}

- **Transferir voz** guarda uma voz treinada como zip para dar a alguém.
- **Importar uma voz…** adiciona uma: esse zip, ou um modelo RVC de outro lugar (o ficheiro `.zip` ou `.rar` dele, ou o `.pth` e o `.index` escolhidos juntos). Uma voz importada sem o índice pode recebê-lo depois com **Adicionar o índice…**: Semelhança baseia-se nele.
- **Vozes prontas**, modelos RVC treinados por outras pessoas, podem ser encontradas em sites como [voice-models.com](https://voice-models.com/): **Importar uma voz…** aceita o ficheiro `.zip` ou `.rar` tal como foi transferido.
- A receita de um take nomeia a voz dele e as definições do take para ela, e importá-la recupera a voz com esse nome nesta instalação, se houver.

#### Conseguir uma voz limpa {#getting-a-clean-voice}

O resultado é um vocal convertido sobre um acompanhamento separado, então encaixa com menos naturalidade que um vocal que o próprio modelo cantou.

- Uma voz aprende a reverberação e a produção da gravação junto com quem canta, então um canto limpo e seco com um vocal principal claro dá uma voz mais limpa que um corpus de músicas mixadas.
- Uma única música ou uma gravação curta dá uma voz reconhecível, mas que pode borrar palavras que nunca ouviu cantadas.
- Uma voz treinada com muito mais canto, por muito mais passadas, como costumam ser as vozes prontas, mantém as palavras mesmo com uma Semelhança alta.
- Se ouvir um artefacto grave parecido com um gemido no fim das linhas cantadas (causado pelo rastreador de afinação a prender-se em caudas fracas de reverberação ou fugas quando a frase se desvanece), experimente definir **Gate final** para *Firme* ou *Precisa* e **Deteção** para *Rigoroso* ou *Muito rigoroso* (mantendo **Tom mínimo** em *75 Hz* ou subindo-o perto da nota real mais grave de quem canta).

### Ajustes avançados {#advanced-settings}

O botão **Avançado** no cabeçalho do editor abre ajustes só para este take. A maioria das músicas
nunca precisa deles. Eles são guardados com o take, então *Editar* os encontra como você os deixou.
O botão acende quando algum ajuste difere do padrão, e **Restaurar padrões** devolve
todos.

Todos os números são usados tal como os escreve. Um fora do intervalo habitual de uma definição (o que a sua linha indica) põe a caixa âmbar e é usado na mesma, para quem quer experimentar; um que o motor não aceita, como um top_p acima de 1, é ajustado para o valor mais próximo que ele aceita quando sai da caixa, e a caixa avisa.

**Valores longe das predefinições podem estragar um take.** Estas definições mudam o que se pede ao modelo, e algumas combinações (uma temperatura alta do planeador com uma Variedade do plano mais animada, por exemplo) fazem o plano sair ilegível ou a renderização falhar. Se um take falhar depois de uma mudança aqui, carregue em **Restaurar padrões**, ou aproxime os valores das predefinições, e tente de novo; o registo indica os valores com que um plano ou uma renderização falhou.

Alguns agem sobre o plano, e outros sobre o render e o ficheiro final:

- **Passos de difusão** (16–64, padrão 32): quantos passos o decodificador de áudio dá. Mais passos demoram
  mais para renderizar.
- **Seguir o estilo/CFG** (0–100, padrão 1.0): com que firmeza a música segue o estilo e a letra, a orientação
  da etapa que transforma a partitura em som (CFG). Acima de 1.0 ela se aproxima deles; abaixo, se afasta. A
  diferença é sutil em valores pequenos, e um render leva um pouco mais. Qualquer valor que o motor aceite pode ser digitado:
  uma orientação muito alta tende a soar áspera mais do que fiel. Aparece quando o motor tem o recurso: yue2.cpp, ou o motor ComfyUI
  na versão mais recente (reconstrua um motor Docker antigo para tê-lo).
- **Evitar:** palavras de que se afastar, como “drums” ou “rap vocals”. Elas são acrescentadas ao estilo
  como “avoid: …”. É uma dica para o planeador, não uma garantia: o renderizador não tem prompt negativo.
- **Fixar tom:** o plano é transposto para este tom depois que o planeador o escreve. O planeador ignora
  um tom citado no estilo, então isso é feito na própria partitura: cada nota e cada acorde se desloca o
  mesmo intervalo e a armadura é reescrita. Um plano menor continua menor, e só a
  tónica se move. Um plano que a aplicação não consegue ler com certeza, como um em um modo ou com uma mudança de tom
  no meio, fica no tom do planeador e o log diz isso.
  Não se pode pedir um modo ao planeador, por isso o bloqueio só nomeia a nota; para uma música em menor, faça algumas e fique com uma em menor (**Tentar mais** faz várias de uma vez).
- **Fixar andamento** (BPM): o plano é fixado neste andamento, que substitui qualquer andamento do estilo ou da
  própria partitura do planeador, e o render o segue.
- **Compasso** (Auto, 4/4, 2/4, 3/4 ou 6/8): a partitura é escrita neste compasso e a renderização segue-a: 3/4 para uma valsa, 6/8 para um balanço. Auto deixa a escolha ao planeador, que quase sempre escreve em quatro. Não vale para um cover, que mantém o da sua gravação.
- **Limite de tokens da partitura** (padrão 8192): o máximo que o planeador pode escrever. Um limite menor impede que o plano de uma música curta
  se estenda.
- **Limite de acorde sustentado** (compassos, padrão 8): o máximo de compassos que o planeador fica em uma mesma fundamental antes
  de ter que mudar.
- **Bónus de harmonia fora do tom** (0–10, padrão 0): com que força o planeador é empurrado para acordes
  emprestados e fundamentais fora do tom principal. Esses dois agem sobre as escolhas do planeador, então aparecem como
  uma diferença nos acordes do plano mais do que como uma diferença clara ao ouvido. Compare na janela
  Partitura.
- **As vozes seguem as indicações** (uma caixa de seleção sob a caixa da letra, que aparece quando a letra tem uma indicação de voz como
  `[male voice]`; ligada para um take novo): a melodia de cada linha indicada se move por oitavas até onde canta a voz que
  a indicação nomeia. Veja [A letra](#the-words).
- **Seguir esta estrutura exatamente** (uma caixa de seleção sob a caixa da letra, não em Avançado; músicas; desligada por padrão): o plano escreve exatamente as secções que a letra nomeia, em
  ordem, e nenhuma outra. Desligada, o planeador dá forma à música por conta própria e muitas vezes acrescenta uma intro, um outro ou um
  interlúdio, ou deixa uma secção de fora. Um plano ainda pode terminar antes da lista.
- **As secções começam diferente** (Seguir a harmonia, Sempre, Nunca): se uma secção pode começar com os mesmos
  acordes da anterior. *Seguir a harmonia* liga a partir de Colorida e deixa desligado abaixo disso; *Sempre* e
  *Nunca* decidem para este take em qualquer nível, para comparar dois planos com e sem.
- **Volume alvo:** o nível para o qual um take é normalizado. Só se aplica quando a normalização está ligada.
- **Fade final** (segundos, padrão 3): a duração do fade quando um take é cortado no limite de
  duração.
- **Amostragem** (recolhida no fundo da janela): os valores de amostragem do planeador e da etapa musical, temperature, top_p, top_k e repetition_penalty, para quem os quer em números. Cada caixa deixada vazia segue a Variedade do plano (o planeador) ou a Interpretação (a etapa musical) e mostra o valor a cinzento; um valor escrito substitui só esse, e o cartão mostra então *(próprio)* ao lado do Plano ou da Interpretação. Os valores são guardados com o take e o seu ficheiro de receita. Valores muito afastados das predefinições podem levar o planeador a escrever uma partitura que não se consegue renderizar.

### O que pôr na caixa Estilo {#what-to-put-in-the-style-box}

O YuE2 lê isto como a descrição de uma gravação, então descreva uma gravação. Idioma, género, voz,
instrumentos, clima, andamento e produção, mais ou menos nessa ordem, tudo em uma frase. Listas de tags soltas
funcionam pior, e marcadores de secção como `[Verse]` vão na letra, não aqui.

Os chips **Vocal** abaixo escrevem no estilo por você: feminina, masculina ou dueto, e um caráter
como soprosa ou rouca. São um atalho de digitação, e você pode editar o resultado à mão.

**Sons**, por baixo da caixa, oferece instrumentos, formas de tocar, géneros, produção e ritmo. Clique num para o adicionar ao estilo, de novo para o tirar, e use as suas quatro barras para dizer com que força o quer, de Subtil a Principal. Os instrumentos estão em grupos como Synths, Cordas e Metais: clique num grupo para o abrir. O que escreve na caixa também aparece ali. Para tirar o estilo de uma gravação, veja [Extrair o estilo](#extracting-the-style).

### Rascunhar a letra {#drafting-the-lyrics}

**A estrutura.** Acima da caixa da letra, enquanto ela não tem palavras, uma música tem uma **estrutura** para montar, como um instrumental: uma lista de secções que você pode reordenar, remover e acrescentar (intro, verso, pré-refrão, refrão, ponte, interlúdio, outro).

- **Começar de…** a preenche com uma forma comum, e a dica de cada forma diz para que ela serve.
- Um **interlúdio** é uma passagem instrumental: quem escreve põe a tag dele numa linha própria, e o planeador o toca com a voz instrumental.
- **Colocar secções na caixa da letra** coloca as tags como secções vazias para escrever embaixo à mão.
- Assim que a caixa tem palavras, a letra é o que é cantado e a estrutura sai do caminho.

**Escrever letra**, ao lado da caixa da letra, pergunta sobre o que é a música e escreve palavras para as secções que você montou.

- **Linhas por verso ou refrão** define o tamanho de cada um: mais linhas numa secção fazem uma música mais longa, porque o planeador escreve mais ou menos tanta música quanto há palavras.
- O estilo acima define o clima.
- O Gemma escreve o rascunho no mesmo motor, e ele chega à caixa com um título se você não tinha dado um; um [LLM externo](#external-llm) pode escrevê-lo no lugar, configurado em Definições.
- A janela fecha assim que o rascunho começa, e o progresso aparece ao lado da caixa da letra.

Os botões do editor de letras também adicionam qualquer uma dessas secções, além de indicações de voz (+ Homem, + Mulher, + Ambos).

**Como as linhas soam** define o ritmo e a rima que quem escreve busca, de *Natural* (o padrão) a *Curto e direto* ou *Longo e fluido*: [A letra](#the-words) lista cada opção.

É um primeiro rascunho. As linhas têm métrica e rima, mas um modelo recorre a imagens conhecidas, e nada verifica se uma linha já é de outra pessoa. Leia e torne-a sua antes de planear.

---

## Escrever uma música a partir de um prompt: todas as opções {#writing-a-song-from-a-prompt-every-option}

**+ Música** já tem muitas opções. Nenhuma é obrigatória: um estilo e um pouco de letra bastam, como em
[Sua primeira música](#your-first-song). Este capítulo passa por todas na ordem em que o editor as mostra,
nas três colunas (a música, a letra e o som), e depois pelo que fazer após o plano. Termina com uma
tabela dos desejos comuns, como uma música mais longa ou um refrão que soe diferente do verso.

As colunas podem ficar mais largas ou mais estreitas: arraste a barra entre duas delas (aparece quando o rato está sobre o espaço entre elas) e faça duplo clique nela para voltar às larguras habituais. As larguras ficam guardadas neste navegador. Numa janela estreita, as colunas ficam umas por cima das outras.

### A música {#the-song}

- **Título.** Opcional. Em branco, a primeira linha da letra é usada.
- **Estilo.** A lista **Escolher um estilo…** tem 200 pontos de partida, do afrobeats ao zydeco, em ordem alfabética.
  Escolher um preenche a caixa Estilo com uma descrição completa, que você pode editar depois. Os chips abaixo são dez
  começos rápidos para uma música: warm indie rock, soulful jazz-pop, synthwave, acoustic ballad, heavy rock, modern pop,
  country, hip hop, smooth R&B e dance pop. Veja [O que pôr na caixa Estilo](#what-to-put-in-the-style-box).
- **Escrever estilo.** Escreva uma ideia breve na caixa Estilo e clique em **Escrever estilo**, ao lado de **Escolher um estilo…**,
  para a expandir num prompt de estilo do YuE2 rico e detalhado, cobrindo subgénero e época, instrumentos específicos e
  técnicas de execução, ritmo e groove de baixo, andamento, cor harmónica, carácter de produção, ambiente e interpretação
  vocal (ou instrumentos principais em modo Instrumental). Usa o LLM escolhido nas Definições: o seu LLM externo executa de
  imediato sem esperar atrás de uma renderização, enquanto o Gemma local entra na fila da GPU e é descarregado quando termina.
  Qualquer palavra-gatilho de LoRA de estilo ativo é mantida no início.
- **Guardar um estilo seu.** **Guardar**, ao lado da lista, guardada o que está na caixa Estilo com um nome que você
  der. A primeira entrada da lista, **Estilos guardados**, abre os que você guardou; a lixeira ao lado de um o exclui, e a
  busca da lista os encontra junto com os 200. Guardar com um nome já usado substitui aquele estilo. A palavra-gatilho de um
  LoRA de estilo não é guardada, e é posta de novo para o LoRA escolhido quando você usa o estilo.
- **Um andamento no estilo é só uma dica.** O planeador costuma escolher o dele. Para fixar o andamento, use **Fixar andamento** em
  Avançado.
- **Vocal.** Os chips escrevem uma voz (feminina, masculina, dueto e um caráter) no estilo por você.
- **LoRA de estilo.** Na parte de baixo da coluna do som. Veja [LoRAs de estilo](#style-loras).

### A letra {#the-words}

**A estrutura.** Acima da caixa da letra, enquanto ela não tiver palavras, há uma lista de secções: a ordem que
a música vai seguir. Cada linha pode ser trocada por outra secção, movida para cima ou para baixo (ou arrastada), ou removida, e os
chips sob a lista acrescentam uma secção. As secções são intro, verso, pré-refrão, refrão, ponte, interlúdio e outro.
Um **interlúdio** é uma passagem instrumental: não tem palavras, e o planeador o toca com a voz instrumental.
(`solo` não é uma secção que o planeador conheça; o interlúdio é a forma de pedir um.)

**Começar de…** preenche a lista com uma forma comum. Passe o rato sobre uma opção para ver a que ela se adapta:

| Forma | Secções | Combina com |
|---|---|---|
| Verso, refrão, ponte | verso, refrão, verso, refrão, ponte, refrão | a canção clássica: pop, rock, country |
| Curta | verso, refrão, verso, refrão | folk, punk, primeiro rock and roll |
| Intro e outro | intro, verso, refrão, verso, refrão, outro | baladas, soft rock, cantautores |
| História | verso, verso, refrão, verso, refrão, outro | músicas narrativas, folk, country |
| Pop com pré-refrão | verso, pré-refrão, refrão, verso, pré-refrão, refrão, ponte, refrão | pop moderno, dance-pop, pop rock |
| Gancho primeiro | refrão, verso, refrão, verso, refrão, ponte, refrão | pop da era do streaming, indie pop |
| Curta e simples | verso, refrão, verso, refrão, refrão | punk, garage rock, rockabilly |
| Hip-hop | intro, verso, refrão, verso, refrão, verso, outro | rap, hip-hop, trap, R&B |
| Ponte dupla | verso, refrão, verso, refrão, ponte, ponte, refrão, refrão | power ballads, rock progressivo e sinfónico |
| Interlúdio | verso, refrão, interlúdio, verso, refrão, ponte, refrão | rock, pop rock, indie |
| Todas as partes | intro, verso, pré-refrão, refrão, interlúdio, verso, pré-refrão, refrão, outro | pop, dance-pop |

**Quantas secções.** O planeador costuma escrever de 8 a 10 secções seja o que for que a letra peça, então uma lista com mais
de 10 é condensada e as palavras das secções que ele descarta não são cantadas. O montador avisa quando a lista está
tão longa. Uma música não fica mais longa com mais secções; cada uma simplesmente fica mais curta. Veja
[Deixar a música mais longa](#making-the-song-longer).

**Colocar secções na caixa da letra** insere as secções como tags vazias, prontas para escrever embaixo à mão. Assim que a caixa tem
palavras, a letra é cantada, e o montador sai do caminho.

**Escrever letra.** Descreva sobre o que é a música e um modelo escreve palavras para as secções que você montou. Ele pede
três coisas:

- **Linhas por verso ou refrão** (4, 6 ou 8; 6 por padrão). Mais linhas em uma secção dão uma música mais longa,
  porque o planeador escreve mais ou menos tanta música quanto há palavras. Uma intro, uma ponte ou um outro ficam em 2 a 4 linhas,
  e um interlúdio não tem nenhuma.
- **Como as linhas soam.** A lista mostra as sílabas que cada linha busca. O autor antigo produzia quase sempre as mesmas
  linhas rimadas de oito sílabas, e isto muda isso:

| Opção | Busca | O que você recebe |
|---|---|---|
| Natural (padrão) | 3-13 sílabas | Uma mistura de linhas curtas e longas, algumas rimas, sem pulsação fixa |
| Rima regular | 6-10 sílabas | Linhas iguais que rimam de duas em duas: a forma tradicional, e o que o autor fazia antes |
| Ritmo falado | 5-14 sílabas | Coloquial e rítmico, como a fala ou o rap, com rimas internas |
| Rima solta | 4-13 sílabas | Algumas rimas, algumas toantes, algumas nenhuma, e linhas de tamanhos variados |
| Curto e direto | 3-6 sílabas | Linhas curtas e frases repetidas |
| Longo e fluido | 10-14 sílabas | Linhas longas que fluem como um pensamento |

  A última opção é lembrada. São metas, não garantias: um modelo de linguagem as segue de perto nos
  extremos (curto e direto, longo e fluido) e com mais folga nos meios-termos.
- **O pedido** em si, com suas próprias palavras, e o estilo acima, que dá o clima. O pedido é guardado com o take,
  então abrir um take e clicar em **Escrever letra** mostra sobre o que se pediu que fosse, pronto para mudar e escrever de novo.

O rascunho chega à caixa da letra, e a janela se fecha assim que ele começa. É um primeiro rascunho: leia e torne-o
seu.

**Seguir esta estrutura exatamente** (a caixa de seleção sob a caixa da letra, desligada por padrão). O planeador toma as tags
de secção da letra como orientação, e por conta própria escreve sua própria forma: muitas vezes acrescenta uma intro e um outro,
troca uma ponte por um interlúdio e um verso, ou condensa uma lista longa. Com isto ligado, o plano escreve exatamente as
secções que a letra nomeia, nessa ordem, e nenhuma outra. Ele não pode acrescentar uma intro ou um outro que você não
tenha posto. O planeador continua a decidir como é a música e quando cada secção começa. Só se aplica a músicas.

**Quem canta cada linha: indicações de voz.** Uma linha sozinha entre colchetes que nomeia uma voz diz quem canta as
linhas seguintes, até a próxima indicação ou a próxima secção:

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

Escreva uma indicação como `[male voice]`, `[female voice]` ou `[both voices]`, cada uma numa linha própria entre colchetes.

- O editor de letras ampliado tem os botões **+ Homem**, **+ Mulher** e **+ Ambos** no cabeçalho para inseri-las no cursor.
- Essas são as formas com que o recurso foi testado, junto com `vocal` no lugar de `voice` (`[female vocal]`) e `[male and female voices]` para ambos.
- Você pode acrescentar palavras suas depois de uma vírgula, como em `[female voice, soft and close]`; elas não mudam quem canta.
- Uma secção sem indicação fica a cargo do planeador.
- Outras grafias também são lidas, para que letras escritas em outro lugar não sejam ignoradas: `[man]`, `[woman]`, `[duet]`, uma indicação dentro da tag de uma secção como `[Verse 2 - female vocal]`, e uma indicação entre parênteses, `(female voice)`. Colchetes são o hábito mais seguro: palavras entre parênteses costumam ser backing vocals, e podem ser cantadas.

**Uma indicação sozinha não decide a voz.** Quem canta depende sobretudo de quão aguda a melodia está escrita: a mesma linha uma oitava acima é cantada por uma mulher, e o planeador gosta de escrever um verso em duas oitavas, a mudar a cada quatro linhas mais ou menos, seja quem for o indicado.

- **As vozes seguem as indicações** (uma caixa de seleção sob a caixa da letra, visível assim que a letra tem uma indicação; ligada num take novo) mantém as indicações: quando o plano é escrito, cada trecho indicado da melodia é movido por oitavas inteiras para onde aquela voz canta, grave para um homem e agudo para uma mulher. Nada mais muda no plano.
- Isso é refeito antes de cada renderização, então acompanha uma mudança na letra ou na partitura.
- Na página Partitura, **Vozes pelas indicações** faz o mesmo uma vez na partitura da caixa, para um take feito sem a caixa marcada; guarde a partitura e renderize.

Três coisas a saber:

- **Quem canta uma linha ainda é em parte sorte.** Com a melodia no lugar, a maioria das linhas vai para a voz
  indicada, mas um render ainda pode dar uma para a outra voz. Renderize de novo com outra seed, ou use
  **Tentar mais**.
- **Ambas** põe a linha onde uma mulher canta e deixa a segunda voz para o render, que muitas vezes põe uma
  em um refrão. Pede um dueto mais do que o cria: quanto você ouve da segunda voz varia de um
  render para outro. Ainda não há como escrever dois cantores em uma linha sem que a letra sofra.
- Um take feito antes de esta caixa existir mantém a partitura como está; marque-a, ou use **Vozes pelas indicações**, para ajustá-la.

**Escrever à mão.** O botão Expandir abre um editor em tamanho cheio com botões para intro, verso, pré-refrão,
refrão, ponte, interlúdio, outro e instrumental. Uma secção é uma linha como `[Verse]` seguida das linhas dela; uma
tag sem linhas embaixo, como `[Interlude]`, é uma passagem instrumental.

### O som {#the-sound}

- **Harmonia** (o controle deslizante): o quão ousados são os acordes. Uma música nova começa em **Variada**, com a interpretação
  em **Ampla** (e **Padrão** para covers): nos nossos próprios testes essa combinação deu as interpretações mais
  interessantes do ponto de vista musical, pelo que é um bom ponto de partida. Mova
  qualquer um dos dois como quiser. Takes existentes mantêm aquilo com que foram feitos. Por conta própria, o planeador tende a escrever um loop de
  quatro acordes e usá-lo em todas as secções, e cada nível o afasta um pouco mais disso. Os níveis se somam uns
  aos outros:

  | Nível | O que faz com os acordes | Escolha quando |
  |---|---|---|
  | Familiar | Nada: os acordes do YuE2, muitas vezes um único loop para a música toda | Você gosta da primeira ideia do planeador, ou quer o acompanhamento mais simples |
  | Variada | Desestimula repetir exatamente os acordes que acabou de usar, então os recolore (um F, depois um Fmaj7) mas fica no tom | O loop soa igual demais e você quer que a música continue convencional |
  | Colorida | O mesmo, com mais força: verso e refrão se separam, com acordes mais ricos. Uma secção também não pode começar com os mesmos acordes da anterior, então um refrão não começa mais como o verso | Você quer que o refrão seja um impulso, não uma repetição. Um bom primeiro passo |
  | Aventureira | Desestimula as *fundamentais* usadas há pouco, não só as grafias, então a harmonia precisa viajar, e pega acordes emprestados de fora do tom | Você quer movimento e surpresa, e vai ficar atento a um acorde que soe estranho |
  | Fora do tom | Ousada, com uma atração por acordes fora do tom | Experimentos. Conte com descartar alguns planos |

  A partir de Colorida, as escolhas de acordes saem mais diferentes de uma secção para outra: mais acordes diferentes em uma
  música, mais padrões de quatro compassos que não se repetem, e menos refrões que copiam o começo do verso. O plano continua
  a ser uma música normal, então vale a pena tentar um ou dois níveis acima antes de recorrer a uma Variedade do plano mais solta.
  Em **Avançado**, **As secções começam diferente** pode ser posto em *Sempre* ou *Nunca* para testar um plano com e sem
  a regra do refrão; o padrão, *Seguir a harmonia*, fica ativo a partir de Colorida. Um estilo como trap ou ambient costuma
  ser baseado em loops por natureza, então espere uma mudança menor do que em pop ou rock. Veja [Harmonia](#harmony) para as medições.
- **Variedade do plano.** Com que liberdade o planeador escreve todo o resto. Veja [Variedade do plano](#plan-variety).
- **Interpretação.** Como as notas são tocadas no render. Veja [Interpretação](#interpretation).
- **Limite de duração.** O mais tarde que a música pode terminar. Veja [Duração](#length).
- **Modo.** *Completo* mantém os acordes do plano; *melodia* deixa o acompanhamento livre. *Sem partitura*, para músicas, não escreve
  plano nenhum: veja [Uma música sem partitura](#a-song-with-no-score).
- **Seed**, e **manter esta seed**. Veja [A seed, e reproduzir um take](#seed-and-reproducing-a-take).
- **Acabamento de produção** e **Normalizar o volume.** Veja [Acabamento de produção](#production-polish).
- **Renderizar assim que o plano estiver pronto**, ao lado do botão no pé da janela, faz o plano e o render
  sem parar no meio. Vem marcado de início, e o editor lembra sua escolha. Desmarque para ler o
  plano primeiro.
- **Avançado** (o botão do cabeçalho): passos de difusão, Seguir o estilo/CFG, Evitar, Fixar tom, Fixar andamento, a partitura mais longa,
  limite de permanência em um acorde, bónus de harmonia externa, Secções que começam diferente, loudness alvo e o fade final. Veja
  [Ajustes avançados](#advanced-settings).
- **Masterização** (o botão à esquerda dele, ou prima **M**, quando o take tem som) abre o rack de masterização sobre o editor para o take nele. O botão fica verde enquanto o rack muda como o take soa. Alterne entre os barramentos **Master** e **Vocal** na barra por baixo do cabeçalho para moldar toda a mistura ou processar o vocal isolado em separado com controlos em tempo real de **Nível do vocal** (-12 a +12 dB), **Fundo** (-12 a +6 dB) e **Solo** apenas na escuta em direto (os takes com voz gravada, incluindo takes com harmonia vocal, mantêm automaticamente as metades de vocal e acompanhamento antes da mistura; outros takes cantados usam stems separados ou oferecem **Criar stems**). Os módulos do rack, em ordem:

  1. **Supressor de ruído e gate DS-201** (abaixo)
  2. Um EQ estilo 1073
  3. Um equalizador paramétrico
  4. Um compressor
  5. **501 Chorus Echo** (abaixo)
  6. Um alargador estéreo (barramento Master)
  7. **480L Mastering Reverb** (abaixo)
  8. **Espaço 3D** (barramento Master, abaixo)
  9. Um limitador

  Cada módulo se recolhe à sua barra com a seta à esquerda, e o take lembra quais estão recolhidos. Os botões giratórios e faders ajustam-se clicando e arrastando na vertical (**Shift** para controlo fino, duplo clique para repor), para que o deslocamento com dois dedos no trackpad percorra sempre o rack com fluidez.

  **Motor DSP (`WEBAUDIO | WASM`).** O seletor no cabeçalho do rack vem em **WASM** por predefinição, executando toda a cadeia de masterização (supressor de ruído e gate DS-201, EQ 1073 e paramétrico de 7 bandas em 64 bits com sobreamostragem 2x, compressor FET 76-LN de latência zero, 501 Chorus Echo, alargador estéreo vintage, reverb algorítmico 480L e limitador brickwall true-peak 670 com sobreamostragem 4x e medição LUFS e true-peak ITU-R BS.1770-4) numa única passagem AudioWorklet em Rust WebAssembly. Pode regressar a **WEBAUDIO** a qualquer momento para comparar; sobre HTTP remoto não encriptado (onde os navegadores desativam o AudioWorklet), o rack recua automaticamente para Web Audio.

- **Supressor de ruído e gate DS-201**, primeiro na cadeia tanto no barramento Master como no barramento Vocal (em WASM e em Web Audio), combina dois estágios independentes de controlo de ruído com 6 predefinições de fábrica:
  - **DE-NOISER:** um redutor de ruído adaptativo de banda larga seguro para música, para ruído de fundo contínuo, zumbido e ar de sala, com modos de foco **BROAD** (espectro completo), **HISS** (ruído agudo de fita, microfone e ar) e **HUM+HISS** (zumbido elétrico de 50/60 Hz, graves indesejados e ruído agudo protegendo o núcleo vocal), profundidade **SUPPRESS** (`0-100%`), teto de sensibilidade **FLOOR** (`-75` a `-20 dB`) e um medidor LED em direto da redução em dB.
  - **KEY FILTER:** molda o sinal de disparo sidechain com **LO CUT** (`20 Hz` a `2 kHz`, rejeitando vazamento de bombo e baixo) e **HI CUT** (`500 Hz` a `20 kHz`, rejeitando vazamento de pratos de choque e pratos), além de **KEY LISTEN** apenas na escuta em direto para isolar o sinal filtrado enquanto afina os cortes (nunca incluído nas exportações).
  - **DYNAMICS:** alterna entre um **EXPANDER** descendente suave de curva branda e um **GATE** de histerese com duplo limiar, com **THRESH**, **RATIO / HYST**, **RANGE** (piso de atenuação de `-80` a `0 dB`), **ATTACK**, **HOLD**, **RELEASE**, luzes tipo semáforo **CLOSED / HOLD / OPEN** e um medidor de atenuação em direto.

  **O equalizador paramétrico.** Cada uma das sete bandas é um ponto no gráfico:

  - Arraste um ponto na horizontal para a frequência, e para cima ou para baixo para o ganho.
  - Gire a roda sobre ele para a largura; clique duas vezes para devolvê-lo ao lugar.
  - A faixa sob o gráfico define o tipo da banda escolhida (corte de graves, prateleira de graves, sino, notch, prateleira de agudos, corte de agudos) e a liga ou desliga.
  - **Plano** volta todas as bandas a 0 dB, e o botão no canto do gráfico muda quantos decibéis ele mostra.

  **Teclas.** Com o rack aberto, a barra de espaço toca e pausa o take, **M** fecha o rack e as setas se movem nele e ajustam o volume, como na página principal. Esc fecha o rack, e de novo fecha o editor.

- **501 Chorus Echo**, entre o compressor e o alargador/reverb nos barramentos Master e Vocal, modela uma unidade clássica de eco de fita, chorus estéreo BBD e reverb de 3 molas:
  - Botão **CHORUS** + potenciómetro **INTENSITY**: chorus estéreo suave de dupla fase.
  - Botões **ECHO** e **S on S**: delay de fita de 4 cabeças (**MODE** de 1 a 6: `PB1`, `PB2`, `PB3`, `PB1+PB3`, `PB2+PB3`, `PB1+PB2+PB3`) mais a cabeça Sound-on-Sound extralonga (`0,55 s` a `1,8 s`), com saturação de fita, atenuação de agudos no feedback, ligeiro wow e flutter, **REPEAT / SINGLE** (feedback versus slapback único), **DIRECT ON/OFF** (kill-dry) e **SYNC** opcional bloqueado ao BPM detetado do take (`1/16` a `1/2`).
  - **REVERB** (**VOLUME** de `OFF` a `100%`): reverb de tanque de 3 molas, mais **TONE** apenas no sinal wet (**BASS** e **TREBLE**, ±10 dB), barra LED de nível de entrada e 8 predefinições de fábrica.

- **480L Mastering Reverb**, entre o alargador e o Espaço 3D, acrescenta ambiência clássica de estúdio afinada para masterização: 6 algoritmos base (*Large Hall*, *Medium Hall*, *Small Hall*, *Plate*, *Ambient Space* e *Room*), 32 predefinições clássicas dos bancos 480L v3.0 e de masterização com seletores <strong>&lt;</strong> / <strong>&gt;</strong>, filtros HPF e LPF pré-reverb comutáveis de 12/24 dB/oct, matrizes Mid/Side de entrada e saída, **Dynamic Wet Ducker** acionado pelo sinal dry com medidor de redução de ganho de 8 LEDs, largura estéreo (0–150%) e **Mono-Maker** de 24 dB/oct, mistura Dry/Wet de fase linear com **Escala Mastering** (curso fino de 0–10%), **Delta (Solo Wet)** e alternância entre a vista clássica **LARC** de 6 faders e a **Vista Mastering** completa.

- **Espaço 3D**, um módulo do rack entre a reverb e o limitador, posiciona o take ao seu redor para fones, de um de dois jeitos:

  | A partir de | O que você ajusta |
  |---|---|
  | **Mix** | Dois alto-falantes virtuais na frente (**Largura**) e dois atrás (**Traseiro**), com **Surround** a definir quanto da largura e da ambiência do mix toca pelos de trás; arraste também os alto-falantes no círculo. **Altura** eleva todos e **Sala** acrescenta uma sala curta. |
  | **Stems** | Cada stem do take é posicionado sozinho: escolha um sob o círculo, depois arraste em volta do círculo para posicioná-lo, e a roda o espalha. **Criar stems** abre a janela Stems quando o take não tem. |

  **Frente**, **Ampla** e **Em volta** ajustam tudo de uma vez. O que você ouve é para fones e nunca faz parte do ficheiro do take. Para guardar:

  - **Transferir**, em Fones, guarda como WAV.
  - **FLAC** e **AC-3**, em Alto-falantes 5.1, guardam o take para alto-falantes surround (a partir dos stems, cada um vai para os alto-falantes dos dois lados de onde está posicionado).
  - A janela Guardar do take oferece os mesmos downloads enquanto o Espaço dele está ativo.

### Deixar a música mais longa {#making-the-song-longer}

A duração de uma música é definida pelo plano, e o render segue a duração do plano. Isto é o que a move:

| Para conseguir… | Faça isto |
|---|---|
| Uma música mais longa | Dê mais linhas a cada secção (**Linhas por verso ou refrão**: 6 ou 8) |
| Uma música mais lenta e mais longa | Ponha um **Fixar andamento** em Avançado. O mesmo plano com menos BPM dura mais |
| Uma música mais longa a acrescentar secções | Não funciona: um plano tem cerca de 8 a 10 secções, então mais só ficam mais curtas ou são condensadas |
| Mais do que o plano permite | Escreva um plano novo; as durações variam muito entre execuções com a mesma letra |
| Uma música que termine no fim da letra | Aumente o limite de duração só se ela for cortada; o limite é um teto, não uma meta |

### Depois do plano {#after-the-plan}

- **Renderizar esta partitura** cria um take novo sempre que o take aberto já tem áudio, então um render nunca sobrescreve um
  que você queira comparar. Um take que ainda não tem áudio é completado.
- **Manter esta melodia** (depois de mudar a letra de um take): canta a partitura do take com a letra nova, como take novo. A
  melodia não pode ganhar secções nem notas, então se sua letra tiver mais secções que a melodia, ou muito mais ou muito menos
  sílabas do que ela tem notas (linhas longas em uma melodia feita para curtas, ou curtas em uma feita para longas), a
  caixa se desmarca sozinha e um plano novo é escrito, com uma linha a dizer por quê. Veja [Mesma melodia, letra nova](#same-tune-new-words).
- **Filtrar a biblioteca.** Os botões **Música**, **Cover** e **Instrumental** ao lado dos filtros mostram só esses
  tipos no espaço aberto; escolha mais de um, ou nenhum para todos os tipos.

---

## Ler e corrigir o plano {#reading-and-fixing-the-plan}

O plano é escrito em **notação ABC**: música como texto puro, letras no lugar de pontos em uma pauta.
Chris Walshaw a criou no começo dos anos noventa para mandar melodias folk por e-mail, e ela pegou.

Você não precisa lê-la. A aplicação mostra o mesmo plano como **cifra** e como **notação
em pauta** de verdade sob o editor, e **Piano roll** abre tudo em tamanho cheio. Mas o texto é o que o YuE2
escreveu e a partir do que renderiza, então vale a pena saber se orientar nele.

### Ler um plano {#reading-a-plan}

Um plano começa com um cabeçalho, uma letra e dois-pontos por linha:

```
X:1
M:4/4
L:1/32
Q:1/4=120
V: Vocal clef=treble name="Vocal Melody"
V: Ins   clef=treble name="Ins Melody"
K:D#m
```

| Linha | Significa |
|---|---|
| `X:1` | o número da melodia. Todo ficheiro ABC começa com um |
| `M:4/4` | a fórmula de compasso — quatro tempos por compasso |
| `L:1/32` | a duração unitária: uma letra sozinha dura uma fusa |
| `Q:1/4=120` | o andamento — uma semínima a 120 batidas por minuto |
| `V:` | declara uma voz. O YuE2 escreve duas, uma linha vocal e uma instrumental |
| `K:D#m` | o tom, ré sustenido menor. `K:` sempre vem no fim do cabeçalho |

Depois, a música em si:

```
% intro
V: Vocal
z24z4"D#m"z4|"D#m"z32|
V: Ins
Z|d16a16-|a16g8a8|
```

- **As notas são letras.** `d16` é um ré que dura 16 unidades. As minúsculas soam uma oitava acima das maiúsculas,
  e `'` ou `,` as deslocam mais.
- **`-` liga** uma nota à seguinte, para que soem como uma só.
- **`z` é uma pausa**, com uma duração como uma nota. Um `Z` maiúsculo é uma pausa de compasso inteiro.
- **Os acordes ficam entre aspas duplas**, como `"D#m"`, e vêm antes da nota em que começam. É isto
  que **localizar e substituir** edita.
- **`|` é uma barra de compasso**, e **`%` abre um comentário** — é assim que as secções são marcadas:
  `% intro`, `% verse`, `% chorus`.

Então esse trecho diz: ré sustenido menor, quatro por quatro, 120 batidas por minuto, e durante a intro a
voz fica calada a carregar o acorde, enquanto o instrumento toca um ré e um lá ligados, e depois sol e lá.

Duas consequências práticas. **Editar os acordes é seguro** mesmo que as notas pareçam opacas — são só
as partes entre aspas, e todo o resto pode ficar como está. E **se você editar o plano, o render
usa o que você editou**, então consertar um costuma ser mais rápido do que jogar de novo até sair um bom.

### Ouvir o plano {#hearing-it}

A aba **Notação** tem um player acima das pautas. Clique em **Tocar** para ouvir o plano como está na
caixa, com edições e tudo, para julgar de ouvido uma melodia de que você duvida antes de gastar um render
com ela. As notas tocadas são destacadas ao longo da reprodução, e o controle de andamento dele muda só a prévia,
não a partitura. Tocá-lo para o que estiver na barra do player, porque duas coisas ao mesmo tempo não
servem a ninguém, e fechar a janela — ou passar para Cifra ou Letra — também o para, para que nada fique
A tocar sem um controle à mão.

**Instrumentos** toca cada voz com um instrumento que o estilo nomeia, em vez de um piano o tempo todo:

- Um estilo que diz *electric guitar, drums* é ouvido com uma guitarra, os acordes tocados por outra, e um baixo embaixo. Uma linha cantada é substituída por uma voz, e a melodia de um instrumental não.
- Um estilo que nomeia bateria ganha também uma parte de bateria, escrita sobre o compasso da própria partitura — um backbeat para o rock, o quatro por quatro para música de pista, um ride para o jazz, algo mais esparso para uma balada — e ela toca do começo ao fim, já que a partitura não tem secções em que possa ficar quieta.
- A linha ao lado do player diz o que foi escolhido, e desmarcar volta ao piano que você ouviria de outro jeito.

É uma leitura do estilo, não da renderização: o YuE2 decide a interpretação real e acrescenta partes que a partitura nunca teve, então trate isso como o plano tocado nas cores certas e não como o som que o take terá.

**Transferir MIDI** salva a partitura para uma DAW:

- Cada parte é uma faixa própria, no próprio canal, com o instrumento que a prévia usou definido nesse canal: a linha vocal, a linha instrumental e, a menos que você desmarque **Acordes**, as cifras como uma parte de acordes com o baixo ao lado (o único lugar onde a harmonia é escrita como notas), e bateria no canal 10 quando o estilo pede.
- Os instrumentos são números de programa General MIDI, então sua DAW os toca com os próprios sons, e o tempo e o compasso estão no ficheiro.
- Um plano que muda de compasso no meio é escrito no compasso em que começa — só esse fica registrado — enquanto as notas mantêm as próprias durações.

Clicar numa nota da pauta põe o cursor no ABC que a escreveu.

**Fora da extensão.** Uma partitura com uma nota acima ou abaixo do que esses instrumentos tocam é tocada deslocada por oitavas inteiras até caber, e a linha ao lado do player diz quanto; a pauta, o ficheiro MIDI e a própria partitura não mudam. Os instrumentos não têm todos o mesmo tamanho — um baixo vai bem mais grave que um piano —, por isso a linha aparece quando uma partitura é deslocada. Uma partitura sem notas não tem o que tocar e diz isso.

**Os sons.** O player precisa das amostras de notas, que não fazem parte da aplicação: cada instrumento tem uns 7 MB, é buscado na origem na primeira vez que uma prévia o usa e guardado na biblioteca, então depois funciona offline. **Tocar** busca o que a partitura atual precisa e então começa, e **Buscar os sons** busca o mesmo sem tocar, para quem prefere deixar pronto antes.

### O piano roll {#the-piano-roll}

Clique em **Piano roll**, no topo do editor, para ver e moldar a melodia numa grelha de altura e tempo em vez de editar letras ABC. **Concluído** fecha-o.

A partitura aparece em camadas: **Vocal** (a melodia cantada, azul-celeste), **Instr.** (o instrumento, âmbar), **Harmonia** (verde) e **Acordes** (claros, atrás da melodia). **Camada**, no canto superior esquerdo, escolhe em que trabalha. Em **Todos** pode selecionar e editar tudo, e uma nova nota vai para a camada da última nota clicada. Em qualquer outra, só essa camada pode ser selecionada, as novas notas vão para ela e o resto fica esbatido. O olho ao lado de uma camada oculta-a, e o altifalante silencia-a. Escolher uma camada não muda nenhuma nota: **Mover para…** coloca as notas selecionadas noutra.

A faixa **Vocal** é uma única linha cantada: um render canta a sua melodia, por isso as notas empilhadas aí (uma harmonia escrita sobre a melodia) não são cantadas, e o piano roll avisa junto do tom e do andamento. Uma nota empilhada não recebe palavra própria, e as palavras seguintes ficam no lugar. Para harmonias, peça-as no estilo (por exemplo "vocal harmonies" ou "backing vocals").

A faixa **Harmony** (verde) guarda a harmonia que escreve, só nas palavras que escolher: até três notas empilhadas sobre a melodia. Ela fica na partitura, mas nunca é enviada ao YuE2: depois que o take é renderizada, a própria voz do take a canta, uma cópia da voz principal reafinada para cada nota escrita (veja [Harmonia vocal](#vocal-harmony)). Uma nota escrita só soa enquanto a voz principal canta, no ritmo e nas palavras dela. **Mover para Harmonia**, ao lado do aviso sobre notas empilhadas, mantém a melodia na faixa Vocal e move as notas empilhadas sobre ela para a faixa Harmony.

#### Editar notas {#editing-notes}

- **Adicionar uma nota:** Clique num lugar vazio da grelha. A nota soa de imediato e dura o mesmo que a última que alongou ou encurtou, ou então um passo da **Grelha**.
- **Selecionar notas:** Clique numa nota, ou mantenha <kbd>Shift</kbd> ou <kbd>Ctrl</kbd>/<kbd>Cmd</kbd> e clique em várias. Arraste um retângulo sobre um espaço vazio para selecionar uma passagem. <kbd>Ctrl</kbd>+<kbd>A</kbd> (<kbd>Cmd</kbd>+<kbd>A</kbd> no macOS) ou **Selecionar tudo** seleciona tudo na camada em que trabalha, ou toda a partitura em **Todos**. <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>A</kbd>, <kbd>Alt</kbd>+<kbd>A</kbd> ou **Do cursor ▶** seleciona do cursor de reprodução até ao fim.
- **Mover notas:** Arraste uma nota selecionada para os lados para mudar quando soa, ou para cima e para baixo para mudar a altura. Tudo o que está selecionado vai com ela, incluindo a letra. <kbd>Shift</kbd>+<kbd>↑</kbd>/<kbd>↓</kbd> move as notas selecionadas um meio-tom, e <kbd>Ctrl</kbd>+<kbd>↑</kbd>/<kbd>↓</kbd> (<kbd>Cmd</kbd> no macOS) uma oitava.
- **Mudar a duração:** Arraste a margem direita de uma nota. Com várias selecionadas, todas ficam mais longas ou mais curtas na mesma medida. A **Grelha** (nota de 1/32, 1/16, 1/8 ou 1/4) é o passo com que as notas se movem e se esticam.
- **Eliminar notas:** Clique com o botão direito ou faça duplo clique numa nota. Para eliminar várias, selecione-as e prima <kbd>Delete</kbd> ou <kbd>Backspace</kbd>. Se em **Todos** eliminar o fim de uma música, os acordes e os nomes de secção dos compassos que ficaram vazios também saem.
- **Copiar, cortar, colar e repetir:** Selecione algumas notas, que ficam brancas, e prima <kbd>Ctrl</kbd>+<kbd>C</kbd> (<kbd>Cmd</kbd>+<kbd>C</kbd>) ou **Copiar**. <kbd>Ctrl</kbd>+<kbd>X</kbd> corta-as. <kbd>Ctrl</kbd>+<kbd>V</kbd> ou **Colar** coloca-as a partir do compasso em que está o cursor de reprodução, por cima do que lá estiver, e <kbd>Ctrl</kbd>+<kbd>D</kbd> repete-as logo a seguir. A letra vai com elas, e em **Todos** os acordes também. Uma secção inteira mantém o nome onde a cola. Colada no fim da música, as suas palavras são também acrescentadas ao fim da letra.
- **Desfazer e refazer:** cada edição, movimento, redimensionamento, adição e eliminação de uma nota fica no histórico. Prima <kbd>Ctrl</kbd>+<kbd>Z</kbd> (<kbd>Cmd</kbd>+<kbd>Z</kbd>) para desfazer, e <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd> ou <kbd>Ctrl</kbd>+<kbd>Y</kbd> para refazer.
- **Ouvir teclas:** clique em uma tecla do teclado de piano à esquerda para ouvir a altura dela.
- **Maximizar:** clique em **Maximizar** na barra de cima para estender o piano roll por toda a largura da janela do navegador.

#### Linha do tempo, secções e acordes {#timeline-sections-and-chords}

No topo estão os números dos compassos com as secções, e por baixo os acordes. Clique ou arraste em qualquer das duas linhas para mover o cursor de reprodução.
- **Dar nome a uma secção:** Clique com o botão direito ou faça duplo clique na linha dos números de compasso, escreva o nome (`intro`, `verse`, `chorus` e assim por diante) e prima <kbd>Enter</kbd>.
- **Adicionar ou mudar um acorde:** Clique com o botão direito ou faça duplo clique na linha dos acordes e escreva o nome, por exemplo `Am7` ou `G/B`. <kbd>Enter</kbd> mantém-no, <kbd>Tab</kbd> passa ao acorde seguinte e <kbd>Escape</kbd> deixa-o como estava.
- **Mover um acorde:** Escolha **Acordes** como camada. Cada acorde é então selecionado, arrastado, copiado e eliminado inteiro.
- **Harmonizar compassos vazios (Preencher lacunas):** clique em **Preencher lacunas** na barra de ferramentas para preencher os compassos vazios do acompanhamento instrumental com notas geradas a partir da progressão de acordes.
- **Remover compassos vazios (Compactar lacunas):** clique em **Compactar lacunas** para remover os compassos vazios e silenciosos nas duas vozes, a deslocar para a esquerda as notas e acordes seguintes para eliminar buracos indesejados no arranjo.

#### Tocar uma melodia {#playing-a-tune-in}

- **Um piano no teclado do computador:** Prima **Teclado**. A fila do meio das letras toca as teclas brancas, a de cima as pretas, e <kbd>Z</kbd> e <kbd>X</kbd> descem e sobem uma oitava. As letras aparecem no piano à esquerda. Prima **Teclado** de novo para voltar a ter os atalhos.
- **Um teclado MIDI:** Ligue-o, prima **MIDI** e permita-o se o navegador perguntar. Toca e grava como as letras, com o pedal de sustain, e é encontrado sozinho da próxima vez. O botão aparece no Chrome, no Edge e no Firefox, no PC em que o Yeufonic funciona.
- **Gravar:** Prima o botão de gravação ao lado de **Tocar**. Depois de um compasso de cliques, o que toca é escrito a partir do cursor de reprodução, no passo mais próximo da **Grelha**. O botão diz para que camada vai: **● Gravar Vocal** para a melodia cantada, **● Gravar Instr.** para um instrumento. Toma o lugar do que essa camada tinha ali, e um só Desfazer retira-o.
- **O que o take faz com isso:** O canto segue a melodia em **Vocal**. O que está em **Instr.** é um guia: o YuE2 escolhe o instrumento e toca-o à sua maneira, e uma linha simples ouve-se com mais clareza do que muitas notas ao mesmo tempo. **Harmonia** é cantada pela própria voz do take, por isso só se ouve enquanto há canto.

#### Começar com a sua própria melodia {#starting-from-your-own-tune}

Abra o piano roll numa música ou num instrumental novos que ainda não tenham partitura, e desenhe ou grave uma melodia. Prima **Concluído** e depois **Renderizar esta partitura**: o take mantém a sua melodia, e uma música canta a sua letra com ela. Numa música, deixe um ou dois compassos antes do canto, porque o YuE2 costuma trautear ou saltar as primeiras palavras quando se canta desde o primeiro tempo.

#### Deixar o YuE2 escrever o resto {#letting-yue2-write-the-rest}

**Continuar** mantém tudo o que vem antes do compasso em que está o cursor de reprodução, nota por nota, e faz o YuE2 escrever o resto da partitura, até ao fim da sua letra ou da estrutura de um instrumental. Clique no topo para escolher o compasso. Prima de novo para ter outra versão, ou desfaça para voltar atrás. Ouve o resultado quando renderizar a partitura.

- **Para terminar uma melodia que começou:** escreva antes a letra toda, com as etiquetas de secção, para o YuE2 saber o que ainda falta.
- **Para alongar uma música pronta:** acrescente as novas secções à letra, elimine o final instrumental, se houver, e prima **Continuar**.
- **Ouça a parte nova:** as suas palavras nem sempre saem claras. Nesse caso, tente outra versão.

#### Letra e acompanhamento karaokê {#lyrics-and-karaoke-tracking}

Na parte de baixo do piano roll, uma faixa de letra própria alinha cada sílaba com a melodia vocal:
- **Controlo unificado Associar letra:** O botão dividido **Associar letra** escolhe automaticamente a melhor fonte para a partitura atual: **Ajustar à gravação** para uma versão cuja gravação já tem palavras detetadas, **Ajustar ao take** para um take renderizado a partir de um prompt, ou **Ajustar à melodia** quando não existe temporização de áudio. Clique na seta **▾** junto ao botão para escolher manualmente **Ajustar à gravação**, **Ajustar ao take** ou **Ajustar à melodia** em qualquer altura.
- **Alternar e restaurar:** Depois de aplicado, o botão fica destacado e mostra **Ajustado à gravação**, **Ajustado ao take** ou **Ajustado à melodia**. Clicar novamente (ou escolher **Restaurar original** no menu **▾**) repõe a letra como estava antes.
- **Ajustar à gravação:** Coloca cada palavra na nota em que é cantada na gravação usando os tempos ouvidos e a grelha de batidas (incluindo mudanças de compasso, compassos iniciais vazios e interlúdios longos). Palavras não ouvidas encaixam entre âncoras vizinhas e palavras não cantadas são omitidas sem deslocar o resto.
- **Ajustar ao take:** Coloca cada palavra na nota em que o take renderizado a canta realmente, usando as batidas do próprio take e âncoras por secção após interlúdios longos. Na primeira vez separa e ouve a voz, o que pode demorar alguns minutos; depois é rápido. Trechos improvisados ou saltados ficam em branco em vez de ficarem com palavras soltas aleatórias. Requer um take com áudio num idioma que o Whisper compreenda.
- **Ajustar à melodia:** Alinhamento melódico sensível às frases que distribui a letra sem tempos de áudio, respeitando pausas e dividindo palavras polissilábicas de forma limpa.
- **Coros e ecos entre parênteses:** Frases entre parênteses cantadas sobre notas vocais transcritas aparecem entre parênteses no piano roll para as poder ver e editar; linhas faladas sobre pausas são omitidas.
- **Editar sílabas:** Clique numa palavra da faixa (ou selecione uma nota cantada e prima <kbd>L</kbd>) e escreva. <kbd>Tab</kbd> passa à nota seguinte. Várias palavras, ou sílabas com hífenes (`Hel- lo world`), preenchem também as notas seguintes.
- **Destaque ao passar o rato:** passar o rato sobre um rótulo de letra destaca a nota correspondente na grelha, e passá-lo sobre uma nota vocal destaca o rótulo dela embaixo.
- **Bolinha de karaokê:** durante a reprodução, uma bolinha animada pula sobre cada nota enquanto é cantada, e a sílaba ativa e a nota da grelha acendem em tempo real.
- **As palavras como são cantadas:** Enquanto toca **Com o take**, a faixa mostra cada palavra quando é ouvida no take, com a que está a ser cantada iluminada. Da primeira vez, o take é ouvido, como em **Ajustar ao take**. Ao parar, voltam as palavras das notas.

#### Reprodução e acompanhamento harmónico {#playback-and-harmony-accompaniment}

Prima <kbd>Space</kbd> ou clique em **▶ Tocar** para começar a tocar do cursor. A linha de reprodução percorre a grelha, a atualizar o compasso, o tempo e o contador de tempo decorrido.

- **Clique audível (metrónomo):** a reprodução inclui por padrão um clique audível, com uma batida de woodblock acentuada no primeiro tempo de cada compasso e cliques mais suaves nos demais. Prima <kbd>C</kbd> ou <kbd>M</kbd> (ou clique em **Clique** na barra de transporte) para ligar ou desligar o metrónomo a qualquer momento.
- **Acompanhamento harmónico de acordes:** a reprodução sintetiza pads de acordes polifónicos quentes diretamente da progressão de acordes da partitura. Mesmo quando as faixas vocal ou instrumental estão em silêncio, o espaço harmónico continua musical e quente em vez de cair num silêncio morto. Prima <kbd>H</kbd> (ou clique em **Acordes** na barra de transporte) para ligar ou desligar o acompanhamento de acordes.
- **Navegar por compassos:** prima <kbd>Seta para a esquerda</kbd> e <kbd>Seta para a direita</kbd> para voltar e avançar compasso a compasso, ou <kbd>Home</kbd> para voltar direto ao começo.
- **Tocar com:** o menu ao lado de **Chords** toca áudio juntamente com o piano roll a partir do cursor. **Com o take** toca o próprio take; **Com a gravação** toca a gravação de onde saiu um cover ou instrumental, seguindo as batidas dessa gravação para que um andamento tocado à mão se mantenha a tempo. Útil para uma canção que não conhece.
- **Dividir E/D:** Junto ao menu **Reproduzir com**, alterna o estéreo dividido ao reproduzir **Com o take** ou **Com a gravação**. Quando ativado, as notas MIDI, o clique e os acordes do piano roll vão para o canal esquerdo e o áudio do take ou da gravação vai para o canal direito, facilitando verificar a sincronização de ouvido. Pode ser alternado em direto durante a reprodução.
- **Som do roll:** o menu no topo escolhe o instrumento com que o piano roll toca. Da primeira vez, os seus sons são obtidos (menos de 10 MB) e guardados.

#### Atalhos de teclado {#keyboard-shortcuts}

| Tecla | Ação |
|---|---|
| <kbd>Space</kbd> | Tocar / pausar |
| <kbd>Seta para a esquerda</kbd> | Voltar um compasso |
| <kbd>Seta para a direita</kbd> | Avançar um compasso |
| <kbd>Home</kbd> | Voltar ao começo (compasso 1) |
| <kbd>C</kbd> ou <kbd>M</kbd> | Ligar / desligar o clique audível (metrónomo) |
| <kbd>H</kbd> | Ligar / desligar o acompanhamento de acordes |
| <kbd>Delete</kbd> / <kbd>Backspace</kbd> | Eliminar as notas selecionadas |
| Clique direito | Eliminar a nota sob o ponteiro |
| <kbd>Shift</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | Subir ou descer um semitom as notas selecionadas |
| <kbd>Ctrl</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | Subir ou descer uma oitava as notas selecionadas |
| <kbd>Ctrl</kbd>+<kbd>C</kbd> / <kbd>Ctrl</kbd>+<kbd>X</kbd> / <kbd>Ctrl</kbd>+<kbd>V</kbd> | Copiar, cortar ou colar as notas selecionadas |
| <kbd>Ctrl</kbd>+<kbd>D</kbd> | Repetir as notas selecionadas logo a seguir |
| <kbd>Ctrl</kbd>+<kbd>Z</kbd> / <kbd>Cmd</kbd>+<kbd>Z</kbd> | Desfazer a última edição |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd> / <kbd>Ctrl</kbd>+<kbd>Y</kbd> | Refazer |
| <kbd>Ctrl</kbd>+<kbd>A</kbd> / <kbd>Cmd</kbd>+<kbd>A</kbd> | Selecionar tudo na camada |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>A</kbd> / <kbd>Alt</kbd>+<kbd>A</kbd> | Selecionar tudo na camada a partir do cursor de reprodução |
| <kbd>+</kbd> ou <kbd>=</kbd> | Aumentar a escala horizontal |
| <kbd>-</kbd> ou <kbd>_</kbd> | Diminuir a escala horizontal |
| <kbd>0</kbd> | Rolar até as notas (ajustar a vista) |
| <kbd>L</kbd> | Editar a letra da nota vocal selecionada |
| <kbd>Escape</kbd> | Limpar a seleção, ou fechar a janela da partitura |

### Harmonia {#harmony}

Por conta própria, o YuE2 tende a escrever um loop de quatro acordes e ficar nele. O controle **Harmonia** o afasta
dos acordes que acabou de usar, sem quebrar a estrutura da música.

| Nível | O que você recebe |
|---|---|
| Familiar | Os acordes do YuE2. Muitas vezes um único loop para a música toda |
| Variada | Evita repetir os mesmos acordes. Fica no tom |
| Colorida | Verso e refrão recebem progressões diferentes, com acordes mais ricos. Uma secção não pode começar como a anterior |
| Aventureira | Mantém a harmonia em movimento e pega acordes emprestados de fora do tom |
| Fora do tom | Ousada, e se afasta mais do tom |

**Escrever um plano novo** usa a posição atual do controle, então você pode jogar de novo com a mesma letra e acordes mais
ousados e comparar.

Isto foi medido em vez de suposto — uma única letra, dois estilos, três seeds cada:

| | Familiar | Variada | Colorida | Aventureira | Fora do tom |
|---|---|---|---|---|---|
| Acordes diferentes em uma música | 4.7 | 6.3 | 8.7 | 9.0 | 10.3 |
| Compassos com um acorde de fora do tom | 0% | 0% | 0% | 13% | 24% |
| Padrões de quatro compassos que não se repetem | 29% | 38% | 50% | 63% | 64% |

Cada plano, em cada nível, manteve as secções e acordes válidos. Pedir uma harmonia ousada no
texto do estilo em vez disso — “jazz harmony”, “borrowed chords” — não teve nenhum efeito mensurável.

### Variedade do plano {#plan-variety}

Em *Avançado*, **Variedade do plano** define com que liberdade o planeador escreve. Onde a Harmonia age sobre os
acordes, isto age sobre tudo: melodia, estrutura e duração.

- **Tranquila:** a mais estável. Poucos acordes, e uma melodia que não se afasta.
- **Normal:** o padrão.
- **Animada:** alguns acordes e voltas a mais.
- **Ousada:** uma harmonia mais rica, cerca de três vezes o vocabulário de acordes normal, enquanto a melodia continua
  reconhecivelmente do mesmo tipo.
- **Peculiar:** inquieta. Os acordes não param de mudar, e a melodia salta entre registos de uma
  secção para a outra. Para músicas estranhas e excêntricas.
- **Selvagem:** a mais inquieta de todas, e pode mudar de tom no meio.

### Uma música sem partitura {#a-song-with-no-score}

**Sem partitura**, a terceira opção de **Modo**, canta a letra sem plano nenhum: o YuE2 escreve a melodia e
os acordes enquanto canta, como o YuE original fazia, e a música é renderizada de imediato com **Cantar sem partitura**.
Muitas vezes soa bem diferente de uma música planeada.

O que orienta um plano não tem aqui sobre o que agir, então **Harmonia**, **Variedade do plano**, **Manter esta melodia** e **Seguir esta estrutura exatamente**
ficam esmaecidos enquanto ela está escolhida, e não há partitura para ler nem editar. O YuE2 decide
a duração, até o limite. Fixar tom e Fixar andamento só chegam a ele como palavras no estilo. Cantar de novo,
Variações, Tentar mais e a letra nova funcionam todos, cada um cantado de novo sem partitura. **Escrever um plano novo** dá ao take uma
partitura, e Modo volta a *completo*. É só para músicas a partir de um prompt: um cover é a partitura da gravação dele, e um
instrumental precisa de uma para manter a voz de fora. Os dois motores conseguem fazer isso.

---

## Renderizar {#rendering}

### Interpretação {#interpretation}

A partitura define as notas. A **interpretação** define como são tocadas.

| Interpretação | O que você ouve |
|---|---|
| Padrão | A leitura habitual do YuE2 |
| Precisa | mais controlada e polida |
| Solta | mais crua e espontânea |
| Assentada | livre para repetir uma figura e ficar num groove |
| Inquieta | mantém as partes em movimento, evita se repetir |
| Ampla | busca sons menos óbvios |

### Variações {#variations}

O botão de brilho de um cartão renderiza **a mesma partitura e a mesma seed** nas outras
interpretações. Como só a interpretação muda, o que você ouve entre elas é a
interpretação — não outra jogada de dados. Cada uma é um take próprio, intitulado
*Night drive · Loose* e guardado dentro do take de onde veio (veja **Takes dentro de um take**,
em A biblioteca). A janela tem o próprio limite de duração, que parte do do editor e só se aplica
a estes takes. Se o take tem valores da etapa musical definidos em Avançado → Amostragem, uma caixa mantém-nos em cada variação, por cima dos de cada interpretação; desmarcada, cada uma ouve-se só com a sua interpretação.

### Tentar mais {#try-more}

O botão de dado de um cartão renderiza **a mesma partitura e a mesma letra de novo como vários takes novos**, para
ouvir juntos. Variações só muda a interpretação e mantém a seed; isto muda a
jogada:

- **Seeds novas:** uma seed nova para cada um, todo o resto igual.
- **Intensidades do Planeador:** para um take com um LoRA de estilo que tem metade de planeador, a mesma seed com
  outras forças de Planeador (a dele é deixada de fora). O planeador muda a interpretação em si, não só
  a voz, então funciona como outra seed.

Os takes novos são intitulados *Night drive · try 1* ou *Night drive · planner 0.60* e guardados dentro
do take de onde vieram, cujo painel se abre para mostrá-los à medida que terminam. Para ouvi-los uns contra
os outros, clique em **Selecionar tudo** enquanto o painel está aberto e depois em **Comparar**. A janela tem o
próprio limite de duração, que parte do do take.

### A seed, e reproduzir um take {#seed-and-reproducing-a-take}

Cada take regista a seed e cada ajuste que lhe deu forma. O cartão os nomeia, clicar em um cartão
os mostra no painel do take, e abri-lo no editor carrega tudo de novo. **De novo** abre o
editor com exatamente isso, seed incluída, para reproduzir um take de que você gostou, e mudar um ajuste por vez em um de que você quase
gostou.

Nos menus do editor, passar o rato sobre uma interpretação mostra o que ela faz.

Marque **manter esta seed** para manter a mesma seed entre renders; desmarcada, cada render sorteia uma
nova. Depois de marcar ou desmarcar a opção, ela fica assim para todos os takes que abrir ou começar.

Um render usa o que o editor mostra: o estilo, o LoRA de estilo e as forças dele, o limite de duração, o modo,
a interpretação e a seed, mesmo ao renderizar de novo a própria partitura de um take.

### Mesma melodia, letra nova {#same-tune-new-words}

O planeador lê a letra inteira antes de escrever uma nota, então a mesma seed dá o mesmo plano só
com a mesma letra. Mude uma linha e o próximo plano é uma melodia nova: outra melodia, muitas vezes outro
tom e outro andamento, e a voz muda junto.

Para manter uma melodia de que você gosta:

1. Abra o take e mude a letra. **Manter esta melodia** aparece marcado sob a letra, e o botão principal vira **Cantar com a letra nova**.
2. Mude antes tudo o mais que quiser: o estilo, o LoRA e as intensidades, o limite de duração, a interpretação. Mantenha a semente marcada para a voz ficar o mais parecida possível.
3. Prima **Cantar com a letra nova**. A partitura do take é cantada com a letra nova, como um take novo ao lado do original, que fica como está.

Desmarque **Manter esta melodia** para escrever no lugar um plano novo, e uma melodia nova, para a letra.

Uma letra nova que mantém o número de sílabas das linhas antigas encaixa melhor na melodia. Quando não encaixa, **Manter esta melodia** se desmarca sozinho com uma linha a dizer porquê, e um plano novo é escrito para a letra. Marque de novo para cantar a melodia mesmo assim. A letra não encaixa quando há:

- **Mais secções, ou muito mais sílabas do que a melodia tem notas:** linhas longas numa melodia feita para curtas saem repetidas ou cortadas.
- **Muito menos sílabas:** linhas curtas numa melodia feita para longas deixam notas a mais, que quem canta preenche com palavras próprias.

### Harmonia vocal {#vocal-harmony}

O YuE2 canta uma só linha. **Harmonia vocal**, na página Partitura do editor de uma música ou cover terminados,
acrescenta vozes de harmonia às secções que escolher, cantadas pela própria voz do take:

1. Escolha vozes para uma secção: **Terceira acima**, **Terceira abaixo**, **Sexta abaixo**, **Quinta acima**, **Oitava abaixo** ou
   **Dobragem** (a mesma linha cantada outra vez, como uma voz dobrada: a própria voz principal, um pouco atrasada e a oscilar no tempo e na afinação como uma cópia em fita, para se ouvir como uma segunda voz em vez de se fundir com a principal). Até três por secção (ou quantas **Vozes de harmonia por secção** permitir nas Definições, de uma a seis); uma terceira acima e uma sexta abaixo nos refrões é
   um bom começo.
2. Cada voz escolhida tem um **Nível** em relação à voz principal e uma **Panorâmica**, o seu lugar da esquerda para a
   direita. Valem em cada secção em que a voz canta; um duplo clique num controlo repõe o valor inicial. Solte um
   enquanto uma audição toca e ela continua com a nova mistura.
3. **Voz principal**, acima das vozes, é a voz do próprio take no novo take. O seu **Nível** baixa-a (até −6 dB) ou
   sobe-a (até +3 dB), com as harmonias, para um take cuja voz fica demasiado à frente; a sua **Panorâmica** afasta-a
   do centro.
4. Uma secção com **Dobragem** tem uma **Abertura**: o quanto a voz principal e a dobragem se afastam ali. A 0 % a
   dobragem fica com a voz principal; ao subir, a principal vai para a esquerda e a dobragem para a direita, até
   totalmente à esquerda e à direita a 100 %, como em muitos discos dos anos sessenta. Abrem-se a partir de onde a
   **Panorâmica** da voz principal a coloca, por isso a dobragem não tem Panorâmica própria.
5. Num take com áudio, **Ouvir** toca uma secção com a harmonia como o novo take a terá (da primeira vez espera que
   a voz seja separada), ou sem harmonia quando nenhuma voz está escolhida para poder comparar com o original (ligar ou
   desligar vozes durante a audição alterna em direto na mesma posição). **Criar take com novas harmonias** cria o novo take, um take próprio no mesmo espaço, e este
   fica como está. **Renderizar esta partitura**, **Cantar com a letra nova** e **Escrever um plano novo** também levam as
   harmonias de secção escolhidas para o novo take (as escolhas por palavra são repostas para o novo tempo; use
   **Limpar tudo** para as deixar de fora). Tal como com **Renderizar esta partitura**, o editor fecha-se e o novo take fica escolhido na biblioteca enquanto é feito; edite-o para voltar a mudar as harmonias. Uma secção com harmonia fica marcada; o seu **Limpar** tira-lhe a harmonia, e **Limpar tudo**
   tira-a de todas as secções.

**Escolher as palavras.** Num take com áudio, uma voz pode cantar só algumas palavras de uma secção:

1. Clique no botão **Letra** de uma secção (antes de escolher vozes, para pré-selecionar que palavras quaisquer harmonias
   aplicadas vão cantar, ou depois de escolher vozes para ajustar cada voz separadamente). Da primeira vez, o take é ouvido (depois de separar a
   voz) para encontrar onde cada palavra é cantada, e o quadro indica-o enquanto espera.
2. A letra da secção aparece nas suas linhas, com uma fila para cada uma das vozes, na cor dessa voz. Uma palavra
   acesa é uma que a voz canta.
3. Clique numa palavra para a ligar ou desligar nessa voz, ou arraste ao longo de uma fila para fazer o mesmo a cada
   palavra por onde passar. **Todos** e **Nenhum** definem a fila inteira.
4. **Ouvir** toca a secção com as palavras escolhidas, e **Criar take com novas harmonias** faz o take com elas.

Até mudar uma fila, a voz dela canta a secção inteira, e uma fila sem palavra acesa deixa a voz em silêncio aí. Assim
uma voz pode levar um refrão inteiro enquanto outra entra só no fim dos versos. As palavras seguem o canto e não a
partitura, e aparecem sempre como a sua letra as escreve; se mudar a letra, são associadas de novo. Uma secção onde
nada é cantado mostra *Nada é cantado aqui* em vez das vozes, e uma sem letra não tem o botão **Letra**.

**Um take ainda por renderizar** recebe a harmonia ao ser renderizado, no mesmo take: uma nova canção ou versão, ou um
take com o plano escrito. Escolha as vozes antes de carregar no botão principal. Com uma partitura no editor (a de uma
versão, ou um plano escrito) escolhe por secção da partitura; com o plano ainda por escrever, por secção da letra, a
partir dos títulos dela ([verse], [chorus] e assim por diante), e uma harmonia em *Chorus 2* vai no segundo refrão que
o plano escrever. Se o plano não tiver essa secção, ou a harmonia não puder ser adicionada, o cartão do take diz. Sem
partitura, a harmonia fica na canção inteira.

**Notas escritas no piano roll.** Uma secção cuja [faixa Harmony](#the-piano-roll) tem notas mostra *Notas escritas no piano roll* em vez das vozes: ali as notas escritas são cantadas no lugar delas, com o nível e o pan de **Notas escritas**. Num take com áudio, escreva-as no piano roll, ouça uma secção com **Audição**, e **Criar take com novas harmonias** cria o novo take, que as mantém na partitura; se a partitura tiver outras alterações também, elas são cantadas quando for renderizada. Um take ainda por renderizar as canta ao renderizar, sem vozes para escolher.

**Quem canta.** Num take cantado com uma voz gravada, marcar **Cantar a harmonia com a própria voz do YuE2** faz o YuE2
cantar a harmonia, a partir do render anterior à voz gravada, para outro cantor atrás da voz principal. Não há mais nada
a escolher sobre a voz da harmonia: decorre da altura.

A harmonia parte da voz do take: num take cantado por uma voz gravada, o canto dessa voz, tal como está na mistura; em
qualquer outro, a voz separada da música. Uma cópia é reafinada nota a nota para a harmonia, com os intervalos na
tonalidade da música. Só as frases cantadas das secções escolhidas recebem harmonia, um pouco afastada da voz
principal para soar como um segundo cantor com a mesma voz. Uma harmonia segue o ritmo e a letra da voz principal: não
consegue cantar outra linha. Num take que terminou bem antes da partitura, as últimas secções podem não coincidir com
o áudio. Um take com harmonia abre com as escolhas com que foi feito, e outra harmonia feita a partir dele recomeça do
take sem harmonia. Onde a linha cantada não pode ser seguida (uma parte com várias vozes, ou um take áspero), a
harmonia fica de fora aí em vez de ser reafinada para uma nota errada, e o cartão do take diz onde. Com uma voz
gravada, uma harmonia só é tão limpa quanto o canto dessa voz: uma voz treinada com gravações claras dá uma harmonia
limpa, e qualquer aspereza passa para a harmonia, onde um nível mais baixo esconde quase tudo.

**Stems de harmonia.** Num take com uma harmonia feita aqui, a janela **Extrair stems** tem **harmonias**, assinalada:
cada voz de harmonia passa a ser um stem próprio (*harmony-third-above* e assim por diante, e *harmony-lane-1* para
uma linha da faixa Harmony), com a duração da canção inteira e em silêncio onde não canta, com o seu nível e pan,
seco: sem reverb, para os seus próprios efeitos. O stem de voz é então só a voz principal, separada do take antes da
harmonia, pelo que os stems juntos formam o take, prontos para uma DAW: no zip e na transferência para DAW.

### Acabamento de produção {#production-polish}

**Acabamento de produção** aplica o LoRA de decodificador Realaudio, de Mothersuperior. O YuE2 puro costuma soar abafado
nos médios; isto separa com mais limpeza instrumentos e vozes. Ligado por padrão.

### Duração {#length}

O limite de duração é um teto rígido, não uma meta. O YuE2 decide quando uma música termina, e ela costuma terminar
sozinha; o limite para a que não termina. Ele começa em 360 segundos, ou no que **Limite de duração de um take novo**
disser em Definições. Depois abre espaço para a música, para que uma música longa não seja cortada:

- Uma **música ou instrumental a partir de um prompt** tem o limite aumentado quando o plano é escrito, se o plano
  for mais longo: para a duração do plano com cerca de dez segundos de folga. Ele nunca é reduzido.
- Com uma **gravação** escolhida, para um cover ou um instrumental, o limite segue a partitura da gravação,
  arredondado para cima do mesmo jeito.
- Uma **partitura que escreve, cola ou edita** é medida da mesma forma ao ser renderizada, e o limite sobe para caber nela.

Um limite que você digita fica como você definiu, e a página Partitura então avisa quando um plano é mais longo.

Quando uma música não termina como deveria:

- **Um plano muito mais longo que o limite** (mais de um terço acima, e com mais de oito minutos) nem é tomado como música e é escrito de novo.
- **Uma renderização que continua além da partitura** até o limite tem os últimos segundos esmaecidos em vez de cortados, e o cartão dela diz que chegou ao limite.
- **Uma renderização que termina antes de começar a última secção da partitura** (mais rara ainda) é renderizada mais uma vez com uma semente nova antes de ser dada como pronta. Se essa também parar cedo, o cartão diz que ela parou antes da última secção: prima **Renderizar** de novo para outra tentativa.

---

## Fazer um cover de uma gravação {#covering-a-recording}

1. Solte um ficheiro de áudio, de até 2 GB. Ele é guardado uma vez e tem o hash calculado, então o mesmo ficheiro nunca é
   guardado duas vezes. Um ficheiro de vídeo (MP4, MOV, MKV, WebM e similares) também serve: só o som é mantido, como FLAC.
2. Clique em **Transcrever**. O SheetSage2 escreve a melodia e os acordes na caixa da partitura. Isso fica
   em cache por gravação, então fazer outro cover da mesma música pula essa etapa.
3. Corrija o que ele tiver ouvido errado.
4. Adicione uma letra, escolha um estilo, clique em **Criar cover**.

Para fazer cover de uma gravação que já tem, abra a lista de gravações e escreva parte do nome: a pesquisa encontra gravações e músicas dos corpus, e Enter escolhe a primeira.

**Andamento**, por baixo da gravação, é a velocidade do cover. Começa com o da gravação, e o que escrever vale só para o próximo
cover: **Voltar a … BPM** volta ao da gravação. Quando a partitura dura muito mais ou muito menos do que a gravação, o andamento foi
provavelmente mal lido, e **Usar … BPM** corrige-o de vez.

Um cover segue a melodia e os acordes do original enquanto o estilo decide todo o resto, que é
o que faz dele um cover e não uma cópia.

### Gravar uma melodia sua {#recording-a-tune-of-your-own}

> [!NOTE]
> O quanto uma melodia é bem detectada depende da gravação, e um plano construído em torno dela ainda pode falhar ou
> divagar: escreva um plano novo, ou grave a melodia de novo.

No modo **Cover**, **Gravar melodia** abre o gravador. Escolha o que você está a gravar em **Entrada**:

- **Voz:** cante ou cantarole em um microfone. **Autotune** pode ajustar a gravação a um tom e uma escala; o
  botão de uma gravação alterna entre a versão afinada e a original para você ouvir o que ele fez.
- **Instrumento:** toque a melodia em um instrumento, por exemplo uma guitarra ligada a uma interface de áudio.
  Toque **nota por nota**: a linha que você toca vira a melodia que é cantada, e acordes
  dedilhados não dão melodia para cantar. Escolha a interface em **Dispositivo**, e em **Canal** o lado
  em que seu instrumento está ligado (a entrada 1 de uma interface costuma ser **Esquerda**). Aumente **Ganho de entrada**
  para um instrumento fraco, a manter o medidor fora do CLIP. Não há autotune: um instrumento já
  está afinado. O Yeufonic lembra essas escolhas neste navegador.

O metrónomo, a contagem regressiva e o retorno pelos auscultadores funcionam igual para os dois. **Usar como cover** guardada a
gravação como gravação, marcada **MIC** ou **INST** na lista. Transcreva-a como qualquer gravação; uma
melodia gravada é transcrita só como melodia, porque acordes adivinhados a partir de uma melodia solta ficariam em
cada refrão de uma música feita com ela (uma gravação transcrita antes disso mantém os acordes até ser
transcrita de novo). De dez a trinta segundos de melodia são mais que suficientes.
**Extrair a letra** não é oferecido para uma gravação de instrumento, porque não há palavras para ouvir: use
**Escrever letra**.

**Você se ouve com atraso?** O navegador acrescenta um pequeno atraso entre o que você canta ou toca e o que
ouve nos auscultadores. Se sua interface de áudio tem monitoramento direto (sem latência), use-o
e desligue o **Retorno** do gravador, para se ouvir direto da interface, e uma vez
só. Use auscultadores com fios: o Bluetooth acrescenta o próprio atraso.

#### Expandir para uma música completa {#expand-to-full-song}

Uma melodia gravada costuma ter só alguns compassos. **Desenvolver em música completa** faz o YuE2 planear uma música inteira
com sua melodia dentro: o plano fica no tom, na fórmula de compasso e no andamento da sua melodia, cada refrão (ou cada verso,
se você escolher) contém sua melodia, e o resto da música é escrito em volta dela. Depois ela é renderizada
como um cover da sua gravação.

- **Tirar a melodia de:** uma gravação curta é usada inteira. Numa mais longa, a melodia é o refrão (ou o verso) dela, se a
  partitura marcar as secções. Pode escolher outra secção, ou a gravação inteira.
- **Cantada por:** um homem ou uma mulher. Sua melodia se move por oitavas inteiras até onde essa voz canta,
  porque a oitava em que a melodia está escrita decide quem a canta. Se o estilo não nomeia nenhum cantor,
  a voz é acrescentada a ele.
- **Acordes:** uma melodia sozinha costuma voltar do transcritor sem acordes. O Yeufonic então lhe dá
  acordes a partir das próprias notas, para que o planeador tenha uma harmonia a seguir. Acordes que você escrever na
  partitura da gravação são mantidos.
- **Sua melodia** é sempre a partitura da gravação, mesmo que o editor esteja a mostrar um take feito a partir
  dela.
- **Estrutura da música:** usada quando a caixa da letra está vazia. Com palavras na caixa, as secções delas são
  a estrutura, e precisam de um **[Chorus]** (ou um **[Verse]**) onde pôr sua melodia.
  A janela diz mais ou menos quanto a música duraria.
- **Letra:** um cantarolar pode ser planeado sem letra. Uma melodia tocada em um instrumento precisa de letra para
  ser cantada, então escreva-a primeiro: **Escrever letra** a rascunha para você.
  Se a caixa só tiver a letra da sua melodia, continua a escolher a estrutura, e **Escrever o resto** faz um rascunho para as outras
  secções, para ler e mudar.
- **Estilo e definições:** o estilo começa por ser o do editor, e um escolhido aqui vale só para esta música. Tudo o resto
  segue a página Cover, como um LoRA de estilo, uma voz gravada ou Avançado+.

### Ficheiros MIDI e covers {#midi-files-and-covers}

> [!NOTE]
> Os ficheiros MIDI servem para gerar takes diferentes, muitas vezes excêntricos, de melodias originais.

Além de ficheiros de áudio gravados, você pode soltar ou enviar ficheiros MIDI padrão (`.mid`, `.midi`) diretamente no modo **Cover**.

Quando um ficheiro MIDI é enviado:
- **Transcrição automática da partitura:** o Yeufonic analisa faixas e canais para identificar a melodia vocal principal, o acompanhamento e a progressão de acordes, os transcreve para notação ABC e os carrega direto no piano roll. Leads de sintetizador ou melodias vocais sequenciadas em registos mais graves são transpostos automaticamente para uma oitava natural de canto.
- **Letra embutida:** eventos de letra ou de texto embutidos na sequência MIDI são extraídos e alinhados às sílabas da melodia.
- **Onde caem os compassos:** um ficheiro MIDI não tem barras de compasso próprias, e alguns começam com a primeira palavra no tempo *antes* do tempo forte. O Yeufonic lê a bateria e o baixo para achar a barra de compasso real e, quando o ficheiro começa com essa anacruse, põe as primeiras palavras em um compasso curto próprio para que os acordes e as marcas de compasso caiam onde caem os da música. Um ficheiro sem um padrão claro de bateria e baixo fica como está.
- **Letra colada:** as palavras que você cola são encaixadas na melodia inteira de uma vez, uma sílaba por nota, e as notas que sobram ficam na sílaba anterior. As linhas terminam onde a melodia para e começam onde uma frase começa, então uma secção mais longa ou mais curta do que os títulos da letra não desloca mais o resto. Se as palavras forem mais longas do que a melodia comporta, as últimas linhas ficam de fora.
- **Audição completa com SoundFonts:** o player sintetiza o arranjo MIDI em áudio de alta fidelidade com o **FluidSynth** e SoundFonts General MIDI (`.sf2`). A saída é normalizada pelo pico para que gravações MIDI multipista fracas soem presentes e claras sem distorção.
- **Escolher SoundFonts:** em **Definições** você pode escolher seu banco SoundFont `.sf2` ativo preferido (como *Arachno SoundFont 1.0* ou *JNS-GM 2.0*). Ficheiros `.sf2` adicionais postos em `data/models/soundfonts/sf2/` são detectados automaticamente.
- **Retoques no piano roll:** abra o **Piano roll** para revisar ou mudar notas, escolher que faixa é a melodia vocal principal, harmonizar buracos do acompanhamento com **Preencher lacunas**, ou alinhar uma letra recém-colada com **Associar letra**.

### Fazer um cover de uma música de um corpus {#covering-a-song-from-a-corpus}

A análise de um corpus já fez o que um cover precisa: a partitura, as palavras ouvidas na música e
a voz separada. Então, abaixo das suas gravações, a lista oferece **Dos seus corpus**, recolhida por
corpus, com o tom e o andamento de cada música, e um filtro para um grande. Escolha uma música e ela vira de imediato uma
das suas gravações, com a partitura e a letra, e nada é executado de novo. As palavras são postas
sob as secções da partitura, como **Extrair a letra** as põe, a menos que você as tenha revisado no corpus,
caso em que chegam como você as deixou. Elas vão para a caixa da letra, a substituir palavras que vieram de
outra gravação; palavras que você digitou ou editou ali só são substituídas se você disser. A caixa Estilo recebe o
estilo com que a música foi aprendida no corpus, o mesmo do chip dela sob um LoRA treinado com ele.

O ficheiro é vinculado em vez de copiado quando o disco permite, então não ocupa mais espaço, e fica
se o corpus for eliminado. Algumas músicas estão marcadas *score: melody only* ou *score: first 4 min*: a
transcrição completa delas falhou durante a análise, o que basta para o treinamento. Clique em **Transcrever** para a
partitura completa com os acordes.

**Com um LoRA.** É aqui que as músicas de um corpus mais servem: uma música e um LoRA feitos da mesma
obra, ou de obras diferentes.
1. No modo **Cover**, abra a lista de gravações e escolha a música em **Dos seus corpus**. A
   partitura dela define a melodia e os acordes, e a letra está na caixa.
2. Escolha um **LoRA de estilo**. O LoRA do próprio corpus faz o cantor dele regravar a própria música, o mais perto do
   original. O LoRA de outro corpus a regrava naquele outro estilo e naquela outra voz.
3. Ajuste as forças como para qualquer cover: a gravação já define a melodia, então mantenha **Som**
   perto de **0.50**, e aumente para mais da voz e do som do LoRA.
4. A caixa Estilo já contém o estilo da própria música, e escolher um LoRA põe a palavra-gatilho dele
   na frente. Isso mantém o género e o clima da música; outro chip, ou as tags do filtro, a levam
   para outro lugar. O andamento e o tom vêm da partitura, diga o estilo o que disser.
5. Clique em **Criar cover**. **Variações** a renderiza depois nas outras interpretações, e
   **Cantar de novo** dá outra voz sobre a mesma partitura, como com qualquer take.

### Fazer uma versão de um take seu {#covering-one-of-your-own-takes}

Também pode fazer uma versão de um take: na janela **Guardar**, **Usar como gravação** transforma-o numa gravação, tal como toca, com partitura e letra, sem correr nada de novo. Aparece em **De takes** no seletor de gravações, para uma versão ou um instrumental, pronta de imediato. Cante-o noutro estilo, com um LoRA, uma voz gravada ou letra nova na mesma melodia. O take e a gravação partilham um ficheiro, por isso não ocupa espaço extra, e apagar um deixa o outro. Um take cantado sem partitura não tem uma para trazer: carregue primeiro em **Transcrever**.

O inverso também funciona: clique em **Adicionar à biblioteca** na barra Gravação de origem para adicionar qualquer gravação carregada à biblioteca como um take **Original** (filtrável com o chip de tipo **Original**), ou clique em **Masterizar original** no painel de um take Cover ou no cabeçalho do Rack de masterização para abrir a gravação original desse cover diretamente no Rack de masterização. As gravações FLAC são ligadas por hardlink sem espaço extra em disco (outros formatos são convertidos sem perdas para FLAC), apagar o take Original deixa a gravação de origem intacta, e o barramento **Vocal** do Rack de masterização reutiliza automaticamente quaisquer stems já separados na gravação de origem. Os takes Original mantêm as partituras transcritas e as letras, pelo que funcionam no Rack de masterização, Refinar, Stems, Jam, Playlists, Estúdio de artwork e exportações de Guardar.

### Bases de karaoke (experimental) {#karaoke-backing-tracks-experimental}

Pode criar uma base de karaoke de duas formas:

- **No modo Cover:** ative o botão **Base de karaoke** para renderizar um acompanhamento sem voz principal usando o adaptador instrumental, mantendo a letra completa e as notas vocais intactas no piano roll e no visualizador. Escolha quanto a linha vocal original orienta o acompanhamento com **Guia melódico de karaoke**:
  - **Realce de baixo e refrão:** acompanhamento ancorado no baixo com mais energia no refrão e sem ataques repetitivos da melodia principal.
  - **Baixo constante:** acompanhamento constante de baixo sem ataques da melodia principal.
  - **Apenas acordes:** acompanhamento guiado por acordes sem guia de melodia vocal.
  - **Constante:** acompanhamento uniforme e descontraído do início ao fim.
  - **Natural (melodia):** transfere toda a melodia vocal para um instrumento (os riffs instrumentais existentes permanecem intactos).
- **A partir de stems extraídos:** separe qualquer música ou cover concluído (consulte [Stems](#stems)) e clique em **Criar faixa karaoke** na respetiva linha de stems concluída. Isto promove o stem `instruments` a um take de karaoke independente, transportando a letra, a partitura ABC, a capa, a normalização de sonoridade, o mapa de tempos, a sincronização de letra em cache e a voz guia alinhada por amostra do take original.
- **Filtro:** takes de karaoke aparecem no filtro **Karaoke** da biblioteca (separados dos takes normais de **Música** e **Cover**), no espaço atual e em todos os espaços.
- **Sincronização de letra pela forma de onda (`Sync to audio`):** clique em **Sincronizar com o áudio** na barra de ferramentas do visualizador Karaoke, na barra de **Letra** da página **Editar** ou na caixa de diálogo **Guardar como Vídeo de karaoke** para alinhar forçadamente a sua letra diretamente à forma de onda vocal (utilizando o modelo multilingue **MMS-FA** da Meta com **uroman**, com suporte para mais de 1130 idiomas em GPU ou CPU). Em covers de karaoke generativos cuja intro ou ponte difere em duração da gravação de origem, o alinhamento cromático harmónico ao nível do compasso mantém tanto a letra sincronizada como a **Voz guia** presas à música. Enquanto a sincronização decorre, a pílula de progresso no cabeçalho mostra **A sincronizar letra** com o progresso em tempo real e um botão **Parar**; se o modelo de 1,2 GB foi ignorado durante a instalação, o Yeufonic pede confirmação antes de o transferir.
- **Visualização sincronizada e voz guia:** abra o visualizador em ecrã inteiro (`V`) e escolha a cena **Karaoke** para seguir a letra sincronizada sobre a base. Quando existe uma voz original (de um conjunto de stems promovido ou da gravação de origem de um cover, incluindo covers criados através de **Usar como gravação**), surge um botão **Voz guia** na barra superior direita para a reproduzir suavemente como referência; passe o cursor sobre o botão para abrir um fader vertical de mesa de mistura (33% por predefinição, duplo clique para repor).
- **Guardar como Vídeo de karaoke (MP4):** em qualquer take de karaoke, abra **Guardar** e escolha **Vídeo de karaoke** para exportar um MP4 com letra sincronizada gravada na imagem (usando tempos alinhados pela forma de onda quando sincronizado, com um atalho de um clique **Sincronizar com o áudio** caso ainda não esteja sincronizado), título da música e temporizador de contagem decrescente final opcionais, resolução 1080p ou 720p e o fundo à sua escolha (**Animação de fundo**, **Capa da faixa**, qualquer cena do **Visualizador** ou **Nenhum** para preto puro). Quando o Rack de masterização do take está ativo, o vídeo exportado utiliza o áudio masterizado.

### Extrair a letra {#extracting-the-lyrics}

**Extrair a letra**, ao lado de *Transcrever*, escreve o que a gravação canta: separa o vocal, escuta e coloca as linhas sob as secções da partitura. É feito quando você pede, não a cada transcrição, porque leva alguns minutos onde transcrever uma partitura leva segundos.

- **Onde corre.** O vocal é separado, e as palavras ouvidas, na GPU quando o motor tem Demucs e Whisper, e na CPU caso contrário (Definições, **Usar a GPU para stems e letras**). A barra diz em qual das duas etapas está. O Whisper na GPU e na CPU nem sempre escreve as mesmas palavras para o mesmo vocal, já que nenhum é exato: um vocal difícil, como backing vocals sobre uma voz principal, pode diferir em um quinto das palavras.
- **Fazer de novo.** O vocal separado é guardado, então extrair de novo a mesma gravação vai direto para a escuta, o que poupa a maior parte da espera.
- **A letra fica com a gravação.** Prima **Extrair a letra** de novo e ela volta direto para a caixa, e você é perguntado se quer extrair de novo, o que vale a pena depois de mudar o método em Definições. Escolher outra gravação traz a letra dela do mesmo jeito, e uma gravação sem letra apaga a da anterior. Palavras que você digitou ou editou ficam, a menos que você aceite substituí-las.
- **Uma gravação feita a partir de um take** já tem a letra exata, por isso **Extrair a letra** coloca-a na caixa. Depois
  pergunta se prefere que a gravação seja ouvida, o que pode dar erros: prima **Manter a letra exata** para ficar com ela.
- **Letras de estúdio online (LRCLIB) e sugestão de estilo.** Quando **Busca de letras de estúdio (LRCLIB)** está ativa nas Definições, o Yeufonic consulta a base de dados online LRCLIB por artista, título e duração, verifica as palavras com o Whisper e insere refrões cantados omitidos pelo LRCLIB quando o Whisper e a partitura vocal os confirmam. Para melhores resultados na pesquisa, nomeie o ficheiro de gravação como `Artista - Título da música` (por exemplo, `The Harbour Band - Glass Orchard.flac`) ou preencha as etiquetas de artista e título. Quando a música é encontrada no LRCLIB e existe um gerador de estilo disponível (Gemma local ou LLM externo), o Yeufonic pergunta se pretende executar **Escrever estilo** automaticamente com o artista e o título encontrados para preencher a caixa de estilo.

Espere um bom rascunho, não uma transcrição. Comparado com a letra real de duas músicas, o Whisper errou **1,5% das palavras** numa e **25%** na outra, onde voz principal e backing vocals se sobrepõem no último refrão. Ele ouve o vocal inteiro: antes pulava o que o detector de voz tomava por silêncio, o que em vocais cantados era quase a música toda. Leia o rascunho e corrija o que ele ouviu errado, principalmente onde as vozes se sobrepõem.

**Deixar um LLM externo ouvir.** Se um [LLM externo](#external-llm) é o seu provedor, Definições tem uma opção em *Letra de uma gravação*. Coloque em **LLM externo** e o vocal separado é enviado ao modelo para ouvir as palavras, enquanto o Whisper continua a calcular quando cada linha é cantada.

- Precisa de um modelo que aceite áudio, como o Gemini. Nas mesmas duas músicas o Gemini teve **1,5% e 23%**, então os dois estão perto; teste ambos numa música em que o Whisper sofre.
- Quando a resposta do modelo parece uma letra, as palavras dele são usadas, mesmo onde diferem bastante das do Whisper: um vocal enterrado na mixagem é onde o Whisper mais sofre, e o modelo não.
- Se o modelo recusa o áudio, se retrai (a cortar linhas, ou a mandá-lo para um site de letras, como um modelo pode fazer com uma música que reconhece) ou devolve quase nada, você recebe a versão do Whisper.
- A mensagem no fim diz quem ouviu as palavras.
- Para isso o vocal sai da sua máquina; o Whisper o mantém aqui.

**Numa música de corpus, as duas versões são guardadas.** Quando existem as duas, o painel de revisão da música mostra **Palavras de** com cada versão e o número de palavras, a do modelo externo em uso por padrão. Escolha a outra e as palavras dela vão para a caixa. Na primeira vez que uma versão é escolhida, a letra dela é rascunhada, o que marca as secções com o modelo externo; depois cada versão guarda as próprias palavras, edições e marcação **conferida**, então alternar entre elas é instantâneo e não chama o modelo. Nas linhas do próprio Whisper, qualquer palavra repetida mais de oito vezes seguidas, como um “la” sustentado que ele escreveu centenas de vezes, é cortada para oito.

**As linhas faladas ficam entre parênteses.** O Whisper transcreve a fala tão bem como o canto, por isso uma introdução falada ou conversa de um videoclipe pode acabar na letra de um cover. Uma linha ouvida sem nenhuma nota cantada por perto na partitura transcrita é posta entre parênteses, e as palavras entre parênteses não são ligadas a notas. Verifique-as: apague uma linha que foi falada, ou tire os parênteses a uma que foi cantada.

### Extrair o estilo {#extracting-the-style}

**Extrair o estilo**, ao lado de **Extrair a letra**, ouve a gravação e escreve o seu estilo na caixa Estilo: o tipo de música, quem canta, os instrumentos, o ambiente e o andamento. Serve para um cover e para um instrumental feito a partir de uma gravação.

- A escuta é feita no seu próprio PC. Da primeira vez, é transferido um modelo pequeno (25 MB).
- O que não é certo fica de fora, e pode haver erros, por isso leia e mude o que quiser. **Escrever estilo** pode transformá-lo numa descrição mais completa.
- É-lhe perguntado antes de substituir um estilo que tenha escrito.
- Para usar o estilo numa música nova, prima **Música** no topo do editor: fica na caixa.

---

## Instrumentais {#instrumentals}

O terceiro modo escreve uma peça sem voz. Em vez de letra, ele recebe uma **estrutura**:

| Estrutura | O que o YuE2 recebe | Quem decide |
|---|---|---|
| Deixar o YuE2 decidir | `[instrumental]` | o YuE2 escolhe as secções e a duração delas |
| Secções | `[intro] [verse] [chorus] …` | você escolhe as secções, o YuE2 a duração delas |
| Secções cronometradas | `[intro 0:00-0:15] …` | você escolhe as duas coisas |

Adicione secções com os chips **+**, reordene-as com as setas, e dê a cada uma uma duração no modo com tempos.
**Enviado ao YuE2:** mostra exatamente o que o modelo recebe. O plano escreve as secções que indica, por essa ordem e nenhuma outra; quanto dura cada uma é o YuE2 que decide, por isso os tempos são um guia, e uma estrutura muito longa pode terminar antes, onde o planeador chega ao máximo que consegue escrever num plano. O limite de duração é o teto firme.

Quando um instrumental já tem um plano, a estrutura lista as secções da partitura, para mover, copiar ou remover. **Escrever uma nova estrutura**, por baixo da lista, devolve a estrutura editável, a partir das secções da take: altere-a e **Escrever o plano da partitura** escreve um novo plano numa nova take; a que estava aberta fica como estava.

### Um instrumental a partir de uma gravação {#an-instrumental-from-a-recording}

**A partir de uma gravação (opcional)** no topo do editor pega uma das suas gravações, como um cover. A
transcrição dela é a partitura, então não há plano a escrever, e o render toca a melodia e os
acordes dela com o LoRA instrumental.

As secções também vêm da partitura: uma por secção da partitura, com os nomes que o LoRA conhece (um *interlúdio* vira ponte). Uma renderização pareia cada secção da estrutura com uma da partitura, por isso o montador sai do caminho delas.

**Reorganizar a música.** Cada mudança reescreve a partitura (a janela Partitura mostra):

- Arraste uma secção para outro lugar, ou mova com as setas.
- Acrescente uma **cópia** de uma secção logo depois dela.
- Tire uma secção com o **✕**.
- **Redefinir**, ao lado do título Estrutura, desfaz o rearranjo: aparece assim que uma secção é movida, copiada ou removida, e repõe as secções como o editor as abriu. Um rearranjo não é guardado sobre a gravação; vai para a versão ou instrumental feito a partir dela.
- Numa versão, a letra de uma secção acompanha-a quando é movida, copiada ou removida. Uma secção sem notas cantadas, como uma intro, não tem letra.

**Acompanhar.** Enquanto o take toca no editor, a secção em que ele está fica acesa, e clicar duas vezes numa secção pula para ela. Os tempos vêm dos compassos e do andamento da partitura, que a renderização segue de perto na primeira parte de um take e num take renderizado inteiro. Uma renderização que termina bem antes da partitura tocou menos música do que a partitura tem, então a lista pode sair de sincronia com o áudio ao longo da música; uma linha sob a lista diz isso, e quanto.

**A letra e a duração.** Um cover mostra a mesma lista sob a letra, e a letra é associada às secções em ordem, então mude-a como quiser: a lista diz o que ela precisa depois que você acrescenta, remove ou reorganiza secções. A lista também mostra o total contra o limite de duração, e oferece subir o limite quando uma música mais longa seria cortada. Prima **Criar instrumental** para renderizar.

Um instrumental escrito a partir de uma estrutura também tem partitura, e depois de planeado as secções dele são listadas do mesmo jeito. O
montador de estrutura é o pedido de um plano ainda não escrito, então dá lugar à lista. Reordene as secções e clique em
**Renderizar esta partitura**: as tags de secção do render seguem a partitura editada. Um take que já tem áudio é renderizado como um
take novo ao lado, mude o que mudar, então o original mantém o seu. **Escrever um plano novo** (sob a partitura) continua a pedir
uma melodia diferente a partir da estrutura com que o take foi escrito.

**Uma música com voz também funciona.** A partitura dela tem a melodia cantada na parte vocal, que sairia
cantada, então a melodia é dada a um instrumento: onde nenhum instrumento toca, as notas cantadas
passam para um, e a parte vocal fica só com os acordes. O editor avisa isso sob a gravação. Para uma música
costuma ser a melhor escolha: sem a voz, o transcritor tende a perder a
diferença entre verso e refrão, e ouve a música inteira como um único loop de acordes. O LoRA
a arranja como instrumental, então espere partes próprias, como guitarra a mais.

Escolha **Sem gravação: escrever um plano da partitura** na lista para voltar a escrever um plano.

### Quando um instrumental canta {#when-an-instrumental-sings}

De vez em quando o modelo põe uma voz em um instrumental. É uma falha do modelo, não um ajuste
que você errou. Antes de renderizar, se o plano põe notas na voz vocal, um diálogo oferece um plano
novo, uma seed nova, ou renderizar mesmo assim. Um take pronto não é verificado: ouça-o.

### Um instrumental a partir da partitura de uma música {#an-instrumental-from-a-song-s-score}

**Fazer um instrumental**, sob a partitura de uma música ou de um cover na página Partitura do editor (ao lado de **Renderizar esta partitura**
em uma música), faz da
mesma partitura um instrumental, em um take novo: o original fica como estava. A melodia cantada passa
para um instrumento, só as tags de secção da partitura são enviadas ao modelo em vez da letra, o
LoRA instrumental é usado, e o estilo perde as tags que descrevem uma voz (“soft male vocal”).
É o jeito de conseguir “esta melodia, sem voz”. Esvaziar à mão a parte Vocal da partitura de uma música não
basta: o render de uma música continua a cantar as palavras que recebe.

---

## Jam {#jam}

O Jam serve para experimentar outros takes de uma música que já tem, sem parar a música: mude o som, o clima, o
andamento ou a voz, faça uma passagem curta, ouça e faça outra.

![Jam: a semente e três passagens no Roll History, a segunda a base sobre a qual se faz a seguinte](../guide-images/pt-PT/jam.webp)

**Abrir.** Clique em **Jam** no painel do take, ou carregue em **J** com um take escolhido ou a tocar. Esse take é o
**Seed**: fica no topo do **histórico de Rolls** e começa a tocar. Abrir o Jam outra vez no mesmo take retoma onde
parou. **Novo Jam** volta ao som do Seed e elimina as passagens.

**Os controlos.**

- **Som e elementos** são as palavras que descrevem o som: géneros, instrumentos, produção e ritmo. Clique numa
  etiqueta para a adicionar ou remover, ou escreva a sua na pesquisa. Arraste as quatro barras de um elemento para
  dizer quanto conta, de subtil a principal. **Escolher um estilo…** vai buscar os elementos a um estilo
  guardado no editor ou a um integrado. O seletor de **LoRA de estilo** é o do editor, com as intensidades de som e de
  partitura, e uma LoRA treinada num corpus mostra as músicas que aprendeu: clique numa para usar o som dela. Nenhum dos dois muda o andamento: a passagem mantém o do Seed. Os instrumentos estão em grupos como Synths, Cordas e Metais: clique num para o abrir.
- **Clima** é o painel de Escuro a Brilhante e de Calmo a Energético. Quanto mais longe do centro estiver o ponto, mais
  palavras de clima, dinâmica e interpretação junta ao estilo, mais coisas a evitar acrescenta e mais firme o modelo se
  mantém nelas.
- **Andamento**, em batidas por minuto, de 40 a 240. Um Jam começa no andamento do Seed.
- **Voz**: Instrumental, Feminino, Masculino ou uma das suas vozes gravadas, com até três palavras de timbre mais um menu pendente **Personalizado** de timbre vocal (48 timbres, por predefinição **Nenhum** e memorizado, colocado no início do estilo enviado), e um botão **Letra** mesmo ao lado. A voz do próprio Seed canta na oitava do Seed. Com a outra voz, a melodia cantada move-se oitavas inteiras se estiver fora da extensão dessa voz (acordes, acompanhamento e letra ficam no lugar, e as indicações `[male]`/`[female]` na letra continuam no comando). Clicar em **Letra** abre o popup completo do editor de letras (com etiquetas de secção, contagem de palavras e **Repor para o Seed**) para ajustar manualmente as palavras para o próximo Roll sem sair do Jam nem alterar o Seed na sua biblioteca. Pequenas alterações de versos ou palavras que respeitem a cadência existente mantêm a melodia no **Roll**, enquanto reescritas completas podem originar vozes confusas num **Roll** bloqueado e exigir **Plan & Roll** (que escreve uma variante melódica mais livre do Seed; ou comece antes um novo take no editor principal). Cada passagem guarda a própria letra: clicar ou reproduzir um cartão no Histórico de Rolls restaura a letra dessa passagem, e **Música completa** utiliza a letra da passagem que promove. Também pode clicar em **Letra** num Seed instrumental para escrever palavras, escolher uma voz e lançar uma passagem cantada. Quando uma voz gravada é escolhida, **Ajustes da voz** logo abaixo de *Tone:* abre todas as treze definições da voz (incluindo **Gate final**, **Deteção** e **Tom mínimo**) para o Jam, com **Restaurar padrões** na mesma linha de cabeçalho.
- **Sensação** (recolhível) afina o que o painel deixa solto. **Tom** leva a melodia e os acordes para outro tom; **Começar em** faz uma passagem curta tocar a partir de uma secção, como o refrão, em vez do início; **Interpretação** e **Fidelidade ao estilo** substituem a escolha do painel sobre a soltura da execução e o quanto o estilo é seguido; **Acabamento** vem por predefinição em *Polido (32 passos)* (com *Rascunho (24 passos)* opcional para esboços mais rápidos); **Acordes** define o quão ousados são os acordes de um plano novo, para o Plan & Roll. **Mesmo seed** (ligado por predefinição) faz a próxima passagem com o seed da base, para que só mude o que alterou. **Restaurar padrões** volta o cartão inteiro ao início. Também pode arrastar os divisores verticais entre os três painéis do Jam para os alargar ou estreitar (clique duplo para repor).

Por baixo dos controlos, **Estilo enviado** mostra o estilo que um Roll vai enviar e o que evita.

**Fazer Roll.** **Roll** cria a passagem seguinte. Mantém a melodia e os acordes da passagem de que parte e
renderiza-os com as suas definições: a mesma música com outro som. Uma passagem é um excerto curto; a duração está em
**Duração de uma passagem do Jam** nas Definições, em Áudio, takes e stems. A passagem que está a tocar repete-se
enquanto a seguinte é feita, e a nova entra com fade quando fica pronta. O número no **Roll** diz quantas coisas
mudou. Toca a melodia que ouve no Seed: uma alteração à partitura do Seed que não tenha renderizado fica de fora.

**Plan & Roll** escreve primeiro um plano novo a partir da letra do Seed: acordes, groove e estrutura novos. Use-o
quando a mudança vai além do som, como outro género ou outra sensação. Demora mais do que o **Roll** e pode mudar
bastante a música. O **Roll** seguinte volta a manter a melodia e os acordes.

**Partir de uma passagem.** Clique num cartão do histórico de Rolls, ou toque-o, para o tornar a **Base**; uma passagem nova torna-se a base quando entra com o fade. As definições dele voltam
aos controlos, e o próximo Roll parte dele. O cartão mostra **Base**, e o leitor e o rodapé da janela dizem de que
passagem está a partir. Cada passagem nova diz de qual veio e mostra o que mudou. **Espaço** toca ou pausa a base. A estrela de uma passagem marca-a como favorita, para a encontrar facilmente entre muitas; é uma marca do próprio Jam, não a estrela da biblioteca. **Sincronizar** no cabeçalho do **Histórico de Rolls** descodifica o Seed e cada passagem concluída em memória para que clicar em **Tocar** em qualquer cartão — ou usar **Anterior / Seguinte** no leitor (**Shift+Esquerda / Shift+Direita**) — alterne instantaneamente no exato mesmo ponto da reprodução, como em **Comparar**. Também pode combinar **Sincronizar** com o loop **A–B** do leitor para comparar uma secção específica (como verso ou refrão) entre passagens.

**Ficar com uma.** As passagens ficam fora dos seus espaços. **Música completa** numa passagem renderiza a música
inteira com as definições dessa passagem, como um novo take no espaço de onde o Jam foi aberto; antes pergunta, com o nome do novo take pronto a mudar. O
interruptor **Loop rápido** / **Música completa** no topo faz o **Roll** renderizar músicas inteiras em vez de
passagens. **Eliminar** remove uma
passagem de vez. As passagens ficam até as eliminar, mesmo com o Jam fechado: Definições → Armazenamento lista-as como
**Passagens do Jam** e pode limpá-las todas.

**Da passagem à música completa.** **Música completa** começa como a passagem e continua a partir daí, pelo que o início é o que ouviu. O som continua a ser moldado tendo em conta a música toda, por isso a mistura pode mudar um pouco, e tudo o que vem depois da passagem é novo: um efeito ou instrumento de que gostou pode não continuar. Uma passagem que usou **Começar em** é diferente: a sua música completa começa no início da partitura e é tocada de novo. Passagens mais longas (como 60s ou 90s) deixam-no ouvir mais da música antes de escolher.

**Reprodução e predefinições.** O Jam partilha o leitor fixo na parte inferior do ecrã — abrir ou fechar o Jam nunca interrompe o que está a tocar. **Mesmo seed** vem ativo por predefinição. Clicar na ligação do título que pulsa no canto inferior esquerdo leva-o sempre diretamente ao take em reprodução ou reabre a página do Jam onde o passe foi criado.

**Seeds novos, Sync e letra nova.** O dado ao lado de **Roll** faz um Roll com um seed novo, mantendo todas as definições: a passagem mostra **Novo seed**, e a dica de cada cartão indica o seu seed. **Sync** está ligado por predefinição assim que há duas faixas para alternar; se o desligar, fica desligado. **Escrever letra** na janela **Letra** escreve uma letra totalmente nova, como no editor. O **Roll** encaixa a letra nova na melodia que mantém, e ela pode não caber: se sair truncada, use-a com **Plan & Roll**, que escreve uma melodia para ela. A janela avisa.

**Uma passagem no editor.** **Editor** numa passagem abre o editor nela, com todas as definições com que foi feita, a sua partitura e o limite de duração das Definições, para mudar o que quiser antes de fazer um take com ela. O botão principal é **Renderizar esta partitura**, que mantém a melodia e os acordes da passagem como a **Música completa**; **Escrever um plano novo** na página Partitura escreve outra música. O que fizer lá é um novo take no espaço do Jam; a passagem fica como está no histórico, e fechar o editor, com ou sem take, volta ao Jam como o deixou. No Jam de um cover, as passagens não têm **Editor**: são músicas sobre a melodia dele, não covers.

**Teclas:** **Espaço** toca ou pausa, **Esquerda / Direita** avança ou recua 5 segundos, **Shift+Esquerda / Shift+Direita** percorre os passes no histórico, **Cima / Baixo** ajusta o volume, **M** abre ou fecha o rack de masterização, **F** alterna ecrã inteiro, **V** abre ou fecha o visualizador, **L** abre os registos, **?** mostra os atalhos e **Esc** fecha primeiro qualquer janela em primeiro plano e depois o Jam. Com **Sync** ativo, **0** vai diretamente para o Seed e **1–9** para o Pass #1–#9. O botão **Lyrics** na linha **Vocals** abre o editor de letra para o próximo pass (pequenas edições mantendo a métrica preservam a melodia com **Roll**; reescritas completas podem gerar vozes distorcidas num **Roll** bloqueado e exigir **Plan & Roll**, produzindo uma variação melódica mais ampla do Seed). Com mais de nove passagens, **Shift+0** a **Shift+9** vão para as passagens #10 a #19.

---

## Vozes {#voices}

Os chips **Vocal** definem o sexo e o caráter do cantor a escrever no estilo, para a música inteira.

Para um dueto, ou um cantor nos versos e outro no refrão, ponha indicações de voz na letra e marque
**As vozes seguem as indicações**: veja [A letra](#the-words) em “Escrever uma música a partir de um prompt”. Também funciona para a letra
de um cover.

## Corpus e treinar um LoRA {#corpora-and-training-a-lora}

Um **corpus** é uma pasta de músicas, preparada como conjunto de treinamento para um LoRA de estilo: geralmente um
artista, um género ou alguns artistas parecidos.
Abra **Corpus** pelo menu. Vem ligado por padrão; `TRAINING_ENABLED=0` para a aplicação, ou um
motor construído com `WITH_TRAINER=0`, o remove.

**Sem treino.** Com o motor yue2.cpp, ou com o treino desligado, **Corpus** lista em vez disso os LoRAs de estilo instalados: importe um partilhado, veja os estilos que cada um aprendeu (**Usar numa música nova**, **Guardar como estilo**), transfira um para partilhar ou apague-o.

**Os LoRAs na página.** Todos os LoRAs de estilo instalados aparecem, em duas secções: os seus (treinados aqui, ou trazidos com **Importar LoRA**) e os de terceiros (instalados com o Starter Pack, ou colocados à mão na pasta de LoRAs). Com treino, os seus ficam ao lado dos corpus, e um treinado aqui abre pelo seu corpus. A página de um LoRA lista os estilos aprendidos, com **Transferir LoRA** e **Apagar LoRA**.

**O que o treino precisa.** É a coisa mais exigente que a aplicação faz:

- **O modelo de qualidade total (BF16)**, o recomendado, precisa de pelo menos uns 12,5 GB de memória de GPU (num corte de 3½ minutos; um corte mais longo precisa de mais), quase toda enquanto prepara as músicas. Então uma placa de 16 GB é o mínimo prático, com 32 GB de RAM: o ComfyUI carrega os pesos completos do YuE2 e os caches do conjunto de dados na memória do sistema (no WSL2, ponha `memory=32GB` em `.wslconfig`).
- **O modelo de pouca memória (INT8)** deixa uma placa de 8 GB treinar.
- **Uma placa que não consegue treinar** ainda pode usar LoRAs treinados em outro lugar (**Instalar um LoRA**).
- A janela Treinar avisa quando há menos memória de GPU ou do sistema disponível, então feche antes tudo o mais que use a GPU.

**Os passos:**

1. **Novo corpus.** Dê um nome e uma **palavra-gatilho**, diga se a voz é masculina ou feminina (**nenhuma** para músicas sem vocal: veja abaixo), descreva o som que todas as músicas compartilham e abra a pasta que as contém. Confirme que você tem o direito de treinar com elas e prima **Ler a pasta**. A pasta é só lida.

   **Um corpus sem vocal.** Escolha **nenhuma** em **Voz** quando as músicas são instrumentais, como música eletrônica e de pista:

   - A aplicação não separa vocal nem escuta palavras, então nada inventa palavras sobre os sintetizadores.
   - A letra de cada música são as tags de secção encontradas na partitura (ou `[instrumental]` quando não tem), a legenda deixa de fora a parte do vocal, e não há revisão de letra: a caixa **Secções** pode ser editada, e uma edição é mantida.
   - O som de cada música é descrito pelo modelo local quando ele está instalado, já que o externo teria só um título.
   - Um LoRA treinado assim pode escrever notas na parte Vocal de um plano, o que faz uma renderização cantar ou cantarolar; o aviso “pode cantar” de um plano mostra isso.
   - Mudar a Voz de um corpus já analisado muda a letra dele de acordo.
2. **Escolher as músicas.** Desmarque as que quer deixar de fora.
   - Quando uma música é preparada, o app guarda uma cópia própria da gravação completa no armazenamento interno de corpus, então um corpus continua inteiro mesmo que a pasta de origem seja esvaziada ou movida depois.
   - Uma gravação de mais de 25 minutos fica de fora, já que muito provavelmente é um álbum ou show inteiro num ficheiro. Se houver uma folha `.cue` ao lado, **Dividir em faixas** a corta nas músicas, que tomam o lugar dela no corpus. As faixas vão para a pasta da aplicação; a sua não muda.
   - Músicas mais longas que o limite de GPU do treinador, como faixas de 15 minutos, são cortadas e esmaecidas com segurança num limite de secção musical ao exportar.
3. **Analisar.** O vocal de cada música é separado, a tonalidade, o andamento e as secções são encontrados, e a letra é rascunhada, marcada por secção.
   - Com um LLM externo definido em Definições, as secções são marcadas pelas palavras ouvidas: os refrões porque as palavras deles voltam, as secções novas pelas pausas. Só as linhas e os tempos são enviados, e as palavras e a ordem nunca mudam. Sem ele, ou se a resposta não contém todas as linhas, as tags vêm da análise musical.
   - **Esboçar de novo**, ao lado de Guardar na revisão de uma música, marca as secções de novo do mesmo jeito sem ouvir a música outra vez, para uma música rascunhada antes, e substitui o que está na caixa.
   - Uma linha sob os botões diz o que está a correr, e a análise ativa aparece no cartão de tarefas e na fila da ecrã principal. **Parar** termina. Os passos concluídos ficam guardados, então **Analisar** continua de onde parou.
   - **Analisar de novo.** Quando todas as músicas estão analisadas, o botão mostra **Analisado ✓**. Clicar pergunta se você quer reanalisar as sugestões de estilo de todas as músicas com os prompts e as definições de LLM mais recentes (útil depois de renomear um corpus ou trocar de provedor). Shift-clique em **Analisado ✓** oferece uma reanálise completa do zero (separação de stems, tonalidade, andamento, transcrição e estilos de novo). Cada música também pode ser reestilizada com **Analisar de novo** na revisão dela.
4. **Revisar.** Abra uma música para conferir a letra e marcar **conferida**, e para descrever o som onde ele difere do resto. A legenda de estilo mostra o que o treinador vai ler.
   - **A sugestão de estilo** é o estilo que a análise ouviu na canção: género, época, instrumentos e ambiente. Por baixo, **Usar numa nova canção** abre + Música com esse estilo na caixa Estilo, e **Guardar como estilo** guarda-o na lista de estilos (em Estilos guardados) com o nome que lhe der, para qualquer canção ou versão. Assim, um corpus de uma só canção é uma forma de obter o estilo de uma faixa de que gosta.
5. **Exportar o conjunto de treino.** Escreve o áudio, a letra e a legenda de cada música. Uma linha sob os botões mostra até onde chegou.
   - O treinador pega só uma parte de cada música, que o app calcula pela memória livre da sua placa gráfica (uns 5½ minutos numa placa de 16 GB; a janela de registos diz o que escolheu).
   - Uma música mais longa é cortada no fim da última secção dentro disso, esmaecida, e mantém só as palavras ainda cantadas. A linha dela diz “primeiros 3:12 treinados”.
   - Se o treino ficar sem memória, defina a variável de ambiente `TRAIN_MAX_MINUTES` com um número menor, como 3.5: veja o README.
6. **Treinar um LoRA.** Demora bastante, e a GPU fica indisponível para a aplicação até terminar.
   - O progresso aparece sob os botões e na ecrã principal, onde você pode pará-lo, e o selo do corpus no alto da página pulsa enquanto treina.
   - Treinar de novo guarda o LoRA da última execução com um nome datado, em **Execuções anteriores**, ou o elimina, como você escolher.

### Uma execução que termina antes da hora {#a-run-that-ends-early}

Uma execução pode terminar antes do último passo: **Parar**, uma falha ou a GPU sem memória. A linha sob os botões diz então quando e por quê, e depois de qual passo. A maior parte do trabalho normalmente continua lá: no caminho, o treinador guarda um checkpoint a cada 50 passos, e guarda uma cópia do melhor até agora pela perda do planeador.

- **Concluir com o que ele guardou** faz, a partir desses ficheiros, o que uma execução completa faz: a melhor cópia, ou senão o último checkpoint, vira o LoRA com o nome do corpus, com a palavra-gatilho, e os checkpoints se recolhem sob ele na lista de LoRAs de estilo. Leva segundos e nenhum tempo de GPU.
- Os últimos passos de uma execução são os que menos mudam o LoRA, então um concluído assim costuma ficar perto de uma execução completa; **Checkpoints** renderiza uma música uma vez em cada passo se você quiser comparar de ouvido.
- Para treinar a execução inteira de novo, prima **Treinar um LoRA**.

### Executar tudo {#run-all}

**Executar tudo**, ao lado dos três, faz Analisar, Exportar e Treinar um depois do outro, para um corpus que você prefere não esperar: um grande leva horas para analisar. Ele pergunta primeiro o que fazer com um LoRA anterior, e depois continua com a página fechada.

- Ele analisa só o que ainda precisa. Uma música cuja análise falha fica de fora do conjunto de treino e é nomeada sob os botões, e letras que ninguém conferiu são usadas como foram rascunhadas.
- Ele espera qualquer coisa que já esteja a usar o motor antes de treinar.
- **Parar** o termina onde está, guardando o que está pronto; parado durante a exportação, ele termina primeiro o conjunto de treino.
- Reiniciar a aplicação o termina, e **Executar tudo** de novo continua.

### Quando a memória da GPU acaba {#running-out-of-gpu-memory}

Um trabalho que fica sem memória de GPU diz isso, com o que tentar: feche outros programas que usem a GPU,
reduza o limite de duração, ou, para treinar, deixe de fora as músicas mais longas. Se o motor falhar e
reiniciar, o trabalho que estava a rodar se perde, e isso também é dito.

### O LoRA treinado {#the-trained-lora}

Quando o treino termina, o LoRA aparece na lista **LoRA de estilo** com a palavra-gatilho.

- **As músicas dele.** Escolhê-lo mostra um chip para cada música de que ele aprendeu, sob a caixa Estilo, e clicar num deles põe o estilo daquela música na caixa. Passando de uma dúzia de músicas, uma caixa de filtro e uma fileira das tags que se repetem no corpus (gêneros, climas e instrumentos) as restringem; clique em duas tags para achar músicas com as duas. A lista mostra a primeira dúzia até **Mostrar tudo**.
- **Intensidades iniciais:** veja **Equilibrar Planeador e Som** abaixo.
- **Partilhar:** prima **Transferir LoRA** na página do corpus, ou **Transferir** sob o seletor; veja **Partilhar um LoRA** abaixo.
- **Um LoRA de outra pessoa:** prima **Importar LoRA** ao lado de **Novo corpus** e escolha o zip dela.
- **Um LoRA treinado em outro lugar com o conjunto exportado:** prima **Instalar um LoRA** e escolha o ficheiro. Ele é adicionado à lista de LoRAs de estilo com a palavra-gatilho deste corpus.

**Eliminar um corpus** remove as cópias das músicas que a aplicação fez, as vozes separadas, as letras e
as partituras. A pasta que você indicou, e qualquer LoRA feito com ele, não são tocados.

---

## Direitos autorais e consentimento {#copyright-and-consent}

Com o que você treina, e o que faz com o resultado, é responsabilidade sua pela lei do lugar onde
você mora. A aplicação pede que você declare isso e não verifica: criar um corpus exige que você confirme
que tem o direito de treinar com essas gravações.

Vale saber duas coisas:

- Os pesos do YuE2 estão sob **CC BY-NC 4.0** — uso não comercial, seja o que for que você treine a partir deles.
- Treinar em particular com um corpus e publicar o LoRA ou o que ele produz são atos diferentes. O segundo
  é o que costuma precisar de permissão: de quem tem os direitos das gravações, e para
  uma voz reconhecível, do cantor.

LoRAs que você não treinou têm as próprias licenças: leia-as na página de onde cada um vem
(veja **Onde encontrar LoRAs de estilo** em LoRAs de estilo).

## LoRAs de estilo {#style-loras}

Um LoRA é um ficheiro pequeno que inclina o modelo para um som. Ponha um em `models/loras/` e clique em
**Ler de novo** sob o seletor, ou use **Instalar**, e ele aparece na lista **LoRA de estilo**.

Um LoRA de estilo pode ter duas metades, e o seletor mostra quais um ficheiro tem:

- **Planeador** molda o que é tocado — o plano de partitura (forma, harmonia, fraseado), e depois a música
  que o render escreve a partir dessa partitura. Age nas duas etapas.
- **Som** molda o áudio — timbre e produção.

Uma força que o ficheiro não pode usar fica esmaecida, e um ficheiro que este motor não consegue carregar de jeito nenhum é sinalizado
como tal em vez de falhar em silêncio dentro de um render.

### Onde encontrar LoRAs de estilo {#where-to-find-style-loras}

O mais rápido é na instalação: marque **LoRAs de estilo** na página de componentes do instalador (ou, com Docker, rode
`sh scripts/fetch-models.sh --loras`; no Linux, escolha os LoRAs de estilo em `yeufonic setup` ou execute `yeufonic setup --loras`). Isso transfere 41 LoRAs de estilo dos autores deles, 4,2 GB no total, cada um com uma
descrição que dá a palavra-gatilho e as forças sugeridas: os conjuntos abaixo, dois do atomtanstudio (dream pop
e hip-hop old school), e dezesseis sliders de conceito do ntc-ai, que só moldam a partitura (Som não faz nada,
e eles não precisam de palavra-gatilho). Eles estão reunidos, sem alterações, em
[pshields/yue2-style-loras](https://huggingface.co/pshields/yue2-style-loras), cujo README dá crédito a cada autor
e aponta para a página de origem. Um LoRA que já esteja na sua pasta com o mesmo nome fica como está.

Há mais no Hugging Face. Estes são os conjuntos reunidos lá, cada um na página do autor:

- [Militant reggae](https://huggingface.co/becausereasons/yue2-mltnt-militant-reggae)
- [Chanson française](https://huggingface.co/becausereasons/yue2-chnsn-chanson-francaise)
- [Canzone italiana](https://huggingface.co/becausereasons/yue2-cnzn-canzone-italiana)
- [Bulgarian voices](https://huggingface.co/becausereasons/yue2-blgr-bulgarian-voices)
- [Qawwali, sufi and tabla](https://huggingface.co/becausereasons/yue2-qwwl-qawwali-sufi-tabla)
- [J-pop](https://huggingface.co/storagejuju/yue2-jpop-t4-lora), um único LoRA só com a metade de Som
- [Instrumental árabe](https://huggingface.co/akbargherbal/arabic-instrumental-yue2-lora) e [rock de maqam árabe](https://huggingface.co/akbargherbal/arabmaqamrock-yue2-lora), cujas metades de Planeador e Som, publicadas como dois ficheiros para `audio.cpp`, são unidas num só ficheiro cada

Para adicionar um, transfira o ficheiro `.safetensors` dele na aba **Files** do repositório, ponha-o em `models/loras/`
e clique em **Ler de novo**, ou clique em **Instalar** e escolha o ficheiro. A página do repositório dá a
palavra-gatilho e as forças sugeridas de cada LoRA: escreva-as em um `.txt` ao lado do ficheiro (veja **Descrições** abaixo) e
o seletor as mostra, e põe a palavra-gatilho no começo do Estilo por você. Um LoRA de outro lugar
pode estar guardado em um formato que este motor não sabe carregar: o seletor o sinaliza como tal, e ele não faz mal nenhum.

Os LoRA publicados para `audio.cpp` vêm em dois ficheiros `.safetensors`, as metades do Planner (`-ar`) e do Sound (`-nar`): escolha os dois juntos em **Instalar** (ou um a seguir ao outro, ou um zip com ambos) e são convertidos e unidos num só LoRA. **Corpus → Importar LoRA por URL** aceita a ligação de um repositório do Hugging Face, ou um endereço direto de um `.safetensors` ou `.zip`, e transfere, converte e une tudo por si.

Cada LoRA traz a licença do autor, que esses conjuntos dão como CC BY-NC 4.0: uso pessoal e não
comercial, como os próprios pesos do YuE2. Leia a licença na página de um LoRA antes de usá-lo, ou de compartilhar o que
ele produz.

### Equilibrar Planeador e Som {#balancing-planner-and-sound}

- **Corpus coesos:** um LoRA treinado com um único álbum ou um som acústico unificado (por exemplo, folk rock dos anos sessenta) aceita forças mais altas, normalmente em torno de **Planeador ~0.85 / Som ~0.80**.
- **Corpus diversos:** se o corpus de treinamento abrange vários géneros, estilos de produção ou épocas (por exemplo, folk acústico, rock e synth-pop), pesos altos de Som podem causar choques acústicos. Até cerca de **Planeador 0.70 / Som 0.70** o áudio fica limpo a manter o fraseado melódico e o caráter vocal do artista.
- **Covers:** sua gravação define a melodia, então o LoRA tem menos a moldar e a metade de Som é forçada mais. Mantenha Som perto de **0.50**.
- **Variedade do plano:** com um LoRA treinado a partir de um corpus, **Tranquila** ou **Normal** dão o resultado mais reconhecível. **Tranquila** pode entrar em loop com um LoRA de estilo e um estilo curto, e o plano então dura
  minutos com longas intros repetidas, ou sem nada cantado. Descreva o estilo com mais detalhe (género, instrumentos e sensação), ou use **Normal**. Um plano assim, ou um muito mais longo que uma música, é escrito de novo uma vez
  com uma seed nova, e o take falha com uma dica se o segundo sair igual.
- **Achar um bom take:** o caráter do LoRA depende da jogada tanto quanto das forças.
  Entre 0.3 e 0.6 mais ou menos, **Som** muda pouco a voz, então não precisa aumentá-lo.
  **Planeador** muda a interpretação em si, não só a voz, então um valor que vai bem para uma música
  pode ser o mais fraco para outra. Trate-o como a seed: tente alguns (por exemplo 0.6, 0.8 e 1.0) e algumas
  seeds com **Cantar de novo**, e fique com o take de que gostar.
- **Guardar intensidades:** quando achar o par certo para um LoRA, clique em **Guardar intensidades** sob o
  seletor. Escolher esse LoRA então começa com elas, e elas viajam com ele quando você o compartilha.

### Palavras-gatilho {#trigger-words}

A maioria dos LoRAs de estilo é treinada com descrições que **começam** com uma palavra-gatilho, e faz muito pouco
sem ela. A aplicação cuida disso: escolher um LoRA põe o gatilho dele no começo do Estilo,
trocar por outro o substitui, escolher Nenhum o remove, e um render o põe de volta se ele
foi apagado. Você vai ver a palavra aparecer na caixa Estilo — pode editá-la ou movê-la.

### Descrições {#descriptions}

A lista é agrupada por conjuntos. Clique em um título para abri-lo ou recolhê-lo; o seletor lembra quais
você deixou abertos, e o grupo com sua escolha atual sempre abre com ele.

Passe o rato sobre uma entrada para ler o que ela é, nas palavras do autor, e as forças sugeridas dela. Essas
descrições vêm de um ficheiro de texto ao lado do LoRA:

```
CHNSN Rive Gauche
Trigger: chnsn
Step 200, the decoder-loss minimum. The more supple of the two: acoustic
narrative, yé-yé, female leads, waltz meters.
```

A primeira linha dá o nome, uma linha `Trigger:` vira a palavra-gatilho, e o resto é a
descrição. Um LoRA seu tem uma se você escrever um `.txt` ao lado dele. `families.txt` na mesma
pasta dá aos grupos os títulos, um `prefix = label` por linha.

### LoRAs treinados a partir de um corpus {#loras-trained-from-a-corpus}

Um LoRA treinado a partir de um dos seus corpus é um LoRA de estilo comum: aparece nesta lista com os
outros, com a palavra-gatilho ao lado, e as mesmas duas forças se aplicam.

### Testar os checkpoints {#trying-the-checkpoints}

Uma execução de treino guarda um checkpoint a cada 50 passos: cada um é o LoRA como estava naquele ponto do treino. Eles soam mais ou menos igualmente bem, mas cada um pesa de forma diferente o que aprendeu, então cada um tem o próprio gosto, mantendo o estilo e o som característico com que o LoRA foi treinado.

**Onde ficam.** Ficam sob o LoRA no seletor: **▸ 9 passos** ao lado do nome do LoRA os abre (Definições pode eliminá-los no lugar, para poupar espaço). Um checkpoint cujo LoRA foi eliminado fica em **Checkpoints de treino**.

**Tirar alguns.** Prima **Editar** no corpus: **Checkpoints de treino** lá lista os de cada execução, desta e das anteriores, com os tamanhos. Marque os que vão sair e prima **Eliminar**. O LoRA pronto não aparece na lista; ele tem o próprio **Eliminar LoRA**.

**Ouvi-los lado a lado:**

1. Escolha o LoRA e prepare o editor como faria para um take.
2. Prima **Checkpoints**, ao lado de **Eliminar LoRA** (em cinza para um LoRA sem checkpoints).
3. Marque os passos que quer, defina se quiser um limite de duração para esses takes, e prima **Renderizar**.

A própria ação do editor roda uma vez em cada checkpoint, todas com uma semente, e cada take leva o nome do passo: *Night drive · step 250*, *Night drive · full*. Eles ficam dentro do take aberto no editor ou, para uma música nova, dentro do último deles (veja **Takes dentro de um take**, em A biblioteca). O editor fecha, então você volta à biblioteca onde os takes estão a ser feitos. Uma música ou um instrumental escreve o plano e segue direto para a renderização.

Em uma música ou um instrumental, o LoRA escreve a melodia além de moldar o som, então a mesma
seed não dá a mesma música: cada checkpoint escreve a própria melodia e estrutura. A seed
escolhe entre o que o modelo considera provável, e cada checkpoint pensa um pouco diferente desde a
primeira nota, então os planos se separam em poucos compassos. O que fica é o som. Para comparar só o
som, carregue um plano com **Partitura** e clique em **Renderizar esta partitura** com cada checkpoint por vez.

Ficheiros novos aparecem quando o motor olha de novo `models/loras/`, o que ele faz quando as
opções são recarregadas.

### Compartilhar um LoRA {#sharing-a-lora}

Escolha um LoRA e clique em **Transferir** sob o seletor: você recebe um zip com o LoRA e a nota dele.
Para um LoRA treinado a partir de um corpus, a nota traz os estilos aprendidos, então os chips vão com ele.

Para adicionar um que lhe mandaram, clique em **Instalar** e escolha o zip dele, ou um ficheiro `.safetensors`
avulso. Ele vai para `models/loras` sob o título **Instalados**, com o nome, a palavra-gatilho e os
chips. **Eliminar LoRA** remove o LoRA escolhido, a nota e a linha de grupo dele; **Ler de novo** lê a pasta de novo
depois que você adiciona um ficheiro à mão.

---

## Stems {#stems}

Clique em **Stems** em qualquer take. Escolha um modelo, marque as partes que quiser (voz, bateria, baixo, outros,
e guitarra e piano em alguns modelos) e execute. Enquanto a separação decorre, a pílula de progresso no cabeçalho mostra
**A separar** com percentagem em tempo real, tempo decorrido e um botão **Parar**.

**Motor de separação de stems (Definições → Áudio, takes e stems):** escolha entre **Demucs (clássico)** (o
separador multi-stem predefinido) e **RoFormer**, que utiliza **BS-RoFormer** para separações mais limpas de voz e instrumentos
e **Mel-Band RoFormer Karaoke** para manter coros na faixa instrumental removendo apenas a voz principal
(além de predefinições híbridas de 4 e 6 stems que combinam BS-RoFormer com Demucs). Os pesos RoFormer são um suplemento opcional do instalador (reutilizando o checkpoint BS-RoFormer de Vozes gravadas se estiver instalado); caso ainda não estejam no disco, o Yeufonic pede confirmação com indicação do tamanho da transferência antes de os obter.

A separação é feita na **GPU** quando o motor suporta o modelo selecionado, como um trabalho na fila do motor: espera um
render em andamento, depois vai rápido, e um render na fila atrás dela espera por sua vez. Um motor construído antes
disso, um LoRA em treinamento (que ocupa a GPU), **Usar a GPU para stems e letras** em Não em Definições, ou `STEMS_ON_GPU=0` a deixa na **CPU**, que é mais lenta
e nunca atrasa um render. *Ajustado* roda quatro modelos seguidos para uma separação melhor e leva umas quatro vezes
mais.

Para uma faixa de acompanhamento, escolha **Voz e instrumentos** (ou **BS-RoFormer** / **BS-RoFormer + Mel-Band Karaoke** no RoFormer). Divide a música em duas: a voz, e
os **instrumentos**, todo o resto como um único stem. Desmarque **voz** para ficar só com os instrumentos.

Os stems vão para `data/stems/<title>-<id>/`, tocam pelos chips do cartão (mantendo a letra do take original sincronizada no visualizador Karaoke ao ouvir os stems), e são transferidos um a um ou em
zip. Em qualquer conjunto de stems concluído que inclua um stem `instruments`, clique em **Criar faixa karaoke** para o promover diretamente a um take de karaoke independente com letra, partitura, capa, temporização de batidas e voz guia intactos. Ficam até os eliminar.

---

## Refinar {#refine}

Um render neural pode deixar artefactos no som: guinchos e chilreios curtos, um assobio fino sobre a música inteira, um
brilho vítreo nos agudos, uma camada de ruído de fundo. **Refinar** retira-os de um take. Abra-o com o botão **R** no
cartão do take, o **R** ao lado do **J** no leitor, ou a tecla **R**. Se esse take já estiver a tocar no leitor
principal, o Refinar assume a reprodução sem cortes na posição atual, e fechar o Refinar durante a reprodução (**R**,
**Esc** ou o botão de fechar) devolve a reprodução sem cortes ao transporte principal.

- **De ouvido:** ative os problemas que ouve e ajuste quanto atua cada correção. Acima de 100% uma correção vai além do
  previsto, para ouvir o que apanha. **Música completa** tem quatro predefinições, Suave, Equilibrado, Firme e Extremo, que definem
  os controlos de De ouvido para afinar a seguir.
- **Cortes direcionados:** para remover um tom incómodo ou uma ressonância num trecho e faixa de frequências específicos
  sem tocar no resto da mistura, mude a pílula de ferramenta acima do espectrograma de **Loop** para **Alvo** (ou mantenha
  **Shift** premido e arraste a qualquer momento) e desenhe um retângulo sobre ele. Podem ser colocadas até 16 caixas alvo
  por take. Arraste qualquer borda de uma caixa no espectrograma para redimensionar os limites de frequência ou de tempo,
  arraste o próprio retângulo para o reposicionar enquanto ouve em direto, ou afine com precisão **Lo / Hi Hz**,
  **Profundidade** (0 a -36 dB), **Todos** (aplicar à música inteira em vez de apenas ao intervalo de tempo desenhado) e os
  interruptores de ligar/desligar na lista **Cortes direcionados** da barra lateral.
- **Original, Refinado e Removido** (teclas 1, 2 e 3) tocam em simultâneo, por isso mudar entre eles é instantâneo.
  Removido é só o que foi retirado: se a voz ou a bateria se ouvem claramente nele, as correções estão fortes demais. O
  Refinar corresponde 1:1 à sonoridade de reprodução normalizada do take (com uma proteção transparente de picos a
  -1 dBFS) para que entrar ou sair do Refinar não provoque saltos de volume. **Mesmo volume** reproduz Original e
  Refinado ao mesmo nível, e **Realçar Removido** reproduz Removido 12 dB mais alto. Num take com masterização, **Com a
  masterização** reproduz Original e Refinado através da cadeia de masterização ativa em Rust WASM ou Web Audio e
  atualiza-se em direto quando ajusta controlos numa janela aberta do Rack de masterização no mesmo take.
- **Transporte e atalhos:** os botões ao lado de Tocar e os atalhos de teclado correspondem aos do leitor principal:
  **Espaço** reproduz ou pausa, **Home** volta ao início do loop ativo, da caixa alvo selecionada ou do take, **End**
  salta para o fim, as setas **Esquerda / Direita** recuam ou avançam 10 segundos (**Shift + Seta** em passos de 2
  segundos) e as setas **Cima / Baixo** ajustam o volume. Clicar em qualquer ponto da barra **Retirado** salta diretamente
  para esse ponto da música.
- **O espectrograma** mostra a versão que está a ouvir, com a faixa **Retirado** por baixo a marcar onde mais foi
  retirado. O canal, a escala de frequência, o intervalo, o mínimo e as cores podem ser alterados. No modo **Loop**,
  arraste sobre o espectrograma para repetir um trecho em loop: o loop acompanha os ajustes em direto à medida que os
  altera, e a imagem amplia-o. **Música completa** limpa o loop.
- Refinar trabalha no take tal como foi renderizado, antes da masterização e da normalização. O take guarda os seus
  controlos deslizantes e cortes direcionados, e o seu **R** fica aceso enquanto os tiver.
- **Manter como novo take** renderiza o take completo no servidor exatamente com as mesmas correções e cortes
  direcionados, junta-o ao lado do original e fecha o Refinar. O original fica como está.

A audição em direto e o redesenho do espectrograma correm em WebAssembly na CPU do navegador (recorrendo ao servidor em
HTTP remoto não encriptado); nada adicional é descarregado, e o Refinar não precisa de GPU.

---

## Videoclipes {#music-videos}

O Yeufonic pode fazer o videoclipe de um take. Um cantor o interpreta, com lábios que seguem a letra, as cenas contam
uma história em volta dele, e os cortes caem na batida. Você escolhe quem canta e como deve ser o visual, e a
aplicação faz o resto. Há exemplos em [yeufonic.com/videos](https://yeufonic.com/videos/).

Um vídeo é feito de muitos planos curtos, um depois do outro, que depois são montados. Demora muito mais do que fazer
a música, por isso comece quando não precisar do computador por um tempo. Tudo corre no seu próprio PC.

### Do que você precisa para os videoclipes {#what-you-need-for-music-videos}

- **Uma placa gráfica NVIDIA.** Testado numa placa com 16 GB de memória de vídeo, num PC com 64 GB de RAM. O modelo de
  vídeo é maior que a memória da placa, por isso parte dele espera na RAM do PC. Placas menores também conseguem, mas
  bem mais devagar: um utilizador fez vídeos de músicas inteiras numa RTX 4060 com 8 GB, num PC com 32 GB de RAM.
- **O motor ComfyUI**, no Windows, Linux ou Docker. Os videoclipes não funcionam num Mac nem com o yue2.cpp.
- **Cerca de 60 GB livres no disco:** 40 GB para o modelo de vídeo e o resto para os vídeos.
- **Algo para escrever e desenhar.** A história é escrita pelo modelo de rascunhos de letra (Gemma) ou por um LLM
  externo, e o cantor e as cenas são desenhados pelo FLUX.2 klein ou por um modelo de imagem externo: veja [Uma imagem
  para cada take](#a-picture-for-each-take). Sem eles você ainda pode fazer um vídeo, mas ele segue a imagem do take e
  não tem história própria.

### Adicionar o modelo de vídeo {#adding-the-video-model}

O modelo de vídeo é o LTX-2.5, da Lightricks, uma transferência de 40 GB. O instalador adiciona-o por si, mas deixa-o
de fora se não o escolher. Se já tem o Yeufonic, escolha-o na próxima atualização ou execute o instalador de novo:

- **Windows:** marque **Music videos (LTX-2.5)** na página de componentes do instalador.
- **Linux:** execute `yeufonic setup` e responda sim em **Music videos**, ou execute `yeufonic setup --videos`.
- **Docker:** execute `sh scripts/fetch-models.sh --videos` e depois reinicie o Yeufonic.

Isto também adiciona o Gemma e o FLUX.2 klein, se não os tiver, para que a aplicação possa escrever a história e
desenhar as cenas. O que já tem fica como está. O LTX-2.5 tem uma licença própria, a
[LTX-2.x Community License](https://huggingface.co/pshields/yeufonic-video-models/blob/main/LICENSE), que aceita ao
adicioná-lo.

Agora aparece um botão **Vídeo** no painel do take. Se faltar um ficheiro, o separador **Vídeo** do Estúdio de artwork
diz qual é: execute o instalador de novo e ele transfere o que falta.

### O seu primeiro vídeo {#your-first-video}

Escolha um take e prima **Vídeo** no painel do take. O take precisa antes de uma imagem, porque é dela que o vídeo
parte. Deixe **Guiado** ligado: ele leva-o por cinco passos, e nada é feito até você premir o botão embaixo.

1. **Cantor.** Diga quem canta: uma foto, alguém que a aplicação desenha para si, a pessoa da capa ou ninguém. Um
   instrumental salta este passo.
2. **Visual.** Escolha um visual e um formato: paisagem para TV ou YouTube, vertical para o telemóvel, ou quadrado.
   Depois prima **Escrever a história**.
3. **História.** Leia e mude as palavras que quiser. **Escrever outra** dá outra diferente. Quando gostar, prima
   **Desenhar as cenas**.
4. **Cenas.** Agora há uma imagem para cada plano. Este é o melhor momento para corrigir, porque uma imagem é rápida
   de redesenhar e um plano não. Clique numa para ouvir a parte dela na música, mudar o que acontece ou desenhá-la de
   novo. Depois prima **Fazer o vídeo**.
5. **Vídeo.** Os planos são feitos um de cada vez, e você pode ver cada um assim que fica pronto. Depois do último,
   eles são montados e o vídeo toca.

Você pode fechar a janela e continuar usando a aplicação: o indicador na barra de cima mostra em que ponto está o
vídeo. As músicas que você começar entretanto esperam que ele termine. **Parar** guarda os planos já feitos, e
**Continuar** faz o resto mais tarde.

Para voltar um passo, clique no nome dele em cima. Voltar não muda nada até você premir o botão daquele passo.

### Escolher o cantor {#choosing-the-singer}

- **Uma foto** funciona melhor se for nítida e bem iluminada, com uma só pessoa de frente para a câmara. Adicione uma
  com **+** ou escolha uma que você já usou. **Todos os retratos** mostra as dos seus outros takes.
- **Várias fotos da mesma pessoa** ajudam o cantor a parecer certo de todos os lados. Adicione até dez: com uma
  escolhida, prima o pequeno **+** de cada uma das outras. Inclua uma que mostre bem o rosto de frente. Da cintura para
  cima funciona melhor.
  Na primeira vez que prime o pequeno **+**, aparece a pergunta **Quem é?** Escolha **O mesmo cantor**.
- **Desenhar alguém** cria um cantor a partir de algumas palavras, como *uma mulher na casa dos trinta, cabelo escuro
  e curto, casaco de ganga*. **Enriquecer com LLM** transforma antes essas palavras numa descrição completa, o que
  costuma dar uma imagem melhor.
- **Uma imagem de outra aplicação** é uma boa escolha para uma personagem específica ou um estilo desenhado. Faça-a na
  ferramenta de imagem que quiser e adicione-a com **+** como foto.
- **Dois cantores:** quando a letra marca linhas com `[male vocal]` e `[female vocal]`, o passo pergunta quem canta
  cada uma. Linhas marcadas com `[both vocals]` mostram os dois juntos.
  Numa cena, escreva *o cantor*, *a cantora* ou *os dois cantores* para escolher quem aparece.
  Uma letra que não marca ninguém também pode ter dois cantores: prima **Adicionar um segundo cantor** e cada linha vai
  para o homem ou a mulher, conforme quem se ouve. Se estiverem trocados, prima **Trocar as vozes**.
  Também pode premir o pequeno **+** de um retrato e escolher **Segundo cantor**. Se a história já estava escrita, prima
  **Escrever outra** no passo **História** para ter os dois nela.
- **Detalhes,** por baixo da imagem do cantor, mantém o aspeto dele de uma cena para outra. Escolha o cabelo, a barba,
  os óculos e a roupa, ou descreva-os com **Personalizado…**, e acrescente o que mais quiser, como uma cicatriz. O que
  fica em **Como na imagem** segue a foto. Com **Preencher a partir da imagem**, o Gemma vê a imagem e preenche o que
  não definiu.
- **Humor do cantor** também está em **Detalhes**: feliz, triste, zangado, neutro, entusiasmado ou descontraído. É a
  expressão dele ao cantar. Um plano pode ter um humor próprio: consulte [Mudar um plano](#changing-a-shot).
- **Os seus cantores são desenhados uma só vez** para cada lugar e visual. Se desenhar as cenas de novo, ou voltar a um visual
  anterior, são usadas as mesmas imagens.

### Escolher um visual {#choosing-a-look}

O visual decide o lugar, a luz e quanta história há. A história em si é escrita para a sua música a cada vez, por isso
o mesmo visual dá um vídeo diferente para cada música.

| Visuais | O que você recebe |
|---|---|
| **Como a capa** | O mundo da imagem do take |
| **Interpretação**, **Ao vivo** | Principalmente o cantor. Ao vivo é um concerto, filmado de uma dúzia de maneiras diferentes, com cortes mais rápidos onde a música cresce |
| **História**, **Viagem de carro**, **Mistério** | Uma curta-metragem com o seu cantor |
| **História de amor**, **Coração partido**, **Festa em casa**, **Filmes caseiros**, **Mundo em miniatura** | Uma curta-metragem com personagens próprias. O seu cantor só aparece nos planos cantados. Com dois cantores, **História de amor** é sobre eles |
| **Animação**, **Anime**, **Livro ilustrado** | Desenhado ou pintado, com o seu cantor na história |
| **Sonhador**, **Cidade néon**, **Campo aberto** | Um lugar e uma atmosfera mais do que uma história |
| De **Anos 1960** a **Anos 2000** | O estilo de uma década, da psicodelia ao hip-hop |

### Mudar um plano {#changing-a-shot}

De vez em quando um plano sai errado: uma mão estranha, um rosto que não ficou bem. Não é preciso refazer todo o
vídeo.

1. Clique no plano, na fila por baixo do vídeo.
2. Escolha o que fazer: **Fazer este plano de novo**, mudar as palavras dele e premir **Usar estas palavras**,
   transformá-lo numa cena ou num plano do cantor, **Mudar o cantor**, ou escolher outro **Humor do cantor**.
3. Faça o mesmo com outros planos e depois prima **Fazer as mudanças**.
4. Quando gostar do que vê, prima **Montar o vídeo** para fazer o vídeo final.

Alguns planos continuam o anterior, por isso mudar um muda também o seguinte; a aplicação avisa quando. **Voltar ao
anterior** desfaz uma mudança de que você não gostou.

### Assistir e guardar um vídeo {#watching-and-saving-a-video}

- **Transferir** guarda o vídeo como MP4, pronto para partilhar. Se você masterizou a música, o vídeo tem o som
  masterizado. **Guardar** no cartão do take também pode fazer um: escolha **Vídeo** e marque **com o videoclipe**.
- Um take com vídeo tem um botão de vídeo no cartão.
- **Playlists → Vídeos** lista todos os takes que têm um e toca um depois do outro.
- No **Visualizador** (V), a cena **Vídeo** o mostra em ecrã inteiro.
- **Um take pode ter vários vídeos.** Fazer outro mantém os que já tem. A lista **Vídeos** no separador Vídeo mostra
  cada um com o seu tamanho: clique num para o ver, ou prima **Usar isto** para que o cartão, o Visualizador e **Guardar** o
  usem.
- **Para libertar espaço,** elimine um vídeo com **×**, ou prima **Remover** ao lado dos planos dele. O vídeo continua a
  tocar sem eles, mas os planos já não podem ser mudados um a um.
- **Um vídeo que nunca foi terminado** também está na lista, e **Recuperar** devolve-o para poder continuar. Os três
  últimos de cada formato são guardados.

### Controlo total {#full-control}

**Controlo total** mostra todas as definições de uma vez, para quando você sabe o que quer. Não é preciso para fazer
um bom vídeo, e você pode alternar entre os dois a qualquer momento. **Guiado** lista o que você mudou ali e pode
voltar ao normal.

- **Qualidade:** *Rascunho rápido* é pequeno, para avaliar os planos antes de finalizar o vídeo em alta qualidade.
  *Alta qualidade* é a que o modo guiado usa. *Melhor qualidade* tem mais detalhes, principalmente nos rostos, demora
  mais e precisa de uma placa com 16 GB.
- **Ritmo dos cortes:** de quanto em quanto tempo a imagem muda.
- **Cenas sem o cantor:** quanto da música mostra a história e quanto mostra o cantor.
- **Entre as cenas:** um corte simples, um encadeado, um fade e outros, ou uma mistura.
- **Grão de filme:** um grão ligeiro, como em película. O ficheiro fica várias vezes maior.
- **Duração:** a música toda ou um excerto dela. **Pré-visualização** faz alguns segundos para avaliar as definições.
- **Storyboard:** uma janela para planear o vídeo parte por parte: o lugar, o ambiente, a luz e o que acontece em cada
  secção da música. Clique num plano do cantor para lhe dar um **Humor do cantor** próprio.

### Partilhar um vídeo {#sharing-a-video}

Diga que o vídeo foi feito com IA quando o partilhar. Muitos sites pedem isso, e a licença do modelo de vídeo também.
Peça autorização antes de usar a foto de uma pessoa real: é o rosto dela. Veja [Direitos autorais e
consentimento](#copyright-and-consent).

### Se um vídeo der errado {#if-a-video-goes-wrong}

- **Faltou memória ou parou no meio.** Os planos prontos ficam guardados. Feche outros programas que usam a placa
  gráfica, abra o separador **Vídeo** de novo e prima **Continuar**. Se continuar a acontecer, use *Alta qualidade* e
  não *Melhor qualidade*.
- **Os lábios não batem com a letra.** Confira se a letra é a que realmente se canta e depois faça esse plano de novo.
  O plano segue a letra como está escrita.
- **Um plano parece distorcido.** Faça-o de novo. Se sair igual, use palavras mais simples, com uma só coisa a
  acontecer.
- **As cenas não combinam com a música.** Volte a **História** e mude as palavras ali, ou prima **Escrever outra**.
- **Aparece alguém que não é o seu cantor.** É mais raro quando uma das fotos mostra bem o rosto de frente. Faça o plano
  de novo, ou coloque a pessoa certa com **Mudar o cantor**.
  Numa cena, mencione o cantor nas palavras dela para ter o seu cantor nela. Pode escrever na sua língua.
- **O cantor muda de uma cena para outra,** com barba numa e sem barba na seguinte. Abra **Detalhes** por baixo da
  imagem dele, escolha como deve aparecer e desenhe as cenas de novo.
- **Os vídeos ocupam muito espaço.** Cada vídeo pronto fica até o eliminar. [Armazenamento](#storage) lista os vídeos de
  todos os seus takes e pode remover muitos de uma vez, ou só os planos deles.

---

## Parar, eliminar e começar de novo {#stopping-deleting-and-starting-again}

O que o motor está a fazer aparece na barra de cima, ao lado do nome: uma pílula com o trabalho, o tempo dele, uma linha
na base a mostrar até onde chegou, e quantos trabalhos esperam atrás. Nada mais na página muda quando um
trabalho começa ou termina. Clique nela para o cartão de trabalhos: a etapa, **parar**, e **A seguir**, os trabalhos em espera, cada um com
**cancelar**.

Um take na fila ou em andamento mostra **Cancelar** no cartão, e **parar** no cartão de trabalhos para aquilo em
que o motor estiver a trabalhar. O título de um take no cartão de trabalhos, na lista **A seguir** dele, ou no player no
pé da página leva você ao take: ao espaço dele, a limpar qualquer busca ou filtro que o esconda. Eliminar um take para o trabalho dele e remove os stems. **Eliminar** ao lado de uma
gravação remove o ficheiro e os stems dele; os covers feitos a partir dela mantêm o áudio e a partitura, mas não podem
ser renderizados de novo.

**+ Música**, **+ Cover** e **+ Instrumental** no painel do take, ou **Nova música** ao lado do
título do editor, começam de novo a partir do take mostrado. Eles limpam o título, a letra e a partitura,
e partem dos padrões: um estilo vazio (com a palavra-gatilho de um LoRA escolhido), o limite de duração
habitual, Harmonia Variada, variedade do plano normal, interpretação Ampla (Padrão para covers), acabamento de produção ligado,
normalização desligada, e uma seed nova não fixada. Um LoRA escolhido e uma gravação escolhida continuam escolhidos.
O take mostrado solta o editor, para que Renderizar não possa agir sobre ele por engano.

Palavras que você tinha escrito mas não usou não são jogadas fora: uma barra oferece restaurá-las.

## A biblioteca {#the-library}

### Espaços {#spaces}

Os takes moram em **espaços**: um espaço por música, por álbum, ou para rascunhos. O nome do espaço acima dos takes é o que está a ser mostrado, e tudo o que você faz vai para lá.

- **Escolher um:** clique no nome para ver a lista de espaços. Digite para achar um pelo nome, ou escolha com as setas e Enter. Os cinco usados por último vêm primeiro, depois todos os espaços, cada um com quantos takes tem.
- **Novo espaço**, **Renomear este espaço**, **Importar take** e **Eliminar este espaço** ficam no pé da lista. Eliminar um take ou um espaço move os takes para **Trash**, no fim da lista de espaços, onde pode restaurá-los ou movê-los de volta. Eliminar um take de **Trash**, clicar em **Esvaziar Lixo** ou libertar Trash em **Definições → Armazenamento** remove os ficheiros do disco permanentemente.
- **Mover um take:** o botão de pasta num cartão move aquele take para outro espaço, com os takes que ele contém.
- **Starter Pack:** uma biblioteca opcional com curadoria de takes prontos a ouvir e editar, instalada no espaço **Starter Pack** com as respetivas capas, definições de masterização, gravação de cover, voz e LoRAs de estilo (ignorando qualquer LoRA ou voz já presente e nunca substituindo takes existentes). Ativado por predefinição em instalações novas no Windows, Linux nativo e macOS, e ignorado por predefinição em atualizações de utilizadores existentes; adicione quando quiser com `sh scripts/fetch-models.sh --demos` (Docker), `yeufonic setup --demos` (Linux nativo), `setup.sh --demos` (macOS) ou marcando **Starter Pack (demo songs)** no instalador do Windows. Acrescentar `--reinstall` depois de `--demos`, ou marcá-lo de novo no instalador do Windows, repõe os takes de demonstração que apagou (ou o espaço inteiro); os que ainda estão num espaço, editados ou não, ficam como estão.
- As gravações são partilhadas por todos os espaços, então uma gravação pode virar cover em vários.

### Takes dentro de um take {#takes-inside-a-take}

**Variações**, **Tentar mais** e **Checkpoints** fazem cada um vários takes de uma música. Eles são guardados
**dentro** do take de onde vieram, para que o espaço liste suas músicas e não cada render de cada uma.
Checkpoints é clicado no editor: com um take aberto ali, os takes dele vão para dentro desse take; para
uma música nova, que ainda não tem take, o take do último checkpoint marcado (o LoRA concluído, quando
está entre eles) contém os outros.

- **O botão Dentro** aparece entre os botõezinhos no topo de um cartão quando o take dele contém
  takes, prontos ou ainda em andamento, e fica **aceso em laranja**. Passe o rato sobre ele para ler quantos estão
  prontos e quantos faltam. O próprio cartão é bem mais claro que os outros (no
  tema claro, um tom quente), para que um take com takes dentro se destaque em uma lista. (O botão do rack de masterização ao lado acende em verde do
  mesmo jeito quando o take está masterizado.)
- **Clique nele** e um painel se abre sob o cartão com os takes que ele contém, cada um no próprio cartão. Um
  take aparece ali quando está pronto; enquanto é feito, só o take a que pertence é mostrado.
  Clique de novo no botão, ou em **Fechar**, para fechá-lo.
- **Um take dentro de outro é um take como qualquer outro.** Toque-o, marque com estrela, guarde, separe em
  stems, renomeie, e clique duas vezes para abrir a música e a partitura dele.
- **Um nível só.** Um take dentro de outro não contém nenhum, então o cartão dele não tem Variações nem Tentar
  mais, e **Checkpoints** no editor fica esmaecido enquanto ele for o take aberto ali. **Tirar** (a seta a sair de uma caixa) o transforma em um take próprio na lista do espaço, e aí ele pode.
- **As ferramentas da lista seguem o painel.** Enquanto há um aberto, **Selecionar tudo**, **Favoritos**, os botões
  de tipo, **Comparar**, **Eliminar** e anterior e próximo do player agem sobre os takes do
  painel. O take cujo painel está aberto fica na página digam os filtros o que disserem.
- **O que toca dentro aparece fora.** Se você fechar o painel enquanto um dos takes dele toca,
  o botão Tocar do take que o contém brilha em dourado, para você ver de onde vem o
  som. O verde continua a indicar que é esse mesmo take que está a tocar.
- **A busca os encontra** como a qualquer outro take, onde quer que estejam. Enquanto há uma busca, o que ela
  encontra aparece como cartões simples, e um take que está dentro de outro diz em qual.
- **Eliminar um take exclui os takes que ele contém.** O aviso diz quantos. Tire antes os que quiser
  manter.

Takes feitos antes de isto existir ficam onde estão, lado a lado na lista.

### Cartões {#cards}

Cada cartão nomeia as definições que deram forma ao take — Harmonia, Interpretação, a voz gravada, Variedade do plano, o LoRA e as intensidades, a semente, o motor que o renderizou e a idade dele —, então um cartão se lê como a receita que o fez. Um título fica sempre numa linha, terminando em … quando é longo; passe o ponteiro sobre o título, as definições ou o estilo de um cartão para ler tudo.

**Os takes com o mesmo nome são numerados.** Os covers recebem o nome da gravação, por isso o segundo take de um nome mostra
**#2**, o terceiro **#3**, e assim por diante. Um take mantém o número quando outro é eliminado.

**Nota**, a caneta entre os botões pequenos de um cartão e na fila de cima do editor, guarda algumas palavras suas sobre o take: para que serve, a parte a manter, o que cortar. A caneta fica acesa enquanto o take tem uma nota, e passar o rato por cima mostra a nota. **Pesquisar takes** também encontra takes pelas notas, e o ficheiro de receita do take (Guardar → Take) leva a nota. Um take feito a partir dele começa sem nota.

**Guardar** pergunta em que formato baixar o take. Começa com o que você guardou da última vez, e sem nada escolhido na primeira.

- **FLAC, WAV ou MP3:** o áudio. Um FLAC ou MP3 leva também o andamento e a tonalidade da partitura do take, que as DAW e os programas de DJ leem. Um FLAC ou MP3 leva também a imagem da capa e a linha do artista (do separador Texto do estúdio de arte); um WAV, o artista.
- **Para uma DAW:** um zip com o take em WAV de 24 bits, os seus stems se houver, a partitura em MIDI e ABC, uma folha de acordes com andamento e tonalidade, e a receita. Com o rack de masterização ligado, o WAV sai masterizado.
- **Vídeo**, para um take com imagem: um MP4 da música que mostra a imagem que o cartão mostra (vídeo H.264, áudio AAC a 192 kbps). Aplicações de mensagens como o WhatsApp enviam e reproduzem como vídeo, onde um ficheiro de áudio vai como documento.
- **Incluir faixa de clique:** uma caixa abaixo dos formatos que adiciona uma faixa de clique em MP3 com deteção de batidas seguindo o tempo real do take desde 0:00 (com tempos fortes acentuados). Com FLAC, WAV, MP3 ou Vídeo escolhido, agrupa ambos num único zip; com **Para uma DAW** coloca a faixa de clique diretamente dentro do zip da DAW; sem nenhum formato escolhido, guarda o MP3 do clique sozinho (ou no zip com **Take**). Usa o Beat This! na CPU e guarda em cache as batidas detetadas ao lado do áudio.
- **Take**, ao lado deles: a receita do take, para guardar, partilhar ou importar. Veja [Ficheiros de take: guardar e importar](#take-files-saving-and-importing).
- Com o rack de masterização ligado, todos os formatos têm o som masterizado.

**Pesquisar takes** acha os takes com cada palavra que você digita em algum lugar do título, do estilo, da letra ou do nome do LoRA, sem diferenciar maiúsculas. Procura no espaço mostrado; **Todos os espaços**, ao lado assim que você digita, procura em todos, e um cartão de outro espaço diz de qual. × ou Esc limpam. A caixa começa vazia toda vez que a página abre, e oferece suas últimas pesquisas que acharam algo: clique numa, ou escolha com as setas e Enter.

**Escolher o que aparece, e como:**

| Controle | O que faz |
|---|---|
| **Música**, **Cover**, **Instrumental** | Mostram takes desses tipos: acenda um ou mais, ou nenhum para todos. |
| **Favoritos** | Mostra só os takes com estrela; clique de novo para mostrar todos. |
| Os ícones de layout | Cartões **confortáveis** mais largos com mais do prompt, ou **compactos** mais estreitos; a **largura toda** da janela ou uma coluna centralizada; cada take **recolhido** à linha de título. Os que estão em uso ficam acesos em verde; passe o ponteiro sobre um ícone para ler o que um clique faz. |

Enquanto os takes estão recolhidos, o botão no canto superior direito de um cartão abre só aquele cartão, e um clique em qualquer lugar fora dele o recolhe de novo. Um cartão recolhido com stems mostra uma etiqueta **Stems**, que o abre do mesmo jeito.

**Selecionar takes.** Marque takes e a fileira oferece o que dá para fazer com eles, no lugar dos tipos e do layout: quantos estão escolhidos, **Comparar**, **Eliminar** e **Concluído**, que os desmarca. **Selecionar tudo**, no fim da fileira, marca todos os takes mostrados.

### Ficheiros de take: guardar e importar {#take-files-saving-and-importing}

Um ficheiro de take é a receita de um take: tudo o que o fez, menos o áudio, num ficheiro pequeno (`<title>.yeufonic.json`), para guardar, partilhar com outra pessoa que use o Yeufonic ou importar de novo. Um take feito a partir de uma gravação pode levar essa gravação, e qualquer take o seu áudio, para chegar inteiro.

**Guardar.** Em **Guardar**:

- **Take**, ao lado deles: a receita do take, um ficheiro pequeno (`<title>.yeufonic.json`) com a letra, o estilo e a partitura, as sementes e definições, os LoRAs pelo nome e as definições do rack de masterização, mas não o áudio. Com um formato escolhido também, os dois vêm num zip; prima de novo o formato escolhido para guardar só a receita. O ficheiro não contém nada da sua instalação (nem caminhos, nem ids, nem chaves), então pode ser guardado, ou partilhado com outra pessoa que use o Yeufonic.
- **com a gravação**, uma caixa sob Take para um take feito a partir de uma gravação (um cover, ou um instrumental a partir de uma gravação): a gravação, tal como foi enviada, vai junto, em `recording/` dentro do zip, para importar o take inteiro.
- **Usar como gravação**, em Guardar: o take, tal como toca, passa a ser uma gravação com partitura e letra, listada em **De takes** quando escolhe uma gravação para uma versão ou um instrumental. Nada é transferido e não ocupa espaço extra: o take e a gravação partilham um ficheiro, e apagar um deixa o outro.

**Importar.** **Importar take**, na lista de espaços, cria um take novo no espaço mostrado a partir de um ficheiro assim; soltar o ficheiro na biblioteca faz o mesmo. O take contém o plano, pronto para renderizar, então pode ser conferido ou mudado antes.

| A importação contém | O take chega como |
|---|---|
| Só o ficheiro de take | o take com o plano, pronto a renderizar; um cover continua cover, renderiza a própria partitura e fica associado à gravação assim que esta estiver na biblioteca |
| O ficheiro de take e a gravação | o cover inteiro, associado à gravação |
| O ficheiro de take e o áudio | o take já pronto a tocar |
| Os três | o cover inteiro, pronto |

- Qualquer um dos motores pode renderizá-lo: a mesma partitura e semente no mesmo motor dão um take muito parecido, no outro motor um diferente.
- Um LoRA que ele cita e que não está instalado aqui é avisado na importação, para você instalá-lo ou escolher outro antes de renderizar.
- Um take chega como o tipo com que foi guardado, com todas as definições. Importe um zip guardado com o áudio, a gravação ou ambos, ou escolha o ficheiro do take junto com a gravação: a gravação entra na biblioteca (ou é usada a mesma que já lá está) e o take fica associado a ela; com o áudio, o take chega pronto a tocar. Um cover importado sem a gravação renderiza a própria partitura, e fica associado à gravação assim que esta for importada ou escolhida para ele no editor.
- **A harmonia vocal** vem também, por secção da letra (o segundo refrão, por exemplo), com o nível e o lugar de cada voz. Importado sem o áudio, a harmonia é acrescentada quando o take é renderizado. Importado com ele, a harmonia está nesse áudio, por isso uma harmonia nova renderiza o take de novo em vez de ficar por cima.

### Uma imagem para cada take {#a-picture-for-each-take}

Cada take novo ganha uma imagem da música.

- **Onde aparece:** de leve atrás do cartão do take, no alto do painel do take quando você o escolhe, e atrás do editor quando o take está aberto lá.
- **Quando é feita:** desenhada neste PC, espera até nenhuma música estar a ser feita, então nunca atrasa um plano nem uma renderização, e aparece pouco depois de a música ficar pronta. Desenhada por um LLM externo, é feita enquanto o take é renderizado.
- **Como é feita,** em dois passos: o título, o estilo e as primeiras palavras do take viram uma **descrição** de uma imagem, depois um modelo de imagem a **desenha** sobre branco, e o branco é tirado, deixando a imagem com fundo transparente.
- **Um take feito dentro de outro** (Tentar mais, Variações, Checkpoints) mostra a imagem do take em que está, em vez de ter uma própria.
- Um modelo de imagem não desenha uma banda ou pessoa real, então a descrição deixa os nomes de fora; e as letras da própria imagem ficam suaves, para não brigar com as do cartão.

#### Dois jeitos de desenhar: FLUX.2 klein neste PC, ou um LLM externo {#two-ways-to-draw-flux-2-klein-on-this-pc-or-an-external-llm}

As imagens precisam de algo que saiba desenhar. Há dois, e você pode ter um, os dois ou nenhum.

| | FLUX.2 klein, neste PC | O modelo de imagem do seu LLM externo |
|---|---|---|
| O que é | um modelo de imagem pequeno que roda no motor, ao lado do YuE2 | o próprio modelo de imagem do provedor, como o do Gemini |
| Quanto custa | nada; cerca de 8 GB de disco | cada imagem é uma requisição ao provedor, que pode ser cobrada |
| O que sai do PC | nada: a descrição é escrita pelo Gemma neste PC, ou feita a partir do próprio take | o título, o estilo e as primeiras palavras do take, e a descrição |
| Quando roda | na GPU quando nenhuma música está a ser feita: depois da sua música, nunca no caminho dela | ao lado dos renders, enquanto rodam |
| O que você configura | uma opção na instalação | o LLM externo em Definições, com um provedor que ofereça um modelo de imagem |

**Para desenhar neste PC, instale o FLUX.2 klein.**

- **Windows:** marque **FLUX.2 [klein]** na página de componentes do instalador. Ele não vem marcado
  a menos que você o escolha. Um app instalado recebe a mesma página ao atualizar, ou rode o instalador de novo
  pela página da versão: a caixa é lembrada depois, e uma atualização nunca o transfere duas vezes. São
  três ficheiros, cerca de 8 GB no total.
- **Mac:** responda sim quando a janela de configuração perguntar, ou feche o Yeufonic e execute `setup.sh --pictures`.
- **Linux:** escolha **FLUX.2 klein 4B** durante a configuração (ou execute `yeufonic setup --picture-model 4b`).
- **Docker:** rode `sh scripts/fetch-models.sh --pictures`, que põe os três ficheiros em `models/`
  (`diffusion_models`, `text_encoders` e `vae`) e verifica cada um, e depois reinicie a aplicação com
  `docker compose restart app` para que ele os encontre.

**Instalar manualmente modelos de imagem opcionais (FLUX.2 klein 9B e FLUX 3 klein).** O Yeufonic nunca transfere automaticamente modelos FLUX restritos ou sob licença não comercial; transfira os ficheiros uma vez e coloque-os na pasta de modelos. Instale primeiro o **FLUX.2 klein 4B** (acima): ambos os modelos partilham o mesmo VAE (`flux2-vae.safetensors`) e, no `yue2.cpp`, esse passo também configura o servidor de imagens.

Onde fica a pasta de modelos (tanto o **ComfyUI** como o **yue2.cpp** leem exatamente a mesma pasta em cada plataforma):

| Plataforma | Pasta de modelos | Como reiniciar o Yeufonic após copiar |
|---|---|---|
| **Windows** | `%LOCALAPPDATA%\Programs\Yeufonic\engine\ComfyUI\models\` (ou `<pasta de instalação>\engine\ComfyUI\models\`) | Clique com o botão direito no ícone do Yeufonic na área de notificação → **Sair**, e volte a abrir o Yeufonic |
| **Linux** | `~/.local/share/yeufonic/engine/ComfyUI/models/` (ou `$YEUFONIC_HOME/engine/ComfyUI/models/`) | Execute `yeufonic stop` e depois `yeufonic start` (ou feche e reabra no menu de aplicações) |
| **Mac** | `~/Library/Application Support/Yeufonic/engine/ComfyUI/models/` | Feche o Yeufonic (`⌘Q`) e volte a abri-lo |
| **Docker** | `models/` dentro da pasta do Yeufonic | Execute `docker compose restart app` |

Dentro dessa pasta, coloque modelos de imagem em `diffusion_models/` e codificadores de texto em `text_encoders/` (crie a subpasta se ainda não existir). Mantenha cada nome de ficheiro **exatamente como transferido**: o Yeufonic deteta cada modelo apenas por esses nomes exatos.

**FLUX.2 klein 9B, se tiver a placa gráfica para isso.** O klein existe numa versão maior, com mais detalhe e melhores mãos e rostos, pensada para placas com mais memória de vídeo. Os ficheiros exigem aceitação no Hugging Face sob a **licença não comercial** da Black Forest Labs.

- **Disco:** cerca de 18 GB para o par habitual do ComfyUI (modelo FP8 + codificador FP8; 16 GB com FP4), ou cerca de 14,4 GB com yue2.cpp (modelo FP8 + codificador GGUF Q4_K_M), além dos ficheiros do 4B. Requer o VAE do 4B (`vae/flux2-vae.safetensors`), pelo que deve instalar primeiro o 4B.
- **Memória de vídeo:** funciona numa placa de 16 GB, mas ocupa quase toda a VRAM durante o desenho. As imagens aguardam que nenhuma música esteja a ser gerada; com menos memória é mais lento, e o 4B é melhor opção.
- **Motor:** ComfyUI e yue2.cpp (cada um usa o seu codificador de texto abaixo).

1. **Transfira o modelo para `diffusion_models/`:** inicie sessão no Hugging Face, aceite a licença em [black-forest-labs/FLUX.2-klein-9b-fp8](https://huggingface.co/black-forest-labs/FLUX.2-klein-9b-fp8) e transfira `flux-2-klein-9b-fp8.safetensors` (9,4 GB, para NVIDIA no ComfyUI ou yue2.cpp). Em Mac, transfira `flux-2-klein-9b.safetensors` de precisão total em [black-forest-labs/FLUX.2-klein-9B](https://huggingface.co/black-forest-labs/FLUX.2-klein-9B).
2. **Transfira o codificador de texto para `text_encoders/`:**
   - **Com ComfyUI:** em [Comfy-Org/Flux-2-Klein-9B](https://huggingface.co/Comfy-Org/Flux-2-Klein-9B/tree/main/split_files/text_encoders) (sem iniciar sessão), transfira `qwen_3_8b_fp8mixed.safetensors` (8,7 GB, escolha habitual NVIDIA), `qwen_3_8b_fp4mixed.safetensors` (6,8 GB, menor) ou `qwen_3_8b.safetensors` (16,4 GB, precisão total para Mac).
   - **Com yue2.cpp (Windows, Linux ou Docker):** o servidor de imagens não lê os codificadores FP8/FP4 do ComfyUI; transfira `Qwen3-8B-Q4_K_M.gguf` (5,0 GB, recomendado) ou `Qwen3-8B-Q8_0.gguf` (8,7 GB) em [unsloth/Qwen3-8B-GGUF](https://huggingface.co/unsloth/Qwen3-8B-GGUF).
3. **Reinicie o Yeufonic e selecione-o:** reinicie o Yeufonic conforme a tabela acima, abra **Definições → Imagens dos takes: modelo** e selecione *FLUX.2 klein 9B*. A nota da imagem no editor mostrará *drawn by FLUX.2 klein 9B on this PC*.

**FLUX 3 klein, para texto e placas de 12 GB ou mais.** O FLUX 3 Image Klein da Black Forest Labs desenha a partir de uma descrição completa da cena (como as geradas pelo Gemma ou LLM externo) e renderiza texto com nitidez, ideal para **Título da música na imagem**. Os pesos estão abrangidos pela **FLUX Kommunity License** (uso não comercial e uso comercial das imagens geradas dentro do limite de receitas da licença; leia antes de usar).

- **Disco:** cerca de 11 GB para o par int8 do ComfyUI, ou cerca de 8,7 GB para o par GGUF Q8_0 do yue2.cpp (menos com quantizações menores), além dos ficheiros do 4B. Requer o VAE do 4B (`vae/flux2-vae.safetensors`), pelo que deve instalar primeiro o 4B.
- **Memória de vídeo:** cerca de 11 GB no ComfyUI, ou cerca de 7–10 GB no yue2.cpp consoante o tamanho do GGUF. Usa 16 passos (contra 4 no FLUX.2 klein), pelo que cada imagem demora mais tempo.
- **Motor:** ComfyUI e yue2.cpp. O ComfyUI lê os ficheiros safetensors abaixo; o yue2.cpp lê ficheiros GGUF.

1. **Com ComfyUI (Windows, Linux, Mac ou Docker):**
   - Inicie sessão no Hugging Face e aceite a licença em [black-forest-labs/flux-3-image-klein-comfy](https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy).
   - **Modelo em `diffusion_models/`:** `flux3-image-klein-int8-convrot.safetensors` (5,8 GB, padrão NVIDIA), `flux3-image-klein-nvfp4.safetensors` (5,3 GB, para RTX série 50) ou `flux3-image-klein-bf16.safetensors` (11,1 GB, precisão total para Mac).
   - **Codificador de texto em `text_encoders/`:** `qwen3vl_4b_int8_convrot.safetensors` (4,9 GB, para NVIDIA) ou `qwen3vl_4b_bf16.safetensors` (8,9 GB, para Mac).
2. **Com yue2.cpp (Windows, Linux ou Docker):** o servidor de imagens não consegue ler o ficheiro int8 do ComfyUI; transfira os ficheiros GGUF abertos. Também pode transferi-los automaticamente com o auxiliar do Yeufonic (**Docker:** `sh scripts/fetch-models.sh --cpp --flux3`; **Linux:** `yeufonic setup --engine yue2cpp --picture-model flux3`; **Windows:** `setup.ps1 -InstallDir <pasta de instalação> -Engine yue2cpp -Flux3`):
   - **Modelo em `diffusion_models/`:** `flux3-image-klein-Q8_0.gguf` (6,2 GB, recomendado) em [leejet/flux-3-image-klein-GGUF](https://huggingface.co/leejet/flux-3-image-klein-GGUF) (`flux3-image-klein-Q6_K.gguf`, `Q5_K`, `Q4_K` e `Q4_0` também funcionam em placas mais pequenas).
   - **Codificador de texto em `text_encoders/`:** `Qwen3VL-4B-Instruct-Q4_K_M.gguf` (2,5 GB, recomendado) em [Qwen/Qwen3-VL-4B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct-GGUF) (`Qwen3VL-4B-Instruct-Q8_0.gguf`, 4,3 GB, ou `Qwen3-VL-4B-Instruct-*.gguf` em [unsloth/Qwen3-VL-4B-Instruct-GGUF](https://huggingface.co/unsloth/Qwen3-VL-4B-Instruct-GGUF) também funcionam). Se já tiver `qwen3vl_4b_int8_convrot.safetensors` do ComfyUI (do FLUX 3 ou FIBO 2.0), o servidor também pode usá-lo, embora o GGUF Q4 consuma menos memória.
3. **Reinicie o Yeufonic e selecione-o:** reinicie o Yeufonic conforme a tabela acima, abra **Definições → Imagens dos takes: modelo** e selecione *FLUX 3 klein*. A nota da imagem no editor mostrará *drawn by FLUX 3 klein on this PC*.

**FIBO 2.0, para o visual de uma fotografia e uma placa gráfica de 16 GB.** O FIBO 2.0 da Bria desenha o mais perto de uma
fotografia real das capas de disco em que as imagens se inspiram: detalhes mais nítidos, uma profundidade de campo
natural, as cores do filme e mais do que a descrição pede. É uma escolha de instalação opcional (não vem marcada por
predefinição). **A licença dele é CC BY-NC 4.0: só uso não comercial.** A licença do FLUX 3 permite que quem está abaixo
do limite de receita dela use comercialmente o que ele desenha; com o FIBO, qualquer uso comercial, incluindo a capa de
uma música que vende, precisa de um acordo com a Bria. Leia a licença antes de usá-lo.

- **Para instalar:**
  - **Windows:** marque **FIBO 2.0 (take pictures)** na página de componentes do instalador (ou execute `setup.ps1 -Fibo`).
  - **Linux:** escolha **FIBO 2.0** quando o `yeufonic setup` perguntar (ou execute `yeufonic setup --picture-model fibo2`).
  - **Mac:** responda sim quando a configuração perguntar pelo FIBO 2.0, ou execute `setup.sh --fibo` (precisão total BF16, ~28 GB, requer 32 GB+ de memória).
  - **Docker:** execute `sh scripts/fetch-models.sh --fibo` e depois `docker compose restart app`.
- **Disco:** cerca de 15,6 GB em NVIDIA (modelo, complemento turbo, codificador de texto Qwen3-VL e VAE do FLUX.2 — cerca de 10,4 GB se o codificador do FLUX 3 e o VAE do 4B já estiverem instalados). Cerca de 28 GB em precisão total num Mac.
- **Memória de vídeo:** cerca de 12,5 GB enquanto desenha, então uma placa gráfica de 16 GB. Uma placa gráfica menor descarrega uma
  parte, o que é bem mais lento.
- **Tempo:** com o complemento turbo, mais ou menos o mesmo que o FLUX 3. Sem ele, o FIBO desenha com as próprias
  configurações, cerca de oito vezes mais.
- **A capa:** desenhada pelo FIBO, a borda em volta da fotografia não tem a linha escura fina, que o FIBO desenhava como
  barras grossas e uma caixa em volta do título.
- **Motor:** só o motor ComfyUI.

1. **O modelo,** de [Comfy-Org/Fibo-2.0](https://huggingface.co/Comfy-Org/Fibo-2.0), sem iniciar sessão, na pasta
   `diffusion_models`: `fibo2_dev_int8_convrot.safetensors` (8,4 GB, a escolha habitual numa placa gráfica NVIDIA) ou
   `fibo2_dev_bf16.safetensors` (16,5 GB, precisão total, para um Mac).
2. **O complemento turbo,** da mesma página, na pasta `loras`:
   `fibo_2.0_turbo_lora_avg_rank_270_bf16.safetensors` (2 GB). Não é um LoRA de estilo e não é oferecido como tal.
3. **O codificador de texto,** se o FLUX 3 não estiver instalado: `qwen3vl_4b_int8_convrot.safetensors` (4,9 GB) ou
   `qwen3vl_4b_bf16.safetensors` (8,9 GB, para um Mac), da mesma página, na pasta `text_encoders`.
4. **Deixe a app vê-los, e escolha:** reinicie o Yeufonic (com Docker, `docker compose restart app`), e depois ponha
   **Imagens dos takes: modelo** nas Definições em *FIBO 2.0*. A nota da imagem no editor diz *drawn by
   FIBO 2.0 on this PC*.

**Para desenhar com um LLM externo,** abra Definições e ponha **LLM para escrever letras e tags de estilo** no
[LLM externo](#external-llm), com a **URL da API**, a **chave de API** e o **modelo**, como para as letras. O provedor precisa ter um modelo
de imagem: o Gemini tem (usa-se `gemini-3.1-flash-image` a menos que você nomeie outro), e a um provedor compatível com OpenAI
pede-se `gpt-image-1`. A aplicação pede ao provedor a lista de modelos dele, em segundo plano,
ao iniciar, quando esses ajustes mudam e a cada poucas horas, e só desenha lá quando a lista
tem o modelo de imagem.

Sem nenhum dos dois, **Imagens dos takes** em Definições diz **Sem imagens: o fundo padrão**, com uma linha sobre como
tê-las, e a opção de fazê-las não pode ser escolhida.
Configure qualquer um dos dois e elas são ligadas: a partir daí são feitas imagens para os takes que você criar.

#### Gerir as imagens em Definições {#managing-pictures-in-settings}

| Ajuste | Faz |
|---|---|
| **Imagens dos takes** | *Fazer uma para cada take novo* (o padrão quando algo consegue desenhar), ou *Só quando pedido*, em que um take mantém o fundo padrão até você fazer uma pelo quadrado dele ou pelo botão Imagem do editor. Os ajustes abaixo moldam uma imagem feita de qualquer um dos dois jeitos. Fica em *Sem imagens* enquanto nada aqui consegue desenhar. |
| **Imagens dos takes: desenhadas por** | *Este PC se o klein estiver instalado, senão o LLM externo* (padrão), *Este PC (o modelo abaixo)* ou *O modelo de imagem do LLM externo*. Qual klein desenha neste PC (FLUX.2 klein 4B ou 9B, ou FLUX 3 klein) é escolhido em **modelo**. O FIBO 2.0 também é escolhido aí. |
| **Imagens dos takes: modelo** | *FLUX.2 klein 4B* (padrão), *FLUX.2 klein 9B*, *FLUX 3 klein*, *FIBO 2.0*, ou *9B onde os ficheiros dele estiverem instalados, senão 4B*. Só para imagens desenhadas neste PC. O 9B e o FLUX 3 nunca são instalados por você; o *FIBO 2.0* é uma opção de instalação (só para uso não comercial): veja [FLUX.2 klein 9B e FLUX 3 klein](#two-ways-to-draw-flux-2-klein-on-this-pc-or-an-external-llm) acima. Se o pedido não estiver lá, outro desenha, e Definições diz qual. |
| **Imagens dos takes: descritas por** | quem escreve o prompt de imagem, a partir do título do take, do estilo artístico abaixo, do estilo e da letra dele (até 50 linhas). *Gemma local se instalado, senão o próprio take* (padrão), seja quem for que desenhe. *Gemma local*: escrito neste PC; precisa da opção Rascunhos de letra. *A partir do próprio take*: sem LLM; uma descrição feita com o título, o estilo e as primeiras palavras do take, a mais rápida, e nada é enviado. Ou o *LLM externo*, uma requisição por imagem; quando ele não está disponível, ou você passa para LLMs locais na sessão, o Gemma as escreve no lugar se estiver instalado. |
| **Imagens dos takes: estilo artístico** | como a imagem deve parecer, dado ao LLM que escreve o prompt de imagem (esmaecido quando o take se descreve sozinho). Por padrão um design abstrato e surrealista no estilo das capas dos anos setenta e oitenta, sem texto nem pessoas. Quando introduz um estilo artístico personalizado, o briefing Hipgnosis integrado e as instruções de desgaste de capa de vinil são omitidos para que o seu estilo guie toda a imagem. Esvaziado, volta à predefinição. |
| **Imagens dos takes: seu próprio prompt** | palavras para o prompt de imagem de cada imagem, como *salt marsh, overcast*, até 512 caracteres. Vazio (padrão): nenhuma. |
| **Imagens dos takes: modo do seu próprio prompt** | como **seu próprio prompt** é usado: *Prefixo* (predefinição, colocado antes do prompt do LLM) ou *Substituir* (enviado diretamente para o modelo de imagem tal como escrito, ignorando o LLM, o estilo artístico e o desgaste). |
| **Imagens dos takes: título da música na imagem** | *Não* (padrão) ou *Sim*: o título da música é escrito em negrito na capa, em maiúsculas ou minúsculas, como você o digitou, mesmo quando é o nome de um artista (a imagem em si continua a ser descrita sem ele). Quase sempre a imagem é emoldurada por uma linha escura fina dentro de uma borda branca quebrada, como em muitas capas dos anos setenta, com o título centralizado em uma faixa mais larga em cima ou embaixo. Mais ou menos uma em cada cinco não tem borda: o título fica sobre a imagem, em um canto ou centralizado em cima ou embaixo, em uma cor apagada tirada da imagem, e pede-se ao LLM que deixe essa parte da imagem livre para ele. Tudo isso é sorteado para cada imagem. O FLUX.2 klein pode escrevê-lo com algum erro. Só quando um LLM escreve o prompt de imagem. |
| **Imagens dos takes: modelo de imagem** | qual dos modelos do provedor desenha. Só para imagens desenhadas pelo LLM externo (escolha-o em **Desenhado por**; esmaecido senão), e vazio para o habitual do provedor, que é quase sempre o que você quer. |

Então com o FLUX.2 klein instalado e os ajustes como vêm, as imagens são feitas inteiramente neste PC, mesmo
quando o LLM externo escreve suas letras: o Gemma escreve cada prompt de imagem onde os Rascunhos de letra estão instalados, e
sem ele a descrição é feita a partir do próprio take, sem LLM, o que não leva tempo. Escolha *O modelo de imagem do
LLM externo* para que o provedor as desenhe, ou ponha **descrito por** em *A partir do próprio take* para as
imagens mais rápidas, ou em *LLM externo* (uma requisição por imagem).

#### A imagem de um take no editor {#a-take-s-picture-in-the-editor}

O ícone **Imagem** na fileira de cima da janela do editor, ao lado dos outros botões do take, mostra a imagem com duas opções:

- **Fazer uma imagem nova** a refaz em segundo plano.
  - **Fazer uma imagem nova com um prompt novo**, ao lado aqui, sob a imagem inteira, no menu de imagem do visualizador e num cartão sem imagem, vem por predefinição em **Desenhar este prompt diretamente** (enviado diretamente para o modelo de imagem tal como escrito, ignorando o LLM, o estilo artístico e o prompt das Definições), com uma opção para alternar para **Usar como estilo artístico** (usado em vez de *Imagens dos takes: estilo artístico* das Definições só para esta imagem, deixando as Definições inalteradas).
- **Usar o fundo padrão** a tira para sempre: nenhuma imagem é feita de novo para aquele take, a menos que você peça. A imagem que tinha fica entre as capas anteriores do take, para poder ser recuperada.

Clique na imagem ali para vê-la inteira, tão grande quanto a janela permite; um clique em qualquer lugar ou Esc a guarda e deixa o editor como estava. A imagem inteira tem as mesmas duas opções embaixo: escolha ali **Fazer uma imagem nova** e a imagem continua à vista enquanto a nova é feita, com o que está a acontecer entre os botões, e então troca para a nova quando fica pronta.

No cartão de um take, o quadrado no canto superior esquerdo mostra a imagem quando você aponta para ele. Um take sem imagem oferece ali **Fazer uma imagem nova**, onde este PC pode fazer imagens.

#### O estúdio de artwork {#the-artwork-studio}

O estúdio de artwork dá forma à imagem de um take: a partir de quê é desenhada, o texto por cima, quem a desenha e as imagens anteriores do take. Abra-o com **A** num take escolhido, com **Estúdio de artwork (A)** no menu Imagem do editor ou com **Ajustar (A)** sob a imagem de um cartão. **A**, Esc, × ou um clique fora fecha-o. Se pôs texto na capa e não o guardou, pergunta antes. Esc numa caixa de texto só sai da caixa.

A imagem ocupa o meio da janela. Clique nela para a ver inteira; enquanto houver texto não guardado nela, a vista completa mostra-a como o estúdio. O selo ao lado do nome do take diz como está a capa: **Pronto** como foi feita ou carregada, **Editada** com texto guardado, **Herdada** do take que a contém, **Predefinido** para o fundo padrão, **Vazia** quando ainda não há nenhuma. No topo, **Carregar** faz de um ficheiro de imagem a capa, **Transferir** guarda a capa como a vê em PNG, e **Fundo padrão** tira a imagem do take.

O separador **Prompt** diz a partir de quê a imagem é desenhada, de uma de duas maneiras:

- **Guiado** monta o prompt por si:
  - **Estilo Hipgnosis padrão** desenha no estilo de capa de disco da aplicação, ou no seu se as Definições tiverem um (o separador mostra qual). Desligue-o para escrever **O seu estilo artístico**, ou deixe vazio e a imagem segue só a música.
  - **Deixar o título inspirar a imagem**, **Incluir o estilo da música** e **Incluir a letra** escolhem de que é feita a descrição.
  - **Indicações visuais adicionais** acrescenta detalhes seus: uma paleta, um ângulo de câmara, objetos.
  - **Rascunhar o prompt para revisar e editar** escreve o prompt sem desenhar e passa-o para Direto, para o mudar antes de desenhar.
- **Direto** envia o seu prompt ao modelo de imagem tal como está escrito. **Rascunhar a partir do take** escreve um para começar, **Carregar o último** traz de volta o prompt da imagem atual, e **Limpar** esvazia a caixa. Cada um pode ser desfeito.

Por baixo de ambos, **Letreiro do modelo de imagem** pede ao modelo que desenhe um título na imagem, onde escolher, com as palavras que der. O modelo desenha as letras, por isso podem sair com erros: para palavras exatas, use o separador Texto. **Desgaste da capa** dá à imagem o aspeto de uma capa de disco gasta. Guiado tem também **Auto**, gasta quando a música soa a disco antigo; Direto só tem Desligado e Ligado, já que o seu prompt é usado tal como está escrito.

O separador **Texto** põe texto sobre a imagem sem a desenhar de novo. Os separadores guardam o **Título** e a linha **Artista**, e **+** adiciona mais linhas; dê a cada uma tipo de letra, tamanho, espaçamento, cor, sombra, contorno e fundo. Os **Layouts rápidos** põem as duas linhas por si (Clássico, Faixa da capa, Mínimo; Limpar tira o texto), cada um pode ser desfeito, e um layout a que volta está como o deixou. Uma linha Título ou Artista vazia oferece o título do take ou o último artista que escreveu; clique nela para o usar e edite a partir daí. Arraste o texto sobre a imagem, ou escolha um dos nove pontos de ancoragem. **Borda da capa** emoldura a imagem numa capa branco-sujo dos anos 70 ou numa moldura escura de galeria. Por cima da imagem, **Com texto** e **Imagem limpa** alternam entre as duas. Cada alteração vai para a capa assim que a faz; a imagem limpa e o layout são guardados, por isso o texto pode ser mudado de novo ou tirado com **Voltar à imagem limpa**. Num take sem imagem, o texto fica guardado como layout e vai para a imagem quando uma é criada ou carregada. Em **Imagem limpa**, **Transferir** guarda a imagem sem o texto. **Usar noutros takes…** põe este texto nos outros takes do espaço que marcares, cada um com o próprio título. Os takes desmarcados perdem o texto, depois de uma confirmação; **Todos** e **Nenhum** marcam ou desmarcam todos.

Uma imagem nova recebe o texto que tinha no estúdio; apague-o no separador Texto para manter a imagem sem texto.

O separador **Modelo** escolhe quem escreve o prompt e quem desenha, para esta imagem: **Redator de prompts (LLM)**, **Gerador de imagens**, o modelo de desenho local ou o modelo de imagem externo, e uma **Seed**. Uma seed que escrever vale para cada imagem até a apagar: o mesmo prompt dá então a mesma imagem, como lembra a linha sob **Gerar artwork**. **Última** volta a pôr a seed da imagem atual. **Cortar a borda branca lisa** tira margens brancas uniformes de um recorte. **Tornar isto o padrão para todos os takes** guarda nas Definições o redator de prompts, o gerador de imagens e os modelos.

**Gerar artwork** desenha uma imagem nova com tudo isto. Quando nada pode desenhar, a linha por baixo diz porquê.

**Capas anteriores**, em baixo, guarda as imagens anteriores do take, a mais recente primeiro. Aponte para uma para a ver maior, e clique nela para voltar a fazer dela a capa: a que substitui junta-se às outras, com o texto guardado ainda editável. O × remove uma, com alguns segundos para desfazer. São guardadas até doze; para além disso, a mais antiga sai. Uma imagem nova, um carregamento, uma capa restaurada e **Fundo padrão** guardam todos aqui a capa que substituem.

### Comparar takes {#comparing-takes}

Marque de dois a seis takes e prima **Comparar** (aparece ao lado de Selecionar tudo assim que dois estão marcados, e espera os takes ainda a renderizar). Os takes se empilham numa janela numa posição partilhada:

- Prima **1** a **6**, ou clique num, para trocar: ele continua do mesmo momento da música, a tocar ou em pausa.
- A **barra de espaço** toca e pausa, e as setas andam 5 segundos.
- A estrela marca o que você prefere.
- **Igualar o volume** abaixa os takes mais altos ao nível do mais baixo, já que um take mais alto tende a parecer melhor.
- **Ocultar nomes** embaralha os takes e os chama de Take A, B, C para uma escuta às cegas.
- Cada take é carregado inteiro antes de **Tocar** ficar pronto, por isso a troca é instantânea, sem pausa.

### O player {#the-player}

A barra do leitor permanece visível na parte inferior na biblioteca, playlists, no editor e no Jam — abrir ou fechar o editor ou o Jam nunca interrompe a reprodução. Clique ou arraste na forma de onda para navegar. Anterior e próximo percorrem os cartões na ordem mostrada (ou os passes do histórico enquanto o Jam estiver aberto).

**Tocar durante a renderização.** Uma música nova, ou uma passagem do Jam, começa a tocar enquanto o resto ainda está a ser criado, pelo que pode parar a que não lhe agradar sem esperar pelo fim. Se outra coisa estiver a tocar, continua, e a música nova espera com **Tocar** no seu cartão. Pode navegar pela parte que já está pronta, e a duração é uma estimativa (~) até terminar. Desative em **Definições**, em **Áudio, takes e stems**. Uma voz gravada e a harmonia vocal entram no fim, por isso só as ouve quando a música estiver pronta.

**Ir para o que está a tocar.** Clicar na ligação do título no canto inferior esquerdo leva-o sempre diretamente ao take em reprodução no respetivo espaço (fechando o editor ou o Jam, se estiverem abertos) — ou reabre a página do Jam onde um passe em reprodução foi criado. Enquanto o áudio toca, a ligação pulsa suavemente para indicar que é clicável.

**Repetir um trecho.** Prima **A–B** no início de um trecho, como um refrão, e de novo no fim: o trecho fica sombreado na forma de onda e toca em ciclo. Prima **A–B** mais uma vez para o soltar. Outro take começa sem trecho marcado.

**C, J e A.** Com um take escolhido, **C**, **J** e **A** aparecem no canto inferior esquerdo ao lado de **?**, **M** e **V**: **C** liga ou desliga um clique de woodblock em direto com deteção de batidas sobre a reprodução (seguindo o tempo real das batidas do áudio na CPU, com **Volume da faixa de clique** de 20% a 200% em Definições, em Áudio, takes e stems), **J** abre o take no Jam e **A** no estúdio de arte, como as teclas. **C** acende enquanto o clique está ligado, **J** quando o take tem passagens do Jam, **A** quando tem imagem.

**Como soa o clique.** Todos os cliques soam iguais. **Acentos da faixa de clique**, no mesmo grupo de Definições, dá ao primeiro tempo de cada compasso um clique mais agudo; os compassos são encontrados sem conhecer a fórmula de compasso, pelo que podem cair no sítio errado. **Cliques por tempo** em dois acrescenta um clique a meio entre cada par de tempos, para uma canção lenta ou uma batida detetada a metade da velocidade. Os dois aplicam-se também a uma faixa de clique guardada.

**Fade-out no final.** Quando um take para de repente, carregue no botão de fade na ponta direita do leitor: o take faz fade-out nos últimos segundos, com a duração definida em Definições → Áudio, takes e stems (**Duração do fade-out final**). Abre-se uma pequena janela para mudar a duração, ou desmarque **Fade-out** para desligar. Cada take guarda o seu. Nada é gravado no áudio do take: ouve o fade ao tocar, e um ficheiro guardado como FLAC, WAV, MP3, vídeo ou para uma DAW tem-no.

| Tecla | Faz |
|---|---|
| Espaço | tocar ou pausar |
| Esquerda, Direita | voltar ou avançar cinco segundos |
| Shift+Esquerda, Shift+Direita | o take anterior ou próximo; na vista Playlists, a música anterior ou próxima da playlist |
| Cima, Baixo | volume |

As teclas de mídia do sistema também funcionam. As teclas próprias do take estão em [Atalhos de teclado](#hot-keys).

### O visualizador de áudio e a letra sincronizada {#the-audio-visualizer-and-synced-lyrics}

Clique em **Visualizador** na barra de transporte (ou **V**) para abrir o palco do visualizador em ecrã inteiro.

O palco mostra visualizações de áudio em tempo real sincronizadas com a reprodução:

- **Modos do visualizador:** escolha entre doze visualizadores na barra de cima:
  - *Yeufonic:* o próprio logotipo, a respirar — o ladrilho brilha com os graves e se expande com a batida, cada braço do diapasão é um medidor com a metade dele do espectro, e o ponto verde acende com a batida.
  - *Fita de onda:* duas fitas harmónicas flutuantes que reagem ao som.
  - *Aurora boreal:* cortinas ondulantes de aurora etérea que reagem aos médios e agudos.
  - *Nebulosa cósmica:* um campo de estrelas e uma nebulosa de partículas interestelares que gira e pulsa no ritmo.
  - *Caleidoscópio:* simetrias geométricas radiais que pulsam com o andamento.
  - *Grelha neon:* um plano em wireframe synthwave retrofuturista em perspectiva que ondula com as linhas de baixo.
  - *Distorção líquida:* uma superfície fluida deslocada por ondas harmónicas.
  - *Enxame de partículas:* aglomerados de partículas gravitacionais que se dispersam com as batidas de percussão.
  - *Barras de espectro hi-fi:* um analisador de espectro multibanda com picos flutuantes que caem.
  - *Arte:* a imagem do take, grande, com o título embaixo, sobre uma cópia desfocada de si mesma que se move com a música. Um take sem imagem mostra a cena Yeufonic até que uma seja feita.
  - *Vídeo:* o [clipe](#music-videos) do take, quando ele tem um. Uma barra embaixo mostra em que ponto está; clique nela para pular para lá.
  - *Nenhum:* só a imagem do take, parada, sobre um fundo escuro, ou o símbolo do Yeufonic quando não há imagem. Nada se mexe: para um computador a que as outras cenas custam.
- **Atrás das cenas:** as cenas Arte, Yeufonic, Mandala, Grelha, Líquido e Barras tocam sobre a imagem do take, que se move suavemente com a música, quando o take tem uma. Por cima também pode se mover algo, nas cores da imagem: *Respiração* (só a imagem), *Raios de luz* a girar a partir do centro, *Ondulações* lançadas com a batida, *Cor à deriva*, *Profundidade* (mais cópias da imagem a girar umas contra as outras) ou um *Halo espectral*. Cada cena começa com o seu (cor à deriva atrás de Arte, o halo atrás de Mandala, raios atrás de Grelha, ondulações atrás de Líquido, só a imagem atrás de Yeufonic e Barras); prima **B** para percorrê-los, e a cena lembra sua escolha.
- **A forma de onda:** sob as cenas Yeufonic e Arte, a forma de onda do take mostra quanto da música já tocou; clique nela para pular para lá.
- **Arte e dinâmica do vinil:** mostra a capa do take no estilo Hipgnosis em uma capa 3D interativa que se inclina e gira com o ponteiro. Um disco de vinil realista gira a 33⅓ RPM e sai da capa com as batidas de baixo, com um brilho holográfico e anéis de onda de choque que reagem ao ritmo. Mude de modo com o botão **Capa**: *Capa*, *Aura* (fundo desfocado) ou *Desligado*.
- **Uma imagem nova:** clicar no botão de imagem no canto superior direito, em cada cena, abre um menu com as mesmas três opções da vista completa (**Fazer uma imagem nova**, **Fazer uma imagem nova com um prompt novo** e **Usar o fundo padrão**). Mostra o estado em tempo real enquanto gera, pulsa até a nova imagem assumir, funciona em ecrã inteiro e limpa de imediato a arte ao repor o fundo padrão.
- **Letra na ecrã:** prima **Shift+L** ou clique em **Letra** para mostrar ou esconder o painel de letra independente e rolável. Arraste-o pela barra de cima para tirá-lo do caminho; ele fica onde você o puser, e um clique duplo na barra o devolve ao lugar.
- **Fita do miniplayer:** enquanto o visualizador completo está fechado, um minivisualizador reativo de onda dupla toca dentro da barra de transporte de baixo. Liga e desliga em **Definições → Aparência**.
- **Rack de masterização no visualizador:** prima **M** a qualquer momento dentro do visualizador para abrir ou fechar o rack de masterização sobre o palco; premir **Escape** fecha o rack antes de fechar o visualizador.
- **Visualizador Karaoke e painel de letras sincronizadas:** escolha **Karaoke** na barra superior para um palco de 3 linhas com entrada e saída suaves na linha ativa, barra de progresso e contagem decrescente de 4 pontos. Funciona tanto em bases de karaoke como em músicas e covers com voz. Clique em **Sincronizar com o áudio** na barra superior direita (ou na barra de **Letra** da página **Editar**) para alinhar forçadamente a letra diretamente à forma de onda vocal em mais de 1130 idiomas (pedindo primeiro confirmação antes de transferir o modelo MMS-FA de 1,2 GB se ainda não estiver instalado); se um take tiver letra e partitura mas ainda não tiver temporização sincronizada, um botão **Associar letra** no próprio ecrã faz o alinhamento em segundo plano. Quando existe uma voz guia (de um take de karaoke promovido a partir de stems, ao ouvir um stem `instruments` ou da voz original de um cover karaoke), surge um botão **Voz guia** na barra superior direita com um fader de equilíbrio de mesa de mistura ao passar o cursor (33% por predefinição, duplo clique para repor) para misturar a voz original como referência ao cantar. Nas outras cenas, o painel flutuante de **Letra** também destaca e segue o canto automaticamente.

### Playlists e curtidas {#playlists-liked-songs}

Clique em **Playlists** na barra de cima para passar para a vista Playlists.

- **Layout em duas colunas:** a coluna da esquerda lista suas playlists junto com as playlists de sistema fixadas, **Curtidas** e, depois de configurar os videoclipes, **Vídeos**, com o total de músicas. A coluna principal mostra o cabeçalho da playlist ativa (capa em alta resolução, título, descrição, total de músicas e duração) e a tabela de faixas.
- **Sincronização automática das curtidas:** qualquer take marcado com estrela na biblioteca, em qualquer espaço, aparece automaticamente na playlist de curtidas. Tirar a estrela o remove dela.
- **Vídeos:** todo take com um [clipe](#music-videos) está na playlist **Vídeos**, que toca os próprios vídeos. Arraste a borda da imagem para aumentá-la ou diminuí-la, e prima **V** para continuar no visualizador do mesmo ponto.
- **Adicionar a uma playlist:** prima **P** ou clique no ícone **Playlist** de qualquer cartão para abrir o seletor de playlists, marcar ou desmarcar a participação em playlists, ou criar uma nova. **Esc** fecha o seletor.
- **Ordenação e busca interativas:** clique em um cabeçalho de coluna (**Título**, **Duração** ou **Incluída**) para ordenar com indicador de direção e inverter a ordem com um clique, e filtre as faixas com a caixa de busca ao lado de **Aleatório**.
- **Ir ao espaço na biblioteca:** clique no título de uma música na tabela de faixas para passar de imediato para a vista Biblioteca, abrir o espaço onde esse take vive e destacar o cartão dele.
- **Atalhos nas playlists:** os atalhos próprios dos takes são ignorados na vista Playlists para evitar mudanças acidentais, exceto **M** (rack de masterização), que age sobre a faixa que está a tocar ou carregada, além dos controles de transporte habituais (**Espaço**, setas, **?** e **L**).
- **Reprodução contínua e aleatória:** clique em **Tocar** no cabeçalho da playlist para ouvir a partir da faixa 1, ou em **Aleatório** para uma ordem aleatória. A reprodução passa automaticamente para a próxima faixa da playlist quando cada música termina.

### Janelas de ambiente de trabalho {#desktop-windows}

Cada editor, estúdio e diálogo utilitário (Editor, Editor de partitura, Jam, Estúdio de artwork, Refinar, Gravador, Rack de masterização, Construtor de temas personalizados, Registos do sistema, Definições, Armazenamento e mais) comporta-se como uma janela flutuante de ambiente de trabalho acima da barra persistente do leitor:

- **Mover e redimensionar:** arraste qualquer janela pela barra de título superior destacada, ou redimensione-a a partir de qualquer uma das oito extremidades e cantos. As áreas de trabalho com várias colunas reorganizam-se automaticamente quando ficam mais estreitas.
- **Encaixar e maximizar:** arraste uma janela para a margem esquerda ou direita do ecrã para a encaixar em meia largura, arraste-a para a margem superior (ou faça duplo clique na barra de título) para a maximizar acima do leitor, e afaste uma janela maximizada ou encaixada para restaurar o tamanho anterior.
- **Controlos de janela uniformes:** cada janela tem três botões circulares no canto superior direito: **Minimizar** (`-` âmbar), **Maximizar / Restaurar** (`□` verde) e **Fechar** (`×` vermelho). Sempre que uma janela tiver sido movida ou redimensionada, aparece ao lado deles um pequeno ícone **Repor** para restaurar a colocação predefinida; as posições e tamanhos ficam memorizados automaticamente no armazenamento do navegador.
- **Alternância entre várias janelas:** várias janelas (como o **Refinar** e o **Rack de masterização**, ou o **Editor** e o **Editor de partitura**) podem ficar abertas em conjunto. Clicar em qualquer ponto de uma janela traz a mesma para a frente, e uma barra de alternância de janelas alinhada à esquerda aparece logo acima do leitor sempre que duas ou mais janelas estiverem abertas ou alguma estiver minimizada (clique num separador em segundo plano ou minimizado para o trazer para a frente, ou clique no separador ativo para o minimizar). Premir **M**, **R**, **J**, **A** ou **L** (ou clicar no botão correspondente na barra do leitor) traz primeiro para a frente uma janela já aberta em segundo plano e fecha-a quando premido novamente enquanto estiver à frente.

### Atalhos de teclado {#hot-keys}

Na página principal, teclas simples agem sobre o **take escolhido**: o do painel esquerdo. Clique no cartão dele para
escolhê-lo. Cada tecla faz o que o botão dela faz, então uma tecla que excluiria pergunta antes, e um take
que não pode fazer o que uma tecla pede (Variações em um take sem partitura, por exemplo) deixa uma linha na barra
de status a dizer por quê.

| Tecla | Faz |
|---|---|
| Espaço | tocar ou pausar |
| Esquerda, Direita | voltar ou avançar cinco segundos |
| Shift+Esquerda, Shift+Direita | o take anterior ou próximo; na vista Playlists, a música anterior ou próxima da playlist |
| Cima, Baixo | volume |
| M | abrir o rack de masterização do take (funciona na biblioteca, nas playlists, no editor, no Jam e no visualizador); de novo para fechá-lo |
| E | abrir o take no editor |
| J | abrir o take no Jam |
| R | abrir o take no Refinar (traz o Refinar para a frente se estiver aberto atrás de outra janela, ou fecha-o quando estiver à frente) |
| A | abrir o estúdio de artwork do take; de novo para fechar |
| I | os detalhes do take: tudo com que ele foi feito, em palavras, com **Copiar** |
| N | normalizar o take, ou desfazer se estiver normalizado |
| V | abrir ou fechar o visualizador |
| Shift+V | Variações |
| T | Tentar mais |
| S | pôr ou tirar a estrela do take |
| P | adicionar o take a uma playlist |
| D | eliminar o take, depois de perguntar, como a lixeira dele |
| L | os registos; de novo para fechar |
| Shift+L | a letra no visualizador |
| B | no visualizador, o que se move atrás de uma cena sobre a imagem do take |
| F | ecrã inteiro |
| ? | mostrar ou esconder os atalhos; de novo para fechar |
| Escape | fechar a janela da frente: o rack de masterização (incluindo sobre o visualizador ou o editor), o visualizador, os registos, e depois o editor ou qualquer outra janela |

As teclas de letra não fazem nada enquanto você digita em uma caixa, enquanto há uma janela aberta na frente, ou com Ctrl,
Alt ou a tecla Windows ou Command premida, para que os atalhos do próprio navegador (Ctrl+L, Ctrl+S e os outros)
continuem a funcionar. A dica de um botão nomeia a tecla dele, como em **Variações (Shift+V)**. Prima **?** a qualquer momento para ver a lista de atalhos.

Tanto o editor como o Jam partilham o leitor inferior fixo: **Espaço**, as setas, **M** (Rack de masterização, que também funciona dentro do visualizador), **F** (ecrã inteiro), **V** (visualizador), **L** (registos) e **?** (atalhos) funcionam aí (inclusive com o rack de masterização aberto), enquanto outras teclas de letra específicas de takes ficam restritas à página principal e a escrita em caixas de texto nunca é afetada. No Jam, **Shift+Esquerda / Shift+Direita** percorre os passes no histórico. Com **Sync** ligado, **0** e **1-9** vão para o Seed e as passagens #1-#9, e **Shift+0-9** para as passagens #10-#19. O piano roll tem as próprias teclas: veja [O piano roll](#the-piano-roll).

---

## Definições {#settings}

Clique em **Yeufonic** no canto superior esquerdo. As definições são guardadas no servidor, então seguem você para qualquer
navegador e sobrevivem a uma reconstrução: o formato de áudio de saída para os stems e para guardar um take, o
modelo de separação, onde os stems são escritos, se os checkpoints de treinamento são mantidos, e como se
verifica que os instrumentais não cantam.

### Armazenamento {#storage}

**Definições → Armazenamento** mostra para onde vai o espaço em disco do Yeufonic e deixa você recuperar parte dele. Treinar um
corpus deixa muitos ficheiros que não serão mais necessários: cópias feitas para o motor enquanto as músicas eram analisadas,
o conjunto de treinamento (cada música reescrita como FLAC sem perdas, maior que o original), e os checkpoints
guardados no caminho. A janela lista cada um com o tamanho, **o que é** e **o que custa
removê-lo**, e remove só o que você marcar, depois de uma última confirmação. **Marcar os que não custam nada** marca
as cópias que simplesmente são refeitas quando necessário.

As músicas analisadas daqui em diante guardam a voz separada como FLAC, o mesmo áudio em mais ou menos metade do espaço. A
janela pode **converter as vozes WAV que você já tem**: cada uma é convertida, verificada para decodificar exatamente no mesmo
áudio, e só então o WAV é removido. Roda em segundo plano e pode ser interrompido.

Os checkpoints de treinamento merecem uma segunda olhada antes de saírem: cada um é uma entrada da lista de LoRAs de estilo que
você pode escolher para takes novos, então remover os checkpoints de um corpus tira essas entradas da lista para sempre. O
LoRA concluído fica e continua a funcionar. O conjunto de treinamento de um corpus é diferente: removê-lo deixa o LoRA e os
checkpoints dele na lista, e só treinar esse corpus de novo precisa dele.

**Videoclipes** lista cada vídeo de cada take, os maiores primeiro, com o tamanho do vídeo e dos planos dele. Marque os que quiser, ou prima **Marcar os que não estão em uso**, e depois **Remover os vídeos**, ou **Remover os planos deles** para manter os vídeos. Um vídeo continua a tocar sem os planos, mas estes já não podem ser mudados um a um. Um vídeo pronto só é removido se o remover. A lista acima oferece os planos de todos os vídeos prontos de uma vez, o que os vídeos não terminados deixaram e as imagens desenhadas para cenas que já nenhum take usa.

Seus takes, músicas, LoRAs concluídos e modelos nunca aparecem para remoção. As metades de vocal e acompanhamento antes da mistura guardadas para os takes com voz gravada (usadas pelo barramento Vocal do rack de masterização) podem ser recuperadas aqui sem afetar os seus takes guardados nem as exportações com harmonia vocal. Tudo o que pertence a um corpus que está a ser
treinado, exportado ou analisado aparece esmaecido e não pode ser tocado até terminar.

Abaixo, **Arrumar automaticamente** escolhe o que o Yeufonic remove por você: as cópias de trabalho de cada música
quando a análise dela termina (ligado por padrão), o conjunto de treinamento quando um LoRA foi treinado (desligado por padrão; o corpus
então precisa de outro **Exportar** antes de poder treinar de novo), e os checkpoints de treinamento (mantidos por padrão).

As imagens e o cache de build do Docker ficam fora do Yeufonic e não são cobertos aqui; `docker system df` os mostra.

### O modelo YuE2 {#the-yue2-model}

O YuE2 vem em dois tamanhos, e uma instalação tem um: **qualidade total**, que recomendamos, ou **pouca
memória**, uma cópia menor para placas gráficas com pouca memória de vídeo. **Sobre**, no mesmo menu,
diz qual você tem. Ele é escolhido ao instalar o Yeufonic, não aqui:

- **No Windows**, rode o instalador de novo. A página de componentes dele oferece os dois tamanhos e marca os
  já transferidos. Trocar transfere o outro na primeira vez e mantém os dois, então voltar
  não baixa nada.
- **Com Docker**, `sh scripts/fetch-models.sh` transfere o de qualidade total e
  `sh scripts/fetch-models.sh --int8` o de pouca memória. Com os dois ficheiros em `models/checkpoints`, o
  app usa o de qualidade total a menos que `YUE2_CHECKPOINT=int8` esteja em `.env`.
- **No Linux (nativo, sem Docker)**, execute `yeufonic setup` novamente (ou `yeufonic setup --int8` / `--bf16`, ou `--cpp-model bf16` com yue2.cpp).

Experimente o de pouca memória se os renders estiverem muito lentos ou o motor ficar sem memória de GPU. Treinar um LoRA funciona
com os dois tamanhos de modelo. O ajuste **Treino com o modelo de pouca memória (int8)** escolhe qual: desligado, o treinamento usa
o modelo de qualidade total; ligado, usa o modelo com que a aplicação renderiza. Começa ligado quando só o modelo de pouca
memória está instalado. O README no GitHub tem uma secção, *Choosing a model size*, com o que esperar de cada um.

O Yeufonic também pode usar o motor **yue2.cpp** em vez do ComfyUI, para placas gráficas com menos memória,
escolhido na configuração: na página de componentes do instalador do Windows, ou com Docker por
`sh scripts/fetch-models.sh --cpp`. **Sobre** diz que motor está a rodar, e o cartão de um take qual motor o renderizou. Ele faz músicas, covers e
instrumentais e transcreve gravações, com seus LoRAs de estilo; o Gemma pode rascunhar letras e descrever imagens
ao lado dele (com Docker, `--gemma`), e o FLUX.2 klein desenhá-las (`--pictures`). Treinar precisa do motor
ComfyUI: com o yue2.cpp os corpus e o treinamento não são oferecidos. A página
[Choosing an engine](https://github.com/yeufonic/yeufonic/blob/main/docs/ENGINES.md) no GitHub tem a
lista completa, e como trocar.

**Procurar uma versão nova** é a única coisa aqui que usa a internet por conta própria: a cada
quatro horas a aplicação pergunta ao yeufonic.com se saiu uma versão mais nova, e avisa com uma pílula ao lado da
versão no canto superior direito. Essa pílula dá o instalador, ou, para uma cópia Docker, os dois comandos
que a atualizam. É uma requisição e nada mais sai do computador; **Não verificar** a
desliga. **Procurar atualizações** no menu pergunta de imediato, esteja isto ligado ou não, e responde no
menu: que versão você tem, e se é a mais recente.

Quando há uma mais nova, o menu oferece **Obter x.y.z**, que transfere o instalador em uma instalação Windows ou põe os dois comandos na área de transferência para uma cópia Docker.

**Tema** define a aparência da aplicação. Muda na hora, e cada navegador lembra, para a página abrir com ele.

| Tema | Aparência |
|---|---|
| **Estúdio** | A predefinição. Um escuro quente com âmbar. |
| **Escuro** | A aparência escura própria da aplicação. |
| **Claro** | Painéis claros; os painéis do rack de masterização são prata escovada, enquanto os botões, as janelas dos medidores e os mostradores mantêm o visual escuro do hardware. |
| **Igual ao computador** | Segue o claro ou escuro do seu sistema, e muda junto. |
| **Alto contraste** | Preto e branco, com contornos fortes. |

A janela de registos fica escura em todos os temas, como um terminal, e o rack de masterização também segue o tema.

**Estilo da interface** define o aspeto do editor e das páginas Corpus e Vozes, com qualquer tema:

- **Estúdio Ardósia** (a predefinição) dá a cada uma das três colunas do editor uma cor própria e mostra Corpus e Vozes como cartões com uma caixa de filtro: cada corpus com uma barra de quantas das suas músicas estão incluídas, cada voz marcada com a sua origem (gravada aqui, de um corpus ou importada) e se já está treinada.
- **Clássico** mantém o aspeto anterior da aplicação.

**Cor do fundo**, sob Tema, tinge a página atrás dos takes com uma cor que você escolher: marque **Tom**, depois
mova **Matiz** pela roda de cores e **Intensidade** de um véu leve a uma cor intensa. A página muda enquanto
você arrasta, e a escolha é guardada quando você solta. Os cartões dos takes, os painéis e as janelas mantêm as próprias
cores, e o tema de alto contraste continua preto.

**Temas personalizados**, sob Tema, abre o **Construtor de temas personalizados**: parta de qualquer tema integrado, ajuste individualmente as cores de superfície, destaque, texto, contorno e botão de reprodução (incluindo tons, sombras e gradientes de superfície por cor) e pré-visualize as alterações em tempo real nas vistas **Página principal**, **Editor** e **Jam**, a corresponder 1:1 aos modos Ardósia e Cor do fundo. Os temas personalizados guardados aparecem no seletor de Tema e podem ser exportados em JSON ou importados noutra instalação.

### LLM externo {#external-llm}

O Yeufonic pode escrever rascunhos de letra, transcrever gravações, marcar as secções das músicas e analisar os estilos dos corpus com um LLM externo em vez do modelo Gemma local.

Usar um LLM externo tem duas vantagens claras:
- **Poupa memória de GPU:** evita carregar o modelo Gemma 4 na VRAM da GPU (a poupar cerca de 8 GB de memória de vídeo), a deixar sua placa gráfica totalmente livre para o planeamento e o render de áudio do YuE2.
- **Rascunhos e análises mais ricos:** modelos grandes na nuvem costumam rascunhar letras com mais nuances e produzir tags de estilo detalhadas para seus corpus.

**Provedor recomendado:** recomendamos escolher um provedor de LLM externo cuja API não tenha cobrança, se você tiver um disponível — o **Google Gemini** é um bom exemplo. A API do Gemini (pelo Google AI Studio) oferece um nível gratuito generoso sem cobrança, suporta os endpoints padrão compatíveis com OpenAI (`https://generativelanguage.googleapis.com/v1beta/openai/`) e aceita áudio diretamente para transcrever gravações.

Se você usa uma API medida ou paga por token (como os níveis pagos da OpenAI ou da Anthropic), analisar um corpus inteiro com dezenas de músicas ou gerar descrições para muitos takes pode consumir rapidamente créditos de API ou acionar limites de gasto. Se uma API externa devolver um erro de cota ou de limite de taxa (HTTP 429), o Yeufonic mostra um aviso e deixa você passar para modelos locais pelo resto da sessão, para que os outros trabalhos continuem sem interrupção. Um provedor sem cobrança evita custos inesperados.

**Configurar:**
1. Abra **Yeufonic → Definições → LLM externo e letras**.
2. Ponha **LLM para escrever letras e tags de estilo** em **LLM externo (API compatível com OpenAI)**.
3. Digite a **URL da API**, a **chave de API** e o **modelo** do seu provedor (por exemplo, o modelo `gemini-2.5-flash` ou `gemini-1.5-flash` com a URL base compatível com OpenAI do Google Gemini `https://generativelanguage.googleapis.com/v1beta/openai/`).
4. Clique em **Testar a conexão com o LLM** para verificar suas credenciais.
5. Se o modelo escolhido aceita entrada de áudio (como o Gemini), você também pode pôr **Letra a partir de uma gravação** em **LLM externo** para que ele ouça as vozes separadas.

---

## Usar o Yeufonic a partir de um agente de IA (MCP) {#using-yeufonic-from-an-ai-agent-mcp}

O Yeufonic pode funcionar como **servidor MCP**. Isso permite que um agente de IA no mesmo computador, como o Claude Code ou o Cursor, o use por você:
pedir uma música, um cover ou um instrumental, esperar por ele, tocá-lo, tentá-lo de outro jeito, dar-lhe uma imagem, pô-lo em uma playlist e
arrumar a biblioteca, tudo com suas próprias palavras (“faça um instrumental EDM de um minuto no espaço EDM e toque”). O agente faz o que a página faz, pelos mesmos caminhos, então um take que ele começa é um
take comum na sua biblioteca.

### Configurar {#setting-it-up}

1. **Ligue.** Abra Definições e ponha **Servidor MCP** em **Ligado**. Vem desligado por padrão, porque uma requisição pode começar trabalho na GPU.
2. **Conecte seu agente** ao endereço da aplicação com `/mcp` no fim: o endereço em que você abre o Yeufonic, por exemplo
   `http://localhost:8090/mcp`. No Claude Code:

   ```
   claude mcp add --transport http yeufonic http://localhost:8090/mcp
   ```

   Outros clientes aceitam o mesmo endereço como servidor HTTP. Os que leem um ficheiro de configuração costumam querer algo como
   `{"mcpServers": {"yeufonic": {"url": "http://localhost:8090/mcp"}}}`. Não é preciso login nem chave.
3. **Peça.** Inicie seu agente a partir de qualquer pasta e descreva o que você quer.

**Que endereço?** É o endereço em que você abre o Yeufonic, com `/mcp` no fim.
- **Docker:** `http://localhost:8090/mcp`.
- **A instalação Windows:** a porta da aplicação está em `settings.ini` (`app_port`, 8090 a menos que você a tenha mudado, por exemplo para rodar ao lado de
  uma cópia Docker). Com `app_port = 8091` é `http://localhost:8091/mcp`.
- **Agente no WSL, app no Windows:** isso não conecta. A aplicação Windows só escuta no endereço de loopback do próprio Windows, que o WSL não consegue
  alcançar (Docker dentro do WSL funciona, porque também está no WSL). Rode o agente pelo Windows (PowerShell ou a versão Windows do
  seu agente), ou ligue a rede espelhada do WSL (`networkingMode=mirrored` sob `[wsl2]` em `.wslconfig`, e depois `wsl --shutdown`),
  que faz `localhost` ser o mesmo dos dois lados.

Se seu agente disser que o servidor **precisa de autenticação**, quase sempre é porque o ajuste ainda está desligado: ligue-o, e depois
reconecte o agente (no Claude Code, `/mcp`). Reconecte também depois de reiniciar o Yeufonic, porque um reinício corta a conexão.

### O que você pode pedir {#what-you-can-ask-for}

| Peça | O que acontece |
|---|---|
| “Liste meus últimos takes”, “mostre os takes do espaço EDM” | Lista os takes, os mais novos primeiro, com um id curto, quando cada um foi feito, a duração e o estilo |
| “Faça um instrumental de um minuto no estilo synthwave” | Planeja e renderiza um instrumental. Uma duração, um espaço e um [LoRA de estilo](#style-loras) podem ser nomeados |
| “Faça uma música no estilo folk com esta letra” | O mesmo para uma música, a partir da letra que você der |
| “…com harmonia ousada, interpretação controlada, em fá sustenido, a 100 BPM” | Qualquer ajuste de um take novo com os nomes que a página usa: [Harmonia](#harmony), [Variedade do plano](#plan-variety), a [interpretação](#interpretation), fixar tom e andamento, e para uma música **Seguir esta estrutura exatamente** e **As vozes seguem as indicações**. Se nada for dito, um take novo começa onde o da página começa: Variada e Ampla (Padrão para covers) |
| “Escreva uma letra sobre um comboio noturno, em tom falado” | O **Escrever letra** do próprio app, com as formas de música, linhas por secção e tons dele. O agente também pode escrever a letra por conta própria |
| “Faça um cover de *a gravação* no estilo jazz” | Faz um cover a partir de uma gravação que já está na sua biblioteca. Precisa de uma partitura (transcreva-a antes na aplicação). Sem letra sua, usa as palavras ouvidas na gravação |
| “Que vozes tenho?”, “canta com a minha voz Night Singer, um pouco mais grave” | Lista as suas vozes gravadas e faz uma música ou cover cantada com uma delas, ou volta a gerar um take com uma, com definições próprias para esse take (formante, mistura, semelhança e o resto), como as **definições** da voz no editor |
| «Põe uma terceira acima nos refrões», «…e um dobro no último» | **Harmonia vocal**: num take pronto, um take novo com as vozes, e o original fica como está; pedida com uma canção ou cover nova, ou ao renderizar, é acrescentada quando o take renderiza. As secções são nomeadas como a letra as nomeia («chorus 2»), ou pelo tipo para todas desse tipo |
| “Toque” | Abre o take no seu navegador, onde ele toca |
| “Ponha estrela nesse”, “chame de Sunrise”, “mova para o espaço Folk” | Põe estrela, renomeia ou move um take |
| “Renderize de novo com uma seed nova”, “pare isso” | Renderiza um take de novo, ou cancela um em andamento |
| “Me dê mais alguns como esse” | Renderiza o take de novo com seeds novas, como vários takes novos para ouvir juntos |
| “Cante de novo”, “tente em cada interpretação” | **Cantar de novo** (uma voz nova para a mesma partitura) ou **Variações** (a mesma partitura e seed, tocadas de cada jeito). As variações são guardadas dentro do take, como Tentar mais |
| “Faz um Jam: um som synthwave, um pouco mais rápido”, “transforma essa passagem numa música completa” | **Jam**: uma passagem curta do take com um som novo, mantendo melodia e acordes, guardada no espaço do Jam e listada com as outras passagens; com “um arranjo novo”, primeiro um plano novo; e uma passagem de que gostou tornada música completa com o seed dela, como take no espaço. Passagens feitas assim não aparecem no histórico de Rolls da janela do Jam |
| “Cante essa melodia com esta letra” | **Letra nova**: a mesma melodia, tom e andamento com outra letra, como take novo |
| “Faça um instrumental com ela” | A mesma partitura com a melodia em um instrumento e sem canto, como take novo |
| “Escreva um plano novo para ele, mais animado” | Um plano novo para um take que ainda não tem áudio (planeado sem render, ou cujo plano falhou). Um take com áudio não é tocado: peça um take novo em vez disso |
| “Tire o solto para fora” | **Tirar**: um take guardado dentro de outro vira um take próprio |
| “Dê uma imagem a ele” | Faz uma imagem nova para o take, como o botão **Imagem** do editor, e dá um link que a abre. Uma imagem desenhada neste computador espera até nenhuma música estar a ser feita |
| “Ponha os três melhores em uma playlist chamada Road trip” | Cria playlists, mostra o que elas têm, e adiciona ou remove takes. Pôr um take em **Curtidas** põe estrela nele |
| “Ache um estilo synthwave”, “guarde esse estilo como Night drive” | Busca entre seus estilos guardados e os embutidos, e guardada um estilo com um nome para o menu de estilos |
| “Crie um espaço chamado Drafts” | Cria um espaço novo para guardar takes |
| “Transcreva *a gravação*” | Transcreve uma gravação em partitura, para poder fazer um cover. Deixa em paz uma gravação que já tem partitura, a menos que pedido |
| “Separe isso em voz e instrumentos” | Separa um take pronto nas partes dele (quatro, seis, ou só voz e instrumentos) e dá um link para cada ficheiro e outro para o conjunto inteiro em zip |
| “Salve a receita desse take”, “…e o take junto, num zip MP3” | Dá a receita do take (o que o fez, não o áudio) para mostrar, mudar ou guardar como ficheiro, com links para transferi-la sozinha ou com o áudio num só zip |
| “Importe *Night Ferry.yeufonic.json* em Drafts e renderize” | Um take novo a partir de um ficheiro de take, com o plano, renderizado quando pedir. Diz quais LoRAs citados no ficheiro não estão instalados, e quando um cover chegou como música |
| “Importe de novo num estilo dream pop, mesma partitura e seed” | Muda a receita antes de importá-la, então só muda o que citar |
| “Qual motor fez esse take?”, “qual motor está a funcionar?” | Diz qual motor renderizou um take, e qual o Yeufonic usa agora (ComfyUI ou yue2.cpp) |
| “O Yeufonic está ocupado?” | Diz se o motor está pronto, o que está a rodar e com que progresso, o que espera, e se um LoRA está a ser treinado |
| “Elimine esse take” | Mostra o que sairia e pergunta antes; veja abaixo |

Fazer um take leva minutos. O agente o começa e espera, a informar o progresso, então você pode pedir a próxima coisa enquanto isso.

### Como pode ser: um exemplo {#how-it-can-work-an-example}

Uma conversa, de uma ideia a uma playlist. Você fala; o agente escolhe as ferramentas (a coluna do meio está aí só para mostrar o que
acontece) e diz o que voltou.

| Você diz | O agente | O que você recebe |
|---|---|---|
| “Escreva uma letra sobre a última noite de um faroleiro, estilo folk, forma de história. Depois faça uma música com ela em um espaço novo chamado Coast.” | `write_lyrics`, `create_space`, `make_song`, depois `wait_for_take` até terminar | A letra, intitulada *The Last Light*, mostrada a você; um espaço chamado Coast; uma música planeada e renderizada lá, com o progresso ao longo do caminho |
| “Toque.” | `get_take`, depois abre o `listen_url` dele | Toca no seu navegador |
| “Boa melodia. Tente mais solta e inquieta, e me dê uma sem canto.” | `make_variations` com solta e inquieta, `instrumental_from_take` | Dois takes dentro da música, e um instrumental ao lado dela |
| “Mostre o que temos.” | `list_takes` em Coast, e com `inside` para a música | Uma lista com um id curto para cada um, para você poder dizer “3f9a” em vez de um título |
| “Tire 3f9a para fora, ponha estrela e dê uma imagem.” | `take_out`, `star_take`, `make_picture` | O solto como take próprio, com estrela (então também nas curtidas), com um link para a imagem dele |
| “Ponha esse e o instrumental em uma playlist chamada Coast demos.” | `create_playlist`, `add_to_playlist` | Uma playlist com os dois |
| “Guarde o estilo como Coastal folk.” | `save_style` | **Coastal folk** no menu de estilos da aplicação, pronto para a próxima vez |
| “Agora um dueto: esta letra, com indicações [male voice] e [female voice], cada secção como está escrita.” | `make_song` com `follow_structure` (um plano novo, porque as secções mudam) | Uma música nova que planeia exatamente suas secções, em ordem, com cada linha indicada movida para onde essa voz canta |

Tudo o que ele fez está na biblioteca como se você tivesse feito na página: abra qualquer take no editor, masterize, ou continue de lá.
Quando uma etapa não pode ser feita, o agente recebe o motivo do próprio app (“this take is an instrumental already”, “nothing here can draw a
picture”) e o repassa, então você ouve a mesma resposta que a página daria.

### Tudo o que ele pode fazer {#everything-it-can-do}

Você não precisa destes nomes: pede com suas próprias palavras e o agente escolhe. Eles estão aqui para você ver o que existe, e para poder
dizer ao seu agente qual quer.

| Ferramenta | O que faz |
|---|---|
| `list_takes` | Lista os takes, os mais novos primeiro, opcionalmente só os que batem com algumas palavras, em um espaço nomeado, ou com estrela. Mostra um id curto |
| `get_take` | Um take completo: como foi feito, o estado, qualquer erro e, quando tem áudio, um link que o toca. Pode incluir a partitura |
| `wait_for_take` | Espera (até mais ou menos um minuto por vez) um take que está a ser feito, e diz se terminou |
| `make_instrumental` | Planeja e renderiza um instrumental a partir de um estilo, com uma duração, um espaço e um LoRA de estilo se você os nomear, e secções se você as der |
| `make_song` | O mesmo para uma música, a partir de uma letra |
| `make_cover` | Um cover a partir de uma gravação da biblioteca, com a partitura dela e, a menos que você dê outras, a letra dela |
| `try_more` | Vários takes a mais a partir de um existente, com seeds novas |
| `sing_again` | A mesma partitura cantada de novo com uma seed nova: uma voz nova, como take novo |
| `make_variations` | A mesma partitura e seed em cada interpretação nomeada (ou em todas), guardadas dentro do take |
| `jam_roll` | Uma passagem curta do Jam de um take com um som novo, mantendo melodia e acordes (ou primeiro com um plano novo), no espaço do Jam; ou, a partir de uma passagem, a música completa com o seed dela como take no espaço |
| `list_jam_passes` | As passagens do Jam, da mais recente, com o espaço de onde veio cada Jam |
| `new_words` | A mesma partitura cantada com outra letra, como take novo |
| `instrumental_from_take` | A mesma partitura como instrumental, como take novo |
| `replan_take` | Um plano novo para um take sem áudio, opcionalmente com outra Harmonia, Variedade do plano, tom ou andamento |
| `take_out` | Transforma um take guardado dentro de outro em um take próprio |
| `write_lyrics` | Uma letra a partir de um pedido, com uma forma e um tom de música, escrita como Escrever letra faz na página |
| `render_take` | Renderiza um take planeado, ou renderiza de novo um pronto (com uma seed nova se pedido) |
| `cancel_take` | Para um take na fila ou em andamento |
| `make_stems`, `get_stems` | Separa um take em partes, e depois lista as partes com um link para cada uma e para o conjunto inteiro em zip |
| `list_recordings`, `transcribe_recording` | Mostra as gravações da biblioteca e se cada uma tem partitura; transcreve a que não tem |
| `list_style_loras` | Os LoRAs de estilo instalados, com as palavras-gatilho e as forças guardadas com eles |
| `list_voices` | As suas vozes gravadas, se cada uma está pronta e as suas predefinições. `make_song`, `make_cover` e `render_take` recebem uma pelo nome, com definições próprias para esse take; `get_take` diz que voz cantou um take |
| `add_vocal_harmony` | Vozes de harmonia nas secções nomeadas de um take pronto, como take novo. `make_song`, `make_cover` e `render_take` aceitam `vocal_harmony` para as acrescentar ao renderizar; `get_take` lista as secções de um take e a harmonia que tem |
| `list_spaces`, `move_take`, `create_space` | Os espaços e o que cada um contém; move um take para outro; cria um espaço novo |
| `list_playlists`, `create_playlist`, `add_to_playlist`, `remove_from_playlist` | As playlists e os takes de uma; cria uma; põe ou tira takes |
| `make_picture` | Uma imagem nova para um take, com um link que a abre. `get_take` também dá o link para a imagem de um take |
| `list_styles`, `save_style` | Seus estilos guardados e os embutidos, buscados por palavras; guardada um estilo com um nome |
| `star_take`, `rename_take` | Põe ou tira a estrela de um take; muda o título dele |
| `delete_take` | Exclui um take para sempre, depois de mostrá-lo a você e receber seu ok |
| `save_take_recipe` | A receita de um take, com links para transferi-la sozinha ou com o áudio num só zip, no formato pedido |
| `import_take` | Um take novo a partir de uma receita, num espaço se citado, pronto para renderizar; diz quais LoRAs não estão instalados e quando um cover chegou como música |
| `status` | Se o motor está pronto, o que roda e o que espera, e se um LoRA está a ser treinado; diz qual motor está em uso (ComfyUI ou yue2.cpp) |

### Ideias de uso {#ideas-for-using-it}

- **Um lote de ideias, e depois escolher.** “Faça cinco instrumentais EDM de um minuto em estilos diferentes, no espaço EDM.” Ele os começa um depois
  do outro e avisa à medida que cada um termina. Você ouve, e então diz “ponha estrela no segundo e no quarto e elimine o resto”.
- **Iterar sobre uma ideia.** “Faça um instrumental em um estilo de sintetizador sonhador e toque”, depois “agora o mesmo com mais bateria”, e
  “me dê mais quatro como o segundo”. O agente acompanha qual take é qual, então você pode falar deles pela posição ou
  pelo que disse sobre eles.
- **Covers sem ficar a clicar.** “Transcreva *a demo*, e depois faça três covers: folk, synthwave e jazz.” Ele transcreve
  primeiro a gravação se ela não tiver partitura, e depois faz os covers no espaço que você nomear.
- **Trabalhar com um LoRA.** “Liste meus LoRAs de estilo, e depois faça um instrumental com o de jazz.” A palavra-gatilho e as forças guardadas são
  cuidadas por você, coisa fácil de errar à mão.
- **Letra do agente, ou da aplicação.** O agente pode escrever a letra por conta própria: “Escreva uma letra sobre um comboio noturno e faça uma música
  com ela no estilo folk.” O Yeufonic só vê a letra pronta. Ou peça a da aplicação: “use o autor de letras do Yeufonic, forma hip-hop,
  tom falado”, que a escreve como **Escrever letra** faz na página e a devolve para uma música.
- **Mesma melodia, outra letra.** “Cante isso de novo com esta letra para o segundo verso”: `new_words` mantém a melodia, o tom e o andamento,
  onde uma música nova a partir da letra escreveria uma melodia nova.
- **Comparar ajustes.** “Faça a mesma música duas vezes, uma com harmonia Familiar e outra com Aventureira, com a mesma seed”, e depois
  “agora dê à melhor cada interpretação”. Os ajustes são pedidos pelo nome, então você pode montar um pequeno teste em uma frase.
- **Playlists a partir da audição.** “Ponha todos os takes com estrela desta semana em uma playlist chamada Week 43”, ou “tire os instrumentais de
  Road trip”. Curtidas são os takes com estrela, então a estrela e as curtidas são sempre a mesma lista.
- **Stems para um lote inteiro.** “Separe meus cinco takes mais novos em voz e instrumentos e me dê os links.” Eles entram na fila um atrás
  do outro, e atrás de qualquer render que a GPU esteja a rodar.
- **Arrumar a biblioteca.** “Ache os takes com o mesmo título, me diga qual é o mais novo, e elimine os mais antigos”, ou “mova tudo
  o que eu fiz hoje para um espaço chamado Drafts”. Ele trabalha com ids e pergunta antes de eliminar.
- **Verificar antes de um trabalho longo.** “O Yeufonic está ocupado?” antes de pôr na fila um render longo ou um lote, para não ficar atrás de um treinamento.
- **Parte de uma tarefa maior.** Como é uma ferramenta que o agente pode chamar, pode fazer parte de algo maior: fazer uma faixa para um vídeo e
  escrever a nota que a acompanha, ou montar um lote do tamanho de uma playlist e nomear os takes por uma lista.

O agente não consegue ouvir um take, então não pode julgar como ele soa: você ouve, e ele faz o trabalho pesado. Também não é um
atalho para pular o motor: a GPU continua a fazer um trabalho por vez, então um lote grande é uma fila longa.
- **Partilhar um take.** “Salve meu take com estrela com sua receita num zip FLAC” dá um ficheiro que outra pessoa pode ouvir e refazer:
  pede ao seu agente para “importar este ficheiro de take e renderizar”. Ou “importe de novo com o LoRA de jazz, mesma partitura e
  seed”, para ouvir o mesmo plano de outra maneira.

### Vale saber {#things-to-know}

- **Takes podem compartilhar título,** então o agente trabalha com o **id** de um take e mostra um curto (a coluna `short_id`) quando lista takes.
  Você pode nomear um take pelo começo do id dele, quatro caracteres ou mais, desde que só um take comece assim. Se forem dois, ele avisa
  e pede mais.
- **Eliminar pergunta duas vezes.** O agente mostra primeiro o que excluiria, inclusive qualquer outro take com o mesmo título, e só exclui
  quando você diz sim. Um take com estrela precisa que você diga explicitamente. Um take eliminado, com o áudio dele, não pode ser recuperado.
- **Espaços e LoRAs de estilo são nomeados,** não numerados: “no espaço EDM”, “com o LoRA de jazz”. Um nome que não bate com nada recebe a lista
  do que existe, e nada é criado. A palavra-gatilho de um LoRA é acrescentada ao estilo por você, já que um LoRA faz muito pouco sem ela.
- **Um take novo começa onde o da página começa:** Harmonia em Variada e a interpretação Ampla para músicas e instrumentais (Padrão para covers), a menos que você nomeie outras. Em um motor
  sem o nó de harmonia ele começa em Familiar, já que a Harmonia não pode subir mais ali.
- **Imagens e letras esperam a vez.** Uma imagem desenhada ou descrita neste computador espera até nenhuma música estar a ser feita, e letras
  escritas neste computador entram na fila com o resto do trabalho de GPU, então o agente pode dizer “ainda está a ser feito” e olhar de novo depois.
- **Um instrumental é sempre planeado com uma estrutura com tempos,** calculada a partir da duração que você pede (cerca de dois minutos e meio
  se você não disser nada). Sem tempos, o planeador escreve planos longos demais para usar. Nomeie suas próprias secções e elas são usadas como estão.
- **Só neste computador.** As mesmas verificações de nome de host e de origem da página se aplicam, e não há login, então desligue o ajuste
  quando não o estiver a usar, e não exponha a porta a uma rede em que você não confia.

## Registos do sistema {#system-logs}

A aplicação escreve um registo consolidado em tempo real de cada ação importante — planeamento de partitura, render, transcrição de áudio, separação de stems e treinamento de LoRA — com os prefixos `INFO`, `WARN` e `ERROR`.

- **Console no navegador:** clique no botão **Registos** da barra de cima (ou prima **L**) para abrir um console flutuante, que pode ser arrastado e redimensionado. Ele fica aberto sem bloquear a página, o que deixa você pôr takes na fila e acompanhar a geração em tempo real.
- **Janela separada:** clique em **↗ Destacar** no cabeçalho do console (ou vá direto a `/logs`) para abrir uma janela dedicada aos registos.
- **No terminal:** os registos giram automaticamente em `data/logs/yeufonic.log` no host, onde você pode acompanhá-los ao vivo:
  ```bash
  tail -f data/logs/yeufonic.log
  ```

## A página do próprio motor {#the-engine-s-own-page}

O motor é o ComfyUI (a menos que esta instalação use o yue2.cpp, cuja página é uma simples bancada de testes), e a interface própria dele é acessível: <http://localhost:8189> com Docker, ou
<http://localhost:8188> com a instalação Windows (o `engine_port` em `settings.ini`). Ela só responde
nesta máquina, sem login.

- **É o mesmo motor e a mesma GPU da aplicação.** Um trabalho rodado ali aparece na fila da aplicação como vindo
  de fora, e os trabalhos do próprio app esperam por ele.
- **O histórico dele mostra cada grafo que a aplicação enviou**: o plano, o render e as transcrições, com
  cada ajuste como o motor o recebeu. É um bom lugar para ver exatamente a partir do que um
  take foi feito.

---

<a id="native-linux"></a>

## Linux nativo {#native-linux}

Num PC Linux com placa gráfica NVIDIA (`x86_64`, glibc 2.28 ou mais recente), o Yeufonic instala-se e funciona sem
Docker nem `sudo`. Tudo fica numa pasta, `~/.local/share/yeufonic`, com o comando `yeufonic` em `~/.local/bin`.

**Instalar:** descarregue `yeufonic-<version>-linux-x86_64.run` da [versão mais recente](https://github.com/yeufonic/yeufonic/releases/latest) e execute-o.
Verifica o PC e depois pergunta que motor, que tamanho de modelo e que complementos quer:

```sh
chmod +x yeufonic-<version>-linux-x86_64.run
./yeufonic-<version>-linux-x86_64.run
```

- **Atualizar:** descarregue o `.run` mais recente e execute-o da mesma forma. A biblioteca, as definições, os
  modelos e as escolhas mantêm-se, e só é descarregado o que mudou.
- **Mudar o motor, o tamanho do modelo ou os complementos:** feche o Yeufonic e execute `yeufonic setup`. Faz as
  mesmas perguntas, com as escolhas atuais como respostas.
- **Iniciar e parar:** `yeufonic` inicia-o (Ctrl+C para-o); depois abra <http://localhost:8090>.
- **Remover:** `yeufonic uninstall`, que se oferece para manter a biblioteca e os modelos.

[linux/README.md](https://github.com/yeufonic/yeufonic/blob/main/linux/README.md) lista todas as opções: por exemplo `yeufonic setup --engine yue2cpp`, `--cpp-model q6` ou
`--low-vram` (para uma placa gráfica mais pequena) fazem uma alteração sem as perguntas, e `yeufonic start -d`
executa-o em segundo plano.

---

## Quando algo dá errado {#when-something-is-wrong}

**O cabeçalho diz que o motor está a faltar.** A aplicação funciona sem ele e diz isso. Os renders esperam.
Verifique se o contentor do motor está a rodar.

**Uma música não termina.** Geralmente força demais do planeador. Reduza o Planeador do LoRA para 0.5. O
limite de duração vai pará-la de qualquer jeito.

**Um LoRA parece não fazer nada.** Verifique se a palavra-gatilho está no Estilo, e se a força que
você aumentou é uma que o ficheiro realmente tem — o seletor esmaece a outra.

**Um take diz *Render fraco*.** Ele saiu muito mais baixo que o normal do começo ao fim. Alguns takes
assim são só baixos; outros soam finos ou distorcidos. Clique no aviso para normalizá-lo, o que
o leva ao volume habitual e acende em azul o botão de alto-falante dele. Se ainda soar mal, tente outra
seed, e mantenha o Som desse LoRA em 0.5 ou menos. Acontece sobretudo em covers por meio de um LoRA de estilo
treinado aqui.

**Normalizar o volume.** Marque no editor e cada take feito enquanto estiver marcado é levado ao
volume habitual ao terminar, e o botão de alto-falante dele acende em azul. Um take feito sem isso pode ser normalizado
depois com o botão de alto-falante no topo do cartão dele. O ficheiro como foi renderizado é guardado ao lado, e
clicar no botão aceso volta a ele. O quão alto ele fica é definido em Definições, em *Normalizar para*.
Desmarcado, um take mantém o nível com que foi renderizado.

**Um instrumental cantou.** Veja *Quando um instrumental canta* acima. É uma falha do modelo; uma seed nova
costuma resolver.

**Um take não renderiza de novo.** Talvez a gravação dele tenha sido eliminada. Os covers mantêm o áudio e a
partitura, mas não podem ser renderizados de novo a partir de uma gravação que não existe mais.

**Nada toca, mas a forma de onda se move.** Verifique o controle de volume e se um stem não está selecionado —
o player segue o último em que se clicou.
