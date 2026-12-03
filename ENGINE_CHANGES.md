# FE8R engine changes vs. upstream Lex Talionis

> Note (2026-11-25): screenshots, run logs, result dumps, one-off conversion and fix scripts, and file backups named in these notes were not kept in the repo. The scripts that remain are the ones that can still be run.

Base: `rainlash/lt-maker` commit `e2a7d7f` (2025-08-03).
Modified copy: `Desktop\lt-maker 08-04-25` (uncommitted working-tree edits).
Size: 30 modified files (+1384 / −398 lines) and 5 new files (672 lines).

`FE8RProject/app.zip` (2025-11-16) matches the Desktop `app/` folder except for three
multi-desc files, where the Desktop copies are newer (2025-11-22):
`info_menu/info_graph.py`, `info_menu/multi_desc_utils.py`, `item_components/multi_desc_components.py`.
**The Desktop folder is the source of truth.**

## 1. Multi-page item/skill descriptions (multi desc)

New files:
- `app/engine/info_menu/multi_desc.py` — `build_dialog_list()` walks the linked pages and builds the list of help boxes (cached with `ltcached`).
- `app/engine/info_menu/multi_desc_utils.py` — `PageType`, `InfoSource` wrapper (skill / item / lore / class / affinity / unit).
- `app/engine/item_components/multi_desc_components.py` — `multi_desc_item/skill/lore/affinity/klass/unit`, `multi_desc_name_override`, `show_item_name`.
- `app/engine/skill_components/multi_desc_components.py` — same set plus `eval_multi_desc_skill`.

Edits to existing files:
- `data/database/item_components.py`, `skill_components.py` — new `MULTI_DESC` tag.
- `component_system/compile_item_system.py` — hooks `multi_desc_name_override`, `show_item_name_in_help_dlg`.
- `component_system/item_system_base.py`, `skill_system_base.py` — `get_multi_desc()`, `get_multi_desc_name_override()`, default for `show_item_name_in_help_dlg`.
- `component_system/utils.py` — `'skill': "SkillObject"` arg type.
- `help_menu.py` — new `SkillHelpDialog`; `ItemHelpDialog` takes `first` / `unit_override`, can show a name row; `ITEM_HELP_WIDTH` 160 → 220.
- `info_menu/info_graph.py` — a bounding box can hold a list of help boxes; `switch_info()` cycles pages; "1/3" page counter; unknown states auto-register.
- `info_menu/info_menu_state.py` — AUX button cycles pages; items and skills register through `build_dialog_list`.

Project usage: 1583 skill/item files in `FE8R.ltproj` reference `multi_desc`.

## 2. Voice system

- `config.py`, `settings.py` — new options `dialogue_voices` and `combat_voices`.
- `data/resources/combat_commands.py`, `battle_animation.py` — combat anim script commands `attack_voice` and `crit_voice` (play `<UnitNid>Attack#` / `<UnitNid>Crit#`).
- `battle_animation.py` — death voice (`<UnitNid>Death#`) when the dying animation starts.
- `combat/animation_combat.py` — `<UnitNid>Ouch#` when a hit deals ≥ 30% of the defender's HP; `<UnitNid>Happy#` when targeted by an ally item.
- `combat/playback.py` — `AttackVoice` / `CritVoice` brushes (defined, not yet used by map combat).
- `events/event_commands.py`, `event_functions.py` — event commands `happy_chatter`, `unhappy_chatter`, `selection_voice`, `selection_voice_injured`, `dialogue_voice`.
- `events/event.py` — `dialogue_voice`, `happy_chatter`, `unhappy_chatter` are skippable.

Project usage: 117 event files use these commands.

## 3. Combat calculations

- `combat_calcs.py` — assist (attack stance) damage divides by equation `ASSIST_DMG_DIV` instead of a fixed 2. The project defines this equation.
- `combat_calcs.py`, `compile_item_system.py`, `compile_skill_system.py` — new hook `modify_crit_addition` (flat crit damage). Used by `custom_skill_components.py`.

## 4. Info menu (unit stat screen) layout

- Page 4 ("notes") is always available and now holds class skills, regular skills (up to 24, 6 per row) and a "feat" row (skills with the `copysafe` component). Layout shifts for units tagged `Feat_Unit`. Uses sprites `statuses` and `class_skills`.
- Class skills no longer draw on page 1; skills no longer draw on page 3.
- Battle stats box removed from the equipment page (moved to the map hover box, see section 6).
- Portrait panel: text labels `LV`, `E`, `HP`, `/` drawn in code instead of the `info_unit` sprite; HP over 999 shows `???`.
- Growth colours rescaled: tiers every 10 up to 80, then extra tiers for 120 / 160 / 200 / 250+.
- GAUGE slot shows the HP growth on the growths view.
- Stat bars half length (42 → 21); AID stat hidden; lead star uses the second sprite row.
- `icons.py` — capped stats draw in `text-purple` instead of `text-green`.
- Notes help boxes register on the `support_skills` page at the bottom of the screen.

## 5. Promotion / class change screen

- `promotion.py` rewritten: INFO mode with help boxes for each class and its new skills, skill icons for learnable skills (skips nids containing `_hide`), stat-change and new-growth table replacing the description text, menu limit 5 → 3, platform and animation moved up 27px.
- New `promotion_info_graph.py` — a separate `InfoGraph` keyed by class option.
- Uses `pygame.transform.scale` directly on the `promotion_description` sprite.

## 6. Map and combat UI

- `ui_view.py` unit hover box: taller (40 → 75), translucent white panel, Hit / Crit / Atk / Avd / AS / Def-Res rows, 3-digit HP layout, `???` over 999.
- `ui_view.py` attack preview: 3-digit numbers drawn as text (the "100" sprite only at 999+), assist partner chibi portrait, `xN` multiplier falls back to text when no `xN` sprite exists, wider HP layout in the spell preview.
- `health_bar.py` — HP bars drain 4× faster; 12 overflow colour tiers (new sprites `overflowred/gold/cyan/green/orange/pink/silver/darkblue/indigo_hp_blip`); bar only pulses at full HP; HP number shown up to 999.
- `menus.py` — unit face in item menus drawn 44px higher.

## 7. Shop

