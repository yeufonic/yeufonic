/* The library of sounds: instruments, genres, ways of playing, production and rhythm, to choose from in Jam and, under
   the style box, in Sounds.  Each is a tag of the style, in English as YuE2 reads it, and how strongly it is wanted is a
   word put to it: "subtle harp", "harp", "prominent harp", "lead harp focus".

   Under the style box the box itself is the only record.  Its tags are read into the chips and every click writes the
   box, so what is typed there, a style chosen from the menu and a style YuE2 wrote all show their sounds here. */
(function () {
  'use strict';

  /* The instruments, by family: what is shown is the families, and the instruments of the one that is open. */
  var FAMILIES = [
    ['keys', t('Keys'), ['Acoustic piano', 'Fender Rhodes', 'Wurlitzer', 'Hammond organ', 'Clavinet', 'Pipe organ', 'Harpsichord']],
    ['synths', t('Synths'), ['Analog synth', 'Synth pad', 'Lead synth', 'Supersaw synth', 'Pluck synth', 'Arpeggiated synth',
      'Synth brass', 'Synth bells', 'Chiptune lead', 'Vocoder']],
    ['guitars', t('Guitars'), ['Acoustic guitar', 'Fingerpicked guitar', 'Nylon guitar', 'Clean guitar', 'Distorted guitar',
      '12-string guitar', 'Pedal steel', 'Banjo', 'Mandolin', 'Ukulele']],
    ['bass', t('Bass'), ['Bass guitar', 'Upright bass', 'Funky bass', 'Synth bass', '808 bass', 'Moog bass', 'Acid bass',
      'Reese bass', 'Wobble bass']],
    ['drums', t('Drums'), ['Acoustic drums', 'Punchy drums', 'Brush drums', 'Electronic drums', '808 drums', 'Steel drums',
      'Congas', 'Bongos', 'Cajon', 'Shakers', 'Tambourine', 'Timpani']],
    ['strings', t('Strings'), ['Warm strings', 'Violin', 'Viola', 'Cello', 'String quartet', 'Harp']],
    ['brass', t('Brass'), ['Brass section', 'Trumpet', 'Muted trumpet', 'Trombone', 'French horn', 'Tuba']],
    ['woodwind', t('Woodwind'), ['Saxophone', 'Flute', 'Clarinet', 'Oboe', 'Bassoon', 'Pan flute']],
    ['other', t('Other'), ['Vibraphone', 'Glockenspiel', 'Marimba', 'Accordion', 'Harmonica', 'Sitar', 'Choir']]
  ];

  var PALETTE = {
    inst: FAMILIES.reduce(function (all, family) { return all.concat(family[2]); }, []),
    genre: [
      'Pop', 'Electro-pop', 'Dream pop', 'Chamber pop',
      'Indie rock', 'Classic rock', 'Alternative rock', 'Punk rock', 'Post-rock', 'Shoegaze', 'Metal',
      'Indie folk', 'Folk', 'Country', 'Blues',
      'Jazz', 'Jazz-funk', 'Acid jazz', 'Bossa nova',
      'Soul', 'Neo-soul', 'R&B', 'Funk', 'Disco',
      'Hip-hop', 'Boom bap', 'Lo-fi', 'Trip-hop', 'Trap', 'Synthwave',
      'House', 'Afro house', 'Techno', 'Trance', 'Dubstep', 'Drum and bass', 'Ambient', 'Cinematic', 'Reggae', 'Dub'
    ],
    play: [
      'Arpeggios', 'Strummed chords', 'Fingerpicking', 'Power chords', 'Palm-muted riffs', 'Tremolo picking',
      'Legato lines', 'Staccato notes', 'Pizzicato strings', 'Sustained chords', 'Rhythmic stabs', 'Octave riffs',
      'Slides and bends', 'Guitar solo', 'Call and response', 'Repeating riff',
      'Walking bass', 'Slap bass', 'Rolling bassline', 'Plucked bass', 'Trills', 'Glissando'
    ],
    prod: [
      'Vinyl crackle', 'Tape saturation', 'Lo-fi dust', 'Lo-fi cassette',
      'Warm analog', 'Vintage tube warmth', 'Lush reverb', 'Hall reverb',
      '80s gated reverb', 'Slapback delay', 'Dub delay', 'Chorus shimmer',
      'Atmospheric pads', 'Dreamy haze', 'Wide stereo', 'Sub bass',
      'Crisp studio mix', 'Punchy compression', 'Dry close-mic', 'Live room',
      'Intimate acoustic', 'Clean acoustic mix', 'Raw garage mix', 'Big arena sound'
    ],
    rhythm: [
      'Four-on-the-floor', 'Driving beat', 'Breakbeat', 'Syncopated groove', 'Laid-back groove',
      'Half-time feel', 'Double-time', 'Swing pocket', 'Shuffle beat', 'Waltz 3/4',
      'Rimshot snare', 'Handclaps', 'Finger snaps', 'Minimal percussion'
    ]
  };

  var TABS = [['inst', t('Instruments')], ['play', t('Playing style')], ['genre', t('Genres')], ['prod', t('Production')], ['rhythm', t('Rhythm')]];
  var LEVELS = { 1: t('Subtle'), 2: t('Normal'), 3: t('Prominent'), 4: t('Lead') };
  var OPEN_KEY = 'yue2.soundsOpen';
  var view = { tab: 'inst', query: '', family: '' };

  /* What a tab shows while nothing is searched for.  The instruments are one family's at a time, none while all are shut. */
  function shelf(tab, open) {
    if (tab !== 'inst') { return PALETTE[tab] || []; }
    var family = FAMILIES.filter(function (f) { return f[0] === open; })[0];
    return family ? family[2] : [];
  }

  /* The families as buttons that open and shut; `attrs` is what the page they are on knows a click by. */
  function familiesHtml(open, attrs) {
    return '<div class="sound-families">' + FAMILIES.map(function (family) {
      var on = family[0] === open;
      return '<button type="button" class="sound-family' + (on ? ' open' : '') + '" data-family="' + family[0] + '" aria-expanded="' + on + '"' +
        (attrs ? ' ' + attrs : '') + '>' + esc(family[1]) +
        '<svg class="chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg></button>';
    }).join('') + '</div>';
  }

  /* Which shelf a tag belongs on, by what it names; a genre when nothing says otherwise. */
  function kind(tag) {
    var low = tag.toLowerCase();
    return ['inst', 'rhythm', 'prod', 'play'].filter(function (cat) {
      return PALETTE[cat].some(function (name) { return low.indexOf(name.toLowerCase()) >= 0; });
    })[0] || 'genre';
  }

  function worded(name, level) {
    if (level >= 4) { return 'lead ' + name + ' focus'; }
    return level === 3 ? 'prominent ' + name : (level === 1 ? 'subtle ' + name : name);
  }

  /* A tag of the style as a sound and its strength. */
  function read(tag) {
    var lead = /^lead (.+) focus$/i.exec(tag), some = /^(prominent|subtle) (.+)$/i.exec(tag);
    if (lead) { return { name: lead[1], level: 4 }; }
    if (some) { return { name: some[2], level: some[1].toLowerCase() === 'subtle' ? 1 : 3 }; }
    return { name: tag, level: 2 };
  }

  function tagsOf(text) { return String(text || '').split(',').map(function (x) { return x.trim(); }).filter(Boolean); }

  function same(a, b) { return a.toLowerCase() === b.toLowerCase(); }

  /* `text` with the sound there at this strength, in its place; at its end when it is new, gone when `level` is 0. */
  function written(text, name, level) {
    var found = false;
    var tags = tagsOf(text).reduce(function (all, tag) {
      if (!same(read(tag).name, name)) { return all.concat(tag); }
      if (found || !level) { return all; }
      found = true;
      return all.concat(worded(read(tag).name, level));
    }, []);
    if (!found && level) { tags.push(worded(name.toLowerCase(), level)); }
    return tags.join(', ');
  }

  // --------------------------------------------------------------- the panel under the style box
  function el(id) { return document.getElementById(id); }

  function isOpen() { return Boolean(el('sounds-panel')) && !el('sounds-panel').classList.contains('hidden'); }

  /* What is in the box that is a sound: not the tempo, the key, or the word that wakes a LoRA. */
  function inBox() {
    var triggers = typeof allKnownLoraTriggers === 'function' ? allKnownLoraTriggers().map(function (x) { return x.toLowerCase(); }) : [];
    return tagsOf(el('style').value).filter(function (tag) {
      return !/^\d+\s*bpm$/i.test(tag) && !/^key of /i.test(tag) && triggers.indexOf(tag.toLowerCase()) < 0;
    }).map(read);
  }

  function put(name, level) {
    var box = el('style');
    box.value = written(box.value, name, level);
    box.dispatchEvent(new Event('input', { bubbles: true }));
    syncStylePickerLabel();
  }

  function pipsHtml(level) {
    return [1, 2, 3, 4].map(function (n) { return '<i class="jam-pip' + (n <= level ? ' on' : '') + '"></i>'; }).join('');
  }

  function strength(level) { return t('Strength: {level} (drag left or right)', { level: LEVELS[level] }); }

  function paint() {
    if (!isOpen()) { return; }
    var mine = inBox(), query = view.query.trim().toLowerCase();
    el('sounds-chosen').innerHTML = mine.map(function (sound) {
      return '<span class="jam-part-chip cat-' + kind(sound.name) + '" data-sound="' + esc(sound.name) + '">' +
        '<span class="sound-name" title="' + esc(sound.name) + '">' + esc(sound.name) + '</span>' +
        '<span class="jam-pips" title="' + esc(strength(sound.level)) + '">' + pipsHtml(sound.level) + '</span>' +
        '<button type="button" class="jam-part-x" aria-label="' + esc(t('Remove {name}', { name: sound.name })) + '">&times;</button></span>';
    }).join('') || '<span class="muted small">' + esc(t('Click a sound to add it to the style.')) + '</span>';
    el('sounds-tabs').innerHTML = TABS.map(function (tab) {
      return '<button type="button" class="jam-tab' + (!query && view.tab === tab[0] ? ' active' : '') + '" data-tab="' + tab[0] + '">' + esc(tab[1]) + '</button>';
    }).join('');
    var names = query
      ? Object.keys(PALETTE).reduce(function (all, cat) { return all.concat(PALETTE[cat]); }, [])
          .filter(function (name) { return name.toLowerCase().indexOf(query) >= 0; })
      : shelf(view.tab, view.family);
    var families = !query && view.tab === 'inst' ? familiesHtml(view.family) : '';
    el('sounds-list').innerHTML = families + (names.map(function (name) {
      var on = mine.some(function (sound) { return same(sound.name, name); });
      return '<button type="button" class="jam-pick-chip' + (on ? ' added' : '') + '" data-add="' + esc(name) + '" aria-pressed="' + on + '">' +
        (on ? '\u2713 ' : '+ ') + esc(name) + '</button>';
    }).join('') || (query ? '<button type="button" class="jam-pick-chip custom" data-add="' + esc(view.query.trim()) + '">' +
      esc(t('+ Add \u201C{text}\u201D', { text: view.query.trim() })) + '</button>' : ''));
  }

  function toggle(on) {
    el('sounds-panel').classList.toggle('hidden', !on);
    el('style-sounds').classList.toggle('active', on);
    el('style-sounds').setAttribute('aria-expanded', String(on));
    try { localStorage.setItem(OPEN_KEY, on ? '1' : '0'); } catch (err) { /* private mode */ }
    paint();
  }

  /* The bars of a chip, dragged or clicked: the box follows as they move. */
  function drag(pips, event) {
    event.preventDefault();
    var name = pips.parentElement.dataset.sound, rect = pips.getBoundingClientRect(), level = 0;
    pips.classList.add('dragging');
    var to = function (e) {
      var part = (e.clientX - rect.left) / Math.max(1, rect.width);
      var next = part <= 0.12 ? 1 : Math.max(1, Math.min(4, Math.ceil(part * 4)));
      if (next === level) { return; }
      level = next;
      pips.innerHTML = pipsHtml(level);
      pips.title = strength(level);
    };
    var done = function () {
      window.removeEventListener('pointermove', to);
      window.removeEventListener('pointerup', done);
      window.removeEventListener('pointercancel', done);
      put(name, level);
    };
    window.addEventListener('pointermove', to);
    window.addEventListener('pointerup', done);
    window.addEventListener('pointercancel', done);
    to(event);
  }

  function wire() {
    if (!el('style-sounds') || !el('sounds-panel')) { return; }        // a page from before this
    el('style-sounds').addEventListener('click', function () { toggle(!isOpen()); });
    el('style').addEventListener('input', paint);
    el('sounds-search').addEventListener('input', function () { view.query = this.value; paint(); });
    el('sounds-search').addEventListener('keydown', function (e) {
      if (e.key !== 'Enter' || !view.query.trim()) { return; }
      e.preventDefault();
      var typed = view.query.trim();
      view.query = this.value = '';
      put(typed, 2);
    });
    el('sounds-panel').addEventListener('pointerdown', function (e) {
      var pips = e.target.closest('.jam-pips');
      if (pips) { drag(pips, e); }
    });
    el('sounds-panel').addEventListener('click', function (e) {
      var button = e.target.closest('button');
      if (!button) { return; }
      if (button.dataset.tab) { view.tab = button.dataset.tab; view.query = el('sounds-search').value = ''; paint(); }
      else if (button.dataset.family) { view.family = view.family === button.dataset.family ? '' : button.dataset.family; paint(); }
      else if (button.classList.contains('jam-part-x')) { put(button.parentElement.dataset.sound, 0); }
      else if (button.dataset.add) { put(button.dataset.add, button.classList.contains('added') ? 0 : 2); }
    });
    var was = null;
    try { was = localStorage.getItem(OPEN_KEY); } catch (err) { /* private mode */ }
    if (was === '1') { toggle(true); }
  }

  window.Sounds = { palette: PALETTE, shelf: shelf, familiesHtml: familiesHtml, tabs: TABS, levels: LEVELS, kind: kind, worded: worded, read: read, written: written, paint: paint, wire: wire };
})();
