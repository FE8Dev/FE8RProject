"""
Saves the palettes in palettes.json into the project.

    python palette_apply.py <path to FE8R.ltproj> [--dry]

palettes.json:  { "<unit nid>": { "<combat animation nid>": ["rrggbb", ... one per colour slot] } }

For each entry it writes resources/combat_palettes/palette_data/<Animation>_<Unit>.json, adds the
name to .orderkeys, and adds [unit, palette] to that animation's palette list in combat_anims.json.
The slots are those of the animation's GenericBlue palette (slot = row * 8 + column). Running it
again replaces the colours of palettes it made before and adds nothing twice.
"""
import json, os, sys

proj = sys.argv[1]
dry = '--dry' in sys.argv
here = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(proj, 'resources')
P = os.path.join(R, 'combat_palettes', 'palette_data')
spec = json.load(open(os.path.join(here, 'palettes.json')))

def dump(data):
    return json.dumps(data, indent=4).replace('\n', '\r\n').encode('utf-8')

anim_path = os.path.join(R, 'combat_anims', 'combat_anims.json')
raw = open(anim_path, 'rb').read()
anims = json.loads(raw)
assert dump(anims) == raw, 'combat_anims.json would not survive a rewrite'
by_nid = {a['nid']: a for a in anims}
order_path = os.path.join(P, '.orderkeys')
order = json.loads(open(order_path, 'rb').read())

made = changed_anims = 0
for unit, entries in spec.items():
    for anim_nid, colours in entries.items():
        anim = by_nid[anim_nid]
        names = [p[0] for p in anim['palettes']]
        template_nid = anim['palettes'][names.index('GenericBlue')][1] if 'GenericBlue' in names else anim['palettes'][0][1]
        template = json.loads(open(os.path.join(P, template_nid + '.json'), 'rb').read())[0][1]
        slots = sorted((y * 8 + x) for (x, y), _ in template)
        if isinstance(colours, list):
            assert len(colours) > max(slots), '%s %s: %d colours, slots up to %d' % (unit, anim_nid, len(colours), max(slots))
            value = {s: colours[s] for s in slots}
        else:   # {"base": palette nid (default: the generic one), "set": {slot: hex}}
            base_nid = colours.get('base') or template_nid
            base = json.loads(open(os.path.join(P, base_nid + '.json'), 'rb').read())[0][1]
            value = {y * 8 + x: '%02x%02x%02x' % tuple(c) for (x, y), c in base}
            for k, v in colours['set'].items():
                assert int(k) in value, '%s %s: slot %s is not in the palette' % (unit, anim_nid, k)
                value[int(k)] = v
            slots = sorted(value)
        nid = '%s_%s' % (anim_nid, unit)
        data = [[nid, [[[s % 8, s // 8], [int(value[s][i:i + 2], 16) for i in (0, 2, 4)]] for s in slots]]]
        if not dry:
            open(os.path.join(P, nid + '.json'), 'wb').write(dump(data))
        if nid not in order:
            order.append(nid)
        if unit in names:
            assert anim['palettes'][names.index(unit)][1] == nid, '%s already has a %s palette: %s' % (anim_nid, unit, anim['palettes'][names.index(unit)])
        else:
            anim['palettes'].append([unit, nid])
            changed_anims += 1
        made += 1
if not dry:
    open(order_path, 'wb').write(dump(order))
    if changed_anims:
        open(anim_path, 'wb').write(dump(anims))
print('%d palettes %s, %d animations given a new palette entry' % (made, 'checked (dry run)' if dry else 'written', changed_anims))
