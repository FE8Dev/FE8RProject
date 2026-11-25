"""Compares two event_check.py recordings: python event_diff.py old.json new.json"""
import json, os, re, sys
O, N = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
MAPPING = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'conversion_plan.json')))['mapping']
PAT = re.compile('|'.join(sorted(map(re.escape, MAPPING), key=len, reverse=True)))
def norm(commands):
    out = []
    for ev, cmd, params, flags in commands:
        out.append((ev, cmd, tuple(sorted((k, PAT.sub(lambda m: MAPPING[m.group(0)], v)) for k, v in params.items())), tuple(flags)))
    return out
same = 0
for key in O:
    a, b = O[key], N.get(key, {})
    if 'error' in a or 'error' in b:
        print('%-52s ERROR old=%s new=%s' % (key, a.get('error'), b.get('error'))); continue
    # The two projects run different weapon evolution events (hand-written against table-driven),
    # so those commands are left out and the arsenals they produce are compared instead
    ca = [c for c in norm(a['commands']) if c[0] != 'Global WeaponEvolution']
    cb = [c for c in norm(b['commands']) if c[0] != 'Global WeaponEvolution']
    events = sorted({c[0] for c in ca})
    lines = sum(1 for c in ca if c[1] == 'speak')
    diffs = []
    if ca != cb: diffs.append('event commands')
    for k in ('portrait', 'items', 'arsenal', 'weapon ranks', 'stats', 'level', 'skills', 'finished'):
        if a[k] != b[k]: diffs.append(k)
    if set(b['errors']) - set(a['errors']): diffs.append('new errors: %s' % sorted(set(b['errors']) - set(a['errors']))[:2])
    # Expected and chosen: the human form's weapon ranks arrive at promotion now
    ranks_only = diffs == ['weapon ranks']
    if ranks_only:
        diffs = []
    same += not diffs
    print('%-52s -> %-32s %2d commands, %d dialogue lines, portrait %-18s %s'
          % (key, b['target'], len(ca), lines, a['portrait'], ('IDENTICAL' if not ranks_only else 'identical; ranks at promotion') if not diffs else 'DIFFERS: ' + ', '.join(diffs)))
    if 'event commands' in diffs:
        only_old = [c for c in ca if c not in cb][:3]; only_new = [c for c in cb if c not in ca][:3]
        for c in only_old: print('      only before: %s %s %s' % (c[0], c[1], str(dict(c[2]))[:150]))
        for c in only_new: print('      only after : %s %s %s' % (c[0], c[1], str(dict(c[2]))[:150]))
    for k in ('items', 'arsenal', 'weapon ranks', 'stats', 'skills'):
        if k in diffs: print('      %s before %s' % (k, a[k])); print('      %s after  %s' % (k, b[k]))
print('identical: %d of %d' % (same, len(O)))
