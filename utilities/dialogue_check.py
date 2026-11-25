"""
Dialogue check. Reads the project's events and changes nothing.

    python utilities/dialogue_check.py [path to FE8R.ltproj] [output .md] [--breaks "part of an event name"]

It looks for:

  1. Semicolons inside spoken text. A semicolon ends the text, so the rest of the sentence is
     read as the text position and the game crashes when the line is drawn.
  2. if / end and for / endf that do not pair up within an event.
  3. Portraits added, or speakers named, that are not a unit, a portrait or a speaker name used
     anywhere else: usually a typo.
  4. Sentences without a | page break after them (the house style is a | after every . ! or ?).
     Only counted per event, since older dialogue was written before the rule. Give
     --breaks "Talk_Anna_Recruit" (any part of an event name) to list the lines of those events.

Python events (#pyev1) are skipped.
"""
import collections, glob, json, os, re, sys

args = [a for a in sys.argv[1:] if not a.startswith('--')]
proj = args[0] if args else 'FE8R.ltproj'
out_path = args[1] if len(args) > 1 else 'DIALOGUE_CHECK.md'
breaks_for = sys.argv[sys.argv.index('--breaks') + 1] if '--breaks' in sys.argv else None
G = os.path.join(proj, 'game_data')
R = os.path.join(proj, 'resources')

def load_all(kind):
    found = {}
    for path in glob.glob(os.path.join(G, kind, '*.json')):
        for obj in json.loads(open(path, 'rb').read().decode('utf-8')):
            found[obj['nid']] = obj
    return found

units = load_all('units')
unit_names = {u['name'] for u in units.values()}
portraits = {p['nid'] for p in json.load(open(os.path.join(R, 'portraits', 'portraits.json'), encoding='utf-8'))}

SPEAK_FLAGS = {'low_priority', 'hold', 'no_popup', 'fit', 'no_block', 'no_talk', 'no_sound', 'autogray'}
SPEAK_KEYWORDS = ('TextPosition', 'Width', 'StyleNid', 'TextSpeed', 'FontColor', 'FontType', 'DialogBox', 'NumLines',
                  'DrawCursor', 'MessageTail', 'Transparency', 'NameTagBg', 'BoopSound')

def looks_like_text(field):
    """an argument after the text that reads like part of a sentence rather than a setting"""
    f = field.strip()
    if not f or f in SPEAK_FLAGS or f.split('=')[0] in SPEAK_KEYWORDS or '{' in f:
        return False
    words = f.split()
    return len(words) >= 3 or (len(words) >= 2 and f[-1] in '.!?') or (len(f) > 24 and ' ' in f)

events = []
for path in sorted(glob.glob(os.path.join(G, 'events', '*.json'))):
    for event in json.loads(open(path, 'rb').read().decode('utf-8')):
        source = event.get('_source') or []
        first = next((l.strip() for l in source if l.strip()), '')
        if first.startswith('#pyev'):
            continue
        events.append((event['nid'], source))

semicolons, unbalanced, breaks_count, breaks_lines = [], [], collections.Counter(), []
speakers, added = collections.Counter(), collections.Counter()
speaker_where, added_where = {}, {}
spoken = 0

for nid, source in events:
    depth_if = depth_for = 0
    low_if = low_for = 0
    for n, raw in enumerate(source, 1):
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split(';')
        cmd = parts[0]
        if cmd == 'if': depth_if += 1
        elif cmd == 'end':
            depth_if -= 1; low_if = min(low_if, depth_if)
        elif cmd == 'for': depth_for += 1
        elif cmd == 'endf':
            depth_for -= 1; low_for = min(low_for, depth_for)
        elif cmd in ('speak', 's', 'say') and len(parts) >= 3:
            spoken += 1
            speaker, text = parts[1], parts[2]
            bad = [p for p in parts[3:] if looks_like_text(p)]
            if bad:
                semicolons.append((nid, n, speaker, text[-40:], bad[0][:60]))
            if speaker and '{' not in speaker:
                speakers[speaker] += 1; speaker_where.setdefault(speaker, (nid, n))
            missing = len(re.findall(r'[.!?]["\')]? +(?=\S)', text))
            if missing:
                breaks_count[nid] += missing
                if breaks_for and breaks_for.lower() in nid.lower():
                    breaks_lines.append((nid, n, line))
        elif cmd in ('add_portrait', 'multi_add_portrait'):
            names = parts[1::2] if cmd == 'multi_add_portrait' else parts[1:2]
            for name in names:
                if name and '{' not in name and name not in SPEAK_FLAGS and not name.startswith(('mirror', 'immediate', 'low_')):
                    added[name] += 1; added_where.setdefault(name, (nid, n))
    if depth_if or low_if < 0 or depth_for or low_for < 0:
        what = []
        if depth_if > 0: what.append('%d if without an end' % depth_if)
        if depth_if < 0 or low_if < 0: what.append('%d end without an if' % max(-depth_if, -low_if))
        if depth_for > 0: what.append('%d for without an endf' % depth_for)
        if depth_for < 0 or low_for < 0: what.append('%d endf without a for' % max(-depth_for, -low_for))
        unbalanced.append((nid, ', '.join(what)))

