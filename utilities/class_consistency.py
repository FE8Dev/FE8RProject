"""
Class consistency report. Reads the project and changes nothing.

    python utilities/class_consistency.py [path to FE8R.ltproj] [output .md]

Many classes are copies of another class made for one unit (Great_Knight_Seth from Great_Knight).
This groups each base class with its copies and reports how the copies differ from it.

Differences in usable weapon types, promotion links, looks, name and description are what the
copies are for, and are not reported. Differences in gameplay values are sorted into:

  convention     the copy's growth bonus or promotion gains are all zero
  retune         three or more stats of a table differ: tuning done on purpose for that unit
  small          one or two stats of a table differ: a small tweak, or a copy that was missed
                 when the base was changed. These are listed first, as the ones worth a look
  skills / tags  the copy lacks, or adds, a skill or tag
"""
import collections, glob, json, os, sys

proj = sys.argv[1] if len(sys.argv) > 1 else 'FE8R.ltproj'
out_path = sys.argv[2] if len(sys.argv) > 2 else 'CLASS_CONSISTENCY.md'
G = os.path.join(proj, 'game_data')

def load_all(kind):
    found = {}
    for path in glob.glob(os.path.join(G, kind, '*.json')):
        for obj in json.loads(open(path, 'rb').read().decode('utf-8')):
            found[obj['nid']] = obj
    return found

classes = load_all('classes')
units = load_all('units')
levels = load_all('levels')

TABLES = ('bases', 'growths', 'growth_bonus', 'promotion', 'max_stats')
NAMES = {'bases': 'bases', 'growths': 'growths', 'growth_bonus': 'growth bonus', 'promotion': 'promotion gains', 'max_stats': 'stat caps'}

def is_formshift_copy(nid):
    return nid.endswith(('_First', '_Second'))

# --- a copy's base: the longest other class whose nid, plus an underscore, starts the copy's nid
def find_base(nid):
    parts = nid.split('_')
    for n in range(len(parts) - 1, 0, -1):
        candidate = '_'.join(parts[:n])
        if candidate in classes and classes[candidate]['tier'] == classes[nid]['tier']:
            return candidate
    return None

families = collections.defaultdict(list)
formshift_skipped = 0
for nid in sorted(classes):
    if is_formshift_copy(nid):
        formshift_skipped += 1
        continue
    base = find_base(nid)
    if base and not is_formshift_copy(base):
        while find_base(base) and not is_formshift_copy(find_base(base)):
            base = find_base(base)
        families[base].append(nid)

def skill_set(klass):
    return {'%s (level %s)' % (nid, level) for level, nid in klass['learned_skills']}

small, conventions, retunes = [], collections.defaultdict(list), collections.defaultdict(list)
lacks_skill, adds_skill, tag_rows, other_rows = [], [], [], []
details = collections.OrderedDict()
copies_total = copies_differing = 0

for base, copies in sorted(families.items()):
    B = classes[base]
    for copy in copies:
        C = classes[copy]
        copies_total += 1
        notes = []
        siblings = [classes[s] for s in copies if s != copy]
        for table in TABLES:
            diff = {stat: (B[table].get(stat), C[table].get(stat)) for stat in sorted(set(B[table]) | set(C[table]))
                    if B[table].get(stat) != C[table].get(stat)}
            if not diff:
                continue
            text = ', '.join('%s %s -> %s' % (stat, b, c) for stat, (b, c) in diff.items())
            if table in ('growth_bonus', 'promotion') and all(v in (0, None) for v in C[table].values()):
                conventions[table].append(copy)
                notes.append('%s: all zero (base has %s)' % (NAMES[table], ', '.join('%s %s' % (s, b) for s, (b, c) in diff.items())))
            elif len(diff) <= 2:
                # do the family's other copies agree with the base here?
                agree = sum(1 for s in siblings if all(s[table].get(stat) == b for stat, (b, c) in diff.items()))
                small.append((base, copy, NAMES[table], text, agree, len(siblings)))
                notes.append('%s: %s' % (NAMES[table], text))
            else:
                retunes[table].append(copy)
                notes.append('%s: %s' % (NAMES[table], text))
        bs, cs = skill_set(B), skill_set(C)
        if bs != cs:
            gone, new = sorted(bs - cs), sorted(cs - bs)
            if gone:
                lacks_skill.append((base, copy, ', '.join(gone), ', '.join(new)))
            else:
                adds_skill.append((base, copy, ', '.join(new)))
            notes.append('skills: ' + '; '.join(p for p in ('lacks ' + ', '.join(gone) if gone else '', 'adds ' + ', '.join(new) if new else '') if p))
        bt, ct = set(B['tags']), set(C['tags'])
        if bt != ct:
            tag_rows.append((base, copy, ', '.join(sorted(bt - ct)), ', '.join(sorted(ct - bt))))
            notes.append('tags: ' + '; '.join(p for p in ('lacks ' + ', '.join(sorted(bt - ct)) if bt - ct else '', 'adds ' + ', '.join(sorted(ct - bt)) if ct - bt else '') if p))
        for field, label in (('movement_group', 'movement group'), ('max_level', 'max level')):
            if B[field] != C[field]:
                other_rows.append((base, copy, label, B[field], C[field]))
                notes.append('%s: %s -> %s' % (label, B[field], C[field]))
        if notes:
            copies_differing += 1
            details.setdefault(base, []).append((copy, notes))

# --- classes nothing uses
used = set()
for klass in classes.values():
    used.update(klass['turns_into'])
for unit in units.values():
    used.add(unit.get('klass'))
