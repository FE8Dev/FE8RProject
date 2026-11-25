"""Compares two evo_compare.py outputs: python evo_diff.py old.json new.json"""
import json, sys
O = json.load(open(sys.argv[1])); N = json.load(open(sys.argv[2]))
keys = ('added', 'removed', 'equipped', 'arsenal', 'banners')
all_same = True
for unit in O['results']:
    a, b = O['results'][unit]['steps'], N['results'][unit]['steps']
    am, bm = {s['step']: s for s in a}, {s['step']: s for s in b}
    diffs = [(k, [key for key in keys if am.get(k, {}).get(key) != bm.get(k, {}).get(key)]) for k in sorted(set(am) | set(bm))]
    diffs = [(k, d) for k, d in diffs if d]
    print('%-9s rank-by-rank: %2d steps old, %2d new, %s' % (unit, len(a), len(b), 'IDENTICAL' if not diffs else '%d DIFFER' % len(diffs)))
    for k, d in diffs[:6]:
        all_same = False
        print('     ', k, 'differs in', d)
        for key in d:
            print('         old %s: %s' % (key, am.get(k, {}).get(key)))
            print('         new %s: %s' % (key, bm.get(k, {}).get(key)))
print('RANK-BY-RANK:', 'ALL IDENTICAL' if all_same else 'DIFFERENCES')
print()
print('Jumping straight to the top rank (skipping tiers):')
for unit in O['results']:
    for x, y in zip(O['results'][unit]['jumps'], N['results'][unit]['jumps']):
        if x['arsenal'] != y['arsenal'] or x['equipped'] != y['equipped']:
            print('  %s' % x['step'])
            print('      old arsenal: %s | equipped %s' % (x['arsenal'], x['equipped']))
            print('      new arsenal: %s | equipped %s' % (y['arsenal'], y['equipped']))
def count(d, benign):
    return sum(n for tag, msg, n in d['errors'] if (('not an item that can be equipped' in msg or 'remove_item_from_multiitem' in msg) == benign))
print()
print('errors logged      old: %d   new: %d' % (sum(n for _, _, n in O['errors']), sum(n for _, _, n in N['errors'])))
print('new-event errors:', N['errors'][:8])