known = set(units) | unit_names | portraits
bad_portraits = sorted((name, n, added_where[name]) for name, n in added.items() if name not in known)
# a speaker with no portrait is allowed (Narrator, a voice off screen), so only rare unknown names are listed
odd_speakers = sorted((name, n, speaker_where[name]) for name, n in speakers.items() if name not in known and n <= 2)

L = []
w = L.append
w('# Dialogue check')
w('')
w('Generated by `utilities/dialogue_check.py`. It reads the events and changes nothing. Run it again after editing dialogue.')
w('')
w('| | |')
w('|---|---|')
w('| Events checked (Python events skipped) | %d |' % len(events))
w('| Spoken lines | %d |' % spoken)
w('| Lines with a semicolon inside the text | %d |' % len(semicolons))
w('| Events whose if / end or for / endf do not pair up | %d |' % len(unbalanced))
w('| Portraits added that are not a unit or portrait | %d |' % len(bad_portraits))
w('| Speaker names used once or twice that are not a unit or portrait | %d |' % len(odd_speakers))
w('| Sentences without a page break after them | %d in %d events |' % (sum(breaks_count.values()), len(breaks_count)))
w('')
w('## 1. Semicolons inside spoken text (these crash the game)')
w('')
if semicolons:
    w('| Event | Line | Speaker | Text ends with | Then comes |')
    w('|---|---|---|---|---|')
    for nid, n, speaker, tail, rest in semicolons:
        w('| %s | %d | %s | ...%s | %s |' % (nid, n, speaker, tail.replace('|', '/'), rest.replace('|', '/')))
else:
    w('None.')
w('')
w('## 2. Events whose if / end do not pair up')
w('')
if unbalanced:
    w('| Event | Problem |')
    w('|---|---|')
    for nid, what in unbalanced:
        w('| %s | %s |' % (nid, what))
else:
    w('None.')
w('')
w('## 3. Portraits and speakers that match nothing')
w('')
w('**Portraits added that are not a unit or a portrait** (the engine logs an error and shows nothing):')
w('')
if bad_portraits:
    w('| Name | Times | First seen |')
    w('|---|---|---|')
    for name, n, (nid, line) in bad_portraits:
        w('| %s | %d | %s, line %d |' % (name, n, nid, line))
else:
    w('None.')
w('')
w('**Speaker names used only once or twice that are not a unit or a portrait** (a speaker without a portrait is allowed, so these are only worth a glance for typos):')
w('')
if odd_speakers:
    w('| Name | Times | First seen |')
    w('|---|---|---|')
    for name, n, (nid, line) in odd_speakers:
        w('| %s | %d | %s, line %d |' % (name, n, nid, line))
else:
    w('None.')
w('')
w('## 4. Sentences without a page break')
w('')
w('A `. ` `! ` or `? ` followed by more text in the same page. The 30 events with the most:')
w('')
w('| Event | Sentences without a break |')
w('|---|---|')
for nid, n in breaks_count.most_common(30):
    w('| %s | %d |' % (nid, n))
w('')
if breaks_for:
    w('### Lines in events matching "%s"' % breaks_for)
    w('')
    for nid, n, line in breaks_lines:
        w('- %s, line %d: `%s`' % (nid, n, line.replace('`', "'")[:300]))
    w('')
open(out_path, 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
print('events %d | spoken lines %d | semicolons in text %d | unbalanced events %d | unknown portraits %d | rare unknown speakers %d | sentences without a break %d'
      % (len(events), spoken, len(semicolons), len(unbalanced), len(bad_portraits), len(odd_speakers), sum(breaks_count.values())))
print('report written to', out_path)