- `general_states.py` `ShopState` — uses the tabbed `Market` menus instead of the plain list, new layout (portrait, message box, `funds_display`), Left/Right switches weapon-type tab, Buy/Sell choice has a brown background.
- Shop stock counter reads from `game_vars` instead of `level_vars` (stock persists across chapters).
- `menus.py` `Market` — missing stock entry defaults to 1 instead of raising `KeyError`.

## 8. Pacing

- `level_up.py` — EXP bar and level-up screen about 2× faster, waits cut (1000 → 200 ms, 1366 → 200 ms).
- `level_up.py` — level-up screen shows 10 stats (5 per column) instead of 8; EXP bar 144 → 136 px wide.
- `battle_animation.py` — death wait 42 → 21 frames.

## 9. Upkeep damage

- `status_upkeep.py` — upkeep/endstep HP changes are merged into one; player units and units tagged `Boss` cannot drop below 1 HP from upkeep damage; units with nothing to show are skipped faster.

## 10. Small changes

- `particles.py` — new `blood` weather (sprite `particle_blood_rain`).
- `prep.py` — formation menu order is `Swap`, `Pair Up`.
- `general_states.py` `ItemDiscardState` — tolerates a missing `item_discard_new_item`.
- `general_states.py` `AlertState` — `alert = None` guard.

## Likely accidental reverts (older upstream code pasted over newer)

Do not carry these forward without checking:

| File | What was lost |
|---|---|
| `events/event_commands.py` | `ChangeTeamPalette` command class deleted (the function still exists in `event_functions.py`; no project event uses it). |
| `info_menu_state.py` | `talk_hidden` check on the TALK row. |
| `info_menu_state.py` | `rank` font for weapon ranks. |
| `info_menu_state.py` | Subtle stat bonus in the stat bars. |
| `info_menu_state.py` | Unit passed to the notes `TextEvaluator`. |
| `promotion.py` | Fallback to `Arena-Melee` when the terrain platform is missing (now a `KeyError`). |

## Bugs in the custom code

- `event_functions.py` `selection_voice` / `selection_voice_injured` check `self.unit` instead of `unit`.
- `event_commands.py` `HappyChatter` description starts with a line copied from another command; `DialogueVoice` and `SelectionVoiceInjured` descriptions are wrong.
- `general_states.py` `ItemDiscardState` — on an accessory/non-accessory mismatch it plays the Error sound and then opens the menu anyway.
- `battle_animation.py` — `import logging` twice.
- `promotion.py` — imports `InfoGraph` twice (the second import wins); has two `draw` methods (the second wins); `handle_back_button` references `self.game`, which does not exist.
- Voice lookup uses substring matching (`'EirikaOuch' in name`) to count clips, then plays `name + random number` — breaks if clip numbering has gaps or one unit nid is a prefix of another.

## Project-side code that depends on the engine

`FE8R.ltproj/resources/custom_components/` (`custom_item_components.py`, 65 KB; `custom_skill_components.py`, 84 KB) imports from `app.engine`, `app.engine.combat`, `app.engine.movement`, `app.engine.item_components.hit_components`, `app.data.database.*`, `app.utilities`. These need checking against the new engine's APIs.

## New sprites/fonts the engine expects

`statuses`, `class_skills`, `funds_display`, `particle_blood_rain`, the nine `overflow*_hp_blip` sprites, fonts `text-purple`, `text_numbers`, `small-yellow`, `number_small`. Confirm where each lives (engine `sprites/` vs. project resources) before the upgrade.

---

# Comparison with latest upstream (2026-11-24)

Latest upstream: commit `8c7eb96` (2026-11-22), cloned to `Desktop\lt-maker-latest`.
923 commits since the base; 919 files changed under `app/` (+51,082 / −9,264 lines).
Backup of the custom code: `engine_backup/` in this repo.

## Requirements

| | Current engine | Latest upstream |
|---|---|---|
| Python | 3.11 (3.11.7 installed, the only version on this machine) | 3.12 (CI uses 3.12.10) |
| pygame-ce | 2.3.2 | 2.5.7 |
| PyQt5 | 5.15.10 | 5.15.10 |
| typing-extensions | 4.8.0 | no longer listed |

## Already upstream — do not port

**Multi desc (section 1) is now part of upstream LT**, same component nids:
`multi_desc_item/skill/lore/affinity/klass/unit`, `eval_multi_desc_skill`,
`multi_desc_name_override`, `show_item_name`.

- `item_components/multi_desc_components.py` — identical to the custom copy.
- `skill_components/multi_desc_components.py`, `multi_desc_utils.py` — whitespace differences only.
- `multi_desc.py` — same builder, plus a `PagedHelpDialog` class and `draw_page_number()`.
- Hooks, `SkillHelpDialog`, `switch_info()`, and the AUX page flip in the info menu are all present.
- Upstream goes further: paging works in every item and skill menu (commit of 2026-11-02), not only the info menu.
- One behaviour difference: a non-weapon, non-spell item on a later page now uses a plain `HelpDialog` instead of `ItemHelpDialog`.

The project's 1583 multi-desc data files should load unchanged; this still has to be verified in-game.

## Not upstream — must be ported

Voice system, `ASSIST_DMG_DIV`, `modify_crit_addition`, info menu layout, promotion screen,
hover box / attack preview, HP bar tiers, shop, pacing, upkeep protection, blood weather.

## Patch test against latest (per file)

Applies cleanly (8): `combat_commands.py`, `animation_combat.py`, `playback.py`, `combat_calcs.py`,
`compile_skill_system.py`, `prep.py`, `promotion.py`, `event_commands.py`.

Conflicts (22): all others. Of these, the multi-desc parts of `item_components.py`,
`skill_components.py`, `compile_item_system.py`, `item_system_base.py`, `skill_system_base.py`,
`utils.py`, `help_menu.py`, `info_graph.py` conflict only because upstream already has them.

Heaviest hand-port work (upstream churn in the same file):
`ui_view.py` (+562/−255), `general_states.py` (+506/−160, shop), `menus.py` (+340/−99),
`settings.py` (+233/−99), `health_bar.py` (+231/−68), `info_menu_state.py` (+146/−103),
`level_up.py` (+116/−32), `event_functions.py` (+266/−49).

