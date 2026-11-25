# Skill-based formshift prototype (2026-11-24)

> Note (2026-11-25): screenshots, run logs, result dumps, one-off conversion and fix scripts, and file backups named in these notes were not kept in the repo. The scripts that remain are the ones that can still be run.

Formshift today changes the unit's class. Each dragon type therefore needs four classes per
unit (human / monster, each as "First" and "Second"), 81 classes in all, and an 81-branch event.

The prototype keeps the unit in **one class** and makes the form a **skill**.
**It is installed only in the test copy** (`Desktop\lt-maker-latest`), for the Fire Dragon.

| File | What it is |
|---|---|
| `formshift.py` | Custom skill component `formshift_form` ('monster' or 'human'). Goes in `resources/custom_components/`. |
| `build_prototype.py` | Builds the class, the two skills and the event branch into a project. |
| `patch_engine.py`, `patch_engine_2.py` | The engine changes it needs (already applied to the test engine). |
| `compare_formshift.py` | Runs today's way and the prototype side by side. |

How it works:
- Class `T3_Fire_Dragon_Shifter` has the human form's map sprite and battle animation, marks
  Lance, Axe, Bow and Monster all usable, and carries four Fields:
  `monster_map_sprite`, `monster_anim`, `monster_weapons`, `human_weapons`.
- Skills `Form_Monster` and `Form_Human` are shared by every shifter class. The unit always has
  exactly one. In monster form the skill swaps in the monster sprite and animation and forbids
  the human weapons; in human form it forbids the monster weapons.
- The class teaches `Form_Monster` at level 1, so a promoted unit arrives in monster form.
- The formshift event swaps the two skills (8 lines) and leaves the class alone.

Engine changes (test engine only): a `change_map_sprite` skill hook and component, weapon-type
lists for skills (`wexp_usable_list`, `wexp_unusable_list`), and the map sprite loader falling
back to the overridden sprite when a unit's variant of it does not exist.

Result for Cormag (promotion, four shifts, then a save and reload):
- Form, stats, usable weapon types, map sprite, battle animation, skills, level, movement group
  and tags are identical to today's four-class flow at every step.
- One difference: the human form's starting rank points (Lance 60, Axe +60, Bow 300) arrive at
  promotion. Today they arrive on the first shift to human form. From the first shift on, the
  rank points are identical.
- Classes used: 4 today, 1 in the prototype.

Not tested: a real battle in each form, the AI using a shifted unit, pair-up with a shifter,
the other dragon types, events that test for the old class names (weapon grants on promotion,
portrait changes), and playing in a real window.

## More tests (later on 2026-11-24)

Decision: the human form's weapon ranks arrive at promotion.

`update_references.py` pointed everything that named the old entry class
(`T3_Fire_Dragon_Monster_Cormag_First`) at `T3_Fire_Dragon_Shifter` in the test copy: the eight
tier 2 wyvern promotion lists, the weapon-grant, post-promotion and portrait events, the two
ruins randomizer events, and 20 generic enemies in levels LRF9A and LRF9B.

`formshift_tests.py`: 22 of 22 pass.
- Promotion through the real promotion screens puts the unit in monster form with the monster sprite, and grants Lance 60, Axe 60, Bow 300 and Monster 60.
- The portrait event and MyUnit's weapon-grant event fire for the new class.
- Monster form can use the breath and not a lance; human form the reverse; the equipped weapon follows the form.
- The real Formshift ability changes form and stays a free action.
- Battles in both forms, on the map and animated, with the right battle animation.
- Six further shifts change no stat or weapon rank.
- The turnwheel undoes and redoes a shift.
- A save and reload keeps the form, in both forms.
- A level up works and teaches the class skill.
- A paired-up shifter sets its partner down and shifts.
- A generic enemy of the class starts in monster form, and the AI plays a turn with it.

`randomizer_level_test.py`: level LRF9A runs its opening and randomizer events to the preparation
screen. All 19 units of the new class are in monster form with the monster sprite and only
monster weapons, and no error names the class or the form skills. The level logs 163 errors that
have nothing to do with formshift (for example `make_generic: Class T3_Sentinel doesn't exist`).

Still not tested: the other dragon types, and playing in a real window.

## Full conversion (later on 2026-11-24, test copy only)

`convert_all.py` converts every formshift family: **81 classes become 21**, one per entry class
(`conversion_plan.json` holds the mapping). The earlier single-class prototype was rebuilt by it,
so the Fire Dragon class is now `T3_Fire_Dragon_Cormag_Shifter`.

The form skill also carries the monster form's movement group (11 families, for example a
manakete that walks as a human and flies as a dragon) and tags (7 families gain the Monster tag
in monster form). `formshift.py` reads them from the class Fields `monster_movement` and
`monster_tags`.

Each form is taken from the family's "Second" copies, which is what a unit holds for nearly the
whole game; the starting weapon ranks come from the "First" copies, which grant them.

References: 9 mentions in other classes, 86 generic enemies in levels and 71 mentions in events
now name the new classes. `dedupe_branches.py` removed two event branches that had become exact
repeats (Amelia's wyvern, in the promotion dialogue and portrait events).

Old class files and the old branches of the formshift event are still present in the test copy,
so the two ways can be compared. A final version would delete them.

### Results

`compare_all.py` (promotion, four shifts, save and reload; old flow against new): 17 of 21
identical. The four that differ show inconsistencies in the old copies:
- **T2 wyvern (Cormag)**: the old human "Second" copy grants Lance 60 and Axe 60 again on a later
  shift to human form. The new class grants them once.
- **Holy Dragon, Manakete Lancer**: the old monster "Second" copy grants 1 Monster rank point on a later shift.
- **Manakete Lancer**: the old monster "First" copy lacks the Monster tag that its "Second" copy has.
- **Spirit Dragon**: the old human "First" copy has the Fliers movement group and the name
  "Arcane Shifter"; its "Second" copy has Mages. The new class uses Mages and "Spirit Shifter".

`event_check.py` + `event_diff.py` (25 real promotions, on an unconverted copy and the converted
one): the event commands, dialogue lines, portrait, items, arsenal, stats, level and skills are
identical for all 25. Weapon ranks differ only by the human form's ranks arriving at promotion.

`formshift_tests.py`: 22 of 22. `randomizer_level_test.py` on LRF9A (64 shifter enemies) and
LRF7A (14): all in monster form, armed, no error naming the classes.
`evo_more_tests.py` (weapon evolution): still 6 of 6.

### Found in the old data, not changed
- Amelia's tier 2 wyvern promotes into **Cormag's** tier 3 dragon classes, but her promotion
  dialogue and portrait branches test for her own. So she gets no dragon promotion dialogue,
  and her own tier 3 dragon classes cannot be reached by promotion.
- Nothing promotes into the Dark Manakete Marshall family.

Not tested: playing in a real window.

### Amelia's promotions (test copy)

`fix_amelia_promotions.py`: her tier 2 wyvern now promotes into her own Fire, Mage and Black
dragon classes. `amelia_promotion_test.py` promotes her through the real promotion choice menu,
once per option: each time she becomes her own class in monster form, her portrait changes, and
her promotion dialogue plays (it never did before).


## 2026-11-25

Installed in the real project at the engine switch-over (see `ENGINE_CHANGES.md`). The notes above that say "test copy only" describe the state before that.
