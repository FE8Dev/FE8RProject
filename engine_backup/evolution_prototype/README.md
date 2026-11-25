# Weapon evolution prototype (2026-11-24)

> Note (2026-11-25): screenshots, run logs, result dumps, one-off conversion and fix scripts, and file backups named in these notes were not kept in the repo. The scripts that remain are the ones that can still be run.

A table-driven replacement for the hand-written `Global WeaponEvolution` event, built for four
units: Jack, Lute, Eirika and L'Arachel. **Not installed in the real project.** It is installed
only in the test copy at `Desktop\lt-maker-latest\FE8R.ltproj\resources\custom_components\`.

| File | What it is |
|---|---|
| `weapon_evolution_data.py` | The table: one line per tier, 51 tiers for the four units. |
| `weapon_evolution.py` | The routine (`evolve`, `pending`) and a table checker (`check`). |
| `gen_evolution_table.py` | Builds the table from the old event. |
| `all_units_preview.py` | What the table would look like for all 81 units (generated, not reviewed). |
| `evo_compare.py`, `evo_diff.py` | Run the old or new version over every rank and compare them. |
| `check_table.py` | Runs the checker against the project. |
| `results/` | The recorded runs of the old and new versions. |

The event that replaces the 9,180 lines:

    for;evo_i;__import__('custom_components.weapon_evolution', fromlist=['evolve']).evolve(unit)
        sound;StageClear
        alert;{e:game.memory['_evo_alerts'][{evo_i}][0]};{e:game.memory['_evo_alerts'][{evo_i}][1]}
    endf

## Full conversion (2026-11-24, test copy only)

All 81 units are in `weapon_evolution_data.py` (853 tiers, about 1,390 lines), and the test copy's
`Global WeaponEvolution` event is the 5-line version (`Global_WeaponEvolution.new_event.json`).
The real project still has the hand-written event.

Comparison against the old event, 80 units (Clint has no unit), every weapon type through every rank:

- 74 units identical in items added, items removed, equipped weapon, arsenal contents and banner text.
- Joshua: the old event gives a second copy of True_Excalibur; the table version does not.
- Fajar: Inazuma and Dawnbringer both start at Sword 420, and Raikiri at 480. The old event gives
  Inazuma at 420 and Dawnbringer at 480, so Raikiri is never given. The table version gives Inazuma
  at 420 and Raikiri at 480, so Dawnbringer is never given. One threshold is wrong either way.
- Lyrallia, Zoro, Karu, Entoilan: the old event never evolves them. Davius's block is missing its
  closing `else` / `end`, so these four units' blocks are nested inside his. The table version works.

Other results:
- Errors logged over the whole run: old 1,701, new 149 (all 149 are monster name variables that the test does not set; the old event logs the same 149).
- One rank-up that evolves nothing: old about 50 ms, new about 1.3 ms.
- Jumping straight to the top rank: 81 of 256 unit/weapon-type cases end with a different arsenal, the table version giving the top tier where the old event gave nothing or left old weapons behind.
- A real combat with rank-up, level-up and feat choice finishes normally (animated and map combat).
- An evolved weapon survives a save and reload, and a rank-up that is due nothing changes nothing.

Switches in `weapon_evolution.py`: `CATCH_UP_REMOVES` (on) and `ONE_TIER_PER_RANK_UP` (on, matches the old event).

To rerun the comparison's "old" side, copy the real project's event file back into the test copy first.
Not tested: the turnwheel undoing an evolution, enemy-phase rank-ups, playing in a real window.

## Update (later on 2026-11-24)

- `ONE_TIER_PER_RANK_UP` is now **off**: tiers of one line that share a level are given together.
- The real event was fixed so Davius's block closes properly (see `test_scripts/fix_weapon_evolution_4.py`).
- `evo_compare.py` takes `OLD_EVENT_FILE` (the real project's event) now that the test copy holds the short event.

Comparison against the fixed real event, 80 units: **76 identical**. The four that differ:
- Joshua: the old event gives a second copy of True_Excalibur.
- Atlas (Sword 360), Tyrande (Staff 120 and 240): both tiers arrive at the rank they share instead of one rank apart. The arsenal after every rank is the same.
- Fajar: Inazuma and Dawnbringer both arrive at Sword 420, and Raikiri at 480. The old event never gives Raikiri.

Errors logged over the run: old 1,782, new 149 (unset monster name variables, logged by both).

- Tyrande and Atlas keep the old timing, by request: Verdant Touch at Staff 180, Nature Embrace at Staff 300, World Vision at Sword 420 (hand edits in the table). The comparison is now **78 of 80 identical**; only Joshua (duplicate True_Excalibur) and Fajar (both swords at 420, then Raikiri) differ.

## More tests (`evo_more_tests.py`, 6 of 6 pass)

- A rank gained while countering on the enemy phase evolves the weapon (Eirika, Rapier to Gold Estoc) and play returns to the player phase.
- The turnwheel undoes an evolution (Noble Rapier back to Gold Estoc, rank points restored) and redoes it.
- A tier with a condition is withheld while the condition fails (Royal Rapier while Eirika has Eirika_Legend) and given at the next rank-up once it holds.
- Random rank gains for every unit, in random order and skipping ranks: 623 gains, 450 of them changing an arsenal, nothing doubled, nothing left pending, always back at the map.
- No errors logged beyond the test's own unset monster names.

Still not tested: playing in a real window.


## 2026-11-25

Installed in the real project at the engine switch-over (see `ENGINE_CHANGES.md`). The notes above that say "test copy only" describe the state before that.