Note `event_commands.py` applies "cleanly" but the patch deletes `ChangeTeamPalette` — skip that hunk.

## Upstream changes that affect project code

- Hooks are now dispatched only to components that define them (`components.with_hook(...)`, 2026-10-24 and 2026-11-22). `custom_item_components.py` / `custom_skill_components.py` must be tested against this.
- Save handling was reworked (2026-11-17). Old saves may not load.
- The accidental-revert items (`talk_hidden`, `rank` font, `ChangeTeamPalette`) still exist upstream, so not porting those hunks restores them.

---

# Stock-engine test (2026-11-24)

FE8R run on the **unmodified** latest engine, using a copy of the project at
`Desktop\lt-maker-latest\FE8R.ltproj` (the real project was not touched).
Python 3.12.10 installed alongside 3.11; venv at `Desktop\lt-maker-latest\.venv`.
Scripts used are in `engine_backup/test_scripts/`; screenshots in `engine_backup/stock_latest_smoke_test.png`.

## Results

- **Project migration is required.** The project is serialization version 0; latest is 1. The migration rewrites every portrait PNG to a new 160×112 layout and changes `portraits.json` (originals are kept in `resources/old_portraits`). All 296 portraits migrated without error in the copy. Once migrated, the project no longer opens in the old engine.
- **Data loads.** 2147 items, 2544 skills, 2088 events. No item or skill component was dropped. Both custom component files import.
- **Level 0 plays headless** through its opening events to the player's first turn.
- **Multi desc works on stock.** Eirika's Aegis Rapier shows 4 pages in the info menu and the AUX button flips them (page 2 is Flash Step).
- All custom sprites the engine edits rely on (`statuses`, `class_skills`, `funds_display`, `particle_blood_rain`, overflow HP blips) resolve from the project.

## What is missing on stock (confirmed)

| Gap | Size |
|---|---|
| Combat anim commands `attack_voice` / `crit_voice` are discarded on load | 1388 + 1274 uses |
| Event commands `dialogue_voice`, `unhappy_chatter`, `happy_chatter`, `selection_voice`, `selection_voice_injured` are unknown | 234 + 208 + 125 + 1 + 1 uses |
| `modify_crit_addition` hook not registered, so the custom skill component using it does nothing | 1 component |
| `ASSIST_DMG_DIV` equation exists in the project but the engine ignores it | — |
| Info menu uses the stock layout (skills on page 3, no feat row, no skills page) | — |

## Event errors logged during level 0 (not checked against the old engine)

`remove_region: Couldn't find RegionObject Escape` (12), `set_unit_field: Couldn't find unit {unit}` (10),
`make_generic: Class T3_Camel_Rider doesn't exist` (3), `add_unit: Couldn't find unit CarcinoA/B/C`,
duplicate `load_unit` for Eirika / Seth / Franz. These look like project-data issues, not engine ones.

## Not tested

Combat, battle animations, shops, promotion, saves, the editor, and any level other than 0.

---

# Port status

Port work happens in `Desktop\lt-maker-latest` on branch `fe8r` (uncommitted so far). A patch of the whole port against upstream `8c7eb96` is saved as `engine_backup/fe8r_port_on_latest_8c7eb96.patch`.

| Feature | Status | Notes |
|---|---|---|
| 1. Multi desc | Upstream | Nothing to port. Verified in the info menu. |
| 2. Voice system | **Ported 2026-11-24** | New `app/engine/voices.py` holds the clip lookup; all call sites use it. Verified with `engine_backup/test_scripts/fe8r_voice_check.py`. |
| 3. `ASSIST_DMG_DIV` | **Ported 2026-11-24** | `combat_calcs.assist_damage_divisor()`; falls back to 2 if the equation is missing or below 1. Applied in all three upstream damage functions. |
| 3. `modify_crit_addition` | **Ported 2026-11-24** | Item and skill hook. 38 project skills use it. |
| 4. Info menu layout | **Ported 2026-11-24** | Screenshots: `engine_backup/ported_info_menu.png`, `ported_info_menu_growths.png`. See notes below. |
| 5. Promotion screen | **Ported 2026-11-24** | Screenshot: `engine_backup/ported_shop_promotion.png`. See notes below. |
| 6. Map / combat UI, HP bars | **Ported 2026-11-24** | Screenshot: `engine_backup/ported_map_combat_ui.png`. See notes below. |
| 7. Shop | **Ported 2026-11-24** | Same screenshot. See notes below. |
| 8. Pacing | **Ported 2026-11-24** | See notes below. |
| 9. Upkeep protection | **Ported 2026-11-24** | Verified: Eirika 2 HP with a 30-damage burn ends on 1 HP; a normal enemy dies; the boss ends on 1 HP. |
| 10. Small changes | **Ported 2026-11-24** | Blood weather, Swap / Pair Up order, item-discard guard. See notes below. |

Deliberate differences from the old voice code:
- Clips are matched exactly as `<unit nid><kind><number>` instead of by substring, so one unit's nid being a prefix of another's no longer miscounts, and gaps in numbering no longer pick a missing clip.
- `selection_voice` / `selection_voice_injured` now work outside events that have a `unit` (old code tested `self.unit`).
- The "Ouch" clip plays once per unit per hit; the "Happy" thanks plays once per hit rather than once per playback brush.
- Event command descriptions corrected.

Not yet verified in a real battle animation: Ouch / Death / Happy clips during combat (the helper and settings are verified, the combat call sites are not).

Info menu port notes:
- Ported: always-on fourth page with class skills / feat row / up to 24 skills, no skills on pages 1 and 3, no battle stats box on the equipment page, text labels on the portrait panel, `???` for HP over 999, rescaled growth colours, half-length stat bars, no Aid row, HP growth in the Gauge slot on the growths view, second-row lead star, purple capped stats.
- Not ported on purpose (these were the accidental reverts): `talk_hidden`, the `rank` font, subtle stat bonus in the bars, unit passed to the notes text evaluator.
- Not ported: the old code registered unit-notes help boxes on the support page. No FE8R unit has notes, so it had no effect.
- HP growth is shown on the portrait's HP row in the growths view (upstream's version). The old Gauge-slot HP growth was dropped at the user's request.
- The three skill rows share one helper (`_create_skill_rows`) instead of three copies.
- Not verified: a unit with feat skills (the feat row was empty for Eirika and Seth), a unit with more than 6 skills, HP over 999, a capped stat.

