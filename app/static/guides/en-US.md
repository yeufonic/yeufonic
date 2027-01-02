# Yeufonic — the guide

This is about **using** the app. Installing it, and everything you need before it runs, is in the
[README](https://github.com/yeufonic/yeufonic#readme).

The app writes songs with YuE2, a model that works in two steps: first it writes a **score plan** —
the melody, the chords and the sections, as text — and then it **renders** that plan into audio.
Almost everything here follows from that split. A plan costs seconds and can be read, edited and
thrown away; a render costs minutes. So the app lets you look at the plan first.

---

## Your first song {#your-first-song}

1. Press **+ Song** at the top of the left panel. The editor window opens.
2. **Type a style.** A sentence, not a tag list: *"warm indie rock, expressive female lead, jangly
   guitars, 96 BPM"*. This is the single biggest influence on what comes out.
3. **Add lyrics**, or press **Write lyrics** and let Gemma draft them from a description.
4. Press **Write score plan**. The window closes and the take appears in the left panel. With
   **Render as soon as the plan is ready** ticked beside the button, as it is to begin with, the plan
   goes straight on to its render.

To read the plan before anything is rendered, untick **Render as soon as the plan is ready** first. The
take then stops at its plan: open it, and on its **Score** page **Write a new plan** rerolls a melody you
do not like for the cost of a few seconds, and **Render this score** renders it. A take with no audio yet
is filled in; one that already has audio is rendered as a new take beside it, so a render never
overwrites one you may want to keep. **Write a new plan** works the same way: on a take with audio, the new plan is written into a new take beside it (titled *new plan*), and the take you heard keeps its score and audio.

The take appears in the library on the right, and plays in the bar at the bottom.

### The take panel and the editor {#the-take-panel-and-the-editor}

The **left panel** shows the take you last clicked, read-only: its style, its sound settings, the
first lines of its words, and its score as a key, a tempo, a length and each section's chords.
**+ Song**, **+ Cover** and **+ Instrumental** at the top start something new; the one for the
take's own kind stands out. The chevron beside the panel folds it away, so the takes have the width,
and brings it back. Single keys act on the take the panel shows (M for the mastering rack, E for
the editor and more): see [Hot keys](#hot-keys). Click a block's heading (Style, Sound, Words, Score) to fold it to that heading; the panel keeps it folded in this browser.

Making and changing a take happens in the **editor window**. Its main button on the panel says what
fits: *Edit*, or *Review the plan and render* when a plan is waiting. **Video** beside it opens the take's [music video](#music-videos), once the video model is installed. A card's
**Score** and **Again** buttons open it too, and so does double-clicking a card. It has three
columns (the song, the words and the sound), everything in view, with the score on a tab of its own.

Closing the window, with **Close**, the cross or Escape, keeps what you typed.

The button after **Close**, in the top right corner, makes the window fill the whole browser window, and
a second click puts it back to its usual size. The window opens the way you last left it. Filling the window,
the words column takes its full height: the lyrics box (once there are words in it) and the structure grow into
the room, and the player stays at the foot of the column.

The window's top row has the take's own small buttons from its card, larger: Sing again, Variations,
Try more, Inside, Take out, Normalize and Move, each where the card would show it. Normalize is blue
while the take is normalized, and a click then puts it back to the level it was rendered at; Inside is
lit while the take holds others, and closes the window to show them under the take.

### A recorded voice {#a-recorded-voice}

A take can be sung in a voice trained from recordings of someone singing: yours, or a corpus's singer. The take is
rendered as usual; then its vocal is separated, sung again in the voice, and mixed back over the rest. Voices are made
and managed on the **Voices** page, from the menu. It needs the optional voice service (the README's "Recorded
voices"); without it, the voice fields are hidden.

#### Making a voice {#making-a-voice}

**New voice** makes a voice from your own recordings, or one trained on a corpus's songs. A voice of recordings starts
empty, and its page gathers them:

- **Record…** opens the recorder. Each take you keep goes to the voice as it was sung, never autotuned.
- **Upload…** takes audio files.
- **From the library…** adds recordings you already have, such as a vocal you recorded for a cover. Each has a player
  to hear it first, and is pointed at, not copied.

Each recording says whether it is a voice alone (**vocals only**, ticked for what you recorded here) or a song, which
is separated first. The page counts the singing: about ten minutes across your range is plenty, and a short recording
already gives a recognizable voice. Then press **Train**.

Training waits its turn on the GPU and shows its progress in the job pill and the log. **Train again** retrains on the
recordings as they are now, or on the corpus's songs. **What it learned from** keeps each song's separated vocal and
the excerpts trained on, to listen to. Settings → *Voice Training* sets how much singing a voice learns from, how
many passes, and the trainer architecture (**RefineGAN 32k + Spin-v2** by default, ticked in the installers and prompting before downloading if skipped, or **HiFi-GAN 48k + ContentVec** under the Applio engine).

#### Settings for a voice {#settings-for-a-voice}

These are the voice's defaults, set on its page. A take can have its own (below).

| Setting | What it does |
|---|---|
| **Octave** | Moves the voice a whole octave up or down, for a singer whose range is far from the take's. |
| **Vocal level**, **Instrument level** | The balance of the remix. |
| **Likeness** | How closely the voice keeps to the singer's own sounds. Higher sounds more like them, and can sound more processed. At 100% the voice can lose the words: words the singer was never heard singing can come out garbled, and the editor says so. |
| **Formant** | The size of the voice, its pitch kept: *Deeper* sounds larger, *Brighter* smaller. |
| **Blend** | How much of the vocal the voice sings; the rest is the rendered vocal it was made from. |
| **Room** | A short room under the converted vocal (*Dry*, *Subtle* or *More*), so it sits in the mix. |
| **Brightness** | *Auto* lifts its upper range to match the rendered vocal's; *Off* leaves it as converted. |
| **Breaths and consonants** | How far they keep the rendered vocal's own sounds: *Kept* stays clear but carries a trace of it, *Converted* can tear. |
| **Dynamics** | Whose loudness the vocal follows from phrase to phrase: the take's as rendered, or the voice's own swells. |
| **Tail gate** | Softly fades quiet reverb tails and low-level bleed at the end of sung lines, both before and after conversion (*Off*, *Gentle*, *Standard*, *Firm*, or *Tight*). Raise toward *Firm* or *Tight* if you hear low groans at phrase endings; lower toward *Gentle* or *Off* if soft, breathy endings feel clipped. |
| **Voicing** | How confident the pitch tracker must be before singing a frame as a pitched note (*Sensitive*, *Balanced*, *Strict*, or *Very strict*). Stricter settings treat uncertain breaths and decaying tails as unvoiced so the voice model stops singing them as low groans. |
| **Pitch floor** | Lowest sung pitch (*50 Hz* to *140 Hz*, default *75 Hz*). Anything below this frequency is treated as unvoiced instead of sung; raising it closer to the singer's lowest real note prevents low sub-octave croaks and groans at phrase endings. |

#### Using a voice in a take {#using-a-voice-in-a-take}

In the editor, pick the voice under **Recorded voice**. **Settings** beside it opens all thirteen settings above for this take
only; the take keeps them, and the button says *own settings* when they differ from the voice's. The same collapsible **Voice settings**
panel is available in **Jam** under **Vocals → Tone:** when a recorded voice is picked (and **Full Song** snapshots all thirteen settings onto the saved take).

#### Hearing a voice before you use it {#hearing-a-voice-before-you-use-it}

**Hear it**, in those settings, plays the voice singing a short loop, *A man singing* or *A woman singing*, round and
round while you change the settings, so you hear each change as you make it. **Save as a new voice…** keeps what you
hear as a voice of its own, on the same model.

**Your own loops.** The two loops come with the app; you can add your own:

1. Find or record 15 to 30 seconds of one voice singing alone: dry, with no backing, reverb or harmonies.
2. Save it as FLAC, WAV, MP3, M4A, OGG or Opus, under the name you want listed.
3. Put it in the library's *voice-loops* folder: `data/voice-loops` with Docker; on Windows, inside the `data` folder
   of the install, unless `data_dir` in `settings.ini` names another library folder.
4. Open **Settings** again: it is listed by its file name.

#### Sharing and importing voices {#sharing-and-importing-voices}

- **Download voice** saves a trained voice as a zip to give to someone.
- **Import a voice…** adds one: that zip, or an RVC model from elsewhere (its `.zip` or `.rar` archive, or its `.pth` and `.index` chosen
  together). A voice imported without its index can take it later with **Add its index…**: Likeness draws on it.
- **Ready-made voices**, RVC models trained by others, can be found on sites such as
  [voice-models.com](https://voice-models.com/): **Import a voice…** takes the `.zip` or `.rar` archive as downloaded.
- A take's recipe names its voice and the take's settings for it, and importing it picks up the voice of that name on
  this install, if there is one.

#### Getting a clean voice {#getting-a-clean-voice}

The result is a converted vocal over a separated backing, so it is less seamless than a vocal the model sang itself.

- A voice learns the recording's reverb and production along with the singer, so clean, dry singing with a clear lead
  vocal makes a cleaner voice than a corpus of mixed songs.
- A single song or a short recording gives a recognizable voice, but one that can blur words it never heard sung.
- A voice trained on far more singing, for many more passes, as ready-made voices often are, keeps the words even at a
  high Likeness.
- If you hear a low, groan-like artifact at the end of sung lines (caused by the pitch tracker locking onto faint reverb tails or bleed as a phrase fades out), try setting **Tail gate** to *Firm* or *Tight* and **Voicing** to *Strict* or *Very strict* (keeping **Pitch floor** at *75 Hz* or raising it near the singer's lowest real note).

### Advanced settings {#advanced-settings}

The **Advanced+** button in the editor's header opens settings for this one take. Most songs never
need them. They are saved with the take, so *Edit* finds them as you left them.
The button lights up when any setting differs from its default, and **Reset to defaults** puts
them all back.

Every number is used as you type it. One outside a setting's usual range (the range its row names) turns its box amber and is still used, for anyone who wants to experiment; one the engine cannot take, such as a top_p above 1, is set to the nearest value it takes once you leave the box, and the box says so.

**Values away from the defaults can break a take.** These settings change what the model is asked to do, and some combinations (a high planner temperature with a livelier Plan variety, for one) make the plan come out unreadable or the render fail. If a take fails after a change here, press **Reset to defaults**, or move the values back towards their defaults, and try again; the log names the values a failed plan or render ran with.

Some of these act on the plan, and some on the render and the finished file:

- **Diffusion steps** (16–64, default 32): how many steps the audio decoder takes. More steps take
  longer to render.
- **Follow the style/CFG** (0–100, default 1.0): how firmly the music follows the style and the words, the guidance
  of the stage that turns the score into sound (CFG). Above 1.0 it leans further towards them; below it, away. The
  difference is subtle at small values, and a render takes a little longer. Any value the engine takes can be
  entered: very high guidance tends to sound harsh rather than closer. It is shown when the engine has it: yue2.cpp, or the ComfyUI engine
  at its newer version (rebuild an older Docker engine to get it).
- **Avoid:** words to steer away from, such as "drums" or "rap vocals". They are added to the style
  as "avoid: …". It is a hint to the planner, not a guarantee: the renderer has no negative prompt.
- **Key lock:** the plan is moved to this key once the planner has written it. The planner ignores
  a key named in the style, so this is done to the score itself: every note and chord shifts by the
  same interval and the key signature is rewritten. A minor plan stays minor, and only the tonic
  moves. A plan the app cannot read with certainty, such as one in a modal key or with a key change
  part way, is left in the planner's key and the log says so.
  The planner cannot be asked for a mode, so the lock names only the note; for a song in minor, make a few and keep a minor one (**Try more** makes several at once).
- **Tempo lock** (BPM): the plan is set to this tempo, replacing any tempo in the style or in the
  planner's own score, and the render follows it.
- **Time signature** (Auto, 4/4, 2/4, 3/4 or 6/8): the plan is written in this time signature, and the render follows it: 3/4 for a waltz, 6/8 for a lilt. Auto leaves it to the planner, which mostly writes in four. Not for a cover, which keeps its recording's.
- **Score token cap** (default 8192): the most the planner may write. A lower cap stops a short
  song's plan running on.
- **Chord hold limit** (bars, default 8): the most bars the planner stays on one chord root before
  it must change.
- **Outside harmony bonus** (0–10, default 0): how strongly the planner is pushed toward borrowed
  chords and roots outside the home key. These two act on the planner's choices, so they show as a
  difference in the chords of the plan rather than as a clear difference by ear. Compare the Score
  window.
- **Voices follow the cues** (a tick under the lyrics box, shown once the lyrics have a voice cue such as
  `[male voice]`; on for a new take): the melody of each cued line is moved by octaves to where the voice its
  cue names is sung. See [The words](#the-words).
- **Follow this structure exactly** (a tick under the lyrics box, not in Advanced+; songs; off by default): the plan writes exactly the sections the lyrics name, in
  order, and no others. Left off, the planner shapes the song itself and often adds an intro, an outro or an
  interlude, or leaves a section out. A plan can still end before the list does.
- **Sections open differently** (Follow Harmony, Always, Never): whether a section may open on the same
  chords as the one before it. *Follow Harmony* turns it on from Colorful up and leaves it off below; *Always* and
  *Never* decide for this take at any step, so two plans can be compared with and without it.
- **Target loudness:** the level a take is normalized to. It applies only when normalizing is on.
- **Outro fade** (seconds, default 3): the length of the fade when a take is cut off at the length
  cap.
- **Sampling** (folded at the foot of the window): the planner's and the music stage's own sampling values, temperature, top_p, top_k and repetition_penalty, for anyone who wants them by number. Each box left blank follows Plan variety (the planner) or the Interpretation (the music stage) and shows its value greyed; a value typed replaces that one alone, and the card then says *(custom)* beside the Plan or the Interpretation. The values are saved with the take and its recipe file. Values far from the presets can make the planner write a score that will not render.

### What to put in the Style box {#what-to-put-in-the-style-box}

YuE2 reads this as a description of a recording, so describe a recording. Language, genre, voice,
instruments, mood, tempo and production, roughly in that order, all in one sentence. Bare tag lists
work less well, and section markers such as `[Verse]` belong in the lyrics, not here.

The **Vocal** chips below write into the style for you: female, male or duet, and a character such
as breathy or raspy. They are a shortcut for typing, and you can edit the result by hand.

**Sounds**, under the box, offers instruments, ways of playing, genres, production and rhythm. Click one to add it to the style, or click it again to take it out, and use its four bars to say how strongly you want it, from Subtle to Lead. The instruments are in groups such as Synths, Strings and Brass: click a group to open it. What you type in the box shows there as well. To get a style from a recording, see [Extracting the style](#extracting-the-style).

### Drafting the lyrics {#drafting-the-lyrics}

**The structure.** Above the lyrics box, while it holds no words, a song has a **structure** to build, as an
instrumental has: a list of sections you can reorder, remove and add to (intro, verse, pre-chorus, chorus, bridge,
interlude, outro).

- **Start from** fills it with a common shape, and each shape's tooltip says what it suits.
- An **interlude** is an instrumental passage: the writer puts its tag on a line of its own, and the planner plays it
  with the instrument voice.
- **Put sections in the lyrics box** drops the tags in as empty sections to write under by hand.
- Once the box has words, the lyrics are what is sung and the structure steps aside.

**Write lyrics**, beside the lyrics box, asks what the song is about and writes words for the sections you built.

- **Lines in a verse or chorus** sets how long each is: more lines in a section make a longer song, because the
  planner writes about as much music as there are words.
- The Style above sets the mood.
- Gemma writes the draft on the same engine, and it lands in the box with a title if you had not given one; an
  [external LLM](#external-llm) can write them instead, configured in Settings.
- The window closes as soon as the draft starts, and the progress shows beside the lyrics box.

The lyrics editor's buttons add any of these sections too, along with voice cues (+ Male, + Female, + Both).

**How the lines sound** sets the rhythm and rhyme the writer aims for, from *Natural* (the default) to *Short and
punchy* or *Long and flowing*: [The words](#the-words) lists each.

It is a first draft. The lines scan and rhyme, but a model reaches for familiar images, and nothing
checks whether a line is already someone else's. Read it and make it yours before you plan.

---

## Writing a song from a prompt: every option {#writing-a-song-from-a-prompt-every-option}

**+ Song** has a lot of choices now. None of them is required: a style and some lyrics are enough, as in
[Your first song](#your-first-song). This chapter goes through all of them in the order the editor shows them,
its three columns (the song, the words and the sound), and then what to do after the plan. It ends with a
table for the common wishes, such as a longer song or a chorus that sounds different from the verse.

The columns can be made wider or narrower: drag the bar between two of them (it shows when the mouse is over the gap), and double-click it for the usual widths. The widths are kept in this browser. In a narrow window the columns stand one above another instead.

### The song {#the-song}

- **Title.** Optional. Left blank, the first line of the lyrics is used.
- **Style.** The **Choose a style…** list holds 200 starting points, from afrobeats to zydeco, in alphabetical order.
  Picking one fills the Style box with a full description, which you can then edit. The chips under it are ten quick
  starts for a song: warm indie rock, soulful jazz-pop, synthwave, acoustic ballad, heavy rock, modern pop,
  country, hip hop, smooth R&B and dance pop. See [What to put in the Style box](#what-to-put-in-the-style-box).
- **Write style.** Type a brief idea in the Style box and press **Write style** beside **Choose a style…** to expand
  it into a rich, detailed YuE2 style prompt covering subgenre and era, specific instruments and playing techniques,
  rhythm and bass groove, tempo, harmonic color, production character, mood, and vocal delivery (or lead instruments in
  Instrumental mode). It uses the LLM chosen in Settings: your external LLM runs right away without waiting behind a
  render, while local Gemma queues on the GPU and unloads when finished. Any active style LoRA trigger word is kept at
  the front.
- **Saving a style of your own.** **Save**, beside the list, keeps what is in the Style box under a name you give
  it. The list's first entry, **Saved styles**, opens onto the ones you kept; the bin beside one deletes it, and the
  list's search finds them along with the 200. Saving under a name you have used replaces that style. A style
  LoRA's trigger word is left out of what is kept, and put back for whichever LoRA is chosen when you use the style.
- **A tempo in the style is only a hint.** The planner often picks its own. To fix the tempo, use **Tempo lock** in
  Advanced+.
- **Vocal.** The chips write a voice (female, male, duet and a character) into the style for you.
- **Style LoRA.** Under the sound column. See [Style LoRAs](#style-loras).

### The words {#the-words}

**The structure.** Above the lyrics box, while it holds no words, there is a list of sections: the order the
song will go in. Each row can be changed to another section, moved up or down (or dragged), or removed, and the
chips under the list add a section. The sections are intro, verse, pre-chorus, chorus, bridge, interlude and outro.
An **interlude** is an instrumental passage: it has no words, and the planner plays it with the instrument voice.
(`solo` is not a section the planner knows; interlude is the way to ask for one.)

**Start from…** fills the list with a common shape. Hover an option to see what it suits:

| Shape | Sections | Suits |
|---|---|---|
| Verse, chorus, bridge | verse, chorus, verse, chorus, bridge, chorus | the classic song: pop, rock, country |
| Short | verse, chorus, verse, chorus | folk, punk, early rock and roll |
| Intro and outro | intro, verse, chorus, verse, chorus, outro | ballads, soft rock, singer-songwriters |
| Story | verse, verse, chorus, verse, chorus, outro | story songs, folk, country |
| Pop with pre-chorus | verse, pre-chorus, chorus, verse, pre-chorus, chorus, bridge, chorus | modern pop, dance-pop, pop rock |
| Hook first | chorus, verse, chorus, verse, chorus, bridge, chorus | streaming-era pop, indie pop |
| Short and simple | verse, chorus, verse, chorus, chorus | punk, garage rock, rockabilly |
| Hip-hop | intro, verse, chorus, verse, chorus, verse, outro | rap, hip-hop, trap, R&B |
| Double bridge | verse, chorus, verse, chorus, bridge, bridge, chorus, chorus | power ballads, progressive and symphonic rock |
| Interlude | verse, chorus, interlude, verse, chorus, bridge, chorus | rock, pop rock, indie |
| Every part | intro, verse, pre-chorus, chorus, interlude, verse, pre-chorus, chorus, outro | pop, dance-pop |

**How many sections.** The planner usually writes 8 to 10 sections whatever the lyrics ask for, so a list longer
than 10 gets condensed and the words of the sections it drops are not sung. The builder says so when the list is
that long. A song does not get longer by adding sections; each one just gets shorter. See
[Making the song longer](#making-the-song-longer).

**Put sections in the lyrics box** drops the sections in as empty tags, ready to write under by hand. Once the box has
words, the lyrics are what is sung, and the builder steps aside.

**Write lyrics.** Describe what the song is about and a model writes words for the sections you built. It asks for
three things:

- **Lines in a verse or chorus** (4, 6 or 8; 6 is the default). More lines in a section make a longer song,
  because the planner writes about as much music as there are words. An intro, bridge or outro stays at 2 to 4 lines,
  and an interlude has none.
- **How the lines sound.** The list shows the syllables each line aims for. The old writer produced the same
  eight-syllable rhymed lines nearly every time, so this changes that:

| Choice | Aims for | What you get |
|---|---|---|
| Natural (the default) | 3-13 syllables | A mix of short and long lines, some rhymes, no steady beat |
| Regular rhyme | 6-10 syllables | Even lines that rhyme in pairs: the traditional shape, and what the writer used to do |
| Spoken rhythm | 5-14 syllables | Conversational and rhythmic, like speech or rap, with internal rhymes |
| Loose rhyme | 4-13 syllables | Some rhymes, some slant rhymes, some none, and lines of different lengths |
| Short and punchy | 3-6 syllables | Short lines and repeated phrases |
| Long and flowing | 10-14 syllables | Long lines that run on like a thought |

  The last choice is remembered. These are aims, not guarantees: a language model follows them closely for the
  extremes (short and punchy, long and flowing) and more loosely for the subtle ones.
- **The brief** itself, in your own words, and the Style above, which sets the mood. The brief is kept with the take,
  so opening a take and pressing **Write lyrics** shows what it was asked to be about, ready to change and write again.

The draft lands in the lyrics box, and the window closes as soon as it starts. It is a first draft: read it and make it
yours.

**Follow this structure exactly** (the tick under the lyrics box, off by default). The planner treats the section
tags in the lyrics as guidance, and left alone it writes its own shape: it often adds an intro and an outro,
swaps a bridge for an interlude and a verse, or condenses a long list. With this on, the plan writes exactly the
sections the lyrics name, in that order, and no others. It cannot add an intro or an outro that you did not
list. The planner still decides what the music is and when each section starts. It applies to songs only.

**Who sings each line: voice cues.** A line on its own in square brackets that names a voice says who sings the
lines under it, until the next cue or the next section:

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

Write a cue as `[male voice]`, `[female voice]` or `[both voices]`, each on a line of its own in square brackets.

- The expanded lyrics editor has **+ Male**, **+ Female** and **+ Both** buttons in its header to insert them at the
  cursor.
- These are the forms the feature was tried with, along with `vocal` for `voice` (`[female vocal]`) and
  `[male and female voices]` for both.
- You can add words of your own after a comma, as in `[female voice, soft and close]`; they do not change who sings.
- A section with no cue is left to the planner.
- Other spellings are read as well, so lyrics written elsewhere are not ignored: `[man]`, `[woman]`, `[duet]`, a cue
  inside a section's tag such as `[Verse 2 - female vocal]`, and a cue in parentheses, `(female voice)`. Square
  brackets are the safer habit: words in parentheses are usually backing vocals, and may be sung.

**A cue alone does not decide the voice.** The singer comes mostly from how high the melody is written: the same line
an octave up is sung by a woman, and the planner likes to write a verse in two octaves, changing every four lines or
so, whoever was cued.

- **Voices follow the cues** (a tick under the lyrics box, shown once the lyrics have a cue; on for a new take) keeps
  the cues: when the plan is written, each cued stretch of the melody is moved by whole octaves to where that voice
  sings, low for a man and high for a woman. Nothing else in the plan changes.
- It is done again before each render, so it follows a change to the words or to the score.
- In the Score page, **Voices to cues** does the same once to the score in the box, for a take made without the tick;
  save the score and render it.

Three things to know:

- **Who sings a line is still partly chance.** With the melody in the right place most lines go to the voice
  cued, but a render can give one to the other singer all the same. Render it again with another seed, or use
  **Try more**.
- **Both** puts the line where a woman sings and leaves the second voice to the render, which often brings one
  in for a chorus. It asks for a duet rather than making one: how much of the second voice you hear varies from
  render to render. There is no way yet to write two singers on one line without the words suffering.
- A take made before this tick existed keeps its score as it was; tick it, or use **Voices to cues**, to fit it.

**Writing by hand.** The Expand button opens a full-size editor with buttons for intro, verse, pre-chorus,
chorus, bridge, interlude, outro and instrumental. A section is a line such as `[Verse]` followed by its lines; a
tag with no lines under it, such as `[Interlude]`, is an instrumental passage.

### The sound {#the-sound}

- **Harmony** (the slider): how adventurous the chords are. A new song starts at **Varied**, with the interpretation
  set to **Wide** (and **Standard** for covers): in our own testing that pair gave the most musically interesting renditions, so it is a good place to start. Move
  either to taste. Existing takes keep what they were made with. The planner left alone tends to write one four-chord
  loop and use it for every section, and each step pushes it a little further from that. The steps build on each
  other:

  | Step | What it does to the chords | Reach for it when |
  |---|---|---|
  | Familiar | Nothing: YuE2's own chords, often one loop for the whole song | You like the planner's first idea, or want the plainest backing |
  | Varied | Discourages repeating the exact chords it has just used, so it recolors them (an F, then an Fmaj7) but stays in the key | The loop feels too samey, and you want the song to stay conventional |
  | Colorful | The same, harder: verse and chorus part ways, with richer chords. A section also may not open on the same chords as the one before it, so a chorus no longer starts the way its verse did | You want the chorus to feel like a lift, not a repeat. A good first step up |
  | Adventurous | Discourages recently used *roots*, not just spellings, so the harmony has to travel, and it borrows chords from outside the key | You want movement and surprise, and will listen for a chord that sounds odd |
  | Outside | Adventurous, with a pull towards chords outside the key | Experiments. Expect to reject some plans |

  From Colorful up the chord choices come out more distinct from section to section: more different chords in a
  song, more four-bar patterns that are not repeats, and less of the chorus copying the verse's opening. The plan is
  still a normal song, so it is worth trying a step or two higher before reaching for a wilder Plan variety.
  Under **Advanced+**, **Sections open differently** can be set to *Always* or *Never* to try a plan with and without
  the chorus rule; the default, *Follow Harmony*, is on from Colorful up. A style such as trap or ambient is often
  loop-based by nature, so expect a smaller change there than in pop or rock. See [Harmony](#harmony) for the measurements.
- **Plan variety.** How freely the planner writes everything else. See [Plan variety](#plan-variety).
- **Interpretation.** How the notes are performed when rendered. See [Interpretation](#interpretation).
- **Length cap.** The latest the song may stop. See [Length](#length).
- **Mode.** *Full* keeps the chords of the plan; *melody* leaves the accompaniment free. *No score*, for songs, writes
  no plan at all: see [A song with no score](#a-song-with-no-score).
- **Seed**, and **keep this seed**. See [Seed, and reproducing a take](#seed-and-reproducing-a-take).
- **Production polish** and **Normalize volume.** See [Production polish](#production-polish).
- **Render as soon as the plan is ready**, beside the button at the foot of the window, runs the plan and the render
  without stopping in between. It is ticked to begin with, and the editor remembers your choice. Untick it to read the
  plan first.
- **Advanced+** (the button in the header): diffusion steps, Follow the style/CFG, Avoid, Key lock, Tempo lock, the longest score,
  chord hold limit, outside harmony bonus, Sections open differently, target loudness and the outro fade. See
  [Advanced settings](#advanced-settings).
- **Mastering** (the button to its left, or press **M**, when the take has sound) opens the mastering rack over the editor for the
  take in it. The button is green while the rack changes how the take sounds. Switch between **Master** and **Vocal** buses in the bar under the header to shape the whole mix or process the isolated vocal separately with live **Vocal level** (-12 to +12 dB), **Backing** (-12 to +6 dB), and live-only **Solo** controls (recorded-voice takes, including takes with vocal harmony, keep their pre-mix vocal and backing halves automatically; other sung takes use separated stems or offer **Make stems**). The rack's modules, in order:

  1. **DS-201 Noise Suppressor & Gate** (below)
  2. A 1073-style EQ
  3. A parametric equalizer
  4. A compressor
  5. **501 Chorus Echo** (below)
  6. A stereo imager (Master bus)
  7. **480L Mastering Reverb** (below)
  8. **3D Space** (Master bus, below)
  9. A limiter

  Each module folds to its bar with the arrow at its left, and the take keeps which are folded. Knobs and faders adjust by vertical click-drag (**Shift** for fine control, double-click to reset) so two-finger trackpad scrolling always scrolls the rack cleanly.

  **DSP engine (`WEBAUDIO | WASM`).** The switch in the rack header defaults to **WASM**, which runs the full mastering strip (DS-201 Noise Suppressor & Gate, 2x-oversampled 64-bit 1073 and 7-band EQ, zero-latency 76-LN FET compressor, 501 Chorus Echo, Vintage Stereo Imager, algorithmic 480L reverb, and 4x-oversampled 670 true-peak brickwall limiter with ITU-R BS.1770-4 LUFS and true-peak metering) inside a single Rust WebAssembly AudioWorklet pass. Switch back to **WEBAUDIO** at any time to compare; over plain remote HTTP (where browsers disable AudioWorklet), the rack falls back to Web Audio automatically.

- **DS-201 Noise Suppressor & Gate**, first in the chain on both the Master and Vocal buses (in both WASM and Web Audio), combines two independent noise-control stages with 6 factory presets:
  - **DE-NOISER:** a music-safe adaptive broadband de-noiser for continuous hiss, hum, and room air, with **BROAD** (full spectrum), **HISS** (high-frequency tape, mic, and air hiss), and **HUM+HISS** (50/60 Hz mains hum, rumble, and upper hiss while protecting the vocal core) focus modes, **SUPPRESS** depth (`0-100%`), **FLOOR** sensitivity ceiling (`-75` to `-20 dB`), and a live dB reduction LED meter.
  - **KEY FILTER:** shapes the sidechain trigger signal with **LO CUT** (`20 Hz` to `2 kHz`, rejecting kick/bass bleed) and **HI CUT** (`500 Hz` to `20 kHz`, rejecting hi-hat/cymbal bleed), plus live-only **KEY LISTEN** to solo the filtered trigger signal while dialing in cuts (never baked into exports).
  - **DYNAMICS:** switches between a smooth soft-knee downward **EXPANDER** and a dual-threshold hysteresis **GATE**, with **THRESH**, **RATIO / HYST**, **RANGE** (`-80` to `0 dB` attenuation floor), **ATTACK**, **HOLD**, **RELEASE**, **CLOSED / HOLD / OPEN** traffic-light lamps, and a live attenuation meter.

  **The parametric equalizer.** Each of its seven bands is a dot on the graph:

  - Drag a dot across for its frequency, and up or down for its gain.
  - Turn the wheel over it for its width; double-click it to put it back.
  - The strip under the graph sets the chosen band's kind (low cut, low shelf, bell, notch, high shelf, high cut) and
    switches it on or off.
  - **Flat** puts every band back to 0 dB, and the button in the graph's corner changes how many decibels the graph
    shows.

  **Keys.** With the rack open, space plays and pauses the take, **M** closes the rack, and the arrow keys move through it and set the volume,
  as on the main page. Escape closes the rack, and again closes the editor.

- **501 Chorus Echo**, between the compressor and imager/reverb on both the Master and Vocal buses, models a classic tape echo, stereo BBD chorus, and 3-spring reverb unit:
  - **CHORUS** pushbutton + **INTENSITY** knob: smooth dual-phase stereo chorus.
  - **ECHO** and **S on S** pushbuttons: 4-head tape delay (**MODE** 1 to 6: `PB1`, `PB2`, `PB3`, `PB1+PB3`, `PB2+PB3`, `PB1+PB2+PB3`) plus the extra-long Sound-on-Sound head (`0.55 s` to `1.8 s`), with tape saturation, high-frequency feedback damping, gentle wow and flutter, **REPEAT / SINGLE** (feedback vs one-shot slapback), **DIRECT ON/OFF** kill-dry, and optional **SYNC** locked to the take's detected BPM (`1/16` to `1/2`).
  - **REVERB** (**VOLUME** from `OFF` to `100%`): 3-spring tank reverb, plus wet-only **TONE** (**BASS** and **TREBLE**, ±10 dB), input LED level bar, and 8 factory presets.

- **480L Mastering Reverb**, between the imager and 3D Space, adds vintage studio space tailored for mastering: 6 base algorithms (*Large Hall*, *Medium Hall*, *Small Hall*, *Plate*, *Ambient Space*, and *Room*), 32 classic 480L v3.0 bank and mastering presets with `<` / `>` steppers, switchable 12/24 dB/oct pre-reverb HPF and LPF, Mid/Side input and output matrices, a dry-sidechained **Dynamic Wet Ducker** with an 8-LED gain-reduction meter, stereo width (0–150%) and a 24 dB/oct **Mono-Maker**, linear-phase Dry/Wet mix with **Mastering Scale** (0–10% fine throw), **Delta (Solo Wet)**, and a toggle between the classic 6-fader **LARC** view and the all-in-one **Mastering View**.

- **3D Space**, a module of the rack between the reverb and the limiter, places the take around you for headphones,
  in one of two ways:

  | From | What you set |
  |---|---|
  | **Mix** | Two virtual speakers in front (**Width**) and two behind (**Rear**), with **Surround** setting how much of the mix's width and ambience plays from those behind; drag the speakers on the circle as well. **Height** lifts them all and **Room** adds a short room. |
  | **Stems** | Each of the take's stems is placed on its own: choose one under the circle, then drag round the circle to place it, and the wheel spreads it. **Make stems** opens the Stems window when the take has none. |

  **Front**, **Wide** and **Around** set it all at once. What you hear is for headphones and is never part of the
  take's own file. To keep it:

  - **Download**, under Headphones, saves it as a WAV.
  - **FLAC** and **AC-3**, under 5.1 Speakers, save the take for surround speakers (from stems, each goes to the
    speakers either side of where it is placed).
  - The take's Save window offers the same downloads while its Space is in.

### Making the song longer {#making-the-song-longer}

The length of a song is set by its plan, and the render follows the plan's length. These are the things that move it:

| To get… | Do this |
|---|---|
| A longer song | Give each section more lines (**Lines in a verse or chorus**: 6 or 8) |
| A slower, longer song | Set a **Tempo lock** in Advanced+. The same plan at a lower BPM runs longer |
| A longer song by adding sections | This does not work: a plan has about 8 to 10 sections, so more just get shorter or are condensed |
| More than the plan allows | Write a new plan; lengths vary a lot between runs on the same words |
| A song that stops at the end of its words | Raise the length cap only if it is being cut short; the cap is a limit, not a target |

### After the plan {#after-the-plan}

- **Render this score** makes a new take whenever the open take already has audio, so a render never overwrites one
  you may want to compare. A take with no audio yet is filled in.
- **Another voice for the same tune.** A score is written for the voice it was planned with, and YuE2 sings its notes
  where they are written, so a tune planned for a female voice comes out female whatever the style, the LoRA or the
  seed say. When the style in the editor asks for the other voice than the take's, a tick box beside **Render this
  score** moves the sung melody first: an octave by default (down for a male voice, up for a female one), which leaves
  the backing as it is, or a smaller step from its list, which moves the song's key with it. The new take keeps the
  moved score; the original is not changed.
- **Keep this tune** (after changing a take's words): sings the take's score with the new words, as a new take. The
  tune cannot gain sections or notes, so if your words have more sections than the tune does, or far more or far fewer
  syllables than it has notes (long lines on a tune made for short ones, or short lines on one made for long ones), the
  tick clears itself and a new plan is written, with a line saying why. See [Same tune, new words](#same-tune-new-words).
- **Filter the library.** The **Song**, **Cover** and **Instrumental** toggles beside the filters show only those
  kinds in the open space; pick more than one, or none for every kind.

---

## Reading and fixing the plan {#reading-and-fixing-the-plan}

The plan is written in **ABC notation**: music as plain text, letters instead of dots on a stave.
Chris Walshaw devised it in the early 1990s for sending folk tunes by email, and it stuck.

You do not need to read it. The app renders the same plan as a **chord chart** and as real **staff
notation** below the editor, and **Piano roll** opens all of it full size. But the text is what YuE2
wrote and what it renders from, so it is worth being able to find your way around.

### Reading a plan {#reading-a-plan}

A plan begins with a header, one letter and a colon per line:

```
X:1
M:4/4
L:1/32
Q:1/4=120
V: Vocal clef=treble name="Vocal Melody"
V: Ins   clef=treble name="Ins Melody"
K:D#m
```

| Line | Means |
|---|---|
| `X:1` | the tune's number. Every ABC file starts with one |
| `M:4/4` | the meter — four beats in a bar |
| `L:1/32` | the unit length: a bare letter lasts a thirty-second note |
| `Q:1/4=120` | the tempo — a quarter note at 120 beats per minute |
| `V:` | declares a voice. YuE2 writes two, a vocal and an instrumental line |
| `K:D#m` | the key, D sharp minor. `K:` always comes last in the header |

Then the music itself:

```
% intro
V: Vocal
z24z4"D#m"z4|"D#m"z32|
V: Ins
Z|d16a16-|a16g8a8|
```

- **Notes are letters.** `d16` is a D lasting 16 units. Lowercase sits an octave above uppercase,
  and `'` or `,` shift it further.
- **`-` ties** a note into the next one, so they sound as one.
- **`z` is a rest**, with a length like a note. A capital `Z` rests for a whole bar.
- **Chords live in double quotes**, like `"D#m"`, and sit in front of the note they start on. These
  are what **find and replace** edits.
- **`|` is a bar line**, and **`%` starts a comment** — which is how the sections are marked:
  `% intro`, `% verse`, `% chorus`.

So that fragment says: D sharp minor, four four, 120 beats per minute, and through the intro the
vocal rests while carrying the chord, while the instrument plays a tied D and A, then G and A.

Two practical consequences. **Editing chords is safe** even if the notes look opaque — they are only
the parts in quotes, and everything else can be left alone. And **if you edit the plan, the render
uses what you edited**, so repairing one is usually faster than rerolling until a good one appears.

### Hearing it {#hearing-it}

The **Notation** tab has a player above the staves. Press **Play** to hear the plan as the box has
it, edits and all, so a melody you are unsure of can be judged by ear before a render is spent on
it. The notes it is playing are picked out as it goes, and its tempo control changes the preview
only, not the score. Playing it stops whatever the player bar had, since two things at once is no
use to anyone, and closing the window — or moving to Chart or Lyrics — stops it too, so nothing is
left playing with no control in reach.

**Instruments** plays each voice with an instrument the Style names, rather than a piano throughout:

- A style that says *electric guitar, drums* is heard with a guitar, its chords played by another, and a bass under
  them. A sung line is stood in for by a voice, and an instrumental's melody is not.
- A style that names drums gets a drum part too, written against the score's own meter — a backbeat for rock, four to
  the floor for dance, a ride for jazz, something sparser for a ballad — and it plays all the way through, since the
  score has no sections for it to sit out.
- The line beside the player says what it chose, and unticking it goes back to the piano you would otherwise hear.

This is a reading of the style, not of the render: YuE2 decides the real performance and adds parts the score never
had, so treat it as the plan played in the right colors rather than as what the take will sound like.

**Download MIDI** saves the score for a DAW:

- Each part is a track of its own, on its own channel, with the instrument the preview used set on that channel: the
  vocal line, the instrument line and, unless you untick **Chords**, the chord symbols as a chord part with its bass
  beside it (the only place the harmony is written as notes), and drums on channel 10 when the style asks for them.
- The instruments are General MIDI program numbers, so your DAW plays them with its own sounds, and the tempo and
  meter are in the file.
- A plan that changes its meter part way is written in the meter it starts in — only that one is recorded — while the
  notes keep their own lengths.

Clicking a note in the staves puts the cursor on the ABC that wrote it.

**Out of range.** A score with a note above what these instruments can play, or below it, is played shifted by whole
octaves until it fits, and the line beside the player says how far; the staves, the MIDI file and the score itself are
unchanged. The instruments are not all the same size — a bass stops well below a piano — which is why the line is there
when a score is shifted. A score with no notes in it yet has nothing to play and says so.

**The sounds.** The player needs its note samples, which are not part of the app: each instrument is about 7 MB,
fetched from its upstream home the first time a preview plays with it and kept in the library, so it works offline
afterwards. **Play** fetches whatever the current score needs and then starts, and **Get the sounds** fetches the same
without playing, for anyone who would rather have it ready first.

### The Piano Roll {#the-piano-roll}

Press **Piano roll**, at the top of the editor, to see and shape the melody on a grid of pitch and time instead of editing ABC letters. **Done** closes it.

The score is shown in layers: **Vocal** (the tune that is sung, sky blue), **Ins** (the instrument, amber), **Harmony** (green) and **Chords** (faint, behind the tune). **Layer**, at the top left, chooses what you work on. In **All** you can select and edit everything, and a new note joins the layer of the note you last clicked. In any other, only that layer can be selected, new notes go into it and the rest is faded. The eye beside a layer hides it, and the speaker mutes it. Choosing a layer never changes a note: **Move to…** puts the selected notes into another one.

The **Vocal** lane is one sung line: a render sings its melody, so notes stacked there (a harmony written over the tune) are not sung, and the roll says so beside the key and tempo. A stacked note takes no word of its own, and the words after it stay in place. For a harmony, write it in the **Harmony** lane, or ask for one in the style (for example "vocal harmonies" or "backing vocals").

The **Harmony** lane (green) holds harmony you write yourself, on just the words you choose: up to three notes stacked on the tune. It is kept in the score but never sent to YuE2: once the take is rendered, the take's own voice sings it, a copy of the lead retuned to each written note (see [Vocal harmony](#vocal-harmony)). A written note sounds only while the lead sings, in the lead's rhythm and words. **Move to Harmony**, beside the warning about stacked notes, keeps the tune in the Vocal lane and moves the notes stacked on it into the Harmony lane.

#### Editing notes {#editing-notes}

- **Add a note:** Click an empty place on the grid. The note sounds as you place it, and is as long as the last note you made longer or shorter, or one step of **Snap**.
- **Select notes:** Click a note, or hold <kbd>Shift</kbd> or <kbd>Ctrl</kbd>/<kbd>Cmd</kbd> and click several. Drag a box over empty grid space to select a passage. <kbd>Ctrl</kbd>+<kbd>A</kbd> (<kbd>Cmd</kbd>+<kbd>A</kbd> on macOS) or **Select All** selects everything in the layer you are working on, or the whole score in **All**. <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>A</kbd>, <kbd>Alt</kbd>+<kbd>A</kbd> or **From Cursor ▶** selects from the playhead to the end.
- **Move notes:** Drag a selected note sideways to change when it sounds, or up and down to change its pitch. Everything selected moves with it, words included. <kbd>Shift</kbd>+<kbd>↑</kbd>/<kbd>↓</kbd> moves the selected notes a semitone, and <kbd>Ctrl</kbd>+<kbd>↑</kbd>/<kbd>↓</kbd> (<kbd>Cmd</kbd> on macOS) an octave.
- **Resize and duration:** Drag the right-hand edge of a note. With several selected, all of them get longer or shorter by the same amount. **Snap** (1/32, 1/16, 1/8 or 1/4 note) is the step that notes move and stretch by.
- **Delete notes:** Right-click or double-click a note. To delete several, select them and press <kbd>Delete</kbd> or <kbd>Backspace</kbd>. When you delete the end of a song in **All**, the chords and section names over the bars left empty go too.
- **Copy, cut, paste and repeat:** Select some notes, which turn white, and press <kbd>Ctrl</kbd>+<kbd>C</kbd> (<kbd>Cmd</kbd>+<kbd>C</kbd>) or **Copy**. <kbd>Ctrl</kbd>+<kbd>X</kbd> cuts them instead. <kbd>Ctrl</kbd>+<kbd>V</kbd> or **Paste** puts them in from the bar the playhead is in, over what was there, and <kbd>Ctrl</kbd>+<kbd>D</kbd> repeats them straight after themselves. Their words go with them, and in **All** their chords too. A whole section keeps its name where you paste it. Pasted at the end of the song, its words are added to the end of the lyrics as well.
- **Undo and redo:** Every note edit, move, resize, addition, and deletion is recorded in the history stack. Press <kbd>Ctrl</kbd>+<kbd>Z</kbd> (<kbd>Cmd</kbd>+<kbd>Z</kbd>) to undo, and <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd> or <kbd>Ctrl</kbd>+<kbd>Y</kbd> to redo.
- **Audition keys:** Click any key on the left-hand piano keyboard to hear its pitch.
- **Maximize:** Click **Maximize** in the top toolbar to expand the piano roll to the full width of your browser window.

#### Timeline, sections, and chords {#timeline-sections-and-chords}

Along the top are the bar numbers with the sections, and under them the chords. Click or drag in either row to move the playhead.
- **Name a section:** Right-click or double-click in the row of bar numbers, type its name (`intro`, `verse`, `chorus` and so on) and press <kbd>Enter</kbd>.
- **Add or change a chord:** Right-click or double-click in the row of chords and type its name, for example `Am7` or `G/B`. <kbd>Enter</kbd> keeps it, <kbd>Tab</kbd> goes on to the next chord and <kbd>Escape</kbd> leaves it as it was.
- **Move a chord:** Choose **Chords** as the layer. Each chord is then selected, dragged, copied and deleted whole.
- **Harmonize empty bars (Fill Gaps):** Click **Fill Gaps** in the toolbar to populate empty bars in the instrumental accompaniment track with musical notes generated from the chord progression.
- **Remove empty bars (Compact Gaps):** Click **Compact Gaps** to remove silent empty bars across both voices, shifting subsequent notes and chords left to eliminate unwanted gaps in the arrangement.

#### Playing a tune in {#playing-a-tune-in}

- **A piano on the computer keyboard:** Press **Keyboard**. The middle row of letters plays the white keys, the row above it the black ones, and <kbd>Z</kbd> and <kbd>X</kbd> go down and up an octave. The letters are shown on the piano at the left. Press **Keyboard** again to get the shortcuts back.
- **A MIDI keyboard:** Plug it in, press **MIDI** and allow it if the browser asks. It then plays and records as the letters do, with its sustain pedal, and is found again next time. The button is there in Chrome, Edge and Firefox, on the PC Yeufonic runs on.
- **Record:** Press the record button beside **Play**. After a bar of clicks, what you play is written from the playhead on, to the nearest step of **Snap**. The button names the layer it goes into: **● Record Vocal** is for the tune that is sung, **● Record Ins** for an instrument. It takes the place of what that layer had there, and one Undo takes it back.
- **What the take makes of it:** The singer keeps to a tune in **Vocal**. What is in **Ins** is a guide: YuE2 chooses the instrument and plays it in its own way, and a simple line comes through more clearly than many notes at once. **Harmony** is sung by the take's own voice, so it is heard only while the singer sings.

#### Starting from your own tune {#starting-from-your-own-tune}

Open the piano roll in a new song or instrumental that has no score yet, and draw or record a tune. Press **Done**, then **Render this score**: the take keeps your tune, and a song sings your words to it. In a song, leave a bar or two before the singing, as YuE2 often hums or drops the first words of a song that sings on its first beat.

#### Letting YuE2 write the rest {#letting-yue2-write-the-rest}

**Continue** keeps everything before the bar the playhead is in, note for note, and has YuE2 write the rest of the score, to the end of your lyrics or of an instrumental's structure. Click along the top to choose the bar. Press it again for another version, or Undo to take it back. You hear the result once you render the score.

- **To finish a tune you started:** write all the lyrics first, with their section tags, so that it knows what is still to come.
- **To make a finished song longer:** add the new sections to its lyrics, delete the instrumental ending if it has one, and press **Continue**.
- **Listen to the new part:** its words do not always come out clearly. If they do not, try another version.

#### Lyrics and karaoke tracking {#lyrics-and-karaoke-tracking}

At the bottom of the piano roll, a dedicated lyrics track aligns each syllable with the vocal melody:
- **Unified Match Lyrics control:** The split **Match Lyrics** button automatically picks the best matching source for the current score: **Match to Recording** for a cover whose recording has heard words, **Match to Take** for a rendered take from a prompt, or **Match to Melody** when no audio timing is available. Click the **▾** arrow beside the button to pick **Match to Recording**, **Match to Take**, or **Match to Melody** manually at any time.
- **Toggle and restore:** Once applied, the button highlights and changes to **Matched to Recording**, **Matched to Take**, or **Matched to Melody**. Clicking the highlighted button again (or choosing **Restore original** from the **▾** menu) reverts the lyrics to how they were before matching.
- **Match to Recording:** Puts each word on the note the recording sings it on, using the recording's heard word times and beat grid (including mid-song time-signature changes, empty intro bars, and long instrumental interludes). Words the hearing missed are placed cleanly between surrounding anchors, while words the recording does not sing are left off instead of shifting everything after them. A cover whose words were heard before this feature was added listens to the recording's vocal once first.
- **Match to Take:** Puts each word on the note the rendered take actually sings it on, using the take's own beats and piecewise beat anchors across long interludes. The first time, the take's vocal is separated and heard, which can take a few minutes (the work pill shows progress); after that it is quick. Notes sung to ad-libs or skipped/improvised stretches are left blank rather than scattered with stray words. It needs a take with audio in a language Whisper hears.
- **Match to Melody:** Phrase-aware melodic alignment that distributes lyrics across the vocal notes without using audio timing, respecting musical breath pauses and rests so lines stay in their intended phrases and multi-syllable words split cleanly across notes.
- **Parenthesized backing vocals and echoes:** Phrases in parentheses that are sung on transcribed vocal notes appear in parentheses on the piano roll so you can see and edit them; spoken parenthesized lines over rests are left off.
- **Editing syllables:** Click a word in the strip (or select a sung note and press <kbd>L</kbd>) and type. <kbd>Tab</kbd> goes on to the next note. Several words, or syllables with hyphens (`Hel- lo world`), fill the notes after it too.
- **Hover highlighting:** Hovering over a lyric tag highlights the corresponding note on the piano roll grid, and hovering a vocal note highlights its lyric tag below.
- **Karaoke dancing ball:** During playback, an animated dancing ball arcs across each note as it is sung, and the active syllable and grid note illuminate in real time.
- **Words as they are sung:** While you play **With the take**, the strip shows each word when it is heard in the take, with the one being sung lit. The first time, the take is listened to, as for **Match to Take**. Stop, and the notes' own words are back.

#### Playback and harmony accompaniment {#playback-and-harmony-accompaniment}

Press <kbd>Space</kbd> or click **▶ Play** to start playback from the playhead cursor. The playhead line sweeps across the grid, updating the current bar, beat, and elapsed time counter.

- **Audible click track (metronome):** Playback includes an audible click track by default, with an accented woodblock click on beat 1 of each bar and softer clicks on inner beats. Press <kbd>C</kbd> or <kbd>M</kbd> (or click **Click** in the transport bar) to toggle the metronome on or off at any moment.
- **Harmonic chord accompaniment:** Playback synthesizes warm polyphonic chord accompaniment pads directly from the score's chord progression. Even when the vocal or instrumental tracks rest, the harmonic space remains musical and warm rather than dropping out into dead silence. Press <kbd>H</kbd> (or click **Chords** in the transport bar) to toggle chord accompaniment on or off.
- **Stepping measures:** Press <kbd>Left Arrow</kbd> and <kbd>Right Arrow</kbd> to step backward and forward bar by bar, or press <kbd>Home</kbd> to jump straight back to the beginning.
- **Play with:** the drop-down beside **Chords** plays audio along with the roll from the cursor. **With the take** plays the take itself; **With the recording** plays the recording a cover or instrumental was made from, following its own beats (including empty intros, meter changes, and interludes) so a played tempo stays in step. Useful for checking timing or learning a song you do not know.
- **Split L/R:** beside the **Play with** drop-down, toggles split stereo playback whenever playing **With the take** or **With the recording**. When enabled, the piano roll's MIDI notes, click track, and chords are panned to the left channel and the take or recording audio is panned to the right channel, making it easy to hear how the notation and lyrics line up against the singing. It can be toggled live during playback and stays centered in **Roll only** mode.
- **Roll sound:** the menu at the top chooses the instrument the piano roll plays with. The first time you use one, its sounds are fetched (under 10 MB) and kept.

#### Keyboard shortcuts {#keyboard-shortcuts}

| Key | Action |
|---|---|
| <kbd>Space</kbd> | Play / Pause playback |
| <kbd>Left Arrow</kbd> | Step back one bar |
| <kbd>Right Arrow</kbd> | Step forward one bar |
| <kbd>Home</kbd> | Return playhead to start (bar 1) |
| <kbd>C</kbd> or <kbd>M</kbd> | Toggle audible click track (metronome) on / off |
| <kbd>H</kbd> | Toggle chord harmony accompaniment on / off |
| <kbd>Delete</kbd> / <kbd>Backspace</kbd> | Delete selected note(s) |
| Right-click | Delete the note under the pointer |
| <kbd>Shift</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | Move the selected notes up or down a semitone |
| <kbd>Ctrl</kbd>+<kbd>↑</kbd> / <kbd>↓</kbd> | Move the selected notes up or down an octave |
| <kbd>Ctrl</kbd>+<kbd>C</kbd> / <kbd>Ctrl</kbd>+<kbd>X</kbd> / <kbd>Ctrl</kbd>+<kbd>V</kbd> | Copy, cut or paste the selected notes |
| <kbd>Ctrl</kbd>+<kbd>D</kbd> | Repeat the selected notes straight after themselves |
| <kbd>Ctrl</kbd>+<kbd>Z</kbd> / <kbd>Cmd</kbd>+<kbd>Z</kbd> | Undo last edit |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd> / <kbd>Ctrl</kbd>+<kbd>Y</kbd> | Redo edit |
| <kbd>Ctrl</kbd>+<kbd>A</kbd> / <kbd>Cmd</kbd>+<kbd>A</kbd> | Select everything in the layer |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>A</kbd> / <kbd>Alt</kbd>+<kbd>A</kbd> | Select everything in the layer from the playhead on |
| <kbd>+</kbd> or <kbd>=</kbd> | Zoom in timeline horizontal scale |
| <kbd>-</kbd> or <kbd>_</kbd> | Zoom out timeline horizontal scale |
| <kbd>0</kbd> | Scroll to notes (Fit view) |
| <kbd>L</kbd> | Edit lyric for selected vocal note |
| <kbd>Escape</kbd> | Clear note selection, or close score window |

### Harmony {#harmony}

YuE2 left alone tends to write one four-chord loop and stay there. The **Harmony** slider pushes it
away from chords it has just used, without breaking the song's structure.

| Step | What you get |
|---|---|
| Familiar | YuE2's own chords. Often one loop for the whole song |
| Varied | Avoids repeating the same chords. Stays in the key |
| Colorful | Verse and chorus get different progressions, with richer chords. A section may not open the way the one before it did |
| Adventurous | Keeps the harmony moving, and borrows chords from outside the key |
| Outside | Adventurous, and reaches further outside the key |

**Write a new plan** uses the slider's current position, so you can reroll the same words with more
adventurous chords and compare.

This was measured rather than guessed — one set of lyrics, two styles, three seeds each:

| | Familiar | Varied | Colorful | Adventurous | Outside |
|---|---|---|---|---|---|
| Different chords in a song | 4.7 | 6.3 | 8.7 | 9.0 | 10.3 |
| Bars using a chord from outside the key | 0% | 0% | 0% | 13% | 24% |
| Four-bar patterns that are not repeats | 29% | 38% | 50% | 63% | 64% |

Every plan at every step kept its sections and valid chords. Asking for adventurous harmony in the
style text instead — "jazz harmony", "borrowed chords" — had no measurable effect at all.

### Plan variety {#plan-variety}

Under *Advanced*, **Plan variety** sets how freely the planner writes. Where Harmony acts on the
chords, this acts on everything: melody, structure and length.

- **Calm:** the steadiest. Few chords, and a melody that stays close to home.
- **Normal:** the default.
- **Lively:** a few more chords and turns.
- **Bold:** richer harmony, about three times normal's chord vocabulary, while the tune stays
  recognizably the same kind of tune.
- **Quirky:** restless. Chords keep changing, and the melody leaps between registers from one
  section to the next. For odd, off-the-wall songs.
- **Wild:** the most restless of all, and it may change key partway through.

### A song with no score {#a-song-with-no-score}

**No score**, the third choice under **Mode**, sings the words with no plan at all: YuE2 writes the tune and
the chords as it sings, as the original YuE did, and the song is rendered at once with **Sing with no score**.
It often sounds quite different from a planned song.

What steers a plan has nothing to act on, so **Harmony**, **Plan variety**, **Keep this tune** and **Follow
this structure exactly** are grayed out while it is chosen, and there is no score to read or edit. YuE2 decides
the length, up to the length cap. Key lock and Tempo lock reach it only as words in the style. Sing again,
Variations, Try more and new words all work, each sung with no score again. **Write a new plan** gives the take a
score, and Mode goes back to *full*. It is for songs from a prompt only: a cover is its recording's score, and an
instrumental needs one to keep its voice out. Both engines can do it.

---

## Rendering {#rendering}

### Interpretation {#interpretation}

The score fixes the notes. The **interpretation** sets how they are performed.

| Interpretation | What you hear |
|---|---|
| Standard | YuE2's usual reading |
| Tight | more controlled and polished |
| Loose | rougher and more spontaneous |
| Settled | free to repeat a figure and sit in a groove |
| Restless | keeps the parts moving, avoids repeating itself |
| Wide | reaches for less obvious sounds |

### Variations {#variations}

The sparkle button on a card renders **the same score and the same seed** in the other
interpretations. Because only the interpretation changes, what you hear between them is the
interpretation — not a different roll of the dice. Each is a take of its own, titled
*Night drive · Loose* and kept inside the take it was made from (see **Takes inside a take**,
under The library). The window has its own length cap, which starts at the editor's and applies
only to these takes. When the take has music-stage values set under Advanced+ → Sampling, a tick keeps them on every variation, over each interpretation's own; left off, each is heard as its interpretation alone.

### Try more {#try-more}

The dice button on a card renders **the same score and words again as several new takes**, to
listen to together. Variations changes only the interpretation and keeps the seed; this changes the
roll:

- **New seeds:** a fresh seed for each, everything else kept.
- **Planner strengths:** for a take with a style LoRA that has a planner half, the same seed at
  other Planner strengths (its own is left out). Planner changes the performance itself, not only
  the voice, so it works like another seed.

The new takes are titled *Night drive · try 1* or *Night drive · planner 0.60* and are kept inside
the take they were made from, whose panel opens to show them as they finish. To hear them against
each other, press **Select all** while the panel is open and then **Compare**. The window has its
own length cap, which starts at the take's own.

### Seed, and reproducing a take {#seed-and-reproducing-a-take}

Every take records its seed and every setting that shaped it. The card names them, clicking a card
shows them in the take panel, and opening it in the editor loads all of it back. **Again** opens the
editor with exactly that, seed included, so a take you liked can be reproduced, and a take you nearly
liked can be nudged one setting at a time.

In the editor's menus, hovering an interpretation shows what it does.

Tick **keep this seed** to keep the same seed across renders; leave it off and each render rolls a
new one. Once you have ticked or cleared it, it stays that way for every take you open or start.

A render uses what the editor shows: its style, style LoRA and strengths, length cap, mode,
interpretation and seed, even when rendering a take's own score again.

### Same tune, new words {#same-tune-new-words}

The planner reads all the lyrics before it writes a note, so the same seed gives the same plan only
for the same words. Change one line and the next plan is a new tune: another melody, often another
key and tempo, and the voice moves with them.

To keep a tune you like:

1. Open the take and change its words. **Keep this tune** appears under the lyrics, ticked, and the main button
   becomes **Sing with new words**.
2. Change anything else you want first: the style, the LoRA and its strengths, the length cap, the interpretation.
   Keep the seed ticked to keep the voice as close as it can be.
3. Press **Sing with new words**. The take's score is sung with the new words, as a new take beside the original,
   which stays as it is.

Untick **Keep this tune** to write a new plan, and a new tune, for the words instead.

New words that keep the old lines' syllable counts fit the melody best. When they do not fit, **Keep this tune**
clears itself with a line saying why, and a new plan is written for the words. Tick it again to sing the tune anyway.
The words do not fit when there are:

- **More sections, or far more syllables than the tune has notes:** long lines on a tune made for short ones come out
  repeated or dropped.
- **Far fewer syllables:** short lines on a tune made for long ones leave spare notes, which the singer fills with
  words of its own.

### Vocal harmony {#vocal-harmony}

YuE2 sings one line. **Vocal harmony**, on the editor's Score page of a song or cover, adds harmony voices to
the sections you choose, sung by the take's own voice:

1. Pick voices for a section: **Third above**, **Third below**, **Sixth below**, **Fifth above**, **Octave below** or
   **Double**: the same line sung again as a double-tracked vocal, the lead itself a little late, drifting in time and
   pitch as a tape copy does, so it is heard as a second voice rather than blending into the lead. Up to three for each
   section, or from one to six with **Harmony voices per section** in Settings, under Audio, Takes & Stems; a third
   above and a sixth below on the choruses is a good start.
2. Each voice you picked gets a **Level** against the lead and a **Pan**, where it sits from left to right. They hold
   in every section the voice sings in; double-click a slider to put it back. Let go of one while an audition plays
   and it carries on with the new mix.
3. **Lead vocal**, above the voices, is the take's own vocal in the new take. Its **Level** turns it down (to −6 dB)
   or up (to +3 dB), its harmonies with it, for a take whose vocal sits too far forward; its **Pan** moves it from the
   middle.
4. A section with **Double** has a **Spread**: how far apart the lead and the double are there. At 0% the double sits
   with the lead; as it rises the lead moves left and the double right, to hard left and hard right at 100%, as on many
   records of the sixties. They spread from wherever the lead's **Pan** puts it, so the double has no Pan of its own.
5. On a take with its audio, **Audition** plays a section with its harmony as the new take will have it (the first
   waits while the vocal is separated), or without harmony when no voices are picked so you can compare against the
   original (toggling voices on or off while auditioning switches live at the same position). **Create take with new
   harmonies** makes the new take, a take of its own in
   the same space, and this one stays as it is. **Render this score**, **Sing with new words**, and **Write a new plan**
   also carry the chosen section harmonies over to the new take (word-level picks are reset for the new timing; use
   **Clear all** to leave them off). As with **Render this score**, the editor closes and the new take is
   chosen in the library while it is made; edit it to change its harmonies again. A section with a harmony is marked;
   its **Clear** takes the harmony off, and **Clear all** takes it off every section.

**Choosing the words.** On a take with its audio, a voice can sing just some of a section's words:

1. Press a section's **Words** button (either before picking voices, to pre-select which words any applied harmonies
   will sing, or after choosing voices to adjust each voice separately). The first time, the take is listened to (after
   its vocal is separated) to find where each word is sung, and the box says so while it waits.
2. The section's lyrics appear in their lines, with a row for each of its voices in that voice's color. A lit word is
   one the voice sings.
3. Press a word to turn it on or off for that voice, or drag along a row to do the same to every word you pass.
   **All** and **None** set the whole row.
4. **Audition** plays the section with the words you chose, and **Create take with new harmonies** makes the take
   with them.

Until you change a row, its voice sings the whole section, and a row with no word lit leaves the voice silent there.
So one voice can carry a whole chorus while another joins only on the ends of its lines. The words follow the singing
rather than the score, and are always written as your lyrics have them; change the lyrics and they are matched again.
A section where nothing is sung says *Nothing sung here* in place of the voices, and one with no words has no
**Words** button.

**A take still to be rendered** gets its harmony as it is rendered, in the same take: a new song or cover, or a take
with its plan written. Choose the voices before you press the main button. With a score in the editor (a cover's, or a
written plan) you choose by section of the score; with the plan still to be written, by section of the words, from
their headings ([verse], [chorus] and so on), and a harmony on *Chorus 2* goes on the second chorus the plan writes.
If the plan has no such section, or the harmony could not be added, the take's card says so. With no score, the
harmony is on the whole song.

**Notes written in the piano roll.** A section whose [Harmony lane](#the-piano-roll) has notes shows *Notes written in the piano roll* instead of the voices: the written notes are sung there in their place, at the level and pan of **Written notes**. On a take with its audio, write them in the roll, **Audition** a section, and **Create take with new harmonies** makes the new take, which keeps them in its score; if the score has other changes too, they are sung once it is rendered. A take still to be rendered sings them as it is rendered, with no voices to choose.

**Who sings it.** On a take sung in a recorded voice, ticking **Sing the harmony in YuE2's own voice** has YuE2 sing
the harmony, from its render before the recorded voice, for a different singer behind the lead. There is nothing else
to choose about the harmony's voice: it follows from its pitch.

The harmony starts from the take's vocal: on a take sung in a recorded voice, the vocal the voice sang, as it is in
the mix; on any other, the vocal separated from the song. A copy is retuned note by note to the harmony, with the
intervals in the song's key. Only the sung phrases of the chosen sections get a harmony, set a little apart from the
lead so it sounds like a second singer with the same voice. A harmony follows the lead's rhythm and words: it cannot
sing a different line. On a take that ended well short of its score, the later sections can be out of step with the
audio. A harmony take opens with the choices it was made with, and another harmony made from it starts again from the
take without one. Where the sung line cannot be followed (a stacked part, or a rough take), the harmony is left out
there rather than retuned to a wrong note, and the take's card says where. With a recorded voice, a harmony is only as
clean as that voice's singing: a voice trained on clear recordings gives a clean harmony, and any roughness in it is
carried into the harmony, where a lower level hides most of it.

**Harmony stems.** On a take with a harmony made here, the **Extract stems** window has **harmonies**, ticked: each
harmony voice becomes a stem of its own (*harmony-third-above* and so on, and *harmony-lane-1* for a line of the
Harmony lane), the whole length of the song and silent where it does not sing, with its level and pan, and dry: no
reverb, for your own effects. The vocal stem is then the lead alone, separated from the take before its harmony, so
the stems together make the take, ready for a DAW: in the zip and in the DAW download.

### Production polish {#production-polish}

**Production polish** applies Mothersuperior's Realaudio decoder LoRA. Stock YuE2 often sounds boxy
in the mid-range; this separates instruments and vocals more cleanly. On by default.

### Length {#length}

The length cap is a firm limit, not a target. YuE2 decides when a song ends, and usually ends by
itself; the cap stops one that will not. It starts at 360 seconds, or at what **Length cap for a new
take** in Settings says. It then makes room for the music, so a long song is not cut short:

- A **song or instrumental from a prompt** has its cap raised when its plan is written, if the plan
  is longer: to the plan's length with about ten seconds to spare. It is never brought down.
- With a **recording** chosen, for a cover or an instrumental, the cap follows the recording's score,
  rounded up the same way.
- A **score you write, paste or edit yourself** is measured the same way when it is rendered, and the cap rises to fit it.

A cap you type yourself stays as you set it, and the Score page then says when a plan is longer than it.

When a song does not end as it should:

- **A plan much longer than its cap** (more than a third over, and over eight minutes) is not taken for a song at all,
  and is written again.
- **A render that plays on past its score** until the cap is faded out over its last few seconds rather than cut off,
  and its card says it ran to the cap.
- **A render that ends before the last section of its score begins** (rarer still) is rendered once more with a new
  seed before it is called finished. If that one stops short too, the card says it stopped before the last section:
  **Render** again for another try.

---

## Covering a recording {#covering-a-recording}

1. Drop in an audio file, up to 2 GB. It is stored once and hashed, so the same file is never
   held twice. A video file (MP4, MOV, MKV, WebM and the like) works too: only its sound is kept, as a FLAC.
2. Press **Transcribe**. SheetSage2 writes the melody and the chords into the score box. This is
   cached per recording, so covering the same song again skips it.
3. Fix anything it misheard.
4. Add lyrics, choose a style, press **Create cover**.

To cover one you already have, open the recording list and type part of its name: the search finds recordings and corpus songs alike, and Enter picks the first.

**Tempo**, under the recording, is how fast the cover plays. It starts at the recording's own tempo, and one you type is
for the next cover only: **Back to … BPM** returns to the recording's. When the score lasts much longer or shorter than the
recording, its tempo was probably misread, and **Use … BPM** corrects it for good.

A cover follows the original's melody and chords while the style decides everything else, which is
what makes it a cover rather than a copy.

### Recording a tune of your own {#recording-a-tune-of-your-own}

> [!NOTE]
> How well a tune is heard depends on the recording, and a plan made around it can still fail or
> wander: write a new plan, or record the tune again.

In **Cover** mode, **Record melody** opens the recorder. Choose what you are recording under **Input**:

- **Voice:** sing or hum into a microphone. **Autotune** can snap the take to a key and scale; the
  button on a take switches between the tuned and raw versions so you can hear what it did.
- **Instrument:** play the tune on an instrument, a guitar into an audio interface for example.
  Play it **one note at a time**: the line you play becomes the tune that is sung, and strummed
  chords give no tune to sing. Choose the interface under **Device**, and under **Channel** the side
  your instrument is plugged into (an interface's input 1 is usually **Left**). Raise **Input Gain**
  for a quiet instrument, keeping the meter out of CLIP. Autotune is not offered: an instrument is
  already in tune. Yeufonic remembers these choices in this browser.

The metronome, count-in and headphone monitoring work the same for both. **Use as Cover** keeps the
take as a recording, marked **MIC** or **INST** in the list. Transcribe it as any recording; a
recorded tune is transcribed as melody only, since chords guessed from a lone tune would be held in
every chorus of a song made from it (a recording transcribed before this keeps its chords until it is
transcribed again). Ten to thirty seconds of tune is plenty.
**Extract lyrics** is not offered for an instrument take, since it has no words to hear: use
**Write lyrics**.

**Hearing yourself late?** The browser adds a short delay between what you sing or play and what
you hear in your headphones. If your audio interface has direct (zero-latency) monitoring, use it
and turn the recorder's **Monitor** off, so you hear yourself straight from the interface, and only
once. Use wired headphones: Bluetooth adds a delay of its own.

#### Expand to full song {#expand-to-full-song}

A recorded tune is often only a few bars long. **Expand to full song** has YuE2 plan a whole song
with your tune in it: the plan is in your tune's key, meter and tempo, every chorus (or every verse,
if you choose) holds your tune, and the rest of the song is written around it. Then it is rendered
as a cover of your recording.

- **Take the tune from:** a short recording is used whole. From a longer one, the tune is its own chorus (or verse), if the
  score marks its sections. You can choose another section, or the whole recording.
- **Sung by:** a man or a woman. Your tune is moved by whole octaves to where that voice sings,
  since the octave the melody is written in decides who sings it. If the style names no singer,
  the voice is added to it.
- **Chords:** a tune on its own often comes back from the transcriber with no chords. Yeufonic then
  gives it chords from its own notes, so the planner has a harmony to follow. Chords you write into
  the recording's score are kept.
- **Your tune** is always the recording's score, even when the editor is showing a take made from
  it.
- **Song structure:** used when the lyrics box is empty. With words in the box, their sections are
  the structure, and they need a **[Chorus]** (or **[Verse]**) for your tune to be.
  The window says about how long the song would last.
- **Words:** a hum can be planned without words. A tune played on an instrument needs words to
  sing, so write them first: **Write lyrics** drafts them for you.
  If the lyrics box has only your tune's words, you still choose the structure, and **Write the rest** drafts words for the
  other sections, for you to read and change.
- **Style and settings:** the style starts as the editor's, and one you choose here is for this song only. Everything else is
  as the Cover page is set, such as a Style LoRA, a recorded voice or Advanced+.

### MIDI files and covers {#midi-files-and-covers}

> [!NOTE]
> Using MIDI files is designed for generating different, often off-the-wall takes of original tunes.

In addition to recorded audio files, you can drop or upload Standard MIDI files (`.mid`, `.midi`) directly into **Cover** mode.

When a MIDI file is uploaded:
- **Automatic score transcription:** Yeufonic analyzes tracks and channels to identify the lead vocal melody, accompaniment, and harmonic chord progression, transcribing them into ABC notation and loading them directly into the Piano Roll. Synth leads or vocal melodies sequenced in lower registers are automatically transposed to a natural singing octave.
- **Embedded lyrics:** Any lyric or text events embedded within the MIDI sequence are extracted and aligned to the melody syllables.
- **Where the bars fall:** a MIDI file has no bar lines of its own, and some start with the first word on the beat *before* the downbeat. Yeufonic reads the drums and bass to find the real bar line and, when the file starts with such a lead-in, puts the first words in a short bar of their own so the chords and bar markers land where the song's do. A file with no clear drum and bass pattern is left as it is.
- **Pasted lyrics:** words you paste are fitted to the whole melody at once, a syllable to a note, with the notes left over held on the syllable before. Lines end where the melody rests and begin where a phrase begins, so a section that is longer or shorter than the lyrics' headings no longer pulls the rest out of step. If the words are longer than the melody can carry, the last lines are left out.
- **Full audio audition with SoundFonts:** The audition player synthesizes the MIDI arrangement into high-fidelity audio using **FluidSynth** and General MIDI SoundFonts (`.sf2`). The output is peak-normalized so that quiet multi-track MIDI recordings audition with full presence and clarity without distortion.
- **Select SoundFonts:** In **Settings**, you can choose your preferred active `.sf2` SoundFont bank (such as *Arachno SoundFont 1.0* or *JNS-GM 2.0*). Additional `.sf2` files placed in `data/models/soundfonts/sf2/` are picked up automatically.
- **Piano Roll refinement:** Open the **Piano Roll** to inspect or modify notes, choose which track acts as the lead vocal melody, harmonize accompaniment gaps with **Fill Gaps**, or align newly pasted lyrics with **Match Lyrics**.

### Covering a song from a corpus {#covering-a-song-from-a-corpus}

A corpus's analysis has already done what a cover needs: the score, the words heard in the song, and
its separated vocal. So below your recordings, the list offers **From your corpora**, folded by
corpus, with each song's key and tempo, and a filter for a big one. Pick a song and it becomes one
of your recordings at once, with its score and its words, and nothing runs again. The words are laid
under the score's sections, as **Extract lyrics** lays them, unless you checked them in the corpus,
when they come as you left them. They go into the Lyrics box, replacing words that came from
another recording; words you typed or edited there are replaced only if you say so. The Style box takes the
style the song was learned with in the corpus, the same as its chip under a LoRA trained from it.

The file is linked rather than copied where the disk allows, so it takes no more space, and it stays
if the corpus is deleted. A few songs are marked *score: melody only* or *score: first 4 min*: their
full transcription failed during the analysis, which does for training. Press **Transcribe** for the
whole score with its chords.

**With a LoRA.** This is where corpus songs are most use: a song and a LoRA made from the same
work, or from different ones.
1. In **Cover** mode, open the recording list and pick the song under **From your corpora**. Its
   score sets the melody and chords, and its words are in the box.
2. Choose a **Style LoRA**. The corpus's own LoRA has its singer cover their own song, closest to
   the original. Another corpus's LoRA covers it in that other style and voice.
3. Set the strengths as for any cover: the recording already sets the melody, so keep **Sound**
   near **0.50**, and raise it for more of the LoRA's voice and sound.
4. The Style box already holds the song's own style, and choosing a LoRA puts its trigger word in
   front. That keeps the song's genre and mood; another chip, or the filter's tags, moves it
   somewhere else. The tempo and key come from the score, whatever the style says.
5. Press **Create cover**. **Variations** then renders it in the other interpretations, and
   **Sing again** gives another voice over the same score, as with any take.

### Covering one of your own takes {#covering-one-of-your-own-takes}

A take can be covered too: in its **Save** dialog, **Use as a recording** makes it a recording, as it plays, with its score and its words, and nothing runs again. It is listed under **From takes** in the recording picker, for a cover or an instrumental, ready at once. Sing it in another style, with a LoRA, a recorded voice or new words over the same tune. The take and the recording share one file, so it takes no extra space, and deleting one leaves the other. A take sung with no score has none to bring: press **Transcribe** first.

The reverse works as well: click **Add to library** on the Source recording bar to add any uploaded recording into the library as an **Original** take (filterable with the **Original** kind chip), or click **Master original** in a Cover take's Take Sheet or the Mastering Rack header to open that cover's original recording straight in the Mastering Rack. FLAC recordings are hardlinked with no extra disk space (other formats convert losslessly to FLAC), deleting the Original take leaves the source recording intact, and the Mastering Rack's **Vocal** bus automatically reuses any stems already separated on the source recording. Original takes carry over transcribed scores and lyrics so they work in the Mastering Rack, Refine, Stems, Jam, Playlists, Artwork Studio, and Save exports.

### Karaoke backing tracks (experimental) {#karaoke-backing-tracks-experimental}

You can create a karaoke backing track in two ways:

- **In Cover mode:** toggle the **Karaoke backing track** button to render an accompaniment track without a lead vocal using the instrumental adapter while keeping the full lyrics and vocal notes intact in the piano roll and visualizer. Choose how strongly the original vocal line guides the backing with **Karaoke melody guide**:
  - **Bass & chorus lift:** bass-anchored accompaniment with lifted chorus energy and no repetitive lead-melody hits.
  - **Steady bass:** steady bass accompaniment without lead-melody hits.
  - **Chords only:** chord-driven accompaniment with no vocal melody guide.
  - **Steady:** even, laid-back accompaniment throughout.
  - **Natural (melody):** moves the full vocal melody onto an instrument (existing instrumental riffs stay untouched).
- **From extracted stems:** separate any finished song or cover (see [Stems](#stems)), then click **Make karaoke take** on its finished stem row. This promotes the `instruments` stem into a standalone karaoke take while carrying over the original take's lyrics, ABC score, artwork, loudness normalization, beat map, cached lyric sync, and sample-aligned guide vocal.
- **Filtering:** karaoke takes appear under the **Karaoke** kind toggle in the library (separate from regular **Song** and **Cover** takes), both in the active space and across all spaces.
- **Waveform lyric sync (`Sync to audio`):** click **Sync to audio** in the Karaoke visualizer toolbar, on the Edit page Lyrics bar, or from the **Save as Karaoke video** dialog to force-align your lyrics directly to the vocal waveform (using Meta's multilingual **MMS-FA** model with **uroman**, supporting 1,130+ languages on GPU or CPU). For generative karaoke covers whose intro or bridge differs in length from the source recording, bar-level harmonic chroma alignment keeps both the synced lyrics and the **Guide vocal** locked to the music. While syncing runs, the top header pill shows **Syncing lyrics** with live progress and a **Stop** button; if the 1.2 GB model was skipped during install, Yeufonic asks before downloading it.
- **Sing-along display and guide vocal:** open the full-screen visualizer (`V`) and choose the **Karaoke** scene to preview synced lyrics against the backing track. When an original vocal exists (from a promoted stem set or a cover's source recording, including covers created via **Use as a recording**), a **Guide vocal** toggle appears in the top-right bar to play it quietly as a cue; hover over the button to open a vertical mixing-desk fader (defaults to 33%, double-click to reset).
- **Save as Karaoke video (MP4):** on any karaoke take, open **Save** and choose **Karaoke video** to export an MP4 with burned-in synced lyrics (using waveform-aligned timings when synced, with a one-click **Sync to audio** cue if not yet synced), optional song title and end countdown timer, 1080p or 720p resolution, and your choice of background (**Backdrop animation**, **Take artwork**, any **Visualizer** scene, or **None** for pure black). When the take's Mastering Rack is active, the exported video uses the mastered audio.

### Extracting the lyrics {#extracting-the-lyrics}

**Extract lyrics**, beside *Transcribe*, writes down what the recording sings: it separates the vocal, listens to it,
and lays the lines under the sections of the score. It is asked for rather than done with every transcription, because
it takes a couple of minutes where transcribing a score takes seconds.

- **Where it runs.** The vocal is separated, and its words heard, on the GPU when the engine has Demucs and Whisper and
  on the CPU otherwise (Settings, **Use the GPU for stems and lyrics**). The bar says which of the two stages it is on.
  Whisper on the GPU and on the CPU do not always write the same words for the same vocal, as neither is exact: a hard
  vocal, such as backing singers over a lead, can differ by a fifth of its words either way.
- **Doing it again.** The separated vocal is kept, so extracting the same recording again skips straight to the
  listening, which is most of the wait saved.
- **The words are kept with the recording.** Press **Extract lyrics** again and they go straight back in the box, and
  you're asked whether to extract them again, which is worth doing after changing the method in Settings. Choosing
  another recording takes its words in the same way, and a recording with none clears the last one's. Words you typed
  or edited stay unless you agree to replace them.
- **A recording made from a take** already has its exact words, so **Extract lyrics** puts those in the box. It then asks
  whether to listen to the recording instead, which can mishear them: press **Keep the exact words** to stay with them.
- **Online studio lyrics (LRCLIB) and style prompt.** When **Studio lyrics lookup (LRCLIB)** is enabled in Settings,
  Yeufonic checks the online LRCLIB database by artist, title, and duration, verifies the words against Whisper, and
  splices in any sung refrains that LRCLIB omitted when Whisper and the vocal score both confirm them. For the best
  lookup results, name the recording file `Artist - Song Title` (for example, `The Harbour Band - Glass Orchard.flac`)
  or keep its artist and title tags filled in. If a song is matched on LRCLIB and a style writer (local Gemma or an
  external LLM) is available, Yeufonic asks whether you would like to **Write style** automatically using the matched
  artist and track name to fill the cover's Style box.

Expect a good draft rather than a transcript. Measured against the real words of two songs, Whisper got **1.5% of
words wrong** on one and **25%** on the other, where lead and backing vocals sing over each other in the last chorus.
It listens to the whole vocal: it used to skip whatever its voice detector took for silence, which on sung vocals was
most of the song. Read the draft and fix what it misheard, especially where voices overlap.

**Letting an external LLM listen.** If an [external LLM](#external-llm) is your provider, Settings has a choice under
*Lyrics from a recording*. Set it to **External LLM** and the separated vocal is sent to the model to hear the words,
while Whisper still works out when each line is sung.

- It needs a model that accepts audio, such as Gemini. On the same two songs Gemini got **1.5% and 23%**, so the two
  are close; try both on a song Whisper struggles with.
- When the model's reply looks like lyrics, its words are used, even where they differ a good deal from Whisper's: a
  vocal buried in a mix is where Whisper struggles most, and the model does not.
- If the model refuses the audio, holds back (cutting lines short, or pointing you at a lyrics site, as a model may
  with a song it recognizes) or sends back almost nothing, you get Whisper's version instead.
- The message when it finishes names which one heard the words.
- The vocal leaves your machine for this; Whisper keeps it here.

**For a corpus song, both versions are kept.** When both exist, the song's Review panel shows **Words from** with each
version and its word count, the external model's in use by default. Pick the other and its words go in the box. The
first time a version is chosen its words are drafted, which marks their sections with the external model; after that
each version keeps its own words, edits and **checked** tick, so switching between them is instant and makes no call to
the model. Whisper's own lines have any word it repeated more than eight times in a row, such as a held "la" it wrote
hundreds of times, cut back to eight.

**Spoken lines come in brackets.** Whisper writes down speech as readily as singing, so a spoken introduction or talk in a music video can land in a cover's lyrics. A heard line with no sung note in the transcribed score near it is put in brackets, and bracketed words are not matched to notes. Check them: delete a line that was spoken, or take the brackets off one that was sung.

### Extracting the style {#extracting-the-style}

**Extract style**, beside **Extract lyrics**, listens to the recording and writes its style in the Style box: the kind of music, who sings, the instruments, the mood and the tempo. It works for a cover and for an instrumental made from a recording.

- It listens on your own PC. The first time, it fetches a small model (25 MB).
- It leaves out what it is not sure of, and it can be wrong, so read it and change what you like. **Write style** can turn it into a fuller description.
- It asks before it replaces a style you typed.
- To use the style for a new song, press **Song** at the top of the editor: it stays in the box.

---

## Instrumentals {#instrumentals}

The third mode writes a piece with no vocal. In place of lyrics it takes a **structure**:

| Structure | What YuE2 gets | Who decides |
|---|---|---|
| Let YuE2 decide | `[instrumental]` | YuE2 chooses the sections and their lengths |
| Sections | `[intro] [verse] [chorus] …` | you choose the sections, YuE2 their length |
| Timed sections | `[intro 0:00-0:15] …` | you choose both |

Add sections with the **+** chips, reorder them with the arrows, and give each a length when timed.
**Sent to YuE2** shows exactly what the model receives. The plan writes the sections you list, in that order and no others; YuE2 decides how long each one is, so timed lengths are a guide, and a very long structure can end early where the planner reaches the most it can write in one plan. The length cap is the firm limit.

### An instrumental from a recording {#an-instrumental-from-a-recording}

**From a recording** at the top of the editor takes one of your recordings, as a cover does. Its
transcription is the score, so there is no plan to write, and the render plays its melody and
chords with the instrumental LoRA.

The sections come from the score too: one per section of the score, in the names the LoRA knows (an *interlude*
becomes a bridge). A render pairs each section of the structure with one of the score, which is why the builder gives
way to them.

**Rearranging the song.** Each change rewrites the score (the Score window shows it):

- Drag a section to a new place, or move it with the arrows.
- Add a **copy** of a section after itself.
- Take a section out with the **✕**.
- **Reset**, beside the Structure heading, undoes the rearranging: it shows once a section has been moved, copied or taken out, and puts the sections back as the editor opened them. A rearrangement is not saved over the recording; it goes into the cover or instrumental made from it.
- In a cover, a section's words move, copy and go with it. A section with no sung notes, such as an intro, has none.

**Following along.** While the take plays in the editor, the section it is at is lit, and double-clicking a section
jumps to it. The times come from the score's bars and tempo, which the render follows closely for the first part of a
take and for one that renders in full. A render that ends well short of its score has played less music than the
score holds, so the list can drift out of step with the audio as the song goes on; a line under the list says so, and
by how much.

**The words and the length.** A cover shows the same list under its words, and its words are matched to the sections
in order, so change them to suit: the list says what they need after you add, remove or rearrange sections. The list
also shows the total against the length cap, and offers to raise the cap when a longer song would be cut short. Press
**Create instrumental** to render.

An instrumental you wrote from a structure has a score too, and once it is planned its sections are listed in the same way. The
structure builder is the brief for a plan not yet written, so it gives way to the list. Rearrange the sections and press
**Render this score**: the render's section tags follow the edited score. A take that already has audio is rendered as a
new take beside it, whatever you changed, so the original keeps its own. **Write a new plan** (under the score) still asks
for a different melody from the structure the take was written with.

**A song with vocals works too.** Its score has the sung melody in the vocal part, which would come
out sung, so the tune is given to an instrument: wherever no instrument is playing, the sung notes
move to one, and the vocal part keeps only its chords. The editor says so under the recording. It
is usually the better choice for a song: without its voice, the transcriber tends to miss the
difference between verse and chorus, and hears the whole song as one loop of chords. The LoRA
arranges it as an instrumental, so expect parts of its own, such as extra guitar.

Choose **No recording** in the list to go back to writing a plan.

### When an instrumental sings {#when-an-instrumental-sings}

Occasionally the model puts a voice into an instrumental. This is a model failure, not a setting
you got wrong. Before rendering, if the plan puts notes in the vocal voice, a dialog offers a new
plan, a new seed, or rendering anyway. A finished take is not checked for singing: listen to it.

### An instrumental from a song's score {#an-instrumental-from-a-song-s-score}

**Make an instrumental**, under a song's or cover's score on the editor's Score page (beside **Render this score**
for a song), makes the
same score as an instrumental, in a new take: the original is left as it was. The sung melody moves
to an instrument, only the score's section tags are sent to the model in place of the words, the
instrumental LoRA is used, and the style loses the tags that describe a voice ("soft male vocal").
It is the way to get "this tune, no vocals". Emptying the Vocal part of a song's score by hand is
not enough: a song's render still sings the words it is given.

---

## Jam {#jam}

Jam is for trying other takes of a song you already have, without stopping the music: change its sound, its mood,
its tempo or its singer, roll a short pass, listen, and roll again.

![Jam: the Seed and three passes in Roll History, the second the Base the next roll builds on](../guide-images/jam.webp)

**Opening it.** Press **Jam** on the take panel, or **J** with a take chosen or playing. That take is the **Seed**: it
sits at the top of **Roll History**. Opening or closing Jam never stops what is already playing; the main player bar stays
visible at the bottom of the screen for scrubbing, mastering, speed, A–B looping and the visualizer. Opening Jam on the
same take again brings back where you left off. **New Jam** goes back to the Seed's own sound and deletes the passes.

**The controls.**

- **Sound & Parts** are the words that describe the sound: genres, instruments, production and rhythm. Click a chip
  to add or remove it, or type your own in the search box. Drag the four bars on a Part to say how much it counts,
  from Subtle to Lead. **Choose a style…** takes the Parts from a style you saved in the editor or a
  built-in one. The **Style LoRA** picker is the editor's, with its Sound and Score strengths, and a LoRA trained
  from a corpus shows the songs it learned: click one for that song's sound. Neither changes the tempo: a pass keeps the Seed's. The instruments are in groups such as Synths, Strings and Brass: click one to open it.
- **Vibe** is the pad from Dark to Bright and Calm to Energetic. The further the dot is from the middle, the more
  it adds words for mood, dynamics and delivery to the style, the more it adds things to avoid, and the more firmly
  the model is held to them.
- **Tempo**, in beats per minute, from 40 to 240. A Jam starts at the Seed's tempo.
- **Vocals**: Instrumental, Female, Male, or one of your recorded voices, with up to three tone words plus a **Custom** vocal timbre dropdown (48 timbres, defaulting to **None** and remembered, placed at the start of the compiled style), and a **Lyrics** button right beside them. The Seed's own singer is sung in the Seed's octave. With the other voice, the sung tune moves by whole octaves if it lies outside that voice's range (the chords, the accompaniment and the words stay in place, and `[male]`/`[female]` cues in the lyrics stay in charge). Clicking **Lyrics** opens the full lyrics editor popup (with section tags, word count, and **Reset to Seed**) so you can manually tweak words for the next roll without leaving Jam or changing the Seed in your library. Small line or word edits that fit the existing cadence keep the melody on **Roll**, while wholesale rewrites can produce garbled vocals on a locked **Roll** and may need **Plan & Roll** (which writes a wider melodic variant of the Seed; or start a new take in the main editor instead). Each pass keeps its own lyrics: clicking or playing a card in Roll History restores that pass's lyrics, and **Full Song** uses the lyrics of the pass you promote. You can also click **Lyrics** on an instrumental Seed to type words, pick a voice, and roll a vocal pass. When a recorded voice is chosen, **Voice settings** right below *Tone:* opens all thirteen voice settings (including **Tail gate**, **Voicing**, and **Pitch floor**) for the Jam, with **Reset to defaults** on the same header row.
- **Feel** (collapsible) fine-tunes what the pad leaves loose. **Key** moves the melody and chords to another key; **Start at** has a short pass play from a section, such as the chorus, rather than the top; **Performance** and **Style grip** replace the pad's choice of how loosely the music is played and how firmly it follows the style; **Polish** defaults to *Polished (32 steps)* (with *Draft (24 steps)* optional for quicker sketches); **Chords** sets how adventurous a new plan's chords are, for Plan & Roll. **Same seed** (on by default) makes the next pass with its base's seed, so what you hear differs only by what you changed. **Reset to defaults** puts the whole card back. You can also drag the vertical dividers between Jam's three panels to widen or narrow them (double-click to reset).

Under the controls, **Compiled style** shows the style a roll will send, and what it avoids.

**Rolling.** **Roll** makes the next pass. It keeps the melody and chords of the pass it builds on and renders them
with your settings, so it is the same song with another sound. A pass is a short excerpt: how long is
**Length of a Jam pass** in Settings, under Audio, Takes & Stems. The pass playing keeps looping in the bottom player while the next one
is made, and switches over when the new one is ready. The count on **Roll** says how many things you have changed. It plays the tune you hear in the Seed: an edit to the Seed's score that you have not rendered is left out.

**Plan & Roll** writes a new plan from the Seed's words first: new chords, a new groove, a new structure. Use it when
the change is more than the sound, such as another genre or another feel. It takes longer than **Roll** and can
change the song a lot. The next **Roll** goes back to keeping the melody and chords.

**Building on a pass.** Click a card in Roll History, or play it, to make it the **Base**; a new pass becomes the base when it finishes. Its settings go back into the controls,
and the next roll builds on it. The card shows **Base**, and the foot of the window says which pass you
are building on. Each new pass names the pass it came from and shows what changed. **Sync** on the **Roll History** header decodes the Seed and every finished pass into memory so pressing **Play** on any card — using the player's **Previous / Next** buttons (**Shift+Left / Shift+Right**) — or pressing **0** (Seed) or **1–9** (matching **Pass #1–#9**) switches instantaneously at the exact same point in playback, just like **Compare**. You can also pair **Sync** with the player's **A–B** loop button to loop a single section (such as a verse or chorus) while switching back and forth between passes. **Space** plays or pauses, and the player's previous/next buttons (or **Shift+Left / Shift+Right**) step through passes in Roll History. Clicking a playing pass's pulsing title at the bottom left always brings you straight back to the Jam page where it was created. The star on a pass marks it as one you like, so it is easy to find among many; it is the Jam's own mark, not the library's star.

**Keeping one.** Passes are kept out of your spaces. **Full Song** on a pass renders the whole song with that pass's
settings, as a new take in the space the Jam was opened from; it asks first, with the new take's name ready to change. The **Fast Loop** and **Full Song**
switch at the top makes **Roll** render whole songs instead of passes. **Delete** removes a pass for good. Passes stay until you delete them, even after
the Jam is closed: Settings → Storage lists them as **Jam passes** and can clear them all.

**From a pass to a full song.** **Full Song** begins as the pass did and goes on from there, so its opening is the one you heard. The sound is still shaped with the whole song in view, so the mix can shift a little, and everything after the pass is new: an effect or an instrument you liked in it may not carry on. A pass that used **Start at** is different: its full song begins at the top of the score and is played afresh. Longer passes (such as 60s or 90s) let you hear more of the song before you choose.

**New seeds, Sync and new words.** The die beside **Roll** rolls once with a new seed, every setting kept: the pass shows **New seed**, and each card's tooltip gives its seed. **Sync** is on by default as soon as there are two tracks to switch between; turn it off and it stays off. **Write lyrics** in the **Lyrics** popup drafts a whole new set of words, as in the editor. **Roll** fits new words to the melody it keeps, and they may not fit it: if they come out garbled, roll them with **Plan & Roll**, which writes a melody for them. The Write lyrics window says so.

**A pass in the editor.** **Editor** on a pass opens the editor on it, every setting as the pass was made, its score kept and its length cap Settings' own, to change what you like before making a take from it. Its main button is **Render this score**, which keeps the pass's melody and chords as **Full Song** does; **Write a new plan** on the Score page writes a different song. What you make there is a new take in the Jam's space; the pass stays in Roll History as it is, and closing the editor, made or not, comes back to the Jam as you left it. A cover's Jam has no **Editor** on its passes: they are songs of its tune, not covers.

**Keys:** **Space** plays or pauses, **Left / Right** seeks 5 seconds, **Shift+Left / Shift+Right** steps through passes in Roll History, **0** and **1–9** jump straight to the Seed or Pass #1–#9 when **Sync** is on, **Up / Down** adjusts volume, **M** opens or closes the Mastering Rack, **F** toggles fullscreen, **V** opens or closes the Visualizer, **L** opens logs, **?** opens hot keys, and **Esc** closes any overlay in front and then Jam. With more than nine passes, **Shift+0** to **Shift+9** jump to Pass #10 to #19.

---

## Voices {#voices}

The **Vocal** chips set the singer's sex and character by writing into the style, for the whole song.

For a duet, or one singer for the verses and another for the chorus, put voice cues in the lyrics and tick
**Voices follow the cues**: see [The words](#the-words) under writing a song from a prompt. It works for a cover's
words too.

## Corpora and training a LoRA {#corpora-and-training-a-lora}

A **corpus** is a folder of songs, prepared as a training set for a style LoRA: typically one
artist, one genre, or a few similar artists.
Open **Corpora** from the menu. It is on by default; `TRAINING_ENABLED=0` for the app, or an
engine built with `WITH_TRAINER=0`, takes it out.

**Without training.** With the yue2.cpp engine, or with training switched off, **Corpora** lists the style LoRAs installed instead: import one someone shared, look through the styles each one learned (**Use in a new song**, **Save as a style**), download one to share, or delete it.

**LoRAs on the page.** Every style LoRA installed is listed, in two sections: yours (trained here, or brought in with **Import LoRA**) and third-party ones (installed with the Starter Pack, or put in the LoRA folder by hand). With training, yours sit beside the corpora, and one trained here opens through its corpus. A LoRA's page lists its learned styles, with **Download LoRA** and **Delete LoRA**.

**What training needs.** It is the most demanding thing the app does:

- **The full-quality (BF16) model**, the one recommended, needs at least about 12.5 GB of GPU memory (at a 3½ minute
  cut; a longer cut takes more), most of it while it prepares the songs. So a 16 GB card is the practical minimum,
  with 32 GB of system RAM: ComfyUI stages the full YuE2 weights and dataset caches in host memory (on WSL2, set
  `memory=32GB` in `.wslconfig`).
- **The low-memory (INT8) model** lets an 8 GB card train.
- **A card that cannot train** can still use LoRAs trained elsewhere (**Install a LoRA**).
- The Train window warns when less GPU or system memory is available, so close anything else using the GPU first.

**The steps:**

1. **New corpus.** Give it a name and a **trigger word**, say whether the voice is male or female (**none** for songs
   without vocals: see below), describe the sound shared by every song, and open the folder that holds the songs.
   Confirm you have the right to train on them, then press **Scan the folder**. The folder is only read.

   **A corpus without vocals.** Choose **none** for **Voice** when the songs are instrumental, such as dance and
   electronic music:

   - The app does not separate a vocal or listen for words, so nothing invents words over synths.
   - Each song's lyrics are the section tags found in its score (or `[instrumental]` when it has none), the caption
     leaves out the vocal clause, and there is no lyrics review: the **Sections** box can be edited, and an edit is
     kept.
   - The sound of each song is described by the local model when it is installed, since the external one would only
     have a title to go on.
   - A LoRA trained this way may write notes in the Vocal part of a plan, which makes a render sing or hum; a plan's
     "may sing" warning shows it.
   - Changing the Voice of a corpus already analyzed changes its lyrics to match.
2. **Choose the songs.** Untick any you want left out.
   - When a song is prepared, the app keeps its own copy of the full recording in internal corpus storage, so a
     corpus remains intact even if its source folder is later cleared or moved.
   - A recording longer than 25 minutes is left out, since it is most likely a whole album or concert in one file.
     If a `.cue` sheet sits beside it, **Split into tracks** cuts it into its songs, which take its place in the
     corpus. The tracks go in the app's own folder; yours is not changed.
   - Songs longer than the trainer's GPU limit, such as 15-minute tracks, are safely cut and faded at a musical
     section boundary when exported.
3. **Analyze.** Each song's vocal is separated, its key, tempo and sections are found, and its lyrics are drafted,
   tagged by section.
   - With an external LLM set in Settings, the sections are marked from the words as heard: choruses by their words
     coming back, new sections by the pauses. Only the lines and their timings are sent, and the words and their
     order are never changed. Without one, or if its answer does not hold every line, the tags come from the music
     analysis.
   - **Redraft**, beside Save in a song's review, marks the sections again the same way without hearing the song
     again, for a song drafted before, and replaces what is in the box.
   - A line under the buttons says what is running, and active analysis appears in the main screen's job card and
     queue. **Stop** ends it. Finished steps are kept, so **Analyze** carries on from where it stopped.
   - **Re-analyzing.** Once every song is analyzed, the button shows **Analyzed ✓**. Clicking it asks if you want to
     re-analyze style suggestions for all songs with the latest prompts and LLM settings (convenient after renaming a
     corpus or changing providers). Shift-clicking **Analyzed ✓** offers a complete re-analysis from scratch
     (re-running stem separation, key, tempo, transcription and styles). Individual songs can also be re-styled with
     **Re-analyze** in each song's review.
4. **Review.** Open a song to check its lyrics and tick **checked**, and to describe its sound where it differs from
   the rest. The style caption shows what the trainer will read.
   - **The style suggestion** is the style the analysis heard in the song: genre, era, instruments and mood. Under it, **Use in a new song** opens + Song with that style in the Style box, and **Save as a style** keeps it in the style list (under Saved styles) with a name you give it, for any song or cover. So a corpus of one song is a way to get the style of a track you like.
5. **Export training set.** Writes the audio, lyrics and caption for each song. A line under the buttons shows how
   far it has got.
   - The trainer takes only so much of a song, which the app works out from your graphics card's free memory (about
     5½ minutes on a 16 GB card; the Logs window says what it chose).
   - A longer song is cut at the end of its last section within that, faded out, and keeps only the words still
     sung. Its row says "first 3:12 trained".
   - If training runs out of memory, set the `TRAIN_MAX_MINUTES` environment setting to a lower number, such as 3.5:
     see the README.
6. **Train a LoRA.** This takes a long time, and the GPU is not available to the app until it finishes.
   - Progress shows under the buttons and on the main screen, where you can stop it, and the corpus's badge at the
     top of the page pulses while it trains.
   - Training again keeps the LoRA from the last run under a dated name, in **Previous runs**, or deletes it, as you
     choose.

### A run that ends early {#a-run-that-ends-early}

A run can end before its last step: **Stop**, a crash, or the GPU running out of memory. The line under the buttons
then says when and why, and after which step. Most of the work is usually still there: along the way the trainer
saves a checkpoint every 50 steps, and keeps a copy of the best one so far by its planner loss.

- **Finish with what it saved** does what a finished run does, from those files: the best copy, or failing that the
  last checkpoint, becomes the LoRA under the corpus's name, with its trigger word, and the checkpoints fold under it
  in the Style LoRA list. It takes seconds and no GPU time.
- The last steps of a run change the LoRA least, so one finished this way is usually close to a full run;
  **Checkpoints** renders a song once on each step if you want to compare by ear.
- To train the whole run again instead, press **Train a LoRA**.

### Run all {#run-all}

**Run all**, beside the three, does Analyze, Export and Train one after the other, for a corpus you would rather not
wait on: a big one takes hours to analyze. It asks first what to do with an earlier LoRA, then carries on with the page
closed.

- It analyzes only what still needs it. A song whose analysis fails is left out of the training set and named under
  the buttons, and lyrics nobody has checked are used as drafted.
- It waits for anything already using the engine before it trains.
- **Stop** ends it where it is, keeping what is finished; stopped while it exports, it finishes the training set
  first.
- An app restart ends it, and **Run all** again carries on.

### Running out of GPU memory {#running-out-of-gpu-memory}

A job that runs out of GPU memory says so, with what to try: close other programs using the GPU,
lower the length cap, or, for training, leave the longest songs out. If the engine crashes and
restarts, the job it was running is lost, and it says that too.

### The trained LoRA {#the-trained-lora}

When training finishes, the LoRA appears in the **Style LoRA** list with its trigger word.

- **Its songs.** Choosing it shows a chip for each song it learned from, under the Style box, and clicking one puts
  that song's style in the box. Past a dozen songs, a filter box and a row of the tags that recur across the corpus
  (its genres, moods and instruments) narrow them; click two tags to find songs with both. The list shows its first
  dozen until **Show all**.
- **Starting strengths:** see **Balancing Planner and Sound** below.
- **Sharing it:** press **Download LoRA** on the corpus's page, or **Download** under the picker; see **Sharing a
  LoRA** below.
- **A LoRA from someone else:** press **Import LoRA** beside **New corpus** and choose their zip.
- **A LoRA trained elsewhere from the exported set:** press **Install a LoRA** and choose the file. It is added to the
  Style LoRA list with this corpus's trigger word.

**Deleting a corpus** removes the app's copies of its songs, the separated vocals, the lyrics and
the scores. The folder you pointed it at, and any LoRA made from it, are not touched.

---

## Copyright and consent {#copyright-and-consent}

What you train on, and what you do with the result, is your responsibility under the law where you
live. The app asks you to declare it and does not check it: creating a corpus requires you to confirm
that you have the right to train on those recordings.

Two facts are worth knowing:

- The YuE2 weights are **CC BY-NC 4.0** — non-commercial use, whatever you train from them.
- Training privately on a corpus and publishing the LoRA or its output are different acts. The second
  is the one that usually needs permission: from whoever holds the rights in the recordings, and for
  a recognizable voice, from the singer.

LoRAs you did not train yourself carry their own licenses: read them on the page each one comes from
(see **Where to find style LoRAs** under Style LoRAs).

## Style LoRAs {#style-loras}

A LoRA is a small file that leans the model towards a sound. Put one in `models/loras/` and press
**Rescan** under the picker, or use **Install**, and it appears in the **Style LoRA** list.

A style LoRA can hold two halves, and the picker shows which ones a file holds:

- **Planner** shapes what is played — the score plan (form, harmony, phrasing), and then the music
  the render writes from that score. It applies at both steps.
- **Sound** shapes the audio — timbre and production.

A strength the file cannot use is grayed out, and a file this engine cannot load at all is named as
such rather than failing quietly inside a render.

### Where to find style LoRAs {#where-to-find-style-loras}

The quickest way is at install: tick **Style LoRAs** on the installer's Setup page (or, with Docker, run
`sh scripts/fetch-models.sh --loras`; on Linux, choose style LoRAs in `yeufonic setup` or run `yeufonic setup --loras`). That fetches 41 style LoRAs by their authors, 4.2 GB in all, each with a
description giving its trigger word and suggested strengths: the sets below, two from atomtanstudio (dream pop
and old school hip-hop), and sixteen concept sliders from ntc-ai, which shape the score only (Sound does nothing,
and they need no trigger word). They are gathered, unchanged (apart from the two Arabic LoRAs, merged as described below), in
[pshields/yue2-style-loras](https://huggingface.co/pshields/yue2-style-loras), whose README credits each author
and links the page it came from. A LoRA already in your folder under the same name is left as it is.

There are more on Hugging Face. These are the sets gathered there, each on its author's own page:

- [Militant reggae](https://huggingface.co/becausereasons/yue2-mltnt-militant-reggae)
- [Chanson française](https://huggingface.co/becausereasons/yue2-chnsn-chanson-francaise)
- [Canzone italiana](https://huggingface.co/becausereasons/yue2-cnzn-canzone-italiana)
- [Bulgarian voices](https://huggingface.co/becausereasons/yue2-blgr-bulgarian-voices)
- [Qawwali, sufi and tabla](https://huggingface.co/becausereasons/yue2-qwwl-qawwali-sufi-tabla)
- [J-pop](https://huggingface.co/storagejuju/yue2-jpop-t4-lora), a single LoRA with a Sound half only
- [Arabic instrumental](https://huggingface.co/akbargherbal/arabic-instrumental-yue2-lora) and [Arabic maqam rock](https://huggingface.co/akbargherbal/arabmaqamrock-yue2-lora), whose Planner and Sound halves, published as two files for `audio.cpp`, are merged into one file each

To add one, download its `.safetensors` file from the repository's **Files** tab, put it in `models/loras/`
and press **Rescan**, or press **Install** and choose the file. Repositories published for `audio.cpp` split the
Planner (`-ar`) and Sound (`-nar`) halves into two `.safetensors` files: select both files together in **Install**
(or install one after the other, or upload a zip holding both) and Yeufonic converts and merges them into one LoRA
automatically. Alternatively, open **Corpora → Import LoRA from URL**, paste the Hugging Face repository link (or
a direct `.safetensors` or `.zip` URL), and Yeufonic automatically discovers, downloads, converts, and merges any
split AR + NAR LoRAs for you. The repository's page gives each LoRA's trigger word and suggested strengths: write them in a `.txt`
beside the file (see **Descriptions** below) and the picker shows them, and puts the trigger word at the front of the
Style for you. A LoRA from elsewhere may be saved in a layout this engine cannot load: the picker names it as such,
and it does no harm.

Each LoRA carries its author's license, which these sets give as CC BY-NC 4.0: personal and non-commercial
use, the same as YuE2's own weights. Read the license on a LoRA's page before using it, or sharing what it
makes.

### Balancing Planner and Sound {#balancing-planner-and-sound}

- **Cohesive corpora:** A LoRA trained on a single album or unified acoustic sound (e.g. 1960s folk rock) can run higher strengths, typically around **Planner ~0.85 / Sound ~0.80**.
- **Diverse corpora:** If the training corpus spans multiple genres, production styles, or eras (e.g. acoustic folk, rock, and synth-pop), high Sound weights can cause acoustic clashing. Up to about **Planner 0.70 / Sound 0.70** keeps the audio clean while retaining the artist's melodic phrasing and vocal character.
- **Covers:** your recording sets the melody, so there is less for the LoRA to shape and the Sound half is pushed harder. Keep Sound near **0.50**.
- **Plan variety:** with a LoRA trained from a corpus, **Calm** or **Normal** gives the most recognizable result. **Calm** can loop with a style LoRA and a short style, and the plan then runs for
  minutes with long repeated intros, or with nothing sung. Describe the style in more detail (genre, instruments and feel), or use **Normal**. A plan like that, or one far longer than a song, is written once more
  with a new seed, and the take fails with advice if the second comes out the same.
- **Finding a good take:** the LoRA's character depends on the roll as much as on the strengths.
  Between about 0.3 and 0.6, **Sound** changes the voice little, so there is no need to push it.
  **Planner** changes the performance itself, not only the voice, so a value that suits one song
  can be the weakest for another. Treat it like the seed: try a few (say 0.6, 0.8 and 1.0) and a
  few seeds with **Sing again**, and keep the take you like.
- **Save strengths:** when you find the right pair for a LoRA, press **Save strengths** under the
  picker. Choosing that LoRA then starts at them, and they travel with it when you share it.

### Trigger words {#trigger-words}

Most style LoRAs are trained on captions that **begin** with a trigger word, and do very little
without it. The app handles this: choosing a LoRA puts its trigger at the front of the Style,
changing to another swaps it, choosing None removes it, and a render puts it back if it was
deleted. You will see the word appear in the Style box — it is yours to edit or move.

### Descriptions {#descriptions}

The list is grouped by set. Click a heading to open or fold it; the picker remembers which you
left open, and the group holding your current choice always opens with it.

Hover any entry to read what it is, in its author's words, with their suggested strengths. Those
descriptions come from a text file beside the LoRA:

```
CHNSN Rive Gauche
Trigger: chnsn
Step 200, the decoder-loss minimum. The more supple of the two: acoustic
narrative, yé-yé, female leads, waltz meters.
```

The first line names it, a `Trigger:` line becomes the trigger word, and the rest is the
description. A LoRA of your own gets one by writing a `.txt` beside it. `families.txt` in the same
folder gives the groups their headings, one `prefix = label` per line.

### LoRAs trained from a corpus {#loras-trained-from-a-corpus}

A LoRA trained from one of your corpora is an ordinary style LoRA: it appears in this list with the
rest, its trigger word beside it, and the same two strengths apply.

### Trying the checkpoints {#trying-the-checkpoints}

A training run saves a checkpoint every 50 steps: each is the LoRA as it stood at that point in training. They sound
about as good as each other, but each has its own weighting of what it learned, so each has its own taste while keeping
the style and signature sound the LoRA was trained on.

**Where they are.** They are kept under their LoRA in the picker: **▸ 9 steps** beside the LoRA's name opens them
(Settings can delete them instead, to save the space). A checkpoint whose LoRA has been deleted stays under **Training
checkpoints**.

**Clearing some out.** Press **Edit** on the corpus: **Training checkpoints** there lists each run's, this run's and any
previous run's, with their sizes. Tick the ones to go and press **Delete**. The finished LoRA is not listed; it has
**Delete LoRA** of its own.

**Hearing them side by side:**

1. Choose the LoRA, and set up the editor as you would for one take.
2. Press **Checkpoints**, beside **Delete LoRA** (grayed out for a LoRA without checkpoints).
3. Tick the steps you want, set a length cap for these takes if you like, and press **Render**.

The editor's own action runs once on each checkpoint, all with one seed, and each take is named after its step:
*Night drive · step 250*, *Night drive · full*. They are kept inside the take open in the editor, or, for a new song,
inside the last of them (see **Takes inside a take**, under The library). The editor closes, so you are back at the
library where the takes are being made. A song or an instrumental writes its plan and goes straight on to render.

In a song or an instrumental the LoRA writes the tune as well as shaping the sound, so the same
seed does not give the same song: each checkpoint writes its own melody and structure. The seed
picks from what the model thinks likely, and each checkpoint thinks slightly differently from the
first note, so the plans part ways within a few bars. What stays is the sound. To compare only the
sound, load one plan with **Score** and press **Render this score** with each checkpoint in turn.

New files appear once the engine has looked at `models/loras/` again, which it does when the
options are reloaded.

### Sharing a LoRA {#sharing-a-lora}

Choose a LoRA and press **Download** under the picker: you get one zip with the LoRA and its note.
For a LoRA trained from a corpus, the note carries its learned styles, so the chips come with it.

To add one someone sent you, press **Install** and choose their zip, or a bare `.safetensors`
file. It goes into `models/loras` under the heading **Installed**, with its name, trigger word and
chips. **Delete LoRA** removes the chosen LoRA, its note and its group line; **Rescan** reads the folder
again after you add a file by hand.

---

## Stems {#stems}

Press **Stems** on any take. Choose a model, check the parts you want (vocals, drums, bass, other,
and guitar and piano on some models) and run. While separation runs, the header progress pill shows
**Separating** with live percentage, elapsed time, and a **Stop** button.

**Stem separation engine (Settings → Audio, Takes & Stems):** choose between **Demucs (classic)** (the
default multi-stem separator) and **RoFormer**, which uses **BS-RoFormer** for cleaner vocal/instrument
splits and **Mel-Band RoFormer Karaoke** to keep backing vocals in the instrumental track while removing
only the lead vocal (plus hybrid 4-stem and 6-stem presets combining BS-RoFormer with Demucs). RoFormer
weights are an optional installer add-on (reusing the BS-RoFormer checkpoint from Recorded Voices if
installed); if not yet on disk, Yeufonic asks for confirmation with the download size before fetching them.

Separation runs on the **GPU** when the engine supports the selected model, as a job in the engine's queue: it waits for a
render that is running, then goes quickly, and a render queued behind it waits in turn. An engine built before
this, a LoRA being trained (which holds the GPU), **Use the GPU for stems and lyrics** set to Off in Settings, or `STEMS_ON_GPU=0` leaves it on the **CPU**, which is slower
and never holds up a render. *Fine tuned* runs four models in turn for a better split and takes about four times
as long.

For a backing track, choose **Vocals and instruments** (or **BS-RoFormer** / **BS-RoFormer + Mel-Band Karaoke** under RoFormer). It splits the song in two: the vocal, and
**instruments**, everything else as one stem. Uncheck **vocals** to keep only the instruments.

Stems land in `data/stems/<title>-<id>/`, play from the chips on the card (keeping the parent take's lyrics synced in the Karaoke visualizer when auditioning stems), and download singly or as
a zip. On any finished stem set with an `instruments` stem, click **Make karaoke take** to promote it directly into a standalone karaoke take with its lyrics, score, artwork, beat timing, and guide vocal intact. They stay until you delete them.

---

## Refine {#refine}

A neural render can leave artifacts in its sound: short squeaks and chirps, a thin whistle over the whole song, a
glassy shimmer in the top end, a wash of hiss. **Refine** cleans them out of a take. Open it with the **R** button on
the take's card, the **R** beside **J** in the player, or the **R** key. If that take is already playing in the main
player, Refine hands playback over seamlessly at the current position, and closing Refine while playing (**R**, **Esc**,
or the close button) hands playback seamlessly back to the main transport.

- **By ear:** turn on the problems you hear and set how hard each fix works. Past 100% a fix goes further than it
  should, so you can hear what it catches. **Whole song** has four presets, Gentle, Balanced, Firm and Extreme, which set the
  By ear sliders for you to fine-tune.
- **Targeted cuts:** to remove an annoying tone or resonance in a specific stretch and frequency band without touching the
  rest of the mix, switch the tool pill above the spectrogram from **Loop** to **Target** (or hold **Shift** and drag at
  any time) and draw a rectangle over it. Up to 16 target boxes can be placed per take. Drag any edge of a box on the
  spectrogram to resize its frequency or time bounds, drag the rectangle itself to reposition it while listening live, or
  fine-tune exact **Lo / Hi Hz**, **Depth** (0 to -36 dB), **All** (apply across the whole song instead of just the drawn
  time range), and on/off toggles in the **Targeted cuts** list in the sidebar.
- **Original, Refined and Removed** (keys 1, 2 and 3) play in step, so switching between them is instant. Removed is
  only what was taken out: if the voice or the drums are clear in it, the fixes are too strong. Refine matches the
  take's normalized playback loudness 1:1 (with a transparent -1 dBFS peak guard) so entering or exiting Refine has no
  volume jump. **Same loudness** plays Original and Refined at the same level, and **Lift Removed** plays Removed 12 dB
  louder. On a take with mastering, **Through the mastering** plays Original and Refined through the active Rust WASM or
  Web Audio mastering chain and updates live when you adjust controls in an open Mastering Rack window on the same take.
- **Transport and shortcuts:** buttons beside Play and keyboard shortcuts match the main player: **Space** plays or
  pauses, **Home** returns to the start of the active loop, selected target box, or take, **End** jumps to the end,
  **Left / Right** arrows jump back or forward 10 seconds (**Shift + Arrow** for 2-second steps), and **Up / Down**
  arrows adjust volume. Clicking anywhere on the **Taken out** bar jumps straight to that spot in the song.
- **The spectrogram** shows the version you are hearing, with the **Taken out** strip under it marking where the most
  was taken out. Its channel, frequency scale, range, floor and colors can be changed. In **Loop** mode, drag across
  the spectrogram to loop a stretch: the loop follows the settings live as you change them, and the picture zooms in on
  it. **Whole song** clears the loop.
- Refine works on the take as it was rendered, before mastering and normalizing. The take keeps its slider and target
  settings, and its **R** is lit while it has them.
- **Keep as a new take** renders the full take on the server with the exact same fixes and targeted cuts, adds it beside
  the original, and closes Refine. The original is left as it is.

Live auditioning and spectrogram redraws run in browser WebAssembly on the CPU (falling back to the server over plain
remote HTTP); nothing extra is downloaded, and Refine needs no GPU.

---

## Music videos {#music-videos}

Yeufonic can make a music video for a take. A singer performs it, with lips that follow the words, scenes tell a
story around them, and the cuts land on the beat. You choose who sings and what it should look like, and the app does
the rest. There are examples at [yeufonic.com/videos](https://yeufonic.com/videos/).

A video is made as many short shots, one after another, and then put together. It takes far longer than making the
song, so start it when you do not need the computer for a while. Everything runs on your own PC.

### What you need for music videos {#what-you-need-for-music-videos}

- **An NVIDIA graphics card.** Tested on a card with 16 GB of video memory, in a PC with 64 GB of RAM. The video model
  is larger than the card's memory, so part of it waits in the PC's own RAM. Smaller cards can run it too, but much
  more slowly: a user has made full-length videos on an RTX 4060 with 8 GB, in a PC with 32 GB of RAM.
- **The ComfyUI engine**, on Windows, Linux or Docker. Music videos do not work on a Mac or with yue2.cpp.
- **About 60 GB of free disk space:** 40 GB for the video model, and the rest for the videos.
- **Something to write and draw with.** The story is written by the Lyric drafts model (Gemma) or an external LLM, and
  the singer and scenes are drawn by FLUX.2 klein or an external image model: see
  [A picture for each take](#a-picture-for-each-take). Without these you can still make a video, but it follows the
  take's picture and has no story of its own.

### Adding the video model {#adding-the-video-model}

The video model is LTX-2.5 by Lightricks, a 40 GB download. The installer adds it for you, but leaves it out unless
you ask for it. If you already have Yeufonic, choose it the next time you update, or run the installer again:

- **Windows:** tick **Music videos (LTX-2.5)** on the installer's Setup page.
- **Linux:** run `yeufonic setup` and answer yes to **Music videos**, or run `yeufonic setup --videos`.
- **Docker:** run `sh scripts/fetch-models.sh --videos`, then restart Yeufonic.

This also adds Gemma and FLUX.2 klein if you do not have them, so the app can write the story and draw the scenes.
What you already have stays as it is. LTX-2.5 has a license of its own, the
[LTX-2.x Community License](https://huggingface.co/pshields/yeufonic-video-models/blob/main/LICENSE), which you accept
by adding it.

A **Video** button now shows on the take panel. If a file is missing, the **Video** tab of the Artwork studio names
it: run the installer again and it downloads what is missing.

### Your first video {#your-first-video}

Choose a take and press **Video** on the take panel. The take needs a picture first, because that is where the video
starts from. Leave **Guided** on: it takes you through five steps, and nothing is made until you press the button at the
bottom.

1. **Singer.** Say who is singing: a photo, someone the app draws for you, the person on the cover, or no one. An
   instrumental skips this step.
2. **Look.** Pick a look and a shape: landscape for a TV or YouTube, vertical for a phone, or square. Then press
   **Write the story**.
3. **Story.** Read it, and change any of the words you like. **Write another** gives you a different one. When you are
   happy, press **Draw the scenes**.
4. **Scenes.** There is now a picture for every shot. This is the best moment to fix things, because a picture is quick
   to draw again and a shot is not. Click one to hear its part of the song, change what happens in it or draw it again.
   Then press **Make the video**.
5. **Video.** The shots are made one at a time, and you can watch each one as soon as it is ready. When the last is done
   they are put together and the video plays.

You can close the window and carry on using the app: the pill in the top bar shows how far the video has got. Songs you
start meanwhile wait for it to finish. **Stop** keeps the shots already made, and **Carry on** makes the rest later.

To go back a step, click its name at the top. Going back changes nothing until you press that step's button.

### Choosing the singer {#choosing-the-singer}

- **A photo** works best when it is clear and well lit, with one person facing the camera. Add one with **+**, or pick
  one you have used before. **All portraits** has those of your other takes.
- **Several photos of the same person** help the singer look right from every side. Add up to ten: with one chosen,
  press the small **+** on each of the others. Include one that shows the face clearly from the front. From the waist up
  works best.
  The first time you press the small **+**, you are asked **Who is this?**: choose **Same singer**.
- **Draw someone** makes a singer from a few words, such as *a woman in her thirties, short dark hair, denim jacket*.
  **Enrich with LLM** writes those words out as a full description first, which usually gives a better picture.
- **A picture from another app** is a good choice for a particular character or a drawn style. Make it in any image
  tool you like, then add it with **+** as a photo.
- **Two singers:** when the lyrics mark lines with `[male vocal]` and `[female vocal]`, the step asks who sings each.
  Lines marked `[both vocals]` show the two of them together.
  In a scene, say *the male singer*, *the female singer* or *both singers* to choose who is in it.
  Lyrics that mark nobody can have two singers too: press **Add a second singer**, and each line goes to the man or the
  woman, whoever is heard singing it. If the two are the wrong way round, press **Swap voices**.
  You can also press the small **+** on a portrait and choose **Second singer**. If the story was written before you added
  them, press **Write another** in the Story step to have both of them in it.
- **Details,** under the singer's picture, keep them the same from scene to scene. Choose their hair, facial hair,
  glasses and clothes, or write your own with **Custom…**, and add anything else, such as a scar. What is left on **As
  in the picture** follows the photo. **Fill in from the picture** has Gemma look at it and fill in what you have not
  set.
- **Singer's mood** is in Details too: happy, sad, angry, neutral, excited or chilled. It is how they look as they sing.
  One shot can have a mood of its own: see [Changing a shot](#changing-a-shot).
- **Your singers are drawn once** for each look and place. Draw the scenes again, or go back to an earlier look, and the same
  pictures are used.

### Choosing a look {#choosing-a-look}

The look decides the setting, the light and how much of a story there is. The story itself is written for your song
each time, so the same look gives a different video for every song.

| Looks | What you get |
|---|---|
| **Like the cover** | The world of the take's picture |
| **Performance**, **Live** | Mostly the singer. Live is a concert, filmed in a dozen different ways, with faster cuts where the music lifts |
| **Story**, **Road trip**, **Mystery** | A short film with your singer in it |
| **Love story**, **Heartbreak**, **House party**, **Home movies**, **Tiny world** | A short film with characters of its own. Your singer is only in the singing shots. With two singers, **Love story** is about them |
| **Animation**, **Anime**, **Storybook** | Drawn or painted, with your singer in the story |
| **Dreamy**, **Neon city**, **Open country** | A place and an atmosphere more than a story |
| **1960s** to **2000s** | The style of a decade, from psychedelia to hip-hop |

### Changing a shot {#changing-a-shot}

Now and then a shot comes out wrong: a strange hand, a face that is not quite right. There is no need to make the whole
video again.

1. Click the shot in the row under the video.
2. Choose what to do: **Make this shot again**, change its words and press **Use these words**, turn it into a scene or
   a shot of the singer, **Change the singer**, or pick another **Singer's mood**.
3. Do the same for any other shots, then press **Make the changes**.
4. When you like what you see, press **Put it together** to make the finished video.

Some shots carry on from the one before, so changing one changes the next as well; the app tells you when. **Go back to
the last one** undoes a change you do not like.

### Watching and saving a video {#watching-and-saving-a-video}

- **Download** saves the video as an MP4, ready to share. If you have mastered the song, the video has the mastered
  sound. **Save** on the take's card can make one too: choose **Video** and tick **with the music video**.
- A take with a video has a video button on its card.
- **Playlists → Videos** lists every take that has one, and plays them one after another.
- In the **Visualizer (V)**, the **Video** scene plays it full screen.
- **A take can have several videos.** Making another keeps the ones you have. The **Videos** list on the Video tab shows
  each with its size: click one to play it, or press **Use this** to have it on the card, in the Visualizer and in
  **Save**.
- **To free space,** delete a video with **×**, or press **Remove** beside its shots. The video still plays without them,
  but its shots can no longer be changed one by one.
- **A video that was never finished** is in the list too, and **Bring back** returns it so that you can carry on. The last
  three of each shape are kept.

### Full control {#full-control}

**Full control** shows every setting at once, for when you know what you want. You do not need it to make a good video,
and you can switch between the two at any time. Guided lists what you have changed there and can put it back.

- **Quality:** *Quick draft* is small, to judge the shots before you finish it in high quality. *High quality* is what
  Guided uses. *Best quality* has more detail, in faces above all, takes longer, and needs a card with 16 GB.
- **Pacing:** how often the picture cuts.
- **Scenes without the singer:** how much of the song shows the story and how much shows the singer.
- **Between scenes:** a plain cut, a dissolve, a fade and others, or a mix.
- **Film grain:** a light grain, like film. The file is several times larger.
- **Length:** the whole song, or a clip of it. **Preview** makes a few seconds to judge the settings by.
- **Storyboard:** a window for planning the video part by part: the place, the mood, the light, and what happens in each
  section of the song. Click a shot of the singer to give it a **Singer's mood** of its own.

### Sharing a video {#sharing-a-video}

Say that the video was made with AI when you share it. Many sites ask you to, and so does the video model's license.
Ask before you use a photo of a real person: it is their face. See [Copyright and consent](#copyright-and-consent).

### If a video goes wrong {#if-a-video-goes-wrong}

- **It ran out of memory or stopped part of the way.** The finished shots are kept. Close other programs that use the
  graphics card, open the Video tab again and press **Carry on**. If it keeps happening, use *High quality* and not
  *Best quality*.
- **The lips do not match the words.** Check that the lyrics are the words that are really sung, then make that shot
  again. The shot follows the lyrics as they are written.
- **A shot looks distorted.** Make it again. If it comes out the same way, use simpler words with one thing happening.
- **The scenes do not suit the song.** Go back to **Story** and change the words there, or press **Write another**.
- **Someone who is not your singer appears.** This is rarer when one of the singer's photos shows the face clearly from
  the front. Make the shot again, or put the right person in it with **Change the singer**.
  In a scene, mention the singer in its words to have your singer in it. You can write in your own language.
- **The singer looks different from scene to scene,** with a beard in one and none in the next. Open **Details** under
  their picture, choose how they should look, and draw the scenes again.
- **The videos take a lot of space.** Every finished video is kept until you delete it. [Storage](#storage) lists the
  videos of all your takes, and can remove many at once, or only their shots.

---

## Stopping, deleting and starting again {#stopping-deleting-and-starting-again}

What the engine is working on shows in the top bar, beside the name: a pill with the job, its time, a line
along its foot for how far it has got, and how many jobs wait after it. It changes nothing else on the page when a
job starts or ends. Click it for the job card: the stage, **stop**, and **Up next**, the jobs waiting, each with
**cancel**.

A queued or running take shows **Cancel** on its card, and **stop** on the job card stops whatever
the engine is working on. A take's title on the job card, in its **Up next** list, or in the player at the
bottom left always takes you straight to the currently playing take (to its space, with any search or filter that hides it cleared) — or re-opens its Jam page when a Jam pass is playing. While audio is playing, the title link at the bottom left pulses gently to show it is clickable. Deleting a take stops its job and removes its stems. **Delete** beside a
recording removes the file and its stems; covers made from it keep their audio and score, but cannot
be rendered again.

**+ Song**, **+ Cover** and **+ Instrumental** on the take panel, or **New song** beside the
editor's heading, start again from the take on show. They clear the title, the lyrics and the score,
and start from the defaults: an empty style (with a chosen LoRA's trigger word), the usual length
cap, Harmony Varied, plan variety normal, interpretation Wide (Standard for covers), production polish on,
normalizing off, and a new seed that is not held. A chosen LoRA and a chosen recording stay chosen.
The take being shown lets go of the editor, so Render cannot act on it by mistake.

Words you had typed but not used are not thrown away: a bar offers to restore them.

## The library {#the-library}

### Spaces {#spaces}

Takes live in **spaces**: a space per song, per album, or for sketches. The space's name above the takes is the one
on show, and anything you make lands there.

- **Choosing one:** click the name for the list of spaces. Type to find one by name, or pick it with the arrow keys
  and Enter. The five you used last come first, then every space, each with how many takes it holds.
- **New space**, **Rename this space**, **Import take** and **Delete this space** are at the foot of the list.
  Deleting a take or a space moves its takes to **Trash**, at the bottom of the space list, where you can restore them
  or move them back out. Deleting a take from **Trash**, pressing **Empty Trash**, or reclaiming Trash in
  **Settings → Storage** removes its files from disk permanently.
- **Moving a take:** the folder button on a card moves that take to another space, with any takes inside it.
- **Starter Pack:** an optional curated library of ready-to-play and editable takes installed into a **Starter Pack** space with their artwork, mastering settings, cover recording, voice and style LoRAs (skipping any LoRA or voice already present, and never overwriting existing takes). Enabled by default on fresh Windows, native Linux and macOS installs and skipped by default on updates for existing users; add it any time with `sh scripts/fetch-models.sh --demos` (Docker), `yeufonic setup --demos` (native Linux), `setup.sh --demos` (macOS), or by checking **Starter Pack (demo songs)** in the Windows installer. Adding `--reinstall` after `--demos`, or checking it again in the Windows installer, brings back demo takes you deleted (or the whole space); the ones still in a space, edited or not, stay as they are.
- Recordings are shared by every space, so one recording can be covered in several.

### Takes inside a take {#takes-inside-a-take}

**Variations**, **Try more** and **Checkpoints** each make several takes of one song. They are kept
**inside** the take they were made from, so the space lists your songs and not every render of each.
Checkpoints is pressed in the editor: with a take open there, its takes go inside that take; for
a new song, which has no take yet, the take on the last checkpoint ticked (the finished LoRA, when
it is one of them) holds the others.

- **The Inside button** appears among the small buttons at the top of a card once its take holds
  takes, finished or still being made, and it is **lit orange**. Hover over it to read how many are
  done and how many are to come. The card itself is plainly lighter than the others (in the
  light theme, a warm tint), so a take with takes inside it stands out in a list. (The mastering rack's button beside it is lit green in
  the same way, when the take is mastered.)
- **Click it** and a panel opens under the card with the takes inside, each a card of its own. A
  take shows there when it is finished; while it is being made only the take it belongs to shows.
  Click the button again, or **Close**, to shut it.
- **A take inside another is a take like any other.** Play it, star it, save it, split it into
  stems, rename it, and double-click it to open its song and score.
- **One level.** A take inside another holds none of its own, so its card has no Variations or Try
  more, and **Checkpoints** in the editor is grayed out while it is the take open there. **Take
  out** (the arrow leaving a box) makes it a take of its own in the space's list, and then it can.
- **The list's tools follow the panel.** While one is open, **Select all**, **Starred**, the kind
  buttons, **Compare**, **Delete** and the player's previous and next work on the takes in the
  panel. The take whose panel is open stays on the page whatever the filters say.
- **Something playing inside is shown outside.** If you shut the panel while a take in it is
  playing, the Play button on the take that holds it glows gold, so you can see where the sound is
  coming from. Green still means that take itself is playing.
- **Search finds them** like any other take, wherever they are. While a search is on, what it
  finds is shown as plain cards, and a take that is inside another says which.
- **Deleting a take deletes the takes inside it.** The warning says how many. Take out any you want
  to keep first.

Takes made before this existed stay where they are, side by side in the list.

### Cards {#cards}

Each card names the settings that shaped it — Harmony, Interpretation, the recorded voice, Plan variety, the LoRA and
its strengths, the seed, the engine that rendered it and its age — so a card reads as the recipe that made it. A title
always stays on one line, ending in … when it is long; hover over a card's title, settings or style to read all of it.

**Takes with the same name are numbered.** Covers are named after their recording, so the second take of a name shows
**#2** beside it, the third **#3**, and so on. A take keeps its number when another is deleted.

**Note**, the pen among a card's small buttons and in the editor's top row, keeps a few words of your own on the take: what it is for, the part to keep, what to cut. The pen is lit while the take has a note, and hovering over it shows the note. **Search takes** finds takes by their notes too, and the take's recipe file (Save → Take) carries its note. A take made from it starts with none.

**Save** asks which format to download the take in. It starts with what you saved last time, and with nothing chosen
the first time.

- **FLAC, WAV or MP3:** the audio. A FLAC or MP3 also carries the tempo and key from the take's score, which DAWs and DJ programs read. It carries the cover's picture and its artist line (from the Artwork studio's Text tab) too; a WAV, the artist.
- **For a DAW:** one zip with the take as a 24-bit WAV, its stems if it has them, the score as MIDI and ABC, a chord chart with the tempo and key, and the recipe. With the mastering rack on, the WAV is mastered.
- **Video**, for a take with a picture: an MP4 of the song that shows the picture its card shows (H.264 video, AAC
  audio at 192 kbps). Messaging apps such as WhatsApp send and play it as a video, where an audio file goes as a
  document.
- **Include click track:** a tick under the formats that adds a beat-tracked MP3 click track following the take's real timing from 0:00 (with accented downbeats). With FLAC, WAV, MP3 or Video chosen it bundles both into one zip; with **For a DAW** it puts the click track right inside the DAW zip; with no format chosen it saves the click MP3 on its own (or zipped with **Take**). Uses Beat This! on the CPU and caches detected beats beside the audio.
- **Take**, beside them: the take's recipe, to keep, share or import. See [Take files: saving and importing](#take-files-saving-and-importing).
- With the mastering rack on, every format has the mastered sound.

**Search takes** finds the takes with every word you type somewhere in the title, style, lyrics or LoRA name, in any
case. It looks through the space on show; **All spaces**, beside it once you type, looks through every space, and a
card from another space says which one. × or Escape clears it. The box starts empty each time the page opens, and
offers your last few searches that found something: click one, or pick it with the arrow keys and Enter.

**Choosing what shows, and how:**

| Control | What it does |
|---|---|
| **Song**, **Cover**, **Instrumental** | Show takes of those kinds: light one or more, or none for every kind. |
| **Starred** | Shows only starred takes; click it again to show them all. |
| The layout icons | Wider **comfy** cards with more of the prompt, or narrower **compact** ones; the **whole width** of the window or a centered column; every take **folded** down to its head line. The ones in use are lit green; hover over an icon to read what a click does. |

While the takes are folded, the button at a card's top right opens that card alone, and a click anywhere outside it
folds it again. A folded card with stems shows a **Stems** pill, which opens it the same way.

**Selecting takes.** Tick takes and the row offers what can be done with them, in place of the kinds and the layout:
how many are picked, **Compare**, **Delete** and **Done**, which unticks them. **Select all**, at the end of the row,
ticks every take on show.

### Take files: saving and importing {#take-files-saving-and-importing}

A take file is a take's recipe: everything that made it except its audio, in a small file (`<title>.yeufonic.json`), to keep, to share with another Yeufonic user, or to import again. A take made from a recording can carry that recording with it, and any take its audio, so it arrives whole.

**Saving.** In **Save**:

- **Take**, beside them: the take's recipe, a small file (`<title>.yeufonic.json`) holding its words, style and score,
  its seeds and settings, its LoRAs by name and the mastering rack's settings, but not its audio. With a format chosen
  too, both come in one zip; press the chosen format again to save the recipe alone. The file holds nothing of your
  install (no paths, ids or keys), so it can be kept, or shared with another Yeufonic user.
- **with its recording**, a tick under Take for a take made from a recording (a cover, or an instrumental from a recording): the recording as it was uploaded goes in too, under `recording/` in the zip, so the take can be imported whole.
- **Use as a recording**, under Save: the take, as it plays, becomes a recording with its score and words, listed under **From takes** when you choose a recording for a cover or an instrumental. Nothing is downloaded and it takes no extra space: the take and the recording share one file, and deleting either leaves the other.

**Importing.** **Import take**, in the list of spaces, makes a new take in the space on show from such a file; dropping the file on
the library does the same. The take holds the plan, ready to render, so it can be checked or changed first.

| The import holds | The take arrives as |
|---|---|
| The take file only | the take with its plan, ready to render; a cover stays a cover, renders its own score, and is linked to its recording once that is in the library |
| The take file and its recording | the whole cover, linked to its recording |
| The take file and its audio | the take already done, ready to play |
| All three | the whole cover, done |

- Either engine can render it: the same score and seed on the same engine give a very similar take, on the other
  engine a different one.
- A LoRA it names that is not installed here is named when it is imported, so you can install it or choose another
  before rendering.
- A take arrives as the kind it was saved as, every setting kept. Import a zip saved with its audio, its recording or both, or choose the take file together with its recording: the recording joins the library (or the same one already there is used) and the take is linked to it, and with its audio the take arrives done, ready to play. A cover imported without its recording renders its own score, and is linked to its recording as soon as that is imported or chosen for it in the editor.
- **Its vocal harmony** comes too, by section of the words (the second chorus, say), with each voice's level and place. Imported without its audio, the harmony is added as the take is rendered. Imported with it, the harmony is in that audio, so a new harmony renders the take again rather than going on top.

### A picture for each take {#a-picture-for-each-take}

Each new take gets a picture of the song.

- **Where it shows:** faintly behind the take's card, across the top of the take panel when you choose it, and behind
  the editor when the take is open there.
- **When it is made:** drawn on this PC, it waits until no song is being made, so it never holds up a plan or a
  render, and appears a little after the song is finished. Drawn by an external LLM, it is made while the take
  renders.
- **How it is made,** in two steps: the take's title, style and opening words are turned into a **description** of a
  picture, then an image model **draws** it on white, and the white is taken out, leaving the picture with a
  transparent background.
- **A take made inside another** (Try more, Variations, Checkpoints) shows the picture of the take it is inside rather
  than having one of its own.
- An image model will not draw a real band or person, so the description leaves names out; and the picture's own
  lettering is kept soft, so it does not fight the card's.

#### Two ways to draw: FLUX.2 klein on this PC, or an external LLM {#two-ways-to-draw-flux-2-klein-on-this-pc-or-an-external-llm}

Pictures need something that can draw. There are two, and you can have either, both or neither.

| | FLUX.2 klein, on this PC | Your external LLM's image model |
|---|---|---|
| What it is | a small image model that runs on the engine, beside YuE2 | the provider's own image model, such as Gemini's |
| What it costs | nothing; about 8 GB of disk | each picture is one request to the provider, which may be charged |
| What leaves the PC | nothing: the description is written by Gemma on this PC, or made from the take itself | the take's title, style and opening words, and the description |
| When it runs | on the GPU once no song is being made: after your song, never in its way | beside the renders, while they run |
| What you set up | an install option | the external LLM in Settings, with a provider that lists an image model |

**To draw on this PC, install FLUX.2 klein.**

- **Windows:** tick **FLUX.2 [klein]** on the installer's Setup page. It is not ticked
  unless you choose it. An installed app gets the same page when it updates, or run the installer again
  from the release page: the tick is remembered after that, and an update never downloads it twice. It
  is three files, about 8 GB in all.
- **Mac:** answer yes when the setup window asks, or quit Yeufonic and run its `setup.sh --pictures`.
- **Linux:** choose **FLUX.2 klein 4B** during setup (or run `yeufonic setup --picture-model 4b`).
- **Docker:** run `sh scripts/fetch-models.sh --pictures`, which puts the three files in `models/`
  (`diffusion_models`, `text_encoders` and `vae`) and checks each one, then restart the app with
  `docker compose restart app` so it finds them.

**Installing optional picture models by hand (FLUX.2 klein 9B and FLUX 3 klein).** Yeufonic never downloads gated or non-commercial FLUX models automatically, so you download their files once and place them in your models folder. Install **FLUX.2 klein 4B** first (above) — both models share its VAE (`flux2-vae.safetensors`), and on `yue2.cpp` that step also sets up the picture server.

Where the models folder lives (both **ComfyUI** and **yue2.cpp** read the exact same folder on every platform):

| Platform | Models folder | How to restart Yeufonic after copying |
|---|---|---|
| **Windows** | `%LOCALAPPDATA%\Programs\Yeufonic\engine\ComfyUI\models\` (or `<install folder>\engine\ComfyUI\models\`) | Right-click the Yeufonic icon in the system tray → **Quit**, then launch Yeufonic again |
| **Linux** | `~/.local/share/yeufonic/engine/ComfyUI/models/` (or `$YEUFONIC_HOME/engine/ComfyUI/models/`) | Run `yeufonic stop` then `yeufonic start` (or Quit and reopen from your app menu) |
| **Mac** | `~/Library/Application Support/Yeufonic/engine/ComfyUI/models/` | Quit Yeufonic (`⌘Q`) and reopen it |
| **Docker** | `models/` inside your Yeufonic folder | Run `docker compose restart app` |

Inside that models folder, put image models into `diffusion_models/` and text encoders into `text_encoders/` (create the subfolder if it is not there yet). Keep every filename **exactly as downloaded** — Yeufonic detects each model by those exact names only.

**FLUX.2 klein 9B, if you have the graphics card for it.** klein comes in a larger size, a higher-quality
model that draws more detail and better hands and faces, meant only for graphics cards with more video
memory. Its files are gated on Hugging Face under Black Forest Labs' **non-commercial license**.

- **Disk:** about 18 GB for the usual ComfyUI pair (FP8 model + FP8 encoder; 16 GB with the FP4 encoder), or about
  14.4 GB with yue2.cpp (FP8 model + Q4_K_M GGUF encoder), beside the 4B's files. Needs the 4B's VAE
  (`vae/flux2-vae.safetensors`), so install the 4B first.
- **Video memory:** it works on a 16 GB card, but takes nearly all of it while it draws, with free memory
  close to zero. Pictures wait until no song is being made, so this does not slow your songs, but other
  programs using the graphics card at the same time may struggle. With less memory it still runs, more
  slowly, as the engine moves the model in and out; the 4B is the better choice there.
- **Engine:** both ComfyUI and yue2.cpp (each uses its own text encoder below).

1. **Download the model into `diffusion_models/`:** sign in to Hugging Face, accept the license on
   [black-forest-labs/FLUX.2-klein-9b-fp8](https://huggingface.co/black-forest-labs/FLUX.2-klein-9b-fp8), and download
   `flux-2-klein-9b-fp8.safetensors` (9.4 GB, for NVIDIA on either ComfyUI or yue2.cpp). On a Mac, take the
   full-precision `flux-2-klein-9b.safetensors` from
   [black-forest-labs/FLUX.2-klein-9B](https://huggingface.co/black-forest-labs/FLUX.2-klein-9B) instead (about twice
   the size and memory).
2. **Download its text encoder into `text_encoders/`:**
   - **With ComfyUI:** from
     [Comfy-Org/Flux-2-Klein-9B](https://huggingface.co/Comfy-Org/Flux-2-Klein-9B/tree/main/split_files/text_encoders)
     (no sign-in needed), download `qwen_3_8b_fp8mixed.safetensors` (8.7 GB, usual NVIDIA choice),
     `qwen_3_8b_fp4mixed.safetensors` (6.8 GB, smaller), or `qwen_3_8b.safetensors` (16.4 GB, full precision for a Mac).
   - **With yue2.cpp (Windows, Linux, or Docker):** the picture server cannot read ComfyUI's FP8/FP4 encoders, so
     download `Qwen3-8B-Q4_K_M.gguf` (5.0 GB, recommended) or `Qwen3-8B-Q8_0.gguf` (8.7 GB) from
     [unsloth/Qwen3-8B-GGUF](https://huggingface.co/unsloth/Qwen3-8B-GGUF) instead.
3. **Restart Yeufonic and choose it:** restart Yeufonic using the step for your platform in the table above, then open
   **Settings → Take pictures: model** and select *FLUX.2 klein 9B*. The 4B draws until you switch, and Settings tells
   you if any required file is still missing. Choose *4B* to switch back without removing anything. The picture's note
   in the editor says *drawn by FLUX.2 klein 9B on this PC*.

**FLUX 3 klein, for lettering and a 12 GB card or larger.** Black Forest Labs' FLUX 3 Image Klein draws from a
full description of the scene, which is what the image prompts written by Gemma or the external LLM are, and it
letters well, which suits **Song title on the picture**. Its weights are under the **FLUX Kommunity License**
(non-commercial use, and commercial use of what it draws for anyone under the license's revenue limit; read it before
you use it).

- **Disk:** about 11 GB for the ComfyUI int8 pair, or about 8.7 GB for the yue2.cpp Q8_0 GGUF pair (less with
  smaller quants), beside the 4B's files. Needs the 4B's VAE (`vae/flux2-vae.safetensors`), so install the 4B first.
- **Video memory:** about 11 GB while it draws on ComfyUI, or about 7–10 GB with yue2.cpp depending on the GGUF size.
  It takes 16 steps (several times the FLUX.2 kleins' 4 steps), so each picture takes longer.
- **Engine:** both ComfyUI and yue2.cpp. ComfyUI reads the safetensors files below; yue2.cpp reads GGUF files instead.

1. **With ComfyUI (Windows, Linux, Mac, or Docker):**
   - Sign in to Hugging Face and accept the license on
     [black-forest-labs/flux-3-image-klein-comfy](https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy).
   - **Model into `diffusion_models/`:** `flux3-image-klein-int8-convrot.safetensors` (5.8 GB, usual NVIDIA choice),
     `flux3-image-klein-nvfp4.safetensors` (5.3 GB, for an RTX 50 card), or `flux3-image-klein-bf16.safetensors`
     (11.1 GB, full precision for a Mac).
   - **Text encoder into `text_encoders/`:** `qwen3vl_4b_int8_convrot.safetensors` (4.9 GB, for NVIDIA) or
     `qwen3vl_4b_bf16.safetensors` (8.9 GB, for a Mac).
2. **With yue2.cpp (Windows, Linux, or Docker):** the picture server cannot read ComfyUI's int8 model file, so use
   the ungated GGUF files instead. You can fetch them automatically with Yeufonic's helper (**Docker:**
   `sh scripts/fetch-models.sh --cpp --flux3`; **Linux:** `yeufonic setup --engine yue2cpp --picture-model flux3`;
   **Windows:** `setup.ps1 -InstallDir <install folder> -Engine yue2cpp -Flux3`), or download them by hand:
   - **Model into `diffusion_models/`:** `flux3-image-klein-Q8_0.gguf` (6.2 GB, recommended) from
     [leejet/flux-3-image-klein-GGUF](https://huggingface.co/leejet/flux-3-image-klein-GGUF) (`flux3-image-klein-Q6_K.gguf`,
     `Q5_K`, `Q4_K` and `Q4_0` also work for smaller cards).
   - **Text encoder into `text_encoders/`:** `Qwen3VL-4B-Instruct-Q4_K_M.gguf` (2.5 GB, recommended) from
     [Qwen/Qwen3-VL-4B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct-GGUF) (`Qwen3VL-4B-Instruct-Q8_0.gguf`,
     4.3 GB, or `Qwen3-VL-4B-Instruct-*.gguf` from
     [unsloth/Qwen3-VL-4B-Instruct-GGUF](https://huggingface.co/unsloth/Qwen3-VL-4B-Instruct-GGUF), also work). If you
     already have ComfyUI's `qwen3vl_4b_int8_convrot.safetensors` (from FLUX 3 or FIBO 2.0), the picture server can
     use that too, though the Q4 GGUF uses less memory.
3. **Restart Yeufonic and choose it:** restart Yeufonic using the step for your platform in the table above, then open
   **Settings → Take pictures: model** and select *FLUX 3 klein*. The picture's note in the editor says *drawn by
   FLUX 3 klein on this PC*.

**FIBO 2.0, for the look of a photograph and a 16 GB card.** Bria's FIBO 2.0 draws closest to a real photograph of
the sleeves the pictures are modeled on: sharper detail, a natural depth of field, the color of film, and more of
what the description asks for. It is an optional install choice (not checked by default). **Its license is CC BY-NC 4.0:
non-commercial use only.** FLUX 3's license lets someone under its revenue limit use what it draws commercially; with
FIBO, any commercial use, a cover for a song you sell included, needs an agreement with Bria. Read the license before
you use it.

- **To install it:**
  - **Windows:** check **FIBO 2.0 (take pictures)** on the installer's Setup page (or run `setup.ps1 -Fibo`).
  - **Linux:** choose **FIBO 2.0** when prompted by `yeufonic setup` (or run `yeufonic setup --picture-model fibo2`).
  - **Mac:** answer yes when setup asks about FIBO 2.0, or run `setup.sh --fibo` (full-precision BF16, ~28 GB, needs 32 GB+ memory).
  - **Docker:** run `sh scripts/fetch-models.sh --fibo`, then `docker compose restart app`.
- **Disk:** about 15.6 GB on NVIDIA (model, turbo add-on, Qwen3-VL text encoder and FLUX.2 VAE — about 10.4 GB if FLUX 3's encoder and the 4B VAE are already installed). About 28 GB in full precision on a Mac.
- **Video memory:** about 12.5 GB while it draws, so a 16 GB card. A smaller card swaps part of it out, which is
  far slower.
- **Time:** with the turbo add-on, about as long as FLUX 3. Without it, FIBO draws at its own settings, about eight
  times as long.
- **The sleeve:** drawn by FIBO, the border around the photograph has no thin dark line, which FIBO drew as heavy bars
  and a box around the title.
- **Engine:** the ComfyUI engine only.

1. **The model,** from [Comfy-Org/Fibo-2.0](https://huggingface.co/Comfy-Org/Fibo-2.0), which needs no sign-in, into
   the `diffusion_models` folder: `fibo2_dev_int8_convrot.safetensors` (8.4 GB, the usual choice on an NVIDIA card)
   or `fibo2_dev_bf16.safetensors` (16.5 GB, full precision, for a Mac).
2. **Its turbo add-on,** from the same page, into the `loras` folder:
   `fibo_2.0_turbo_lora_avg_rank_270_bf16.safetensors` (2 GB). It is not a style LoRA, and is not offered as one.
3. **Its text encoder,** if FLUX 3 is not installed: `qwen3vl_4b_int8_convrot.safetensors` (4.9 GB) or
   `qwen3vl_4b_bf16.safetensors` (8.9 GB, for a Mac), from the same page, into the `text_encoders` folder.
4. **Let the app see them, and choose it:** restart Yeufonic (with Docker, `docker compose restart app`), then set
   **Take pictures: model** in Settings to *FIBO 2.0*. The picture's note in the editor says *drawn by FIBO 2.0
   on this PC*.

**To draw with an external LLM,** open Settings and set **LLM for writing lyrics & style tags** to the
[external LLM](#external-llm), with its **API URL**, **API Key** and **Model**, as for lyrics. The provider must have an image
model: Gemini does (`gemini-3.1-flash-image` is used unless you name another), and an OpenAI-compatible
provider is asked for `gpt-image-1`. The app asks the provider for its list of models, in the background,
when the app starts, when these settings change and every few hours, and draws there only once the list
has the image model.

With neither, **Take pictures** in Settings says **No pictures: the default background**, with a line on how to have
them, and the choice to make them cannot be picked.
Set up either and they come on: pictures are then made for the takes you make from then on.

#### Managing pictures in Settings {#managing-pictures-in-settings}

| Setting | Does |
|---|---|
| **Take pictures** | *Make one for each new take* (the default where something can draw), or *Only when asked*, where a take keeps the default background until you make one from its square or the editor's Picture button. The settings below shape a picture made either way. It is *No pictures* while nothing here can draw. |
| **Take pictures: drawn by** | *This PC if klein is installed, else the external LLM* (the default), *This PC (the model below)* or *The external LLM's image model*. Which model draws on this PC (FLUX.2 klein 4B or 9B, FLUX 3 klein or FIBO 2.0) is chosen under **Take pictures: model**. |
| **Take pictures: model** | *FLUX.2 klein 4B* (the default), *FLUX.2 klein 9B*, *FLUX 3 klein*, *FIBO 2.0*, or *9B where its files are installed, else 4B*. Only for pictures drawn on this PC. The 9B and FLUX 3 are never installed for you; FIBO 2.0 is an optional install choice (non-commercial use only): see [FLUX.2 klein 9B and FLUX 3 klein](#two-ways-to-draw-flux-2-klein-on-this-pc-or-an-external-llm) above. One asked for and not there, another draws, and Settings say which. |
| **Take pictures: described by** | who writes the image prompt, from the take's title, the art style below, its style and its words (up to 50 lines). *Local Gemma if installed, else the take itself* (the default), whoever draws. *Local Gemma*: written on this PC; needs the Lyric drafts option. *From the take itself*: no LLM; a description made from the take's title, style and opening words, the quickest, and nothing is sent out for it. Or the *External LLM*, a request each; when it cannot be reached, or you switch to local LLMs for the session, Gemma writes them instead if it is installed. |
| **Take pictures: art style** | how the picture should look, given to the LLM that writes the image prompt (grayed out when the take itself describes it). By default an abstract, surrealist design in the manner of 1970s and 1980s album covers, with no text or people. When you enter a custom art style, the built-in Hipgnosis brief and vinyl ring-wear instructions are left out so your style guides the whole image. Emptied, it goes back to the default. |
| **Take pictures: your own prompt** | words for every picture's image prompt, such as *salt marsh, overcast*, up to 512 characters. Empty (the default): none. |
| **Take pictures: own prompt mode** | how **your own prompt** is used: *Prefix* (the default, prepended to the LLM's prompt) or *Replace* (sent straight to the image model as written, skipping the LLM, art style and wear). |
| **Take pictures: song title on the picture** | *Off* (the default) or *On*: the song's title is lettered on the cover in bold, in capitals or small letters, as you wrote it, even when it is an artist's name (the picture itself is still described without it). Mostly the picture is framed by a thin dark line inside an off-white border, as on many 1970s sleeves, with the title centered in a deeper band at the top or the bottom. About one in five has no border: the title goes over the picture, at a corner or centered along the top or the bottom, in a muted color from the picture, and the LLM is asked to keep that part of the picture clear for it. All of this is chosen at random for each picture. FLUX.2 klein may spell it imperfectly. Only when an LLM writes the image prompt. |
| **Take pictures: image model** | which of the provider's models draws. Only for pictures drawn by the external LLM (choose it under **Drawn by**; grayed out otherwise), and empty for the provider's usual one, which is nearly always what you want. |

So with FLUX.2 klein installed and the settings as they come, pictures are made entirely on this PC, even
when the external LLM writes your lyrics: Gemma writes each image prompt where Lyric drafts are installed, and
without it the description is made from the take itself, with no LLM, which takes no time. Choose *The external
LLM's image model* to have the provider draw them instead, or set **described by** to *From the take itself* for the
quickest pictures, or to *External LLM* (a request each).

#### A take's picture in the editor {#a-take-s-picture-in-the-editor}

The **Picture** icon in the editor window's top row, beside the take's other buttons, shows the picture with two
choices:

- **Make a new picture** makes it again in the background.
  - **Make a new picture with a new prompt**, beside it here, under the whole picture, in the visualizer's picture menu and on a card with no picture, defaults to **Draw this prompt directly** (sent straight to the image model as written, skipping the LLM, art style and Settings prompt), with a toggle to **Use as art style** instead (used in place of Settings' *Take pictures: art style* for this picture only, leaving Settings unchanged).
- **Use the default background** takes it away for good: no picture is made for that take again unless you ask for
  one. The picture it had is kept among the take's previous covers, so it can be brought back.

Click the picture there to see the whole of it, as large as the window allows; a click anywhere or Escape puts it away
and leaves the editor as it was. The whole picture has the same two choices under it: choose **Make a new picture**
there and the picture stays up while the new one is made, with what is happening shown between the buttons, then turns
to the new one when it is done.

On a take's card, the square at the top left shows the picture when you point at it. A take with no picture offers
**Make a new picture** there instead, where this PC can make pictures.

#### The Artwork studio {#the-artwork-studio}

The Artwork studio shapes one take's picture: what the picture is drawn from, text laid over it, who draws it, and
the take's earlier pictures. Open it with **A** on a chosen take, **Artwork studio (A)** in the editor's Picture menu,
or **Fine-tune (A)** under a card's picture. **A**, Escape, × or a click outside closes it. If you have put text on
the cover and not saved it, it asks first. Escape in a text box only leaves the box.

The picture fills the middle of the window. Click it to see it whole; while text on it is unsaved, the whole view
shows it as the studio does. The badge beside the take's name says where the cover stands: **Ready** as it was made
or uploaded, **Edited** with text saved on it, **Inherited** from the take it is inside, **Default** for the default
background, **Blank** with none yet. At the top, **Upload** makes an image file the cover, **Download** saves the
cover as you see it as a PNG, and **Default background** takes the picture off the take.

The **Prompt** tab says what the picture is drawn from, in one of two ways:

- **Guided** builds the prompt for you:
  - **Default Hipgnosis style** draws in the app's album-sleeve style, or in your own if Settings has one (the tab
    shows which). Turn it off to type **Your art style**, or leave that empty and the picture follows the song alone.
  - **Let the title inspire the picture**, **Include song style** and **Include lyrics** choose what the description
    is made from.
  - **Additional visual direction** adds details of your own: a palette, a camera angle, objects.
  - **Draft prompt to inspect & edit** writes the prompt without drawing it and moves it to Direct, to change before
    you draw.
- **Direct** sends your prompt to the image model as written. **Draft from take** writes one to start from, **Load
  last** brings back the prompt of the current picture, and **Clear** empties the box. Each offers Undo.

Under both, **Lettered by the image model** asks the model to draw a title into the picture, where you choose, in the
words you give. The model draws the letters, so they can come out misspelled: for exact words, use the Text tab.
**Sleeve wear** gives the picture the look of a worn record sleeve. Guided also has **Auto**, worn when the song sounds
like an old record; Direct has only Off and On, since your prompt is used as written.

The **Text** tab lays text over the picture without drawing it again. Its tabs hold the **Title** and the **Artist**
line, and **+** adds more lines; give each a font, size, spacing, color, shadow, outline and backing. **Quick layouts**
set both lines for you (Classic, Sleeve Band, Minimal; Clear takes the text away), each can be undone, and a layout you
go back to is as you left it. An empty Title or Artist line offers the take's title or the artist you last typed; click into it to use it, and edit it from there. Drag the text on the picture, or pick one of nine anchor points.
**Sleeve border** frames the picture in an off-white 1970s sleeve or a dark gallery frame. Above the picture, **With
text** and **Clean base** switch between the two. Each change goes onto the cover as you make it; the clean picture
and the layout are kept, so the text can be changed again or taken off with **Revert to clean image**.

A new picture gets the text you had in the studio; clear it in the Text tab to keep the picture plain.
On a take with no picture yet, the text is kept as a layout and goes onto the picture when one is made or uploaded.
Under **Clean base**, **Download** saves the picture without its text. **Use on other takes…** puts this text on the
other takes in the space that you tick, each with its own title. Takes left unticked have their text taken off,
after asking; **All** and **None** tick or clear the list.

The **Model** tab chooses who writes the prompt and who draws it, for this picture: **Prompt writer (LLM)**, **Image
generator**, the local drawing model or the external image model, and a **Seed**. A seed you type is used for every
picture until you clear it: the same prompt then gives the same picture, which the line under **Generate** reminds you
of. **Last** puts back the current picture's seed. **Trim solid white border** takes uniform white margins off a cut-out.
**Make these the default for every take** saves the prompt writer, image generator and models to Settings.

**Generate artwork** draws a new picture with all of this. When nothing can draw, the line under it says why.

**Previous covers** along the bottom holds the take's earlier pictures, newest first. Point at one to see it larger, and
click it to make it the cover again: the cover it replaces joins the others, with any saved text still editable. The ×
removes one, with a few seconds to undo it. Up to twelve are kept; past that, the oldest goes. A new picture, an
upload, a restored cover and **Default background** all keep the cover they replace here.

### Comparing takes {#comparing-takes}

Tick two to six takes and press **Compare** (it appears beside Select all once two are ticked, and waits for takes
still rendering). The takes stack in one window on a shared position:

- Press **1** to **6**, or click one, to switch: it carries on from the same moment in the song, playing or paused.
- **Space** plays and pauses, and the arrows move 5 seconds.
- The star marks the one you prefer.
- **Match loudness** turns the louder takes down to the quietest, since a louder take tends to sound better.
- **Hide names** shuffles the takes and calls them Take A, B, C for a blind listen.
- Every take is loaded in full before **Play** is ready, so a switch is instant, with no gap.

### The player {#the-player}

The player bar stays visible at the bottom of the screen across the library, playlists, the editor and Jam — opening or closing the editor or Jam never stops playback. Click or drag the waveform to seek. Previous and next step through the cards in the order shown (or through Roll History passes while Jam is open).

**Play while rendering.** A new song, or a Jam pass, starts to play while the rest of it is still being made, so you can stop one you do not like without waiting for it. If something else is playing it goes on, and the new song waits with **Play** on its card. You can move about in the part that is already there, and its length is an estimate (~) until it is finished. Turn it off in **Settings**, under **Audio, Takes & Stems**. A recorded voice and vocal harmony are added at the end, so you hear them once the song is finished.

**Jump to what is playing.** Clicking the title link at the bottom left always takes you straight to the currently playing take in its space (closing Jam or the editor if open) — or re-opens the Jam page where it was created when a Jam pass is playing. While audio is playing, the link pulses gently to indicate it is clickable.

**Loop a part.** Press **A–B** at the start of a part, such as a chorus, and again at its end: the part is shaded on the waveform and plays round and round. Press **A–B** once more to let it go. Another take starts with no part set.

**C, J and A.** Once a take is chosen, **C**, **J** and **A** show beside **?**, **M** and **V** at the bottom left: **C** toggles a live beat-tracked woodblock click over playback (following the audio's real beat timing on the CPU, with **Click track volume** from 20% to 200% in Settings under Audio, Takes & Stems), **J** opens the take in Jam and **A** in its Artwork studio, as the keys do. **C** is lit while the click is on, **J** when the take has Jam passes, **A** when it has a picture.

**How the click sounds.** Every click sounds the same. **Click track accents**, in the same Settings group, gives each bar's first beat a higher click; the bars are found without knowing the time signature, so they can fall in the wrong place. **Clicks per beat** set to two adds a click halfway between each pair of beats, for a slow song or a beat found at half speed. Both apply to a saved click track too.

**Fade out the end.** When a take stops abruptly, press the fade button at the far right of the player: the take fades out over its last seconds, at the length set in Settings → Audio, Takes & Stems (**End fade length**). It opens a small pop-up to change the length, or untick **Fade out** to turn it off. Each take keeps its own. Nothing is written to the take's audio: you hear the fade as it plays, and a file saved as FLAC, WAV, MP3, video or for a DAW has it.

| Key | Does |
|---|---|
| Space | play or pause |
| Left, Right | back or forward five seconds |
| Shift+Left, Shift+Right | the previous or next take; in the Playlists view, the playlist's previous or next song; in Jam, the previous or next pass in Roll History |
| Up, Down | volume |

The system media keys work too. The take's own keys are under [Hot keys](#hot-keys).

### The Audio Visualizer and Synced Lyrics {#the-audio-visualizer-and-synced-lyrics}

Press **Visualizer** on the transport bar (or press **V**) to launch the full-screen visualizer stage.

The stage renders real-time audio visualizations synchronized with playback:

- **Visualizer Modes:** Choose from twelve distinct visualizer engines from the top toolbar:
  - *Yeufonic:* The mark itself, breathing — the tile glowing with the bass and expanding on the beat, each fork arm a meter with its own half of the spectrum, and the green dot flaring on the beat.
  - *Waveform Ribbon:* Floating harmonic dual-ribbon reactive waves.
  - *Aurora Borealis:* Undulating curtains of ethereal northern lights reacting to mid and high frequencies.
  - *Cosmic Nebula:* Starfield and swirling interstellar particle nebula pulsing to the beat.
  - *Kaleidoscope:* Radial geometric symmetries pulsing with musical tempo.
  - *Neon Grid:* Retro-futuristic synthwave perspective wireframe plane undulating to basslines.
  - *Liquid Warp:* Fluid harmonic wave displacement surface.
  - *Particle Swarm:* Gravitational particle clusters that scatter on percussive hits.
  - *Hi-Fi Spectrum Bars:* Multi-band equalizer spectrum analyzer with physical floating peak decay caps.
  - *Artwork:* The take's picture, large, with its title under it, over a soft copy of itself that moves with the music. A take with no picture shows the Yeufonic scene until one is made.
  - *Video:* The take's [music video](#music-videos), where it has one. A bar under it shows how far it has played; click it to jump there.
  - *None:* The take's picture alone, still, on a dark ground, or the Yeufonic mark where it has none. Nothing moves, for a computer that struggles with the other scenes.
- **Behind the scenes:** the Artwork, Yeufonic, Mandala, Grid, Liquid and Bars scenes play over the take's picture, softly moving with the music, where the take has one. Something can move over it too, in the picture's own colors: *Breath* (the picture alone), *Light rays* turning from the middle, *Ripples* sent out on the beat, *Drifting color*, *Depth* (more copies of the picture turning against each other) or a *Spectrum halo*. Each scene starts with its own (drifting color behind Artwork, the halo behind Mandala, rays behind Grid, ripples behind Liquid, the picture alone behind Yeufonic and Bars); press **B** to step through them, and the scene keeps your choice.
- **The waveform:** under the Yeufonic and Artwork scenes, the take's waveform shows how far the song has played; click it to jump there.
- **Album Artwork & Vinyl Dynamics:** Displays the take's Hipgnosis-style album cover in an interactive 3D sleeve that tilts and orbits with pointer movement. A realistic vinyl record spins at 33⅓ RPM and slides out of the sleeve on bass hits, accompanied by holographic sheen and beat-reactive shockwave rings. Cycle modes with the **Artwork** button: *Sleeve*, *Aura* (ambient blurred background), or *Off*.
- **A new picture:** clicking the picture button at the top right, in every scene, opens a menu with the same three choices as full view (**Make a new picture**, **Make a new picture with a new prompt**, and **Use the default background**). It shows live status while generating, pulses until the new picture takes over, works in fullscreen, and immediately clears the artwork when reset to the default background.
- **Lyrics Display:** Press **Shift+L** or click **Lyrics** to toggle the independent, scrollable lyrics panel. Drag it by the bar at its top to move it out of the way; it stays where you put it, and a double-click on the bar puts it back.
- **Mini Player Ribbon:** While the full visualizer is closed, a reactive mini dual-wave visualizer ribbon plays inside the bottom transport bar. It can be toggled in **Settings → Appearance**.
- **Mastering Rack in the Visualizer:** Press **M** at any time inside the Visualizer to open or close the Mastering Rack over the stage; pressing **Escape** closes the rack before closing the Visualizer.
- **Karaoke visualizer and synced lyrics panel:** choose **Karaoke** in the top toolbar for a 3-line rolling sing-along stage with smooth whole-line fade-in and fade-out highlighting, a paced active-line progress bar, and 4-dot vocal entry countdowns. It works on both karaoke backing tracks and normal rendered songs or covers with vocals. Click **Sync to audio** in the top-right bar (or on the Edit page Lyrics bar) to force-align lyrics directly to the vocal waveform across 1,130+ languages (asking first before downloading the 1.2 GB MMS-FA model if not yet installed); if a take has lyrics and a score without synced timings yet, an in-place **Match lyrics** button aligns them in the background. When a guide vocal exists (from a stem-promoted karaoke take, an `instruments` stem audition, or a karaoke cover's source vocal), a **Guide vocal** toggle appears in the top-right bar with a hover mixing-desk balance fader (defaults to 33%, double-click to reset) to blend the original vocal as a sing-along cue. In all other visualizer scenes, the floating **Lyrics: On** side panel also highlights and scrolls with the singing automatically whenever the take has a timed score or LRC timestamps (clamped inside the window when dragged).

### Playlists & Liked Songs {#playlists-liked-songs}

Click **Playlists** in the top bar to switch to the Playlists view.

- **Two-Column Layout:** The left column lists your playlists alongside the pinned system playlists, **Liked** and, once music videos are set up, **Videos**, with total song counts. The main column displays the active playlist's header (high-resolution artwork, title, description, total songs, and duration) and track table.
- **Automatic Liked Synchronization:** Any take starred in the library across any space automatically appears in the Liked playlist. Removing a star removes it from the Liked playlist.
- **Videos:** Every take with a [music video](#music-videos) is in the **Videos** playlist, which plays the videos themselves. Drag the edge of the picture to make it larger or smaller, and press **V** to carry on in the Visualizer from the same moment.
- **Add to Playlist:** Press **P** or click the **Playlist** icon on any take card to open the playlist picker, toggle membership across playlists, or create a new playlist. Pressing **Escape** closes the picker pane.
- **Interactive Column Sorting & Search:** Click any column header (**Title**, **Duration**, or **Added**) to sort with directional indicators and reverse order on click, and filter tracks with the search box beside **Shuffle**.
- **Jump to Space in Library:** Click any song's title in the playlist track table to immediately flip to the Library view, open the space where that take lives, and highlight its card.
- **Hot Keys in Playlists:** Take-specific hot keys are ignored in the Playlists view to prevent unintentional modifications, except for **M** (Mastering Rack), which operates on the currently playing or loaded track alongside standard transport controls (**Space**, arrows, **?**, and **L**).
- **Continuous Playback & Shuffle:** Click **Play** on the playlist header to listen from track 1, or click **Shuffle** to play in randomized order. Playback advances automatically to the next track in the playlist when each song finishes.

### Desktop windows {#desktop-windows}

Every editor, studio, and utility dialog (Editor, Score Editor, Jam, Artwork Studio, Refine, Recorder, Mastering Rack, Theme Builder, System Logs, Settings, Storage, and more) behaves as a floating desktop window above the persistent player bar:

- **Move and resize:** drag any window by its highlighted top titlebar, or resize it from any of the eight edges and corners. Multi-column workspaces automatically reflow when narrowed.
- **Snap and maximize:** drag a window to the left or right screen edge to snap it to half-width, drag it to the top edge (or double-click its titlebar) to maximize it above the player, and drag a maximized or snapped window away to restore its previous size.
- **Uniform window controls:** every window has three circular buttons in its top-right corner: **Minimize** (amber `-`), **Maximize / Restore** (green `□`), and **Close** (red `×`). Whenever a window has been moved or resized, a small **Reset** icon appears beside them to restore its default placement; positions and sizes are remembered automatically in browser storage.
- **Multi-window switching:** multiple windows (such as **Refine** and the **Mastering Rack**, or the **Editor** and **Score Editor**) can stay open together. Clicking anywhere inside a window brings it to the front, and a left-aligned window switcher bar appears just above the player whenever two or more windows are open or any window is minimized (click a background or minimized tab to bring it forward, or click the active tab to minimize it). Pressing **M**, **R**, **J**, **A**, or **L** (or clicking the matching player bar button) brings an already-open background window to the front first and closes it when pressed again while in front.

### Hot keys {#hot-keys}

On the main page, single keys act on the **chosen take**: the one in the left panel. Click its card to
choose it. Each key does what the button for it does, so a key that would delete asks first, and a take
that cannot do what a key asks (Variations on a take with no score, say) leaves a line in the status
bar saying why.

| Key | Does |
|---|---|
| Space | play or pause |
| Left, Right | back or forward five seconds |
| Shift+Left, Shift+Right | the previous or next take; in the Playlists view, the playlist's previous or next song; in Jam, the previous or next pass in Roll History |
| Up, Down | volume |
| M | open the mastering rack for the take (works in the library, playlists, editor, Jam, and Visualizer); again to close it |
| E | open the take in the editor |
| J | open the take in Jam |
| R | open the take in Refine (brings Refine to the front if open behind another window, or closes it when in front) |
| A | open the take's Artwork studio; again to close it |
| I | the take's details: everything it was made with, in words, with **Copy** |
| N | normalize the take, or undo it if it is normalized |
| V | open or close the Visualizer |
| Shift+V | Variations |
| T | Try more |
| S | star the take, or unstar it |
| P | add the take to a playlist |
| D | delete the take, after asking, as its bin does |
| L | the logs; again to close them |
| Shift+L | the lyrics in the visualizer |
| B | in the visualizer, what moves behind a scene over the take's picture |
| F | toggle fullscreen |
| ? | show or hide the hot keys; again to close |
| Escape | close the window in front: the mastering rack (including over the visualizer or editor), the visualizer, the logs, then the editor or any other window |

The letter keys do nothing while you are typing in a box, while a window is open in front, or with Ctrl,
Alt or the Windows or Command key held, so the browser's own shortcuts (Ctrl+L, Ctrl+S and the rest)
still work. A button's tip names its key, as in **Variations (Shift+V)**. Press **?** at any time to display the list of hot keys.

Both the editor window and Jam share the persistent bottom player: **Space**, the arrow keys, **M** (Mastering Rack, which also works inside the Visualizer), **F** (fullscreen), **V** (Visualizer), **L** (logs) and **?** (hot keys) work there (including with the mastering rack open), while other take-specific letter keys stay on the main page only, and typing in a box is always left alone. In Jam, **Shift+Left / Shift+Right** steps through passes in Roll History, and **0** / **1-9** jump directly to the Seed or Pass #1-#9 when **Sync** is on. With more than nine passes, **Shift+0** to **Shift+9** jump to Pass #10 to #19. The piano roll has keys of its own: see [The Piano Roll](#the-piano-roll).

---

## Settings {#settings}

Press **Yeufonic** in the top left. Settings live on the server, so they follow you to any
browser and survive a rebuild: the output audio format for stems and a take's Save, the
separation model, where stems are written, whether training checkpoints are kept, and how
instrumentals are checked for singing.

### Storage {#storage}

**Settings → Storage** shows where Yeufonic's disk space is going and lets you give some back. Training a
corpus leaves a lot of files that are not needed again: copies made for the engine while songs were analyzed,
the training set (each song written again as lossless FLAC, larger than the original), and the checkpoints
saved along the way. The window lists each of these with its size, **what it is** and **what removing it
costs**, and removes only what you tick, after a last confirmation. **Tick the ones that cost nothing** ticks
the copies that are simply made again when needed.

Songs analyzed from now on keep their separated vocal as FLAC, the same audio in about half the room. The
window can **convert the WAV vocals you already have**: each is converted, checked to decode to exactly the same
audio, and only then is the WAV removed. It runs in the background and can be stopped.

Training checkpoints deserve a second look before they go: each is an entry in the Style LoRA list that you
can pick for new takes, so removing a corpus's checkpoints takes those entries out of the list for good. Its
finished LoRA stays and keeps working. A corpus's training set is different: removing it leaves the LoRA and its
checkpoints in the list, and only training that corpus again needs it.

**Music videos** lists every video of every take, the largest first, with the size of the video and of its shots. Tick the ones you want, or press **Tick the ones not in use**, then **Remove the videos**, or **Remove their shots** to keep the videos themselves. A video still plays without its shots, but they can no longer be changed one by one. A finished video is only removed when you remove it. The list above offers the shots of all finished videos at once, what unfinished ones left behind, and pictures drawn for scenes that no take uses any more.

Your takes, songs, finished LoRAs and models are never listed for removal. Recorded-voice takes' kept pre-mix vocal and backing halves (used by the Mastering Rack's Vocal Bus) can be reclaimed here without affecting your saved takes or vocal-harmony exports. Anything belonging to a corpus that is
training, being exported or being analyzed is shown grayed and cannot be touched until it has finished.

Below that, **Tidy up automatically** chooses what Yeufonic removes for you: the working copies of each song
once its analysis ends (on by default), the training set once a LoRA has trained (off by default; the corpus
then needs **Export** again before it can train again), and the training checkpoints (kept by default).

Docker's own images and build cache are outside Yeufonic and not covered here; `docker system df` shows them.

### The YuE2 model {#the-yue2-model}

YuE2 comes in two sizes, and an install has one: **full quality**, which we recommend, or **low
memory**, a smaller copy for graphics cards with little video memory. **About**, in the same menu,
says which you have. It is chosen when Yeufonic is installed, not here:

- **On Windows**, run the installer again. Its Setup page offers both sizes and marks the ones
  already downloaded. Switching downloads the other the first time and keeps both, so switching back
  downloads nothing.
- **With Docker**, `sh scripts/fetch-models.sh` fetches full quality and
  `sh scripts/fetch-models.sh --int8` the low-memory one. With both files in `models/checkpoints`, the
  app uses full quality unless `YUE2_CHECKPOINT=int8` is set in `.env`.
- **On Linux (native, without Docker)**, run `yeufonic setup` again (or `yeufonic setup --int8` / `--bf16`, or `--cpp-model bf16` with yue2.cpp).

Try low memory if renders are very slow or the engine runs out of GPU memory. Training a LoRA works
on both model sizes. The setting **Low-memory (int8) model training** chooses which: off, training uses
the full-quality model; on, it uses the model the app renders with. It starts on when only the low-memory
model is installed. The README on GitHub has a section, *Choosing a model size*, with what to expect from each.

Yeufonic can also run the **yue2.cpp** engine instead of ComfyUI, for graphics cards with less memory,
chosen when it is set up: on the Windows installer's Setup page, or with Docker by
`sh scripts/fetch-models.sh --cpp`. **About** says which engine is running, and a take's card which engine rendered it. It makes songs, covers and
instrumentals and transcribes recordings, with your style LoRAs; Gemma can draft lyrics and describe pictures
beside it (with Docker, `--gemma`), and FLUX.2 klein draw them (`--pictures`). Training needs the ComfyUI
engine: with yue2.cpp Corpora and training are not offered. The page
[Choosing an engine](https://github.com/yeufonic/yeufonic/blob/main/docs/ENGINES.md) on GitHub has the
whole list, and how to switch.

**Check for a new version** is the one thing here that uses the internet on its own account: every
four hours the app asks yeufonic.com whether a later release is out, and says so with a pill beside the
version in the top right. That pill hands you the installer, or, for a Docker copy, the two commands
that update it. It is one request and nothing else leaves the computer; **Do not check** turns it
off. The menu's **Check for updates** asks then and there whether this is on or off, and answers in
the menu: which version you are on, and whether it is the latest.

When there is a newer one, the menu offers **Get x.y.z**, which downloads the installer on a Windows install or puts the two commands on the clipboard for a Docker copy.


**Theme** sets how the app looks. It changes at once, and each browser remembers it so the page opens in it.

| Theme | Looks |
|---|---|
| **Studio** | The default. A warm dark with amber. |
| **Dark** | The app's own dark look. |
| **Light** | Light panels; the mastering rack's panels are brushed silver, while its knobs, meter windows and readouts keep the dark look of the hardware. |
| **Match the computer** | Follows your system's light or dark, and changes with it. |
| **High contrast** | Black and white, with strong outlines. |

The log window stays dark in every theme, like a terminal, and the mastering rack follows the theme too.

**UI style** sets the look of the editor and the Corpora and Voices pages, with any theme:

- **Studio Slate** (the default) gives each of the editor's three columns a color of its own, and shows Corpora and Voices as cards with a filter box: each corpus with a bar of how many of its songs are included, each voice marked with where it came from (recorded here, a corpus, or imported) and whether it is trained yet.
- **Classic** keeps the app's earlier look.

**Backdrop color**, under Theme, tints the page behind the takes with a color you choose: tick **Tint**, then
move **Hue** round the color wheel and **Strength** from a faint wash to a rich color. The page changes as you
drag, and the choice is kept when you let go. The take cards, the panels and the windows keep their own
colors, and the high contrast theme stays black.

**Custom themes**, under Theme, opens the **Custom Theme Builder**: start from any built-in theme, adjust individual
surface, accent, text, border and play-button colors (including per-color tints, shades and surface gradients), and
preview your changes live across **Main**, **Editor** and **Jam** views matching Slate and Backdrop modes 1:1. Saved
custom themes appear in the Theme picker and can be exported to JSON or imported on another install.

### External LLM {#external-llm}

Yeufonic can write lyric drafts, transcribe recordings, mark song sections, and analyze corpus styles using an external LLM rather than the local Gemma model.

Using an external LLM has two clear benefits:
- **Saves GPU memory:** It avoids loading the Gemma 4 model into GPU VRAM (saving roughly 8 GB of video memory), leaving your graphics card entirely free for YuE2 audio planning and rendering.
- **Richer drafts and analysis:** Larger cloud models often draft more nuanced lyrics and produce detailed style tags for your corpora.

**Recommended provider:** We recommend choosing an external LLM provider that does not have billing applied to the API if that is available to you — **Google Gemini** is a good example to use. Gemini's API (via Google AI Studio) offers a generous free tier with no billing required, supports standard OpenAI-compatible endpoints (`https://generativelanguage.googleapis.com/v1beta/openai/`), and accepts audio directly for recording transcription.

If you use a metered or pay-per-token API (such as paid tiers of OpenAI or Anthropic), analyzing an entire corpus with dozens of songs or generating descriptions for many takes can quickly consume API credits or trigger spending limits. If an external API returns a quota or rate limit error (HTTP 429), Yeufonic displays an alert and lets you switch to local models for the remainder of your session so other jobs continue uninterrupted. Using a provider without billing applied avoids unexpected costs.

**Setting it up:**
1. Open **Yeufonic → Settings → External LLM & Lyrics**.
2. Set **LLM for writing lyrics & style tags** to **External LLM (OpenAI-compatible API)**.
3. Enter your provider's **API URL**, **API Key**, and **Model** (for example, model `gemini-2.5-flash` or `gemini-1.5-flash` with the Google Gemini OpenAI-compatible base URL `https://generativelanguage.googleapis.com/v1beta/openai/`).
4. Click **Test LLM Connection** to verify your credentials.
5. If your chosen model supports audio input (like Gemini), you can also set **Lyrics from a recording** to **External LLM** to have it listen to separated vocals.

---

## Using Yeufonic from an AI agent (MCP) {#using-yeufonic-from-an-ai-agent-mcp}

Yeufonic can act as an **MCP server**. That lets an AI agent on the same computer, such as Claude Code or Cursor, use it for you:
ask for a song, a cover or an instrumental, wait for it, play it, try it another way, give it a picture, put it in a playlist and
tidy the library, all in your own words ("make a one-minute EDM instrumental in the EDM space and play it"). The agent does what the page does, through the same routes, so a take it starts is an
ordinary take in your library.

### Setting it up {#setting-it-up}

1. **Turn it on.** Open Settings and set **MCP server** to **On**. It is off by default, because a request can start work on the GPU.
2. **Connect your agent** to the app's address with `/mcp` on the end: the address you open Yeufonic at, for example
   `http://localhost:8090/mcp`. In Claude Code:

   ```
   claude mcp add --transport http yeufonic http://localhost:8090/mcp
   ```

   Other clients take the same address as an HTTP server. Those that read a settings file usually want something like
   `{"mcpServers": {"yeufonic": {"url": "http://localhost:8090/mcp"}}}`. No login or key is needed.
3. **Ask.** Start your agent from any folder and describe what you want.

**Which address?** It is the address you open Yeufonic at, with `/mcp` on the end.
- **Docker:** `http://localhost:8090/mcp`.
- **The Windows install:** the app's port is in `settings.ini` (`app_port`, 8090 unless you changed it, for instance to run beside
  a Docker copy). With `app_port = 8091` it is `http://localhost:8091/mcp`.
- **Agent in WSL, app on Windows:** this does not connect. The Windows app listens only on Windows' own loopback address, which WSL cannot
  reach (Docker running inside WSL is fine, as it is in WSL too). Run the agent from Windows (PowerShell or the Windows version of
  your agent), or turn on WSL's mirrored networking (`networkingMode=mirrored` under `[wsl2]` in `.wslconfig`, then `wsl --shutdown`),
  which makes `localhost` the same on both sides.

If your agent says the server **needs authentication**, it is almost always because the setting is still Off: turn it on, then
reconnect the agent (in Claude Code, `/mcp`). Reconnect after restarting Yeufonic too, because a restart ends the connection.

### What you can ask for {#what-you-can-ask-for}

| Ask for | What happens |
|---|---|
| "List my latest takes", "show the takes in the EDM space" | Lists takes, newest first, with a short id, when each was made, its length and style |
| "Make a one-minute instrumental in a synthwave style" | Plans and renders an instrumental. A length, a space and a [style LoRA](#style-loras) can be named |
| "Make a song in a folk style with these words" | The same for a song, from the lyrics you give |
| "…with adventurous harmony, a tight interpretation, in F#, at 100 BPM" | Any of a new take's settings by the names the page uses: [Harmony](#harmony), [Plan variety](#plan-variety), the [interpretation](#interpretation), the key and tempo locks, and for a song **Follow this structure exactly** and **Voices follow the cues**. Left unsaid, a new take starts where the page's does: Varied and Wide (Standard for covers) |
| "Write lyrics about a night train, in a spoken feel" | The app's own **Write lyrics**, with its song shapes, lines per section and feels. The agent can also write words itself |
| "Make a cover of *the recording* in a jazz style" | Makes a cover from a recording already in your library. It needs a score (transcribe it in the app first). Without words of your own it uses the words heard in the recording |
| "Which voices do I have?", "sing it in my Night Singer voice, a little deeper" | Lists your recorded voices and makes a song or cover sung in one, or renders a take again in one, with settings of its own for that take (formant, blend, likeness and the rest), as the editor's voice **Settings** do |
| "Add a third above on the choruses", "…and a double on the last one" | **Vocal harmony**: on a finished take, a new take with the voices, the original left as it is; asked for with a new song or cover, or when rendering, added as the take renders. Sections are named as the words name them ("chorus 2"), or by kind for every one |
| "Play it" | Opens the take in your browser, where it plays |
| "Star that one", "call it Sunrise", "move it to the Folk space" | Stars, renames or moves a take |
| "Render it again with a new seed", "stop that" | Renders a take again, or cancels one in progress |
| "Give me a few more like that one" | Renders the take again with new seeds, as several new takes to listen to together |
| "Sing it again", "try it in every interpretation" | **Sing again** (a new voice for the same score) or **Variations** (the same score and seed, performed each way). Variations are kept inside the take, like Try more |
| "Jam on it: a synthwave sound, a bit faster", "make that pass a full song" | **Jam**: a short pass of the take with a new sound, its melody and chords kept, kept in Jam's own space and listed with the other passes; with "a new arrangement", a new plan first; and a pass the person likes made whole as a take in the space, with that pass's seed. Passes made this way do not appear in the Jam window's Roll History |
| "Sing that tune with these words instead" | **New words**: the same melody, key and tempo with other lyrics, as a new take |
| "Make an instrumental of it" | The same score with the tune on an instrument and no singing, as a new take |
| "Write a new plan for it, more lively" | A new plan for a take that has no audio yet (one planned without rendering, or whose plan failed). A take that has audio is left alone: ask for a new take instead |
| "Keep the loose one on its own" | **Take out**: a take kept inside another becomes a take of its own |
| "Give it a picture" | Makes a new picture for the take, as the editor's **Picture** button does, and gives a link that opens it. A picture drawn on this computer waits until no song is being made |
| "Put the best three in a playlist called Road trip" | Makes playlists, lists what is in them, and adds or removes takes. Putting a take in **Liked** stars it |
| "Find me a synthwave style", "save that style as Night drive" | Looks through your saved styles and the built-in ones, and saves a style under a name for the style menu |
| "Make a space called Drafts" | Makes a new space to keep takes in |
| "Transcribe *the recording*" | Transcribes a recording into a score, so a cover can be made from it. It leaves a recording that already has a score alone unless asked |
| "Split that into vocals and instruments" | Separates a finished take into its parts (four, six, or just vocals and instruments) and gives you a link to each file and one to the whole set as a zip |
| "Save that take's recipe", "…and the take with it as an MP3 zip" | Gives the take's recipe (what made it, not its audio) to show, change or keep as a file, with links to download it alone or with the audio as one zip |
| "Import *Night Ferry.yeufonic.json* into Drafts and render it" | A new take from a take file, holding the plan, rendered when you ask. It says which LoRAs named in the file are not installed, and when a cover came in as a song |
| "Import it again in a dream pop style, same score and seed" | Changes the recipe before importing it, so only what you name is different |
| "Which engine made that take?", "which engine is running?" | Says which engine rendered a take, and which one Yeufonic runs now (ComfyUI or yue2.cpp) |
| "Is Yeufonic busy?" | Says whether the engine is ready, what is running and with what progress, what is waiting, and whether a LoRA is training |
| "Delete that take" | Shows what would go and asks you first; see below |

Making a take takes minutes. The agent starts it and waits, reporting progress, so you can ask for the next thing meanwhile.

### How it can work: an example {#how-it-can-work-an-example}

One conversation, from an idea to a playlist. You talk; the agent picks the tools (the middle column is only there to show what
happens) and tells you what came back.

| You say | The agent | What you get |
|---|---|---|
| "Write lyrics about a lighthouse keeper's last night, folk style, story shape. Then make a song of them in a new space called Coast." | `write_lyrics`, `create_space`, `make_song`, then `wait_for_take` until it is done | The words, titled *The Last Light*, shown to you; a space called Coast; a song planned and rendered there, with progress as it goes |
| "Play it." | `get_take`, then opens its `listen_url` | It plays in your browser |
| "Good tune. Try it looser and more restless, and give me one with no singing." | `make_variations` with loose and restless, `instrumental_from_take` | Two takes inside the song, and an instrumental beside it |
| "Show me what we have." | `list_takes` in Coast, and with `inside` for the song | A list with a short id for each, so you can say "3f9a" rather than a title |
| "Keep 3f9a on its own, star it and give it a picture." | `take_out`, `star_take`, `make_picture` | The loose one as a take of its own, starred (so in Liked too), with a link to its picture |
| "Put that and the instrumental in a playlist called Coast demos." | `create_playlist`, `add_to_playlist` | A playlist holding the two |
| "Save the style as Coastal folk." | `save_style` | **Coastal folk** in the app's style menu, ready the next time |
| "Now a duet: these words, with [male voice] and [female voice] cues, every section as written." | `make_song` with `follow_structure` (a new plan, because the sections change) | A new song that plans exactly your sections, in order, with each cued line moved to where that voice sings |

Everything it made is in the library as if you had made it in the page: open any take in the editor, master it, or carry on there.
When a step cannot be done, the agent gets the app's own reason ("this take is an instrumental already", "nothing here can draw a
picture") and passes it on, so you hear the same answer the page would give.

### Everything it can do {#everything-it-can-do}

You do not need these names: you ask in your own words and the agent picks. They are here so you can see what exists, and so you can
tell your agent which one you mean.

| Tool | What it does |
|---|---|
| `list_takes` | Lists takes, newest first, optionally only those matching words, in a named space, or starred. Shows a short id |
| `get_take` | One take in full: how it was made, its status, any error and, once it has audio, a link that plays it. Can include the score |
| `wait_for_take` | Waits (up to about a minute at a time) for a take that is being made, and says whether it has finished |
| `make_instrumental` | Plans and renders an instrumental from a style, with a length, a space and a style LoRA if you name them, and sections if you give them |
| `make_song` | The same for a song, from lyrics |
| `make_cover` | A cover from a recording in the library, using its score and, unless you give others, its words |
| `try_more` | Several more takes from an existing one, with new seeds |
| `sing_again` | The same score sung again with a new seed: a new voice, as a new take |
| `make_variations` | The same score and seed in each interpretation named (or all of them), kept inside the take |
| `jam_roll` | A short Jam pass of a take with a new sound, its melody and chords kept (or with a new plan first), kept in Jam's own space; or, from a pass, the whole song with that pass's seed as a take in the space |
| `list_jam_passes` | The passes rolled in Jam, newest first, with the space each Jam came from |
| `new_words` | The same score sung with other lyrics, as a new take |
| `instrumental_from_take` | The same score as an instrumental, as a new take |
| `replan_take` | A new plan for a take with no audio yet, optionally with other Harmony, Plan variety, key or tempo |
| `take_out` | Makes a take kept inside another a take of its own |
| `write_lyrics` | Lyrics from a brief, in a song shape and feel, written as the page's Write lyrics does |
| `render_take` | Renders a planned take, or renders a finished one again (with a new seed if asked) |
| `cancel_take` | Stops a take that is queued or running |
| `make_stems`, `get_stems` | Splits a take into parts, then lists the parts with a link to each and to the whole set as a zip |
| `list_recordings`, `transcribe_recording` | Shows the recordings in the library and whether each has a score; transcribes one that has none |
| `list_style_loras` | The style LoRAs installed, with their trigger words and the strengths saved with them |
| `list_voices` | Your recorded voices, whether each is ready, and its default settings. `make_song`, `make_cover` and `render_take` take one by name, with settings of its own for that take; `get_take` says which voice sang a take |
| `add_vocal_harmony` | Harmony voices on the named sections of a finished take, as a new take. `make_song`, `make_cover` and `render_take` take `vocal_harmony` to add them as the take renders; `get_take` lists a take's sections and the harmony it has |
| `list_spaces`, `move_take`, `create_space` | The spaces and what each holds; moves a take to another; makes a new space |
| `list_playlists`, `create_playlist`, `add_to_playlist`, `remove_from_playlist` | The playlists and the takes in one; makes one; puts takes in or takes them out |
| `make_picture` | A new picture for a take, with a link that opens it. `get_take` gives the link to a take's picture too |
| `list_styles`, `save_style` | Your saved styles and the built-in ones, searched by words; keeps a style under a name |
| `star_take`, `rename_take` | Stars or unstars a take; changes its title |
| `delete_take` | Deletes a take for good, after showing it to you and being told to go ahead |
| `save_take_recipe` | A take's recipe, with links to download it alone or with the audio as one zip, in the format asked |
| `import_take` | A new take from a recipe, in a space if named, ready to render; says which LoRAs are not installed and when a cover came in as a song |
| `status` | Whether the engine is ready, what is running and waiting, and whether a LoRA is training; names the engine it runs (ComfyUI or yue2.cpp) |

### Ideas for using it {#ideas-for-using-it}

- **A batch of ideas, then pick.** "Make five one-minute EDM instrumentals in different styles, in the EDM space." It starts them one after
  another and tells you as each finishes. You listen, then say "star the second and fourth and delete the rest."
- **Iterating on one idea.** "Make an instrumental in a dreamy synth style and play it", then "now the same with more drums", and
  "give me four more like the second one." The agent keeps track of which take is which, so you can talk about them by position or
  by what you said about them.
- **Covers without clicking through.** "Transcribe *the demo*, then make three covers of it: folk, synthwave and jazz." It transcribes
  the recording first if it has no score, then makes the covers in the space you name.
- **Working a LoRA.** "List my style LoRAs, then make an instrumental with the jazz one." The trigger word and the saved strengths are
  handled for you, which is easy to get wrong by hand.
- **Words from the agent, or from the app.** The agent can write the lyrics itself: "Write lyrics about a night train and make a song
  of them in a folk style." Yeufonic only sees the finished words. Or ask for the app's: "use Yeufonic's lyric writer, hip-hop shape,
  spoken feel", which writes them as the page's **Write lyrics** does and hands them back for a song.
- **Same tune, other words.** "Sing that one again with these words for the second verse": `new_words` keeps the melody, key and tempo,
  where a new song from the words would write a new tune.
- **Comparing settings.** "Make the same song twice, once at Familiar and once at Adventurous harmony, with the same seed", then
  "now give the better one every interpretation." Settings are asked for by their names, so you can design a small test in a sentence.
- **Playlists from listening.** "Put every starred take from this week in a playlist called Week 43", or "take the instrumentals out of
  Road trip." Liked is the starred takes, so starring and Liked stay the same list.
- **Stems for a whole set.** "Split my five newest takes into vocals and instruments and give me the links." They queue behind
  one another, and behind any render the GPU is running.
- **Library housekeeping.** "Find the takes with the same title, show me which is newest, and delete the older ones", or "move everything
  I made today into a space called Drafts." It works from ids and asks before deleting.
- **Checking before a long job.** "Is Yeufonic busy?" before you queue a long render or a batch, so you do not queue behind a training run.
- **Part of a bigger task.** Because it is a tool the agent can call, it can sit inside something larger: make a track for a video and
  write the note that goes with it, or build a playlist-sized batch and name the takes to match a list.

The agent cannot hear a take, so it cannot judge how it sounds: you do the listening, and it does the legwork. It is also not a
shortcut round the engine: the GPU still does one job at a time, so a large batch is a long queue.
- **Sharing a take.** "Save my starred take with its recipe as a FLAC zip" gives a file someone else can hear and remake: they ask
  their agent to "import this take file and render it". Or "import it again with the jazz LoRA, the same score and seed", to hear the
  same plan another way.

### Things to know {#things-to-know}

- **Takes can share a title,** so the agent works from a take's **id** and shows a short one (the `short_id` column) when it lists takes.
  You can name a take by the start of its id, four characters or more, as long as only one take begins that way. If two do, it tells you
  and asks for more.
- **Deleting asks twice.** The agent first shows you what it would delete, including any other take with the same title, and deletes
  only after you say yes. A starred take needs you to say so explicitly. A deleted take, with its audio, cannot be got back.
- **Spaces and style LoRAs are named,** not numbered: "in the EDM space", "using the jazz LoRA". A name that matches nothing gets the list of
  what there is, and nothing is created. A LoRA's trigger word is added to the style for you, since a LoRA does very little without it.
- **A new take starts where the page's does:** Harmony at Varied and the Wide interpretation for songs and instrumentals (Standard for covers), unless you name others. On an engine
  without the harmony node it starts at Familiar, as Harmony cannot go higher there.
- **Pictures and lyrics wait their turn.** A picture drawn or described on this computer waits until no song is being made, and lyrics
  written on this computer queue with the other GPU work, so the agent may report "still being made" and look again later.
- **An instrumental is always planned with a structure that has times,** worked out from the length you ask for (about two and a half
  minutes when you do not say). Without times the planner writes plans too long to use. Name your own sections and they are used as given.
- **Only on this computer.** The same host-name and cross-site checks apply as for the page, and there is no login, so turn the setting
  off when you are not using it, and do not expose the port to a network you do not trust.

## System Logs {#system-logs}

The app writes a consolidated, real-time log of every major action — score planning, rendering, audio transcription, stem separation, and LoRA training — tagged with `INFO`, `WARN`, and `ERROR` prefixes.

- **In-Browser Console:** Click the **Logs** button in the topbar (or press **L**) to open a floating, draggable, and resizable console. It stays open without blocking the page, allowing you to queue takes and monitor generation in real time.
- **Standalone Window:** Click **↗ Pop out** in the console header (or navigate directly to `/logs`) to open a dedicated log viewer window.
- **Terminal Tail:** Logs rotate automatically to `data/logs/yeufonic.log` on the host, where you can follow them live:
  ```bash
  tail -f data/logs/yeufonic.log
  ```

## The engine's own page {#the-engine-s-own-page}

The engine is ComfyUI (unless this install runs yue2.cpp, whose page there is a plain test bench), and its own interface is reachable: <http://localhost:8189> with Docker, or
<http://localhost:8188> with the Windows install (the `engine_port` in `settings.ini`). It answers
on this machine only, with no login.

- **It is the same engine and GPU as the app.** A job run there shows in the app's queue as coming
  from outside, and the app's own jobs wait for it.
- **Its History shows every graph the app sent**: the plan, the render and the transcriptions, with
  every setting as the engine received it. It's a useful place to see exactly what a take was made
  from.

---

<a id="native-linux"></a>

## Native Linux {#native-linux}

On a Linux PC with an NVIDIA graphics card (`x86_64`, glibc 2.28 or newer), Yeufonic installs and runs without
Docker or `sudo`. Everything lives in one folder, `~/.local/share/yeufonic`, with the `yeufonic` command in
`~/.local/bin`.

**Install:** download `yeufonic-<version>-linux-x86_64.run` from the
[latest release](https://github.com/yeufonic/yeufonic/releases/latest) and run it. It checks the PC, then asks
which engine, model size and add-ons you want:

```sh
chmod +x yeufonic-<version>-linux-x86_64.run
./yeufonic-<version>-linux-x86_64.run
```

- **Update:** download the newer `.run` and run it the same way. Your library, settings, models and choices are
  kept, and only what changed is downloaded.
- **Change the engine, model size or add-ons:** stop Yeufonic and run `yeufonic setup`. It asks the same
  questions, with your current choices as the answers.
- **Start and stop:** `yeufonic` starts it (Ctrl+C stops it); then open <http://localhost:8090>.
- **Remove:** `yeufonic uninstall`, which offers to keep your library and models.

[linux/README.md](https://github.com/yeufonic/yeufonic/blob/main/linux/README.md) lists every option: for example
`yeufonic setup --engine yue2cpp`, `--cpp-model q6` or `--low-vram` (for a smaller graphics card) makes a change
without the questions, and `yeufonic start -d` runs it in the background.

---

## When something is wrong {#when-something-is-wrong}

**The header says the engine is missing.** The app runs without it and will say so. Renders wait.
Check the engine container is up.

**A song will not end.** Usually too much planner strength. Drop the LoRA's Planner to 0.5. The
length cap will stop it regardless.

**A LoRA seems to do nothing.** Check the trigger word is in the Style, and that the strength you
raised is one the file actually holds — the picker grays out the other.

**A take says *Weak render*.** It came out far quieter than usual all the way through. Some takes
like that are only quiet; others sound thin or distorted. Click the warning to normalize it, which
brings it up to the usual loudness and lights its speaker button blue. If it still sounds wrong, try another
seed, and keep that LoRA's Sound at 0.5 or below. It happens most in covers through a style LoRA
trained here.

**Normalize volume.** Tick it in the editor and each take made while it is ticked is brought to the
usual loudness when it finishes, and its speaker button is lit blue. A take made without it can be
normalized later with that button on its card. The file as rendered is kept beside it, and clicking the
lit button goes back to it. How loud it is made is set in Settings, under *Normalize to*.
Unticked, a take keeps the level it was rendered at.

**An instrumental sang.** See *When an instrumental sings* above. It is a model failure; a new seed
usually fixes it.

**A take will not render again.** Its recording may have been deleted. Covers keep their audio and
score, but cannot be re-rendered from a recording that is gone.

**Nothing plays, but the waveform moves.** Check the volume slider and that a stem is not selected —
the player follows whatever was last clicked.
