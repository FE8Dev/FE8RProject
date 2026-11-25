"""
Recruitable unit check. Reads the project and changes nothing.

    python utilities/unit_check.py [path to FE8R.ltproj] [output .md] [unit nid ...]

With no units named it checks every unit in the "Dragon Gate" category. For each unit it checks
everything a community unit needs before it works in game:

  portrait        the unit's portrait is registered and its file exists
  weapon          a starting weapon the unit can use at its starting rank and class
  items, skills   every starting item, arsenal weapon and learned skill exists
  pair force      has the Pair_Force skill
  classes         every class in the promotion tree exists, with a map sprite and a combat animation
  palettes        each of those animations has a palette named for the unit
  recruit         in Anna's list, with a branch that loads the unit, in the Eirika and Ephraim events
  training        in the "Train with who?" list
  promotion       a promotion line for every class the unit can promote into
  evolution       a weapon evolution block, and every item it names exists
  dialogue        no semicolon inside the unit's spoken lines (that crashes the game)
  debug level     placed in DEBUG_1
"""
import collections, glob, json, os, re, sys

args = sys.argv[1:]
proj = args[0] if args else 'FE8R.ltproj'
out_path = args[1] if len(args) > 1 else 'UNIT_CHECK.md'
wanted = args[2:]
G = os.path.join(proj, 'game_data')
R = os.path.join(proj, 'resources')

def read(path):
    return json.loads(open(path, 'rb').read().decode('utf-8'))

def load_all(kind):
    found = {}
    for path in glob.glob(os.path.join(G, kind, '*.json')):
        for obj in read(path):
            found[obj['nid']] = obj
    return found

units, classes, items, skills, levels = (load_all(k) for k in ('units', 'classes', 'items', 'skills', 'levels'))
category = read(os.path.join(G, 'units.category.json'))
portraits = {p['nid'] for p in read(os.path.join(R, 'portraits', 'portraits.json'))}
map_sprites = set(read(os.path.join(R, 'map_sprites', 'map_sprites.json')))
anims = {a['nid']: [p[0] for p in a['palettes']] for a in read(os.path.join(R, 'combat_anims', 'combat_anims.json'))}
ranks = {r['rank']: r['requirement'] for r in read(os.path.join(G, 'weapon_ranks.json'))}

def event(nid):
    for path in glob.glob(os.path.join(G, 'events', '*.json')):
        for e in read(path):
            if e['nid'] == nid:
                return e.get('_source') or []
    return []

RECRUIT = {'Eirika': event('Dragons_Gate_Eirika Talk_Anna_Recruit'), 'Ephraim': event('Dragons_Gate_Ephraim Talk_Anna_Recruit')}
TRAINING = event('Global Training_DG')
PROMOTION = event('Global GenericPostPromotion')
EVOLUTION = event('Global WeaponEvolution')
# Since the engine upgrade the tiers are a table in custom_components/weapon_evolution_data.py; the event is 5 lines
_evo_table = os.path.join(proj, 'resources', 'custom_components', 'weapon_evolution_data.py')
CHAINS = __import__('runpy').run_path(_evo_table)['CHAINS'] if os.path.exists(_evo_table) else None
DEBUG_UNITS = {u['nid'] for u in levels.get('DEBUG_1', {}).get('units', [])}
SPEAK_FLAGS = {'low_priority', 'hold', 'no_popup', 'fit', 'no_block', 'no_talk', 'no_sound', 'autogray'}

def component(item, name):
    for c in item['components']:
        if c[0] == name:
            return c[1]
    return None

def tree(klass):
    seen, todo = [], [klass]
    while todo:
        k = todo.pop(0)
        if k in seen:
            continue
        seen.append(k)
        todo += classes[k]['turns_into'] if k in classes else []
    return seen

def block(source, pattern):
    """lines of the branch that starts at the first line matching pattern, up to the next branch at that indent"""
    for i, line in enumerate(source):
        if re.search(pattern, line):
            indent = len(line) - len(line.lstrip())
            j = i + 1
            while j < len(source):
                l = source[j]
                if l.strip() and len(l) - len(l.lstrip()) <= indent and l.strip().split(';')[0] in ('elif', 'else', 'end', 'if'):
                    break
                j += 1
            return source[i:j]
    return []

def stray_semicolon(lines):
    bad = []
    for line in lines:
        parts = line.strip().split(';')
        if parts[0] in ('speak', 's', 'say') and len(parts) > 3:
            for p in parts[3:]:
                f = p.strip()
                if f and f not in SPEAK_FLAGS and '=' not in f and '{' not in f and (len(f.split()) >= 3 or (len(f) > 24 and ' ' in f)):
                    bad.append(parts[2][-30:] + ';' + f[:30])
    return bad