Map / combat UI port notes:
- Ported: unit hover box with battle stats and 3-digit HP; forecast numbers written out up to 998; assist partner chibi in the forecast; wider HP layout and `???` in the spell forecast; HP bars four times faster; 12 HP bar colour tiers (one per 80 HP); bar glows only at full HP; HP number shown up to 999.
- Already upstream: the text fallback for the `xN` multiplier when no sprite exists.
- Not ported: the unit face offset in item menus (`menus.py`, −120). Upstream rewrote that function to fit the face to the menu, so the old offset no longer applies. Check it visually.
- The HP bar tiers fall back to the engine's three colours if a project lacks the extra sprites.
- The unused `_calculate_overflow_level` helper from the old code was not carried over.
- Not verified in a live battle: the animated combat HP bar and the map combat HP bar speeds (the bars were drawn directly for the screenshot).

Shop port notes:
- Upstream reworked the shop after your base (a Yes/No confirmation before every purchase and sale, an offer to send to the convoy when hands are full, a preview mode, faster shopkeeper text). Those are kept, and the FE8R tabbed layout is merged into them.
- New `menus.ShopMarket` (a `Market` subclass) lists only the items it is given and takes stock from the shop's own stock list. The old code read stock from the base market, and an empty sell list fell back to showing the whole party's items.
- Stock persisting across chapters (`game_vars`) is already upstream.
- The `Market` crash guard in `menus.py` (`.get(item.nid, 1)`) was not ported: `ShopMarket` no longer goes through that code.
- The repair shop keeps the engine's stock layout.
- Layout quirk carried over from the old engine: the "Owner:" panel at the top right covers the end of the shopkeeper's line.
- Not verified: selling, a shop with limited stock, the convoy offer, preview mode.

Promotion port notes:
- Ported: INFO mode with class and skill help, skill icons, stat-change and new-growth table, 3 visible options, raised platform and animation.
- Fixes made while porting: skills the unit already has are now left out (the old check compared a skill nid against skill objects, so it never matched); the scaled panel and skill objects are built once instead of every frame; two header help boxes that were registered every frame but could never be reached were dropped; dead methods and the duplicate `draw` were removed; the `Arena-Melee` platform fallback is kept.
- Not verified: confirming a promotion through to the end, `class_change_choice`.

Upstream test suite on the port branch (1456 tests): 5 modules fail.
- `test_shop_gba` (3 tests) — they assume the single-list shop.
- `test_map_combat_pacing` (5 tests) — they assert GBA-speed HP bars; FE8R's are four times faster.
- `test_gba_script_import`, `test_combat_anim_history` — need the `pillow` package, which is not installed here.
- `test_map_maker_undo` (1 test) — a Qt focus check in the editor, unrelated to the port.

Pacing / upkeep / small-change port notes (screenshot: `engine_backup/ported_pacing_upkeep_weather.png`):
- Pacing: EXP bar, level-up sparks and waits, scroll-in speed and the death wait use the old FE8R values. Upstream has since added GBA-style steps around the level-up banner (banner wait, music fade down and up); those keep upstream timing.
- Level-up screen: 10 stats, 5 per column, narrower EXP bar. Upstream split the `level_screen` sprite into `level_screen_top` and `level_screen_bottom`; the project only has a custom `level_screen`, so the engine now uses that whole sprite when its size differs from the stock one.
- Upkeep: HP changes are merged and protected units stop at 1 HP. Upstream's newer "bad status wears off" display is kept.
- Blood weather: added, and `blood` is accepted by the weather validator.
- Item discard: tolerates no incoming item. The accessory / non-accessory mismatch still blocks when there is an incoming item (the old code played the error sound and continued anyway).
- `AlertState` guard: already upstream.

Custom sprites to check by eye (the new engine ships new variants or no longer ships the base sprite):
`turnbanner_player`, `turnbanner_enemy`, `turnbanner_enemy2`, `turnbanner_other` (upstream added per-colour variants), `bg_fow_tile`, `sound_player`, `protect_icon`.

Test harness caveat: the headless harness imports engine modules before the project loads, so sprites read at class level (level-up screen, particles) show engine defaults unless the project is loaded first. Under the real launch order (`run_engine.py`) the project's sprites are used; `test_scripts/real_launch_order.py` confirms it.

Upstream test suite after all ports (1456 tests): 6 modules fail — the 5 listed above plus `test_level_up_timing` (2 tests asserting GBA level-up pacing).

## Still to do
- Play the game for real (windowed, with sound): battle animations with voices, HP bars in combat, shop selling, finishing a promotion, a chapter beyond level 0.
- Open the project in the new editor (this performs the one-way portrait migration on the real project).
- Decide whether to update or remove the upstream tests that assert GBA pacing and the single-list shop.
- Commit the port.

---

# Remaining things to update (checked 2026-11-24)

Checked and clean: no unknown event commands; no item or skill components dropped; no engine hooks removed
upstream (9 item and 6 skill hooks added); every import and engine call in the custom components resolves;
no Python-language events.

Needs attention:
1. **Save as chunks is off by default in a fresh editor.** The new editor has its own settings, and the
   "save chunks" preference defaults to off. Turn it on before the first save, or the project is rewritten
   as single large files (the project README warns this breaks the repo).
2. **`metadata.json` is git-ignored, and it holds the migration version.** After the portrait migration,
   each contributor's local `metadata.json` still says version 0, so their editor will try to migrate
   portraits that are already migrated. Everyone needs the new engine and an updated `metadata.json`
   (`serialization_version: 1`) at the same time as they pull the migrated portraits.
3. **Portrait migration is one-way** (all 296 portrait PNGs change layout; originals kept in `resources/old_portraits`).
4. **`galeforce` is now a deprecated component**, used by 42 skills. It still loads; upstream replaced it
   with `simple_galeforce` and `modern_galeforce`.
