

#SAVE AS CHUNKS OR IT WILL BREAK THE REPO AND DECREASE GAME PERFORMANCE


# Engine setup (changed 2026-11-25)

The project is now in the format of the current Lex Talionis engine (serialization version 1).
**The old engine (August 2025 build) can no longer open it. Do not open the project with the old editor:**
it does not check the version and can damage the data.

1. Install Python 3.12.
2. Clone `https://gitlab.com/rainlash/lt-maker` and check out commit `8c7eb966f`.
3. Replace its `app` folder with the one in `app.zip` from this repo (the engine with FE8R's changes).
4. `pip install -r requirements_editor.txt`, then `python run_editor.py` and open `FE8R.ltproj`.
5. In the editor's preferences turn on **Save Data in Chunks**. It is off by default in the new editor.

What FE8R changes in the engine, and how it was checked, is in `ENGINE_CHANGES.md`. The same changes as a patch
against that commit: `engine_backup/fe8r_port_on_latest_8c7eb96.patch`.
The last commit in the old format is `d8b02fd6`.


# Tutorial
## need to explain:
```
Weapon changes (Flash Step, Lance Guard, etc.)
The Elemental combo system.
Affinity Strike
Pairup
How arsenals work
promotions and master seal, including trainees
boss healthbars
consumable items having 2 modes of use.
cooldowns?


```
## ideas

you will use anna as the tutorial unit


you get a few scripted fights that need elemental combos to oneshot the enemy, otherwise they regen to full at the start of the turn. probably a high hp brigand without a weapon, stationary.

chests(weapon rack?) that let you change loadout, sword/axe/lance/bow of different elements, should probably add magic too
anna will change class when touching a chest(maybe they will be different units enterely? so the inventory swap is easier)

have two annas, one physical and one magical, to set up combos, pairup and so on













##To do - high priority on top


*Update Item/Skill UI to multi-page format.


*Add tutorial


*Update weapon evolution


*Finish weapon rebalance for Ephraim route


*rebalance DG unit stats


*add a random enemy feats mode


*make all difficulty toggles either a proper selection at the start, or in the options menu