CHECKS = ['portrait', 'weapon', 'items, skills', 'pair force', 'classes', 'palettes', 'recruit', 'training', 'promotion',
          'evolution', 'dialogue', 'debug level']

def check(nid):
    u = units[nid]
    r = collections.OrderedDict((c, []) for c in CHECKS)   # check -> list of problems
    # portrait
    p = u.get('portrait_nid')
    if not p: r['portrait'].append('no portrait set')
    elif p not in portraits: r['portrait'].append('portrait "%s" is not registered' % p)
    elif not os.path.exists(os.path.join(R, 'portraits', p + '.png')): r['portrait'].append('portrait file "%s.png" is missing' % p)
    # items and starting weapon
    base = u['klass']
    usable_types = {w for w, v in classes.get(base, {}).get('wexp_gain', {}).items() if v[0]}
    weapons, can_use = [], []
    def look(item_nid):
        if item_nid not in items:
            r['items, skills'].append('item %s does not exist' % item_nid); return
        it = items[item_nid]
        for sub in component(it, 'multi_item') or []:
            look(sub)
        wtype = component(it, 'weapon_type')
        if wtype and component(it, 'damage') is not None:
            weapons.append(item_nid)
            need = ranks.get(component(it, 'weapon_rank'), 0)
            have = u['wexp_gain'].get(wtype, [False, 0])[1]
            prf = component(it, 'prf_unit')
            if wtype in usable_types and have >= need and (not prf or nid in prf):
                can_use.append(item_nid)
    for entry in u['starting_items']:
        look(entry[0])
    if not weapons: r['weapon'].append('no starting weapon')
    elif not can_use:
        w = items[weapons[0]]; wtype = component(w, 'weapon_type')
        need = ranks.get(component(w, 'weapon_rank'), 0); have = u['wexp_gain'].get(wtype, [False, 0])[1]
        why = []
        if wtype not in usable_types: why.append('%s cannot use %s' % (base, wtype))
        if have < need: why.append('needs %s rank %s (%d) and the unit has %d' % (wtype, component(w, 'weapon_rank'), need, have))
        if component(w, 'prf_unit') and nid not in component(w, 'prf_unit'): why.append('it is locked to %s' % ', '.join(component(w, 'prf_unit')))
        r['weapon'].append('cannot use %s: %s' % (weapons[0], '; '.join(why) or 'unknown reason'))
    for level, skill in u['learned_skills']:
        if skill not in skills: r['items, skills'].append('skill %s does not exist' % skill)
    # affinity
    if 'Pair_Force' in skills and not any(s[1] == 'Pair_Force' for s in u['learned_skills']):
        r['pair force'].append('lacks the Pair_Force skill')
    # classes, palettes
    t = tree(base)
    no_palette = []
    for k in t:
        if k not in classes:
            r['classes'].append('class %s does not exist' % k); continue
        c = classes[k]
        if c['map_sprite_nid'] not in map_sprites: r['classes'].append('%s: map sprite "%s" missing' % (k, c['map_sprite_nid']))
        a = c['combat_anim_nid']
        if not a or a not in anims: r['classes'].append('%s: no combat animation' % k)
        elif nid not in anims[a] and u['name'] not in anims[a]: no_palette.append(k)
        for level, skill in c['learned_skills']:
            if skill not in skills: r['classes'].append('%s: skill %s does not exist' % (k, skill))
    if no_palette:
        r['palettes'].append('%d of %d classes have no palette: %s' % (len(no_palette), len(t), ', '.join(no_palette[:6]) + (' ...' if len(no_palette) > 6 else '')))
    # recruitment
    spoken = []
    for lord, source in RECRUIT.items():
        choice = next((l for l in source if l.strip().startswith('choice;NewRecruit;')), '')
        if not re.search(r'[;,]%s\|' % re.escape(nid), choice):
            r['recruit'].append("not in Anna's list (%s)" % lord)
        b = block(source, r"NewRecruit'\] == '%s'" % re.escape(nid))
        if not b:
            r['recruit'].append('no recruitment branch (%s)' % lord)
        else:
            if not any(l.strip().startswith('load_unit;%s;' % nid) for l in b): r['recruit'].append('branch never loads the unit (%s)' % lord)
            if not any(re.match(r'\s*game_var;\w+Recruited;True', l) for l in b): r['recruit'].append('branch never sets a ...Recruited variable (%s)' % lord)
            spoken += b
    # training
    tl = next((l for l in TRAINING if 'choice;TrainDGUnit;' in l), '')
    if not re.search(r'[;,]%s\|' % re.escape(nid), tl): r['training'].append('not in the "Train with who?" list')
    # promotion dialogue
    pb = block(PROMOTION, r"^\s*(if|elif);unit\.nid == '%s'" % re.escape(nid))
    named = set(re.findall(r"unit\.klass == '(\w+)'", '\n'.join(pb)))
    silent = [k for k in t[1:] if k not in named]
    if len(t) > 1 and not pb: r['promotion'].append('no promotion dialogue at all')
    elif silent: r['promotion'].append('no line for: ' + ', '.join(silent))
    extra = sorted(named - set(t))
    if extra: r['promotion'].append('lines for classes not in the tree: ' + ', '.join(extra[:5]))
    spoken += pb
    # weapon evolution
    eb = block(EVOLUTION, r"^\s*(if|elif);unit\.nid == '%s'" % re.escape(nid))
    multi = [e[0] for e in u['starting_items'] if e[0] in items and component(items[e[0]], 'multi_item') is not None]
    if CHAINS is not None:
        tiers = CHAINS.get(nid)
        if not tiers:
            if multi: r['evolution'].append('has an arsenal but no entry in the weapon evolution table')
        else:
            for home, item_nid in sorted({pair for t in tiers for pair in t['adds'] + t['removes']}):
                if item_nid not in items: r['evolution'].append('names item %s, which does not exist' % item_nid)
            for arsenal in sorted({home for t in tiers for home, _ in t['adds']}):
                if arsenal not in multi: r['evolution'].append('adds to %s, which the unit does not start with' % arsenal)
    elif not eb:
        if multi: r['evolution'].append('has an arsenal but no weapon evolution block')
    else:
        text = '\n'.join(eb)
        for item_nid in sorted(set(re.findall(r"add_item_to_multiitem;%s;\w+;(\w+)" % re.escape(nid), text)) |
                               set(re.findall(r"remove_item_from_multiitem;%s;\w+;(\w+)" % re.escape(nid), text))):
            if item_nid not in items: r['evolution'].append('names item %s, which does not exist' % item_nid)
        for arsenal in sorted(set(re.findall(r"add_item_to_multiitem;%s;(\w+);" % re.escape(nid), text))):
            if arsenal not in multi: r['evolution'].append('adds to %s, which the unit does not start with' % arsenal)
    # dialogue
    for bad in stray_semicolon(spoken): r['dialogue'].append('semicolon in text: ...%s' % bad)
    # debug level
    if DEBUG_UNITS and nid not in DEBUG_UNITS: r['debug level'].append('not placed in DEBUG_1')
    return r, t