5. **Custom sprites to check by eye:** `turnbanner_player/enemy/enemy2/other`, `bg_fow_tile`, `sound_player`, `protect_icon`.
6. **`app.zip` in the repo is the old engine.** Replace it once the port is accepted.
7. **7 compiled `.pyc` files are tracked in git** (custom components cache, Python 3.11 and 3.13). The new
   engine will write 3.12 ones; they should be untracked.
8. **Old saves and settings.** Saves from the old engine are unlikely to load (save handling was reworked),
   and the new engine starts with default settings (`saves/config.ini` is per engine folder).
9. **Everyone on the team needs Python 3.12 and pygame-ce 2.5.7.**
10. **New engine constants** take their defaults until set in the editor; the ones that change behaviour are
    `speed_up` (on), `droppable_icon` (on), `title_credits` (on).

# What is new in the engine (upstream changes, Aug 2025 → Nov 2026)

923 commits. The ones most likely to be noticed:

Player-facing
- **Speed button**: a SPEED key runs the game at x2, x3 or x4 (constant `speed_up`).
- **Controller support** with configurable bindings, plus **rumble** (setting, event command, combat anim command).
- **Resizable engine window**.
- **Multi-page help** (multi desc) in every item and skill menu, not only the info menu.
- **Shop** asks before buying and selling, offers the convoy when hands are full, and has a preview mode.
- **GBA-accurate timing pass** (Oct 2026): unit walk speed, cursor and menu repeat, dialog and portrait timing,
  screen fades, battle animation timing, forecast slide, HP tick sound, death fade, level-up banner and music,
  poison cloud, status wear-off display, weather, fog fade, footsteps. This changes the feel of many things by default.
- **HP growth** shown on the info menu's HP row in the growths view.
- **Support room**, improved **sound room**, credits option on the title screen.
- **Droppable item icon** on enemies.
- **Turnwheel** now correctly reverses trades, removed skills, money records, unit fields, event kills, loaded units and guard gauge.
- **AI**: shows the cursor on its target, walks toward blocked targets only as a last resort, equips less wastefully, whole-map behaviours have no distance limit.
- **Browser build**: the engine can run in a browser (including phones) and the editor can export a project for the web.

New tools for the project
- Event commands: `replace_portrait`, view a unit's info screen, `set_mode_permadeath`, modify the current combat, `rumble`, shop purchases exposed to events, camera `center` flag on moves.
- Event triggers: two combat triggers for attacking / being attacked; a trigger for visiting houses with Canto.
- Components: `targeting_pennant`, Battle Hit Tint, suppress combat effects in map combat, `alpha_tinting`, Special Article, item banner override, uses that do not break the item, uses options on HP/mana cost, `BypassShove`, `no_convoy`, hide from convoy but not info menu, `FontColor` component type, cleanup-combat hook.
- Constants: `reroll_empty_level_ups`, `enable_rating`, classic EXP formula set (`cexp_*`), `locked_soundroom`, `title_full_support`.
- Tags: `SlowMove`, `NoMapCircle`, `Protect`; map step sounds by tag.
- Skill description text can reference the skill itself.

Editor
- **Undo / redo everywhere**, record by record, across all editor windows; editors open as separate windows.
- **Validation** now warns of event arguments that name nothing, event lines the engine would skip, broken equations, and dangling references; renames and deletions warn about event lines naming the record.
- Failing event commands name their event and line.
- Font editor, new preferences dialog, lore editor with folders, search in items / skills / translations, sound table with audio player, AI editor drag and drop, map animation preview.
- Map maker / world maker: rivers, lakes, deserts, mountains solver, many FE8 palettes, undo.
- Build Engine takes about 20 seconds instead of two minutes.

Under the hood
- Python 3.12 and pygame-ce 2.5.7.
- Performance: hooks go only to components that define them, less redrawing per frame, faster pathfinding and AI ordering.
- Saves: safer writing (no half-written files), better messages when a save names a renamed record.
- Engine test harness and about 1,450 automated tests.

---

# Freeze: weapon rank up at the same time as a level 5 / 15 feat (investigated 2026-11-24)

Status: **not reproduced; one hang mechanism found and guarded; root cause not confirmed.**

How it works in the project:
- Rank-ups fire `Global WeaponEvolution` (trigger `unit_weapon_rank_up`, always true, 9,180 lines).
- Feats come from `Global MyUnitFeats_T1_1st_Main` (trigger `combat_end`, units tagged `Feat_Unit`), which shows a text box and a 10-option choice.
- When both happen in one combat the state stack is: combat → WeaponEvolution event → rank-up alert → EXP / level-up → (class skill alert) → then the feat event with its choice and skill alert.

What was tested (Eirika in level 0, sword rank crossing 60 / 120 / 240, level 4→5 and 14→15, with and without a kill, map and animated combat, with the first feat already owned for the level-15 case):
- New engine with the port: 5 runs, none froze.
- Old engine (a copy, driven headless by `test_scripts/old_repro.py`): 10 runs, none froze.

What was found:
- **An alert screen with no alert left to show never closes**, in both engines; the game then takes no input. The old engine has a hand-added `alert = None` guard at exactly this spot, which would turn a crash there into a silent freeze. The new engine now leaves that state and logs a warning (`AlertState: no alert to show`). What empties the alert list was not found: every engine and custom-component path that opens an alert screen also queues an alert.
- **`equip_item` in `WeaponEvolution` fails on both engines** ("Couldn't find item with id Gold_Estoc"): the new weapon is a sub-item of the arsenal and `equip_item` only searches sub-items with the `recursive` flag. 852 `equip_item` lines in that event are affected, so evolved weapons are added but not equipped. Not a freeze, but a real bug.

Not tested: enemy phase, units other than Eirika, a successful auto-promotion at level 15, real-time play with free button presses, skipping events with START.

## Second attempt (2026-11-25), with the feat event back on `unit_level_up`

Both feat events (`Global MyUnitFeats_T1_1st`, `_Main`) had been moved from `unit_level_up` to `combat_end` in commit `447c9dc47` (2026-04-07). They are back on `unit_level_up` in the real project and the test copy. With that trigger the feat choice opens on top of the rank-up alert and the waiting `WeaponEvolution` event, instead of after them.