for level in levels.values():
    for unit in level.get('units', []):
        used.add(unit.get('klass'))
text = ''
for kind in ('events', 'skills', 'items'):
    for path in glob.glob(os.path.join(G, kind, '*.json')):
        text += open(path, encoding='utf-8').read()
unused = sorted(nid for nid in classes if nid not in used and ("'%s'" % nid) not in text and ('"%s"' % nid) not in text
                and (';%s;' % nid) not in text and (';%s"' % nid) not in text and (',%s' % nid) not in text)

# --- the report
L = []
w = L.append
w('# Class consistency report')
w('')
w('Generated by `utilities/class_consistency.py`. It reads the project and changes nothing. Run it again after editing classes.')
w('')
w('A "copy" is a class made from another for one unit, such as `Great_Knight_Seth` from `Great_Knight`. '
  'Usable weapon types, promotion links, looks, names and descriptions are what copies are for, so they are not reported here. '
  'Everything below is about gameplay values: bases, growths, growth bonus, promotion gains, stat caps, skills, tags, movement group and max level.')
w('')
w('## Summary')
w('')
w('| | |')
w('|---|---|')
w('| Classes | %d |' % len(classes))
w('| Base classes that have copies | %d |' % len(families))
w('| Copies | %d |' % copies_total)
w('| Copies with the same gameplay values as their base | %d |' % (copies_total - copies_differing))
w('| Copies that differ in some gameplay value | %d |' % copies_differing)
w('| Small differences worth a look (one or two stats of a table) | %d |' % len(small))
w('| Copies lacking a skill their base has | %d |' % len(lacks_skill))
w('| Classes nothing uses | %d |' % len(unused))
w('| Formshift copies left out (ending `_First` or `_Second`) | %d |' % formshift_skipped)
w('')
w('## 1. Small differences worth a look')
w('')
w('One or two stats of a table differ from the base. Each is either a deliberate tweak for that unit or a copy that was missed when the base changed. '
  'The last column says how many of the family\'s other copies still match the base on those stats: where most do, this copy is the odd one out.')
w('')
w('| Base | Copy | Table | Base -> copy | Other copies matching the base |')
w('|---|---|---|---|---|')
for base, copy, table, diff, agree, n in sorted(small, key=lambda r: (r[2], r[0], r[1])):
    w('| %s | %s | %s | %s | %s |' % (base, copy, table, diff, ('%d of %d' % (agree, n)) if n else 'no other copies'))
w('')
w('## 2. Copies lacking a skill their base has')
w('')
w('The copy does not learn something the base class learns. Skills the copy learns instead are in the last column.')
w('')
if lacks_skill:
    w('| Base | Copy | Lacks | Learns instead |')
    w('|---|---|---|---|')
    for base, copy, gone, new in lacks_skill:
        w('| %s | %s | %s | %s |' % (base, copy, gone, new or '-'))
else:
    w('None.')
w('')
w('## 3. Tags, movement group and max level')
w('')
if tag_rows:
    w('| Base | Copy | Lacks tag | Adds tag |')
    w('|---|---|---|---|')
    for base, copy, gone, new in tag_rows:
        w('| %s | %s | %s | %s |' % (base, copy, gone or '-', new or '-'))
    w('')
if other_rows:
    w('| Base | Copy | Value | Base | Copy has |')
    w('|---|---|---|---|---|')
    for base, copy, label, b, c in other_rows:
        w('| %s | %s | %s | %s | %s |' % (base, copy, label, b, c))
    w('')
w('## 4. Conventions and deliberate retunes (for reference)')
w('')
w('**Growth bonus all zero in the copy** (%d): %s' % (len(conventions['growth_bonus']), ', '.join(conventions['growth_bonus']) or 'none'))
w('')
w('**Promotion gains all zero in the copy** (%d): %s' % (len(conventions['promotion']), ', '.join(conventions['promotion']) or 'none'))
w('')
for table in TABLES:
    if retunes[table]:
        w('**%s retuned (three or more stats differ)** (%d): %s' % (NAMES[table].capitalize(), len(retunes[table]), ', '.join(retunes[table])))
        w('')
w('**Copies that only add skills** (%d): %s' % (len(adds_skill), ', '.join('%s (+%s)' % (copy, new) for base, copy, new in adds_skill) or 'none'))
w('')
w('## 5. Every copy that differs, by family')
w('')
for base, rows in details.items():
    w('### %s' % base)
    w('')
    same = [c for c in families[base] if c not in {copy for copy, _ in rows}]
    if same:
        w('Same as the base: %s' % ', '.join(same))
        w('')
    for copy, notes in rows:
        w('- **%s**' % copy)
        for note in notes:
            w('  - %s' % note)
    w('')
w('## 6. Families whose copies all match the base')
w('')
clean = [(base, copies) for base, copies in sorted(families.items()) if base not in details]
w(', '.join('%s (%d)' % (base, len(copies)) for base, copies in clean) or 'None.')
w('')
w('## 7. Classes nothing uses')
w('')
w('Not a promotion target, not a unit\'s starting class, not a level enemy, and not named in any event, skill or item.')
w('')
w(', '.join(unused) or 'None.')
w('')
open(out_path, 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
print('classes %d | families %d | copies %d | differing %d | small differences %d | lacking a skill %d | unused %d'
      % (len(classes), len(families), copies_total, copies_differing, len(small), len(lacks_skill), len(unused)))
print('by table (small):', dict(collections.Counter(r[2] for r in small)))
odd = [r for r in small if r[5] >= 2 and r[4] == r[5]]
print('small differences where every other copy matches the base:', len(odd))
print('report written to', out_path)
