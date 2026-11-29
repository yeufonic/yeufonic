/**
 * Rearranging the sections of a score.
 *
 * A transcribed score names each of its sections on a "% name" line, and every section is a block of its
 * own: the voices it plays and its bars follow the line, under a header (tempo, key, voices) that they
 * share. So a section can be moved, copied or taken out by moving the block, and the score that results
 * is still the score of a song. This works on the text only; the page shows the result and the render
 * plays it as it plays any score.
 */
(function (global) {
  'use strict';

  var MARK = /^%[ \t]*([A-Za-z][\w -]*?)[ \t]*$/gm;       // the same lines the section list reads

  // The header, and each section's text from its "%" line up to the next one.
  function parse(abc) {
    var text = String(abc || '');
    var at = [];
    var found;
    MARK.lastIndex = 0;
    while ((found = MARK.exec(text))) { at.push(found.index); }
    if (!at.length) { return { head: text, parts: [], endsWithNewline: /\n$/.test(text) }; }
    var parts = at.map(function (start, i) { return text.slice(start, i + 1 < at.length ? at[i + 1] : text.length); });
    return { head: text.slice(0, at[0]), parts: parts, endsWithNewline: /\n$/.test(text) };
  }

  function build(head, parts, endsWithNewline) {
    var out = head + parts.map(function (part) { return /\n$/.test(part) ? part : part + '\n'; }).join('');
    return endsWithNewline ? out : out.replace(/\n$/, '');
  }

  /**
   * op: { act: 'up' | 'down' | 'copy' | 'remove' | 'move', index, to }; 'move' puts section `index` at position `to`
   * (counted after it has been lifted out, so `to` is where it ends up). Returns the new score, or null when the
   * move cannot be made (off either end, no such section, or the last section left).
   */
  function change(abc, op) {
    var score = parse(abc);
    var parts = score.parts.slice();
    var i = Number(op && op.index);
    if (!parts.length || !(i >= 0 && i < parts.length) || Math.floor(i) !== i) { return null; }
    if (op.act === 'up') {
      if (i === 0) { return null; }
      parts.splice(i - 1, 2, parts[i], parts[i - 1]);
    } else if (op.act === 'down') {
      if (i === parts.length - 1) { return null; }
      parts.splice(i, 2, parts[i + 1], parts[i]);
    } else if (op.act === 'copy') {
      parts.splice(i + 1, 0, parts[i]);
    } else if (op.act === 'move') {
      var to = Number(op.to);
      if (!(to >= 0 && to < parts.length) || Math.floor(to) !== to || to === i) { return null; }
      parts.splice(to, 0, parts.splice(i, 1)[0]);
    } else if (op.act === 'remove') {
      if (parts.length < 2) { return null; }
      parts.splice(i, 1);
    } else {
      return null;
    }
    return build(score.head, parts, score.endsWithNewline);
  }

  /**
   * Whether a score of `total` seconds fits under a cap of `cap` seconds. When it does not, by how much it falls short and
   * the cap that would hold it with a little to spare (the same rule the page uses for a recording: ten seconds, rounded up
   * to ten, and never over the 900 the engine allows).
   */
  function capCheck(total, cap) {
    total = Number(total); cap = Number(cap);
    if (!(total > 0) || !(cap > 0) || total <= cap) { return { over: false }; }
    return { over: true, short: Math.round(total - cap), raiseTo: Math.min(900, Math.ceil((total + 10) / 10) * 10) };
  }

  /**
   * What to tell the person about a cover's words after the sections changed: the words are matched to the sections in
   * order, so an added section needs words, a removed one should lose its, and a moved one should have its words moved.
   * `before` and `after` are how many sections there were. Returns null when nothing changed.
   */
  function wordsNote(before, after, reordered) {
    before = Number(before); after = Number(after);
    if (after > before) {
      return tn(after - before, 'You added {n} section, and the words are matched to the sections in order, so the Words box needs {n} more block of words. Repeating the words of the section you copied works.',
        'You added {n} sections, and the words are matched to the sections in order, so the Words box needs {n} more blocks of words. Repeating the words of the section you copied works.');
    }
    if (after < before) {
      return tn(before - after, 'You took out {n} section, and the words are matched to the sections in order, so take their words out of the Words box too.',
        'You took out {n} sections, and the words are matched to the sections in order, so take their words out of the Words box too.');
    }
    return reordered ? t('You rearranged the sections, and the words are matched to the sections in order, so rearrange their words in the Words box to match.') : null;
  }

  // The notes in a section's Vocal voice, as the page's vocalNotes counts them: a note tied on from the one before is
  // that note held.  Fewer than SUNG makes the section wordless (a stray note a transcription left in an intro).
  var SUNG = 4;
  function vocalNoteCount(part) {
    var voice = null, notes = 0, tied = false;
    String(part || '').split('\n').forEach(function (raw) {
      var line = raw.trim();
      if (line.indexOf('V:') === 0) { voice = line.slice(2).trim().split(/\s+/)[0] || null; return; }
      if (!line || line.charAt(0) === '%' || /^[A-Za-z]:/.test(line) || voice !== 'Vocal') { return; }
      var body = line.replace(/"[^"]*"/g, '').replace(/![^!]*!/g, '').replace(/\[[A-Za-z]:[^\]]*\]/g, '');
      var note = /[_^=]*[A-Ga-g][,']*[0-9\/]*(-?)/g, found;
      while ((found = note.exec(body))) {
        if (!tied) { notes += 1; }
        tied = found[1] === '-';
      }
    });
    return notes;
  }

  // The words as blocks, each from its [Section] line to the next.  A voice cue ([male voice]) is a line within a
  // block, not a block of its own.
  var BLOCK = /^\s*\[([^\]]+)\]\s*$/;
  function wordBlocks(words) {
    var head = [], blocks = [];
    String(words || '').split('\n').forEach(function (line) {
      var tag = BLOCK.exec(line);
      if (tag && !/voice/i.test(tag[1])) { blocks.push([line]); return; }
      (blocks.length ? blocks[blocks.length - 1] : head).push(line);
    });
    return { head: head, blocks: blocks };
  }

  /**
   * The words rearranged as `op` rearranges the score's sections (move, copy, remove, as change() takes), so each
   * section keeps its own words.  The blocks with words are paired in order with the sections that are sung; a block
   * that is only a heading ([Intro], [Bridge] with no lines) is paired in order with the wordless sections when there
   * are as many of each, and otherwise goes with the block of words after it.  Returns null when the words cannot be
   * paired that way (a block of words for every sung section): the note says what to do.
   */
  function changeWords(abc, words, op) {
    var parts = parse(abc).parts;
    var split = wordBlocks(words);
    var hasWords = function (block) { return block.slice(1).some(function (line) { return line.trim() && !BLOCK.test(line); }); };
    if (!parts.length || !split.blocks.length) { return null; }
    var full = [], bare = [];
    split.blocks.forEach(function (block, index) { (hasWords(block) ? full : bare).push(index); });
    var sung = parts.map(function (part) { return vocalNoteCount(part) >= SUNG; });
    var sungCount = sung.filter(Boolean).length;
    if (sungCount !== full.length) { return null; }
    var paired = bare.length === sung.length - sungCount;       // a heading for each wordless section
    // What each section brings with it: a sung one its block of words (and, when headings are not paired, the
    // headings just before that block); a wordless one its heading, when they are paired.
    var withSection = [], nextFull = 0, nextBare = 0, waiting = [];
    var tail = [];
    if (!paired) {
      var owner = {};
      split.blocks.forEach(function (block, index) {
        if (full.indexOf(index) >= 0) { owner[index] = waiting; waiting = []; } else { waiting.push(index); }
      });
      tail = waiting;
      parts.forEach(function (part, i) {
        if (sung[i]) { var w = full[nextFull++]; withSection.push(owner[w].concat([w])); } else { withSection.push([]); }
      });
    } else {
      parts.forEach(function (part, i) { withSection.push(sung[i] ? [full[nextFull++]] : [bare[nextBare++]]); });
    }
    var order = change(parts.map(function (part, i) { return '% s' + i + '\n'; }).join(''), op);   // the same op, on markers
    if (order === null) { return null; }
    var picked = [];
    order.split('\n').filter(Boolean).forEach(function (line) { picked = picked.concat(withSection[Number(line.slice(3))]); });
    picked = picked.concat(tail);
    var trim = function (lines) { var out = lines.slice(); while (out.length && !out[out.length - 1].trim()) { out.pop(); } return out; };
    var head = trim(split.head);
    var text = picked.map(function (index) { return trim(split.blocks[index]).join('\n'); }).join('\n\n');
    return (head.length ? head.join('\n') + '\n\n' : '') + text + (/\n$/.test(words) ? '\n' : '');
  }

  global.ScoreSections = { parse: parse, change: change, capCheck: capCheck, wordsNote: wordsNote, changeWords: changeWords };
  if (typeof module !== 'undefined' && module.exports) { module.exports = global.ScoreSections; }

})(typeof window !== 'undefined' ? window : this);