Still **not reproduced**. Eirika, level 4→5 and 14→15 together with Sword rank 60 or 120 (`test_scripts/old_repro.py`, which now takes `PROJECT`, `BUTTONS`, `SEED`, `EVERY`, `ENEMY`):
- Current engine: 6 runs with confirm only; 24 runs pressing a random mix of SELECT, START and BACK at three press speeds; 4 runs gaining the level and rank while countering on the enemy phase. Map and animated combat. All returned to the map with the feat chosen, nothing left in the alert list.
- Upgraded engine: 8 runs (player and enemy phase, map and animated). Same result.

Still not tested: units other than Eirika, an auto-promotion at level 15, a real window.

---

# Weapon evolution event fixes (2026-11-24)

File: `FE8R.ltproj/game_data/events/Global_WeaponEvolution.json` (the real project; your earlier uncommitted edits to it are kept).
Original saved as `engine_backup/Global_WeaponEvolution.before_fix_2026-11-24.json`.
Applied by `engine_backup/test_scripts/fix_weapon_evolution.py`; checked by `test_scripts/evo_sweep.py`.

Fixed:
- **`equip_item` without `recursive`** — 784 lines. The new weapon is a sub-item of the arsenal, so the command never found it.
- **Jack's ultimate weapon (`Sword_Axe_Lance`)** — the condition was not valid Python (`wexp['Lance'] and >= 480`), so it could never be granted. Fixed, and the branch moved to the top of Jack's block so the sword branches cannot shadow it.
- **Moulder** — three equips targeted Vanessa; the Masters_Staff branch equipped Wiseman_Staff; the Journeys_End alert showed Branch_of_Life.
- **Forde** — four equips targeted Joshua.
- **Tanaka** — the axe branch checked a unit and arsenal named Kazuma, which do not exist, so Storm_Breaker was never granted.
- **Lyn** — Sol Katti / Mani Katti checked Fajar's sword rank instead of Lyn's.
- **Oliver** — the Monster branch read the rank of a unit called "Monster".
- **Suu** — `'Suu_Geyser_Blasts '` had a trailing space; the axe branch checked for `Amyr` (the item is `Suu_Aymr`) and removed the axe straight after adding it.
- **Davius** — checked for `Dragon_Subjugator`; the item is `Draco_Subjugator`.
- **Eclipso** — `wexp['STaff']` typo broke one staff branch.
- **Artur** — two branches equipped the weapon they remove (Aura_Glacier_Artur, Angel_Lance) instead of the one they add (Cold_Light, Goddess_Lance).

Check (every unit with a block, every weapon type walked through every rank, rank caps lifted, on the new engine):

| | Before | After |
|---|---|---|
| Runs that got stuck | 0 | 0 |
| Evolutions where the new weapon ends up equipped | 20 of 787 | 281 of 790 |
| "Couldn't find item" errors from `equip_item` | 748 | 0 |
| Condition errors (Jack, Kazuma) | 52 | 0 |
| Jack's ultimate weapon | not granted | granted |

The remaining un-equipped cases are weapon types the unit's current class cannot wield in the test.

Left alone (need your call):
- **Clint** block: no unit, arsenal or items by those names exist.
- **Lute** Dark_Burst and Dark_Meteor branches equip the older Nazonians tome rather than the new one (might be intended).
- **Saleh** Life_Extinction is added but never equipped.
- Items whose weapon type differs from the rank checked: True_Excalibur (Anima, checked on Sword), Flame_Sling / Surge_O_Flame / Flame_of_the_Fell_God (Light, checked on Anima), Bloodthirster (Axe, checked on Staff).
- About 430 `remove_item_from_multiitem` lines name an item the arsenal no longer has; they log an error and do nothing.
- In the test, Jack's ultimate weapon was granted but his equipped weapon stayed Hero_Sword.

Second round (2026-11-24, `test_scripts/fix_weapon_evolution_2.py`), each approved first:
- **Saleh** — the Life_Extinction branch removed Eternal_Night twice; the second removal now removes Death_Plague. No equip added, by request.
- **Tareon** — Bloodthirster checked his Staff rank; it now checks Axe 480. In the sweep it is granted and equipped.
- **Eterna** — her three flame tomes are Light type and her promoted classes train Light (none train Anima), so the three branches now check her Light rank; the heading and alert text say Light.

Left as they are, by request: Clint's block, Lute's side chain, Joshua's True_Excalibur, and the ~430 removals that find nothing.

Third fix (2026-11-24, `test_scripts/fix_weapon_evolution_3.py`): **Lyn** — the Mulagir branch looked for the bow in `Fajars_Arsenal`; it now looks in `Lyn_Arsenal`.

Fourth fix (2026-11-24, `test_scripts/fix_weapon_evolution_4.py`): **Davius's block was missing its closing `else` / `end`**, so the blocks of Lyrallia, Zoro, Karu and Entoilan were nested inside his and never ran. Closed it and removed the stray `else` / `end` near the end of the event that had been balancing it. All 81 unit blocks now sit at the top level, and those four units evolve (checked: identical to the table version).

A table-driven replacement for the whole event is prototyped and installed in the test copy only; see `engine_backup/evolution_prototype/README.md`.

A skill-based formshift (one class per dragon type instead of four) is prototyped for the Fire Dragon in the test copy only; see `engine_backup/formshift_prototype/README.md`.

---

# Switch-over (2026-11-25)

The project in this repo is now the converted one (serialization version 1) and runs on the upgraded engine.
`d8b02fd6` is the last commit in the old format.