if not wanted:
    wanted = sorted(n for n in units if category.get(n) == 'Dragon Gate')
missing = [n for n in wanted if n not in units]
results = collections.OrderedDict((n, check(n)) for n in wanted if n in units)

L = []
w = L.append
w('# Recruitable unit check')
w('')
w('Generated by `utilities/unit_check.py`. It reads the project and changes nothing. Run it again after adding or editing a unit, '
  'or name units to check only those: `python utilities/unit_check.py FE8R.ltproj UNIT_CHECK.md Zoro Karu`.')
w('')
if missing:
    w('**Not units in the project:** %s' % ', '.join(missing)); w('')
clean = [n for n, (r, t) in results.items() if not any(r.values())]
w('%d units checked, %d with nothing to fix.' % (len(results), len(clean)))
w('')
w('## Overview')
w('')
w('A dash means the check passed; a number is how many problems it found.')
w('')
w('| Unit | ' + ' | '.join(CHECKS) + ' |')
w('|---|' + '---|' * len(CHECKS))
for n, (r, t) in results.items():
    w('| %s | %s |' % (n, ' | '.join(str(len(v)) if v else '-' for v in r.values())))
w('')
w('## What to fix')
w('')
for n, (r, t) in results.items():
    if not any(r.values()):
        continue
    w('### %s' % n)
    w('')
    for name, problems in r.items():
        for problem in problems:
            w('- **%s**: %s' % (name, problem))
    w('')
if clean:
    w('## Nothing to fix')
    w('')
    w(', '.join(clean))
    w('')
open(out_path, 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
totals = collections.Counter()
for n, (r, t) in results.items():
    for name, problems in r.items():
        if problems: totals[name] += 1
print('%d units checked | %d clean | units failing each check: %s' % (len(results), len(clean), dict(totals)))
print('report written to', out_path)
