# Yeufonic — o guia

Este guia é sobre **usar** o app. A instalação, e tudo o que você precisa antes de ele funcionar, está no
[README](https://github.com/yeufonic/yeufonic#readme).

O app faz músicas com o YuE2, um modelo que trabalha em duas etapas: primeiro escreve um **plano de partitura** —
a melodia, os acordes e as seções, como texto — e depois **renderiza** esse plano em áudio.
Quase tudo o que vem a seguir decorre dessa divisão. Um plano custa segundos e pode ser lido, editado e
descartado; um render custa minutos. Por isso o app deixa você ver o plano primeiro.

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
sobrescreve um que você queira guardar. **Escrever um plano novo** funciona do mesmo jeito: num take com áudio, o plano novo é escrito num take novo ao lado (com *new plan* no título), e o take que você ouviu mantém a partitura e o áudio.

O take aparece na biblioteca à direita e toca na barra de baixo.

### O painel do take e o editor {#the-take-panel-and-the-editor}

O **painel esquerdo** mostra o último take em que você clicou, só para leitura: o estilo, os ajustes de som, as
primeiras linhas da letra e a partitura como tom, andamento, duração e os acordes de cada seção.
**+ Música**, **+ Cover** e **+ Instrumental** no topo começam algo novo; o do tipo
do take fica em destaque. A seta ao lado do painel o recolhe, para que os takes fiquem com a largura,
e o traz de volta. Teclas simples agem sobre o take que o painel mostra (M para o rack de masterização, E para
o editor e outras): veja [Atalhos de teclado](#hot-keys). Clique no título de um bloco (Estilo, Som, Letra, Partitura) para recolhê-lo até o título; o painel lembra disso neste navegador.

Criar e mudar um take acontece na **janela do editor**. O botão principal dele no painel diz o que
cabe: *Editar*, ou *Revisar o plano e renderizar* quando há um plano esperando. **Vídeo**, ao lado, abre o [clipe](#music-videos) do take, depois que o modelo de vídeo estiver instalado. Os botões
**Partitura** e **De novo** de um cartão também o abrem, assim como um clique duplo em um cartão. Ele tem três
colunas (a música, a letra e o som), tudo à vista, com a partitura em uma aba própria.

Fechar a janela, com **Fechar**, o X ou Esc, mantém o que você escreveu.

O botão depois de **Fechar**, no canto superior direito, faz a janela ocupar toda a janela do navegador, e
um segundo clique a devolve ao tamanho habitual. A janela abre como você a deixou da última vez. Ocupando a janela toda,
a coluna da letra ganha toda a altura: a caixa da letra (quando já tem palavras) e a estrutura crescem no
espaço, e o player fica no pé da coluna.

A linha de cima da janela tem, maiores, os botõezinhos do cartão do take: Cantar de novo, Variações,
Tentar mais, Dentro, Tirar, Normalizar e Mover, cada um onde o cartão o mostraria. Normalizar fica azul
enquanto o take está normalizado, e um clique então o devolve ao nível em que foi renderizado; Dentro
acende enquanto o take contém outros, e fecha a janela para mostrá-los sob o take.

### Uma voz gravada {#a-recorded-voice}

Um take pode ser cantado com uma voz treinada a partir de gravações de alguém cantando: a sua, ou a de quem canta num corpus. O take é renderizado como sempre; depois o vocal é separado, cantado de novo com a voz e mixado de volta sobre o resto. As vozes são criadas e gerenciadas na página **Vozes**, pelo menu. É preciso o serviço de voz opcional (no README, “Recorded voices”); sem ele, os campos de voz ficam ocultos.

#### Criar uma voz {#making-a-voice}

**Nova voz** cria uma voz a partir das suas próprias gravações, ou uma treinada com as músicas de um corpus. Uma voz de gravações começa vazia, e a página dela as reúne:

- **Gravar…** abre o gravador. Cada take que você guarda vai para a voz do jeito que foi cantado, nunca afinado automaticamente.
- **Enviar…** aceita arquivos de áudio.
- **Da biblioteca…** adiciona gravações que você já tem, como um vocal gravado para um cover. Cada uma tem um player para ouvir antes, e é ligada, não copiada.

Cada gravação diz se é uma voz sozinha (**só vocal**, marcado no que você gravou aqui) ou uma música, que é separada primeiro. A página conta o canto: uns dez minutos ao longo da sua extensão são de sobra, e uma gravação curta já dá uma voz reconhecível. Depois pressione **Treinar**.

O treino espera a vez na GPU e mostra o progresso no indicador de tarefas e no registro. **Treinar de novo** treina outra vez com as gravações como estão agora, ou com as músicas do corpus. **Do que ela aprendeu** guarda o vocal separado de cada música e os trechos treinados, para ouvir. Configurações → *Treinamento de vozes* define de quanto canto uma voz aprende, com quantas passadas e qual arquitetura de treinamento usar (**RefineGAN 32k + Spin-v2** por padrão, marcado nos instaladores e pedindo confirmação antes de baixar se for ignorado, ou **HiFi-GAN 48k + ContentVec** no motor Applio).

#### Configurações de uma voz {#settings-for-a-voice}

São os padrões da voz, definidos na página dela. Um take pode ter os próprios (abaixo).

| Configuração | O que faz |
|---|---|
| **Oitava** | Sobe ou desce a voz uma oitava inteira, para quem canta numa extensão longe da do take. |
| **Nível do vocal**, **Nível dos instrumentos** | O equilíbrio do remix. |
| **Semelhança** | Quanto a voz se mantém nos sons próprios de quem canta. Mais alto soa mais parecido, e pode soar mais processado. Em 100% a voz pode perder a letra: palavras que ela nunca ouviu cantadas podem sair embaralhadas, e o editor avisa. |
| **Formante** | O tamanho da voz, com a mesma altura: *Mais grave* soa maior, *Mais brilhante* menor. |
| **Mistura** | Quanto do vocal a voz canta; o resto é o vocal renderizado de onde ela saiu. |
| **Sala** | Uma sala curta sob o vocal convertido (*Seco*, *Sutil* ou *Mais*), para ele se assentar na mixagem. |
| **Brilho** | *Auto* levanta a parte aguda até igualar a do vocal renderizado; *Desligado* deixa como saiu da conversão. |
| **Respirações e consoantes** | Quanto elas mantêm os sons do vocal renderizado: *Mantidas* ficam nítidas mas carregam um traço dele, *Convertidas* podem rasgar. |
| **Dinâmica** | De quem o vocal segue o volume de frase em frase: do take, como renderizado, ou das próprias variações da voz. |
| **Gate final** | Atenua suavemente caudas baixas de reverberação e vazamentos sutis no fim das linhas cantadas, tanto antes quanto depois da conversão (*Desligado*, *Suave*, *Padrão*, *Firme* ou *Precisa*). Suba para *Firme* ou *Precisa* se ouvir gemidos graves no fim das frases; baixe para *Suave* ou *Desligado* se finais suaves e sussurrados parecerem cortados. |
| **Detecção** | Quão confiante o rastreador de afinação precisa estar antes de cantar um quadro como nota afinada (*Sensível*, *Equilibrado*, *Rigoroso* ou *Muito rigoroso*). Opções mais rigorosas tratam respirações incertas e caudas em decaimento como não vocalizadas para que o modelo de voz pare de cantá-las como gemidos graves. |
| **Tom mínimo** | Afinação cantada mais grave (*50 Hz* a *140 Hz*, padrão *75 Hz*). Tudo abaixo dessa frequência é tratado como não vocalizado em vez de cantado; elevá-lo mais perto da nota real mais grave de quem canta evita estalos suboitavados e gemidos no fim das frases. |

#### Usar uma voz num take {#using-a-voice-in-a-take}

No editor, escolha a voz em **Voz gravada**. **Configurações**, ao lado, abre todas as treze configurações acima só para este take; o take as mantém, e o botão indica *configurações próprias* quando elas diferem das da voz. O mesmo painel recolhível **Ajustes da voz** fica disponível no **Jam** em **Vocal → Tone:** quando uma voz gravada é escolhida (e **Música completa** salva todas as treze configurações no take criado).

#### Ouvir uma voz antes de usá-la {#hearing-a-voice-before-you-use-it}

**Ouvir**, nessas configurações, toca a voz cantando um loop curto, *Um homem cantando* ou *Uma mulher cantando*, sem parar enquanto você muda as configurações, assim você ouve cada mudança ao fazê-la. **Salvar como nova voz…** guarda o que você ouve como uma voz própria, no mesmo modelo.

**Seus próprios loops.** Os dois loops vêm com o app; você pode adicionar os seus:

1. Encontre ou grave de 15 a 30 segundos de uma só voz cantando sozinha: seca, sem acompanhamento, reverberação nem harmonias.
2. Salve como FLAC, WAV, MP3, M4A, OGG ou Opus, com o nome que quer ver na lista.
3. Coloque na pasta *voice-loops* da biblioteca: `data/voice-loops` com Docker; no Windows, dentro da pasta `data` da instalação, a menos que `data_dir` em `settings.ini` indique outra pasta de biblioteca.
4. Abra **Configurações** de novo: ele aparece pelo nome do arquivo.

#### Compartilhar e importar vozes {#sharing-and-importing-voices}

- **Baixar voz** salva uma voz treinada como zip para dar a alguém.
- **Importar uma voz…** adiciona uma: esse zip, ou um modelo RVC de outro lugar (o arquivo `.zip` ou `.rar` dele, ou o `.pth` e o `.index` escolhidos juntos). Uma voz importada sem o índice pode recebê-lo depois com **Adicionar o índice…**: Semelhança se baseia nele.
- **Vozes prontas**, modelos RVC treinados por outras pessoas, podem ser encontradas em sites como [voice-models.com](https://voice-models.com/): **Importar uma voz…** aceita o arquivo `.zip` ou `.rar` como foi baixado.
- A receita de um take nomeia a voz dele e as configurações do take para ela, e importá-la recupera a voz com esse nome nesta instalação, se houver.

#### Conseguir uma voz limpa {#getting-a-clean-voice}

O resultado é um vocal convertido sobre um acompanhamento separado, então encaixa com menos naturalidade que um vocal que o próprio modelo cantou.

- Uma voz aprende a reverberação e a produção da gravação junto com quem canta, então um canto limpo e seco com um vocal principal claro dá uma voz mais limpa que um corpus de músicas mixadas.
- Uma única música ou uma gravação curta dá uma voz reconhecível, mas que pode borrar palavras que nunca ouviu cantadas.
- Uma voz treinada com muito mais canto, por muito mais passadas, como costumam ser as vozes prontas, mantém as palavras mesmo com uma Semelhança alta.
- Se você ouvir um artefato grave parecido com um gemido no fim das linhas cantadas (causado pelo rastreador de afinação travando em caudas fracas de reverberação ou vazamento quando a frase desaparece), experimente colocar **Gate final** em *Firme* ou *Precisa* e **Detecção** em *Rigoroso* ou *Muito rigoroso* (mantendo **Tom mínimo** em *75 Hz* ou subindo-o perto da nota real mais grave de quem canta).

### Ajustes avançados {#advanced-settings}

O botão **Avançado** no cabeçalho do editor abre ajustes só para este take. A maioria das músicas
nunca precisa deles. Eles são salvos com o take, então *Editar* os encontra como você os deixou.
O botão acende quando algum ajuste difere do padrão, e **Restaurar padrões** devolve
todos.

Todo número é usado como você digita. Um fora da faixa habitual de uma configuração (a que a linha dela indica) deixa a caixa âmbar e é usado mesmo assim, para quem quer experimentar; um que o motor não aceita, como um top_p acima de 1, é ajustado para o valor mais próximo que ele aceita quando você sai da caixa, e a caixa avisa.

**Valores longe dos padrões podem estragar um take.** Essas configurações mudam o que se pede ao modelo, e algumas combinações (uma temperatura alta do planejador com uma Variedade do plano mais animada, por exemplo) fazem o plano sair ilegível ou a renderização falhar. Se um take falhar depois de uma mudança aqui, clique em **Restaurar padrões**, ou aproxime os valores dos padrões, e tente de novo; o log mostra os valores com que um plano ou uma renderização falhou.

Alguns agem sobre o plano, e outros sobre o render e o arquivo final:

- **Passos de difusão** (16–64, padrão 32): quantos passos o decodificador de áudio dá. Mais passos demoram
  mais para renderizar.
- **Seguir o estilo/CFG** (0–100, padrão 1.0): com que firmeza a música segue o estilo e a letra, a orientação
  da etapa que transforma a partitura em som (CFG). Acima de 1.0 ela se aproxima deles; abaixo, se afasta. A
  diferença é sutil em valores pequenos, e um render leva um pouco mais. Qualquer valor que o motor aceite pode ser digitado:
  uma orientação muito alta tende a soar áspera mais do que fiel. Aparece quando o motor tem o recurso: yue2.cpp, ou o motor ComfyUI
  na versão mais recente (reconstrua um motor Docker antigo para tê-lo).
- **Evitar:** palavras de que se afastar, como “drums” ou “rap vocals”. Elas são acrescentadas ao estilo
  como “avoid: …”. É uma dica para o planejador, não uma garantia: o renderizador não tem prompt negativo.
- **Fixar tom:** o plano é transposto para este tom depois que o planejador o escreve. O planejador ignora
  um tom citado no estilo, então isso é feito na própria partitura: cada nota e cada acorde se desloca o
  mesmo intervalo e a armadura é reescrita. Um plano menor continua menor, e só a
  tônica se move. Um plano que o app não consegue ler com certeza, como um em um modo ou com uma mudança de tom
  no meio, fica no tom do planejador e o log diz isso.
  Não dá para pedir um modo ao planejador, então a trava só nomeia a nota; para uma música em menor, faça algumas e fique com uma em menor (**Tentar mais** faz várias de uma vez).
- **Fixar andamento** (BPM): o plano é fixado neste andamento, que substitui qualquer andamento do estilo ou da
  própria partitura do planejador, e o render o segue.
- **Fórmula de compasso** (Auto, 4/4, 2/4, 3/4 ou 6/8): a partitura é escrita nesta fórmula e a renderização a segue: 3/4 para uma valsa, 6/8 para um balanço. Auto deixa a escolha ao planejador, que quase sempre escreve em quatro. Não vale para um cover, que mantém a da sua gravação.
- **Limite de tokens da partitura** (padrão 8192): o máximo que o planejador pode escrever. Um limite menor impede que o plano de uma música curta
  se estenda.
- **Limite de acorde sustentado** (compassos, padrão 8): o máximo de compassos que o planejador fica em uma mesma fundamental antes
  de ter que mudar.
- **Bônus de harmonia fora do tom** (0–10, padrão 0): com que força o planejador é empurrado para acordes
  emprestados e fundamentais fora do tom principal. Esses dois agem sobre as escolhas do planejador, então aparecem como
  uma diferença nos acordes do plano mais do que como uma diferença clara ao ouvido. Compare na janela
  Partitura.
- **As vozes seguem as indicações** (uma caixa de seleção sob a caixa da letra, que aparece quando a letra tem uma indicação de voz como
  `[male voice]`; ligada para um take novo): a melodia de cada linha indicada se move por oitavas até onde canta a voz que
  a indicação nomeia. Veja [A letra](#the-words).
- **Seguir esta estrutura exatamente** (uma caixa de seleção sob a caixa da letra, não em Avançado; músicas; desligada por padrão): o plano escreve exatamente as seções que a letra nomeia, em
  ordem, e nenhuma outra. Desligada, o planejador dá forma à música por conta própria e muitas vezes acrescenta uma intro, um outro ou um
  interlúdio, ou deixa uma seção de fora. Um plano ainda pode terminar antes da lista.
- **As seções começam diferente** (Seguir a harmonia, Sempre, Nunca): se uma seção pode começar com os mesmos
  acordes da anterior. *Seguir a harmonia* liga a partir de Colorida e deixa desligado abaixo disso; *Sempre* e
  *Nunca* decidem para este take em qualquer nível, para comparar dois planos com e sem.
- **Volume alvo:** o nível para o qual um take é normalizado. Só se aplica quando a normalização está ligada.
- **Fade final** (segundos, padrão 3): a duração do fade quando um take é cortado no limite de
  duração.
- **Amostragem** (recolhida no pé da janela): os valores de amostragem do planejador e da etapa musical, temperature, top_p, top_k e repetition_penalty, para quem os quer em números. Cada caixa deixada vazia segue a Variedade do plano (o planejador) ou a Interpretação (a etapa musical) e mostra o valor em cinza; um valor digitado substitui só esse, e o cartão mostra então *(próprio)* ao lado do Plano ou da Interpretação. Os valores são salvos com o take e seu arquivo de receita. Valores muito longe dos predefinidos podem fazer o planejador escrever uma partitura que não renderiza.

### O que pôr na caixa Estilo {#what-to-put-in-the-style-box}

O YuE2 lê isto como a descrição de uma gravação, então descreva uma gravação. Idioma, gênero, voz,
instrumentos, clima, andamento e produção, mais ou menos nessa ordem, tudo em uma frase. Listas de tags soltas
funcionam pior, e marcadores de seção como `[Verse]` vão na letra, não aqui.

Os chips **Vocal** abaixo escrevem no estilo por você: feminina, masculina ou dueto, e um caráter
como soprosa ou rouca. São um atalho de digitação, e você pode editar o resultado à mão.

**Sons**, embaixo da caixa, oferece instrumentos, jeitos de tocar, gêneros, produção e ritmo. Clique em um para adicioná-lo ao estilo, de novo para tirá-lo, e use as quatro barras dele para dizer com que força você o quer, de Sutil a Principal. Os instrumentos ficam em grupos como Synths, Cordas e Metais: clique em um grupo para abri-lo. O que você digita na caixa também aparece ali. Para tirar o estilo de uma gravação, veja [Extrair o estilo](#extracting-the-style).

### Rascunhar a letra {#drafting-the-lyrics}

**A estrutura.** Acima da caixa da letra, enquanto ela não tem palavras, uma música tem uma **estrutura** para montar, como um instrumental: uma lista de seções que você pode reordenar, remover e acrescentar (intro, verso, pré-refrão, refrão, ponte, interlúdio, outro).

- **Começar de…** a preenche com uma forma comum, e a dica de cada forma diz para que ela serve.
- Um **interlúdio** é uma passagem instrumental: quem escreve põe a tag dele numa linha própria, e o planejador o toca com a voz instrumental.
- **Colocar seções na caixa da letra** coloca as tags como seções vazias para escrever embaixo à mão.
- Assim que a caixa tem palavras, a letra é o que é cantado e a estrutura sai do caminho.

**Escrever letra**, ao lado da caixa da letra, pergunta sobre o que é a música e escreve palavras para as seções que você montou.

- **Linhas por verso ou refrão** define o tamanho de cada um: mais linhas numa seção fazem uma música mais longa, porque o planejador escreve mais ou menos tanta música quanto há palavras.
- O estilo acima define o clima.
- O Gemma escreve o rascunho no mesmo motor, e ele chega à caixa com um título se você não tinha dado um; um [LLM externo](#external-llm) pode escrevê-lo no lugar, configurado em Configurações.
- A janela fecha assim que o rascunho começa, e o progresso aparece ao lado da caixa da letra.

Os botões do editor de letras também adicionam qualquer uma dessas seções, além de indicações de voz (+ Homem, + Mulher, + Ambos).

**Como as linhas soam** define o ritmo e a rima que quem escreve busca, de *Natural* (o padrão) a *Curto e direto* ou *Longo e fluido*: [A letra](#the-words) lista cada opção.

É um primeiro rascunho. As linhas têm métrica e rima, mas um modelo recorre a imagens conhecidas, e nada verifica se uma linha já é de outra pessoa. Leia e torne-a sua antes de planejar.

---

## Escrever uma música a partir de um prompt: todas as opções {#writing-a-song-from-a-prompt-every-option}

**+ Música** já tem muitas opções. Nenhuma é obrigatória: um estilo e um pouco de letra bastam, como em
[Sua primeira música](#your-first-song). Este capítulo passa por todas na ordem em que o editor as mostra,
nas três colunas (a música, a letra e o som), e depois pelo que fazer após o plano. Termina com uma
tabela dos desejos comuns, como uma música mais longa ou um refrão que soe diferente do verso.

As colunas podem ficar mais largas ou mais estreitas: arraste a barra entre duas delas (ela aparece quando o mouse está sobre o espaço entre elas) e clique duas vezes nela para voltar às larguras de costume. As larguras ficam guardadas neste navegador. Numa janela estreita, as colunas ficam uma acima da outra.

### A música {#the-song}

- **Título.** Opcional. Em branco, a primeira linha da letra é usada.
- **Estilo.** A lista **Escolher um estilo…** tem 200 pontos de partida, do afrobeats ao zydeco, em ordem alfabética.
  Escolher um preenche a caixa Estilo com uma descrição completa, que você pode editar depois. Os chips abaixo são dez
  começos rápidos para uma música: warm indie rock, soulful jazz-pop, synthwave, acoustic ballad, heavy rock, modern pop,
  country, hip hop, smooth R&B e dance pop. Veja [O que pôr na caixa Estilo](#what-to-put-in-the-style-box).
- **Escrever estilo.** Digite uma ideia breve na caixa Estilo e clique em **Escrever estilo**, ao lado de **Escolher um estilo…**,
  para expandi-la em um prompt de estilo do YuE2 rico e detalhado cobrindo subgênero e época, instrumentos específicos e
  técnicas de execução, ritmo e groove de baixo, andamento, cor harmônica, caráter de produção, clima e interpretação vocal
  (ou instrumentos principais no modo Instrumental). Usa o LLM escolhido nas Configurações: seu LLM externo roda na hora sem
  esperar atrás de uma renderização, enquanto o Gemma local entra na fila da GPU e é descarregado ao terminar. Qualquer
  palavra-gatilho de LoRA de estilo ativo é mantida no início.
- **Salvar um estilo seu.** **Salvar**, ao lado da lista, salva o que está na caixa Estilo com um nome que você
  der. A primeira entrada da lista, **Estilos salvos**, abre os que você salvou; a lixeira ao lado de um o exclui, e a
  busca da lista os encontra junto com os 200. Salvar com um nome já usado substitui aquele estilo. A palavra-gatilho de um
  LoRA de estilo não é salva, e é posta de novo para o LoRA escolhido quando você usa o estilo.
- **Um andamento no estilo é só uma dica.** O planejador costuma escolher o dele. Para fixar o andamento, use **Fixar andamento** em
  Avançado.
- **Vocal.** Os chips escrevem uma voz (feminina, masculina, dueto e um caráter) no estilo por você.
- **LoRA de estilo.** Na parte de baixo da coluna do som. Veja [LoRAs de estilo](#style-loras).

### A letra {#the-words}

**A estrutura.** Acima da caixa da letra, enquanto ela não tiver palavras, há uma lista de seções: a ordem que
a música vai seguir. Cada linha pode ser trocada por outra seção, movida para cima ou para baixo (ou arrastada), ou removida, e os
chips sob a lista acrescentam uma seção. As seções são intro, verso, pré-refrão, refrão, ponte, interlúdio e outro.
Um **interlúdio** é uma passagem instrumental: não tem palavras, e o planejador o toca com a voz instrumental.
(`solo` não é uma seção que o planejador conheça; o interlúdio é a forma de pedir um.)

**Começar de…** preenche a lista com uma forma comum. Passe o mouse sobre uma opção para ver a que ela se adapta:

| Forma | Seções | Combina com |
|---|---|---|
| Verso, refrão, ponte | verso, refrão, verso, refrão, ponte, refrão | a canção clássica: pop, rock, country |
| Curta | verso, refrão, verso, refrão | folk, punk, primeiro rock and roll |
| Intro e outro | intro, verso, refrão, verso, refrão, outro | baladas, soft rock, cantautores |
| História | verso, verso, refrão, verso, refrão, outro | músicas narrativas, folk, country |
| Pop com pré-refrão | verso, pré-refrão, refrão, verso, pré-refrão, refrão, ponte, refrão | pop moderno, dance-pop, pop rock |
| Gancho primeiro | refrão, verso, refrão, verso, refrão, ponte, refrão | pop da era do streaming, indie pop |
| Curta e simples | verso, refrão, verso, refrão, refrão | punk, garage rock, rockabilly |
| Hip-hop | intro, verso, refrão, verso, refrão, verso, outro | rap, hip-hop, trap, R&B |
| Ponte dupla | verso, refrão, verso, refrão, ponte, ponte, refrão, refrão | power ballads, rock progressivo e sinfônico |
| Interlúdio | verso, refrão, interlúdio, verso, refrão, ponte, refrão | rock, pop rock, indie |
| Todas as partes | intro, verso, pré-refrão, refrão, interlúdio, verso, pré-refrão, refrão, outro | pop, dance-pop |

**Quantas seções.** O planejador costuma escrever de 8 a 10 seções seja o que for que a letra peça, então uma lista com mais
de 10 é condensada e as palavras das seções que ele descarta não são cantadas. O montador avisa quando a lista está
tão longa. Uma música não fica mais longa com mais seções; cada uma simplesmente fica mais curta. Veja
[Deixar a música mais longa](#making-the-song-longer).

**Colocar seções na caixa da letra** insere as seções como tags vazias, prontas para escrever embaixo à mão. Assim que a caixa tem
palavras, a letra é cantada, e o montador sai do caminho.

**Escrever letra.** Descreva sobre o que é a música e um modelo escreve palavras para as seções que você montou. Ele pede
três coisas:

- **Linhas por verso ou refrão** (4, 6 ou 8; 6 por padrão). Mais linhas em uma seção dão uma música mais longa,
  porque o planejador escreve mais ou menos tanta música quanto há palavras. Uma intro, uma ponte ou um outro ficam em 2 a 4 linhas,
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
- **O pedido** em si, com suas próprias palavras, e o estilo acima, que dá o clima. O pedido é salvo com o take,
  então abrir um take e clicar em **Escrever letra** mostra sobre o que se pediu que fosse, pronto para mudar e escrever de novo.

O rascunho chega à caixa da letra, e a janela se fecha assim que ele começa. É um primeiro rascunho: leia e torne-o
seu.

**Seguir esta estrutura exatamente** (a caixa de seleção sob a caixa da letra, desligada por padrão). O planejador toma as tags
de seção da letra como orientação, e por conta própria escreve sua própria forma: muitas vezes acrescenta uma intro e um outro,
troca uma ponte por um interlúdio e um verso, ou condensa uma lista longa. Com isto ligado, o plano escreve exatamente as
seções que a letra nomeia, nessa ordem, e nenhuma outra. Ele não pode acrescentar uma intro ou um outro que você não
tenha posto. O planejador continua decidindo como é a música e quando cada seção começa. Só se aplica a músicas.

**Quem canta cada linha: indicações de voz.** Uma linha sozinha entre colchetes que nomeia uma voz diz quem canta as
linhas seguintes, até a próxima indicação ou a próxima seção:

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
- Uma seção sem indicação fica a cargo do planejador.
- Outras grafias também são lidas, para que letras escritas em outro lugar não sejam ignoradas: `[man]`, `[woman]`, `[duet]`, uma indicação dentro da tag de uma seção como `[Verse 2 - female vocal]`, e uma indicação entre parênteses, `(female voice)`. Colchetes são o hábito mais seguro: palavras entre parênteses costumam ser backing vocals, e podem ser cantadas.

**Uma indicação sozinha não decide a voz.** Quem canta depende sobretudo de quão aguda a melodia está escrita: a mesma linha uma oitava acima é cantada por uma mulher, e o planejador gosta de escrever um verso em duas oitavas, mudando a cada quatro linhas mais ou menos, seja quem for o indicado.

- **As vozes seguem as indicações** (uma caixa de seleção sob a caixa da letra, visível assim que a letra tem uma indicação; ligada num take novo) mantém as indicações: quando o plano é escrito, cada trecho indicado da melodia é movido por oitavas inteiras para onde aquela voz canta, grave para um homem e agudo para uma mulher. Nada mais muda no plano.
- Isso é refeito antes de cada renderização, então acompanha uma mudança na letra ou na partitura.
- Na página Partitura, **Vozes pelas indicações** faz o mesmo uma vez na partitura da caixa, para um take feito sem a caixa marcada; salve a partitura e renderize.

Três coisas a saber:

- **Quem canta uma linha ainda é em parte sorte.** Com a melodia no lugar, a maioria das linhas vai para a voz
  indicada, mas um render ainda pode dar uma para a outra voz. Renderize de novo com outra seed, ou use
  **Tentar mais**.
- **Ambas** põe a linha onde uma mulher canta e deixa a segunda voz para o render, que muitas vezes põe uma
  em um refrão. Pede um dueto mais do que o cria: quanto você ouve da segunda voz varia de um
  render para outro. Ainda não há como escrever dois cantores em uma linha sem que a letra sofra.
- Um take feito antes de esta caixa existir mantém a partitura como está; marque-a, ou use **Vozes pelas indicações**, para ajustá-la.

**Escrever à mão.** O botão Expandir abre um editor em tamanho cheio com botões para intro, verso, pré-refrão,
refrão, ponte, interlúdio, outro e instrumental. Uma seção é uma linha como `[Verse]` seguida das linhas dela; uma
tag sem linhas embaixo, como `[Interlude]`, é uma passagem instrumental.

### O som {#the-sound}

- **Harmonia** (o controle deslizante): o quão ousados são os acordes. Uma música nova começa em **Variada**, com a interpretação
  em **Ampla** (e **Padrão** para covers): em nossos próprios testes essa combinação deu as interpretações mais interessantes
  musicalmente, então é um bom ponto de partida. Mova
  qualquer um dos dois como quiser. Takes existentes mantêm aquilo com que foram feitos. Por conta própria, o planejador tende a escrever um loop de
  quatro acordes e usá-lo em todas as seções, e cada nível o afasta um pouco mais disso. Os níveis se somam uns
  aos outros:

  | Nível | O que faz com os acordes | Escolha quando |
  |---|---|---|
  | Familiar | Nada: os acordes do YuE2, muitas vezes um único loop para a música toda | Você gosta da primeira ideia do planejador, ou quer o acompanhamento mais simples |
  | Variada | Desestimula repetir exatamente os acordes que acabou de usar, então os recolore (um F, depois um Fmaj7) mas fica no tom | O loop soa igual demais e você quer que a música continue convencional |
  | Colorida | O mesmo, com mais força: verso e refrão se separam, com acordes mais ricos. Uma seção também não pode começar com os mesmos acordes da anterior, então um refrão não começa mais como o verso | Você quer que o refrão seja um impulso, não uma repetição. Um bom primeiro passo |
  | Aventureira | Desestimula as *fundamentais* usadas há pouco, não só as grafias, então a harmonia precisa viajar, e pega acordes emprestados de fora do tom | Você quer movimento e surpresa, e vai ficar atento a um acorde que soe estranho |
  | Fora do tom | Ousada, com uma atração por acordes fora do tom | Experimentos. Conte com descartar alguns planos |

  A partir de Colorida, as escolhas de acordes saem mais diferentes de uma seção para outra: mais acordes diferentes em uma
  música, mais padrões de quatro compassos que não se repetem, e menos refrões que copiam o começo do verso. O plano continua
  sendo uma música normal, então vale a pena tentar um ou dois níveis acima antes de recorrer a uma Variedade do plano mais solta.
  Em **Avançado**, **As seções começam diferente** pode ser posto em *Sempre* ou *Nunca* para testar um plano com e sem
  a regra do refrão; o padrão, *Seguir a harmonia*, fica ativo a partir de Colorida. Um estilo como trap ou ambient costuma
  ser baseado em loops por natureza, então espere uma mudança menor do que em pop ou rock. Veja [Harmonia](#harmony) para as medições.
- **Variedade do plano.** Com que liberdade o planejador escreve todo o resto. Veja [Variedade do plano](#plan-variety).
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
  limite de permanência em um acorde, bônus de harmonia externa, Seções que começam diferente, loudness alvo e o fade final. Veja
  [Ajustes avançados](#advanced-settings).
- **Masterização** (o botão à esquerda dele, ou pressione **M**, quando o take tem som) abre o rack de masterização sobre o editor para o take nele. O botão fica verde enquanto o rack muda como o take soa. Alterne entre os barramentos **Master** e **Vocal** na barra sob o cabeçalho para moldar a mixagem inteira ou processar o vocal isolado separadamente com controles ao vivo de **Nível do vocal** (-12 a +12 dB), **Fundo** (-12 a +6 dB) e **Solo** apenas na escuta ao vivo (takes com voz gravada, incluindo takes com harmonia vocal, mantêm automaticamente suas metades de vocal e base pré-mixagem; outros takes cantados usam stems separados ou oferecem **Criar stems**). Os módulos do rack, em ordem:

  1. **Supressor de ruído e gate DS-201** (abaixo)
  2. Um EQ estilo 1073
  3. Um equalizador paramétrico
  4. Um compressor
  5. **501 Chorus Echo** (abaixo)
  6. Um alargador estéreo (barramento Master)
  7. **480L Mastering Reverb** (abaixo)
  8. **Espaço 3D** (barramento Master, abaixo)
  9. Um limitador

  Cada módulo se recolhe à sua barra com a seta à esquerda, e o take lembra quais estão recolhidos. Botões giratórios e faders são ajustados clicando e arrastando na vertical (**Shift** para ajuste fino, clique duplo para redefinir), para que a rolagem com dois dedos no trackpad sempre role o rack sem travar.

  **Motor DSP (`WEBAUDIO | WASM`).** A chave no cabeçalho do rack vem em **WASM** por padrão, rodando toda a cadeia de masterização (supressor de ruído e gate DS-201, EQ 1073 e paramétrico de 7 bandas em 64 bits com oversampling 2x, compressor FET 76-LN de latência zero, 501 Chorus Echo, alargador estéreo vintage, reverb algorítmico 480L e limitador brickwall true-peak 670 com oversampling 4x e medição LUFS e true-peak ITU-R BS.1770-4) dentro de uma única passagem AudioWorklet em Rust WebAssembly. Volte para **WEBAUDIO** a qualquer momento para comparar; em HTTP remoto sem criptografia (onde navegadores desativam o AudioWorklet), o rack volta automaticamente para Web Audio.

- **Supressor de ruído e gate DS-201**, primeiro na cadeia tanto no barramento Master quanto no barramento Vocal (tanto em WASM quanto em Web Audio), combina dois estágios independentes de controle de ruído com 6 presets de fábrica:
  - **DE-NOISER:** um redutor de ruído adaptativo de banda larga seguro para música, voltado a chiado contínuo, zumbido e ar de sala, com modos de foco **BROAD** (espectro completo), **HISS** (chiado agudo de fita, microfone e ar) e **HUM+HISS** (zumbido elétrico de 50/60 Hz, graves indesejados e chiado agudo preservando o núcleo vocal), profundidade **SUPPRESS** (`0-100%`), teto de sensibilidade **FLOOR** (de `-75` a `-20 dB`) e um medidor LED ao vivo de redução em dB.
  - **KEY FILTER:** molda o sinal de disparo de sidechain com **LO CUT** (de `20 Hz` a `2 kHz`, rejeitando vazamento de bumbo e baixo) e **HI CUT** (de `500 Hz` a `20 kHz`, rejeitando vazamento de chimbal e pratos), além de **KEY LISTEN** apenas na escuta ao vivo para solar o sinal filtrado enquanto você ajusta os cortes (nunca gravado nas exportações).
  - **DYNAMICS:** alterna entre um **EXPANDER** descendente suave de curva macia e um **GATE** de histerese com duplo limiar, com **THRESH**, **RATIO / HYST**, **RANGE** (piso de atenuação de `-80` a `0 dB`), **ATTACK**, **HOLD**, **RELEASE**, lâmpadas tipo semáforo **CLOSED / HOLD / OPEN** e um medidor de atenuação ao vivo.

  **O equalizador paramétrico.** Cada uma das sete bandas é um ponto no gráfico:

  - Arraste um ponto na horizontal para a frequência, e para cima ou para baixo para o ganho.
  - Gire a roda sobre ele para a largura; clique duas vezes para devolvê-lo ao lugar.
  - A faixa sob o gráfico define o tipo da banda escolhida (corte de graves, prateleira de graves, sino, notch, prateleira de agudos, corte de agudos) e a liga ou desliga.
  - **Plano** volta todas as bandas a 0 dB, e o botão no canto do gráfico muda quantos decibéis ele mostra.

  **Teclas.** Com o rack aberto, a barra de espaço toca e pausa o take, **M** fecha o rack e as setas se movem nele e ajustam o volume, como na página principal. Esc fecha o rack, e de novo fecha o editor.

- **501 Chorus Echo**, entre o compressor e o alargador/reverb tanto no barramento Master quanto no Vocal, modela uma unidade clássica de eco de fita, chorus estéreo BBD e reverb de 3 molas:
  - Botão **CHORUS** + controle **INTENSITY**: chorus estéreo suave de fase dupla.
  - Botões **ECHO** e **S on S**: delay de fita de 4 cabeças (**MODE** de 1 a 6: `PB1`, `PB2`, `PB3`, `PB1+PB3`, `PB2+PB3`, `PB1+PB2+PB3`) mais a cabeça Sound-on-Sound extralonga (`0,55 s` a `1,8 s`), com saturação de fita, atenuação de agudos no feedback, leve wow e flutter, **REPEAT / SINGLE** (feedback contra slapback único), **DIRECT ON/OFF** (kill-dry) e **SYNC** opcional travado no BPM detectado do take (`1/16` a `1/2`).
  - **REVERB** (**VOLUME** de `OFF` a `100%`): reverb de tanque de 3 molas, mais **TONE** apenas no sinal wet (**BASS** e **TREBLE**, ±10 dB), barra de LED do nível de entrada e 8 predefinições de fábrica.

- **480L Mastering Reverb**, entre o alargador e o Espaço 3D, adiciona ambiência clássica de estúdio ajustada para masterização: 6 algoritmos base (*Large Hall*, *Medium Hall*, *Small Hall*, *Plate*, *Ambient Space* e *Room*), 32 predefinições clássicas dos bancos 480L v3.0 e de masterização com seletores <strong>&lt;</strong> / <strong>&gt;</strong>, filtros HPF e LPF pré-reverb comutáveis de 12/24 dB/oct, matrizes Mid/Side de entrada e saída, **Dynamic Wet Ducker** acionado pelo sinal dry com medidor de redução de ganho de 8 LEDs, largura estéreo (0–150%) e **Mono-Maker** de 24 dB/oct, mix Dry/Wet de fase linear com **Escala Mastering** (curso fino de 0–10%), **Delta (Solo Wet)** e alternância entre a visão clássica **LARC** de 6 faders e a **Visão Mastering** completa.

- **Espaço 3D**, um módulo do rack entre a reverb e o limitador, posiciona o take ao seu redor para fones, de um de dois jeitos:

  | A partir de | O que você ajusta |
  |---|---|
  | **Mix** | Dois alto-falantes virtuais na frente (**Largura**) e dois atrás (**Traseiro**), com **Surround** definindo quanto da largura e da ambiência do mix toca pelos de trás; arraste também os alto-falantes no círculo. **Altura** eleva todos e **Sala** acrescenta uma sala curta. |
  | **Stems** | Cada stem do take é posicionado sozinho: escolha um sob o círculo, depois arraste em volta do círculo para posicioná-lo, e a roda o espalha. **Criar stems** abre a janela Stems quando o take não tem. |

  **Frente**, **Ampla** e **Em volta** ajustam tudo de uma vez. O que você ouve é para fones e nunca faz parte do arquivo do take. Para guardar:

  - **Baixar**, em Fones, salva como WAV.
  - **FLAC** e **AC-3**, em Alto-falantes 5.1, salvam o take para alto-falantes surround (a partir dos stems, cada um vai para os alto-falantes dos dois lados de onde está posicionado).
  - A janela Salvar do take oferece os mesmos downloads enquanto o Espaço dele está ativo.

### Deixar a música mais longa {#making-the-song-longer}

A duração de uma música é definida pelo plano, e o render segue a duração do plano. Isto é o que a move:

| Para conseguir… | Faça isto |
|---|---|
| Uma música mais longa | Dê mais linhas a cada seção (**Linhas por verso ou refrão**: 6 ou 8) |
| Uma música mais lenta e mais longa | Ponha um **Fixar andamento** em Avançado. O mesmo plano com menos BPM dura mais |
| Uma música mais longa acrescentando seções | Não funciona: um plano tem cerca de 8 a 10 seções, então mais só ficam mais curtas ou são condensadas |
| Mais do que o plano permite | Escreva um plano novo; as durações variam muito entre execuções com a mesma letra |
| Uma música que termine no fim da letra | Aumente o limite de duração só se ela for cortada; o limite é um teto, não uma meta |

### Depois do plano {#after-the-plan}

- **Renderizar esta partitura** cria um take novo sempre que o take aberto já tem áudio, então um render nunca sobrescreve um
  que você queira comparar. Um take que ainda não tem áudio é completado.
- **Manter esta melodia** (depois de mudar a letra de um take): canta a partitura do take com a letra nova, como take novo. A
  melodia não pode ganhar seções nem notas, então se sua letra tiver mais seções que a melodia, ou muito mais ou muito menos
  sílabas do que ela tem notas (linhas longas em uma melodia feita para curtas, ou curtas em uma feita para longas), a
  caixa se desmarca sozinha e um plano novo é escrito, com uma linha dizendo por quê. Veja [Mesma melodia, letra nova](#same-tune-new-words).
- **Filtrar a biblioteca.** Os botões **Música**, **Cover** e **Instrumental** ao lado dos filtros mostram só esses
  tipos no espaço aberto; escolha mais de um, ou nenhum para todos os tipos.

---

## Ler e corrigir o plano {#reading-and-fixing-the-plan}

O plano é escrito em **notação ABC**: música como texto puro, letras no lugar de pontos em uma pauta.
Chris Walshaw a criou no começo dos anos noventa para mandar melodias folk por e-mail, e ela pegou.

Você não precisa lê-la. O app mostra o mesmo plano como **cifra** e como **notação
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
| `X:1` | o número da melodia. Todo arquivo ABC começa com um |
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
- **`|` é uma barra de compasso**, e **`%` abre um comentário** — é assim que as seções são marcadas:
  `% intro`, `% verse`, `% chorus`.

Então esse trecho diz: ré sustenido menor, quatro por quatro, 120 batidas por minuto, e durante a intro a
voz fica calada carregando o acorde, enquanto o instrumento toca um ré e um lá ligados, e depois sol e lá.

Duas consequências práticas. **Editar os acordes é seguro** mesmo que as notas pareçam opacas — são só
as partes entre aspas, e todo o resto pode ficar como está. E **se você editar o plano, o render
usa o que você editou**, então consertar um costuma ser mais rápido do que jogar de novo até sair um bom.

### Ouvir o plano {#hearing-it}

A aba **Notação** tem um player acima das pautas. Clique em **Tocar** para ouvir o plano como está na
caixa, com edições e tudo, para julgar de ouvido uma melodia de que você duvida antes de gastar um render
com ela. As notas tocadas são destacadas ao longo da reprodução, e o controle de andamento dele muda só a prévia,
não a partitura. Tocá-lo para o que estiver na barra do player, porque duas coisas ao mesmo tempo não
servem a ninguém, e fechar a janela — ou passar para Cifra ou Letra — também o para, para que nada fique
tocando sem um controle à mão.

**Instrumentos** toca cada voz com um instrumento que o estilo nomeia, em vez de um piano o tempo todo:

- Um estilo que diz *electric guitar, drums* é ouvido com uma guitarra, os acordes tocados por outra, e um baixo embaixo. Uma linha cantada é substituída por uma voz, e a melodia de um instrumental não.
- Um estilo que nomeia bateria ganha também uma parte de bateria, escrita sobre o compasso da própria partitura — um backbeat para o rock, o quatro por quatro para música de pista, um ride para o jazz, algo mais esparso para uma balada — e ela toca do começo ao fim, já que a partitura não tem seções em que possa ficar quieta.
- A linha ao lado do player diz o que foi escolhido, e desmarcar volta ao piano que você ouviria de outro jeito.

É uma leitura do estilo, não da renderização: o YuE2 decide a interpretação real e acrescenta partes que a partitura nunca teve, então trate isso como o plano tocado nas cores certas e não como o som que o take terá.

**Baixar MIDI** salva a partitura para uma DAW:

- Cada parte é uma faixa própria, no próprio canal, com o instrumento que a prévia usou definido nesse canal: a linha vocal, a linha instrumental e, a menos que você desmarque **Acordes**, as cifras como uma parte de acordes com o baixo ao lado (o único lugar onde a harmonia é escrita como notas), e bateria no canal 10 quando o estilo pede.
- Os instrumentos são números de programa General MIDI, então sua DAW os toca com os próprios sons, e o tempo e o compasso estão no arquivo.
- Um plano que muda de compasso no meio é escrito no compasso em que começa — só esse fica registrado — enquanto as notas mantêm as próprias durações.

Clicar numa nota da pauta põe o cursor no ABC que a escreveu.

**Fora da extensão.** Uma partitura com uma nota acima ou abaixo do que esses instrumentos tocam é tocada deslocada por oitavas inteiras até caber, e a linha ao lado do player diz quanto; a pauta, o arquivo MIDI e a própria partitura não mudam. Os instrumentos não têm todos o mesmo tamanho — um baixo vai bem mais grave que um piano —, por isso a linha aparece quando uma partitura é deslocada. Uma partitura sem notas não tem o que tocar e diz isso.

**Os sons.** O player precisa das amostras de notas, que não fazem parte do app: cada instrumento tem uns 7 MB, é buscado na origem na primeira vez que uma prévia o usa e guardado na biblioteca, então depois funciona offline. **Tocar** busca o que a partitura atual precisa e então começa, e **Buscar os sons** busca o mesmo sem tocar, para quem prefere deixar pronto antes.

### O piano roll {#the-piano-roll}

Clique em **Piano roll**, no alto do editor, para ver e moldar a melodia em uma grade de altura e tempo em vez de editar letras ABC. **Concluído** o fecha.

A partitura aparece em camadas: **Vocal** (a melodia cantada, azul-celeste), **Instr.** (o instrumento, âmbar), **Harmonia** (verde) e **Acordes** (claros, atrás da melodia). **Camada**, no alto à esquerda, escolhe em que você trabalha. Em **Todos** você pode selecionar e editar tudo, e uma nova nota vai para a camada da última nota clicada. Em qualquer outra, só aquela camada pode ser selecionada, as novas notas vão para ela e o resto fica esmaecido. O olho ao lado de uma camada a oculta, e o alto-falante a silencia. Escolher uma camada não muda nenhuma nota: **Mover para…** coloca as notas selecionadas em outra.

A faixa **Vocal** é uma única linha cantada: um render canta a melodia dela, então notas empilhadas ali (uma harmonia escrita sobre a melodia) não são cantadas, e o piano roll avisa ao lado do tom e do andamento. Uma nota empilhada não recebe palavra própria, e as palavras seguintes ficam no lugar. Para harmonias, peça no estilo (por exemplo "vocal harmonies" ou "backing vocals").

A faixa **Harmony** (verde) guarda a harmonia que você mesmo escreve, só nas palavras que escolher: até três notas empilhadas sobre a melodia. Ela fica na partitura, mas nunca é enviada ao YuE2: depois que a take é renderizada, a própria voz da take a canta, uma cópia da voz principal reafinada para cada nota escrita (veja [Harmonia vocal](#vocal-harmony)). Uma nota escrita só soa enquanto a voz principal canta, no ritmo e nas palavras dela. **Mover para Harmonia**, ao lado do aviso sobre notas empilhadas, mantém a melodia na faixa Vocal e move as notas empilhadas sobre ela para a faixa Harmony.

#### Editar notas {#editing-notes}

- **Adicionar uma nota:** Clique em um lugar vazio da grade. A nota soa na hora e dura o mesmo que a última que você alongou ou encurtou, ou então um passo da **Grade**.
- **Selecionar notas:** Clique em uma nota, ou segure <kbd>Shift</kbd> ou <kbd>Ctrl</kbd>/<kbd>Cmd</kbd> e clique em várias. Arraste um retângulo sobre um espaço vazio para selecionar um trecho. <kbd>Ctrl</kbd>+<kbd>A</kbd> (<kbd>Cmd</kbd>+<kbd>A</kbd> no macOS) ou **Selecionar tudo** seleciona tudo na camada em que você trabalha, ou a partitura inteira em **Todos**. <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>A</kbd>, <kbd>Alt</kbd>+<kbd>A</kbd> ou **Do cursor ▶** seleciona do cursor de reprodução até o fim.
- **Mover notas:** Arraste uma nota selecionada para os lados para mudar quando ela soa, ou para cima e para baixo para mudar a altura. Tudo o que está selecionado vai junto, inclusive a letra. <kbd>Shift</kbd>+<kbd>↑</kbd>/<kbd>↓</kbd> move as notas selecionadas um semitom, e <kbd>Ctrl</kbd>+<kbd>↑</kbd>/<kbd>↓</kbd> (<kbd>Cmd</kbd> no macOS) uma oitava.
- **Mudar a duração:** Arraste a borda direita de uma nota. Com várias selecionadas, todas ficam mais longas ou mais curtas na mesma medida. A **Grade** (nota de 1/32, 1/16, 1/8 ou 1/4) é o passo com que as notas se movem e se esticam.
- **Excluir notas:** Clique com o botão direito ou dê um duplo clique em uma nota. Para excluir várias, selecione-as e pressione <kbd>Delete</kbd> ou <kbd>Backspace</kbd>. Se em **Todos** você excluir o fim de uma música, os acordes e os nomes de seção dos compassos que ficaram vazios também saem.
- **Copiar, recortar, colar e repetir:** Selecione algumas notas, que ficam brancas, e pressione <kbd>Ctrl</kbd>+<kbd>C</kbd> (<kbd>Cmd</kbd>+<kbd>C</kbd>) ou **Copiar**. <kbd>Ctrl</kbd>+<kbd>X</kbd> as recorta. <kbd>Ctrl</kbd>+<kbd>V</kbd> ou **Colar** as coloca a partir do compasso em que está o cursor de reprodução, por cima do que houver, e <kbd>Ctrl</kbd>+<kbd>D</kbd> as repete logo em seguida. A letra delas vai junto, e em **Todos** os acordes também. Uma seção inteira mantém o nome onde você a cola. Colada no fim da música, as palavras dela também são adicionadas ao fim da letra.
- **Desfazer e refazer:** cada edição, movimento, redimensionamento, adição e exclusão de uma nota fica no histórico. Pressione <kbd>Ctrl</kbd>+<kbd>Z</kbd> (<kbd>Cmd</kbd>+<kbd>Z</kbd>) para desfazer, e <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd> ou <kbd>Ctrl</kbd>+<kbd>Y</kbd> para refazer.
- **Ouvir teclas:** clique em uma tecla do teclado de piano à esquerda para ouvir a altura dela.
- **Maximizar:** clique em **Maximizar** na barra de cima para estender o piano roll por toda a largura da janela do navegador.

#### Linha do tempo, seções e acordes {#timeline-sections-and-chords}

No alto ficam os números dos compassos com as seções, e embaixo deles os acordes. Clique ou arraste em qualquer uma das duas linhas para mover o cursor de reprodução.
- **Nomear uma seção:** Clique com o botão direito ou dê um duplo clique na linha dos números de compasso, digite o nome (`intro`, `verse`, `chorus` e assim por diante) e pressione <kbd>Enter</kbd>.
- **Adicionar ou mudar um acorde:** Clique com o botão direito ou dê um duplo clique na linha dos acordes e digite o nome, por exemplo `Am7` ou `G/B`. <kbd>Enter</kbd> o mantém, <kbd>Tab</kbd> vai para o próximo acorde e <kbd>Escape</kbd> deixa como estava.
- **Mover um acorde:** Escolha **Acordes** como camada. Cada acorde é então selecionado, arrastado, copiado e excluído inteiro.
- **Harmonizar compassos vazios (Preencher lacunas):** clique em **Preencher lacunas** na barra de ferramentas para preencher os compassos vazios do acompanhamento instrumental com notas geradas a partir da progressão de acordes.
- **Remover compassos vazios (Compactar lacunas):** clique em **Compactar lacunas** para remover os compassos vazios e silenciosos nas duas vozes, deslocando para a esquerda as notas e acordes seguintes para eliminar buracos indesejados no arranjo.

#### Tocar uma melodia {#playing-a-tune-in}

- **Um piano no teclado do computador:** Pressione **Teclado**. A fileira do meio das letras toca as teclas brancas, a de cima as pretas, e <kbd>Z</kbd> e <kbd>X</kbd> descem e sobem uma oitava. As letras aparecem no piano à esquerda. Pressione **Teclado** de novo para ter os atalhos de volta.
- **Um teclado MIDI:** Conecte-o, pressione **MIDI** e permita-o se o navegador perguntar. Ele toca e grava como as letras, com o pedal de sustain, e é encontrado sozinho da próxima vez. O botão aparece no Chrome, no Edge e no Firefox, no PC em que o Yeufonic roda.
- **Gravar:** Pressione o botão de gravação ao lado de **Tocar**. Depois de um compasso de cliques, o que você toca é escrito a partir do cursor de reprodução, no passo mais próximo da **Grade**. O botão diz para qual camada vai: **● Gravar Vocal** para a melodia cantada, **● Gravar Instr.** para um instrumento. Toma o lugar do que aquela camada tinha ali, e um só Desfazer o retira.
- **O que o take faz com isso:** O canto segue a melodia em **Vocal**. O que está em **Instr.** é um guia: o YuE2 escolhe o instrumento e o toca do seu jeito, e uma linha simples aparece com mais clareza do que muitas notas ao mesmo tempo. **Harmonia** é cantada pela própria voz do take, por isso só se ouve enquanto há canto.

#### Começar com a sua própria melodia {#starting-from-your-own-tune}

Abra o piano roll em uma música ou instrumental novos que ainda não tenham partitura, e desenhe ou grave uma melodia. Pressione **Concluído** e depois **Renderizar esta partitura**: o take mantém a sua melodia, e uma música canta a sua letra com ela. Em uma música, deixe um ou dois compassos antes do canto, porque o YuE2 costuma cantarolar ou pular as primeiras palavras quando se canta desde o primeiro tempo.

#### Deixar o YuE2 escrever o resto {#letting-yue2-write-the-rest}

**Continuar** mantém tudo o que vem antes do compasso em que está o cursor de reprodução, nota por nota, e faz o YuE2 escrever o resto da partitura, até o fim da sua letra ou da estrutura de um instrumental. Clique no alto para escolher o compasso. Pressione de novo para ter outra versão, ou desfaça para voltar atrás. Você ouve o resultado quando renderiza a partitura.

- **Para terminar uma melodia que você começou:** escreva antes a letra toda, com as tags de seção, para o YuE2 saber o que ainda vem.
- **Para alongar uma música pronta:** adicione as novas seções à letra, exclua o final instrumental, se houver, e pressione **Continuar**.
- **Ouça a parte nova:** as palavras dela nem sempre saem claras. Nesse caso, tente outra versão.

#### Letra e acompanhamento karaokê {#lyrics-and-karaoke-tracking}

Na parte de baixo do piano roll, uma faixa de letra própria alinha cada sílaba com a melodia vocal:
- **Controle unificado Associar letra:** O botão dividido **Associar letra** escolhe automaticamente a melhor fonte para a partitura atual: **Ajustar à gravação** para um cover cuja gravação já tem palavras reconhecidas, **Ajustar ao take** para um take renderizado a partir de um prompt, ou **Ajustar à melodia** quando não há referência de áudio. Clique na seta **▾** ao lado do botão para escolher manualmente **Ajustar à gravação**, **Ajustar ao take** ou **Ajustar à melodia** a qualquer momento.
- **Alternar e restaurar:** Depois de aplicado, o botão fica destacado e muda para **Ajustado à gravação**, **Ajustado ao take** ou **Ajustado à melodia**. Clicar novamente (ou escolher **Restaurar original** no menu **▾**) devolve a letra ao estado anterior.
- **Ajustar à gravação:** Coloca cada palavra na nota em que ela é cantada na gravação usando os tempos detectados e a grade de batidas (incluindo mudanças de compasso, compassos de introdução vazios e interlúdios longos). Palavras não ouvidas entram entre âncoras vizinhas, e palavras não cantadas são omitidas sem deslocar o restante.
- **Ajustar ao take:** Coloca cada palavra na nota em que o take renderizado realmente a canta, usando as batidas do próprio take e âncoras por trecho após interlúdios longos. Na primeira vez separa e ouve a voz, o que pode levar alguns minutos; depois é rápido. Trechos improvisados ou pulados ficam em branco em vez de receberem palavras soltas aleatórias. Requer um take com áudio em um idioma que o Whisper entenda.
- **Ajustar à melodia:** Alinhamento melódico sensível às frases que distribui a letra sem usar tempos de áudio, respeitando pausas e dividindo palavras com várias sílabas com clareza.
- **Vocais de apoio e ecos entre parênteses:** Frases entre parênteses cantadas sobre notas vocais transcritas aparecem entre parênteses no piano roll para você ver e editar; linhas faladas sobre pausas são omitidas.
- **Editar sílabas:** Clique em uma palavra da faixa (ou selecione uma nota cantada e pressione <kbd>L</kbd>) e digite. <kbd>Tab</kbd> vai para a próxima nota. Várias palavras, ou sílabas com hífens (`Hel- lo world`), preenchem também as notas seguintes.
- **Destaque ao passar o mouse:** passar o mouse sobre um rótulo de letra destaca a nota correspondente na grade, e passá-lo sobre uma nota vocal destaca o rótulo dela embaixo.
- **Bolinha de karaokê:** durante a reprodução, uma bolinha animada pula sobre cada nota enquanto é cantada, e a sílaba ativa e a nota da grade acendem em tempo real.
- **As palavras como são cantadas:** Enquanto você toca **Com o take**, a faixa mostra cada palavra quando ela é ouvida no take, com a que está sendo cantada acesa. Na primeira vez, o take é ouvido, como em **Ajustar ao take**. Ao parar, as palavras das notas voltam.

#### Reprodução e acompanhamento harmônico {#playback-and-harmony-accompaniment}

Pressione <kbd>Space</kbd> ou clique em **▶ Tocar** para começar a tocar do cursor. A linha de reprodução percorre a grade, atualizando o compasso, o tempo e o contador de tempo decorrido.

- **Clique audível (metrônomo):** a reprodução inclui por padrão um clique audível, com uma batida de woodblock acentuada no primeiro tempo de cada compasso e cliques mais suaves nos demais. Pressione <kbd>C</kbd> ou <kbd>M</kbd> (ou clique em **Clique** na barra de transporte) para ligar ou desligar o metrônomo a qualquer momento.
- **Acompanhamento harmônico de acordes:** a reprodução sintetiza pads de acordes polifônicos quentes diretamente da progressão de acordes da partitura. Mesmo quando as faixas vocal ou instrumental estão em silêncio, o espaço harmônico continua musical e quente em vez de cair num silêncio morto. Pressione <kbd>H</kbd> (ou clique em **Acordes** na barra de transporte) para ligar ou desligar o acompanhamento de acordes.
- **Navegar por compassos:** pressione <kbd>Seta para a esquerda</kbd> e <kbd>Seta para a direita</kbd> para voltar e avançar compasso a compasso, ou <kbd>Home</kbd> para voltar direto ao começo.
- **Tocar com:** o menu ao lado de **Chords** toca áudio junto com o piano roll a partir do cursor. **Com o take** toca o próprio take; **Com a gravação** toca a gravação de onde saiu um cover ou instrumental, seguindo as batidas dela para que um andamento tocado à mão continue no tempo. Útil para uma música que você não conhece.
- **Dividir E/D:** Ao lado do menu **Tocar com**, alterna o estéreo dividido ao tocar **Com o take** ou **Com a gravação**. Quando ativado, notas MIDI, clique e acordes do piano roll vão para o canal esquerdo e o áudio do take ou da gravação vai para o canal direito, facilitando conferir a sincronia de ouvido. Pode ser alternado ao vivo durante a reprodução.
- **Som do roll:** o menu no alto escolhe o instrumento com que o piano roll toca. Na primeira vez, os sons dele são buscados (menos de 10 MB) e guardados.

#### Atalhos de teclado {#keyboard-shortcuts}

| Tecla | Ação |
|---|---|
| <kbd>Space</kbd> | Tocar / pausar |
| <kbd>Seta para a esquerda</kbd> | Voltar um compasso |
| <kbd>Seta para a direita</kbd> | Avançar um compasso |
| <kbd>Home</kbd> | Voltar ao começo (compasso 1) |
| <kbd>C</kbd> ou <kbd>M</kbd> | Ligar / desligar o clique audível (metrônomo) |
| <kbd>H</kbd> | Ligar / desligar o acompanhamento de acordes |
| <kbd>Delete</kbd> / <kbd>Backspace</kbd> | Excluir as notas selecionadas |
| Clique direito | Excluir a nota sob o ponteiro |
| <kbd>Shift</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | Subir ou descer um semitom as notas selecionadas |
| <kbd>Ctrl</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | Subir ou descer uma oitava as notas selecionadas |
| <kbd>Ctrl</kbd>+<kbd>C</kbd> / <kbd>Ctrl</kbd>+<kbd>X</kbd> / <kbd>Ctrl</kbd>+<kbd>V</kbd> | Copiar, recortar ou colar as notas selecionadas |
| <kbd>Ctrl</kbd>+<kbd>D</kbd> | Repetir as notas selecionadas logo em seguida |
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
| Colorida | Verso e refrão recebem progressões diferentes, com acordes mais ricos. Uma seção não pode começar como a anterior |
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

Cada plano, em cada nível, manteve as seções e acordes válidos. Pedir uma harmonia ousada no
texto do estilo em vez disso — “jazz harmony”, “borrowed chords” — não teve nenhum efeito mensurável.

### Variedade do plano {#plan-variety}

Em *Avançado*, **Variedade do plano** define com que liberdade o planejador escreve. Onde a Harmonia age sobre os
acordes, isto age sobre tudo: melodia, estrutura e duração.

- **Tranquila:** a mais estável. Poucos acordes, e uma melodia que não se afasta.
- **Normal:** o padrão.
- **Animada:** alguns acordes e voltas a mais.
- **Ousada:** uma harmonia mais rica, cerca de três vezes o vocabulário de acordes normal, enquanto a melodia continua
  reconhecivelmente do mesmo tipo.
- **Peculiar:** inquieta. Os acordes não param de mudar, e a melodia salta entre registros de uma
  seção para a outra. Para músicas estranhas e excêntricas.
- **Selvagem:** a mais inquieta de todas, e pode mudar de tom no meio.

### Uma música sem partitura {#a-song-with-no-score}

**Sem partitura**, a terceira opção de **Modo**, canta a letra sem plano nenhum: o YuE2 escreve a melodia e
os acordes enquanto canta, como o YuE original fazia, e a música é renderizada na hora com **Cantar sem partitura**.
Muitas vezes soa bem diferente de uma música planejada.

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
a estes takes. Se o take tem valores da etapa musical definidos em Avançado → Amostragem, uma caixa os mantém em cada variação, por cima dos de cada interpretação; desmarcada, cada uma soa só com a sua interpretação.

### Tentar mais {#try-more}

O botão de dado de um cartão renderiza **a mesma partitura e a mesma letra de novo como vários takes novos**, para
ouvir juntos. Variações só muda a interpretação e mantém a seed; isto muda a
jogada:

- **Seeds novas:** uma seed nova para cada um, todo o resto igual.
- **Intensidades do Planejador:** para um take com um LoRA de estilo que tem metade de planejador, a mesma seed com
  outras forças de Planejador (a dele é deixada de fora). O planejador muda a interpretação em si, não só
  a voz, então funciona como outra seed.

Os takes novos são intitulados *Night drive · try 1* ou *Night drive · planner 0.60* e guardados dentro
do take de onde vieram, cujo painel se abre para mostrá-los à medida que terminam. Para ouvi-los uns contra
os outros, clique em **Selecionar tudo** enquanto o painel está aberto e depois em **Comparar**. A janela tem o
próprio limite de duração, que parte do do take.

### A seed, e reproduzir um take {#seed-and-reproducing-a-take}

Cada take registra a seed e cada ajuste que lhe deu forma. O cartão os nomeia, clicar em um cartão
os mostra no painel do take, e abri-lo no editor carrega tudo de novo. **De novo** abre o
editor com exatamente isso, seed incluída, para reproduzir um take de que você gostou, e mudar um ajuste por vez em um de que você quase
gostou.

Nos menus do editor, passar o mouse sobre uma interpretação mostra o que ela faz.

Marque **manter esta seed** para manter a mesma seed entre renders; desmarcada, cada render sorteia uma
nova. Depois que você marca ou desmarca a opção, ela fica assim para todos os takes que abrir ou começar.

Um render usa o que o editor mostra: o estilo, o LoRA de estilo e as forças dele, o limite de duração, o modo,
a interpretação e a seed, mesmo ao renderizar de novo a própria partitura de um take.

### Mesma melodia, letra nova {#same-tune-new-words}

O planejador lê a letra inteira antes de escrever uma nota, então a mesma seed dá o mesmo plano só
com a mesma letra. Mude uma linha e o próximo plano é uma melodia nova: outra melodia, muitas vezes outro
tom e outro andamento, e a voz muda junto.

Para manter uma melodia de que você gosta:

1. Abra o take e mude a letra. **Manter esta melodia** aparece marcado sob a letra, e o botão principal vira **Cantar com a letra nova**.
2. Mude antes tudo o mais que quiser: o estilo, o LoRA e as intensidades, o limite de duração, a interpretação. Mantenha a semente marcada para a voz ficar o mais parecida possível.
3. Pressione **Cantar com a letra nova**. A partitura do take é cantada com a letra nova, como um take novo ao lado do original, que fica como está.

Desmarque **Manter esta melodia** para escrever no lugar um plano novo, e uma melodia nova, para a letra.

Uma letra nova que mantém o número de sílabas das linhas antigas encaixa melhor na melodia. Quando não encaixa, **Manter esta melodia** se desmarca sozinho com uma linha dizendo por quê, e um plano novo é escrito para a letra. Marque de novo para cantar a melodia mesmo assim. A letra não encaixa quando há:

- **Mais seções, ou muito mais sílabas do que a melodia tem notas:** linhas longas numa melodia feita para curtas saem repetidas ou cortadas.
- **Muito menos sílabas:** linhas curtas numa melodia feita para longas deixam notas sobrando, que quem canta preenche com palavras próprias.

### Harmonia vocal {#vocal-harmony}

O YuE2 canta uma só linha. **Harmonia vocal**, na página Partitura do editor de uma música ou cover terminados,
acrescenta vozes de harmonia às seções que escolher, cantadas pela própria voz do take:

1. Escolha vozes para uma seção: **Terça acima**, **Terça abaixo**, **Sexta abaixo**, **Quinta acima**, **Oitava abaixo** ou
   **Dobra** (a mesma linha cantada outra vez, como um vocal dobrado: a própria voz principal, um pouco atrasada e oscilando no tempo e na afinação como uma cópia em fita, para ser ouvida como uma segunda voz em vez de se fundir com a principal). Até três por seção (ou quantas **Vozes de harmonia por seção** permitir nas Configurações, de uma a seis); uma terça acima e uma sexta abaixo nos refrões é
   um bom começo.
2. Cada voz escolhida tem um **Nível** em relação à voz principal e um **Pan**, seu lugar da esquerda para a direita.
   Valem em cada seção em que a voz canta; um clique duplo num controle o volta ao valor inicial. Solte um enquanto
   uma audição toca e ela continua com a nova mixagem.
3. **Voz principal**, acima das vozes, é a voz do próprio take no novo take. O **Nível** dela a abaixa (até −6 dB)
   ou a aumenta (até +3 dB), com as harmonias junto, para um take cuja voz fica à frente demais; o **Pan** dela a tira
   do centro.
4. Uma seção com **Dobra** tem uma **Abertura**: o quanto a voz principal e a dobra se afastam ali. Em 0 % a dobra
   fica com a voz principal; ao subir, a principal vai para a esquerda e a dobra para a direita, até totalmente à
   esquerda e à direita em 100 %, como em muitos discos dos anos sessenta. Elas se abrem a partir de onde o **Pan** da
   voz principal a coloca, então a dobra não tem Pan próprio.
5. Numa take com áudio, **Ouvir** toca uma seção com a harmonia como a nova take terá (a primeira vez espera a voz
   ser separada), ou sem harmonia quando nenhuma voz está escolhida para você comparar com o original (ligar ou desligar
   vozes durante a audição alterna ao vivo na mesma posição). **Criar take com novas harmonias** cria a nova take, uma take própria no mesmo espaço, e esta fica
   como está. **Renderizar esta partitura**, **Cantar com a letra nova** e **Escrever um plano novo** também levam as
   harmonias de seção escolhidas para o novo take (as escolhas por palavra são redefinidas para o novo tempo; use
   **Limpar tudo** para deixá-las fora). Como em **Renderizar esta partitura**, o editor fecha e o novo take fica escolhido na biblioteca enquanto é feito; edite-o para mudar as harmonias de novo. Uma seção com harmonia fica marcada; o **Limpar** dela tira a harmonia, e **Limpar tudo** tira de
   todas as seções.

**Escolher as palavras.** Num take com áudio, uma voz pode cantar só algumas palavras de uma seção:

1. Clique no botão **Letra** de uma seção (antes de escolher vozes, para pré-selecionar quais palavras quaisquer harmonias
   aplicadas vão cantar, ou depois de escolher vozes para ajustar cada voz separadamente). Na primeira vez, o take é ouvido (depois de separar a
   voz) para encontrar onde cada palavra é cantada, e o quadro avisa enquanto espera.
2. A letra da seção aparece em suas linhas, com uma fileira para cada uma das vozes, na cor daquela voz. Uma palavra
   acesa é uma que a voz canta.
3. Clique numa palavra para ligá-la ou desligá-la naquela voz, ou arraste ao longo de uma fileira para fazer o mesmo
   com cada palavra por onde passar. **Todos** e **Nenhum** definem a fileira inteira.
4. **Ouvir** toca a seção com as palavras escolhidas, e **Criar take com novas harmonias** faz o take com elas.

Até você mudar uma fileira, a voz dela canta a seção inteira, e uma fileira sem palavra acesa deixa a voz em silêncio
ali. Assim uma voz pode levar um refrão inteiro enquanto outra entra só no fim das linhas. As palavras seguem o canto
e não a partitura, e sempre aparecem como a sua letra as escreve; se você mudar a letra, elas são associadas de novo.
Uma seção onde nada é cantado mostra *Nada é cantado aqui* no lugar das vozes, e uma sem letra não tem o botão
**Letra**.

**Uma take ainda a renderizar** recebe a harmonia ao ser renderizada, na mesma take: uma nova música ou cover, ou uma
take com o plano escrito. Escolha as vozes antes de apertar o botão principal. Com uma partitura no editor (a de um
cover, ou um plano escrito) você escolhe por seção da partitura; com o plano ainda por escrever, por seção da letra, a
partir dos títulos dela ([verse], [chorus] e assim por diante), e uma harmonia em *Chorus 2* vai no segundo refrão que
o plano escrever. Se o plano não tiver essa seção, ou a harmonia não puder ser adicionada, o cartão da take avisa. Sem
partitura, a harmonia fica na música inteira.

**Notas escritas no piano roll.** Uma seção cuja [faixa Harmony](#the-piano-roll) tem notas mostra *Notas escritas no piano roll* em vez das vozes: ali as notas escritas são cantadas no lugar delas, com o nível e o pan de **Notas escritas**. Numa take com áudio, escreva-as no piano roll, ouça uma seção com **Audição**, e **Criar take com novas harmonias** cria a nova take, que as mantém na partitura; se a partitura tiver outras alterações também, elas são cantadas quando for renderizada. Uma take ainda a renderizar as canta ao renderizar, sem vozes para escolher.

**Quem canta.** Numa take cantada com uma voz gravada, marcar **Cantar a harmonia com a própria voz do YuE2** faz o
YuE2 cantar a harmonia, a partir do render anterior à voz gravada, para outro cantor atrás da voz principal. Não há mais
nada a escolher sobre a voz da harmonia: ela decorre da altura.

A harmonia parte da voz do take: num take cantado por uma voz gravada, o canto dessa voz, como está na mixagem; em
qualquer outro, a voz separada da música. Uma cópia é reafinada nota a nota para a harmonia, com os intervalos na
tonalidade da música. Só as frases cantadas das seções escolhidas recebem harmonia, um pouco afastada da voz principal
para soar como um segundo cantor com a mesma voz. Uma harmonia segue o ritmo e a letra da voz principal: não consegue
cantar outra linha. Em um take que terminou bem antes da partitura, as últimas seções podem não coincidir com o áudio.
Um take com harmonia abre com as escolhas com que foi feito, e outra harmonia feita a partir dele recomeça do take sem
harmonia. Onde a linha cantada não pode ser seguida (uma parte com várias vozes, ou uma take áspera), a harmonia fica
de fora ali em vez de ser reafinada para uma nota errada, e o cartão da take diz onde. Com uma voz gravada, uma
harmonia só é tão limpa quanto o canto dessa voz: uma voz treinada com gravações claras dá uma harmonia limpa, e
qualquer aspereza passa para a harmonia, onde um nível mais baixo esconde quase tudo.

**Stems de harmonia.** Num take com uma harmonia feita aqui, a janela **Extrair stems** tem **harmonias**, marcada:
cada voz de harmonia vira um stem próprio (*harmony-third-above* e assim por diante, e *harmony-lane-1* para uma linha
da faixa Harmony), com a duração da música toda e em silêncio onde não canta, com seu nível e pan, seco: sem reverb,
para seus próprios efeitos. O stem de vocal é então só a voz principal, separada do take antes da harmonia, então os
stems juntos formam o take, prontos para uma DAW: no zip e no download para DAW.

### Acabamento de produção {#production-polish}

**Acabamento de produção** aplica o LoRA de decodificador Realaudio, de Mothersuperior. O YuE2 puro costuma soar abafado
nos médios; isto separa com mais limpeza instrumentos e vozes. Ligado por padrão.

### Duração {#length}

O limite de duração é um teto rígido, não uma meta. O YuE2 decide quando uma música termina, e ela costuma terminar
sozinha; o limite para a que não termina. Ele começa em 360 segundos, ou no que **Limite de duração de um take novo**
disser em Configurações. Depois abre espaço para a música, para que uma música longa não seja cortada:

- Uma **música ou instrumental a partir de um prompt** tem o limite aumentado quando o plano é escrito, se o plano
  for mais longo: para a duração do plano com cerca de dez segundos de folga. Ele nunca é reduzido.
- Com uma **gravação** escolhida, para um cover ou um instrumental, o limite segue a partitura da gravação,
  arredondado para cima do mesmo jeito.
- Uma **partitura que você escreve, cola ou edita** é medida do mesmo jeito ao ser renderizada, e o limite sobe para caber nela.

Um limite que você digita fica como você definiu, e a página Partitura então avisa quando um plano é mais longo.

Quando uma música não termina como deveria:

- **Um plano muito mais longo que o limite** (mais de um terço acima, e com mais de oito minutos) nem é tomado como música e é escrito de novo.
- **Uma renderização que continua além da partitura** até o limite tem os últimos segundos esmaecidos em vez de cortados, e o cartão dela diz que chegou ao limite.
- **Uma renderização que termina antes de começar a última seção da partitura** (mais rara ainda) é renderizada mais uma vez com uma semente nova antes de ser dada como pronta. Se essa também parar cedo, o cartão diz que ela parou antes da última seção: pressione **Renderizar** de novo para outra tentativa.

---

## Fazer um cover de uma gravação {#covering-a-recording}

1. Solte um arquivo de áudio, de até 2 GB. Ele é guardado uma vez e tem o hash calculado, então o mesmo arquivo nunca é
   guardado duas vezes. Um arquivo de vídeo (MP4, MOV, MKV, WebM e similares) também serve: só o som é mantido, como FLAC.
2. Clique em **Transcrever**. O SheetSage2 escreve a melodia e os acordes na caixa da partitura. Isso fica
   em cache por gravação, então fazer outro cover da mesma música pula essa etapa.
3. Corrija o que ele tiver ouvido errado.
4. Adicione uma letra, escolha um estilo, clique em **Criar cover**.

Para fazer cover de uma gravação que você já tem, abra a lista de gravações e digite parte do nome: a busca encontra gravações e músicas dos corpus, e Enter escolhe a primeira.

**Andamento**, abaixo da gravação, é a velocidade do cover. Começa com o da gravação, e o que você digitar vale só para o próximo
cover: **Voltar a … BPM** volta ao da gravação. Quando a partitura dura muito mais ou muito menos que a gravação, o andamento
provavelmente foi lido errado, e **Usar … BPM** o corrige de vez.

Um cover segue a melodia e os acordes do original enquanto o estilo decide todo o resto, que é
o que faz dele um cover e não uma cópia.

### Gravar uma melodia sua {#recording-a-tune-of-your-own}

> [!NOTE]
> O quanto uma melodia é bem detectada depende da gravação, e um plano construído em torno dela ainda pode falhar ou
> divagar: escreva um plano novo, ou grave a melodia de novo.

No modo **Cover**, **Gravar melodia** abre o gravador. Escolha o que você está gravando em **Entrada**:

- **Voz:** cante ou cantarole em um microfone. **Autotune** pode ajustar a gravação a um tom e uma escala; o
  botão de uma gravação alterna entre a versão afinada e a original para você ouvir o que ele fez.
- **Instrumento:** toque a melodia em um instrumento, por exemplo uma guitarra ligada a uma interface de áudio.
  Toque **nota por nota**: a linha que você toca vira a melodia que é cantada, e acordes
  dedilhados não dão melodia para cantar. Escolha a interface em **Dispositivo**, e em **Canal** o lado
  em que seu instrumento está ligado (a entrada 1 de uma interface costuma ser **Esquerda**). Aumente **Ganho de entrada**
  para um instrumento fraco, mantendo o medidor fora do CLIP. Não há autotune: um instrumento já
  está afinado. O Yeufonic lembra essas escolhas neste navegador.

O metrônomo, a contagem regressiva e o retorno pelo fone funcionam igual para os dois. **Usar como cover** salva a
gravação como gravação, marcada **MIC** ou **INST** na lista. Transcreva-a como qualquer gravação; uma
melodia gravada é transcrita só como melodia, porque acordes adivinhados a partir de uma melodia solta ficariam em
cada refrão de uma música feita com ela (uma gravação transcrita antes disso mantém os acordes até ser
transcrita de novo). De dez a trinta segundos de melodia são mais que suficientes.
**Extrair a letra** não é oferecido para uma gravação de instrumento, porque não há palavras para ouvir: use
**Escrever letra**.

**Você se ouve com atraso?** O navegador acrescenta um pequeno atraso entre o que você canta ou toca e o que
ouve no fone. Se sua interface de áudio tem monitoramento direto (sem latência), use-o
e desligue o **Retorno** do gravador, para se ouvir direto da interface, e uma vez
só. Use fones com fio: o Bluetooth acrescenta o próprio atraso.

#### Expandir para uma música completa {#expand-to-full-song}

Uma melodia gravada costuma ter só alguns compassos. **Desenvolver em música completa** faz o YuE2 planejar uma música inteira
com sua melodia dentro: o plano fica no tom, na fórmula de compasso e no andamento da sua melodia, cada refrão (ou cada verso,
se você escolher) contém sua melodia, e o resto da música é escrito em volta dela. Depois ela é renderizada
como um cover da sua gravação.

- **Tirar a melodia de:** uma gravação curta é usada inteira. Numa mais longa, a melodia é o refrão (ou o verso) dela, se a
  partitura marcar as seções. Você pode escolher outra seção, ou a gravação inteira.
- **Cantada por:** um homem ou uma mulher. Sua melodia se move por oitavas inteiras até onde essa voz canta,
  porque a oitava em que a melodia está escrita decide quem a canta. Se o estilo não nomeia nenhum cantor,
  a voz é acrescentada a ele.
- **Acordes:** uma melodia sozinha costuma voltar do transcritor sem acordes. O Yeufonic então lhe dá
  acordes a partir das próprias notas, para que o planejador tenha uma harmonia a seguir. Acordes que você escrever na
  partitura da gravação são mantidos.
- **Sua melodia** é sempre a partitura da gravação, mesmo que o editor esteja mostrando um take feito a partir
  dela.
- **Estrutura da música:** usada quando a caixa da letra está vazia. Com palavras na caixa, as seções delas são
  a estrutura, e precisam de um **[Chorus]** (ou um **[Verse]**) onde pôr sua melodia.
  A janela diz mais ou menos quanto a música duraria.
- **Letra:** um cantarolar pode ser planejado sem letra. Uma melodia tocada em um instrumento precisa de letra para
  ser cantada, então escreva-a primeiro: **Escrever letra** a rascunha para você.
  Se a caixa só tiver a letra da sua melodia, você ainda escolhe a estrutura, e **Escrever o resto** faz um rascunho para as outras
  seções, para você ler e mudar.
- **Estilo e configurações:** o estilo começa sendo o do editor, e um escolhido aqui vale só para esta música. Todo o resto
  segue a página Cover, como um LoRA de estilo, uma voz gravada ou Avançado+.

### Arquivos MIDI e covers {#midi-files-and-covers}

> [!NOTE]
> Os arquivos MIDI servem para gerar takes diferentes, muitas vezes excêntricos, de melodias originais.

Além de arquivos de áudio gravados, você pode soltar ou enviar arquivos MIDI padrão (`.mid`, `.midi`) diretamente no modo **Cover**.

Quando um arquivo MIDI é enviado:
- **Transcrição automática da partitura:** o Yeufonic analisa faixas e canais para identificar a melodia vocal principal, o acompanhamento e a progressão de acordes, os transcreve para notação ABC e os carrega direto no piano roll. Leads de sintetizador ou melodias vocais sequenciadas em registros mais graves são transpostos automaticamente para uma oitava natural de canto.
- **Letra embutida:** eventos de letra ou de texto embutidos na sequência MIDI são extraídos e alinhados às sílabas da melodia.
- **Onde caem os compassos:** um arquivo MIDI não tem barras de compasso próprias, e alguns começam com a primeira palavra no tempo *antes* do tempo forte. O Yeufonic lê a bateria e o baixo para achar a barra de compasso real e, quando o arquivo começa com essa anacruse, põe as primeiras palavras em um compasso curto próprio para que os acordes e as marcas de compasso caiam onde caem os da música. Um arquivo sem um padrão claro de bateria e baixo fica como está.
- **Letra colada:** as palavras que você cola são encaixadas na melodia inteira de uma vez, uma sílaba por nota, e as notas que sobram ficam na sílaba anterior. As linhas terminam onde a melodia para e começam onde uma frase começa, então uma seção mais longa ou mais curta do que os títulos da letra não desloca mais o resto. Se as palavras forem mais longas do que a melodia comporta, as últimas linhas ficam de fora.
- **Audição completa com SoundFonts:** o player sintetiza o arranjo MIDI em áudio de alta fidelidade com o **FluidSynth** e SoundFonts General MIDI (`.sf2`). A saída é normalizada pelo pico para que gravações MIDI multipista fracas soem presentes e claras sem distorção.
- **Escolher SoundFonts:** em **Configurações** você pode escolher seu banco SoundFont `.sf2` ativo preferido (como *Arachno SoundFont 1.0* ou *JNS-GM 2.0*). Arquivos `.sf2` adicionais postos em `data/models/soundfonts/sf2/` são detectados automaticamente.
- **Retoques no piano roll:** abra o **Piano roll** para revisar ou mudar notas, escolher que faixa é a melodia vocal principal, harmonizar buracos do acompanhamento com **Preencher lacunas**, ou alinhar uma letra recém-colada com **Associar letra**.

### Fazer um cover de uma música de um corpus {#covering-a-song-from-a-corpus}

A análise de um corpus já fez o que um cover precisa: a partitura, as palavras ouvidas na música e
a voz separada. Então, abaixo das suas gravações, a lista oferece **Dos seus corpus**, recolhida por
corpus, com o tom e o andamento de cada música, e um filtro para um grande. Escolha uma música e ela vira na hora uma
das suas gravações, com a partitura e a letra, e nada é executado de novo. As palavras são postas
sob as seções da partitura, como **Extrair a letra** as põe, a menos que você as tenha revisado no corpus,
caso em que chegam como você as deixou. Elas vão para a caixa da letra, substituindo palavras que vieram de
outra gravação; palavras que você digitou ou editou ali só são substituídas se você disser. A caixa Estilo recebe o
estilo com que a música foi aprendida no corpus, o mesmo do chip dela sob um LoRA treinado com ele.

O arquivo é vinculado em vez de copiado quando o disco permite, então não ocupa mais espaço, e fica
se o corpus for excluído. Algumas músicas estão marcadas *score: melody only* ou *score: first 4 min*: a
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
   na frente. Isso mantém o gênero e o clima da música; outro chip, ou as tags do filtro, a levam
   para outro lugar. O andamento e o tom vêm da partitura, diga o estilo o que disser.
5. Clique em **Criar cover**. **Variações** a renderiza depois nas outras interpretações, e
   **Cantar de novo** dá outra voz sobre a mesma partitura, como com qualquer take.

### Fazer cover de um take seu {#covering-one-of-your-own-takes}

Um take também pode virar cover: na janela **Salvar**, **Usar como gravação** o transforma numa gravação, como toca, com partitura e letra, sem rodar nada de novo. Ela aparece em **De takes** no seletor de gravações, para um cover ou um instrumental, pronta na hora. Cante-o em outro estilo, com um LoRA, uma voz gravada ou letra nova na mesma melodia. O take e a gravação compartilham um arquivo, então não ocupa espaço extra, e apagar um deixa o outro. Um take cantado sem partitura não tem uma para trazer: clique antes em **Transcrever**.

O inverso também funciona: clique em **Adicionar à biblioteca** na barra Gravação de origem para adicionar qualquer gravação enviada à biblioteca como um take **Original** (filtrável pelo chip de tipo **Original**), ou clique em **Masterizar original** no painel de um take Cover ou no cabeçalho do Rack de masterização para abrir a gravação original daquele cover diretamente no Rack de masterização. Gravações FLAC são vinculadas por hardlink sem espaço extra em disco (outros formatos são convertidos sem perdas para FLAC), apagar o take Original deixa a gravação de origem intacta, e o barramento **Vocal** do Rack de masterização reutiliza automaticamente quaisquer stems já separados na gravação de origem. Takes Original mantêm partituras transcritas e letras para funcionar no Rack de masterização, Refinar, Stems, Jam, Playlists, Estúdio de artwork e exportações de Salvar.

### Bases de karaokê (experimental) {#karaoke-backing-tracks-experimental}

Você pode criar uma base de karaokê de duas maneiras:

- **No modo Cover:** ative o botão **Base de karaokê** para renderizar um acompanhamento sem voz principal usando o adaptador instrumental, mantendo a letra completa e as notas vocais intactas no piano roll e no visualizador. Escolha o quanto a linha vocal original guia o acompanhamento com **Guia melódico de karaokê**:
  - **Reforço de baixo e refrão:** acompanhamento ancorado no baixo com mais energia no refrão e sem golpes repetitivos da melodia principal.
  - **Baixo contínuo:** acompanhamento contínuo de baixo sem golpes da melodia principal.
  - **Somente acordes:** acompanhamento guiado por acordes sem guia de melodia vocal.
  - **Contínuo:** acompanhamento uniforme e descontraído do início ao fim.
  - **Natural (melodia):** leva toda a melodia vocal para um instrumento (os riffs instrumentais existentes permanecem intactos).
- **A partir de stems extraídos:** separe qualquer música ou cover finalizado (veja [Stems](#stems)) e clique em **Criar faixa karaokê** na linha de stems finalizada. Isso promove o stem `instruments` a um take de karaokê independente, levando junto a letra, a partitura ABC, a capa, a normalização de volume, o mapa de batidas, a sincronização de letra em cache e a voz guia alinhada por amostra do take original.
- **Filtro:** takes de karaokê aparecem no filtro **Karaokê** da biblioteca (separados dos takes normais de **Música** e **Cover**), no espaço atual e em todos os espaços.
- **Sincronização de letra pela forma de onda (`Sync to audio`):** clique em **Sincronizar com o áudio** na barra de ferramentas do visualizador Karaokê, na barra de **Letra** da página **Editar** ou na caixa de diálogo **Salvar como Vídeo de karaokê** para fazer o alinhamento forçado da letra diretamente à forma de onda vocal (usando o modelo multilíngue **MMS-FA** da Meta com **uroman**, compatível com mais de 1.130 idiomas em GPU ou CPU). Em covers de karaokê generativos cuja intro ou ponte tenha duração diferente da gravação de origem, o alinhamento cromático harmônico por compasso mantém tanto a letra sincronizada quanto a **Voz guia** travadas na música. Enquanto a sincronização está em andamento, a pílula de progresso no cabeçalho mostra **Sincronizando letra** com o progresso ao vivo e um botão **Parar**; se o modelo de 1,2 GB foi ignorado durante a instalação, o Yeufonic pede confirmação antes de baixá-lo.
- **Exibição sincronizada e voz guia:** abra o visualizador em tela cheia (`V`) e escolha a cena **Karaokê** para acompanhar a letra sincronizada na base. Quando existe uma voz original (de um conjunto de stems promovido ou da gravação de origem de um cover, incluindo covers criados via **Usar como gravação**), um botão **Voz guia** aparece na barra superior direita para tocá-la baixinho como referência; passe o mouse sobre o botão para abrir um fader vertical de mesa de som (33% por padrão, clique duplo para redefinir).
- **Salvar como Vídeo de karaokê (MP4):** em qualquer take de karaokê, abra **Salvar** e escolha **Vídeo de karaokê** para exportar um MP4 com letra sincronizada gravada na imagem (usando tempos alinhados pela forma de onda quando sincronizado, com um atalho de um clique **Sincronizar com o áudio** se ainda não estiver sincronizado), título da música e contagem regressiva final opcionais, resolução 1080p ou 720p e o fundo que você escolher (**Animação de fundo**, **Capa da faixa**, qualquer cena do **Visualizador** ou **Nenhum** para preto puro). Quando o Rack de masterização do take está ativo, o vídeo exportado usa o áudio masterizado.

### Extrair a letra {#extracting-the-lyrics}

**Extrair a letra**, ao lado de *Transcrever*, escreve o que a gravação canta: separa o vocal, escuta e coloca as linhas sob as seções da partitura. É feito quando você pede, não a cada transcrição, porque leva alguns minutos onde transcrever uma partitura leva segundos.

- **Onde roda.** O vocal é separado, e as palavras ouvidas, na GPU quando o motor tem Demucs e Whisper, e na CPU caso contrário (Configurações, **Usar a GPU para stems e letras**). A barra diz em qual das duas etapas está. O Whisper na GPU e na CPU nem sempre escreve as mesmas palavras para o mesmo vocal, já que nenhum é exato: um vocal difícil, como backing vocals sobre uma voz principal, pode diferir em um quinto das palavras.
- **Fazer de novo.** O vocal separado é guardado, então extrair de novo a mesma gravação vai direto para a escuta, o que poupa a maior parte da espera.
- **A letra fica com a gravação.** Pressione **Extrair a letra** de novo e ela volta direto para a caixa, e você é perguntado se quer extrair de novo, o que vale a pena depois de mudar o método em Configurações. Escolher outra gravação traz a letra dela do mesmo jeito, e uma gravação sem letra apaga a da anterior. Palavras que você digitou ou editou ficam, a menos que você aceite substituí-las.
- **Uma gravação feita a partir de um take** já tem a letra exata, então **Extrair a letra** a coloca na caixa. Depois pergunta
  se a gravação deve ser ouvida em vez disso, o que pode dar erros: pressione **Manter a letra exata** para ficar com ela.
- **Letras de estúdio online (LRCLIB) e sugestão de estilo.** Quando **Busca de letras de estúdio (LRCLIB)** está ativa nas Configurações, o Yeufonic consulta o banco de dados online LRCLIB por artista, título e duração, confere as palavras com o Whisper e insere refrões cantados que o LRCLIB omitiu quando tanto o Whisper quanto a partitura vocal os confirmam. Para melhores resultados na busca, nomeie o arquivo da gravação como `Artista - Título da música` (por exemplo, `The Harbour Band - Glass Orchard.flac`) ou mantenha as tags de artista e título preenchidas. Se a música for encontrada no LRCLIB e houver um gerador de estilo disponível (Gemma local ou LLM externo), o Yeufonic pergunta se você quer executar **Escrever estilo** automaticamente com o artista e a faixa encontrados para preencher a caixa de estilo.

Espere um bom rascunho, não uma transcrição. Comparado com a letra real de duas músicas, o Whisper errou **1,5% das palavras** numa e **25%** na outra, onde voz principal e backing vocals se sobrepõem no último refrão. Ele ouve o vocal inteiro: antes pulava o que o detector de voz tomava por silêncio, o que em vocais cantados era quase a música toda. Leia o rascunho e corrija o que ele ouviu errado, principalmente onde as vozes se sobrepõem.

**Deixar um LLM externo ouvir.** Se um [LLM externo](#external-llm) é o seu provedor, Configurações tem uma opção em *Letra de uma gravação*. Coloque em **LLM externo** e o vocal separado é enviado ao modelo para ouvir as palavras, enquanto o Whisper continua calculando quando cada linha é cantada.

- Precisa de um modelo que aceite áudio, como o Gemini. Nas mesmas duas músicas o Gemini teve **1,5% e 23%**, então os dois estão perto; teste ambos numa música em que o Whisper sofre.
- Quando a resposta do modelo parece uma letra, as palavras dele são usadas, mesmo onde diferem bastante das do Whisper: um vocal enterrado na mixagem é onde o Whisper mais sofre, e o modelo não.
- Se o modelo recusa o áudio, se segura (cortando linhas, ou mandando você para um site de letras, como um modelo pode fazer com uma música que reconhece) ou devolve quase nada, você recebe a versão do Whisper.
- A mensagem no fim diz quem ouviu as palavras.
- Para isso o vocal sai da sua máquina; o Whisper o mantém aqui.

**Numa música de corpus, as duas versões são guardadas.** Quando existem as duas, o painel de revisão da música mostra **Palavras de** com cada versão e o número de palavras, a do modelo externo em uso por padrão. Escolha a outra e as palavras dela vão para a caixa. Na primeira vez que uma versão é escolhida, a letra dela é rascunhada, o que marca as seções com o modelo externo; depois cada versão guarda as próprias palavras, edições e marcação **conferida**, então alternar entre elas é instantâneo e não chama o modelo. Nas linhas do próprio Whisper, qualquer palavra repetida mais de oito vezes seguidas, como um “la” sustentado que ele escreveu centenas de vezes, é cortada para oito.

**Linhas faladas ficam entre parênteses.** O Whisper transcreve fala tão bem quanto canto, então uma introdução falada ou conversa de um videoclipe pode parar na letra de um cover. Uma linha ouvida sem nenhuma nota cantada por perto na partitura transcrita é colocada entre parênteses, e palavras entre parênteses não são ligadas a notas. Confira: apague uma linha que foi falada, ou tire os parênteses de uma que foi cantada.

### Extrair o estilo {#extracting-the-style}

**Extrair o estilo**, ao lado de **Extrair a letra**, ouve a gravação e escreve o estilo dela na caixa Estilo: o tipo de música, quem canta, os instrumentos, o clima e o andamento. Serve para um cover e para um instrumental feito de uma gravação.

- A escuta é feita no seu próprio PC. Na primeira vez, um modelo pequeno é baixado (25 MB).
- O que não é certo fica de fora, e pode haver erros, então leia e mude o que quiser. **Escrever estilo** pode transformá-lo em uma descrição mais completa.
- Você é consultado antes que um estilo que digitou seja substituído.
- Para usar o estilo em uma música nova, pressione **Música** no alto do editor: ele continua na caixa.

---

## Instrumentais {#instrumentals}

O terceiro modo escreve uma peça sem voz. Em vez de letra, ele recebe uma **estrutura**:

| Estrutura | O que o YuE2 recebe | Quem decide |
|---|---|---|
| Deixar o YuE2 decidir | `[instrumental]` | o YuE2 escolhe as seções e a duração delas |
| Seções | `[intro] [verse] [chorus] …` | você escolhe as seções, o YuE2 a duração delas |
| Seções cronometradas | `[intro 0:00-0:15] …` | você escolhe as duas coisas |

Adicione seções com os chips **+**, reordene-as com as setas, e dê a cada uma uma duração no modo com tempos.
**Enviado ao YuE2:** mostra exatamente o que o modelo recebe. O plano escreve as seções que você lista, nessa ordem e nenhuma outra; quanto dura cada uma é o YuE2 que decide, então os tempos são um guia, e uma estrutura muito longa pode terminar antes, onde o planejador chega ao máximo que consegue escrever em um plano. O limite de duração é o teto firme.

Quando um instrumental já tem um plano, a estrutura lista as seções da partitura, para mover, copiar ou remover. **Escrever uma nova estrutura**, abaixo da lista, devolve a estrutura editável, a partir das seções da take: mude-a e **Escrever o plano da partitura** escreve um novo plano em uma nova take; a que estava aberta fica como estava.

### Um instrumental a partir de uma gravação {#an-instrumental-from-a-recording}

**A partir de uma gravação (opcional)** no topo do editor pega uma das suas gravações, como um cover. A
transcrição dela é a partitura, então não há plano a escrever, e o render toca a melodia e os
acordes dela com o LoRA instrumental.

As seções também vêm da partitura: uma por seção da partitura, com os nomes que o LoRA conhece (um *interlúdio* vira ponte). Uma renderização pareia cada seção da estrutura com uma da partitura, por isso o montador sai do caminho delas.

**Reorganizar a música.** Cada mudança reescreve a partitura (a janela Partitura mostra):

- Arraste uma seção para outro lugar, ou mova com as setas.
- Acrescente uma **cópia** de uma seção logo depois dela.
- Tire uma seção com o **✕**.
- **Redefinir**, ao lado do título Estrutura, desfaz o rearranjo: aparece assim que uma seção é movida, copiada ou removida, e devolve as seções como o editor as abriu. Um rearranjo não é salvo sobre a gravação; ele vai para o cover ou instrumental feito a partir dela.
- Num cover, a letra de uma seção vai junto quando ela é movida, copiada ou removida. Uma seção sem notas cantadas, como uma intro, não tem letra.

**Acompanhar.** Enquanto o take toca no editor, a seção em que ele está fica acesa, e clicar duas vezes numa seção pula para ela. Os tempos vêm dos compassos e do andamento da partitura, que a renderização segue de perto na primeira parte de um take e num take renderizado inteiro. Uma renderização que termina bem antes da partitura tocou menos música do que a partitura tem, então a lista pode sair de sincronia com o áudio ao longo da música; uma linha sob a lista diz isso, e quanto.

**A letra e a duração.** Um cover mostra a mesma lista sob a letra, e a letra é associada às seções em ordem, então mude-a como quiser: a lista diz o que ela precisa depois que você acrescenta, remove ou reorganiza seções. A lista também mostra o total contra o limite de duração, e oferece subir o limite quando uma música mais longa seria cortada. Pressione **Criar instrumental** para renderizar.

Um instrumental escrito a partir de uma estrutura também tem partitura, e depois de planejado as seções dele são listadas do mesmo jeito. O
montador de estrutura é o pedido de um plano ainda não escrito, então dá lugar à lista. Reordene as seções e clique em
**Renderizar esta partitura**: as tags de seção do render seguem a partitura editada. Um take que já tem áudio é renderizado como um
take novo ao lado, mude o que mudar, então o original mantém o seu. **Escrever um plano novo** (sob a partitura) continua pedindo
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
para um instrumento, só as tags de seção da partitura são enviadas ao modelo em vez da letra, o
LoRA instrumental é usado, e o estilo perde as tags que descrevem uma voz (“soft male vocal”).
É o jeito de conseguir “esta melodia, sem voz”. Esvaziar à mão a parte Vocal da partitura de uma música não
basta: o render de uma música continua cantando as palavras que recebe.

---

## Jam {#jam}

O Jam serve para experimentar outros takes de uma música que você já tem, sem parar a música: mude o som, o clima, o
andamento ou a voz, faça uma passagem curta, ouça e faça outra.

![Jam: a semente e três passadas no Roll History, a segunda a base sobre a qual a próxima é feita](../guide-images/pt-BR/jam.webp)

**Abrir.** Clique em **Jam** no painel do take, ou aperte **J** com um take escolhido ou tocando. Esse take é o
**Seed**: ele fica no topo do **histórico de Rolls** e começa a tocar. Abrir o Jam de novo no mesmo take volta de onde
você parou. **Novo Jam** volta ao som do Seed e exclui as passagens.

**Os controles.**

- **Som e elementos** são as palavras que descrevem o som: gêneros, instrumentos, produção e ritmo. Clique numa
  etiqueta para adicioná-la ou removê-la, ou digite a sua na busca. Arraste as quatro barras de um elemento para dizer
  quanto ele pesa, de sutil a principal. **Escolher um estilo…** pega os elementos de um estilo salvo no
  editor ou de um integrado. O seletor de **LoRA de estilo** é o do editor, com as intensidades de som e de partitura,
  e uma LoRA treinada num corpus mostra as músicas que aprendeu: clique numa para pegar o som dela. Nenhum dos dois muda o andamento: a passagem mantém o do Seed. Os instrumentos ficam em grupos como Synths, Cordas e Metais: clique em um para abri-lo.
- **Clima** é o painel de Escuro a Brilhante e de Calmo a Energético. Quanto mais longe do centro estiver o ponto, mais
  palavras de clima, dinâmica e interpretação ele põe no estilo, mais coisas a evitar ele acrescenta e mais firme o
  modelo se mantém nelas.
- **Andamento**, em batidas por minuto, de 40 a 240. Um Jam começa no andamento do Seed.
- **Vocal**: Instrumental, Feminino, Masculino ou uma das suas vozes gravadas, com até três palavras de timbre mais um menu suspenso **Personalizado** de timbre vocal (48 timbres, padrão **Nenhum** e memorizado, posicionado no início do estilo enviado), e um botão **Letra** logo ao lado. A voz do próprio Seed canta na oitava do Seed. Com a outra voz, a melodia cantada se move oitavas inteiras se estiver fora da extensão dessa voz (acordes, acompanhamento e letra ficam no lugar, e as marcações `[male]`/`[female]` na letra continuam no comando). Clicar em **Letra** abre o popup completo do editor de letras (com marcações de seção, contagem de palavras e **Redefinir para o Seed**) para ajustar palavras manualmente para o próximo Roll sem sair do Jam nem alterar o Seed na sua biblioteca. Pequenas edições de versos ou palavras que se encaixam na cadência existente mantêm a melodia no **Roll**, enquanto reescritas completas podem gerar vocais embaralhados em um **Roll** travado e exigir **Plan & Roll** (que escreve uma variação melódica mais ampla do Seed; ou comece um novo take no editor principal). Cada passagem guarda a própria letra: clicar ou tocar um cartão no Histórico de Rolls restaura a letra daquela passagem, e **Música completa** usa a letra da passagem que você promove. Você também pode clicar em **Letra** em um Seed instrumental para digitar palavras, escolher uma voz e fazer um Roll cantado. Quando uma voz gravada é escolhida, **Ajustes da voz** logo abaixo de *Tone:* abre todas as treze configurações da voz (incluindo **Gate final**, **Detecção** e **Tom mínimo**) para o Jam, com **Restaurar padrões** na mesma linha de cabeçalho.
- **Sensação** (recolhível) ajusta o que o painel deixa solto. **Tom** leva a melodia e os acordes para outro tom; **Começar em** faz uma passagem curta tocar a partir de uma seção, como o refrão, em vez do início; **Interpretação** e **Fidelidade ao estilo** substituem a escolha do painel sobre a soltura da execução e o quanto o estilo é seguido; **Acabamento** vem por padrão em *Polido (32 passos)* (com *Rascunho (24 passos)* opcional para esboços mais rápidos); **Acordes** define o quão ousados são os acordes de um plano novo, para o Plan & Roll. **Mesmo seed** (ligado por padrão) faz a próxima passagem com o seed da base, para que só mude o que você alterou. **Restaurar padrões** volta o cartão inteiro ao início. Você também pode arrastar os divisores verticais entre os três painéis do Jam para alargá-los ou estreitá-los (clique duplo para restaurar).

Abaixo dos controles, **Estilo enviado** mostra o estilo que um Roll vai enviar e o que ele evita.

**Fazer Roll.** **Roll** cria a próxima passagem. Ela mantém a melodia e os acordes da passagem de que parte e os
renderiza com as suas configurações: a mesma música com outro som. Uma passagem é um trecho curto; a duração fica em
**Duração de uma passagem do Jam** nas Configurações, em Áudio, takes e stems. A passagem que está tocando se repete
enquanto a próxima é feita, e a nova entra com fade quando fica pronta. O número no **Roll** diz quantas coisas você
mudou. Ele toca a melodia que você ouve no Seed: uma edição na partitura do Seed que você não renderizou fica de fora.

**Plan & Roll** escreve primeiro um plano novo a partir da letra do Seed: acordes, groove e estrutura novos. Use quando
a mudança vai além do som, como outro gênero ou outra sensação. Demora mais que o **Roll** e pode mudar bastante a
música. O **Roll** seguinte volta a manter a melodia e os acordes.

**Partir de uma passagem.** Clique num cartão do histórico de Rolls, ou toque-o, para torná-lo a **Base**; uma passagem nova vira a base quando entra com o fade. As configurações dele
voltam aos controles, e o próximo Roll parte dele. O cartão mostra **Base**, e o player e o rodapé da janela dizem de
qual passagem você está partindo. Cada passagem nova diz de qual veio e mostra o que mudou. **Espaço** toca ou pausa a
base. A estrela de uma passagem a marca como favorita, para achá-la fácil entre muitas; é uma marca do próprio Jam, não a estrela da biblioteca. **Sincronizar** no cabeçalho do **Histórico de Rolls** decodifica o Seed e cada passagem concluída na memória para que clicar em **Tocar** em qualquer cartão — ou usar **Anterior / Próxima** no player (**Shift+Esquerda / Shift+Direita**) — alterne instantaneamente no exato mesmo ponto da reprodução, como em **Comparar**. Você também pode combinar **Sincronizar** com o loop **A–B** do player para comparar uma seção específica (como verso ou refrão) entre passagens.

**Ficar com uma.** As passagens ficam fora dos seus espaços. **Música completa** numa passagem renderiza a música
inteira com as configurações dessa passagem, como um novo take no espaço de onde o Jam foi aberto; antes ele pergunta, com o nome do novo take pronto para mudar.
A chave **Loop rápido** / **Música completa** no topo faz o **Roll** renderizar músicas inteiras em vez de passagens.
**Excluir** remove uma
passagem de vez. As passagens ficam até você excluí-las, mesmo com o Jam fechado: Configurações → Armazenamento as
lista como **Passagens do Jam** e pode limpar todas.

**Da passagem à música completa.** **Música completa** começa como a passagem e continua a partir dali, então o começo é o que você ouviu. O som ainda é moldado levando em conta a música toda, por isso a mixagem pode mudar um pouco, e tudo depois da passagem é novo: um efeito ou instrumento de que você gostou pode não continuar. Uma passagem que usou **Começar em** é diferente: a música completa dela começa no início da partitura e é tocada de novo. Passagens mais longas (como 60s ou 90s) deixam você ouvir mais da música antes de escolher.

**Reprodução e padrões.** O Jam compartilha o player fixo na parte inferior da tela — abrir ou fechar o Jam nunca interrompe o que está tocando. **Mesmo seed** vem marcado por padrão. Clicar no link do título que pulsa no canto inferior esquerdo sempre leva você diretamente ao take que está tocando ou reabre a página do Jam onde o passe foi criado.

**Seeds novos, Sync e letra nova.** O dado ao lado de **Roll** faz um Roll com um seed novo, mantendo todas as configurações: a passagem mostra **Novo seed**, e a dica de cada cartão informa o seed dele. **Sync** fica ligado por padrão assim que há duas faixas para alternar; se você desligar, ele fica desligado. **Escrever letra** na janela **Letra** escreve uma letra totalmente nova, como no editor. O **Roll** encaixa a letra nova na melodia que mantém, e ela pode não caber: se sair truncada, use-a com **Plan & Roll**, que escreve uma melodia para ela. A janela avisa.

**Uma passagem no editor.** **Editor** numa passagem abre o editor nela, com todas as configurações com que foi feita, sua partitura e o limite de duração das Configurações, para mudar o que quiser antes de fazer um take com ela. O botão principal é **Renderizar esta partitura**, que mantém a melodia e os acordes da passagem como a **Música completa**; **Escrever um plano novo** na página Partitura escreve outra música. O que você fizer lá é um novo take no espaço do Jam; a passagem fica como está no histórico, e fechar o editor, com ou sem take, volta ao Jam como você o deixou. No Jam de um cover, as passagens não têm **Editor**: são músicas sobre a melodia dele, não covers.

**Teclas:** **Espaço** toca ou pausa, **Esquerda / Direita** avança ou volta 5 segundos, **Shift+Esquerda / Shift+Direita** percorre os passes no histórico, **Cima / Baixo** ajusta o volume, **M** abre ou fecha o rack de masterização, **F** alterna tela cheia, **V** abre ou fecha o visualizador, **L** abre os logs, **?** mostra os atalhos e **Esc** fecha primeiro qualquer janela em primeiro plano e depois o Jam. Com **Sync** ativo, **0** vai direto para o Seed e **1–9** para o Pass #1–#9. O botão **Lyrics** na linha **Vocals** abre o editor de letra para o próximo pass (pequenas edições mantendo a métrica preservam a melodia no **Roll**; reescritas completas podem gerar vocais embolados em um **Roll** travado e exigir **Plan & Roll**, produzindo uma variação melódica mais ampla do Seed). Com mais de nove passagens, **Shift+0** a **Shift+9** vão para as passagens #10 a #19.

---

## Vozes {#voices}

Os chips **Vocal** definem o sexo e o caráter do cantor escrevendo no estilo, para a música inteira.

Para um dueto, ou um cantor nos versos e outro no refrão, ponha indicações de voz na letra e marque
**As vozes seguem as indicações**: veja [A letra](#the-words) em “Escrever uma música a partir de um prompt”. Também funciona para a letra
de um cover.

## Corpus e treinar um LoRA {#corpora-and-training-a-lora}

Um **corpus** é uma pasta de músicas, preparada como conjunto de treinamento para um LoRA de estilo: geralmente um
artista, um gênero ou alguns artistas parecidos.
Abra **Corpus** pelo menu. Vem ligado por padrão; `TRAINING_ENABLED=0` para o app, ou um
motor construído com `WITH_TRAINER=0`, o remove.

**Sem treino.** Com o motor yue2.cpp, ou com o treino desligado, **Corpus** lista em vez disso os LoRAs de estilo instalados: importe um compartilhado, veja os estilos que cada um aprendeu (**Usar numa música nova**, **Salvar como estilo**), baixe um para compartilhar ou exclua-o.

**Os LoRAs na página.** Todos os LoRAs de estilo instalados aparecem, em duas seções: os seus (treinados aqui, ou trazidos com **Importar LoRA**) e os de terceiros (instalados com o Starter Pack, ou colocados à mão na pasta de LoRAs). Com treino, os seus ficam ao lado dos corpus, e um treinado aqui abre pelo seu corpus. A página de um LoRA lista seus estilos aprendidos, com **Baixar LoRA** e **Excluir LoRA**.

**O que o treino precisa.** É a coisa mais exigente que o app faz:

- **O modelo de qualidade total (BF16)**, o recomendado, precisa de pelo menos uns 12,5 GB de memória de GPU (num corte de 3½ minutos; um corte mais longo precisa de mais), quase toda enquanto prepara as músicas. Então uma placa de 16 GB é o mínimo prático, com 32 GB de RAM: o ComfyUI carrega os pesos completos do YuE2 e os caches do conjunto de dados na memória do sistema (no WSL2, ponha `memory=32GB` em `.wslconfig`).
- **O modelo de pouca memória (INT8)** deixa uma placa de 8 GB treinar.
- **Uma placa que não consegue treinar** ainda pode usar LoRAs treinados em outro lugar (**Instalar um LoRA**).
- A janela Treinar avisa quando há menos memória de GPU ou do sistema disponível, então feche antes tudo o mais que use a GPU.

**Os passos:**

1. **Novo corpus.** Dê um nome e uma **palavra-gatilho**, diga se a voz é masculina ou feminina (**nenhuma** para músicas sem vocal: veja abaixo), descreva o som que todas as músicas compartilham e abra a pasta que as contém. Confirme que você tem o direito de treinar com elas e pressione **Ler a pasta**. A pasta é só lida.

   **Um corpus sem vocal.** Escolha **nenhuma** em **Voz** quando as músicas são instrumentais, como música eletrônica e de pista:

   - O app não separa vocal nem escuta palavras, então nada inventa palavras sobre os sintetizadores.
   - A letra de cada música são as tags de seção encontradas na partitura (ou `[instrumental]` quando não tem), a legenda deixa de fora a parte do vocal, e não há revisão de letra: a caixa **Seções** pode ser editada, e uma edição é mantida.
   - O som de cada música é descrito pelo modelo local quando ele está instalado, já que o externo teria só um título.
   - Um LoRA treinado assim pode escrever notas na parte Vocal de um plano, o que faz uma renderização cantar ou cantarolar; o aviso “pode cantar” de um plano mostra isso.
   - Mudar a Voz de um corpus já analisado muda a letra dele de acordo.
2. **Escolher as músicas.** Desmarque as que quer deixar de fora.
   - Quando uma música é preparada, o app guarda uma cópia própria da gravação completa no armazenamento interno de corpus, então um corpus continua inteiro mesmo que a pasta de origem seja esvaziada ou movida depois.
   - Uma gravação de mais de 25 minutos fica de fora, já que muito provavelmente é um álbum ou show inteiro num arquivo. Se houver uma folha `.cue` ao lado, **Dividir em faixas** a corta nas músicas, que tomam o lugar dela no corpus. As faixas vão para a pasta do app; a sua não muda.
   - Músicas mais longas que o limite de GPU do treinador, como faixas de 15 minutos, são cortadas e esmaecidas com segurança num limite de seção musical ao exportar.
3. **Analisar.** O vocal de cada música é separado, a tonalidade, o andamento e as seções são encontrados, e a letra é rascunhada, marcada por seção.
   - Com um LLM externo definido em Configurações, as seções são marcadas pelas palavras ouvidas: os refrões porque as palavras deles voltam, as seções novas pelas pausas. Só as linhas e os tempos são enviados, e as palavras e a ordem nunca mudam. Sem ele, ou se a resposta não contém todas as linhas, as tags vêm da análise musical.
   - **Esboçar de novo**, ao lado de Salvar na revisão de uma música, marca as seções de novo do mesmo jeito sem ouvir a música outra vez, para uma música rascunhada antes, e substitui o que está na caixa.
   - Uma linha sob os botões diz o que está rodando, e a análise ativa aparece no cartão de tarefas e na fila da tela principal. **Parar** termina. Os passos concluídos ficam guardados, então **Analisar** continua de onde parou.
   - **Analisar de novo.** Quando todas as músicas estão analisadas, o botão mostra **Analisado ✓**. Clicar pergunta se você quer reanalisar as sugestões de estilo de todas as músicas com os prompts e as configurações de LLM mais recentes (útil depois de renomear um corpus ou trocar de provedor). Shift-clique em **Analisado ✓** oferece uma reanálise completa do zero (separação de stems, tonalidade, andamento, transcrição e estilos de novo). Cada música também pode ser reestilizada com **Analisar de novo** na revisão dela.
4. **Revisar.** Abra uma música para conferir a letra e marcar **conferida**, e para descrever o som onde ele difere do resto. A legenda de estilo mostra o que o treinador vai ler.
   - **A sugestão de estilo** é o estilo que a análise ouviu na música: gênero, época, instrumentos e clima. Abaixo dela, **Usar em uma nova música** abre + Música com esse estilo na caixa Estilo, e **Salvar como estilo** guarda-o na lista de estilos (em Estilos salvos) com o nome que você der, para qualquer música ou cover. Assim, um corpus de uma só música é um jeito de obter o estilo de uma faixa de que você gosta.
5. **Exportar o conjunto de treino.** Escreve o áudio, a letra e a legenda de cada música. Uma linha sob os botões mostra até onde chegou.
   - O treinador pega só uma parte de cada música, que o app calcula pela memória livre da sua placa de vídeo (uns 5½ minutos numa placa de 16 GB; a janela de registros diz o que escolheu).
   - Uma música mais longa é cortada no fim da última seção dentro disso, esmaecida, e mantém só as palavras ainda cantadas. A linha dela diz “primeiros 3:12 treinados”.
   - Se o treino ficar sem memória, defina a variável de ambiente `TRAIN_MAX_MINUTES` com um número menor, como 3.5: veja o README.
6. **Treinar um LoRA.** Demora bastante, e a GPU fica indisponível para o app até terminar.
   - O progresso aparece sob os botões e na tela principal, onde você pode pará-lo, e o selo do corpus no alto da página pulsa enquanto treina.
   - Treinar de novo guarda o LoRA da última execução com um nome datado, em **Execuções anteriores**, ou o exclui, como você escolher.

### Uma execução que termina antes da hora {#a-run-that-ends-early}

Uma execução pode terminar antes do último passo: **Parar**, uma falha ou a GPU sem memória. A linha sob os botões diz então quando e por quê, e depois de qual passo. A maior parte do trabalho normalmente continua lá: no caminho, o treinador salva um checkpoint a cada 50 passos, e guarda uma cópia do melhor até agora pela perda do planejador.

- **Concluir com o que ele salvou** faz, a partir desses arquivos, o que uma execução completa faz: a melhor cópia, ou senão o último checkpoint, vira o LoRA com o nome do corpus, com a palavra-gatilho, e os checkpoints se recolhem sob ele na lista de LoRAs de estilo. Leva segundos e nenhum tempo de GPU.
- Os últimos passos de uma execução são os que menos mudam o LoRA, então um concluído assim costuma ficar perto de uma execução completa; **Checkpoints** renderiza uma música uma vez em cada passo se você quiser comparar de ouvido.
- Para treinar a execução inteira de novo, pressione **Treinar um LoRA**.

### Executar tudo {#run-all}

**Executar tudo**, ao lado dos três, faz Analisar, Exportar e Treinar um depois do outro, para um corpus que você prefere não esperar: um grande leva horas para analisar. Ele pergunta primeiro o que fazer com um LoRA anterior, e depois continua com a página fechada.

- Ele analisa só o que ainda precisa. Uma música cuja análise falha fica de fora do conjunto de treino e é nomeada sob os botões, e letras que ninguém conferiu são usadas como foram rascunhadas.
- Ele espera qualquer coisa que já esteja usando o motor antes de treinar.
- **Parar** o termina onde está, guardando o que está pronto; parado durante a exportação, ele termina primeiro o conjunto de treino.
- Reiniciar o app o termina, e **Executar tudo** de novo continua.

### Quando a memória da GPU acaba {#running-out-of-gpu-memory}

Um trabalho que fica sem memória de GPU diz isso, com o que tentar: feche outros programas que usem a GPU,
baixe o limite de duração, ou, para treinar, deixe de fora as músicas mais longas. Se o motor falhar e
reiniciar, o trabalho que estava rodando se perde, e isso também é dito.

### O LoRA treinado {#the-trained-lora}

Quando o treino termina, o LoRA aparece na lista **LoRA de estilo** com a palavra-gatilho.

- **As músicas dele.** Escolhê-lo mostra um chip para cada música de que ele aprendeu, sob a caixa Estilo, e clicar num deles põe o estilo daquela música na caixa. Passando de uma dúzia de músicas, uma caixa de filtro e uma fileira das tags que se repetem no corpus (gêneros, climas e instrumentos) as restringem; clique em duas tags para achar músicas com as duas. A lista mostra a primeira dúzia até **Mostrar tudo**.
- **Intensidades iniciais:** veja **Equilibrando Planejador e Som** abaixo.
- **Compartilhar:** pressione **Baixar LoRA** na página do corpus, ou **Baixar** sob o seletor; veja **Compartilhando um LoRA** abaixo.
- **Um LoRA de outra pessoa:** pressione **Importar LoRA** ao lado de **Novo corpus** e escolha o zip dela.
- **Um LoRA treinado em outro lugar com o conjunto exportado:** pressione **Instalar um LoRA** e escolha o arquivo. Ele é adicionado à lista de LoRAs de estilo com a palavra-gatilho deste corpus.

**Excluir um corpus** remove as cópias das músicas que o app fez, as vozes separadas, as letras e
as partituras. A pasta que você indicou, e qualquer LoRA feito com ele, não são tocados.

---

## Direitos autorais e consentimento {#copyright-and-consent}

Com o que você treina, e o que faz com o resultado, é responsabilidade sua pela lei do lugar onde
você mora. O app pede que você declare isso e não verifica: criar um corpus exige que você confirme
que tem o direito de treinar com essas gravações.

Vale saber duas coisas:

- Os pesos do YuE2 estão sob **CC BY-NC 4.0** — uso não comercial, seja o que for que você treine a partir deles.
- Treinar em particular com um corpus e publicar o LoRA ou o que ele produz são atos diferentes. O segundo
  é o que costuma precisar de permissão: de quem tem os direitos das gravações, e para
  uma voz reconhecível, do cantor.

LoRAs que você não treinou têm as próprias licenças: leia-as na página de onde cada um vem
(veja **Onde encontrar LoRAs de estilo** em LoRAs de estilo).

## LoRAs de estilo {#style-loras}

Um LoRA é um arquivo pequeno que inclina o modelo para um som. Ponha um em `models/loras/` e clique em
**Ler de novo** sob o seletor, ou use **Instalar**, e ele aparece na lista **LoRA de estilo**.

Um LoRA de estilo pode ter duas metades, e o seletor mostra quais um arquivo tem:

- **Planejador** molda o que é tocado — o plano de partitura (forma, harmonia, fraseado), e depois a música
  que o render escreve a partir dessa partitura. Age nas duas etapas.
- **Som** molda o áudio — timbre e produção.

Uma força que o arquivo não pode usar fica esmaecida, e um arquivo que este motor não consegue carregar de jeito nenhum é sinalizado
como tal em vez de falhar em silêncio dentro de um render.

### Onde encontrar LoRAs de estilo {#where-to-find-style-loras}

O mais rápido é na instalação: marque **LoRAs de estilo** na página de componentes do instalador (ou, com Docker, rode
`sh scripts/fetch-models.sh --loras`; no Linux, escolha os LoRAs de estilo em `yeufonic setup` ou rode `yeufonic setup --loras`). Isso baixa 41 LoRAs de estilo dos autores deles, 4,2 GB no total, cada um com uma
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
- [Instrumental árabe](https://huggingface.co/akbargherbal/arabic-instrumental-yue2-lora) e [rock de maqam árabe](https://huggingface.co/akbargherbal/arabmaqamrock-yue2-lora), cujas metades de Planejador e Som, publicadas como dois arquivos para `audio.cpp`, são unidas num só arquivo cada

Para adicionar um, baixe o arquivo `.safetensors` dele na aba **Files** do repositório, ponha-o em `models/loras/`
e clique em **Ler de novo**, ou clique em **Instalar** e escolha o arquivo. A página do repositório dá a
palavra-gatilho e as forças sugeridas de cada LoRA: escreva-as em um `.txt` ao lado do arquivo (veja **Descrições** abaixo) e
o seletor as mostra, e põe a palavra-gatilho no começo do Estilo por você. Um LoRA de outro lugar
pode estar salvo em um formato que este motor não sabe carregar: o seletor o sinaliza como tal, e ele não faz mal nenhum.

LoRAs publicados para `audio.cpp` vêm em dois arquivos `.safetensors`, as metades do Planner (`-ar`) e do Sound (`-nar`): escolha os dois juntos em **Instalar** (ou um depois do outro, ou um zip com ambos) e eles são convertidos e unidos num só LoRA. **Corpus → Importar LoRA por URL** aceita o link de um repositório do Hugging Face, ou um endereço direto de um `.safetensors` ou `.zip`, e baixa, converte e une tudo para você.

Cada LoRA traz a licença do autor, que esses conjuntos dão como CC BY-NC 4.0: uso pessoal e não
comercial, como os próprios pesos do YuE2. Leia a licença na página de um LoRA antes de usá-lo, ou de compartilhar o que
ele produz.

### Equilibrar Planejador e Som {#balancing-planner-and-sound}

- **Corpus coesos:** um LoRA treinado com um único álbum ou um som acústico unificado (por exemplo, folk rock dos anos sessenta) aceita forças mais altas, normalmente em torno de **Planejador ~0.85 / Som ~0.80**.
- **Corpus diversos:** se o corpus de treinamento abrange vários gêneros, estilos de produção ou épocas (por exemplo, folk acústico, rock e synth-pop), pesos altos de Som podem causar choques acústicos. Até cerca de **Planejador 0.70 / Som 0.70** o áudio fica limpo mantendo o fraseado melódico e o caráter vocal do artista.
- **Covers:** sua gravação define a melodia, então o LoRA tem menos a moldar e a metade de Som é forçada mais. Mantenha Som perto de **0.50**.
- **Variedade do plano:** com um LoRA treinado a partir de um corpus, **Tranquila** ou **Normal** dão o resultado mais reconhecível. **Tranquila** pode entrar em loop com um LoRA de estilo e um estilo curto, e o plano então dura
  minutos com longas intros repetidas, ou sem nada cantado. Descreva o estilo com mais detalhe (gênero, instrumentos e sensação), ou use **Normal**. Um plano assim, ou um muito mais longo que uma música, é escrito de novo uma vez
  com uma seed nova, e o take falha com uma dica se o segundo sair igual.
- **Achar um bom take:** o caráter do LoRA depende da jogada tanto quanto das forças.
  Entre 0.3 e 0.6 mais ou menos, **Som** muda pouco a voz, então não precisa aumentá-lo.
  **Planejador** muda a interpretação em si, não só a voz, então um valor que vai bem para uma música
  pode ser o mais fraco para outra. Trate-o como a seed: tente alguns (por exemplo 0.6, 0.8 e 1.0) e algumas
  seeds com **Cantar de novo**, e fique com o take de que gostar.
- **Salvar intensidades:** quando achar o par certo para um LoRA, clique em **Salvar intensidades** sob o
  seletor. Escolher esse LoRA então começa com elas, e elas viajam com ele quando você o compartilha.

### Palavras-gatilho {#trigger-words}

A maioria dos LoRAs de estilo é treinada com descrições que **começam** com uma palavra-gatilho, e faz muito pouco
sem ela. O app cuida disso: escolher um LoRA põe o gatilho dele no começo do Estilo,
trocar por outro o substitui, escolher Nenhum o remove, e um render o põe de volta se ele
foi apagado. Você vai ver a palavra aparecer na caixa Estilo — pode editá-la ou movê-la.

### Descrições {#descriptions}

A lista é agrupada por conjuntos. Clique em um título para abri-lo ou recolhê-lo; o seletor lembra quais
você deixou abertos, e o grupo com sua escolha atual sempre abre com ele.

Passe o mouse sobre uma entrada para ler o que ela é, nas palavras do autor, e as forças sugeridas dela. Essas
descrições vêm de um arquivo de texto ao lado do LoRA:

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

Uma execução de treino salva um checkpoint a cada 50 passos: cada um é o LoRA como estava naquele ponto do treino. Eles soam mais ou menos igualmente bem, mas cada um pesa de forma diferente o que aprendeu, então cada um tem o próprio gosto, mantendo o estilo e o som característico com que o LoRA foi treinado.

**Onde ficam.** Ficam sob o LoRA no seletor: **▸ 9 passos** ao lado do nome do LoRA os abre (Configurações pode excluí-los no lugar, para poupar espaço). Um checkpoint cujo LoRA foi excluído fica em **Checkpoints de treino**.

**Tirar alguns.** Pressione **Editar** no corpus: **Checkpoints de treino** lá lista os de cada execução, desta e das anteriores, com os tamanhos. Marque os que vão sair e pressione **Excluir**. O LoRA pronto não aparece na lista; ele tem o próprio **Excluir LoRA**.

**Ouvi-los lado a lado:**

1. Escolha o LoRA e prepare o editor como faria para um take.
2. Pressione **Checkpoints**, ao lado de **Excluir LoRA** (em cinza para um LoRA sem checkpoints).
3. Marque os passos que quer, defina se quiser um limite de duração para esses takes, e pressione **Renderizar**.

A própria ação do editor roda uma vez em cada checkpoint, todas com uma semente, e cada take leva o nome do passo: *Night drive · step 250*, *Night drive · full*. Eles ficam dentro do take aberto no editor ou, para uma música nova, dentro do último deles (veja **Takes dentro de um take**, em A biblioteca). O editor fecha, então você volta à biblioteca onde os takes estão sendo feitos. Uma música ou um instrumental escreve o plano e segue direto para a renderização.

Em uma música ou um instrumental, o LoRA escreve a melodia além de moldar o som, então a mesma
seed não dá a mesma música: cada checkpoint escreve a própria melodia e estrutura. A seed
escolhe entre o que o modelo considera provável, e cada checkpoint pensa um pouco diferente desde a
primeira nota, então os planos se separam em poucos compassos. O que fica é o som. Para comparar só o
som, carregue um plano com **Partitura** e clique em **Renderizar esta partitura** com cada checkpoint por vez.

Arquivos novos aparecem quando o motor olha de novo `models/loras/`, o que ele faz quando as
opções são recarregadas.

### Compartilhar um LoRA {#sharing-a-lora}

Escolha um LoRA e clique em **Baixar** sob o seletor: você recebe um zip com o LoRA e a nota dele.
Para um LoRA treinado a partir de um corpus, a nota traz os estilos aprendidos, então os chips vão com ele.

Para adicionar um que lhe mandaram, clique em **Instalar** e escolha o zip dele, ou um arquivo `.safetensors`
avulso. Ele vai para `models/loras` sob o título **Instalados**, com o nome, a palavra-gatilho e os
chips. **Excluir LoRA** remove o LoRA escolhido, a nota e a linha de grupo dele; **Ler de novo** lê a pasta de novo
depois que você adiciona um arquivo à mão.

---

## Stems {#stems}

Clique em **Stems** em qualquer take. Escolha um modelo, marque as partes que quiser (voz, bateria, baixo, outros,
e guitarra e piano em alguns modelos) e rode. Enquanto a separação ocorre, a pílula de progresso no cabeçalho mostra
**Separando** com porcentagem ao vivo, tempo decorrido e um botão **Parar**.

**Motor de separação de stems (Configurações → Áudio, takes e stems):** escolha entre **Demucs (clássico)** (o
separador multi-stem padrão) e **RoFormer**, que usa **BS-RoFormer** para separações mais limpas de voz e instrumentos
e **Mel-Band RoFormer Karaoke** para manter backing vocals na faixa instrumental enquanto remove apenas a voz principal
(além de predefinições híbridas de 4 e 6 stems combinando BS-RoFormer com Demucs). Os pesos do RoFormer são um complemento opcional do instalador (reutilizando o checkpoint do BS-RoFormer de Vozes gravadas se já estiver instalado); se ainda não estiverem em disco, o Yeufonic pede confirmação informando o tamanho do download antes de baixá-los.

A separação é feita na **GPU** quando o motor suporta o modelo selecionado, como um trabalho na fila do motor: espera um
render em andamento, depois vai rápido, e um render na fila atrás dela espera por sua vez. Um motor construído antes
disso, um LoRA em treinamento (que ocupa a GPU), **Usar a GPU para stems e letras** em Não em Configurações, ou `STEMS_ON_GPU=0` a deixa na **CPU**, que é mais lenta
e nunca atrasa um render. *Ajustado* roda quatro modelos seguidos para uma separação melhor e leva umas quatro vezes
mais.

Para uma faixa de acompanhamento, escolha **Voz e instrumentos** (ou **BS-RoFormer** / **BS-RoFormer + Mel-Band Karaoke** no RoFormer). Divide a música em duas: a voz, e
os **instrumentos**, todo o resto como um único stem. Desmarque **voz** para ficar só com os instrumentos.

Os stems vão para `data/stems/<title>-<id>/`, tocam pelos chips do cartão (mantendo a letra do take original sincronizada no visualizador Karaokê ao ouvir os stems), e são baixados um a um ou em
zip. Em qualquer conjunto de stems finalizado que tenha um stem `instruments`, clique em **Criar faixa karaokê** para promovê-lo diretamente a um take de karaokê independente com letra, partitura, capa, sincronização de batidas e voz guia intactos. Ficam até você excluí-los.

---

## Refinar {#refine}

Um render neural pode deixar artefatos no som: guinchos e chilreios curtos, um assobio fino sobre a música inteira, um
brilho vítreo nos agudos, uma camada de chiado. **Refinar** os tira de um take. Abra com o botão **R** no cartão do
take, o **R** ao lado do **J** no player, ou a tecla **R**. Se esse take já estiver tocando no player principal, o
Refinar assume a reprodução sem cortes na posição atual, e fechar o Refinar enquanto toca (**R**, **Esc** ou o botão de
fechar) devolve a reprodução sem cortes ao transporte principal.

- **De ouvido:** ative os problemas que você ouve e ajuste quanto cada correção age. Acima de 100% uma correção vai além
  do previsto, para você ouvir o que ela pega. **Música completa** tem quatro predefinições, Suave, Equilibrado, Firme e Extremo,
  que definem os controles de De ouvido para você ajustar depois.
- **Cortes direcionados:** para remover um tom incômodo ou uma ressonância em um trecho e faixa de frequências
  específicos sem mexer no resto da mixagem, mude a pílula de ferramenta acima do espectrograma de **Loop** para **Alvo**
  (ou segure **Shift** e arraste a qualquer momento) e desenhe um retângulo sobre ele. É possível colocar até 16 caixas
  alvo por take. Arraste qualquer borda de uma caixa no espectrograma para redimensionar seus limites de frequência ou de
  tempo, arraste o próprio retângulo para reposicioná-lo enquanto ouve ao vivo, ou ajuste com precisão **Lo / Hi Hz**,
  **Profundidade** (0 a -36 dB), **Todos** (aplicar à música inteira em vez de só ao trecho de tempo desenhado) e os
  interruptores de ligar/desligar na lista **Cortes direcionados** na barra lateral.
- **Original, Refinado e Removido** (teclas 1, 2 e 3) tocam juntos, então trocar entre eles é instantâneo. Removido é só
  o que foi retirado: se a voz ou a bateria aparecem claras nele, as correções estão fortes demais. O Refinar acompanha
  1:1 a sonoridade de reprodução normalizada do take (com uma proteção transparente de picos em -1 dBFS) para que entrar
  ou sair do Refinar não tenha salto de volume. **Mesmo volume** toca Original e Refinado no mesmo nível, e **Realçar
  Removido** toca Removido 12 dB mais alto. Num take com masterização, **Com a masterização** toca Original e Refinado
  pela cadeia de masterização ativa em Rust WASM ou Web Audio e atualiza ao vivo quando você ajusta controles numa janela
  aberta do Rack de masterização no mesmo take.
- **Transporte e atalhos:** os botões ao lado de Tocar e os atalhos de teclado acompanham o player principal: **Espaço**
  toca ou pausa, **Home** volta ao início do loop ativo, da caixa alvo selecionada ou do take, **End** salta para o fim,
  as setas **Esquerda / Direita** voltam ou avançam 10 segundos (**Shift + Seta** em passos de 2 segundos) e as setas
  **Para cima / Para baixo** ajustam o volume. Clicar em qualquer ponto da barra **Retirado** salta direto para esse
  ponto da música.
- **O espectrograma** mostra a versão que você está ouvindo, com a faixa **Retirado** embaixo marcando onde mais foi
  retirado. Canal, escala de frequência, faixa, piso e cores podem ser mudados. No modo **Loop**, arraste sobre o
  espectrograma para repetir um trecho em loop: o loop acompanha os ajustes ao vivo enquanto você os muda, e a imagem
  amplia nele. **Música completa** limpa o loop.
- Refinar trabalha no take como foi renderizado, antes da masterização e da normalização. O take guarda seus controles
  deslizantes e cortes direcionados, e o **R** dele fica aceso enquanto os tiver.
- **Manter como novo take** renderiza o take inteiro no servidor exatamente com as mesmas correções e cortes
  direcionados, adiciona-o ao lado do original e fecha o Refinar. O original fica como está.

A audição ao vivo e o redesenho do espectrograma rodam em WebAssembly na CPU do navegador (recorrendo ao servidor em HTTP
remoto sem criptografia); nada extra é baixado, e o Refinar não precisa de GPU.

---

## Clipes {#music-videos}

O Yeufonic pode fazer o clipe de um take. Um cantor o interpreta, com lábios que seguem a letra, as cenas contam uma
história em volta dele, e os cortes caem na batida. Você escolhe quem canta e como deve ser o visual, e o app faz o
resto. Há exemplos em [yeufonic.com/videos](https://yeufonic.com/videos/).

Um vídeo é feito de muitos planos curtos, um depois do outro, que depois são montados. Demora muito mais do que fazer
a música, então comece quando não precisar do computador por um tempo. Tudo roda no seu próprio PC.

### Do que você precisa para os clipes {#what-you-need-for-music-videos}

- **Uma placa de vídeo NVIDIA.** Testado em uma placa com 16 GB de memória de vídeo, em um PC com 64 GB de RAM. O
  modelo de vídeo é maior que a memória da placa, então parte dele espera na RAM do PC. Placas menores também
  conseguem, mas bem mais devagar: um usuário fez vídeos de músicas inteiras em uma RTX 4060 com 8 GB, em um PC com 32
  GB de RAM.
- **O motor ComfyUI**, no Windows, Linux ou Docker. Clipes não funcionam em um Mac nem com o yue2.cpp.
- **Cerca de 60 GB livres no disco:** 40 GB para o modelo de vídeo e o resto para os vídeos.
- **Algo para escrever e desenhar.** A história é escrita pelo modelo de rascunhos de letra (Gemma) ou por um LLM
  externo, e o cantor e as cenas são desenhados pelo FLUX.2 klein ou por um modelo de imagem externo: veja [Uma imagem
  para cada take](#a-picture-for-each-take). Sem eles você ainda pode fazer um vídeo, mas ele segue a imagem do take e
  não tem história própria.

### Adicionar o modelo de vídeo {#adding-the-video-model}

O modelo de vídeo é o LTX-2.5, da Lightricks, um download de 40 GB. O instalador o adiciona para você, mas o deixa de
fora se você não escolher. Se você já tem o Yeufonic, escolha-o na próxima atualização ou execute o instalador de
novo:

- **Windows:** marque **Music videos (LTX-2.5)** na página de componentes do instalador.
- **Linux:** execute `yeufonic setup` e responda sim em **Music videos**, ou execute `yeufonic setup --videos`.
- **Docker:** execute `sh scripts/fetch-models.sh --videos` e depois reinicie o Yeufonic.

Isso também adiciona o Gemma e o FLUX.2 klein, se você não os tiver, para que o app possa escrever a história e
desenhar as cenas. O que você já tem fica como está. O LTX-2.5 tem uma licença própria, a
[LTX-2.x Community License](https://huggingface.co/pshields/yeufonic-video-models/blob/main/LICENSE), que você aceita
ao adicioná-lo.

Agora aparece um botão **Vídeo** no painel do take. Se faltar um arquivo, a aba **Vídeo** do Estúdio de artwork diz
qual é: execute o instalador de novo e ele baixa o que falta.

### Seu primeiro vídeo {#your-first-video}

Escolha um take e pressione **Vídeo** no painel do take. O take precisa antes de uma imagem, porque é dela que o vídeo
parte. Deixe **Guiado** ligado: ele leva você por cinco passos, e nada é feito até você pressionar o botão embaixo.

1. **Cantor.** Diga quem canta: uma foto, alguém que o app desenha para você, a pessoa da capa ou ninguém. Um
   instrumental pula este passo.
2. **Visual.** Escolha um visual e um formato: paisagem para TV ou YouTube, vertical para o celular, ou quadrado.
   Depois pressione **Escrever a história**.
3. **História.** Leia e mude as palavras que quiser. **Escrever outra** dá outra diferente. Quando gostar, pressione
   **Desenhar as cenas**.
4. **Cenas.** Agora há uma imagem para cada plano. Este é o melhor momento para corrigir, porque uma imagem é rápida
   de redesenhar e um plano não. Clique em uma para ouvir a parte dela na música, mudar o que acontece ou desenhá-la
   de novo. Depois pressione **Fazer o vídeo**.
5. **Vídeo.** Os planos são feitos um de cada vez, e você pode ver cada um assim que fica pronto. Depois do último,
   eles são montados e o vídeo toca.

Você pode fechar a janela e continuar usando o app: o indicador na barra de cima mostra em que ponto está o vídeo. As
músicas que você começar nesse meio-tempo esperam ele terminar. **Parar** guarda os planos já feitos, e **Continuar**
faz o resto mais tarde.

Para voltar um passo, clique no nome dele em cima. Voltar não muda nada até você pressionar o botão daquele passo.

### Escolher o cantor {#choosing-the-singer}

- **Uma foto** funciona melhor se for nítida e bem iluminada, com uma só pessoa de frente para a câmera. Adicione uma
  com **+** ou escolha uma que você já usou. **Todos os retratos** mostra as dos seus outros takes.
- **Várias fotos da mesma pessoa** ajudam o cantor a parecer certo de todos os lados. Adicione até dez: com uma
  escolhida, clique no pequeno **+** de cada uma das outras. Inclua uma que mostre bem o rosto de frente. Da cintura para
  cima funciona melhor.
  Na primeira vez que você pressiona o pequeno **+**, aparece a pergunta **Quem é?** Escolha **O mesmo cantor**.
- **Desenhar alguém** cria um cantor a partir de algumas palavras, como *uma mulher na casa dos trinta, cabelo escuro
  e curto, jaqueta jeans*. **Enriquecer com LLM** transforma antes essas palavras em uma descrição completa, o que
  costuma dar uma imagem melhor.
- **Uma imagem de outro app** é uma boa escolha para um personagem específico ou um estilo desenhado. Faça-a na
  ferramenta de imagem que quiser e adicione-a com **+** como foto.
- **Dois cantores:** quando a letra marca linhas com `[male vocal]` e `[female vocal]`, o passo pergunta quem canta
  cada uma. Linhas marcadas com `[both vocals]` mostram os dois juntos.
  Em uma cena, escreva *o cantor*, *a cantora* ou *os dois cantores* para escolher quem aparece.
  Uma letra que não marca ninguém também pode ter dois cantores: pressione **Adicionar um segundo cantor** e cada linha
  vai para o homem ou a mulher, conforme quem se ouve. Se estiverem invertidos, pressione **Trocar as vozes**.
  Você também pode pressionar o pequeno **+** de um retrato e escolher **Segundo cantor**. Se a história já estava escrita, pressione
  **Escrever outra** na etapa **História** para ter os dois nela.
- **Detalhes,** abaixo da imagem do cantor, mantém a aparência dele de uma cena para outra. Escolha cabelo, barba,
  óculos e roupas, ou descreva você mesmo com **Personalizado…**, e acrescente o que mais quiser, como uma cicatriz. O
  que fica em **Como na imagem** segue a foto. Com **Preencher a partir da imagem**, o Gemma olha a imagem e preenche o
  que você não definiu.
- **Humor do cantor** também está em **Detalhes**: feliz, triste, bravo, neutro, empolgado ou relaxado. É a expressão
  dele ao cantar. Um plano pode ter um humor próprio: veja [Mudar um plano](#changing-a-shot).
- **Seus cantores são desenhados uma só vez** para cada lugar e visual. Se você desenhar as cenas de novo, ou voltar a um visual
  anterior, as mesmas imagens são usadas.

### Escolher um visual {#choosing-a-look}

O visual decide o lugar, a luz e quanta história há. A história em si é escrita para a sua música a cada vez, então o
mesmo visual dá um vídeo diferente para cada música.

| Visuais | O que você recebe |
|---|---|
| **Como a capa** | O mundo da imagem do take |
| **Interpretação**, **Ao vivo** | Principalmente o cantor. Ao vivo é um show, filmado de uma dúzia de maneiras diferentes, com cortes mais rápidos onde a música cresce |
| **História**, **Viagem de carro**, **Mistério** | Um curta-metragem com o seu cantor |
| **História de amor**, **Coração partido**, **Festa em casa**, **Filmes caseiros**, **Mundo em miniatura** | Um curta-metragem com personagens próprios. O seu cantor só aparece nos planos cantados. Com dois cantores, **História de amor** é sobre eles |
| **Animação**, **Anime**, **Livro ilustrado** | Desenhado ou pintado, com o seu cantor na história |
| **Sonhador**, **Cidade neon**, **Campo aberto** | Um lugar e uma atmosfera mais do que uma história |
| De **Anos 1960** a **Anos 2000** | O estilo de uma década, da psicodelia ao hip-hop |

### Mudar um plano {#changing-a-shot}

De vez em quando um plano sai errado: uma mão estranha, um rosto que não ficou bem. Não é preciso refazer o vídeo
todo.

1. Clique no plano, na fileira abaixo do vídeo.
2. Escolha o que fazer: **Fazer este plano de novo**, mudar as palavras dele e pressionar **Usar estas palavras**,
   transformá-lo em uma cena ou em um plano do cantor, **Mudar o cantor**, ou escolher outro **Humor do cantor**.
3. Faça o mesmo com outros planos e depois pressione **Fazer as mudanças**.
4. Quando gostar do que vê, pressione **Montar o vídeo** para fazer o vídeo final.

Alguns planos continuam o anterior, então mudar um muda também o seguinte; o app avisa quando. **Voltar ao anterior**
desfaz uma mudança de que você não gostou.

### Assistir e salvar um vídeo {#watching-and-saving-a-video}

- **Baixar** salva o vídeo como MP4, pronto para compartilhar. Se você masterizou a música, o vídeo tem o som
  masterizado. **Salvar** no cartão do take também pode fazer um: escolha **Vídeo** e marque **com o clipe**.
- Um take com vídeo tem um botão de vídeo no cartão.
- **Playlists → Vídeos** lista todos os takes que têm um e toca um depois do outro.
- No **Visualizador** (V), a cena **Vídeo** o mostra em tela cheia.
- **Um take pode ter vários vídeos.** Fazer outro mantém os que você tem. A lista **Vídeos** na aba Vídeo mostra cada um
  com o seu tamanho: clique em um para vê-lo, ou em **Usar isto** para que o cartão, o Visualizador e **Salvar** o usem.
- **Para liberar espaço,** exclua um vídeo com **×**, ou clique em **Remover** ao lado dos planos dele. O vídeo continua
  tocando sem eles, mas os planos não podem mais ser mudados um a um.
- **Um vídeo que nunca foi terminado** também está na lista, e **Trazer de volta** o devolve para você poder continuar. Os
  três últimos de cada formato são guardados.

### Controle total {#full-control}

**Controle total** mostra todas as configurações de uma vez, para quando você sabe o que quer. Não é preciso para
fazer um bom vídeo, e você pode alternar entre os dois a qualquer momento. **Guiado** lista o que você mudou ali e
pode voltar ao normal.

- **Qualidade:** *Rascunho rápido* é pequeno, para avaliar os planos antes de finalizar o vídeo em alta qualidade.
  *Alta qualidade* é a que o modo guiado usa. *Melhor qualidade* tem mais detalhes, principalmente nos rostos, demora
  mais e precisa de uma placa com 16 GB.
- **Ritmo dos cortes:** de quanto em quanto tempo a imagem muda.
- **Cenas sem o cantor:** quanto da música mostra a história e quanto mostra o cantor.
- **Entre as cenas:** um corte simples, uma fusão, um fade e outros, ou uma mistura.
- **Granulação de filme:** uma granulação leve, como em película. O arquivo fica várias vezes maior.
- **Duração:** a música toda ou um trecho dela. **Prévia** faz alguns segundos para avaliar as configurações.
- **Storyboard:** uma janela para planejar o vídeo parte por parte: o lugar, o clima, a luz e o que acontece em cada
  seção da música. Clique em um plano do cantor para dar a ele um **Humor do cantor** próprio.

### Compartilhar um vídeo {#sharing-a-video}

Diga que o vídeo foi feito com IA quando o compartilhar. Muitos sites pedem isso, e a licença do modelo de vídeo
também. Pergunte antes de usar a foto de uma pessoa real: é o rosto dela. Veja [Direitos autorais e
consentimento](#copyright-and-consent).

### Se um vídeo der errado {#if-a-video-goes-wrong}

- **Faltou memória ou parou no meio.** Os planos prontos ficam guardados. Feche outros programas que usam a placa de
  vídeo, abra a aba **Vídeo** de novo e pressione **Continuar**. Se continuar acontecendo, use *Alta qualidade* e não
  *Melhor qualidade*.
- **Os lábios não batem com a letra.** Confira se a letra é a que realmente se canta e depois faça esse plano de novo.
  O plano segue a letra como está escrita.
- **Um plano parece distorcido.** Faça-o de novo. Se sair igual, use palavras mais simples, com uma só coisa
  acontecendo.
- **As cenas não combinam com a música.** Volte a **História** e mude as palavras ali, ou pressione **Escrever
  outra**.
- **Aparece alguém que não é o seu cantor.** Isso é mais raro quando uma das fotos mostra bem o rosto de frente. Faça o
  plano de novo, ou coloque a pessoa certa com **Mudar o cantor**.
  Em uma cena, mencione o cantor nas palavras dela para ter o seu cantor nela. Você pode escrever no seu idioma.
- **O cantor muda de uma cena para outra,** com barba em uma e sem barba na seguinte. Abra **Detalhes** abaixo da imagem
  dele, escolha como ele deve aparecer e desenhe as cenas de novo.
- **Os vídeos ocupam muito espaço.** Cada vídeo pronto fica até você excluí-lo. [Armazenamento](#storage) lista os
  vídeos de todos os seus takes e pode remover muitos de uma vez, ou só os planos deles.

---

## Parar, excluir e começar de novo {#stopping-deleting-and-starting-again}

O que o motor está fazendo aparece na barra de cima, ao lado do nome: uma pílula com o trabalho, o tempo dele, uma linha
na base mostrando até onde chegou, e quantos trabalhos esperam atrás. Nada mais na página muda quando um
trabalho começa ou termina. Clique nela para o cartão de trabalhos: a etapa, **parar**, e **A seguir**, os trabalhos em espera, cada um com
**cancelar**.

Um take na fila ou em andamento mostra **Cancelar** no cartão, e **parar** no cartão de trabalhos para aquilo em
que o motor estiver trabalhando. O título de um take no cartão de trabalhos, na lista **A seguir** dele, ou no player no
pé da página leva você ao take: ao espaço dele, limpando qualquer busca ou filtro que o esconda. Excluir um take para o trabalho dele e remove os stems. **Excluir** ao lado de uma
gravação remove o arquivo e os stems dele; os covers feitos a partir dela mantêm o áudio e a partitura, mas não podem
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

Os takes moram em **espaços**: um espaço por música, por álbum, ou para rascunhos. O nome do espaço acima dos takes é o que está sendo mostrado, e tudo o que você faz vai para lá.

- **Escolher um:** clique no nome para ver a lista de espaços. Digite para achar um pelo nome, ou escolha com as setas e Enter. Os cinco usados por último vêm primeiro, depois todos os espaços, cada um com quantos takes tem.
- **Novo espaço**, **Renomear este espaço**, **Importar take** e **Excluir este espaço** ficam no pé da lista. Excluir um take ou um espaço move os takes para **Trash**, no fim da lista de espaços, onde você pode restaurá-los ou movê-los de volta. Excluir um take de **Trash**, clicar em **Esvaziar Lixeira** ou liberar Trash em **Configurações → Armazenamento** remove os arquivos do disco permanentemente.
- **Mover um take:** o botão de pasta num cartão move aquele take para outro espaço, com os takes que ele contém.
- **Starter Pack:** uma biblioteca opcional com curadoria de takes prontos para ouvir e editar, instalada no espaço **Starter Pack** com suas capas, configurações de masterização, gravação de cover, voz e LoRAs de estilo (pulando qualquer LoRA ou voz já presente e nunca sobrescrevendo takes existentes). Ativado por padrão em instalações novas no Windows, Linux nativo e macOS, e pulado por padrão em atualizações de quem já usa o app; adicione quando quiser com `sh scripts/fetch-models.sh --demos` (Docker), `yeufonic setup --demos` (Linux nativo), `setup.sh --demos` (macOS) ou marcando **Starter Pack (demo songs)** no instalador do Windows. Adicionar `--reinstall` depois de `--demos`, ou marcá-lo de novo no instalador do Windows, traz de volta os takes de demonstração que você apagou (ou o espaço inteiro); os que ainda estão em um espaço, editados ou não, ficam como estão.
- As gravações são compartilhadas por todos os espaços, então uma gravação pode virar cover em vários.

### Takes dentro de um take {#takes-inside-a-take}

**Variações**, **Tentar mais** e **Checkpoints** fazem cada um vários takes de uma música. Eles são guardados
**dentro** do take de onde vieram, para que o espaço liste suas músicas e não cada render de cada uma.
Checkpoints é clicado no editor: com um take aberto ali, os takes dele vão para dentro desse take; para
uma música nova, que ainda não tem take, o take do último checkpoint marcado (o LoRA concluído, quando
está entre eles) contém os outros.

- **O botão Dentro** aparece entre os botõezinhos no topo de um cartão quando o take dele contém
  takes, prontos ou ainda em andamento, e fica **aceso em laranja**. Passe o mouse sobre ele para ler quantos estão
  prontos e quantos faltam. O próprio cartão é bem mais claro que os outros (no
  tema claro, um tom quente), para que um take com takes dentro se destaque em uma lista. (O botão do rack de masterização ao lado acende em verde do
  mesmo jeito quando o take está masterizado.)
- **Clique nele** e um painel se abre sob o cartão com os takes que ele contém, cada um no próprio cartão. Um
  take aparece ali quando está pronto; enquanto é feito, só o take a que pertence é mostrado.
  Clique de novo no botão, ou em **Fechar**, para fechá-lo.
- **Um take dentro de outro é um take como qualquer outro.** Toque-o, marque com estrela, salve, separe em
  stems, renomeie, e clique duas vezes para abrir a música e a partitura dele.
- **Um nível só.** Um take dentro de outro não contém nenhum, então o cartão dele não tem Variações nem Tentar
  mais, e **Checkpoints** no editor fica esmaecido enquanto ele for o take aberto ali. **Tirar** (a seta saindo de uma caixa) o transforma em um take próprio na lista do espaço, e aí ele pode.
- **As ferramentas da lista seguem o painel.** Enquanto há um aberto, **Selecionar tudo**, **Favoritos**, os botões
  de tipo, **Comparar**, **Excluir** e anterior e próximo do player agem sobre os takes do
  painel. O take cujo painel está aberto fica na página digam os filtros o que disserem.
- **O que toca dentro aparece fora.** Se você fechar o painel enquanto um dos takes dele toca,
  o botão Tocar do take que o contém brilha em dourado, para você ver de onde vem o
  som. O verde continua indicando que é esse mesmo take que está tocando.
- **A busca os encontra** como a qualquer outro take, onde quer que estejam. Enquanto há uma busca, o que ela
  encontra aparece como cartões simples, e um take que está dentro de outro diz em qual.
- **Excluir um take exclui os takes que ele contém.** O aviso diz quantos. Tire antes os que quiser
  manter.

Takes feitos antes de isto existir ficam onde estão, lado a lado na lista.

### Cartões {#cards}

Cada cartão nomeia as configurações que deram forma ao take — Harmonia, Interpretação, a voz gravada, Variedade do plano, o LoRA e as intensidades, a semente, o motor que o renderizou e a idade dele —, então um cartão se lê como a receita que o fez. Um título fica sempre numa linha, terminando em … quando é longo; passe o ponteiro sobre o título, as configurações ou o estilo de um cartão para ler tudo.

**Takes com o mesmo nome são numerados.** Os covers recebem o nome da gravação, então o segundo take de um nome mostra **#2**,
o terceiro **#3**, e assim por diante. Um take mantém o número quando outro é excluído.

**Nota**, a caneta entre os botões pequenos de um cartão e na fileira de cima do editor, guarda algumas palavras suas sobre o take: para que ele serve, a parte que fica, o que cortar. A caneta fica acesa enquanto o take tem uma nota, e passar o mouse sobre ela mostra a nota. **Pesquisar takes** também encontra takes pelas notas, e o arquivo de receita do take (Salvar → Take) leva a nota. Um take feito a partir dele começa sem nota.

**Salvar** pergunta em que formato baixar o take. Começa com o que você salvou da última vez, e sem nada escolhido na primeira.

- **FLAC, WAV ou MP3:** o áudio. Um FLAC ou MP3 também leva o andamento e a tonalidade da partitura do take, que DAWs e programas de DJ leem. Um FLAC ou MP3 leva também a imagem da capa e a linha do artista (da aba Texto do estúdio de arte); um WAV, o artista.
- **Para uma DAW:** um zip com o take em WAV de 24 bits, seus stems se houver, a partitura em MIDI e ABC, uma folha de acordes com andamento e tonalidade, e a receita. Com o rack de masterização ligado, o WAV sai masterizado.
- **Vídeo**, para um take com imagem: um MP4 da música que mostra a imagem que o cartão mostra (vídeo H.264, áudio AAC a 192 kbps). Apps de mensagem como o WhatsApp enviam e tocam como vídeo, onde um arquivo de áudio vai como documento.
- **Incluir faixa de clique:** uma caixa abaixo dos formatos que adiciona uma faixa de clique em MP3 com detecção de batidas seguindo o tempo real do take desde 0:00 (com tempos fortes acentuados). Com FLAC, WAV, MP3 ou Vídeo escolhido, agrupa ambos em um único zip; com **Para uma DAW** coloca a faixa de clique diretamente dentro do zip da DAW; sem nenhum formato escolhido, salva o MP3 do clique sozinho (ou no zip com **Take**). Usa o Beat This! na CPU e guarda em cache as batidas detectadas ao lado do áudio.
- **Take**, ao lado deles: a receita do take, para guardar, compartilhar ou importar. Veja [Arquivos de take: salvar e importar](#take-files-saving-and-importing).
- Com o rack de masterização ligado, todos os formatos têm o som masterizado.

**Pesquisar takes** acha os takes com cada palavra que você digita em algum lugar do título, do estilo, da letra ou do nome do LoRA, sem diferenciar maiúsculas. Procura no espaço mostrado; **Todos os espaços**, ao lado assim que você digita, procura em todos, e um cartão de outro espaço diz de qual. × ou Esc limpam. A caixa começa vazia toda vez que a página abre, e oferece suas últimas pesquisas que acharam algo: clique numa, ou escolha com as setas e Enter.

**Escolher o que aparece, e como:**

| Controle | O que faz |
|---|---|
| **Música**, **Cover**, **Instrumental** | Mostram takes desses tipos: acenda um ou mais, ou nenhum para todos. |
| **Favoritos** | Mostra só os takes com estrela; clique de novo para mostrar todos. |
| Os ícones de layout | Cartões **confortáveis** mais largos com mais do prompt, ou **compactos** mais estreitos; a **largura toda** da janela ou uma coluna centralizada; cada take **recolhido** à linha de título. Os que estão em uso ficam acesos em verde; passe o ponteiro sobre um ícone para ler o que um clique faz. |

Enquanto os takes estão recolhidos, o botão no canto superior direito de um cartão abre só aquele cartão, e um clique em qualquer lugar fora dele o recolhe de novo. Um cartão recolhido com stems mostra uma etiqueta **Stems**, que o abre do mesmo jeito.

**Selecionar takes.** Marque takes e a fileira oferece o que dá para fazer com eles, no lugar dos tipos e do layout: quantos estão escolhidos, **Comparar**, **Excluir** e **Concluído**, que os desmarca. **Selecionar tudo**, no fim da fileira, marca todos os takes mostrados.

### Arquivos de take: salvar e importar {#take-files-saving-and-importing}

Um arquivo de take é a receita de um take: tudo o que o fez, menos o áudio, num arquivo pequeno (`<title>.yeufonic.json`), para guardar, compartilhar com outra pessoa que use o Yeufonic ou importar de novo. Um take feito a partir de uma gravação pode levar essa gravação, e qualquer take o seu áudio, para chegar inteiro.

**Salvar.** Em **Salvar**:

- **Take**, ao lado deles: a receita do take, um arquivo pequeno (`<title>.yeufonic.json`) com a letra, o estilo e a partitura, as sementes e configurações, os LoRAs pelo nome e as configurações do rack de masterização, mas não o áudio. Com um formato escolhido também, os dois vêm num zip; pressione de novo o formato escolhido para salvar só a receita. O arquivo não contém nada da sua instalação (nem caminhos, nem ids, nem chaves), então pode ser guardado, ou compartilhado com outra pessoa que use o Yeufonic.
- **com a gravação**, uma caixa sob Take para um take feito a partir de uma gravação (um cover, ou um instrumental a partir de uma gravação): a gravação, como foi enviada, vai junto, em `recording/` dentro do zip, para importar o take inteiro.
- **Usar como gravação**, em Salvar: o take, como toca, vira uma gravação com partitura e letra, listada em **De takes** quando você escolhe uma gravação para um cover ou um instrumental. Nada é baixado e não ocupa espaço extra: o take e a gravação compartilham um arquivo, e apagar um deixa o outro.

**Importar.** **Importar take**, na lista de espaços, cria um take novo no espaço mostrado a partir de um arquivo assim; soltar o arquivo na biblioteca faz o mesmo. O take contém o plano, pronto para renderizar, então pode ser conferido ou mudado antes.

| A importação contém | O take chega como |
|---|---|
| Só o arquivo de take | o take com o plano, pronto para renderizar; um cover continua cover, renderiza a própria partitura e é vinculado à gravação assim que ela estiver na biblioteca |
| O arquivo de take e a gravação | o cover inteiro, vinculado à gravação |
| O arquivo de take e o áudio | o take já pronto para tocar |
| Os três | o cover inteiro, pronto |

- Qualquer um dos motores pode renderizá-lo: a mesma partitura e semente no mesmo motor dão um take muito parecido, no outro motor um diferente.
- Um LoRA que ele cita e que não está instalado aqui é avisado na importação, para você instalá-lo ou escolher outro antes de renderizar.
- Um take chega como o tipo com que foi salvo, com todas as configurações. Importe um zip salvo com o áudio, a gravação ou ambos, ou escolha o arquivo do take junto com a gravação: a gravação entra na biblioteca (ou a mesma que já está lá é usada) e o take é vinculado a ela; com o áudio, o take chega pronto para tocar. Um cover importado sem a gravação renderiza a própria partitura, e é vinculado à gravação assim que ela for importada ou escolhida para ele no editor.
- **A harmonia vocal** vem junto, por seção da letra (o segundo refrão, por exemplo), com o nível e o lugar de cada voz. Importado sem o áudio, a harmonia é adicionada quando o take é renderizado. Importado com ele, a harmonia está nesse áudio, então uma harmonia nova renderiza o take de novo em vez de ir por cima.

### Uma imagem para cada take {#a-picture-for-each-take}

Cada take novo ganha uma imagem da música.

- **Onde aparece:** de leve atrás do cartão do take, no alto do painel do take quando você o escolhe, e atrás do editor quando o take está aberto lá.
- **Quando é feita:** desenhada neste PC, espera até nenhuma música estar sendo feita, então nunca atrasa um plano nem uma renderização, e aparece pouco depois de a música ficar pronta. Desenhada por um LLM externo, é feita enquanto o take renderiza.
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
| Quando roda | na GPU quando nenhuma música está sendo feita: depois da sua música, nunca no caminho dela | ao lado dos renders, enquanto rodam |
| O que você configura | uma opção na instalação | o LLM externo em Configurações, com um provedor que ofereça um modelo de imagem |

**Para desenhar neste PC, instale o FLUX.2 klein.**

- **Windows:** marque **FLUX.2 [klein]** na página de componentes do instalador. Ele não vem marcado
  a menos que você o escolha. Um app instalado recebe a mesma página ao atualizar, ou rode o instalador de novo
  pela página da versão: a caixa é lembrada depois, e uma atualização nunca o baixa duas vezes. São
  três arquivos, cerca de 8 GB no total.
- **Mac:** responda sim quando a janela de configuração perguntar, ou feche o Yeufonic e rode `setup.sh --pictures`.
- **Linux:** escolha **FLUX.2 klein 4B** durante a configuração (ou rode `yeufonic setup --picture-model 4b`).
- **Docker:** rode `sh scripts/fetch-models.sh --pictures`, que põe os três arquivos em `models/`
  (`diffusion_models`, `text_encoders` e `vae`) e verifica cada um, e depois reinicie o app com
  `docker compose restart app` para que ele os encontre.

**Como instalar manualmente modelos de imagem opcionais (FLUX.2 klein 9B e FLUX 3 klein).** O Yeufonic nunca baixa automaticamente modelos FLUX restritos ou de licença não comercial; baixe os arquivos uma vez e coloque-os na pasta de modelos. Instale primeiro o **FLUX.2 klein 4B** (acima): ambos os modelos compartilham o mesmo VAE (`flux2-vae.safetensors`) e, no `yue2.cpp`, essa etapa também configura o servidor de imagens.

Onde fica a pasta de modelos (tanto o **ComfyUI** quanto o **yue2.cpp** leem exatamente a mesma pasta em cada plataforma):

| Plataforma | Pasta de modelos | Como reiniciar o Yeufonic após copiar |
|---|---|---|
| **Windows** | `%LOCALAPPDATA%\Programs\Yeufonic\engine\ComfyUI\models\` (ou `<pasta de instalação>\engine\ComfyUI\models\`) | Clique com o botão direito no ícone do Yeufonic na bandeja do sistema → **Sair**, depois abra o Yeufonic novamente |
| **Linux** | `~/.local/share/yeufonic/engine/ComfyUI/models/` (ou `$YEUFONIC_HOME/engine/ComfyUI/models/`) | Execute `yeufonic stop` e depois `yeufonic start` (ou feche e reabra pelo menu de aplicativos) |
| **Mac** | `~/Library/Application Support/Yeufonic/engine/ComfyUI/models/` | Encerre o Yeufonic (`⌘Q`) e abra novamente |
| **Docker** | `models/` dentro da pasta do Yeufonic | Execute `docker compose restart app` |

Dentro dessa pasta, coloque modelos de imagem em `diffusion_models/` e codificadores de texto em `text_encoders/` (crie a subpasta se ainda não existir). Mantenha cada nome de arquivo **exatamente como baixado**: o Yeufonic detecta cada modelo apenas por esses nomes exatos.

**FLUX.2 klein 9B, se você tiver a placa de vídeo para isso.** O klein existe em uma versão maior, com mais detalhes e mãos/rostos melhores, voltada para placas com mais memória de vídeo. Seus arquivos exigem aceite no Hugging Face sob a **licença não comercial** da Black Forest Labs.

- **Disco:** cerca de 18 GB para o par padrão do ComfyUI (modelo FP8 + codificador FP8; 16 GB com FP4), ou cerca de 14,4 GB com yue2.cpp (modelo FP8 + codificador GGUF Q4_K_M), além dos arquivos do 4B. Requer o VAE do 4B (`vae/flux2-vae.safetensors`), então instale o 4B primeiro.
- **Memória de vídeo:** roda em uma placa de 16 GB, mas ocupa quase toda a VRAM ao desenhar. As imagens aguardam nenhuma música estar sendo gerada; com menos memória fica mais lento, e o 4B é melhor opção.
- **Motor:** ComfyUI e yue2.cpp (cada um usa seu codificador de texto abaixo).

1. **Baixe o modelo em `diffusion_models/`:** entre no Hugging Face, aceite a licença em [black-forest-labs/FLUX.2-klein-9b-fp8](https://huggingface.co/black-forest-labs/FLUX.2-klein-9b-fp8) e baixe `flux-2-klein-9b-fp8.safetensors` (9,4 GB, para NVIDIA no ComfyUI ou yue2.cpp). No Mac, baixe `flux-2-klein-9b.safetensors` em precisão total em [black-forest-labs/FLUX.2-klein-9B](https://huggingface.co/black-forest-labs/FLUX.2-klein-9B).
2. **Baixe o codificador de texto em `text_encoders/`:**
   - **Com ComfyUI:** em [Comfy-Org/Flux-2-Klein-9B](https://huggingface.co/Comfy-Org/Flux-2-Klein-9B/tree/main/split_files/text_encoders) (sem login), baixe `qwen_3_8b_fp8mixed.safetensors` (8,7 GB, opção padrão NVIDIA), `qwen_3_8b_fp4mixed.safetensors` (6,8 GB, menor) ou `qwen_3_8b.safetensors` (16,4 GB, precisão total para Mac).
   - **Com yue2.cpp (Windows, Linux ou Docker):** o servidor de imagens não lê os codificadores FP8/FP4 do ComfyUI; baixe `Qwen3-8B-Q4_K_M.gguf` (5,0 GB, recomendado) ou `Qwen3-8B-Q8_0.gguf` (8,7 GB) em [unsloth/Qwen3-8B-GGUF](https://huggingface.co/unsloth/Qwen3-8B-GGUF).
3. **Reinicie o Yeufonic e selecione-o:** reinicie o Yeufonic conforme a tabela acima, abra **Configurações → Imagens de takes: modelo** e selecione *FLUX.2 klein 9B*. A nota da imagem no editor mostrará *drawn by FLUX.2 klein 9B on this PC*.

**FLUX 3 klein, para letras e placas de 12 GB ou mais.** O FLUX 3 Image Klein da Black Forest Labs desenha a partir de uma descrição completa da cena (como as escritas pelo Gemma ou LLM externo) e renderiza texto muito bem, ideal para **Título da música na imagem**. Seus pesos seguem a **FLUX Kommunity License** (uso não comercial e uso comercial das imagens geradas dentro do limite de receita da licença; leia antes de usar).

- **Disco:** cerca de 11 GB para o par int8 do ComfyUI, ou cerca de 8,7 GB para o par GGUF Q8_0 do yue2.cpp (menos com quantizações menores), além dos arquivos do 4B. Requer o VAE do 4B (`vae/flux2-vae.safetensors`), então instale o 4B primeiro.
- **Memória de vídeo:** cerca de 11 GB no ComfyUI, ou cerca de 7–10 GB no yue2.cpp conforme o tamanho do GGUF. Usa 16 passos (contra 4 no FLUX.2 klein), então cada imagem leva mais tempo.
- **Motor:** ComfyUI e yue2.cpp. O ComfyUI lê os arquivos safetensors abaixo; o yue2.cpp lê arquivos GGUF.

1. **Com ComfyUI (Windows, Linux, Mac ou Docker):**
   - Entre no Hugging Face e aceite a licença em [black-forest-labs/flux-3-image-klein-comfy](https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy).
   - **Modelo em `diffusion_models/`:** `flux3-image-klein-int8-convrot.safetensors` (5,8 GB, padrão NVIDIA), `flux3-image-klein-nvfp4.safetensors` (5,3 GB, para RTX série 50) ou `flux3-image-klein-bf16.safetensors` (11,1 GB, precisão total para Mac).
   - **Codificador de texto em `text_encoders/`:** `qwen3vl_4b_int8_convrot.safetensors` (4,9 GB, para NVIDIA) ou `qwen3vl_4b_bf16.safetensors` (8,9 GB, para Mac).
2. **Com yue2.cpp (Windows, Linux ou Docker):** o servidor de imagens não consegue ler o arquivo int8 do ComfyUI; baixe os arquivos GGUF abertos. Você também pode baixá-los automaticamente com o auxiliar do Yeufonic (**Docker:** `sh scripts/fetch-models.sh --cpp --flux3`; **Linux:** `yeufonic setup --engine yue2cpp --picture-model flux3`; **Windows:** `setup.ps1 -InstallDir <pasta de instalação> -Engine yue2cpp -Flux3`):
   - **Modelo em `diffusion_models/`:** `flux3-image-klein-Q8_0.gguf` (6,2 GB, recomendado) em [leejet/flux-3-image-klein-GGUF](https://huggingface.co/leejet/flux-3-image-klein-GGUF) (`flux3-image-klein-Q6_K.gguf`, `Q5_K`, `Q4_K` e `Q4_0` também funcionam em placas menores).
   - **Codificador de texto em `text_encoders/`:** `Qwen3VL-4B-Instruct-Q4_K_M.gguf` (2,5 GB, recomendado) em [Qwen/Qwen3-VL-4B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct-GGUF) (`Qwen3VL-4B-Instruct-Q8_0.gguf`, 4,3 GB, ou `Qwen3-VL-4B-Instruct-*.gguf` em [unsloth/Qwen3-VL-4B-Instruct-GGUF](https://huggingface.co/unsloth/Qwen3-VL-4B-Instruct-GGUF) também funcionam). Se já tiver `qwen3vl_4b_int8_convrot.safetensors` do ComfyUI (do FLUX 3 ou FIBO 2.0), o servidor também pode usá-lo, embora o GGUF Q4 use menos memória.
3. **Reinicie o Yeufonic e selecione-o:** reinicie o Yeufonic conforme a tabela acima, abra **Configurações → Imagens de takes: modelo** e selecione *FLUX 3 klein*. A nota da imagem no editor mostrará *drawn by FLUX 3 klein on this PC*.

**FIBO 2.0, para o visual de uma fotografia e uma placa de 16 GB.** O FIBO 2.0 da Bria desenha o mais perto de uma
fotografia real das capas de disco em que as imagens se inspiram: detalhes mais nítidos, uma profundidade de campo
natural, as cores do filme e mais do que a descrição pede. É uma opção de instalação opcional (não vem marcada por
padrão). **A licença dele é CC BY-NC 4.0: só uso não comercial.** A licença do FLUX 3 permite que quem está abaixo do
limite de receita dela use comercialmente o que ele desenha; com o FIBO, qualquer uso comercial, incluindo a capa de
uma música que você vende, precisa de um acordo com a Bria. Leia a licença antes de usá-lo.

- **Para instalar:**
  - **Windows:** marque **FIBO 2.0 (take pictures)** na página de componentes do instalador (ou rode `setup.ps1 -Fibo`).
  - **Linux:** escolha **FIBO 2.0** quando o `yeufonic setup` perguntar (ou rode `yeufonic setup --picture-model fibo2`).
  - **Mac:** responda sim quando a configuração perguntar sobre o FIBO 2.0, ou rode `setup.sh --fibo` (precisão total BF16, ~28 GB, precisa de 32 GB+ de memória).
  - **Docker:** rode `sh scripts/fetch-models.sh --fibo` e depois `docker compose restart app`.
- **Disco:** cerca de 15,6 GB na NVIDIA (modelo, complemento turbo, codificador de texto Qwen3-VL e VAE do FLUX.2 — cerca de 10,4 GB se o codificador do FLUX 3 e o VAE do 4B já estiverem instalados). Cerca de 28 GB em precisão total no Mac.
- **Memória de vídeo:** cerca de 12,5 GB enquanto desenha, então uma placa de 16 GB. Uma placa menor descarrega uma
  parte, o que é bem mais lento.
- **Tempo:** com o complemento turbo, mais ou menos o mesmo que o FLUX 3. Sem ele, o FIBO desenha com as próprias
  configurações, cerca de oito vezes mais.
- **A capa:** desenhada pelo FIBO, a borda em volta da fotografia não tem a linha escura fina, que o FIBO desenhava como
  barras grossas e uma caixa em volta do título.
- **Motor:** só o motor ComfyUI.

1. **O modelo,** de [Comfy-Org/Fibo-2.0](https://huggingface.co/Comfy-Org/Fibo-2.0), sem login, na pasta
   `diffusion_models`: `fibo2_dev_int8_convrot.safetensors` (8,4 GB, a escolha habitual numa placa NVIDIA) ou
   `fibo2_dev_bf16.safetensors` (16,5 GB, precisão total, para um Mac).
2. **O complemento turbo,** da mesma página, na pasta `loras`:
   `fibo_2.0_turbo_lora_avg_rank_270_bf16.safetensors` (2 GB). Não é um LoRA de estilo e não é oferecido como tal.
3. **O codificador de texto,** se o FLUX 3 não estiver instalado: `qwen3vl_4b_int8_convrot.safetensors` (4,9 GB) ou
   `qwen3vl_4b_bf16.safetensors` (8,9 GB, para um Mac), da mesma página, na pasta `text_encoders`.
4. **Deixe o app vê-los, e escolha:** reinicie o Yeufonic (com Docker, `docker compose restart app`), e depois ponha
   **Imagens dos takes: modelo** em Configurações em *FIBO 2.0*. A nota da imagem no editor diz *drawn by
   FIBO 2.0 on this PC*.

**Para desenhar com um LLM externo,** abra Configurações e ponha **LLM para escrever letras e tags de estilo** no
[LLM externo](#external-llm), com a **URL da API**, a **chave de API** e o **modelo**, como para as letras. O provedor precisa ter um modelo
de imagem: o Gemini tem (usa-se `gemini-3.1-flash-image` a menos que você nomeie outro), e a um provedor compatível com OpenAI
pede-se `gpt-image-1`. O app pede ao provedor a lista de modelos dele, em segundo plano,
ao iniciar, quando esses ajustes mudam e a cada poucas horas, e só desenha lá quando a lista
tem o modelo de imagem.

Sem nenhum dos dois, **Imagens dos takes** em Configurações diz **Sem imagens: o fundo padrão**, com uma linha sobre como
tê-las, e a opção de fazê-las não pode ser escolhida.
Configure qualquer um dos dois e elas são ligadas: a partir daí são feitas imagens para os takes que você criar.

#### Gerenciar as imagens em Configurações {#managing-pictures-in-settings}

| Ajuste | Faz |
|---|---|
| **Imagens dos takes** | *Fazer uma para cada take novo* (o padrão quando algo consegue desenhar), ou *Só quando pedido*, em que um take mantém o fundo padrão até você fazer uma pelo quadrado dele ou pelo botão Imagem do editor. Os ajustes abaixo moldam uma imagem feita de qualquer um dos dois jeitos. Fica em *Sem imagens* enquanto nada aqui consegue desenhar. |
| **Imagens dos takes: desenhadas por** | *Este PC se o klein estiver instalado, senão o LLM externo* (padrão), *Este PC (o modelo abaixo)* ou *O modelo de imagem do LLM externo*. Qual klein desenha neste PC (FLUX.2 klein 4B ou 9B, ou FLUX 3 klein) é escolhido em **modelo**. O FIBO 2.0 também é escolhido aí. |
| **Imagens dos takes: modelo** | *FLUX.2 klein 4B* (padrão), *FLUX.2 klein 9B*, *FLUX 3 klein*, *FIBO 2.0*, ou *9B onde os arquivos dele estiverem instalados, senão 4B*. Só para imagens desenhadas neste PC. O 9B e o FLUX 3 nunca são instalados por você; o *FIBO 2.0* é uma opção de instalação (só para uso não comercial): veja [FLUX.2 klein 9B e FLUX 3 klein](#two-ways-to-draw-flux-2-klein-on-this-pc-or-an-external-llm) acima. Se o pedido não estiver lá, outro desenha, e Configurações diz qual. |
| **Imagens dos takes: descritas por** | quem escreve o prompt de imagem, a partir do título do take, do estilo artístico abaixo, do estilo e da letra dele (até 50 linhas). *Gemma local se instalado, senão o próprio take* (padrão), seja quem for que desenhe. *Gemma local*: escrito neste PC; precisa da opção Rascunhos de letra. *A partir do próprio take*: sem LLM; uma descrição feita com o título, o estilo e as primeiras palavras do take, a mais rápida, e nada é enviado. Ou o *LLM externo*, uma requisição por imagem; quando ele não está disponível, ou você passa para LLMs locais na sessão, o Gemma as escreve no lugar se estiver instalado. |
| **Imagens dos takes: estilo artístico** | como a imagem deve parecer, dado ao LLM que escreve o prompt de imagem (esmaecido quando o take se descreve sozinho). Por padrão um design abstrato e surrealista no estilo das capas dos anos setenta e oitenta, sem texto nem pessoas. Quando você informa um estilo artístico personalizado, o briefing Hipgnosis integrado e as instruções de desgaste de capa de vinil são omitidos para que o seu estilo guie a imagem inteira. Esvaziado, volta ao padrão. |
| **Imagens dos takes: seu próprio prompt** | palavras para o prompt de imagem de cada imagem, como *salt marsh, overcast*, até 512 caracteres. Vazio (padrão): nenhuma. |
| **Imagens dos takes: modo do seu próprio prompt** | como **seu próprio prompt** é usado: *Prefixo* (padrão, colocado antes do prompt do LLM) ou *Substituir* (enviado direto ao modelo de imagem como escrito, pulando o LLM, o estilo artístico e o desgaste). |
| **Imagens dos takes: título da música na imagem** | *Não* (padrão) ou *Sim*: o título da música é escrito em negrito na capa, em maiúsculas ou minúsculas, como você o digitou, mesmo quando é o nome de um artista (a imagem em si continua sendo descrita sem ele). Quase sempre a imagem é emoldurada por uma linha escura fina dentro de uma borda branca quebrada, como em muitas capas dos anos setenta, com o título centralizado em uma faixa mais larga em cima ou embaixo. Mais ou menos uma em cada cinco não tem borda: o título fica sobre a imagem, em um canto ou centralizado em cima ou embaixo, em uma cor apagada tirada da imagem, e pede-se ao LLM que deixe essa parte da imagem livre para ele. Tudo isso é sorteado para cada imagem. O FLUX.2 klein pode escrevê-lo com algum erro. Só quando um LLM escreve o prompt de imagem. |
| **Imagens dos takes: modelo de imagem** | qual dos modelos do provedor desenha. Só para imagens desenhadas pelo LLM externo (escolha-o em **Desenhado por**; esmaecido senão), e vazio para o habitual do provedor, que é quase sempre o que você quer. |

Então com o FLUX.2 klein instalado e os ajustes como vêm, as imagens são feitas inteiramente neste PC, mesmo
quando o LLM externo escreve suas letras: o Gemma escreve cada prompt de imagem onde os Rascunhos de letra estão instalados, e
sem ele a descrição é feita a partir do próprio take, sem LLM, o que não leva tempo. Escolha *O modelo de imagem do
LLM externo* para que o provedor as desenhe, ou ponha **descrito por** em *A partir do próprio take* para as
imagens mais rápidas, ou em *LLM externo* (uma requisição por imagem).

#### A imagem de um take no editor {#a-take-s-picture-in-the-editor}

O ícone **Imagem** na fileira de cima da janela do editor, ao lado dos outros botões do take, mostra a imagem com duas opções:

- **Fazer uma imagem nova** a refaz em segundo plano.
  - **Fazer uma imagem nova com um prompt novo**, ao lado aqui, sob a imagem inteira, no menu de imagem do visualizador e num cartão sem imagem, vem por padrão em **Desenhar este prompt diretamente** (enviado direto ao modelo de imagem como escrito, pulando o LLM, o estilo artístico e o prompt das Configurações), com a opção de alternar para **Usar como estilo artístico** (usado no lugar de *Imagens dos takes: estilo artístico* das Configurações só para esta imagem, deixando as Configurações inalteradas).
- **Usar o fundo padrão** a tira para sempre: nenhuma imagem é feita de novo para aquele take, a menos que você peça. A imagem que ele tinha fica entre as capas anteriores do take, para poder ser recuperada.

Clique na imagem ali para vê-la inteira, tão grande quanto a janela permite; um clique em qualquer lugar ou Esc a guarda e deixa o editor como estava. A imagem inteira tem as mesmas duas opções embaixo: escolha ali **Fazer uma imagem nova** e a imagem continua à vista enquanto a nova é feita, com o que está acontecendo entre os botões, e então troca para a nova quando fica pronta.

No cartão de um take, o quadrado no canto superior esquerdo mostra a imagem quando você aponta para ele. Um take sem imagem oferece ali **Fazer uma imagem nova**, onde este PC pode fazer imagens.

#### O estúdio de artwork {#the-artwork-studio}

O estúdio de artwork dá forma à imagem de um take: a partir do que ela é desenhada, o texto por cima, quem a desenha e as imagens anteriores do take. Abra-o com **A** num take escolhido, com **Estúdio de artwork (A)** no menu Imagem do editor ou com **Ajustar (A)** sob a imagem de um cartão. **A**, Esc, × ou um clique fora o fecha. Se você pôs texto na capa e não salvou, ele pergunta antes. Esc numa caixa de texto só sai da caixa.

A imagem ocupa o meio da janela. Clique nela para vê-la inteira; enquanto houver texto não salvo nela, a visualização completa a mostra como o estúdio. O selo ao lado do nome do take diz como está a capa: **Pronto** como foi feita ou enviada, **Editada** com texto salvo, **Herdada** do take que a contém, **Padrão** para o fundo padrão, **Vazia** quando ainda não há nenhuma. No alto, **Enviar** faz de um arquivo de imagem a capa, **Baixar** salva a capa como você a vê em PNG, e **Fundo padrão** tira a imagem do take.

A aba **Prompt** diz a partir do que a imagem é desenhada, de uma de duas maneiras:

- **Guiado** monta o prompt para você:
  - **Estilo Hipgnosis padrão** desenha no estilo de capa de disco do app, ou no seu se as Configurações tiverem um (a aba mostra qual). Desligue-o para digitar **Seu estilo artístico**, ou deixe vazio e a imagem segue só a música.
  - **Deixar o título inspirar a imagem**, **Incluir o estilo da música** e **Incluir a letra** escolhem do que a descrição é feita.
  - **Indicações visuais adicionais** acrescenta detalhes seus: uma paleta, um ângulo de câmera, objetos.
  - **Rascunhar o prompt para revisar e editar** escreve o prompt sem desenhar e o passa para Direto, para mudá-lo antes de desenhar.
- **Direto** envia seu prompt ao modelo de imagem como está escrito. **Rascunhar a partir do take** escreve um para começar, **Carregar o último** traz de volta o prompt da imagem atual, e **Limpar** esvazia a caixa. Cada um pode ser desfeito.

Abaixo dos dois, **Letreiro do modelo de imagem** pede ao modelo que desenhe um título na imagem, onde você escolher, com as palavras que você der. O modelo desenha as letras, então elas podem sair com erros: para palavras exatas, use a aba Texto. **Desgaste da capa** dá à imagem o visual de uma capa de disco gasta. Guiado também tem **Auto**, gasta quando a música soa como um disco antigo; Direto só tem Desligado e Ligado, já que seu prompt é usado como está escrito.

A aba **Texto** põe texto sobre a imagem sem desenhá-la de novo. As abas guardam o **Título** e a linha **Artista**, e **+** adiciona mais linhas; dê a cada uma fonte, tamanho, espaçamento, cor, sombra, contorno e fundo. Os **Layouts rápidos** põem as duas linhas para você (Clássico, Faixa da capa, Mínimo; Limpar tira o texto), cada um pode ser desfeito, e um layout ao qual você volta está como você o deixou. Uma linha Título ou Artista vazia oferece o título do take ou o último artista que você digitou; clique nela para usá-lo e edite a partir daí. Arraste o texto sobre a imagem, ou escolha um dos nove pontos de ancoragem. **Borda da capa** emoldura a imagem numa capa off-white dos anos 70 ou numa moldura escura de galeria. Acima da imagem, **Com texto** e **Imagem limpa** alternam entre as duas. Cada mudança vai para a capa assim que você a faz; a imagem limpa e o layout são guardados, então o texto pode ser mudado de novo ou tirado com **Voltar à imagem limpa**. Num take sem imagem, o texto fica guardado como layout e vai para a imagem quando uma é criada ou enviada. Em **Imagem limpa**, **Baixar** salva a imagem sem o texto. **Usar em outros takes…** põe este texto nos outros takes do espaço que você marcar, cada um com o próprio título. Os takes desmarcados perdem o texto, depois de uma confirmação; **Todos** e **Nenhum** marcam ou desmarcam todos.

Uma imagem nova recebe o texto que você tinha no estúdio; apague-o na aba Texto para manter a imagem sem texto.

A aba **Modelo** escolhe quem escreve o prompt e quem desenha, para esta imagem: **Redator de prompts (LLM)**, **Gerador de imagens**, o modelo de desenho local ou o modelo de imagem externo, e uma **Seed**. Uma seed que você digitar vale para cada imagem até você apagá-la: o mesmo prompt dá então a mesma imagem, como lembra a linha sob **Gerar artwork**. **Última** recoloca a seed da imagem atual. **Cortar a borda branca lisa** tira margens brancas uniformes de um recorte. **Tornar isto o padrão para todos os takes** salva nas Configurações o redator de prompts, o gerador de imagens e os modelos.

**Gerar artwork** desenha uma imagem nova com tudo isso. Quando nada pode desenhar, a linha abaixo diz por quê.

**Capas anteriores**, embaixo, guarda as imagens anteriores do take, a mais recente primeiro. Aponte para uma para vê-la maior, e clique nela para torná-la a capa de novo: a que ela substitui se junta às outras, com o texto salvo ainda editável. O × remove uma, com alguns segundos para desfazer. São guardadas até doze; além disso, a mais antiga sai. Uma imagem nova, um envio, uma capa restaurada e **Fundo padrão** guardam todos aqui a capa que substituem.

### Comparar takes {#comparing-takes}

Marque de dois a seis takes e pressione **Comparar** (aparece ao lado de Selecionar tudo assim que dois estão marcados, e espera os takes que ainda renderizam). Os takes se empilham numa janela numa posição compartilhada:

- Pressione **1** a **6**, ou clique num, para trocar: ele continua do mesmo momento da música, tocando ou pausado.
- A **barra de espaço** toca e pausa, e as setas andam 5 segundos.
- A estrela marca o que você prefere.
- **Igualar o volume** abaixa os takes mais altos ao nível do mais baixo, já que um take mais alto tende a parecer melhor.
- **Ocultar nomes** embaralha os takes e os chama de Take A, B, C para uma escuta às cegas.
- Cada take é carregado inteiro antes de **Tocar** ficar pronto, então a troca é instantânea, sem pausa.

### O player {#the-player}

A barra do player permanece visível na parte inferior na biblioteca, playlists, no editor e no Jam — abrir ou fechar o editor ou o Jam nunca interrompe a reprodução. Clique ou arraste na forma de onda para navegar. Anterior e próximo percorrem os cartões na ordem mostrada (ou os passes do histórico enquanto o Jam estiver aberto).

**Tocar durante a renderização.** Uma música nova, ou uma passagem do Jam, começa a tocar enquanto o resto ainda está sendo criado, então você pode parar a que não agradar sem esperar o fim. Se outra coisa estiver tocando, ela continua, e a música nova espera com **Tocar** no cartão dela. Você pode navegar pela parte que já está pronta, e a duração é uma estimativa (~) até terminar. Desative em **Configurações**, em **Áudio, takes e stems**. Uma voz gravada e a harmonia vocal entram no final, então você as ouve quando a música estiver pronta.

**Ir para o que está tocando.** Clicar no link do título no canto inferior esquerdo sempre leva você diretamente ao take em reprodução no espaço dele (fechando o editor ou o Jam, se estiverem abertos) — ou reabre a página do Jam onde um passe em reprodução foi criado. Enquanto o áudio toca, o link pulsa suavemente para indicar que é clicável.

**Repetir um trecho.** Pressione **A–B** no início de um trecho, como um refrão, e de novo no fim: o trecho fica sombreado na forma de onda e toca em ciclo. Pressione **A–B** mais uma vez para soltá-lo. Outro take começa sem trecho marcado.

**C, J e A.** Com um take escolhido, **C**, **J** e **A** aparecem no canto inferior esquerdo ao lado de **?**, **M** e **V**: **C** liga ou desliga um clique de woodblock ao vivo com detecção de batidas sobre a reprodução (seguindo o tempo real das batidas do áudio na CPU, com **Volume da faixa de clique** de 20% a 200% em Configurações, em Áudio, takes e stems), **J** abre o take no Jam e **A** no estúdio de arte, como as teclas. **C** acende enquanto o clique está ligado, **J** quando o take tem passagens do Jam, **A** quando tem imagem.

**Como o clique soa.** Todo clique soa igual. **Acentos da faixa de clique**, no mesmo grupo de Configurações, dá ao primeiro tempo de cada compasso um clique mais agudo; os compassos são encontrados sem saber a fórmula de compasso, então podem cair no lugar errado. **Cliques por tempo** em dois adiciona um clique no meio entre cada par de tempos, para uma música lenta ou uma batida detectada na metade da velocidade. Os dois valem também para uma faixa de clique salva.

**Fade-out no final.** Quando um take para de repente, aperte o botão de fade na ponta direita do player: o take faz fade-out nos últimos segundos, com a duração definida em Configurações → Áudio, takes e stems (**Duração do fade-out final**). Abre-se uma janelinha para mudar a duração, ou desmarque **Fade-out** para desligar. Cada take guarda o seu. Nada é gravado no áudio do take: você ouve o fade ao tocar, e um arquivo salvo como FLAC, WAV, MP3, vídeo ou para uma DAW o tem.

| Tecla | Faz |
|---|---|
| Espaço | tocar ou pausar |
| Esquerda, Direita | voltar ou avançar cinco segundos |
| Shift+Esquerda, Shift+Direita | o take anterior ou próximo; na vista Playlists, a música anterior ou próxima da playlist |
| Cima, Baixo | volume |

As teclas de mídia do sistema também funcionam. As teclas próprias do take estão em [Atalhos de teclado](#hot-keys).

### O visualizador de áudio e a letra sincronizada {#the-audio-visualizer-and-synced-lyrics}

Clique em **Visualizador** na barra de transporte (ou **V**) para abrir o palco do visualizador em tela cheia.

O palco mostra visualizações de áudio em tempo real sincronizadas com a reprodução:

- **Modos do visualizador:** escolha entre doze visualizadores na barra de cima:
  - *Yeufonic:* o próprio logotipo, respirando — o ladrilho brilha com os graves e se expande com a batida, cada braço do diapasão é um medidor com a metade dele do espectro, e o ponto verde acende com a batida.
  - *Fita de onda:* duas fitas harmônicas flutuantes que reagem ao som.
  - *Aurora boreal:* cortinas ondulantes de aurora etérea que reagem aos médios e agudos.
  - *Nebulosa cósmica:* um campo de estrelas e uma nebulosa de partículas interestelares que gira e pulsa no ritmo.
  - *Caleidoscópio:* simetrias geométricas radiais que pulsam com o andamento.
  - *Grade neon:* um plano em wireframe synthwave retrofuturista em perspectiva que ondula com as linhas de baixo.
  - *Distorção líquida:* uma superfície fluida deslocada por ondas harmônicas.
  - *Enxame de partículas:* aglomerados de partículas gravitacionais que se dispersam com as batidas de percussão.
  - *Barras de espectro hi-fi:* um analisador de espectro multibanda com picos flutuantes que caem.
  - *Arte:* a imagem do take, grande, com o título embaixo, sobre uma cópia desfocada de si mesma que se move com a música. Um take sem imagem mostra a cena Yeufonic até que uma seja feita.
  - *Vídeo:* o [clipe](#music-videos) do take, quando ele tem um. Uma barra embaixo mostra em que ponto está; clique nela para pular para lá.
  - *Nenhum:* só a imagem do take, parada, sobre um fundo escuro, ou o símbolo do Yeufonic quando não há imagem. Nada se move: para um computador que sofre com as outras cenas.
- **Atrás das cenas:** as cenas Arte, Yeufonic, Mandala, Grade, Líquido e Barras tocam sobre a imagem do take, que se move suavemente com a música, quando o take tem uma. Por cima também pode se mover algo, nas cores da imagem: *Respiração* (só a imagem), *Raios de luz* girando a partir do centro, *Ondulações* lançadas com a batida, *Cor à deriva*, *Profundidade* (mais cópias da imagem girando umas contra as outras) ou um *Halo espectral*. Cada cena começa com o seu (cor à deriva atrás de Arte, o halo atrás de Mandala, raios atrás de Grade, ondulações atrás de Líquido, só a imagem atrás de Yeufonic e Barras); pressione **B** para percorrê-los, e a cena lembra sua escolha.
- **A forma de onda:** sob as cenas Yeufonic e Arte, a forma de onda do take mostra quanto da música já tocou; clique nela para pular para lá.
- **Arte e dinâmica do vinil:** mostra a capa do take no estilo Hipgnosis em uma capa 3D interativa que se inclina e gira com o ponteiro. Um disco de vinil realista gira a 33⅓ RPM e sai da capa com as batidas de baixo, com um brilho holográfico e anéis de onda de choque que reagem ao ritmo. Mude de modo com o botão **Capa**: *Capa*, *Aura* (fundo desfocado) ou *Desligado*.
- **Uma imagem nova:** clicar no botão de imagem no canto superior direito, em cada cena, abre um menu com as mesmas três opções da visualização completa (**Fazer uma imagem nova**, **Fazer uma imagem nova com um prompt novo** e **Usar o fundo padrão**). Ele mostra o status ao vivo enquanto gera, pulsa até a nova imagem assumir, funciona em tela cheia e limpa a arte imediatamente ao voltar para o fundo padrão.
- **Letra na tela:** pressione **Shift+L** ou clique em **Letra** para mostrar ou esconder o painel de letra independente e rolável. Arraste-o pela barra de cima para tirá-lo do caminho; ele fica onde você o puser, e um clique duplo na barra o devolve ao lugar.
- **Fita do miniplayer:** enquanto o visualizador completo está fechado, um minivisualizador reativo de onda dupla toca dentro da barra de transporte de baixo. Liga e desliga em **Configurações → Aparência**.
- **Rack de masterização no visualizador:** pressione **M** a qualquer momento dentro do visualizador para abrir ou fechar o rack de masterização sobre o palco; pressionar **Escape** fecha o rack antes de fechar o visualizador.
- **Visualizador Karaokê e painel de letras sincronizadas:** escolha **Karaokê** na barra superior para um palco de 3 linhas com fade-in e fade-out suaves na linha ativa, barra de progresso e contagem regressiva de 4 pontos. Funciona tanto em bases de karaokê quanto em músicas e covers com voz. Clique em **Sincronizar com o áudio** na barra superior direita (ou na barra de **Letra** da página **Editar**) para alinhar a letra diretamente à forma de onda vocal em mais de 1.130 idiomas (pedindo confirmação antes de baixar o modelo MMS-FA de 1,2 GB se ainda não estiver instalado); se um take tiver letra e partitura mas ainda não tiver tempos sincronizados, um botão **Associar letra** na própria tela faz o alinhamento em segundo plano. Quando existe uma voz guia (de um take de karaokê promovido a partir de stems, ao ouvir um stem `instruments` ou da voz original de um cover karaokê), um botão **Voz guia** aparece na barra superior direita com um fader de balanço de mesa de som ao passar o mouse (33% por padrão, clique duplo para redefinir) para misturar a voz original como referência para cantar. Nas outras cenas, o painel flutuante de **Letra** também destaca e acompanha o canto automaticamente.

### Playlists e curtidas {#playlists-liked-songs}

Clique em **Playlists** na barra de cima para passar para a vista Playlists.

- **Layout em duas colunas:** a coluna da esquerda lista suas playlists junto com as playlists de sistema fixadas, **Curtidas** e, depois de configurar os clipes, **Vídeos**, com o total de músicas. A coluna principal mostra o cabeçalho da playlist ativa (capa em alta resolução, título, descrição, total de músicas e duração) e a tabela de faixas.
- **Sincronização automática das curtidas:** qualquer take marcado com estrela na biblioteca, em qualquer espaço, aparece automaticamente na playlist de curtidas. Tirar a estrela o remove dela.
- **Vídeos:** todo take com um [clipe](#music-videos) está na playlist **Vídeos**, que toca os próprios vídeos. Arraste a borda da imagem para aumentá-la ou diminuí-la, e pressione **V** para continuar no visualizador do mesmo ponto.
- **Adicionar a uma playlist:** pressione **P** ou clique no ícone **Playlist** de qualquer cartão para abrir o seletor de playlists, marcar ou desmarcar a participação em playlists, ou criar uma nova. **Esc** fecha o seletor.
- **Ordenação e busca interativas:** clique em um cabeçalho de coluna (**Título**, **Duração** ou **Incluída**) para ordenar com indicador de direção e inverter a ordem com um clique, e filtre as faixas com a caixa de busca ao lado de **Aleatório**.
- **Ir ao espaço na biblioteca:** clique no título de uma música na tabela de faixas para passar na hora para a vista Biblioteca, abrir o espaço onde esse take vive e destacar o cartão dele.
- **Atalhos nas playlists:** os atalhos próprios dos takes são ignorados na vista Playlists para evitar mudanças acidentais, exceto **M** (rack de masterização), que age sobre a faixa que está tocando ou carregada, além dos controles de transporte habituais (**Espaço**, setas, **?** e **L**).
- **Reprodução contínua e aleatória:** clique em **Tocar** no cabeçalho da playlist para ouvir a partir da faixa 1, ou em **Aleatório** para uma ordem aleatória. A reprodução passa automaticamente para a próxima faixa da playlist quando cada música termina.

### Janelas de desktop {#desktop-windows}

Cada editor, estúdio e caixa de diálogo utilitária (Editor, Editor de partitura, Jam, Estúdio de artwork, Refinar, Gravador, Rack de masterização, Construtor de temas personalizados, Registros do sistema, Configurações, Armazenamento e mais) se comporta como uma janela flutuante de desktop acima da barra persistente do player:

- **Mover e redimensionar:** arraste qualquer janela pela barra de título superior destacada, ou redimensione-a por qualquer uma das oito bordas e cantos. Áreas de trabalho com várias colunas se reorganizam automaticamente ao ficar mais estreitas.
- **Encaixar e maximizar:** arraste uma janela para a borda esquerda ou direita da tela para encaixá-la em meia largura, arraste-a para a borda superior (ou dê clique duplo na barra de título) para maximizá-la acima do player, e arraste uma janela maximizada ou encaixada para longe para restaurar o tamanho anterior.
- **Controles de janela uniformes:** toda janela tem três botões circulares no canto superior direito: **Minimizar** (`-` âmbar), **Maximizar / Restaurar** (`□` verde) e **Fechar** (`×` vermelho). Sempre que uma janela tiver sido movida ou redimensionada, um pequeno ícone **Redefinir** aparece ao lado deles para restaurar a posição padrão; posições e tamanhos são lembrados automaticamente no armazenamento do navegador.
- **Alternância entre várias janelas:** várias janelas (como **Refinar** e o **Rack de masterização**, ou o **Editor** e o **Editor de partitura**) podem ficar abertas ao mesmo tempo. Clicar em qualquer ponto de uma janela traz ela para a frente, e uma barra de alternância de janelas alinhada à esquerda aparece logo acima do player sempre que duas ou mais janelas estiverem abertas ou alguma janela estiver minimizada (clique numa aba em segundo plano ou minimizada para trazê-la à frente, ou clique na aba ativa para minimizá-la). Pressionar **M**, **R**, **J**, **A** ou **L** (ou clicar no botão correspondente na barra do player) traz primeiro à frente uma janela já aberta em segundo plano e a fecha quando pressionado novamente enquanto estiver à frente.

### Atalhos de teclado {#hot-keys}

Na página principal, teclas simples agem sobre o **take escolhido**: o do painel esquerdo. Clique no cartão dele para
escolhê-lo. Cada tecla faz o que o botão dela faz, então uma tecla que excluiria pergunta antes, e um take
que não pode fazer o que uma tecla pede (Variações em um take sem partitura, por exemplo) deixa uma linha na barra
de status dizendo por quê.

| Tecla | Faz |
|---|---|
| Espaço | tocar ou pausar |
| Esquerda, Direita | voltar ou avançar cinco segundos |
| Shift+Esquerda, Shift+Direita | o take anterior ou próximo; na vista Playlists, a música anterior ou próxima da playlist |
| Cima, Baixo | volume |
| M | abrir o rack de masterização do take (funciona na biblioteca, nas playlists, no editor, no Jam e no visualizador); de novo para fechá-lo |
| E | abrir o take no editor |
| J | abrir o take no Jam |
| R | abrir o take no Refinar (traz o Refinar para a frente se estiver aberto atrás de outra janela, ou fecha quando estiver à frente) |
| A | abrir o estúdio de artwork do take; de novo para fechar |
| I | os detalhes do take: tudo com que ele foi feito, em palavras, com **Copiar** |
| N | normalizar o take, ou desfazer se estiver normalizado |
| V | abrir ou fechar o visualizador |
| Shift+V | Variações |
| T | Tentar mais |
| S | pôr ou tirar a estrela do take |
| P | adicionar o take a uma playlist |
| D | excluir o take, depois de perguntar, como a lixeira dele |
| L | os registros; de novo para fechar |
| Shift+L | a letra no visualizador |
| B | no visualizador, o que se move atrás de uma cena sobre a imagem do take |
| F | tela cheia |
| ? | mostrar ou esconder os atalhos; de novo para fechar |
| Escape | fechar a janela da frente: o rack de masterização (incluindo sobre o visualizador ou o editor), o visualizador, os registros, e depois o editor ou qualquer outra janela |

As teclas de letra não fazem nada enquanto você digita em uma caixa, enquanto há uma janela aberta na frente, ou com Ctrl,
Alt ou a tecla Windows ou Command pressionada, para que os atalhos do próprio navegador (Ctrl+L, Ctrl+S e os outros)
continuem funcionando. A dica de um botão nomeia a tecla dele, como em **Variações (Shift+V)**. Pressione **?** a qualquer momento para ver a lista de atalhos.

Tanto o editor quanto o Jam compartilham o player inferior fixo: **Espaço**, as setas, **M** (Rack de masterização, que também funciona dentro do visualizador), **F** (tela cheia), **V** (visualizador), **L** (logs) e **?** (atalhos) funcionam ali (inclusive com o rack de masterização aberto), enquanto outras teclas de letra de cada take ficam restritas à página principal e a digitação em campos de texto nunca é interrompida. No Jam, **Shift+Esquerda / Shift+Direita** percorre os passes no histórico. Com **Sync** ligado, **0** e **1-9** vão para o Seed e as passagens #1-#9, e **Shift+0-9** para as passagens #10-#19. O piano roll tem as próprias teclas: veja [O piano roll](#the-piano-roll).

---

## Configurações {#settings}

Clique em **Yeufonic** no canto superior esquerdo. As configurações são salvas no servidor, então seguem você para qualquer
navegador e sobrevivem a uma reconstrução: o formato de áudio de saída para os stems e para salvar um take, o
modelo de separação, onde os stems são escritos, se os checkpoints de treinamento são mantidos, e como se
verifica que os instrumentais não cantam.

### Armazenamento {#storage}

**Configurações → Armazenamento** mostra para onde vai o espaço em disco do Yeufonic e deixa você recuperar parte dele. Treinar um
corpus deixa muitos arquivos que não serão mais necessários: cópias feitas para o motor enquanto as músicas eram analisadas,
o conjunto de treinamento (cada música reescrita como FLAC sem perdas, maior que o original), e os checkpoints
salvos no caminho. A janela lista cada um com o tamanho, **o que é** e **o que custa
removê-lo**, e remove só o que você marcar, depois de uma última confirmação. **Marcar os que não custam nada** marca
as cópias que simplesmente são refeitas quando necessário.

As músicas analisadas daqui em diante guardam a voz separada como FLAC, o mesmo áudio em mais ou menos metade do espaço. A
janela pode **converter as vozes WAV que você já tem**: cada uma é convertida, verificada para decodificar exatamente no mesmo
áudio, e só então o WAV é removido. Roda em segundo plano e pode ser interrompido.

Os checkpoints de treinamento merecem uma segunda olhada antes de saírem: cada um é uma entrada da lista de LoRAs de estilo que
você pode escolher para takes novos, então remover os checkpoints de um corpus tira essas entradas da lista para sempre. O
LoRA concluído fica e continua funcionando. O conjunto de treinamento de um corpus é diferente: removê-lo deixa o LoRA e os
checkpoints dele na lista, e só treinar esse corpus de novo precisa dele.

**Clipes** lista cada vídeo de cada take, os maiores primeiro, com o tamanho do vídeo e dos planos dele. Marque os que quiser, ou clique em **Marcar os que não estão em uso**, e depois em **Remover os vídeos**, ou em **Remover os planos deles** para manter os vídeos. Um vídeo continua tocando sem os planos, mas eles não podem mais ser mudados um a um. Um vídeo pronto só é removido se você o remover. A lista acima oferece os planos de todos os vídeos prontos de uma vez, o que os vídeos não terminados deixaram e as imagens desenhadas para cenas que nenhum take usa mais.

Seus takes, músicas, LoRAs concluídos e modelos nunca aparecem para remoção. As metades de vocal e base pré-mixagem mantidas para takes com voz gravada (usadas pelo barramento Vocal do rack de masterização) podem ser recuperadas aqui sem afetar seus takes salvos nem suas exportações com harmonia vocal. Tudo o que pertence a um corpus que está sendo
treinado, exportado ou analisado aparece esmaecido e não pode ser tocado até terminar.

Abaixo, **Arrumar automaticamente** escolhe o que o Yeufonic remove por você: as cópias de trabalho de cada música
quando a análise dela termina (ligado por padrão), o conjunto de treinamento quando um LoRA foi treinado (desligado por padrão; o corpus
então precisa de outro **Exportar** antes de poder treinar de novo), e os checkpoints de treinamento (mantidos por padrão).

As imagens e o cache de build do Docker ficam fora do Yeufonic e não são cobertos aqui; `docker system df` os mostra.

### O modelo YuE2 {#the-yue2-model}

O YuE2 vem em dois tamanhos, e uma instalação tem um: **qualidade total**, que recomendamos, ou **pouca
memória**, uma cópia menor para placas de vídeo com pouca memória de vídeo. **Sobre**, no mesmo menu,
diz qual você tem. Ele é escolhido ao instalar o Yeufonic, não aqui:

- **No Windows**, rode o instalador de novo. A página de componentes dele oferece os dois tamanhos e marca os
  já baixados. Trocar baixa o outro na primeira vez e mantém os dois, então voltar
  não baixa nada.
- **Com Docker**, `sh scripts/fetch-models.sh` baixa o de qualidade total e
  `sh scripts/fetch-models.sh --int8` o de pouca memória. Com os dois arquivos em `models/checkpoints`, o
  app usa o de qualidade total a menos que `YUE2_CHECKPOINT=int8` esteja em `.env`.
- **No Linux (nativo, sem Docker)**, rode `yeufonic setup` novamente (ou `yeufonic setup --int8` / `--bf16`, ou `--cpp-model bf16` com yue2.cpp).

Experimente o de pouca memória se os renders estiverem muito lentos ou o motor ficar sem memória de GPU. Treinar um LoRA funciona
com os dois tamanhos de modelo. O ajuste **Treino com o modelo de pouca memória (int8)** escolhe qual: desligado, o treinamento usa
o modelo de qualidade total; ligado, usa o modelo com que o app renderiza. Começa ligado quando só o modelo de pouca
memória está instalado. O README no GitHub tem uma seção, *Choosing a model size*, com o que esperar de cada um.

O Yeufonic também pode usar o motor **yue2.cpp** em vez do ComfyUI, para placas de vídeo com menos memória,
escolhido na configuração: na página de componentes do instalador do Windows, ou com Docker por
`sh scripts/fetch-models.sh --cpp`. **Sobre** diz que motor está rodando, e o cartão de um take qual motor o renderizou. Ele faz músicas, covers e
instrumentais e transcreve gravações, com seus LoRAs de estilo; o Gemma pode rascunhar letras e descrever imagens
ao lado dele (com Docker, `--gemma`), e o FLUX.2 klein desenhá-las (`--pictures`). Treinar precisa do motor
ComfyUI: com o yue2.cpp os corpus e o treinamento não são oferecidos. A página
[Choosing an engine](https://github.com/yeufonic/yeufonic/blob/main/docs/ENGINES.md) no GitHub tem a
lista completa, e como trocar.

**Procurar uma versão nova** é a única coisa aqui que usa a internet por conta própria: a cada
quatro horas o app pergunta ao yeufonic.com se saiu uma versão mais nova, e avisa com uma pílula ao lado da
versão no canto superior direito. Essa pílula dá o instalador, ou, para uma cópia Docker, os dois comandos
que a atualizam. É uma requisição e nada mais sai do computador; **Não verificar** a
desliga. **Procurar atualizações** no menu pergunta na hora, esteja isto ligado ou não, e responde no
menu: que versão você tem, e se é a mais recente.

Quando há uma mais nova, o menu oferece **Obter x.y.z**, que baixa o instalador em uma instalação Windows ou põe os dois comandos na área de transferência para uma cópia Docker.

**Tema** define a aparência do app. Muda na hora, e cada navegador lembra, para a página abrir com ele.

| Tema | Aparência |
|---|---|
| **Estúdio** | O padrão. Um escuro quente com âmbar. |
| **Escuro** | A aparência escura própria do app. |
| **Claro** | Painéis claros; os painéis do rack de masterização são prata escovada, enquanto os botões, as janelas dos medidores e os mostradores mantêm o visual escuro do hardware. |
| **Igual ao computador** | Segue o claro ou escuro do seu sistema, e muda junto. |
| **Alto contraste** | Preto e branco, com contornos fortes. |

A janela de registros fica escura em todos os temas, como um terminal, e o rack de masterização também segue o tema.

**Estilo da interface** define a aparência do editor e das páginas Corpus e Vozes, com qualquer tema:

- **Estúdio Ardósia** (o padrão) dá a cada uma das três colunas do editor uma cor própria e mostra Corpus e Vozes como cartões com uma caixa de filtro: cada corpus com uma barra de quantas de suas músicas estão incluídas, cada voz marcada com a sua origem (gravada aqui, de um corpus ou importada) e se já está treinada.
- **Clássico** mantém a aparência anterior do app.

**Cor do fundo**, sob Tema, tinge a página atrás dos takes com uma cor que você escolher: marque **Tom**, depois
mova **Matiz** pela roda de cores e **Intensidade** de um véu leve a uma cor intensa. A página muda enquanto
você arrasta, e a escolha é salva quando você solta. Os cartões dos takes, os painéis e as janelas mantêm as próprias
cores, e o tema de alto contraste continua preto.

**Temas personalizados**, sob Tema, abre o **Construtor de temas personalizados**: parta de qualquer tema integrado, ajuste individualmente as cores de superfície, destaque, texto, borda e botão de reprodução (incluindo tons, sombras e gradientes de superfície por cor) e pré-visualize suas mudanças ao vivo nas vistas **Página principal**, **Editor** e **Jam**, correspondendo 1:1 aos modos Ardósia e Cor do fundo. Temas personalizados salvos aparecem no seletor de Tema e podem ser exportados em JSON ou importados em outra instalação.

### LLM externo {#external-llm}

O Yeufonic pode escrever rascunhos de letra, transcrever gravações, marcar as seções das músicas e analisar os estilos dos corpus com um LLM externo em vez do modelo Gemma local.

Usar um LLM externo tem duas vantagens claras:
- **Poupa memória de GPU:** evita carregar o modelo Gemma 4 na VRAM da GPU (poupando cerca de 8 GB de memória de vídeo), deixando sua placa de vídeo totalmente livre para o planejamento e o render de áudio do YuE2.
- **Rascunhos e análises mais ricos:** modelos grandes na nuvem costumam rascunhar letras com mais nuances e produzir tags de estilo detalhadas para seus corpus.

**Provedor recomendado:** recomendamos escolher um provedor de LLM externo cuja API não tenha cobrança, se você tiver um disponível — o **Google Gemini** é um bom exemplo. A API do Gemini (pelo Google AI Studio) oferece um nível gratuito generoso sem cobrança, suporta os endpoints padrão compatíveis com OpenAI (`https://generativelanguage.googleapis.com/v1beta/openai/`) e aceita áudio diretamente para transcrever gravações.

Se você usa uma API medida ou paga por token (como os níveis pagos da OpenAI ou da Anthropic), analisar um corpus inteiro com dezenas de músicas ou gerar descrições para muitos takes pode consumir rapidamente créditos de API ou acionar limites de gasto. Se uma API externa devolver um erro de cota ou de limite de taxa (HTTP 429), o Yeufonic mostra um aviso e deixa você passar para modelos locais pelo resto da sessão, para que os outros trabalhos continuem sem interrupção. Um provedor sem cobrança evita custos inesperados.

**Configurar:**
1. Abra **Yeufonic → Configurações → LLM externo e letras**.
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

1. **Ligue.** Abra Configurações e ponha **Servidor MCP** em **Ligado**. Vem desligado por padrão, porque uma requisição pode começar trabalho na GPU.
2. **Conecte seu agente** ao endereço do app com `/mcp` no fim: o endereço em que você abre o Yeufonic, por exemplo
   `http://localhost:8090/mcp`. No Claude Code:

   ```
   claude mcp add --transport http yeufonic http://localhost:8090/mcp
   ```

   Outros clientes aceitam o mesmo endereço como servidor HTTP. Os que leem um arquivo de configuração costumam querer algo como
   `{"mcpServers": {"yeufonic": {"url": "http://localhost:8090/mcp"}}}`. Não é preciso login nem chave.
3. **Peça.** Inicie seu agente a partir de qualquer pasta e descreva o que você quer.

**Que endereço?** É o endereço em que você abre o Yeufonic, com `/mcp` no fim.
- **Docker:** `http://localhost:8090/mcp`.
- **A instalação Windows:** a porta do app está em `settings.ini` (`app_port`, 8090 a menos que você a tenha mudado, por exemplo para rodar ao lado de
  uma cópia Docker). Com `app_port = 8091` é `http://localhost:8091/mcp`.
- **Agente no WSL, app no Windows:** isso não conecta. O app Windows só escuta no endereço de loopback do próprio Windows, que o WSL não consegue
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
| “Escreva uma letra sobre um trem noturno, em tom falado” | O **Escrever letra** do próprio app, com as formas de música, linhas por seção e tons dele. O agente também pode escrever a letra por conta própria |
| “Faça um cover de *a gravação* no estilo jazz” | Faz um cover a partir de uma gravação que já está na sua biblioteca. Precisa de uma partitura (transcreva-a antes no app). Sem letra sua, usa as palavras ouvidas na gravação |
| “Que vozes eu tenho?”, “cante com a minha voz Night Singer, um pouco mais grave” | Lista suas vozes gravadas e faz uma música ou cover cantada com uma delas, ou renderiza um take de novo com uma, com configurações próprias para esse take (formante, mistura, semelhança e o resto), como as **configurações** da voz no editor |
| “Coloque uma terça acima nos refrões”, “…e um dobro no último” | **Harmonia vocal**: num take pronto, um take novo com as vozes, e o original fica como está; pedida com uma música ou cover nova, ou ao renderizar, é adicionada quando o take renderiza. As seções são nomeadas como a letra as nomeia (“chorus 2”), ou pelo tipo para todas daquele tipo |
| “Toque” | Abre o take no seu navegador, onde ele toca |
| “Ponha estrela nesse”, “chame de Sunrise”, “mova para o espaço Folk” | Põe estrela, renomeia ou move um take |
| “Renderize de novo com uma seed nova”, “pare isso” | Renderiza um take de novo, ou cancela um em andamento |
| “Me dê mais alguns como esse” | Renderiza o take de novo com seeds novas, como vários takes novos para ouvir juntos |
| “Cante de novo”, “tente em cada interpretação” | **Cantar de novo** (uma voz nova para a mesma partitura) ou **Variações** (a mesma partitura e seed, tocadas de cada jeito). As variações são guardadas dentro do take, como Tentar mais |
| “Faça um Jam: um som synthwave, um pouco mais rápido”, “transforme essa passagem numa música completa” | **Jam**: uma passagem curta do take com um som novo, mantendo melodia e acordes, guardada no espaço do Jam e listada com as outras passagens; com “um arranjo novo”, primeiro um plano novo; e uma passagem de que você gostou virando música completa com o seed dela, como take no espaço. Passagens feitas assim não aparecem no histórico de Rolls da janela do Jam |
| “Cante essa melodia com esta letra” | **Letra nova**: a mesma melodia, tom e andamento com outra letra, como take novo |
| “Faça um instrumental com ela” | A mesma partitura com a melodia em um instrumento e sem canto, como take novo |
| “Escreva um plano novo para ele, mais animado” | Um plano novo para um take que ainda não tem áudio (planejado sem render, ou cujo plano falhou). Um take com áudio não é tocado: peça um take novo em vez disso |
| “Tire o solto para fora” | **Tirar**: um take guardado dentro de outro vira um take próprio |
| “Dê uma imagem a ele” | Faz uma imagem nova para o take, como o botão **Imagem** do editor, e dá um link que a abre. Uma imagem desenhada neste computador espera até nenhuma música estar sendo feita |
| “Ponha os três melhores em uma playlist chamada Road trip” | Cria playlists, mostra o que elas têm, e adiciona ou remove takes. Pôr um take em **Curtidas** põe estrela nele |
| “Ache um estilo synthwave”, “salve esse estilo como Night drive” | Busca entre seus estilos salvos e os embutidos, e salva um estilo com um nome para o menu de estilos |
| “Crie um espaço chamado Drafts” | Cria um espaço novo para guardar takes |
| “Transcreva *a gravação*” | Transcreve uma gravação em partitura, para poder fazer um cover. Deixa em paz uma gravação que já tem partitura, a menos que pedido |
| “Separe isso em voz e instrumentos” | Separa um take pronto nas partes dele (quatro, seis, ou só voz e instrumentos) e dá um link para cada arquivo e outro para o conjunto inteiro em zip |
| “Salve a receita desse take”, “…e o take junto, num zip MP3” | Dá a receita do take (o que o fez, não o áudio) para mostrar, mudar ou guardar como arquivo, com links para baixá-la sozinha ou com o áudio num só zip |
| “Importe *Night Ferry.yeufonic.json* em Drafts e renderize” | Um take novo a partir de um arquivo de take, com o plano, renderizado quando você pedir. Diz quais LoRAs citados no arquivo não estão instalados, e quando um cover chegou como música |
| “Importe de novo num estilo dream pop, mesma partitura e seed” | Muda a receita antes de importá-la, então só muda o que você citar |
| “Qual motor fez esse take?”, “qual motor está rodando?” | Diz qual motor renderizou um take, e qual o Yeufonic usa agora (ComfyUI ou yue2.cpp) |
| “O Yeufonic está ocupado?” | Diz se o motor está pronto, o que está rodando e com que progresso, o que espera, e se um LoRA está sendo treinado |
| “Exclua esse take” | Mostra o que sairia e pergunta antes; veja abaixo |

Fazer um take leva minutos. O agente o começa e espera, informando o progresso, então você pode pedir a próxima coisa enquanto isso.

### Como pode ser: um exemplo {#how-it-can-work-an-example}

Uma conversa, de uma ideia a uma playlist. Você fala; o agente escolhe as ferramentas (a coluna do meio está aí só para mostrar o que
acontece) e diz o que voltou.

| Você diz | O agente | O que você recebe |
|---|---|---|
| “Escreva uma letra sobre a última noite de um faroleiro, estilo folk, forma de história. Depois faça uma música com ela em um espaço novo chamado Coast.” | `write_lyrics`, `create_space`, `make_song`, depois `wait_for_take` até terminar | A letra, intitulada *The Last Light*, mostrada a você; um espaço chamado Coast; uma música planejada e renderizada lá, com o progresso ao longo do caminho |
| “Toque.” | `get_take`, depois abre o `listen_url` dele | Toca no seu navegador |
| “Boa melodia. Tente mais solta e inquieta, e me dê uma sem canto.” | `make_variations` com solta e inquieta, `instrumental_from_take` | Dois takes dentro da música, e um instrumental ao lado dela |
| “Mostre o que temos.” | `list_takes` em Coast, e com `inside` para a música | Uma lista com um id curto para cada um, para você poder dizer “3f9a” em vez de um título |
| “Tire 3f9a para fora, ponha estrela e dê uma imagem.” | `take_out`, `star_take`, `make_picture` | O solto como take próprio, com estrela (então também nas curtidas), com um link para a imagem dele |
| “Ponha esse e o instrumental em uma playlist chamada Coast demos.” | `create_playlist`, `add_to_playlist` | Uma playlist com os dois |
| “Salve o estilo como Coastal folk.” | `save_style` | **Coastal folk** no menu de estilos do app, pronto para a próxima vez |
| “Agora um dueto: esta letra, com indicações [male voice] e [female voice], cada seção como está escrita.” | `make_song` com `follow_structure` (um plano novo, porque as seções mudam) | Uma música nova que planeja exatamente suas seções, em ordem, com cada linha indicada movida para onde essa voz canta |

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
| `wait_for_take` | Espera (até mais ou menos um minuto por vez) um take que está sendo feito, e diz se terminou |
| `make_instrumental` | Planeja e renderiza um instrumental a partir de um estilo, com uma duração, um espaço e um LoRA de estilo se você os nomear, e seções se você as der |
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
| `render_take` | Renderiza um take planejado, ou renderiza de novo um pronto (com uma seed nova se pedido) |
| `cancel_take` | Para um take na fila ou em andamento |
| `make_stems`, `get_stems` | Separa um take em partes, e depois lista as partes com um link para cada uma e para o conjunto inteiro em zip |
| `list_recordings`, `transcribe_recording` | Mostra as gravações da biblioteca e se cada uma tem partitura; transcreve a que não tem |
| `list_style_loras` | Os LoRAs de estilo instalados, com as palavras-gatilho e as forças salvas com eles |
| `list_voices` | Suas vozes gravadas, se cada uma está pronta e seus padrões. `make_song`, `make_cover` e `render_take` recebem uma pelo nome, com configurações próprias para esse take; `get_take` diz qual voz cantou um take |
| `add_vocal_harmony` | Vozes de harmonia nas seções nomeadas de um take pronto, como take novo. `make_song`, `make_cover` e `render_take` aceitam `vocal_harmony` para adicioná-las ao renderizar; `get_take` lista as seções de um take e a harmonia que ele tem |
| `list_spaces`, `move_take`, `create_space` | Os espaços e o que cada um contém; move um take para outro; cria um espaço novo |
| `list_playlists`, `create_playlist`, `add_to_playlist`, `remove_from_playlist` | As playlists e os takes de uma; cria uma; põe ou tira takes |
| `make_picture` | Uma imagem nova para um take, com um link que a abre. `get_take` também dá o link para a imagem de um take |
| `list_styles`, `save_style` | Seus estilos salvos e os embutidos, buscados por palavras; salva um estilo com um nome |
| `star_take`, `rename_take` | Põe ou tira a estrela de um take; muda o título dele |
| `delete_take` | Exclui um take para sempre, depois de mostrá-lo a você e receber seu ok |
| `save_take_recipe` | A receita de um take, com links para baixá-la sozinha ou com o áudio num só zip, no formato pedido |
| `import_take` | Um take novo a partir de uma receita, num espaço se citado, pronto para renderizar; diz quais LoRAs não estão instalados e quando um cover chegou como música |
| `status` | Se o motor está pronto, o que roda e o que espera, e se um LoRA está sendo treinado; diz qual motor está em uso (ComfyUI ou yue2.cpp) |

### Ideias de uso {#ideas-for-using-it}

- **Um lote de ideias, e depois escolher.** “Faça cinco instrumentais EDM de um minuto em estilos diferentes, no espaço EDM.” Ele os começa um depois
  do outro e avisa à medida que cada um termina. Você ouve, e então diz “ponha estrela no segundo e no quarto e exclua o resto”.
- **Iterar sobre uma ideia.** “Faça um instrumental em um estilo de sintetizador sonhador e toque”, depois “agora o mesmo com mais bateria”, e
  “me dê mais quatro como o segundo”. O agente acompanha qual take é qual, então você pode falar deles pela posição ou
  pelo que disse sobre eles.
- **Covers sem ficar clicando.** “Transcreva *a demo*, e depois faça três covers: folk, synthwave e jazz.” Ele transcreve
  primeiro a gravação se ela não tiver partitura, e depois faz os covers no espaço que você nomear.
- **Trabalhar com um LoRA.** “Liste meus LoRAs de estilo, e depois faça um instrumental com o de jazz.” A palavra-gatilho e as forças salvas são
  cuidadas por você, coisa fácil de errar à mão.
- **Letra do agente, ou do app.** O agente pode escrever a letra por conta própria: “Escreva uma letra sobre um trem noturno e faça uma música
  com ela no estilo folk.” O Yeufonic só vê a letra pronta. Ou peça a do app: “use o autor de letras do Yeufonic, forma hip-hop,
  tom falado”, que a escreve como **Escrever letra** faz na página e a devolve para uma música.
- **Mesma melodia, outra letra.** “Cante isso de novo com esta letra para o segundo verso”: `new_words` mantém a melodia, o tom e o andamento,
  onde uma música nova a partir da letra escreveria uma melodia nova.
- **Comparar ajustes.** “Faça a mesma música duas vezes, uma com harmonia Familiar e outra com Aventureira, com a mesma seed”, e depois
  “agora dê à melhor cada interpretação”. Os ajustes são pedidos pelo nome, então você pode montar um pequeno teste em uma frase.
- **Playlists a partir da audição.** “Ponha todos os takes com estrela desta semana em uma playlist chamada Week 43”, ou “tire os instrumentais de
  Road trip”. Curtidas são os takes com estrela, então a estrela e as curtidas são sempre a mesma lista.
- **Stems para um lote inteiro.** “Separe meus cinco takes mais novos em voz e instrumentos e me dê os links.” Eles entram na fila um atrás
  do outro, e atrás de qualquer render que a GPU esteja rodando.
- **Arrumar a biblioteca.** “Ache os takes com o mesmo título, me diga qual é o mais novo, e exclua os mais antigos”, ou “mova tudo
  o que eu fiz hoje para um espaço chamado Drafts”. Ele trabalha com ids e pergunta antes de excluir.
- **Verificar antes de um trabalho longo.** “O Yeufonic está ocupado?” antes de pôr na fila um render longo ou um lote, para não ficar atrás de um treinamento.
- **Parte de uma tarefa maior.** Como é uma ferramenta que o agente pode chamar, pode fazer parte de algo maior: fazer uma faixa para um vídeo e
  escrever a nota que a acompanha, ou montar um lote do tamanho de uma playlist e nomear os takes por uma lista.

O agente não consegue ouvir um take, então não pode julgar como ele soa: você ouve, e ele faz o trabalho pesado. Também não é um
atalho para pular o motor: a GPU continua fazendo um trabalho por vez, então um lote grande é uma fila longa.
- **Compartilhar um take.** “Salve meu take com estrela com sua receita num zip FLAC” dá um arquivo que outra pessoa pode ouvir e refazer:
  ela pede ao agente dela para “importar este arquivo de take e renderizar”. Ou “importe de novo com o LoRA de jazz, mesma partitura e
  seed”, para ouvir o mesmo plano de outro jeito.

### Vale saber {#things-to-know}

- **Takes podem compartilhar título,** então o agente trabalha com o **id** de um take e mostra um curto (a coluna `short_id`) quando lista takes.
  Você pode nomear um take pelo começo do id dele, quatro caracteres ou mais, desde que só um take comece assim. Se forem dois, ele avisa
  e pede mais.
- **Excluir pergunta duas vezes.** O agente mostra primeiro o que excluiria, inclusive qualquer outro take com o mesmo título, e só exclui
  quando você diz sim. Um take com estrela precisa que você diga explicitamente. Um take excluído, com o áudio dele, não pode ser recuperado.
- **Espaços e LoRAs de estilo são nomeados,** não numerados: “no espaço EDM”, “com o LoRA de jazz”. Um nome que não bate com nada recebe a lista
  do que existe, e nada é criado. A palavra-gatilho de um LoRA é acrescentada ao estilo por você, já que um LoRA faz muito pouco sem ela.
- **Um take novo começa onde o da página começa:** Harmonia em Variada e a interpretação Ampla para músicas e instrumentais (Padrão para covers), a menos que você nomeie outras. Em um motor
  sem o nó de harmonia ele começa em Familiar, já que a Harmonia não pode subir mais ali.
- **Imagens e letras esperam a vez.** Uma imagem desenhada ou descrita neste computador espera até nenhuma música estar sendo feita, e letras
  escritas neste computador entram na fila com o resto do trabalho de GPU, então o agente pode dizer “ainda está sendo feito” e olhar de novo depois.
- **Um instrumental é sempre planejado com uma estrutura com tempos,** calculada a partir da duração que você pede (cerca de dois minutos e meio
  se você não disser nada). Sem tempos, o planejador escreve planos longos demais para usar. Nomeie suas próprias seções e elas são usadas como estão.
- **Só neste computador.** As mesmas verificações de nome de host e de origem da página se aplicam, e não há login, então desligue o ajuste
  quando não o estiver usando, e não exponha a porta a uma rede em que você não confia.

## Registros do sistema {#system-logs}

O app escreve um registro consolidado em tempo real de cada ação importante — planejamento de partitura, render, transcrição de áudio, separação de stems e treinamento de LoRA — com os prefixos `INFO`, `WARN` e `ERROR`.

- **Console no navegador:** clique no botão **Registros** da barra de cima (ou pressione **L**) para abrir um console flutuante, que pode ser arrastado e redimensionado. Ele fica aberto sem bloquear a página, o que deixa você pôr takes na fila e acompanhar a geração em tempo real.
- **Janela separada:** clique em **↗ Destacar** no cabeçalho do console (ou vá direto a `/logs`) para abrir uma janela dedicada aos registros.
- **No terminal:** os registros giram automaticamente em `data/logs/yeufonic.log` no host, onde você pode acompanhá-los ao vivo:
  ```bash
  tail -f data/logs/yeufonic.log
  ```

## A página do próprio motor {#the-engine-s-own-page}

O motor é o ComfyUI (a menos que esta instalação use o yue2.cpp, cuja página é uma simples bancada de testes), e a interface própria dele é acessível: <http://localhost:8189> com Docker, ou
<http://localhost:8188> com a instalação Windows (o `engine_port` em `settings.ini`). Ela só responde
nesta máquina, sem login.

- **É o mesmo motor e a mesma GPU do app.** Um trabalho rodado ali aparece na fila do app como vindo
  de fora, e os trabalhos do próprio app esperam por ele.
- **O histórico dele mostra cada grafo que o app enviou**: o plano, o render e as transcrições, com
  cada ajuste como o motor o recebeu. É um bom lugar para ver exatamente a partir do que um
  take foi feito.

---

<a id="native-linux"></a>

## Linux nativo {#native-linux}

Em um PC Linux com placa de vídeo NVIDIA (`x86_64`, glibc 2.28 ou mais recente), o Yeufonic é instalado e roda sem
Docker nem `sudo`. Tudo fica em uma pasta, `~/.local/share/yeufonic`, com o comando `yeufonic` em `~/.local/bin`.

**Instalar:** baixe `yeufonic-<version>-linux-x86_64.run` da [versão mais recente](https://github.com/yeufonic/yeufonic/releases/latest) e execute-o. Ele
verifica o PC e depois pergunta qual motor, qual tamanho de modelo e quais complementos você quer:

```sh
chmod +x yeufonic-<version>-linux-x86_64.run
./yeufonic-<version>-linux-x86_64.run
```

- **Atualizar:** baixe o `.run` mais novo e execute-o do mesmo jeito. Sua biblioteca, configurações, modelos e
  escolhas são mantidos, e só o que mudou é baixado.
- **Mudar o motor, o tamanho do modelo ou os complementos:** feche o Yeufonic e execute `yeufonic setup`. Ele faz
  as mesmas perguntas, com suas escolhas atuais como respostas.
- **Iniciar e parar:** `yeufonic` o inicia (Ctrl+C o para); depois abra <http://localhost:8090>.
- **Remover:** `yeufonic uninstall`, que oferece manter sua biblioteca e seus modelos.

[linux/README.md](https://github.com/yeufonic/yeufonic/blob/main/linux/README.md) lista todas as opções: por exemplo `yeufonic setup --engine yue2cpp`, `--cpp-model q6` ou
`--low-vram` (para uma placa de vídeo menor) fazem uma mudança sem as perguntas, e `yeufonic start -d` o executa
em segundo plano.

---

## Quando algo dá errado {#when-something-is-wrong}

**O cabeçalho diz que o motor está faltando.** O app funciona sem ele e diz isso. Os renders esperam.
Verifique se o contêiner do motor está rodando.

**Uma música não termina.** Geralmente força demais do planejador. Baixe o Planejador do LoRA para 0.5. O
limite de duração vai pará-la de qualquer jeito.

**Um LoRA parece não fazer nada.** Verifique se a palavra-gatilho está no Estilo, e se a força que
você aumentou é uma que o arquivo realmente tem — o seletor esmaece a outra.

**Um take diz *Render fraco*.** Ele saiu muito mais baixo que o normal do começo ao fim. Alguns takes
assim são só baixos; outros soam finos ou distorcidos. Clique no aviso para normalizá-lo, o que
o leva ao volume habitual e acende em azul o botão de alto-falante dele. Se ainda soar mal, tente outra
seed, e mantenha o Som desse LoRA em 0.5 ou menos. Acontece sobretudo em covers por meio de um LoRA de estilo
treinado aqui.

**Normalizar o volume.** Marque no editor e cada take feito enquanto estiver marcado é levado ao
volume habitual ao terminar, e o botão de alto-falante dele acende em azul. Um take feito sem isso pode ser normalizado
depois com o botão de alto-falante no topo do cartão dele. O arquivo como foi renderizado é guardado ao lado, e
clicar no botão aceso volta a ele. O quão alto ele fica é definido em Configurações, em *Normalizar para*.
Desmarcado, um take mantém o nível com que foi renderizado.

**Um instrumental cantou.** Veja *Quando um instrumental canta* acima. É uma falha do modelo; uma seed nova
costuma resolver.

**Um take não renderiza de novo.** Talvez a gravação dele tenha sido excluída. Os covers mantêm o áudio e a
partitura, mas não podem ser renderizados de novo a partir de uma gravação que não existe mais.

**Nada toca, mas a forma de onda se move.** Verifique o controle de volume e se um stem não está selecionado —
o player segue o último em que se clicou.