- **What came in**: the test copy as played, with both prototypes (table-driven weapon evolution, skill-based formshift), re-saved in chunks. The stale single-file `events.json`, `items.json`, `skills.json`, `units.json`, `classes.json`, `levels.json`, `credit.json` are gone.
- **Chunks**: the new editor has its own "Save Data in Chunks" preference, off by default; the old editor's setting does not carry over. With it off the editor writes single files for events, items, skills, units, classes, levels, palettes and tilemaps. It is turned on on the main machine.
- **`app.zip`** is the upgraded engine's `app` folder (upstream `8c7eb966f` plus the port). Setup steps are in `README.md`.
- **Level-up banner**: the old engine advanced the "Level up!" banner twice a frame (once in update, once in draw), so it took 34 frames. Upstream fixed that and added GBA-style waits around it (pause, music down, music up), which made it 117 frames on the map. The port now advances it twice a frame and drops the three waits: 37 frames on the map, 39 in battle (`banner_updates_per_frame`, `banner_wait_time`, `music_down_time`, `music_up_time` in `level_up.py`).
- **Checked after the switch** (headless, upgraded engine, this repo's project): the four new units (recruitment, weapon, training, animated combat, promotions), Pair Force, level 5 with a rank-up and the feat choice, `dialogue_check.py`, `unit_check.py` (which now reads the weapon evolution table).
- Old dragon class files and the old branches of the formshift event are still present; nothing points at them.


---

# Crash guards from player logs (2026-11-25)

Two crashes seen in player logs on the old engine were still possible on the upgraded one.

- **`'NoneType' object has no attribute 'get_next_state'`** (`animation_combat.py`): a combat animation whose script fires one hit command too many applied the last attack a second time after the fight had ended. `_apply_actions` now does nothing once the fight has no state left. The animation scripts themselves were not changed.
- **`unsupported operand type(s) for *: 'NoneType' and 'float'`** (`extra_components.py`, `damage_on_miss`): an item with `damage_on_miss` but no damage of its own (`Destruction_Power`, `Seeking_Darkness`) crashed on a miss. The component now skips such items.

The patch and `app.zip` include both.

---

# Pair-up Switch: cancel rewound the map (2026-11-25)

Player report: backing out of a combat forecast sometimes reset the map as if the turnwheel had been used (units back in place, killed enemies back), and doing it again crashed with `ValueError: Move ... is not in list` (`turnwheel.py`, `hard_remove`).

**Cause** (engine, pair-up code; present upstream too): cancelling from the action menu reverses the unit's remembered move and everything after it. With a pair, the engine decides whose move to reverse from each unit's `lead_unit` flag, and that flag and the remembered move were not reset for the partner. The sequence: A moves, Switch, B attacks and is refreshed (a skill that lets it move again), B moves, Switch, cancel. A still counted as the lead and still remembered its move from before the attack, so the cancel undid the attack and everything since. B was then left remembering a move that no longer existed, and the next cancel crashed.

**Fix** (`general_states.py`, `turnwheel.py`):
- When a paired unit starts a move, its partner stops being the lead and forgets its earlier move.
- The menu's cancel refuses a remembered move that has a Wait or a phase change after it.
- Reversing a move that is no longer in the log does nothing instead of crashing.

`test_scripts/switch_cancel_repro.py` replays the sequence: without the fix the cancel revives the enemy and the next one crashes; with it neither happens. The old engine has the same bug and was not changed.

---

# Unit face in the item panel sat too low (2026-11-27)

Player report: in the preparation screen's unit list, the face behind the item panel showed only at the very bottom.

**Cause** (port omission): FE8R has 8 item slots, so the item panel is taller than a portrait. The old engine drew the face a fixed 12 pixels below the top of the panel; the upgraded engine anchors it to the bottom, which is the same place for the standard 5 slots but 39 pixels lower for 8.

**Fix** (`menus.py`, `draw_unit_face`): the face is never drawn lower than 12 pixels below the panel top. Projects with the standard slot count are unaffected.

---

# Stealing with a full inventory crashed (2026-11-27)

Player report: Colm stealing the Master's Scroll in Chapter 3 crashed the game.

**Cause** (port omission): a player thief with a full inventory may still steal, and is then sent to the discard menu. The upgraded engine's discard menu reads a new `item_discard_force_give` value that only the `give_item` event command sets, so the steal crashed with a `KeyError` unless a full-inventory `give_item` had already happened in the same session. A normal steal with room to spare was never affected.

**Fix**: `general_states.py` (`ItemDiscardState.start`) treats a missing value as "not forced". The project's `steal_full_inventory` component (`custom_item_components.py`) now also sets the stolen item and the flag itself, so it cannot pick up values left over from an earlier `give_item`.

Checked headlessly in Chapter 3: with room, Colm takes the scroll; with a full inventory the discard menu opens and the steal completes.

**Related project fix, no engine change**: the same component decided whether to open the discard menu by asking if the *Steal ability itself* would fit, so it only ever counted normal items. Stealing an accessory (an Energy Ring) with one already equipped left the thief with two accessories and no prompt, and stealing an accessory with seven normal items forced a discard that was not needed. It now checks what the thief actually carries after the steal (`too_much_in_inventory`). Checked headlessly in Chapter 7 for both discard choices.

---

# Dual strike partner counted as a follow-up attack (2026-11-27)

Player report: dual strikes shown at 100% kept missing; the partner held the Stiletto Heel.

**Cause** (engine, also present in the old engine): the partner strikes after the main unit has finished its phase, when the solver's attack counter has already moved on. The partner's first strike was therefore handed attack number 1 instead of 0, while the forecast uses 0. Anything keyed on "attacks after the first" hit the partner immediately: the Stiletto Heel's -70 Hit (a forecast of 99 rolled at 29), the Balance Belt's +20 Hit and the Repentance Stave's 1.5x damage.

**Fix** (`combat/solver.py`, `AttackerPartnerState.process` and `DefenderPartnerState.process`): the partner's strike uses the number of the phase it belongs to (counter minus one). The main unit's own attacks are unchanged, so the Heel still penalises real follow-ups.

Checked headlessly in Chapter 8 with Eclipso holding the Heel as partner and as lead: forecast and rolled hit now match, apart from the mid-fight avoid skills (Defiant and similar) which are working as written.

---

# Stealing with a multi-attack skill (2026-11-27)

A thief that attacks more than once tried to steal the same item again and crashed (`ValueError: Item ... is not in list`). The project already guards most steal items with the `Global Steal_Prevent` event, which removes the extra attacks, but `Mug` and the stock `Thief` staff do not have it.

**Fix**: the steal components only take the item while the target still holds it. This is in the project's `steal_full_inventory` and `steal_con` components and in the engine's `steal` component (`item_components/hit_components.py`). Checked headlessly with the event disabled and two multi-attack skills: four strikes, one steal, no crash.

---

# Discard menu stuck on accessories (2026-11-28)

A unit holding more accessories than it has slots for, then handed a normal item with a full inventory, could not leave the discard menu: the menu only accepted items of the same kind as the new item, so the accessories could never be chosen, and it stays open while either count is over.

**Fix** (`general_states.py`, `ItemDiscardState.take_input`): an item can be chosen when the unit has too many of its kind (accessories or normal items), whatever the new item is. Checked headlessly with two accessories and eight items: one item and one accessory go, and the menu closes.

---

# Arsenal weapon lost when a promotion skips its rank (2026-11-28)

Project only (`resources/custom_components/weapon_evolution.py`). Karu promoted to Wolf Knight goes from Sword A to SS and lost the knife: the knife's S tier was skipped, while the tier it replaces was still cleared. A jump now also hands over what the skipped tiers would have left in the arsenal, so the result is the same as climbing one rank at a time. Checked for every unit and weapon line in the table: every jump now ends with the same arsenal as single steps.

---

# Missed feats are made up (2026-11-28)

Project only. `Global MyUnitFeats_T1_1st_Main` offered a feat only on reaching exactly level 5 or 15, and each feat needs the one before it. A feat that was skipped (a level gained in Training, or in the builds where the event ran on `combat_end` and only saw the attacker) was lost, and so was every feat after it.

The event's six conditions now ask `custom_components/feats.py` (`due(unit)`) which feat to offer. Reaching 5 or 15 works as before. Otherwise, if the unit holds fewer feats than its class tier and level have earned since it joined, the next one is offered, one per level-up. Feat levels a unit had already passed in its unit data when it joined are not counted.

Checked headlessly: Diana from Outlaw 1 to Adventurer 15 (six feats, same levels as before), the same with levels 15 and 5 gained in Training (made up at 16 and 6), Seth, Gerik, Tethys, and Zoro, whose recruit event gives the first feat on joining at level 10: the second then comes at 15, six in all.

---

# Meteor Impact stopped staves from healing (2026-11-28)

A unit with an `enemy_oversplash` skill (Meteor Impact and 14 others) could not use a single-target item on an ally: the enemy-only blast replaced the item's target with "enemies around that tile", which for an ally is nobody, so Heal, Mend and Physic had no valid target.

**Fix** (`skill_components/special_components.py`, `EnemyOversplash.alternate_splash`): when the item is aimed at a unit that is not an enemy, it keeps its single target. Attacks and staves aimed at enemies get the blast as before. Checked headlessly: with Meteor Impact, allies were untargetable before and are targetable after, and Moulder healed Eirika from 1 to 17 HP.

---

# Summons onto an empty tile did nothing (2026-11-29)

Every summon that targets an empty tile and runs `Global Steal_Prevent` before combat (Azuth, Ewan, Knoll, MyUnit, Wally, Summon Sword, Zombie, Deathgoyle, Rally Standart, Plushie) played its cast and summoned nothing. That event gives `Prevent_Steal_Crash`, which takes 30 attacks away. The upgraded engine's `skip_target` passes over a target once the attacker has no attack phases left against it, so with a negative count the only strike was skipped and `event_on_hit` never ran. The old engine always made the first strike.

**Fix** (`combat/solver.py`, `skip_target`): the first strike is never skipped. Checked headlessly: Azuth's Summon Shadow and Ewan's Summon gave no unit before and a phantom on the chosen tile after.

Project data, Azuth only: Call From The Grave made its four phantoms with a class that does not exist (`Phantom_Azuth`; the classes are `Phantom_Azuth1/2/3`), so it summoned nothing either. It now uses `Phantom_Azuth3` (the skill is tier 3 only), and Power From The Void, Undead Knowledge and the Tethered removal check `unit.klass.startswith('Phantom_Azuth')`. Checked headlessly: four phantoms appear.

---

# Pro's X rank bending after a Master's Scroll (2026-12-01)

Reported: Pro raised from SSS to X anima with a Master's Scroll got no X weapons. The scroll works (anima 420 to 480). All four X techniques have `start_cooldown` with a 6-turn cooldown, and the bending items have `multi_item_hides_unavailable`, so an X technique is hidden until its cooldown runs out: in a base, and for the first 6 turns of every chapter. The old engine hid them the same way. WaterB, WaterA, EarthC, EarthB, FireA and FireS have `start_cooldown` too and are hidden the same way.

Project data: Rebellion Blade (`FireX`) was a Sword weapon, so Pro, who only has anima, could never use it. It is now Anima. Checked headlessly: with the cooldowns run out, Air, Water, Earth and Fire X all appear at X anima, and none appear at SS.

---

# Azuth's second summon did nothing (2026-12-03)

Reported: Azuth's summon sometimes does nothing in game. Summon Phantom, Summon Skeleton and Summon Elder Lich named the new unit after Azuth's current Magic (`phantom_11Azuth`). Each summon gives Tethered (-10 Magic for 5 turns). Once it wore off with the first phantom still alive, the next summon used the same name: `make_generic` refused the duplicate, `add_unit` found it already on the map, and Azuth still spent his turn and got another Tethered.

Project data: the three events now number each summon from the game variable `SummonSerial`, which only goes up, so names never repeat. Checked headlessly: a second summon after Tethered wore off now puts a second phantom on the map.

Ewan's, Knoll's and the MyUnit phantom summons use one fixed name per summoner (`phantom_<unit>`), so they cannot summon a second phantom while the first is alive. Left as is.

---

# Azuth's Magic debuff stayed after his summon died (2026-12-03)

Reported: Tethered (-10 Magic per stack) was not removed when Azuth's summon died. `Global Tethered_Remove` (unit death) only ran for units with the `Summon` tag, and the phantom classes `Phantom_Azuth1/2/3` do not have it. The Elder Lich summon makes a plain `Lich`, but the event looked for `Lich_Azuth`, so its 3 stacks never came off either.

Project data: the event now recognises Azuth's summons by name (`phantom_<n>Azuth`, `Skeleton_<n>Azuth`, `ElderLich_<n>Azuth`) and removes 1, 2 or 3 stacks to match what each summon gave. Call From The Grave's phantoms (`phantom1_Azuth` and so on) give no Tethered and are not matched, and neither is an ordinary enemy Lich. Checked headlessly: a phantom's death takes Azuth from 1 Magic back to 11, and an enemy's death leaves Tethered alone.
