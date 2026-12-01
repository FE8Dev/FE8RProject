"""
FE8R weapon evolution table; see weapon_evolution.py for how it is used.
Generated from the Global_WeaponEvolution event by gen_evolution_table.py, then edited by hand:
Tyrande's second staff chain (180, 300), Atlas's World Vision (420), Jack's Heated Axe (120),
Oliver's Scare (120),
Fajar's Dawn Blade (180, and Dawnbringer now replaces Dawn Seeker) and Wally's Area Heal (1).
Tiers moved to the rank their weapon needs, so the unit can use it when it arrives: Gerik's Power Lance
(180 to 360), Nyx's Last Breath (420 to 480), Ewan's Ragnarok (470 to 480).
Gerik's bows follow their ranks (Sky Rocket 360 to 180, Ashen Bolt 420 to 360). Lindsey's Common Goal
replaces Shared Burden and Together We Stand replaces Common Goal.
Colm's Swap Dagger (rank A) comes at 240, not 120. Regenerating loses those edits.

A unit's entry is chain(arsenal, tier, tier, ...). A tier is
    tier(needs, adds, removes=[], equip=..., has=..., alert=..., extra=None)
needs    rank points required by weapon type: {'Sword': 120}, or several types for a combined weapon
adds     items put into the arsenal
removes  items taken out of it
equip    the item equipped afterwards. Left out: the first item added. None: nothing is equipped
has      the item whose presence means the tier was already given. Left out: the first item added
alert    the banner text, shown with the first added item's icon; or a list of (text, icon item)
extra    a further condition, as a Python expression about `unit`
An item in adds or removes that belongs in another multi-item is written ('Other_Arsenal', 'Item').
"""

_FIRST = object()

def tier(needs, adds, removes=(), equip=_FIRST, has=None, alert=None, extra=None):
    first = adds[0] if isinstance(adds[0], str) else adds[0][1]
    if isinstance(alert, str):
        alert = [(alert, first)]
    return {'needs': dict(needs), 'adds': list(adds), 'removes': list(removes),
            'equip': first if equip is _FIRST else equip, 'has': has or first,
            'alerts': list(alert or []), 'extra': extra}

def chain(arsenal, *tiers):
    """Fills in the chain's arsenal for every item that does not name its own"""
    for t in tiers:
        t['adds'] = [(arsenal, item) if isinstance(item, str) else tuple(item) for item in t['adds']]
        t['removes'] = [(arsenal, item) if isinstance(item, str) else tuple(item) for item in t['removes']]
        # The tier is held once `has` is in the arsenal that item goes into
        t['arsenal'] = next((home for home, item in t['adds'] if item == t['has']), t['adds'][0][0])
    return list(tiers)

CHAINS = {
    'Eirika': chain('Eirikas_Arsenal',
        # Sword
        tier({'Sword': 120}, ['Gold_Estoc'], removes=['Rapier'], alert="Eirika's sword evolved!", extra="not has_skill(unit, 'Eirika_Legend')"),
        tier({'Sword': 240}, ['Noble_Rapier'], removes=['Gold_Estoc'], alert="Eirika's sword evolved!", extra="not has_skill(unit, 'Eirika_Legend')"),
        tier({'Sword': 360}, ['Royal_Rapier'], removes=['Noble_Rapier'], alert="Eirika's sword evolved!", extra="not has_skill(unit, 'Eirika_Legend')"),
        # Light
        tier({'Light': 1}, ['Gentle_Light'], alert='Eirika gained access to prf Light magic!'),
        tier({'Light': 180}, ['Bright_Burst'], removes=['Gentle_Light'], alert="Eirika's Light magic evolved!"),
        tier({'Light': 360}, ['Royal_Nova'], removes=['Gentle_Light', 'Bright_Burst'], alert="Eirika's Light magic evolved!"),
        # Dark
        tier({'Dark': 1}, ['Chaos_Rend'], alert='Eirika gained access to prf Dark magic!'),
        tier({'Dark': 180}, ['Chaos_Ripple'], removes=['Chaos_Rend'], alert="Eirika's Dark magic evolved!"),
        tier({'Dark': 360}, ['Chaos_Unbound'], removes=['Chaos_Rend', 'Chaos_Ripple'], alert="Eirika's Dark magic evolved!"),
        # Anima
        tier({'Anima': 1}, ['Bolt_Stab'], alert='Eirika gained access to prf Anima magic!'),
        tier({'Anima': 180}, ['Compressed_Bolt'], removes=['Bolt_Stab'], alert="Eirika's Anima magic evolved!"),
        tier({'Anima': 360}, ['Aegis_Flash'], removes=['Bolt_Stab', 'Compressed_Bolt'], alert="Eirika's Anima magic evolved!"),
    ),

    'Ephraim': chain('Ephraims_Arsenal',
        # Lance
        tier({'Lance': 120}, ['Eldur'], removes=['Reginleif'], alert="Ephraim's lance evolved!", extra="not has_skill(unit, 'Ephraim_Legend')"),
        tier({'Lance': 240}, ['Einherjar'], removes=['Eldur', 'Reginleif'], alert="Ephraim's lance evolved!", extra="not has_skill(unit, 'Ephraim_Legend')"),
        tier({'Lance': 360}, ['Beowulf'], removes=['Einherjar', 'Eldur', 'Reginleif'], alert="Ephraim's lance evolved!", extra="not has_skill(unit, 'Ephraim_Legend')"),
        # Dark
        tier({'Dark': 1}, ['Shadow_Stab'], alert='Ephraim gained access to prf Dark!'),
        tier({'Dark': 180}, ['Piercing_Dark'], removes=['Shadow_Stab'], alert="Ephraim's Dark magic has evolved!"),
        tier({'Dark': 360}, ['Bulrag'], removes=['Shadow_Stab', 'Piercing_Dark'], alert="Ephraim's Dark magic has evolved!"),
        # Sword
        tier({'Sword': 1}, ['Ward_Sword_Ephraim'], alert='Ephraim gained access to prf Sword!'),
        tier({'Sword': 180}, ['Spell_Bane'], removes=['Ward_Sword_Ephraim'], alert="Ephraim's sword evolved!"),
        tier({'Sword': 360}, ['Spell_Cutter'], removes=['Ward_Sword_Ephraim', 'Spell_Bane'], alert="Ephraim's sword evolved!"),
        # Axe
        tier({'Axe': 1}, ['Lava_Axe_Ephraim'], alert='Ephraim gained access to prf Axe!'),
        tier({'Axe': 180}, ['Scorch_Axe'], removes=['Lava_Axe_Ephraim'], alert="Ephraim's axe evolved!"),
        tier({'Axe': 360}, ['Nova_Axe_Ephraim'], removes=['Lava_Axe_Ephraim', 'Scorch_Axe'], alert="Ephraim's axe evolved!"),
    ),

    'Seth': chain('Seths_Arsenal',
        # Lance
        tier({'Lance': 420}, ['Silvers_Champion'], removes=['Guiding_Lance', 'Regal_Lance'], alert="Seth's lance evolved!", extra="has_skill(unit, 'Seths_Personal')"),
        tier({'Lance': 480}, ['Eternal_Duty'], removes=['Guiding_Lance', 'Regal_Lance', 'Silvers_Champion'], alert="Seth's lance evolved!", extra="has_skill(unit, 'Seths_Personal')"),
        # Light
        tier({'Light': 1}, ['Silvers_Light'], alert='Seth gained access to prf Light magic!'),
        tier({'Light': 180}, ['Silvers_Burst'], removes=['Silvers_Light'], alert="Seth's Light magic evolved!"),
        tier({'Light': 360}, ['Silvers_Aura'], removes=['Silvers_Light', 'Silvers_Burst'], alert="Seth's Light magic evolved!"),
        # Sword
        tier({'Sword': 1}, ['Wound_Sword'], alert='Seth gained access to prf Swords!'),
        tier({'Sword': 180}, ['Blood_Sword'], removes=['Wound_Sword'], alert="Seth's sword evolved!"),
        tier({'Sword': 360}, ['High_Expectations'], removes=['Wound_Sword', 'Blood_Sword'], alert="Seth's sword evolved!"),
    ),

    'Franz': chain('Franzs_Arsenal',
        # Sword
        tier({'Sword': 120}, ['Burning_Longsword_Melee_Franz'], removes=['Squires_Sword'], alert="Franz's sword evolved!"),
        tier({'Sword': 240}, ['Arcane_Sword'], removes=['Squires_Sword', 'Burning_Longsword_Melee_Franz'], alert="Franz's sword evolved!"),
        tier({'Sword': 420}, ['Excel_Sword'], removes=['Squires_Sword', 'Burning_Longsword_Melee_Franz', 'Arcane_Sword'], alert="Franz's sword evolved!"),
        tier({'Sword': 480}, ['Ashbringer'], removes=['Squires_Sword', 'Burning_Longsword_Melee_Franz', 'Arcane_Sword', 'Excel_Sword'], alert="Franz's sword evolved!"),
        # Lance
        tier({'Lance': 1}, ['Squires_Lance'], alert='Franz gained access to prf Lances!'),
        tier({'Lance': 120}, ['Paladins_Lance'], removes=['Squires_Lance'], alert="Franz's lance evolved!"),
        tier({'Lance': 240}, ['Righteous_Lance'], removes=['Squires_Lance', 'Paladins_Lance'], alert="Franz's lance evolved!"),
        tier({'Lance': 420}, ['Seraph_Lance'], removes=['Squires_Lance', 'Paladins_Lance', 'Righteous_Lance'], alert="Franz's lance evolved!"),
        # Anima
        tier({'Anima': 1}, ['Mage_Shine_Franz'], alert=[('Franz gained access to prf Anima!', 'Sage_Knights_Light')]),
        tier({'Anima': 180}, ['Sage_Knights_Light'], removes=['Mage_Shine_Franz'], alert="Franz's Anima spell evolved!"),
        tier({'Anima': 360}, ['Arcadia'], removes=['Mage_Shine_Franz', 'Sage_Knights_Light'], alert="Franz's Anima spell evolved!"),
        # Axe
        tier({'Axe': 1}, ['Aqua_Gale'], alert='Franz gained access to prf Axes!'),
        tier({'Axe': 180}, ['Raging_Storm'], removes=['Aqua_Gale'], alert="Franz's Axe evolved!"),
        tier({'Axe': 360}, ['Typhoon'], removes=['Aqua_Gale', 'Raging_Storm'], alert="Franz's Axe spell evolved!"),
    ),

    'Gilliam': chain('Gilliams_Arsenal',
        # Lance
        tier({'Lance': 120}, ['Stoic_Guard'], removes=['Guards_Greatlance'], alert="Gilliam's lance evolved!"),
        tier({'Lance': 240}, ['Heavy_Impact'], removes=['Guards_Greatlance', 'Stoic_Guard'], alert="Gilliam's lance evolved!"),
        tier({'Lance': 420}, ['Immovable'], removes=['Guards_Greatlance', 'Stoic_Guard', 'Heavy_Impact'], alert="Gilliam's lance evolved!"),
        tier({'Lance': 480}, ['Impassable_Core'], removes=['Guards_Greatlance', 'Stoic_Guard', 'Heavy_Impact', 'Immovable'], alert="Gilliam's lance evolved!"),
        # Sword
        tier({'Sword': 180}, ['Armor_Ripper'], removes=['Claymore'], alert="Gilliam's sword evolved!"),
        tier({'Sword': 360}, ['Armors_Bane'], removes=['Claymore', 'Armor_Ripper'], alert="Gilliam's sword evolved!"),
        # Bow
        tier({'Bow': 1}, ['Siege_Bow'], alert='Gilliam gained access to prf Bows!'),
        tier({'Bow': 180}, ['Wallbreaker'], removes=['Siege_Bow'], alert="Gilliam's bow evolved!"),
        tier({'Bow': 360}, ['Thunders_Rage'], removes=['Siege_Bow', 'Wallbreaker'], alert="Gilliam's bow evolved!"),
        tier({'Bow': 480}, ['Caladbolg'], removes=['Siege_Bow', 'Wallbreaker', 'Thunders_Rage'], alert="Gilliam's bow evolved!"),
    ),

    'Vanessa': chain('Vanessas_Arsenal',
        # Lance
        tier({'Lance': 120}, ['Winds_Guide'], removes=['Winds_Shard'], alert="Vanessa's lance evolved!"),
        tier({'Lance': 240}, ['Gale_Spear'], removes=['Winds_Shard', 'Winds_Guide'], alert="Vanessa's lance evolved!"),
        tier({'Lance': 420}, ['Wings_Of_Duty'], removes=['Winds_Shard', 'Winds_Guide', 'Gale_Spear'], alert="Vanessa's lance evolved!"),
        tier({'Lance': 480}, ['Chastiefol'], removes=['Winds_Shard', 'Winds_Guide', 'Gale_Spear', 'Wings_Of_Duty'], alert="Vanessa's lance evolved!"),
        # Sword
        tier({'Sword': 1}, ['Fales_Wind'], alert='Vanessa gained access to prf Swords!'),
        tier({'Sword': 180}, ['Fales_Storm'], removes=['Fales_Wind'], alert="Vanessa's sword evolved!"),
        tier({'Sword': 360}, ['Fales_Tempest'], removes=['Fales_Wind', 'Fales_Storm'], alert="Vanessa's sword evolved!"),
        # Bow
        tier({'Bow': 1}, ['Heatrock_Bow'], alert='Vanessa gained access to prf Bows!'),
        tier({'Bow': 180}, ['Magma_Bow'], removes=['Heatrock_Bow'], alert="Vanessa's bow evolved!"),
        tier({'Bow': 360}, ['Eruption_Bow'], removes=['Heatrock_Bow', 'Magma_Bow'], alert="Vanessa's bow evolved!"),
        # Staff
        tier({'Staff': 1}, ['Line_of_Duty'], alert='Vanessa gained access to prf Staves!'),
        tier({'Staff': 180}, ['Healing_Wave'], removes=['Line_of_Duty'], alert="Vanessa's Staff evolved!"),
        tier({'Staff': 360}, ['Lifeline'], removes=['Line_of_Duty', 'Healing_Wave'], alert="Vanessa's Staff evolved!"),
    ),

    'Moulder': chain('Moulders_Arsenal',
        # Staff
        tier({'Staff': 120}, ['Wiseman_Staff'], removes=['Wooden_Staff'], alert="Moulder's staff evolved!"),
        tier({'Staff': 240}, ['Masters_Staff'], removes=['Wooden_Staff', 'Wiseman_Staff'], alert="Moulder's staff evolved!"),
        tier({'Staff': 420}, ['Journeys_End'], removes=['Wooden_Staff', 'Wiseman_Staff', 'Masters_Staff'], alert="Moulder's staff evolved!"),
        # Light
        tier({'Light': 1}, ['Light_Blades'], alert='Moulder gained access to prf Light!'),
        tier({'Light': 180}, ['Shining_Blades_Moulder'], removes=['Light_Blades'], alert="Moulder's Light magic evolved!"),
        tier({'Light': 360}, ['Rain_Of_Blades'], removes=['Light_Blades', 'Shining_Blades_Moulder'], alert="Moulder's Light magic evolved!"),
        # Anima
        tier({'Anima': 1}, ['Quake_Bolt'], alert='Moulder gained access to prf Anima!'),
        tier({'Anima': 180}, ['Disaster'], removes=['Quake_Bolt'], alert="Moulder's Anima magic evolved!"),
        tier({'Anima': 360}, ['Terra_Retribution'], removes=['Quake_Bolt', 'Disaster'], alert="Moulder's Anima magic evolved!"),
        # Axe
        tier({'Axe': 1}, ['Light_Axe'], alert='Moulder gained access to prf Axes!'),
        tier({'Axe': 180}, ['Smite_Axe'], removes=['Light_Axe'], alert="Moulder's axe evolved!"),
        tier({'Axe': 360}, ['Judgement_Axe'], removes=['Light_Axe', 'Smite_Axe'], alert="Moulder's axe evolved!"),
        tier({'Axe': 480}, ['Sacred_Ritta'], removes=['Light_Axe', 'Smite_Axe', 'Judgement_Axe'], alert="Moulder's axe evolved!"),
    ),

    'Ross': chain('Ross_Arsenal',
        # Axe
        tier({'Axe': 120}, ['Thin_Axe_Ross'], removes=['Hatchet'], alert="Ross's axe evolved!"),
        tier({'Axe': 240}, ['Throwing_Axe'], removes=['Hatchet', 'Thin_Axe_Ross'], alert="Ross's axe evolved!"),
        tier({'Axe': 420}, ['Heros_Tomahawk'], removes=['Hatchet', 'Thin_Axe_Ross', 'Throwing_Axe'], alert="Ross's axe evolved!"),
        tier({'Axe': 480}, ['Hopebringer'], removes=['Hatchet', 'Thin_Axe_Ross', 'Throwing_Axe', 'Heros_Tomahawk'], alert="Ross's axe evolved!"),
        # Bow
        tier({'Bow': 1}, ['Torch_Bow_Ross'], alert='Ross gained access to prf Bows!'),
        tier({'Bow': 180}, ['Hotwood_Bow'], removes=['Torch_Bow_Ross'], alert="Ross's bow evolved!"),
        tier({'Bow': 360}, ['Ifrit_Bow'], removes=['Torch_Bow_Ross', 'Hotwood_Bow'], alert="Ross's bow evolved!"),
        # Dark
        tier({'Dark': 1}, ['Tribal_Fire'], alert='Ross gained access to prf Dark!'),
        tier({'Dark': 180}, ['Inner_Pain'], removes=['Tribal_Fire'], alert="Ross's Dark magic evolved!"),
        tier({'Dark': 360}, ['Asunas_Wrath'], removes=['Tribal_Fire', 'Inner_Pain'], alert="Ross's Dark magic evolved!"),
        # Monster
        tier({'Monster': 1}, ['Training_Stone_Ross'], alert='Ross gained access to prf Monster!'),
        tier({'Monster': 360}, ['Aether_Breath'], removes=['Training_Stone_Ross'], alert="Ross's monster weapon evolved!"),
        tier({'Monster': 420}, ['Void_Breath'], removes=['Training_Stone_Ross', 'Aether_Breath'], alert="Ross's monster weapon evolved!"),
    ),

    'Garcia': chain('Garcias_Arsenal',
        # Axe
        tier({'Axe': 120}, ['Boom_Axe_Garcia', 'Boom_Axe_Garcia_Blast'], removes=['Charred_Axe'], alert="Garcia's axe evolved!"),
        tier({'Axe': 240}, ['Burst_Axe', 'Burst_Axe_Blast'], removes=['Charred_Axe', 'Boom_Axe_Garcia', 'Boom_Axe_Garcia_Blast'], alert="Garcia's axe evolved!"),
        tier({'Axe': 420}, ['Doom_Axe', 'Doom_Axe_Blast'], removes=['Charred_Axe', 'Burst_Axe', 'Burst_Axe_Blast', 'Boom_Axe_Garcia', 'Boom_Axe_Garcia_Blast'], alert="Garcia's axe evolved!"),
        # Sword
        tier({'Sword': 1}, ['Minds_Edge_Garcia'], alert='Garcia gained access to prf Swords!'),
        tier({'Sword': 180}, ['Degradation'], removes=['Minds_Edge_Garcia'], alert="Garcia's sword evolved!"),
        tier({'Sword': 360}, ['Hysteria_Garcia'], removes=['Minds_Edge_Garcia', 'Degradation'], alert="Garcia's sword evolved!"),
        tier({'Sword': 480}, ['Rage_Storm'], removes=['Minds_Edge_Garcia', 'Degradation', 'Hysteria_Garcia'], alert="Garcia's sword evolved!"),
        # Bow
        tier({'Bow': 1}, ['Bowgun'], alert='Garcia gained access to prf Bows!'),
        tier({'Bow': 180}, ['Crossbow'], removes=['Bowgun'], alert="Garcia's bow evolved!"),
        tier({'Bow': 360}, ['Arbalest'], removes=['Bowgun', 'Crossbow'], alert="Garcia's bow evolved!"),
    ),

    'Neimi': chain('Neimis_Arsenal',
        # Bow
        tier({'Bow': 120}, ['Firetip_Bow'], removes=['Manawood_Bow'], alert="Neimi's bow evolved!"),
        tier({'Bow': 240}, ['Emberwood_Bow'], removes=['Manawood_Bow', 'Firetip_Bow'], alert="Neimi's bow evolved!"),
        tier({'Bow': 420}, ['Zethlas_Legacy'], removes=['Manawood_Bow', 'Firetip_Bow', 'Emberwood_Bow'], alert="Neimi's bow evolved!"),
        tier({'Bow': 480}, ['Sylvania'], removes=['Manawood_Bow', 'Firetip_Bow', 'Emberwood_Bow', 'Zethlas_Legacy'], alert="Neimi's bow evolved!"),
        # Sword
        tier({'Sword': 1}, ['Gem_Sword'], alert='Neimi gained access to prf Swords!'),
        tier({'Sword': 180}, ['Diamond_Sword'], removes=['Gem_Sword'], alert="Neimi's sword evolved!"),
        tier({'Sword': 360}, ['Soul_Sword'], removes=['Gem_Sword', 'Diamond_Sword'], alert="Neimi's sword evolved!"),
        # Light
        tier({'Light': 1}, ['Heat_Ray'], alert='Neimi gained access to prf Light!'),
        tier({'Light': 180}, ['Wyrms_Breath'], removes=['Heat_Ray'], alert="Neimi's Light magic evolved!"),
        tier({'Light': 360}, ['Disintegrator'], removes=['Heat_Ray', 'Wyrms_Breath'], alert="Neimi's Light magic evolved!"),
        # Lance
        tier({'Lance': 1}, ['Spirit_Naginata'], alert='Neimi gained access to prf Lances!'),
        tier({'Lance': 180}, ['Sacred_Naginata'], removes=['Spirit_Naginata'], alert="Neimi's Lance evolved!"),
        tier({'Lance': 360}, ['Amaterasu'], removes=['Spirit_Naginata', 'Sacred_Naginata'], alert="Neimi's Lance evolved!"),
    ),

    'Colm': chain('Colms_Arsenal',
        # Sword
        tier({'Sword': 120}, ['Bright_Dagger'], removes=['Shiny_Dagger'], alert="Colm's sword evolved!"),
        tier({'Sword': 240}, ['Glimmer_Dagger', 'Glimmer_Dagger_Multi', 'Swap_Dagger'], removes=['Shiny_Dagger', 'Bright_Dagger', 'Swap_Dagger'], alert="Colm's sword evolved!"),
        tier({'Sword': 420}, ['Flash_Point', 'Flash_Point_Multi', 'Swap_Dagger'], removes=['Shiny_Dagger', 'Bright_Dagger', 'Glimmer_Dagger', 'Glimmer_Dagger_Multi', 'Swap_Dagger'], alert=[("Colm's sword evolved!", 'Glimmer_Dagger')]),
        tier({'Sword': 480}, ['Flash_Point', 'Flash_Point_Multi', 'Necro_Fang'], removes=['Shiny_Dagger', 'Bright_Dagger', 'Glimmer_Dagger', 'Flash_Point', 'Glimmer_Dagger_Multi', 'Flash_Point_Multi', 'Swap_Dagger'], has='Necro_Fang', alert=[("Colm's sword evolved!", 'Necro_Fang')]),
        # Axe
        tier({'Axe': 1}, ['Warped_Axe'], alert='Colm gained access to prf Axes!'),
        tier({'Axe': 180}, ['Serpent_Axe'], removes=['Warped_Axe'], alert="Colm's axe evolved!"),
        tier({'Axe': 360}, ['Python_Axe'], removes=['Warped_Axe', 'Serpent_Axe'], alert="Colm's axe evolved!"),
        # Bow
        tier({'Bow': 1}, ['Smoke_Bow'], alert='Colm gained access to prf Bows!'),
        tier({'Bow': 180}, ['Hidden_Bow'], removes=['Smoke_Bow'], alert="Colm's bow evolved!"),
        tier({'Bow': 360}, ['Ghost_Bow'], removes=['Smoke_Bow', 'Hidden_Bow'], alert="Colm's bow evolved!"),
        # Monster
        tier({'Monster': 1}, ['Thieving_Claw'], alert='Colm gained access to prf Monster!'),
        tier({'Monster': 180}, ['Rogue_Claw'], removes=['Thieving_Claw'], alert="Colm's Monster weapon evolved!"),
        tier({'Monster': 360}, ['Vile_Claw'], removes=['Thieving_Claw', 'Rogue_Claw'], alert="Colm's Monster weapon evolved!"),
    ),

    'Artur': chain('Arturs_Arsenal',
        # Light
        tier({'Light': 120}, ['Frostsweep'], removes=['Ice_Smite'], alert="Artur's Light magic evolved!"),
        tier({'Light': 240}, ['Crusade_of_Ice_Artur'], removes=['Ice_Smite', 'Frostsweep'], alert="Artur's Light magic evolved!"),
        tier({'Light': 420}, ['Aura_Glacier_Artur'], removes=['Ice_Smite', 'Frostsweep', 'Crusade_of_Ice_Artur'], alert="Artur's Light magic evolved!"),
        tier({'Light': 480}, ['Cold_Light'], removes=['Aura_Glacier_Artur', 'Ice_Smite', 'Frostsweep', 'Crusade_of_Ice_Artur'], alert="Artur's Light magic evolved!"),
        # Lance
        tier({'Lance': 1}, ['Grace_Lance'], alert='Artur gained access to prf Lances!'),
        tier({'Lance': 180}, ['Angel_Lance'], removes=['Grace_Lance'], alert="Artur's lance evolved!"),
        tier({'Lance': 360}, ['Goddess_Lance'], removes=['Grace_Lance', 'Angel_Lance'], alert="Artur's lance evolved!"),
        # Staff
        tier({'Staff': 1}, ['Rain_Staff'], alert='Artur gained access to prf Staffs!'),
        tier({'Staff': 180}, ['Storm_Staff'], removes=['Rain_Staff'], alert="Artur's staff evolved!"),
        tier({'Staff': 360}, ['Typhoon_Staff'], removes=['Rain_Staff', 'Storm_Staff'], alert="Artur's staff evolved!"),
        # Sword
        tier({'Sword': 1}, ['Experimental'], alert='Artur gained access to prf Swords!'),
        tier({'Sword': 180}, ['Branded_Sword'], removes=['Experimental'], alert="Artur's sword evolved!"),
        tier({'Sword': 360}, ['Flametongue'], removes=['Experimental', 'Branded_Sword'], alert="Artur's sword evolved!"),
    ),

    'Lute': chain('Lutes_Arsenal',
        # Dark
        tier({'Dark': 120}, ['Nazonians_Trap'], removes=['Nazonians_Lure'], alert="Lute's Dark magic evolved!"),
        tier({'Dark': 240}, ['Nazonians_Pull', 'Dark_Shot'], removes=['Nazonians_Lure', 'Nazonians_Trap'], alert="Lute's Dark magic evolved!"),
        tier({'Dark': 360}, ['Dark_Burst'], removes=['Nazonians_Lure', 'Nazonians_Trap', 'Dark_Shot'], equip='Nazonians_Pull', alert="Lute's Dark magic evolved!"),
        tier({'Dark': 420}, ['Nazonians_Grasp'], removes=['Nazonians_Lure', 'Nazonians_Trap', 'Nazonians_Pull', 'Dark_Shot'], alert="Lute's Dark magic evolved!"),
        tier({'Dark': 480}, ['Dark_Meteor'], removes=['Nazonians_Lure', 'Nazonians_Trap', 'Nazonians_Pull', 'Dark_Shot', 'Dark_Burst'], equip='Nazonians_Grasp', alert="Lute's Dark magic evolved!"),
        # Anima
        tier({'Anima': 120}, ['Falibrian_Trap'], removes=['Falibrian_Lure'], alert="Lute's Anima magic evolved!"),
        tier({'Anima': 240}, ['Falibrian_Snare'], removes=['Falibrian_Lure', 'Falibrian_Trap'], alert="Lute's Anima magic evolved!"),
        tier({'Anima': 300}, ['Level_158'], alert="Lute's Anima magic evolved!"),
        tier({'Anima': 420}, ['Falibrian_Clutch'], removes=['Falibrian_Lure', 'Falibrian_Trap', 'Falibrian_Snare'], alert="Lute's Anima magic evolved!"),
        # Sword
        tier({'Sword': 1}, ['Wind_Edge'], alert='Lute gained access to prf Swords!'),
        tier({'Sword': 180}, ['Storm_Edge'], removes=['Wind_Edge'], alert="Lute's sword evolved!"),
        tier({'Sword': 360}, ['Tempest_Edge'], removes=['Wind_Edge', 'Storm_Edge'], alert="Lute's sword evolved!"),
        tier({'Sword': 480}, ['Exphyr'], removes=['Wind_Edge', 'Storm_Edge', 'Tempest_Edge'], alert="Lute's sword evolved!"),
    ),

    'Natasha': chain('Natashas_Arsenal',
        # Staff
        tier({'Staff': 120}, ['Fairy_Staff', 'Fairy_Staff_Blast'], removes=['Frost_Staff'], alert="Natasha's staff evolved!"),
        tier({'Staff': 240}, ['Blizzard_Staff', 'Blizzard_Staff_Blast'], removes=['Frost_Staff', 'Fairy_Staff', 'Fairy_Staff_Blast'], alert="Natasha's staff evolved!"),
        tier({'Staff': 420}, ['Snowfairy_Staff', 'Snowfairy_Staff_Blast'], removes=['Frost_Staff', 'Fairy_Staff', 'Fairy_Staff_Blast', 'Blizzard_Staff', 'Blizzard_Staff_Blast'], alert="Natasha's staff evolved!"),
        # Light
        tier({'Light': 1}, ['Pure_Devotion'], alert='Natasha gained access to prf Light!'),
        tier({'Light': 180}, ['Innocent_Light'], removes=['Pure_Devotion'], alert="Natasha's Light magic evolved!"),
        tier({'Light': 360}, ['Divine_Reward'], removes=['Pure_Devotion', 'Innocent_Light'], alert="Natasha's Light magic evolved!"),
        tier({'Light': 480}, ['Heavens_Tome'], removes=['Pure_Devotion', 'Innocent_Light', 'Divine_Reward'], alert="Natasha's Light magic evolved!"),
        # Lance
        tier({'Lance': 1}, ['Righteous_Wind'], alert='Natasha gained access to prf Lances!'),
        tier({'Lance': 180}, ['Holy_Tempest'], removes=['Righteous_Wind'], alert="Natasha's lance evolved!"),
        tier({'Lance': 360}, ['Joyous_Victory'], removes=['Righteous_Wind', 'Holy_Tempest'], alert="Natasha's lance evolved!"),
        # Sword
        tier({'Sword': 1}, ['Natasha_Dagger_E'], alert='Natasha gained access to prf Swords!', extra="'Thief' in unit.tags"),
        tier({'Sword': 120}, ['Natasha_Dagger_C'], removes=['Natasha_Dagger_E'], alert="Natasha's sword evolved!", extra="'Thief' in unit.tags"),
        tier({'Sword': 240}, ['Natasha_Dagger_A'], removes=['Natasha_Dagger_E', 'Natasha_Dagger_C'], alert="Natasha's sword evolved!", extra="'Thief' in unit.tags"),
        tier({'Sword': 420}, ['Natasha_Dagger_SSS'], removes=['Natasha_Dagger_E', 'Natasha_Dagger_C', 'Natasha_Dagger_A'], alert="Natasha's sword evolved!", extra="'Thief' in unit.tags"),
        tier({'Sword': 480}, ['Natasha_Dagger_X'], removes=['Natasha_Dagger_E', 'Natasha_Dagger_C', 'Natasha_Dagger_A', 'Natasha_Dagger_SSS'], alert="Natasha's sword evolved!", extra="'Thief' in unit.tags"),
    ),

    'Joshua': chain('Joshuas_Arsenal',
        # Sword
        tier({'Sword': 180}, ['Taicho_No_Ken'], removes=['Kakeruken'], alert="Joshua's sword evolved!"),
        tier({'Sword': 240}, ['Kaze_No_Ken'], removes=['Katana_Joshua'], alert="Joshua's sword evolved!"),
        tier({'Sword': 360}, ['Kachi_No_Ken'], removes=['Kakeruken', 'Taicho_No_Ken'], alert="Joshua's sword evolved!"),
        tier({'Sword': 420}, ['Fuujinto'], removes=['Katana_Joshua', 'Kaze_No_Ken'], alert="Joshua's sword evolved!"),
        tier({'Sword': 480}, ['True_Audhulma', 'True_Excalibur'], removes=['Katana_Joshua', 'Kaze_No_Ken', 'Fuujinto'], alert="Joshua's sword evolved!"),
        # Axe
        tier({'Axe': 1}, ['Swift_Axe'], alert='Joshua gained access to prf Axes!'),
        tier({'Axe': 180}, ['Swift_Death'], removes=['Swift_Axe'], alert="Joshua's axe evolved!"),
        tier({'Axe': 360}, ['Dark_Death'], removes=['Swift_Axe', 'Swift_Death'], alert="Joshua's axe evolved!"),
        # Lance
        tier({'Lance': 1}, ['Sand_Naginata'], alert='Joshua gained access to prf Lances!'),
        tier({'Lance': 180}, ['Desert_Naginata'], removes=['Sand_Naginata'], alert="Joshua's lance evolved!"),
        tier({'Lance': 360}, ['Royal_Naginata'], removes=['Sand_Naginata', 'Desert_Naginata'], alert="Joshua's lance evolved!"),
        # Anima
        tier({'Anima': 1}, ['Gale'], alert='Joshua gained access to prf Anima!'),
        tier({'Anima': 300}, ['Power_Gale'], removes=['Gale'], alert="Joshua's Anima magic evolved!"),
        tier({'Anima': 480}, ['True_Excalibur'], removes=['Gale', 'Power_Gale'], alert="Joshua's Anima magic evolved!"),
    ),

    'Forde': chain('Fordes_Arsenal',
        # Sword
        tier({'Sword': 120}, ['Unrefined_Art'], removes=['Painting_Sword'], alert="Forde's sword evolved!"),
        tier({'Sword': 240}, ['Pastel_Sword'], removes=['Painting_Sword', 'Unrefined_Art'], alert="Forde's sword evolved!"),
        tier({'Sword': 420}, ['Shade_Of_Blue'], removes=['Painting_Sword', 'Unrefined_Art', 'Pastel_Sword'], alert="Forde's sword evolved!"),
        tier({'Sword': 480}, ['Arts_Death'], removes=['Painting_Sword', 'Unrefined_Art', 'Pastel_Sword', 'Shade_Of_Blue'], alert="Forde's sword evolved!"),
        # Dark
        tier({'Dark': 1}, ['Shaver_Forde'], alert='Forde gained access to prf Dark!'),
        tier({'Dark': 180}, ['Aircalibur_Forde'], removes=['Shaver_Forde'], alert="Forde's Dark magic evolved!"),
        tier({'Dark': 360}, ['Rexcalibur'], removes=['Shaver_Forde', 'Aircalibur_Forde'], alert="Forde's Dark magic evolved!"),
        # Lance
        tier({'Lance': 1}, ['Reinforced_Scythe'], alert='Forde gained access to prf Lances!'),
        tier({'Lance': 180}, ['Redwood_Scythe'], removes=['Reinforced_Scythe'], alert="Forde's scythe evolved!"),
        tier({'Lance': 360}, ['Ebony_Scythe'], removes=['Reinforced_Scythe', 'Redwood_Scythe'], alert="Forde's scythe evolved!"),
        # Bow
        tier({'Bow': 1}, ['Hot_And_Cold'], alert='Forde gained access to prf Bows!'),
        tier({'Bow': 180}, ['Paradox_Bow'], removes=['Hot_And_Cold'], alert="Forde's bow evolved!"),
        tier({'Bow': 360}, ['Contradictor'], removes=['Hot_And_Cold', 'Paradox_Bow'], alert="Forde's bow evolved!"),
    ),

    'Kyle': chain('Kyles_Arsenal',
        # Axe
        tier({'Axe': 120}, ['Ice_Club'], removes=['Ice_Pick_Kyle'], alert="Kyle's axe evolved!"),
        tier({'Axe': 240}, ['Ice_Tomahawk'], removes=['Ice_Pick_Kyle', 'Ice_Club'], alert="Kyle's axe evolved!"),
        tier({'Axe': 420}, ['Frozen_Tundra'], removes=['Ice_Pick_Kyle', 'Ice_Club', 'Ice_Tomahawk'], alert="Kyle's axe evolved!"),
        tier({'Axe': 480}, ['Jottum_Maze'], removes=['Ice_Pick_Kyle', 'Ice_Club', 'Ice_Tomahawk', 'Frozen_Tundra'], alert="Kyle's axe evolved!"),
        # Lance
        tier({'Lance': 1}, ['Simple_Greatlance'], alert='Kyle gained access to prf Lances!'),
        tier({'Lance': 180}, ['Careful_One'], removes=['Simple_Greatlance'], alert="Kyle's lance evolved!"),
        tier({'Lance': 360}, ['Reliable_One'], removes=['Simple_Greatlance', 'Careful_One'], alert="Kyle's lance evolved!"),
        # Sword
        tier({'Sword': 1}, ['Blastblade'], alert='Kyle gained access to prf Swords!'),
        tier({'Sword': 180}, ['Punisher'], removes=['Blastblade'], alert="Kyle's sword evolved!"),
        tier({'Sword': 360}, ['Lionheart'], removes=['Blastblade', 'Punisher'], alert="Kyle's sword evolved!"),
    ),

    'Tana': chain('Tanas_Arsenal',
        # Lance
        tier({'Lance': 120}, ['Urchin_Lance', ('Tanas_Stash', 'Urchin_Soup_Heal'), ('Tanas_Stash', 'Urchin_Soup_Buff')], removes=['Crab_Claw_Tana'], alert="Tana's lance evolved!"),
        tier({'Lance': 240}, [('Tanas_Stash', 'Lobster_Claw_Heal'), ('Tanas_Stash', 'Lobster_Claw_Buff'), 'Lobster_Lance'], removes=['Crab_Claw_Tana', 'Urchin_Lance'], equip='Lobster_Lance', has='Lobster_Lance', alert=[("Tana's lance evolved!", 'Lobster_Lance')]),
        tier({'Lance': 420}, [('Tanas_Stash', 'Ruler_Of_The_Sea_Heal'), ('Tanas_Stash', 'Ruler_Of_The_Sea_Buff'), 'Sea_Queens_Trident'], removes=['Crab_Claw_Tana', 'Urchin_Lance', 'Lobster_Lance'], equip='Sea_Queens_Trident', has='Sea_Queens_Trident', alert=[("Tana's lance evolved!", 'Sea_Queens_Trident')]),
        tier({'Lance': 480}, ['True_Vidofnir'], removes=['Crab_Claw_Tana', 'Urchin_Lance', 'Lobster_Lance', 'Sea_Queens_Trident'], alert="Tana's lance evolved!"),
        # Anima
        tier({'Anima': 1}, ['Tornado'], alert='Tana gained access to prf Anima magic!'),
        tier({'Anima': 180}, ['Hurricane'], removes=['Tornado'], alert="Tana's Anima magic evolved!"),
        tier({'Anima': 360}, ['Royal_Scorn'], removes=['Tornado', 'Hurricane'], alert="Tana's Anima magic evolved!"),
        # Bow
        tier({'Bow': 1}, ['Cold_Breeze'], alert='Tana gained access to prf Bows!'),
        tier({'Bow': 180}, ['Arctic_Wind'], removes=['Cold_Breeze'], alert="Tana's bow evolved!"),
        tier({'Bow': 360}, ['Ice_Queen'], removes=['Arctic_Wind', 'Cold_Breeze'], alert="Tana's bow evolved!"),
    ),

    'Amelia': chain('Amelias_Arsenal',
        # Lance
        tier({'Lance': 120}, ['Rising_Star'], removes=['Amelias_Lance'], alert="Amelia's lance evolved!"),
        tier({'Lance': 240}, ['Prodigy_Lance'], removes=['Amelias_Lance', 'Rising_Star'], alert="Amelia's lance evolved!"),
        tier({'Lance': 420}, ['Battle_Maiden'], removes=['Amelias_Lance', 'Rising_Star', 'Prodigy_Lance'], alert="Amelia's lance evolved!"),
        tier({'Lance': 480}, ['Bolt_Valkyrie'], removes=['Amelias_Lance', 'Rising_Star', 'Prodigy_Lance', 'Battle_Maiden'], alert="Amelia's lance evolved!"),
        # Axe
        tier({'Axe': 1}, ['Pulse_Axe', 'Pulse_Axe_Blast'], alert='Amelia gained access to prf Axes!'),
        tier({'Axe': 180}, ['Charged_Axe', 'Charged_Axe_Blast'], removes=['Pulse_Axe', 'Pulse_Axe_Blast'], alert="Amelia's axe evolved!"),
        tier({'Axe': 360}, ['Blitz_Axe', 'Blitz_Axe_Blast'], removes=['Pulse_Axe', 'Pulse_Axe_Blast', 'Charged_Axe', 'Charged_Axe_Blast'], alert="Amelia's axe evolved!"),
        # Light
        tier({'Light': 1}, ['Light_Sand'], alert='Amelia gained access to prf Light magic!'),
        tier({'Light': 180}, ['Lightstorm'], removes=['Light_Sand'], alert="Amelia's Light magic evolved!"),
        tier({'Light': 360}, ['Gaia_Purge'], removes=['Light_Sand', 'Lightstorm'], alert="Amelia's Light magic evolved!"),
        # Monster
        tier({'Monster': 1}, ['Training_Stone_Amelia'], alert='Amelia gained access to prf Monster!'),
        tier({'Monster': 300}, ['Thunder_Breath'], removes=['Training_Stone_Amelia'], alert="Amelia's monster weapon evolved!"),
        tier({'Monster': 420}, ['Black_Thunder_Breath'], removes=['Thunder_Breath', 'Training_Stone_Amelia'], alert="Amelia's monster weapon evolved!"),
    ),

    'Innes': chain('Innes_Arsenal',
        # Bow
        tier({'Bow': 300}, ['Party_Trick'], removes=['Innes_Bow'], alert="Innes's bow evolved!"),
        tier({'Bow': 360}, ['Serious_Shot'], removes=['Innes_Bow', 'Party_Trick'], alert="Innes's bow evolved!"),
        tier({'Bow': 420}, ['Perfect_Shot'], removes=['Innes_Bow', 'Party_Trick', 'Serious_Shot'], alert="Innes's bow evolved!"),
        tier({'Bow': 480}, ['True_Nidhogg'], removes=['Innes_Bow', 'Party_Trick', 'Serious_Shot', 'Perfect_Shot'], alert="Innes's bow evolved!"),
        # Sword
        tier({'Sword': 1}, ['Iceflame_Sword'], alert='Innes gained access to prf Swords!'),
        tier({'Sword': 180}, ['Wave_Sword_Innes'], removes=['Iceflame_Sword'], alert="Innes's sword evolved!"),
        tier({'Sword': 360}, ['Icecalibur'], removes=['Iceflame_Sword', 'Wave_Sword_Innes'], alert="Innes's sword evolved!"),
        # Lance
        tier({'Lance': 1}, ['Tide_Lance'], alert='Innes gained access to prf Lances!'),
        tier({'Lance': 180}, ['Sea_Royalty'], removes=['Tide_Lance'], alert="Innes's lance evolved!"),
        tier({'Lance': 360}, ['Dark_Ocean'], removes=['Tide_Lance', 'Sea_Royalty'], alert="Innes's lance evolved!"),
    ),

    'Gerik': chain('Geriks_Arsenal',
        # Sword
        tier({'Sword': 300}, ['Big_Job'], removes=['Odd_Job'], alert="Gerik's sword evolved!"),
        tier({'Sword': 360}, ['Tough_Job'], removes=['Odd_Job', 'Big_Job'], alert="Gerik's sword evolved!"),
        tier({'Sword': 420}, ['Desert_Tiger'], removes=['Odd_Job', 'Big_Job', 'Tough_Job'], alert="Gerik's sword evolved!"),
        tier({'Sword': 480}, ['Tiger_King'], removes=['Odd_Job', 'Big_Job', 'Tough_Job', 'Desert_Tiger'], alert="Gerik's sword evolved!"),
        # Axe
        tier({'Axe': 1}, ['Jolt_Axe'], alert='Gerik gained access to prf Axes!'),
        tier({'Axe': 180}, ['Power_Axe'], removes=['Jolt_Axe'], alert="Gerik's axe evolved!"),
        tier({'Axe': 360}, ['Surge_Axe'], removes=['Power_Axe', 'Jolt_Axe'], alert="Gerik's axe evolved!"),
        # Lance
        tier({'Lance': 1}, ['Massive_Lance'], alert='Gerik gained access to prf Lances!'),
        tier({'Lance': 360}, ['Power_Lance'], removes=['Massive_Lance'], alert="Gerik's lance evolved!"),
        tier({'Lance': 420}, ['World_Breaker'], removes=['Power_Lance', 'Massive_Lance'], alert="Gerik's lance evolved!"),
        # Bow
        tier({'Bow': 1}, ['Firebolt'], alert='Gerik gained access to prf Bows!'),
        tier({'Bow': 180}, ['Sky_Rocket'], removes=['Firebolt'], alert="Gerik's Bow evolved!"),
        tier({'Bow': 360}, ['Ashen_Bolt'], removes=['Firebolt', 'Sky_Rocket'], alert="Gerik's Bow evolved!"),
    ),

    'Tethys': chain('Tethys_Arsenal',
        # Light
        tier({'Light': 300}, ['Deserts_Spite'], removes=['Sun_Dance'], alert="Tethys's Light magic evolved!"),
        tier({'Light': 360}, ['Desert_Nova'], removes=['Sun_Dance', 'Deserts_Spite'], alert="Tethys's Light magic evolved!"),
        tier({'Light': 420}, ['Desert_Climax'], removes=['Sun_Dance', 'Deserts_Spite', 'Desert_Nova'], alert="Tethys's Light magic evolved!"),
        # Monster
        tier({'Monster': 1}, ['Arcane_Breath'], alert='Tethys gained access to prf Monster weapons!'),
        tier({'Monster': 360}, ['Ancient_Breath'], removes=['Arcane_Breath'], alert="Tethys's monster weapon evolved!"),
        tier({'Monster': 480}, ['Mythologic_Breath'], removes=['Ancient_Breath', 'Arcane_Breath'], alert="Tethys's monster weapon evolved!"),
        # Anima
        tier({'Anima': 1}, ['Desert_Snake'], alert='Tethys gained access to prf Anima!'),
        tier({'Anima': 360}, ['Sand_Tail_Crush'], removes=['Desert_Snake'], alert="Tethys's Anima magic evolved!"),
        tier({'Anima': 480}, ['Power_Constriction'], removes=['Desert_Snake', 'Sand_Tail_Crush'], alert="Tethys's Anima magic evolved!"),
        # Staff
        tier({'Staff': 1}, ['Desert_Breeze'], alert='Tethys gained access to prf Staves!'),
        tier({'Staff': 360}, ['Desert_Gale'], removes=['Desert_Breeze'], alert="Tethys's Staff evolved!"),
        tier({'Staff': 480}, ['Refreshing_Storm'], removes=['Desert_Breeze', 'Desert_Gale'], alert="Tethys's Staff evolved!"),
    ),

    'Marisa': chain('Marisas_Arsenal',
        # Sword
        tier({'Sword': 180}, ['Seitou', 'Venom_Moth'], removes=['Nibui_Hyoutou', 'Poison_Dagger_Marisa'], alert="Marisa's sword evolved!"),
        tier({'Sword': 300}, ['Hisame'], removes=['Nibui_Hyoutou', 'Seitou'], alert="Marisa's sword evolved!"),
        tier({'Sword': 420}, ['Yukiryuu_No_Ken', 'Cinquedea_Marisa'], removes=['Nibui_Hyoutou', 'Seitou', 'Hisame', 'Venom_Moth'], alert="Marisa's sword evolved!"),
        tier({'Sword': 480}, ['Crimson_Flash', 'Murasame'], removes=['Nibui_Hyoutou', 'Seitou', 'Hisame', 'Poison_Dagger_Marisa', 'Venom_Moth', 'Cinquedea_Marisa'], alert="Marisa's sword evolved!"),
        # Axe
        tier({'Axe': 1}, ['Iron_Club'], alert='Marisa gained access to prf Axes!'),
        tier({'Axe': 180}, ['Steel_Club'], removes=['Iron_Club'], alert="Marisa's axe evolved!"),
        tier({'Axe': 360}, ['Silver_Club'], removes=['Iron_Club', 'Steel_Club'], alert="Marisa's axe evolved!"),
        # Dark
        tier({'Dark': 1}, ['Primal_Aqua'], alert='Marisa gained access to prf Dark magic!'),
        tier({'Dark': 360}, ['Dark_Downpour'], removes=['Primal_Aqua'], alert="Marisa's Dark magic evolved!"),
        tier({'Dark': 420}, ['Blood_Spikes'], removes=['Primal_Aqua', 'Dark_Downpour'], alert="Marisa's Dark magic evolved!"),
        # Monster
        tier({'Monster': 1}, ['Howl'], alert='Marisa gained access to prf Monster!'),
        tier({'Monster': 180}, ['Bloody_Howl'], removes=['Howl'], alert="Marisa's Monster weapon evolved!"),
        tier({'Monster': 360}, ['Cruel_Howl'], removes=['Howl', 'Bloody_Howl'], alert="Marisa's Monster weapon evolved!"),
    ),

    'Larachel': chain('Larachel_Arsenal',
        # Staff
        tier({'Staff': 300}, ['Kaboom_Staff', 'Kaboom_Staff_Blast'], removes=['Boom_Staff_Larachel', 'Boom_Staff_Larachel_Blast'], alert="L'Arachel's staff evolved!"),
        tier({'Staff': 360}, ['Kaboomle_Staff', 'Kaboomle_Staff_Blast'], removes=['Kaboom_Staff', 'Kaboom_Staff_Blast'], alert="L'Arachel' staff evolved!"),
        tier({'Staff': 420}, ['Big_Bang', 'Big_Bang_Blast'], removes=['Kaboom_Staff', 'Kaboom_Staff_Blast', 'Kaboomle_Staff', 'Kaboomle_Staff_Blast'], alert="L'Arachel's staff evolved!"),
        tier({'Staff': 480}, ['True_Latona', 'Big_Bang', 'Big_Bang_Blast'], removes=['Kaboom_Staff', 'Kaboom_Staff_Blast', 'Kaboomle_Staff', 'Kaboomle_Staff_Blast', 'Big_Bang', 'Big_Bang_Blast'], alert="L'Arachel's staff evolved!"),
        # Light
        tier({'Light': 1}, ['Valkyries_Light'], alert="L'Arachel gained access to prf Light magic!"),
        tier({'Light': 180}, ['Valkyries_Stride'], removes=['Valkyries_Light'], alert="L'Arachel's Light magic evolved!"),
        tier({'Light': 360}, ['Valkyries_Grace'], removes=['Valkyries_Light', 'Valkyries_Stride'], alert="L'Arachel's Light magic evolved!"),
        tier({'Light': 480}, ['True_Ivaldi'], removes=['Valkyries_Light', 'Valkyries_Stride', 'Valkyries_Grace'], alert="L'Arachel's Light magic evolved!"),
        # Dark
        tier({'Dark': 1}, ['Exhaust_Evil'], alert="L'Arachel gained access to prf Dark magic!"),
        tier({'Dark': 180}, ['Drain_Corruption'], removes=['Exhaust_Evil'], alert="L'Arachel's Dark magic evolved!"),
        tier({'Dark': 360}, ['Evil_Conversion'], removes=['Exhaust_Evil', 'Drain_Corruption'], alert="L'Arachel's Dark magic evolved!"),
        # Axe
        tier({'Axe': 1}, ['Rusty_Axe'], alert="L'Arachel gained access to prf Axe!"),
        tier({'Axe': 360}, ['Aymr'], removes=['Rusty_Axe'], alert="L'Arachel's Axe evolved!"),
        tier({'Axe': 420}, ['True_Aymr'], removes=['Rusty_Axe', 'Aymr'], alert="L'Arachel's Axe evolved!"),
    ),

    'Dozla': chain('Dozlas_Arsenal',
        # Axe
        tier({'Axe': 300}, ['Gift_Hammer'], removes=['Veteran_Hammer'], alert="Dozla's axe evolved!"),
        tier({'Axe': 360}, ['Atlas_Dozla'], removes=['Veteran_Hammer', 'Gift_Hammer'], alert="Dozla's axe evolved!"),
        tier({'Axe': 420}, ['Dragonbone_Dozla'], removes=['Veteran_Hammer', 'Gift_Hammer', 'Atlas_Dozla'], alert="Dozla's axe evolved!"),
        # Sword
        tier({'Sword': 1}, ['Stormy_Sword'], alert='Dozla gained access to prf Swords!'),
        tier({'Sword': 180}, ['Captains_Sword'], removes=['Stormy_Sword'], alert="Dozla's sword evolved!"),
        tier({'Sword': 360}, ['World_Traveler'], removes=['Captains_Sword', 'Stormy_Sword'], alert="Dozla's sword evolved!"),
        tier({'Sword': 480}, ['Admiral_Pride'], removes=['Captains_Sword', 'Stormy_Sword', 'World_Traveler'], alert="Dozla's sword evolved!"),
        # Dark
        tier({'Dark': 1}, ['Dark_Rain', 'Dark_Aqua'], alert='Dozla gained access to prf Dark magic!'),
        tier({'Dark': 180}, ['Dark_Storm', 'Dark_Stream'], removes=['Dark_Rain', 'Dark_Aqua'], alert="Dozla's Dark magic evolved!"),
        tier({'Dark': 360}, ['Maelstrom', 'Dark_WaterFall'], removes=['Dark_Rain', 'Dark_Aqua', 'Dark_Storm', 'Dark_Stream'], alert="Dozla's Dark magic evolved!"),
        # Monster
        tier({'Monster': 1}, ['Training_Stone_Dozla'], alert='Dozla gained access to prf Monster weapons!'),
        tier({'Monster': 360}, ['Fog_Breath'], removes=['Training_Stone_Dozla'], alert="Dozla's monster weapon evolved!"),
        tier({'Monster': 420}, ['Stream_Breath'], removes=['Training_Stone_Dozla', 'Fog_Breath'], alert="Dozla's monster weapon evolved!"),
    ),

    'Saleh': chain('Salehs_Arsenal',
        # Anima
        tier({'Anima': 300}, ['Sleeping_Draft', 'Sleeping_Draft_Blast'], removes=['Meditation_Wind'], alert="Saleh's Anima magic evolved!"),
        tier({'Anima': 360}, ['Heavy_Eyes', 'Heavy_Eyes_Blast'], removes=['Sleeping_Draft', 'Sleeping_Draft_Blast'], alert="Saleh's Anima magic evolved!"),
        tier({'Anima': 420}, ['Angels_Lullaby', 'Angels_Lullaby_Blast'], removes=['Sleeping_Draft', 'Sleeping_Draft_Blast', 'Heavy_Eyes', 'Heavy_Eyes_Blast'], alert="Saleh's Anima magic evolved!"),
        # Dark
        tier({'Dark': 1}, ['Veil_Of_Torment'], alert='Saleh gained access to prf Dark magic!'),
        tier({'Dark': 180}, ['Eternal_Night'], removes=['Veil_Of_Torment'], alert="Saleh's Dark magic evolved!"),
        tier({'Dark': 360}, ['Death_Plague'], removes=['Eternal_Night', 'Veil_Of_Torment'], alert="Saleh's Dark magic evolved!"),
        tier({'Dark': 480}, ['Life_Extinction'], removes=['Eternal_Night', 'Death_Plague', 'Veil_Of_Torment'], equip=None, alert="Saleh's Dark magic evolved!"),
        # Staff
        tier({'Staff': 1}, ['Venom_Staff'], alert='Saleh gained access to prf Staves!'),
        tier({'Staff': 180}, ['Plague_Staff_Saleh', 'Plague_Staff_Saleh_Blast'], removes=['Venom_Staff'], alert="Saleh's staff evolved!"),
        tier({'Staff': 360}, ['Venom_Thorn', 'Venom_Thorn_Blast'], removes=['Venom_Staff', 'Plague_Staff_Saleh', 'Plague_Staff_Saleh_Blast'], alert="Saleh's staff evolved!"),
        # Light
        tier({'Light': 1}, ['Surging_Light'], alert='Saleh gained access to prf Light magic!'),
        tier({'Light': 180}, ['Bolting_Light'], removes=['Surging_Light'], alert="Saleh's Light magic evolved!"),
        tier({'Light': 360}, ['Cleansing_Burst'], removes=['Surging_Light', 'Bolting_Light'], alert="Saleh's Light magic evolved!"),
    ),

    'Ewan': chain('Ewans_Studies',
        # Anima
        tier({'Anima': 240}, ['Scorch'], removes=['Sear'], alert="Ewan's Anima magic evolved!"),
        tier({'Anima': 420}, ['Inferno'], removes=['Scorch'], alert="Ewan's Anima magic evolved!"),
        tier({'Anima': 480}, ['Ragnarok_Ewan'], removes=['Scorch', 'Inferno'], alert="Ewan's Anima magic evolved!"),
        # Light
        tier({'Light': 1}, ['Beam'], alert='Ewan gained access to prf Light magic!'),
        tier({'Light': 240}, ['Sun_Ray'], removes=['Beam'], alert="Ewan's Light magic evolved!"),
        tier({'Light': 420}, ['Envelop'], removes=['Beam', 'Sun_Ray'], alert="Ewan's Light magic evolved!"),
        # Dark
        tier({'Dark': 1}, ['Bite'], alert='Ewan gained access to prf Dark magic!'),
        tier({'Dark': 240}, ['Chomp'], removes=['Bite'], alert="Ewan's Dark magic evolved!"),
        tier({'Dark': 420}, ['Crunch'], removes=['Bite', 'Chomp'], alert="Ewan's Dark magic evolved!"),
        # Staff
        tier({'Staff': 1}, ['Joke_Staff'], alert='Ewan gained access to prf Staves!'),
        tier({'Staff': 180}, ['Prankster_Staff'], removes=['Joke_Staff'], alert="Ewan's Staff evolved!"),
        tier({'Staff': 360}, ['Punchline'], removes=['Joke_Staff', 'Prankster_Staff'], alert="Ewan's Staff evolved!"),
    ),

    'Cormag': chain('Cormags_Arsenal',
        # Axe
        tier({'Axe': 240}, ['Boil_Axe'], removes=['Memento_Axe'], alert="Cormag's axe evolved!"),
        tier({'Axe': 300}, ['Thermal_Axe'], removes=['Boil_Axe'], alert="Cormag's axe evolved!"),
        tier({'Axe': 420}, ['Steam_Crusher'], removes=['Boil_Axe', 'Thermal_Axe'], alert="Cormag's axe evolved!"),
        # Lance
        tier({'Lance': 1}, ['Fire_Lance'], alert='Cormag gained access to prf Lances!'),
        tier({'Lance': 180}, ['Inferno_Lance'], removes=['Fire_Lance'], alert="Cormag's lance evolved!"),
        tier({'Lance': 360}, ['Bloodfire_Lance'], removes=['Fire_Lance', 'Inferno_Lance'], alert="Cormag's lance evolved!"),
        tier({'Lance': 480}, ['Gae_Bolg'], removes=['Fire_Lance', 'Inferno_Lance', 'Bloodfire_Lance'], alert="Cormag's lance evolved!"),
        # Dark
        tier({'Dark': 1}, ['Marsh', 'Worm'], alert='Cormag gained access to prf Dark magic!'),
        tier({'Dark': 360}, ['Swamp', 'Slug'], removes=['Marsh', 'Worm'], alert="Cormag's Dark magic evolved!"),
        tier({'Dark': 420}, ['Endless_Bog', 'Undead_Breath'], removes=['Marsh', 'Worm', 'Swamp', 'Slug'], alert="Cormag's Dark magic evolved!"),
        # Monster
        tier({'Monster': 1}, ['Training_Stone_Cormag'], alert='Cormag gained access to prf Monster weapons!'),
        tier({'Monster': 300}, ['Dark_Flame_Breath'], removes=['Training_Stone_Cormag'], alert="Cormag's monster weapon evolved!"),
        tier({'Monster': 420}, ['Hellfire_Breath'], removes=['Training_Stone_Cormag', 'Dark_Flame_Breath'], alert="Cormag's monster weapon evolved!"),
    ),

    'Rennac': chain('Rennacs_Arsenal',
        # Sword
        tier({'Sword': 360}, ['Void_Dagger_Rennac'], removes=['Dusk_Dagger'], alert="Rennac's sword evolved!"),
        tier({'Sword': 420}, ['Ebony_Dagger'], removes=['Dusk_Dagger', 'Void_Dagger_Rennac'], alert="Rennac's sword evolved!"),
        tier({'Sword': 480}, ['Oblivions_Maw'], removes=['Dusk_Dagger', 'Void_Dagger_Rennac', 'Ebony_Dagger'], alert="Rennac's sword evolved!"),
        # Dark
        tier({'Dark': 1}, ['Twin_Snake'], alert='Rennac gained access to prf Dark magic!'),
        tier({'Dark': 360}, ['Darkvoid_Snakes'], removes=['Twin_Snake'], alert="Rennac's Dark magic evolved!"),
        tier({'Dark': 420}, ['Voidserpent_Triad'], removes=['Twin_Snake', 'Darkvoid_Snakes'], alert="Rennac's Dark magic evolved!"),
        # Anima
        tier({'Anima': 1}, ['Golden_Forge'], alert='Rennac gained access to prf Anima magic!'),
        tier({'Anima': 360}, ['Golden_Burst'], removes=['Golden_Forge'], alert="Rennac's Anima magic evolved!"),
        tier({'Anima': 420}, ['Golden_Wave'], removes=['Golden_Forge', 'Golden_Burst'], alert="Rennac's Anima magic evolved!"),
        # Monster
        tier({'Monster': 1}, ['Monster_Whip'], alert='Rennac gained access to prf Monster!'),
        tier({'Monster': 240}, ['Purified_Whip'], removes=['Monster_Whip'], alert="Rennac's Monster weapon evolved!"),
        tier({'Monster': 360}, ['Angelic_Whip'], removes=['Monster_Whip', 'Purified_Whip'], alert="Rennac's Monster weapon evolved!"),
    ),

    'Duessel': chain('Duessels_Arsenal',
        # Axe
        tier({'Axe': 360}, ['Man_Killer'], removes=['Leg_Chopper'], alert="Duessel's axe evolved!"),
        tier({'Axe': 420}, ['Widow_Maker'], removes=['Leg_Chopper', 'Man_Killer'], alert="Duessel's axe evolved!"),
        tier({'Axe': 480}, ['True_Garm'], removes=['Leg_Chopper', 'Man_Killer', 'Widow_Maker'], alert="Duessel's axe evolved!"),
        # Lance
        tier({'Lance': 300}, ['Refined_Obsidian'], removes=['Dull_Obsidian'], alert="Duessel's lance evolved!"),
        tier({'Lance': 360}, ['Bright_Obsidian'], removes=['Dull_Obsidian', 'Refined_Obsidian'], alert="Duessel's lance evolved!"),
        tier({'Lance': 480}, ['Gavaleus'], removes=['Dull_Obsidian', 'Refined_Obsidian', 'Bright_Obsidian'], alert="Duessel's lance evolved!"),
        # Sword
        tier({'Sword': 1}, ['Defenders_Blade'], alert='Duessel gained access to prf Swords!'),
        tier({'Sword': 180}, ['Guardians_Blade'], removes=['Defenders_Blade'], alert="Duessel's sword evolved!"),
        tier({'Sword': 360}, ['Obsidians_Oath'], removes=['Defenders_Blade', 'Guardians_Blade'], alert="Duessel's sword evolved!"),
        tier({'Sword': 480}, ['Emperor_Blade'], removes=['Defenders_Blade', 'Guardians_Blade', 'Obsidians_Oath'], alert="Duessel's sword evolved!"),
    ),

    'Knoll': chain('Knolls_Arsenal',
        # Dark
        tier({'Dark': 360}, ['Twisting_Time'], removes=['Times_Sight'], alert="Knoll's Dark magic evolved!"),
        tier({'Dark': 420}, ['Cracking_Time'], removes=['Times_Sight', 'Twisting_Time'], alert="Knoll's Dark magic evolved!"),
        tier({'Dark': 480}, ['True_Gleipnir'], removes=['Times_Sight', 'Twisting_Time', 'Cracking_Time'], alert="Knoll's Dark magic evolved!"),
        # Staff
        tier({'Staff': 1}, ['Upstream_Staff', 'Downstream_Staff'], alert='Knoll gained access to prf Staves!'),
        tier({'Staff': 360}, ['River_Of_Death'], removes=['Upstream_Staff'], alert="Knoll's staff evolved!"),
        tier({'Staff': 420}, ['River_Of_Life'], removes=['Downstream_Staff'], alert="Knoll's staff evolved!"),
        # Anima
        tier({'Anima': 1}, ['Wolf_Spirit'], alert='Knoll gained access to prf Anima magic!'),
        tier({'Anima': 360}, ['Snake_Spirit'], removes=['Wolf_Spirit'], alert="Knoll's Anima magic evolved!"),
        tier({'Anima': 420}, ['Oni_Spirit'], removes=['Wolf_Spirit', 'Snake_Spirit'], alert="Knoll's Anima magic evolved!"),
    ),

    'Syrene': chain('Syrenes_Arsenal',
        # Lance
        tier({'Lance': 360}, ['Battalion_Spear'], removes=['Trusty_Spear'], alert="Syrene's lance evolved!"),
        tier({'Lance': 420}, ['Mythril_Spear'], removes=['Trusty_Spear', 'Battalion_Spear'], alert="Syrene's lance evolved!"),
        tier({'Lance': 480}, ['Valkyrie_Queen'], removes=['Trusty_Spear', 'Battalion_Spear', 'Mythril_Spear'], alert="Syrene's lance evolved!"),
        # Sword
        tier({'Sword': 1}, ['Lightning_Sword'], alert='Syrene gained access to prf sword!'),
        tier({'Sword': 360}, ['Fales_Fury'], removes=['Lightning_Sword'], alert="Syrene's sword evolved!"),
        tier({'Sword': 420}, ['Fales_Bolt'], removes=['Lightning_Sword', 'Fales_Fury'], alert="Syrene's sword evolved!"),
        # Anima
        tier({'Anima': 1}, ['Sleet'], alert='Syrene gained access to prf Anima magic!'),
        tier({'Anima': 360}, ['Hailstorm'], removes=['Sleet'], alert="Syrene's Anima magic evolved!"),
        tier({'Anima': 420}, ['Bolt_Hail'], removes=['Sleet', 'Hailstorm'], alert="Syrene's Anima magic evolved!"),
    ),

    'Doggo': chain('Hellhound_Arsenal',
        # Monster
        tier({'Monster': 120}, ['Rage_Fang'], removes=['Furious_Fang'], alert="{v:DoggoName}'s monster weapon evolved!"),
        tier({'Monster': 240}, ['Rampaging_Fang'], removes=['Furious_Fang', 'Rage_Fang'], alert="{v:DoggoName}'s monster weapon evolved!"),
        tier({'Monster': 480}, ['Mastered_Fang'], removes=['Furious_Fang', 'Rage_Fang', 'Rampaging_Fang'], alert="{v:DoggoName}'s monster weapon evolved!"),
        # Light
        tier({'Light': 1}, ['Lone_Howl'], alert='{v:DoggoName} gained access to prf Light magic!'),
        tier({'Light': 360}, ['Pack_Howl'], removes=['Lone_Howl'], alert="{v:DoggoName}'s Light magic evolved!"),
        tier({'Light': 420}, ['Squad_Howl'], removes=['Lone_Howl', 'Pack_Howl'], alert="{v:DoggoName}'s Light magic evolved!"),
        # Dark
        tier({'Dark': 1}, ['Savour'], alert='{v:DoggoName} gained access to prf Dark magic!'),
        tier({'Dark': 360}, ['Devour'], removes=['Savour'], alert="{v:DoggoName}'s Dark magic evolved!"),
        tier({'Dark': 420}, ['Feast'], removes=['Savour', 'Devour'], alert="{v:DoggoName}'s Dark magic evolved!"),
    ),

    'BaelBaby': chain('Bael_Arsenal',
        # Monster
        tier({'Monster': 120}, ['Plated_Claws'], removes=['Shielded_Claws'], alert="{var:BaelBabyName}'s monster weapon evolved!"),
        tier({'Monster': 240}, ['Runeguard_Claws'], removes=['Shielded_Claws', 'Plated_Claws'], alert="{var:BaelBabyName}'s monster weapon evolved!"),
        tier({'Monster': 480}, ['Undefeated_Claws'], removes=['Shielded_Claws', 'Plated_Claws', 'Runeguard_Claws'], alert="{var:BaelBabyName}'s monster weapon evolved!"),
        # Sword
        tier({'Sword': 1}, ['Webbed_Blade'], alert='{var:BaelBabyName} gained access to prf Swords!'),
        tier({'Sword': 360}, ['Cocoon_Blade'], removes=['Webbed_Blade'], alert="{var:BaelBabyName}'s sword evolved!"),
        tier({'Sword': 420}, ['Arachnedge'], removes=['Webbed_Blade', 'Cocoon_Blade'], alert="{var:BaelBabyName}'s sword evolved!"),
        # Dark
        tier({'Dark': 1}, ['Fly_Lure'], alert='{var:BaelBabyName} gained access to prf Dark magic!'),
        tier({'Dark': 360}, ['Foe_Lure'], removes=['Fly_Lure'], alert="{var:BaelBabyName}'s Dark magic evolved!"),
        tier({'Dark': 420}, ['Prey_Lure'], removes=['Fly_Lure', 'Foe_Lure'], alert="{var:BaelBabyName}'s Dark magic evolved!"),
        # Bow
        tier({'Bow': 1}, ['Web_Shot'], alert='{var:BaelBabyName} gained access to prf Bows!'),
        tier({'Bow': 360}, ['Web_Blaster'], removes=['Web_Shot'], alert="{var:BaelBabyName}'s bow evolved!"),
        tier({'Bow': 420}, ['Maximum_Web'], removes=['Web_Shot', 'Web_Blaster'], alert="{var:BaelBabyName}'s bow evolved!"),
    ),

    'ZombieBoy': chain('Zombie_Arsenal',
        # Monster
        tier({'Monster': 120}, ['Rending_Claws'], removes=['Vicious_Claws'], alert="{var:ZombieName}'s monster weapon evolved!"),
        tier({'Monster': 240}, ['Merciless_Claws'], removes=['Vicious_Claws', 'Rending_Claws'], alert="{var:ZombieName}'s monster weapon evolved!"),
        tier({'Monster': 480}, ['Overwhelming_Claws'], removes=['Vicious_Claws', 'Rending_Claws', 'Merciless_Claws'], alert="{var:ZombieName}'s monster weapon evolved!"),
        # Anima
        tier({'Anima': 1}, ['Waterlog'], alert='{var:ZombieName} gained access to prf Anima magic!'),
        tier({'Anima': 360}, ['Moonlit_River'], removes=['Waterlog'], alert="{var:ZombieName}'s Anima magic evolved!"),
        tier({'Anima': 420}, ['Beckoning_Styx'], removes=['Waterlog', 'Moonlit_River'], alert="{var:ZombieName}'s Anima magic evolved!"),
        # Dark
        tier({'Dark': 1}, ['Blightspark'], alert='{var:ZombieName} gained access to prf Dark magic!'),
        tier({'Dark': 360}, ['Cursefire'], removes=['Blightspark'], alert="{var:ZombieName}'s Dark magic evolved!"),
        tier({'Dark': 420}, ['Doomflame'], removes=['Blightspark', 'Cursefire'], alert="{var:ZombieName}'s Dark magic evolved!"),
        # Staff
        tier({'Staff': 1}, ['Shared_Burden'], alert='{var:ZombieName} gained access to prf Staffs!'),
        tier({'Staff': 360}, ['Common_Goal'], removes=['Shared_Burden'], alert="{var:ZombieName}'s staff evolved!"),
        tier({'Staff': 420}, ['Together_We_Stand'], removes=['Shared_Burden', 'Common_Goal'], alert="{var:ZombieName}'s staff evolved!"),
    ),

    'EyeBoy': chain('Mogall_Arsenal',
        # Dark
        tier({'Dark': 120}, ['Shadow_Gaze'], removes=['Dark_Stare'], alert="{var:EyeBoyName}'s Dark magic evolved!"),
        tier({'Dark': 240}, ['Sinister_Eye'], removes=['Dark_Stare', 'Shadow_Gaze'], alert="{var:EyeBoyName}'s Dark magic evolved!"),
        tier({'Dark': 420}, ['Abyssal_Eye'], removes=['Dark_Stare', 'Shadow_Gaze', 'Sinister_Eye'], alert="{var:EyeBoyName}'s Dark magic evolved!"),
        tier({'Dark': 480}, ['Oracle_Eye'], removes=['Dark_Stare', 'Shadow_Gaze', 'Sinister_Eye', 'Abyssal_Eye'], alert="{var:EyeBoyName}'s Dark magic evolved!"),
        # Light
        tier({'Light': 180}, ['Radiant_Gaze'], removes=['Blinding_Gaze'], alert="{var:EyeBoyName}'s Light magic evolved!"),
        tier({'Light': 360}, ['Overseers_Light'], removes=['Blinding_Gaze', 'Radiant_Gaze'], alert="{var:EyeBoyName}'s Light magic evolved!"),
        # Staff
        tier({'Staff': 1}, ['Enhance_Sight'], alert='{var:EyeBoyName} gained access to prf Staffs!'),
        tier({'Staff': 360}, ['True_Sight'], removes=['Enhance_Sight'], alert="{var:EyeBoyName}'s staff evolved!"),
        tier({'Staff': 420}, ['Beyond_Sight'], removes=['Enhance_Sight', 'True_Sight'], alert="{var:EyeBoyName}'s staff evolved!"),
    ),

    'GargoyleGirl': chain('Gargoyle_Arsenal',
        # Lance
        tier({'Lance': 120}, ['Boulder_Halberd'], removes=['Stone_Halberd'], alert="{var:GargoyleGirlName}'s lance evolved!"),
        tier({'Lance': 240}, ['Mountain_Range'], removes=['Stone_Halberd', 'Boulder_Halberd'], alert="{var:GargoyleGirlName}'s lance evolved!"),
        tier({'Lance': 420}, ['Monolith'], removes=['Stone_Halberd', 'Boulder_Halberd', 'Mountain_Range'], alert="{var:GargoyleGirlName}'s lance evolved!"),
        tier({'Lance': 480}, ['Filament_Tear'], removes=['Stone_Halberd', 'Boulder_Halberd', 'Mountain_Range', 'Monolith'], alert="{var:GargoyleGirlName}'s lance evolved!"),
        # Anima
        tier({'Anima': 1}, ['Quicksnow'], alert='{var:GargoyleGirlName} gained access to prf Anima magic!'),
        tier({'Anima': 360}, ['Snowdune'], removes=['Quicksnow'], alert="{var:GargoyleGirlName}'s Anima magic evolved!"),
        tier({'Anima': 420}, ['Icy_Grasp'], removes=['Quicksnow', 'Snowdune'], alert="{var:GargoyleGirlName}'s Anima magic evolved!"),
        # Sword
        tier({'Sword': 1}, ['Tremor_Blade'], alert='{var:GargoyleGirlName} gained access to prf Swords!'),
        tier({'Sword': 360}, ['Seismic_Blade'], removes=['Tremor_Blade'], alert="{var:GargoyleGirlName}'s sword evolved!"),
        tier({'Sword': 420}, ['Trembling_Earth'], removes=['Tremor_Blade', 'Seismic_Blade'], alert="{var:GargoyleGirlName}'s sword evolved!"),
    ),

    'BoneBoy': chain('Skeleton_Arsenal',
        # Sword
        tier({'Sword': 120}, ['Funeral_Sword'], removes=['Mourning_Sword'], alert="{var:SkeletonName}'s sword evolved!"),
        tier({'Sword': 240}, ['Sepulcher'], removes=['Mourning_Sword', 'Funeral_Sword'], alert="{var:SkeletonName}'s sword evolved!"),
        tier({'Sword': 420}, ['Catacomb'], removes=['Mourning_Sword', 'Funeral_Sword', 'Sepulcher'], alert="{var:SkeletonName}'s sword evolved!"),
        tier({'Sword': 480}, ['Eternal_Rest'], removes=['Mourning_Sword', 'Funeral_Sword', 'Sepulcher', 'Catacomb'], alert="{var:SkeletonName}'s sword evolved!"),
        # Lance
        tier({'Lance': 180}, ['Bone_Shackle'], removes=['Vertebrae'], alert="{var:SkeletonName}'s lance evolved!"),
        tier({'Lance': 360}, ['Abyssal_Bone'], removes=['Vertebrae', 'Bone_Shackle'], alert="{var:SkeletonName}'s lance evolved!"),
        # Dark
        tier({'Dark': 1}, ['Burial'], alert='{var:SkeletonName} gained access to prf Dark magic!'),
        tier({'Dark': 360}, ['Gravebound'], removes=['Burial'], alert="{var:SkeletonName}'s Dark magic evolved!"),
        tier({'Dark': 420}, ['Mass_Burial'], removes=['Burial', 'Gravebound'], alert="Bon{var:SkeletonName}eBoy's Dark magic evolved!"),
        # Bow
        tier({'Bow': 1}, ['Mournful_Bow'], alert='{var:SkeletonName} gained access to prf Bows!'),
        tier({'Bow': 360}, ['Vigilant_Bow'], removes=['Mournful_Bow'], alert="{var:SkeletonName}'s bow evolved!"),
        tier({'Bow': 420}, ['Peacemaker'], removes=['Mournful_Bow', 'Vigilant_Bow'], alert="{var:SkeletonName}'s bow evolved!"),
    ),

    'HorseyBoy': chain('Tarvos_Arsenal',
        # Axe
        tier({'Axe': 120}, ['Smash_Hammer'], removes=['Shove_Hammer'], alert="{var:HorseyBoyName}'s axe evolved!"),
        tier({'Axe': 240}, ['Charging_Bull'], removes=['Shove_Hammer', 'Smash_Hammer'], alert="{var:HorseyBoyName}'s axe evolved!"),
        tier({'Axe': 480}, ['Raging_Demon'], removes=['Shove_Hammer', 'Smash_Hammer', 'Charging_Bull'], alert="{var:HorseyBoyName}'s axe evolved!"),
        # Bow
        tier({'Bow': 1}, ['Horsebane'], alert="{var:HorseyBoyName}'s gained access to prf Bows!"),
        tier({'Bow': 240}, ['Beastbreaker'], removes=['Horsebane'], alert="{var:HorseyBoyName}'s bow evolved!"),
        tier({'Bow': 420}, ['Foe_Breaker'], removes=['Horsebane', 'Beastbreaker'], alert="{var:HorseyBoyName}'s bow evolved!"),
        tier({'Bow': 480}, ['God_Slayer'], removes=['Horsebane', 'Beastbreaker', 'Foe_Breaker'], alert="{var:HorseyBoyName}'s bow evolved!"),
        # Dark
        tier({'Dark': 1}, ['Invitation'], alert='{var:HorseyBoyName} gained access to prf Dark magic!'),
        tier({'Dark': 360}, ['Convocation'], removes=['Invitation'], alert="{var:HorseyBoyName}'s Dark magic evolved!"),
        tier({'Dark': 420}, ['Challengers_Cry'], removes=['Invitation', 'Convocation'], alert="{var:HorseyBoyName}'s Dark magic evolved!"),
        # Light
        tier({'Light': 1}, ['Dawning_Might'], alert='{var:HorseyBoyName} gained access to prf Light magic!'),
        tier({'Light': 360}, ['Prideful_Might'], removes=['Dawning_Might'], alert="{var:HorseyBoyName}'s Light magic evolved!"),
        tier({'Light': 420}, ['Glorious_Might'], removes=['Dawning_Might', 'Prideful_Might'], alert="{var:HorseyBoyName}'s Light magic evolved!"),
    ),

    'HorseyGirl': chain('Tarvadour_Arsenal',
        # Staff
        tier({'Staff': 120}, ['Sprinters_Joy'], removes=['Runners_High'], alert="{var:HorseyGirlName}'s staff evolved!"),
        tier({'Staff': 240}, ['Treadmiller'], removes=['Runners_High', 'Sprinters_Joy'], alert="{var:HorseyGirlName}'s staff evolved!"),
        tier({'Staff': 480}, ['Marathon'], removes=['Runners_High', 'Sprinters_Joy', 'Treadmiller'], alert="{var:HorseyGirlName}'s staff evolved!"),
        # Sword
        tier({'Sword': 1}, ['Gallop_Edge'], alert="{var:HorseyGirlName}'s sword evolved!"),
        tier({'Sword': 180}, ['Storm_Gallop'], removes=['Gallop_Edge'], alert="{var:HorseyGirlName}'s sword evolved!"),
        tier({'Sword': 360}, ['Iron_Stampede'], removes=['Gallop_Edge', 'Storm_Gallop'], alert="{var:HorseyGirlName}'s sword evolved!"),
        tier({'Sword': 480}, ['Blitz_Stride'], removes=['Gallop_Edge', 'Storm_Gallop', 'Iron_Stampede'], alert="{var:HorseyGirlName}'s sword evolved!"),
        # Anima
        tier({'Anima': 1}, ['Mountain_Gale'], alert='{var:HorseyGirlName} gained access to prf Anima magic!'),
        tier({'Anima': 360}, ['Blizzard'], removes=['Mountain_Gale'], alert="{var:HorseyGirlName}'s Anima magic evolved!"),
        tier({'Anima': 420}, ['Winters_Fury'], removes=['Mountain_Gale', 'Blizzard'], alert="{var:HorseyGirlName}'s Anima magic evolved!"),
        # Light
        tier({'Light': 1}, ['Mercy_Glimmer'], alert='{var:HorseyGirlName} gained access to prf Light magic!'),
        tier({'Light': 360}, ['Merciful_Flame'], removes=['Mercy_Glimmer'], alert="{var:HorseyGirlName}'s Light magic evolved!"),
        tier({'Light': 420}, ['Priestess_Blight'], removes=['Mercy_Glimmer', 'Merciful_Flame'], alert="{var:HorseyGirlName}'s Light magic evolved!"),
    ),

    'SnakeGirl': chain('Gorgon_Arsenal',
        # Dark
        tier({'Dark': 120}, ['Snake_Curse'], removes=['Slither_Hex'], alert="{var:SnakeGirlName}'s Dark magic evolved!"),
        tier({'Dark': 240}, ['Gorgons_Bane'], removes=['Slither_Hex', 'Snake_Curse'], alert="{var:SnakeGirlName}'s Dark magic evolved!"),
        tier({'Dark': 480}, ['Jormungandr'], removes=['Slither_Hex', 'Snake_Curse', 'Gorgons_Bane'], alert="{var:SnakeGirlName}'s Dark magic evolved!"),
        # Lance
        tier({'Lance': 1}, ['Ambush_Pike'], alert="{var:SnakeGirlName}'s lance evolved!"),
        tier({'Lance': 360}, ['Hunter_Lance'], removes=['Ambush_Pike'], alert="{var:SnakeGirlName}'s lance evolved!"),
        tier({'Lance': 420}, ['Hunter_Queen'], removes=['Ambush_Pike', 'Hunter_Lance'], alert="{var:SnakeGirlName}'s lance evolved!"),
        tier({'Lance': 480}, ['Poseidon_Envoy'], removes=['Ambush_Pike', 'Hunter_Lance', 'Hunter_Queen'], alert="{var:SnakeGirlName}'s lance evolved!"),
        # Staff
        tier({'Staff': 1}, ['Faerie_Fire'], alert='{var:SnakeGirlName} gained access to prf Staff magic!'),
        tier({'Staff': 360}, ['Faerie_Hex'], removes=['Faerie_Fire'], alert="{var:SnakeGirlName}'s staff magic evolved!"),
        tier({'Staff': 420}, ['Faerie_Rancor'], removes=['Faerie_Fire', 'Faerie_Hex'], alert="{var:SnakeGirlName}'s staff magic evolved!"),
        # Anima
        tier({'Anima': 1}, ['Windsnatch'], alert='{var:SnakeGirlName} gained access to prf Anima magic!'),
        tier({'Anima': 360}, ['Galesnipe'], removes=['Windsnatch'], alert="{var:SnakeGirlName}'s Anima magic evolved!"),
        tier({'Anima': 420}, ['Stormburst'], removes=['Windsnatch', 'Galesnipe'], alert="{var:SnakeGirlName}'s Anima magic evolved!"),
    ),

    'CyclopsBoy': chain('Cyclops_Arsenal',
        # Axe
        tier({'Axe': 120}, ['Colossal'], removes=['Gigantic'], alert="{var:CyclopsBoyName}'s axe evolved!"),
        tier({'Axe': 240}, ['Titanic'], removes=['Gigantic', 'Colossal'], alert="{var:CyclopsBoyName}'s axe evolved!"),
        tier({'Axe': 420}, ['Chronos'], removes=['Gigantic', 'Colossal', 'Titanic'], alert="{var:CyclopsBoyName}'s axe evolved!"),
        # Bow
        tier({'Bow': 1}, ['Pillarshot'], alert="{var:CyclopsBoyName}'s bow evolved!"),
        tier({'Bow': 360}, ['Altarshot'], removes=['Pillarshot'], alert="{var:CyclopsBoyName}'s bow evolved!"),
        tier({'Bow': 420}, ['Ruinshot'], removes=['Pillarshot', 'Altarshot'], alert="{var:CyclopsBoyName}'s bow evolved!"),
        tier({'Bow': 480}, ['Templeshot'], removes=['Pillarshot', 'Altarshot', 'Ruinshot'], alert="{var:CyclopsBoyName}'s bow evolved!"),
        # Dark
        tier({'Dark': 1}, ['Spite'], alert='{var:CyclopsBoyName} gained access to prf Dark magic!'),
        tier({'Dark': 360}, ['Burning_Rage'], removes=['Spite'], alert="{var:CyclopsBoyName}'s Dark magic evolved!"),
        tier({'Dark': 420}, ['Flaming_Rancor'], removes=['Spite', 'Burning_Rage'], alert="{var:CyclopsBoyName}'s Dark magic evolved!"),
    ),

    'Esperanza': chain('Esperanza_Arsenal',
        # Sword
        tier({'Sword': 120}, ['Burning_Sword', 'Espada'], removes=['Spark_Sword', 'Hel'], alert="Esperanza's swords evolved!"),
        tier({'Sword': 240}, ['Blazing_Sword', 'Cana'], removes=['Spark_Sword', 'Hel', 'Burning_Sword', 'Espada'], alert="Esperanza's swords evolved!"),
        tier({'Sword': 420}, ['Wildfire', 'Cuchilla'], removes=['Spark_Sword', 'Hel', 'Burning_Sword', 'Espada', 'Blazing_Sword', 'Cana'], alert="Esperanza's swords evolved!"),
        tier({'Sword': 480}, ['Willful_Inferno', 'Estoque'], removes=['Spark_Sword', 'Hel', 'Burning_Sword', 'Espada', 'Blazing_Sword', 'Cana', 'Wildfire', 'Cuchilla'], alert="Esperanza's swords evolved!"),
        # Bow
        tier({'Bow': 1}, ['Arco'], alert="Esperanza's bow evolved!"),
        tier({'Bow': 180}, ['Disparar'], removes=['Arco'], alert="Esperanza's bow evolved!"),
        tier({'Bow': 360}, ['Precisa'], removes=['Arco', 'Disparar'], alert="Esperanza's bow evolved!"),
        # Axe
        tier({'Axe': 1}, ['Hacha'], alert='Esperanza gained access to prf Axe!'),
        tier({'Axe': 180}, ['Dual_Cortar'], removes=['Hacha'], alert="Esperanza's axe evolved!"),
        tier({'Axe': 360}, ['Trinity_Katto'], removes=['Hacha', 'Dual_Cortar'], alert="Esperanza's axe evolved!"),
        # Anima
        tier({'Anima': 1}, ['Humeda'], alert='Esperanza gained access to prf Anima magic!'),
        tier({'Anima': 180}, ['Agua'], removes=['Humeda'], alert="Esperanza's anima magic evolved!"),
        tier({'Anima': 360}, ['Oceano'], removes=['Humeda', 'Agua'], alert="Esperanza's anima magic evolved!"),
    ),

    'Tanaka': chain('Tanaka_Arsenal',
        # Dark
        tier({'Dark': 1}, ['Transmutation_Corporal'], alert='Tanaka gained access to prf Dark magic!!'),
        tier({'Dark': 300}, ['Dark_Transmutation'], removes=['Transmutation_Corporal'], alert="Tanaka's dark magic evolved!"),
        tier({'Dark': 360}, ['Cursed_Transmutation'], removes=['Transmutation_Corporal', 'Dark_Transmutation'], alert="Tanaka's dark magic evolved!"),
        tier({'Dark': 480}, ['Crimson_Extinction'], removes=['Transmutation_Corporal', 'Dark_Transmutation', 'Cursed_Transmutation'], alert="Tanaka's dark magic evolved!", extra="unit.klass == 'Crimson_Destroyer'"),
        # Monster
        tier({'Monster': 1}, ['Stardust_Platinum'], alert='Tanaka gained access to prf Monster!'),
        # Axe
        tier({'Axe': 1}, ['Storm_Breaker'], alert='Kazuma gained access to prf Axe!'),
    ),

    'Garmr': chain('Garmr_Arsenal',
        # Monster
        tier({'Monster': 240}, ['Reignited_Fangs'], removes=['Ash_Fangs'], alert="Garmr's fangs evolved!"),
        tier({'Monster': 360}, ['Blazing_Fangs'], removes=['Ash_Fangs', 'Reignited_Fangs'], alert="Garmr's fangs evolved!"),
        tier({'Monster': 480}, ['Fangs_of_Garmr'], removes=['Ash_Fangs', 'Reignited_Fangs', 'Blazing_Fangs'], alert="Garmr's fangs evolved!"),
        # Anima
        tier({'Anima': 1}, ['Burning_Chasm'], alert='Garmr gained access to prf Anima magic!'),
        tier({'Anima': 420}, ['Hellish_Eruption'], removes=['Burning_Chasm'], alert="Garmr's anima magic evolved!"),
        # Dark
        tier({'Dark': 1}, ['Soul_Drain'], alert='Garmr gained access to prf Dark magic!'),
        tier({'Dark': 420}, ['Soul_Reaping'], removes=['Soul_Drain'], alert="Garmr's dark magic evolved!"),
    ),

    'Miria': chain('Miria_Arsenal',
        # Sword
        tier({'Sword': 120}, ['Claymore_Hunter'], removes=['Beginner_Claymore'], alert="Miria's sword evolved!"),
        tier({'Sword': 240}, ['Yoma_Hunter'], removes=['Beginner_Claymore', 'Claymore_Hunter'], alert="Miria's sword evolved!"),
        tier({'Sword': 360}, ['Kakuseisha'], removes=['Beginner_Claymore', 'Claymore_Hunter', 'Yoma_Hunter'], alert="Miria's sword evolved!"),
        tier({'Sword': 480}, ['Abyssal_Hunter'], removes=['Beginner_Claymore', 'Claymore_Hunter', 'Yoma_Hunter', 'Kakuseisha'], alert="Miria's sword evolved!"),
    ),

    'Nyx': chain('Nyx_Arsenal',
        # Sword
        tier({'Sword': 120}, ['Heroic_Sword'], removes=['Practicant_Bronze'], alert="Nyx's sword evolved!"),
        tier({'Sword': 240}, ['Judge_and_Punish'], removes=['Practicant_Bronze', 'Heroic_Sword'], alert="Nyx's sword evolved!"),
        tier({'Sword': 360}, ['Dike_Mandate'], removes=['Practicant_Bronze', 'Heroic_Sword', 'Judge_and_Punish'], alert="Nyx's sword evolved!"),
        tier({'Sword': 480}, ['Temis_Will'], removes=['Practicant_Bronze', 'Heroic_Sword', 'Judge_and_Punish', 'Dike_Mandate'], alert="Nyx's sword evolved!"),
        # Axe
        tier({'Axe': 1}, ['Deadly_Silence'], alert='Nyx gained access to prf Axe!'),
        tier({'Axe': 480}, ['Last_Breath'], removes=['Deadly_Silence'], alert="Nyx's axe evolved!"),
    ),

    'Shiro': chain('Shiro_Grimoire',
        # Anima
        tier({'Anima': 120}, ['Blue_Flame'], removes=['Primarie_Fire'], alert="Shiro's anima magic evolved!"),
        tier({'Anima': 240}, ['Dragon_Fire'], removes=['Primarie_Fire', 'Blue_Flame'], alert="Shiro's anima magic evolved!"),
        tier({'Anima': 360}, ['Fire_Storm'], removes=['Primarie_Fire', 'Blue_Flame', 'Dragon_Fire'], alert="Shiro's anima magic evolved!"),
        tier({'Anima': 480}, ['Burning_Hurricane'], removes=['Primarie_Fire', 'Blue_Flame', 'Dragon_Fire', 'Fire_Storm'], alert="Shiro's anima magic evolved!"),
        # Staff
        tier({'Staff': 1}, ['Hollow_Staff'], alert='Shiro gained access to prf Staff!'),
        tier({'Staff': 240}, ['Ogwei_Stick'], removes=['Hollow_Staff'], alert="Shiro's staff evolved!"),
        tier({'Staff': 480}, ['Yggdrassil_Staff'], removes=['Hollow_Staff', 'Ogwei_Stick'], alert="Shiro's staff evolved!"),
        # Dark
        tier({'Dark': 1}, ['Shadow_Touch'], alert='Shiro gained access to prf Dark magic!'),
        tier({'Dark': 240}, ['Dark_Bullets'], removes=['Shadow_Touch'], alert="Shiro's dark magic evolved!"),
        tier({'Dark': 360}, ['Black_Hole'], removes=['Shadow_Touch', 'Dark_Bullets'], alert="Shiro's dark magic evolved!"),
        tier({'Dark': 480}, ['Purple_Antimatter'], removes=['Shadow_Touch', 'Dark_Bullets', 'Black_Hole'], alert="Shiro's dark magic evolved!"),
        # Light
        tier({'Light': 1}, ['Sacred_Rain'], alert='Shiro gained access to prf Light magic!'),
        tier({'Light': 480}, ['Gakido'], removes=['Sacred_Rain'], alert="Shiro's light magic evolved!"),
    ),

    'Camilla': chain('Camilla_Arsenal',
        # Axe
        tier({'Axe': 120}, ['Crashing_Axe'], removes=['Camillas_Axe'], alert="Camilla's axe evolved!"),
        tier({'Axe': 240}, ['Lightning_Axe'], removes=['Camillas_Axe', 'Crashing_Axe'], alert="Camilla's axe evolved!"),
        tier({'Axe': 420}, ['Nohrs_Pride'], removes=['Camillas_Axe', 'Crashing_Axe', 'Lightning_Axe'], alert="Camilla's axe evolved!"),
        # Dark
        tier({'Dark': 1}, ['Dark_Fire'], alert='Camilla gained access to prf Dark magic!'),
        tier({'Dark': 180}, ['Dark_Inferno'], removes=['Dark_Fire'], alert="Camilla's dark magic evolved!"),
        tier({'Dark': 360}, ['Dark_Consumption'], removes=['Dark_Fire', 'Dark_Inferno'], alert="Camilla's dark magic evolved!"),
        # Staff
        tier({'Staff': 1}, ['Camilla_Blizzard_Staff'], alert='Camilla gained access to prf Staff!'),
        tier({'Staff': 420}, ['Camilla_Flash_Freeze_Staff'], removes=['Camilla_Blizzard_Staff'], alert="Camilla's staff evolved!"),
    ),

    'Moze': chain('Mozes_Arsenal',
        # Lance
        tier({'Lance': 120}, ['Mystic_Lance'], removes=['Dulled_Lance'], alert="Moze's Lance evolved!"),
        tier({'Lance': 240}, ['Arcane_Lance'], removes=['Dulled_Lance', 'Mystic_Lance'], alert="Moze's Lance evolved!"),
        tier({'Lance': 420}, ['Dragon_Lance'], removes=['Dulled_Lance', 'Mystic_Lance', 'Arcane_Lance'], alert="Moze's Lance evolved!"),
        tier({'Lance': 480}, ['Tiamats_Wrath'], removes=['Dulled_Lance', 'Mystic_Lance', 'Arcane_Lance', 'Dragon_Lance'], alert="Moze's Lance evolved!"),
        # Dark
        tier({'Dark': 1}, ['Dark_Frostbite'], alert='Moze gained access to prf Dark magic!'),
        tier({'Dark': 180}, ['Winter_Eclipse'], removes=['Dark_Frostbite'], alert="Moze's Dark magic evolved!"),
        tier({'Dark': 360}, ['Corrupted_Fimbulvetr'], removes=['Dark_Frostbite', 'Winter_Eclipse'], alert="Moze's Dark magic evolved!"),
        # Monster
        tier({'Monster': 1}, ['Training_Stone_Moze'], alert='Moze gained access to prf Monster weapons!'),
        tier({'Monster': 300}, ['Mana_Breath'], removes=['Training_Stone_Moze'], alert="Moze's Monster weapon evolved!"),
        tier({'Monster': 420}, ['Sage_Breath'], removes=['Training_Stone_Moze', 'Mana_Breath'], alert="Moze's Monster weapon evolved!"),
    ),

    'Cucara': chain('Cucaras_Arsenal',
        # Axe
        tier({'Axe': 120}, ['Nest_Bird'], removes=['New_Bounty'], alert="Cucara's Axe evolved!"),
        tier({'Axe': 240}, ['Novel_Bloom'], removes=['New_Bounty', 'Nest_Bird'], alert="Cucara's Axe evolved!"),
        tier({'Axe': 420}, ['Night_Bachelorette'], removes=['New_Bounty', 'Nest_Bird', 'Novel_Bloom'], alert="Cucara's Axe evolved!"),
        tier({'Axe': 480}, ['National_Benevolence'], removes=['New_Bounty', 'Nest_Bird', 'Novel_Bloom', 'Night_Bachelorette'], alert="Cucara's Axe evolved!"),
        # Sword
        tier({'Sword': 1}, ['Junior_Rabbit'], alert='Cucara gained access to prf Sword!'),
        tier({'Sword': 180}, ['Joy_Receiver'], removes=['Junior_Rabbit'], alert="Cucara's Sword evolved!"),
        tier({'Sword': 360}, ['Judgement_Roar'], removes=['Junior_Rabbit', 'Joy_Receiver'], alert="Cucara's Sword evolved!"),
        # Bow
        tier({'Bow': 1}, ['Key_Labor'], alert='Cucara gained access to prf Bow!'),
        tier({'Bow': 180}, ['Knowledge_Learner'], removes=['Key_Labor'], alert="Cucara's Bow evolved!"),
        tier({'Bow': 360}, ['Kindness_Lover'], removes=['Key_Labor', 'Knowledge_Learner'], alert="Cucara's Bow evolved!"),
    ),

    'Scintilla': chain('Harpy_Arsenal',
        # Monster
        tier({'Monster': 120}, ['Carbide_Claws'], removes=['Ironclad_Claws'], alert="Scintilla's Monster weapon evolved!"),
        tier({'Monster': 240}, ['Runecarbide_Claws'], removes=['Ironclad_Claws', 'Carbide_Claws'], alert="Scintilla's Monster weapon evolved!"),
        tier({'Monster': 480}, ['Royal_Claws'], removes=['Ironclad_Claws', 'Carbide_Claws', 'Runecarbide_Claws'], alert="Scintilla's Monster weapon evolved!"),
        # Axe
        tier({'Axe': 1}, ['Iron_Club_Harpy'], alert='Scintilla gained access to prf Axes!'),
        tier({'Axe': 360}, ['Steel_Club_Harpy'], removes=['Iron_Club_Harpy'], alert="Scintilla's Axe evolved!"),
        tier({'Axe': 420}, ['Silver_Club_Harpy'], removes=['Iron_Club_Harpy', 'Steel_Club_Harpy'], alert="Scintilla's Axe evolved!"),
        # Staff
        tier({'Staff': 180}, ['Plague_Staff_Blast_Harpy', 'Plague_Staff_Harpy'], removes=['Venom_Staff_Harpy'], equip='Plague_Staff_Harpy', alert=[("Scintilla's Staff magic evolved!", 'Plague_Staff_Harpy')]),
        tier({'Staff': 360}, ['Venom_Thorn_Harpy_Blast', 'Venom_Thorn_Harpy'], removes=['Venom_Staff_Harpy', 'Plague_Staff_Blast_Harpy', 'Plague_Staff_Harpy'], equip='Venom_Thorn_Harpy', alert=[("Scintilla's Staff magic evolved!", 'Venom_Thorn_Harpy')]),
    ),

    'Bart': chain('Bart_Arsenal',
        # Anima
        tier({'Anima': 120}, ['Bart_Anima_C'], removes=['Bart_Anima_E'], alert="Bart's Anima evolved!"),
        tier({'Anima': 240}, ['Bart_Anima_A'], removes=['Bart_Anima_E', 'Bart_Anima_C'], alert="Bart's Anima evolved!"),
        tier({'Anima': 420}, ['Bart_Anima_SSS'], removes=['Bart_Anima_E', 'Bart_Anima_C', 'Bart_Anima_A'], alert="Bart's Anima evolved!"),
        # Staff
        tier({'Staff': 1}, ['Snake_Staff'], alert='Bart gained access to prf Staff magic!'),
        tier({'Staff': 180}, ['Firesnake_Staff'], removes=['Snake_Staff'], alert="Bart's Staff magic evolved!"),
        tier({'Staff': 360}, ['Orochi_Staff'], removes=['Snake_Staff', 'Firesnake_Staff'], alert="Bart's Staff magic evolved!"),
        # Monster
        tier({'Monster': 1}, ['Sand_Snaketail'], alert='Bart gained access to prf Monster magic!'),
        tier({'Monster': 360}, ['Tail_Crush'], removes=['Sand_Snaketail'], alert="Bart's Monster magic evolved!"),
        tier({'Monster': 420}, ['Royal_Constriction'], removes=['Sand_Snaketail', 'Tail_Crush'], alert="Bart's Monster magic evolved!"),
    ),

    'Arno': chain('Arno_Arsenal',
        # Lance
        tier({'Lance': 120}, ['Wind_Spear'], removes=['Breeze_Javelin'], alert="Arno's Lance evolved!"),
        tier({'Lance': 240}, ['Gust_Front', 'Sonic_Boom', 'Mellow_Gale'], removes=['Breeze_Javelin', 'Wind_Spear', 'Air_Blade', 'Calming_Breeze'], alert=[("Arno's Lance evolved!", 'Gust_Front'), ("Arno's Air Blade evolved into Sonic Boom!", 'Sonic_Boom'), ("Arno's Calming Breeze evolved into Mellow Gale!", 'Mellow_Gale')]),
        tier({'Lance': 420}, ['Storm_Wall', 'Divine_Sandstorm', 'Divine_Sandstorm_Line', 'Snuggle_Storm'], removes=['Breeze_Javelin', 'Wind_Spear', 'Gust_Front', 'Sonic_Boom', 'Mellow_Gale'], alert=[("Arno's Lance evolved!", 'Storm_Wall'), ("Arno's Sonic Boom evolved into Divine Sandstorm!", 'Divine_Sandstorm'), ("Arno's Mellow_Gale evolved into Snuggle Storm!", 'Snuggle_Storm')]),
        tier({'Lance': 480}, ['Varatha'], removes=['Breeze_Javelin', 'Wind_Spear', 'Gust_Front', 'Storm_Wall'], alert="Arno's Lance evolved!"),
    ),

    'Alexander': chain('Alexander_Arsenal',
        # Bow
        tier({'Bow': 120}, ['Sturmpiercer'], removes=['Erster_Schuss'], alert="Alexander's Bow evolved!"),
        tier({'Bow': 240}, ['Weltbrecher'], removes=['Sturmpiercer'], alert="Alexander's Bow evolved!"),
        tier({'Bow': 420}, ['Blitzkrieg'], removes=['Weltbrecher'], alert="Alexander's Bow evolved!"),
        tier({'Bow': 480}, ['Hollenstolz'], removes=['Blitzkrieg'], alert="Alexander's Bow evolved!"),
    ),

    'Andre': chain('Andre_Arsenal',
        # Monster
        tier({'Monster': 300}, ['Minotaur_Fist'], removes=['Bone_Crusher'], alert="Andre's Monster evolved!"),
        tier({'Monster': 360}, ['Daemons_Bane'], removes=['Minotaur_Fist'], alert='Andre Monster evolved!'),
        tier({'Monster': 480}, ['Godhand'], removes=['Daemons_Bane'], alert='Andre Monster evolved!', extra='u("Andre").wexp[\'Monster\']'),
    ),

    'Atlas': chain('Atlas_Arsenal',
        # Sword
        tier({'Sword': 120}, ['Orichalcum_Sword'], removes=['Battle_Sword'], alert='Atlas Sword evolved!'),
        tier({'Sword': 240}, ['Adamantium_Sword'], removes=['Orichalcum_Sword'], alert='Atlas Sword evolved!'),
        tier({'Sword': 360}, ['Tatemikatsuchi', 'Dragon_Head', 'Peroroncino_Arm'], alert='Atlas Sword evolved!'),
        # World Vision comes a rank after Tatemikatsuchi, as it always has
        tier({'Sword': 420}, ['World_Vision'], removes=['Adamantium_Sword'], alert='Atlas Sword evolved!'),
        tier({'Sword': 480}, ['Leader_Untouch'], removes=['World_Vision'], alert='Atlas Sword evolved!'),
    ),

    'Azuth': chain('Azuth_Arsenal',
        # Dark
        tier({'Dark': 120}, ['Lost_Word'], removes=['First_Page'], alert='Azuth dark evolved!'),
        tier({'Dark': 240}, ['Dark_Grimoire'], removes=['Lost_Word'], alert='Azuth dark evolved!'),
        tier({'Dark': 420}, ['Dark_True'], removes=['Dark_Grimoire'], alert='Azuth dark evolved!'),
        tier({'Dark': 480}, ['DarkHold'], removes=['Dark_True'], alert='Azuth dark evolved!'),
        # Staff
        tier({'Staff': 240}, ['Nazarick_Order'], alert='Azuth gained access to Staves!'),
        tier({'Staff': 360}, ['Death_Adveniment'], alert='Azuth staff evolved!'),
        tier({'Staff': 480}, ['Null_Seer'], alert='Azuth staff evolved!'),
    ),

    'Clint': chain('Clint_Arsenal',
        # Bow
        tier({'Bow': 240}, ['Shooter_Pride'], removes=['Agent_Bow'], alert='Clint bow evolved!'),
        tier({'Bow': 360}, ['Legolas_Legacy'], removes=['Shooter_Pride'], alert='Clint bow evolved!'),
        tier({'Bow': 480}, ['All_Seeing_Eye'], removes=['Legolas_Legacy'], alert='Clint bow evolved!'),
        # Sword
        tier({'Sword': 480}, ['Knull_Path'], removes=['Revenge'], alert='Clint sword evolved!'),
    ),

    'Diana': chain('Dianas_Arsenal',
        # Bow
        tier({'Bow': 120}, ['Diana_Bow_C'], removes=['Diana_Bow_E'], alert='Diana bow evolved!'),
        tier({'Bow': 240}, ['Diana_Bow_A'], removes=['Diana_Bow_C'], alert='Diana bow evolved!'),
        tier({'Bow': 360}, ['Diana_Bow_SS'], removes=['Diana_Bow_A'], alert='Diana bow evolved!'),
        tier({'Bow': 480}, ['Diana_Bow_X'], removes=['Diana_Bow_SS'], alert='Diana bow evolved!'),
        # Sword
        tier({'Sword': 1}, ['Diana_Sword_E'], alert='Diana gained access to PRF swords!'),
        tier({'Sword': 180}, ['Diana_Sword_B'], removes=['Diana_Sword_E'], alert='Diana sword evolved!'),
        tier({'Sword': 300}, ['Diana_Sword_S'], removes=['Diana_Sword_B'], alert='Diana sword evolved!'),
        tier({'Sword': 420}, ['Diana_Sword_SSS'], removes=['Diana_Sword_S'], alert='Diana sword evolved!'),
        # Staff
        tier({'Staff': 1}, ['Diana_Staff_DMG_E', 'Diana_Staff_Switch_B'], alert='Diana gained access to PRF Staves!'),
        tier({'Staff': 240}, ['Diana_Staff_DMG_A'], removes=['Diana_Staff_DMG_E'], alert='Diana staff evolved!'),
        tier({'Staff': 360}, ['Diana_Staff_DMG_SS'], removes=['Diana_Staff_DMG_A'], alert='Diana staff evolved!'),
        tier({'Staff': 300}, ['Diana_Staff_Switch_S'], removes=['Diana_Staff_Switch_B'], alert='Diana staff evolved!'),
        tier({'Staff': 420}, ['Diana_Staff_Switch_SSS'], removes=['Diana_Staff_Switch_S'], alert='Diana staff evolved!'),
    ),

    'Eterna': chain('Eterna_Arsenal',
        # Sword
        tier({'Sword': 120}, ['Lordsworns_Straight_Sword'], removes=['Short_Sword_Eterna'], alert='Eterna sword evolved!'),
        tier({'Sword': 240}, ['Ornamental_Straight_Sword'], removes=['Lordsworns_Straight_Sword'], alert='Eterna sword evolved!'),
        tier({'Sword': 420}, ['Lordsworns_Great_Sword'], removes=['Ornamental_Straight_Sword'], alert='Eterna sword evolved!'),
        tier({'Sword': 480}, ['Gargoyles_Blackblade'], removes=['Lordsworns_Great_Sword'], alert='Eterna sword evolved!'),
        # Axe
        tier({'Axe': 1}, ['Knights_Hand_Axe'], alert='Eterna gained access to PRF Axes!'),
        tier({'Axe': 180}, ['Highland_Axe'], removes=['Knights_Hand_Axe'], alert='Eterna axe evolved!'),
        tier({'Axe': 360}, ['Gargoyles_Black_Axe'], removes=['Highland_Axe'], alert='Eterna axe evolved!'),
        # Lance
        tier({'Lance': 1}, ['Pike'], alert='Eterna gained access to PRF Lances!'),
        tier({'Lance': 180}, ['Spiked_Spear'], removes=['Pike'], alert='Eterna lance evolved!'),
        tier({'Lance': 360}, ['Serpent_Hunter'], removes=['Spiked_Spear'], alert='Eterna lance evolved!'),
        # Light
        tier({'Light': 1}, ['Flame_Sling'], alert='Eterna gained access to PRF Light!'),
        tier({'Light': 180}, ['Surge_O_Flame'], removes=['Flame_Sling'], alert='Eterna Light evolved!'),
        tier({'Light': 360}, ['Flame_of_the_Fell_God'], removes=['Surge_O_Flame'], alert='Eterna Light evolved!'),
    ),

    'Fajar': chain('Fajars_Arsenal',
        # Sword
        tier({'Sword': 120}, ['Raito'], removes=['Denki_Katana'], alert='Fajar sword evolved!'),
        tier({'Sword': 240}, ['Kaminari'], removes=['Raito'], alert='Fajar sword evolved!'),
        # Dawn Blade (rank B) was never handed out by the old event, which only replaced it
        tier({'Sword': 180}, ['Dawn_Blade'], equip=None, alert='Fajar gained a new sword!'),
        tier({'Sword': 300}, ['Dawn_Seeker'], removes=['Dawn_Blade'], alert='Fajar sword evolved!'),
        tier({'Sword': 420}, ['Inazuma'], removes=['Kaminari'], alert='Fajar sword evolved!'),
        tier({'Sword': 420}, ['Dawnbringer'], removes=['Dawn_Blade', 'Dawn_Seeker'], alert='Fajar sword evolved!'),
        tier({'Sword': 480}, ['Raikiri'], removes=['Inazuma'], alert='Fajar sword evolved!'),
        # Lance
        tier({'Lance': 1}, ['Gaia_Naginata'], alert='Fajar gained access to PRF Lances!'),
        tier({'Lance': 360}, ['Free_Fighter'], removes=['Gaia_Naginata'], alert='Fajar lance evolved!'),
        tier({'Lance': 420}, ['Unbound'], removes=['Free_Fighter'], alert='Fajar lance evolved!'),
    ),

    'Jack': chain('Jack_Arsenal',
        # Axe/Lance/Sword
        tier({'Sword': 480, 'Lance': 480, 'Axe': 480}, ['Sword_Axe_Lance'], alert='Jack sword evolved!'),
        # Sword
        tier({'Sword': 120}, ['Glowing_Sword'], removes=['Training_Sword'], alert='Jack sword evolved!'),
        tier({'Sword': 300}, ['Bright_Sword'], removes=['Glowing_Sword'], alert='Jack sword evolved!'),
        tier({'Sword': 420}, ['Hero_Sword'], removes=['Bright_Sword'], alert='Jack sword evolved!'),
        # Axe
        tier({'Axe': 1}, ['Training_Axe'], alert='Jack gained access to PRF Axes!'),
        tier({'Axe': 120}, ['Heated_Axe'], removes=['Training_Axe'], alert='Jack axe evolved!'),
        tier({'Axe': 300}, ['Burning_Axe'], removes=['Heated_Axe'], alert='Jack axe evolved!'),
        tier({'Axe': 420}, ['Hellfire_Axe'], removes=['Burning_Axe'], alert='Jack axe evolved!'),
        # Lance
        tier({'Lance': 1}, ['Training_Lance'], alert='Jack gained access to PRF Lances!'),
        tier({'Lance': 120}, ['Sparking_Lance'], removes=['Training_Lance'], alert='Jack lance evolved!'),
        tier({'Lance': 300}, ['Thunder_Lance'], removes=['Sparking_Lance'], alert='Jack lance evolved!'),
        tier({'Lance': 420}, ['Storm_Lance'], removes=['Thunder_Lance'], alert='Jack lance evolved!'),
    ),

    'Jaffar': chain('Jaffar_Arsenal',
        # Sword
        tier({'Sword': 120}, ['Reforged_Sword'], removes=['Broken_Edge'], alert='Jaffar Sword evolved!'),
        tier({'Sword': 180}, ['Anointed_Daggers'], alert='Jaffar Sword evolved!'),
        tier({'Sword': 240}, ['Deadly_Edge'], removes=['Reforged_Sword'], alert='Jaffar Sword evolved!'),
        tier({'Sword': 300}, ['Basiliscos_teeth'], removes=['Anointed_Daggers'], alert='Jaffar Sword evolved!'),
        tier({'Sword': 360}, ['Merhunes_Razor'], removes=['Deadly_Edge'], alert='Jaffar Sword evolved!'),
        tier({'Sword': 420}, ['Hassan_Aspect'], removes=['Basiliscos_teeth'], alert='Jaffar Sword evolved!'),
        tier({'Sword': 480}, ['Azrael_Sword'], removes=['Merhunes_Razor'], alert='Jaffar Sword evolved!'),
    ),

    'Jonathan': chain('Jonathans_Arsenal',
        # Axe
        tier({'Axe': 240}, ['The_Enforcer'], removes=['Royal_Axe'], alert='Jonathan axe evolved!'),
        tier({'Axe': 420}, ['Execution_Date'], removes=['The_Enforcer'], alert='Jonathan axe evolved!'),
        tier({'Axe': 480}, ['Perun'], removes=['Execution_Date'], alert='Jonathan axe evolved!'),
        # Sword
        tier({'Sword': 120}, ['Royal_Sword'], removes=['Sharpened_Sword'], alert='Jonathan sword evolved!'),
        tier({'Sword': 240}, ['Fados_Sword'], removes=['Royal_Sword'], alert='Jonathan sword evolved!'),
        tier({'Sword': 360}, ['Kingdoms_Reach'], removes=['Fados_Sword'], alert='Jonathan sword evolved!'),
        tier({'Sword': 480}, ['Gram'], removes=['Kingdoms_Reach'], alert='Jonathan sword evolved!'),
    ),

    'Lindsey': chain('Lindsey_Arsenal',
        # Dark
        tier({'Dark': 120}, ['L_Snake_Curse'], removes=['L_Slither_Hex'], alert='Lindsey dark evolved!'),
        tier({'Dark': 240}, ['L_Gorgons_Bane'], removes=['L_Snake_Curse'], alert='Lindsey dark evolved!'),
        tier({'Dark': 420}, ['L_Jormungandr'], removes=['L_Gorgons_Bane'], alert='Lindsey dark evolved!'),
        # Staff
        tier({'Staff': 360}, ['L_Faerie_Hex', 'L_Common_Goal'], removes=['L_Faerie_Fire', 'L_Shared_Burden'], alert='Lindsey staff evolved!'),
        tier({'Staff': 420}, ['L_Faerie_Rancor', 'L_Together_We_Stand'], removes=['L_Faerie_Hex', 'L_Shared_Burden', 'L_Common_Goal'], alert='Lindsey staff evolved!'),
        # Lance
        tier({'Lance': 1}, ['L_Ambush_Pike'], alert='Lindsey gained access to PRF Lances!'),
        tier({'Lance': 360}, ['L_Hunter_Lance'], removes=['L_Ambush_Pike'], alert='Lindsey lance evolved!'),
        tier({'Lance': 420}, ['L_Hunter_Queen'], removes=['L_Hunter_Lance'], alert='Lindsey lance evolved!'),
        tier({'Lance': 480}, ['L_Poseidon_Envoy'], removes=['L_Hunter_Queen'], alert='Lindsey lance evolved!'),
        # Axe
        tier({'Axe': 1}, ['L_Stone_Halberd'], alert='Lindsey gained access to PRF Axes!'),
        tier({'Axe': 120}, ['L_Boulder_Halberd'], removes=['L_Stone_Halberd'], alert='Lindsey axe evolved!'),
        tier({'Axe': 240}, ['L_Mountain_Range'], removes=['L_Boulder_Halberd'], alert='Lindsey axe evolved!'),
        tier({'Axe': 420}, ['L_Monolith'], removes=['L_Mountain_Range'], alert='Lindsey axe evolved!'),
        tier({'Axe': 480}, ['L_Filament_Tear'], removes=['L_Monolith'], alert='Lindsey axe evolved!'),
        # Sword
        tier({'Sword': 1}, ['L_Mourning_Blade'], alert='Lindsey gained access to PRF Swords!'),
        tier({'Sword': 120}, ['L_Funeral_Blade'], removes=['L_Mourning_Blade'], alert='Lindsey sword evolved!'),
        tier({'Sword': 240}, ['L_Sepulchre'], removes=['L_Funeral_Blade'], alert='Lindsey sword evolved!'),
        tier({'Sword': 420}, ['L_Catacomb'], removes=['L_Sepulchre'], alert='Lindsey sword evolved!'),
        tier({'Sword': 480}, ['L_Eternal_Rest'], removes=['L_Catacomb'], alert='Lindsey sword evolved!'),
        # Light
        tier({'Light': 1}, ['L_Dawning_Might'], alert='Lindsey gained access to PRF Light magic!'),
        tier({'Light': 360}, ['L_Prideful_Might'], removes=['L_Dawning_Might'], alert='Lindsey light evolved!'),
        tier({'Light': 420}, ['L_Glorious_Might'], removes=['L_Prideful_Might'], alert='Lindsey light evolved!'),
        # Anima
        tier({'Anima': 1}, ['L_Wolf_Spirit'], alert='Lindsey gained access to PRF Anima magic!'),
        tier({'Anima': 360}, ['L_Snake_Spirit'], removes=['L_Wolf_Spirit'], alert='Lindsey anima evolved!'),
        tier({'Anima': 420}, ['L_Oni_Spirit'], removes=['L_Snake_Spirit'], alert='Lindsey anima evolved!'),
    ),

    'Lyn': chain('Lyn_Arsenal',
        # Sword
        tier({'Sword': 120}, ['Triangle_Sword'], removes=['Short_Sword'], alert='Lyn sword evolved!'),
        tier({'Sword': 180}, ['Shine_Sword'], removes=['Light_Sword_Lyn'], alert='Lyn sword evolved!'),
        tier({'Sword': 300}, ['Luna_Sword'], removes=['Triangle_Sword'], alert='Lyn sword evolved!'),
        tier({'Sword': 360}, ['Divine_Sword'], removes=['Shine_Sword'], alert='Lyn sword evolved!'),
        tier({'Sword': 480}, ['Sol_Katti', 'Mani_Katti'], removes=['Divine_Sword', 'Luna_Sword'], alert=[('Lyn sword evolved!', 'Sol_Katti'), ('Lyn sword evolved!', 'Mani_Katti')]),
        # Bow
        tier({'Bow': 1}, ['Hunting_Bow'], alert='Lyn gained access to PRF Bows!'),
        tier({'Bow': 180}, ['Nomad_Bow'], removes=['Hunting_Bow'], alert='Lyn bow evolved!'),
        tier({'Bow': 360}, ['Reinfleche'], removes=['Nomad_Bow'], alert='Lyn bow evolved!'),
        tier({'Bow': 480}, ['Mulagir'], removes=['Reinfleche'], alert='Lyn bow evolved!'),
    ),

    'Oliver': chain('Oliver_Arsenal',
        # Dark
        tier({'Dark': 120}, ['Dark_Shock'], removes=['Dark_Spark'], alert='Oliver dark evolved!'),
        tier({'Dark': 360}, ['Umbral_Bolt'], removes=['Dark_Shock'], alert='Oliver dark evolved!'),
        tier({'Dark': 480}, ['Reaper_Lightning'], removes=['Umbral_Bolt'], alert='Oliver dark evolved!'),
        # Scare was never handed out by the old event, which only replaced it. It is a rank C tome.
        # It starts on cooldown, so the main tome stays equipped
        tier({'Dark': 120}, ['Scare'], equip=None, alert='Oliver learned a new Dark spell!'),
        tier({'Dark': 300}, ['Terrify'], removes=['Scare'], alert='Oliver dark evolved!'),
        tier({'Dark': 420}, ['Dragon_Fear'], removes=['Terrify'], alert='Oliver dark evolved!'),
        # Axe
        tier({'Axe': 1}, ['Reaper_Memento'], alert='Oliver gained access to PRF Axes!'),
        tier({'Axe': 240}, ['Bloodied_Memento'], removes=['Reaper_Memento'], alert='Oliver axe evolved!'),
        tier({'Axe': 360}, ['Mortal_Reminder'], removes=['Bloodied_Memento'], alert='Oliver axe evolved!'),
        tier({'Axe': 480}, ['Reaper_Revenge'], removes=['Mortal_Reminder'], alert='Oliver axe evolved!'),
        # Monster
        tier({'Monster': 1}, ['Dark_Lightning_Breath'], alert='Oliver gained access to a PRF Monster weapon!'),
        tier({'Monster': 480}, ['Fell_Storm'], removes=['Dark_Lightning_Breath'], alert='Oliver monster evolved!'),
    ),

    'Suu': chain('Slime_Arsenal',
        # Staff
        tier({'Staff': 180}, ['Suu_Storm_Staff'], removes=['Suu_Rain_Staff'], alert='Suu staff evolved!'),
        tier({'Staff': 360}, ['Suu_Typhoon_Staff'], removes=['Suu_Storm_Staff'], alert='Suu staff evolved!'),
        tier({'Staff': 120}, ['Suu_Mending_River'], removes=['Suu_Healing_Stream'], alert='Suu staff evolved!'),
        tier({'Staff': 240}, ['Suu_Sea_of_Life'], removes=['Suu_Mending_River'], alert='Suu staff evolved!'),
        tier({'Staff': 420}, ['Suu_Well_of_Eternity'], removes=['Suu_Sea_of_Life'], alert='Suu staff evolved!'),
        # Monster
        tier({'Monster': 1}, ['Suu_Slime_Shot'], alert='Suu gained access to Monster PRFs!'),
        tier({'Monster': 180}, ['Suu_Acid_Ball'], removes=['Suu_Slime_Shot'], alert='Suu monster evolved!'),
        tier({'Monster': 360}, ['Suu_Ooze_Burst'], removes=['Suu_Acid_Ball'], alert='Suu monster evolved!'),
        # Anima
        tier({'Anima': 120}, ['Suu_Aqua_Triple_Burst'], removes=['Suu_Aqua'], alert='Suu anima evolved!'),
        tier({'Anima': 360}, ['Suu_Geyser_Blasts'], removes=['Suu_Aqua_Triple_Burst'], alert='Suu anima evolved!'),
        tier({'Anima': 480}, ['Suu_Charybdis'], removes=['Suu_Geyser_Blasts'], alert='Suu anima evolved!'),
        # Axe
        tier({'Axe': 1}, ['Suu_Aymr'], alert='Suu axe evolved!'),
    ),

    'Tareon': chain('Tareon_Arsenal',
        # Axe
        tier({'Axe': 120}, ['Defensive_Axe'], removes=['Heavy_Axe'], alert='Tareon axe evolved!'),
        tier({'Axe': 300}, ['Cutting_Response'], removes=['Defensive_Axe'], alert='Tareon axe evolved!'),
        tier({'Axe': 480}, ['Bloodthirster'], removes=['Cutting_Response'], alert='Tareon axe evolved!'),
        # Dark
        tier({'Dark': 1}, ['Hidden_Darkness'], alert='Tareon gained access to Dark magic!'),
        tier({'Dark': 240}, ['Malefic_Force'], removes=['Hidden_Darkness'], alert='Tareon dark evolved!'),
        tier({'Dark': 420}, ['Inner_Darkness'], removes=['Malefic_Force'], alert='Tareon dark evolved!'),
        # Monster
        tier({'Monster': 1}, ['Training_Stone_Tareon'], alert='Tareon gained access to Monster PRFs!'),
        tier({'Monster': 300}, ['Gentle_Darkness'], removes=['Training_Stone_Tareon'], alert='Tareon monster evolved!'),
        tier({'Monster': 480}, ['Pitch_Black_Embrace'], removes=['Gentle_Darkness'], alert='Tareon monster evolved!'),
    ),

    'Tyrande': chain('Tyrande_Arsenal',
        # Staff
        tier({'Staff': 120}, ['Tyrande_Dryad_Staff'], removes=['Tyrande_Wooden_Staff'], alert='Tyrande staff evolved!'),
        tier({'Staff': 240}, ['Tyrande_Archdruid_Staff'], removes=['Tyrande_Dryad_Staff'], alert='Tyrande staff evolved!'),
        tier({'Staff': 420}, ['Tyrande_Natures_Judgement'], removes=['Tyrande_Archdruid_Staff'], alert='Tyrande staff evolved!'),
        # Her second staff chain comes a rank after the first, as it always has
        tier({'Staff': 180}, ['Tyrande_Verdant_Touch'], removes=['Tyrande_Leaf_Staff'], alert='Tyrande staff evolved!'),
        tier({'Staff': 300}, ['Tyrande_Nature_Embrace'], removes=['Tyrande_Verdant_Touch'], alert='Tyrande staff evolved!'),
        # Light
        tier({'Light': 1}, ['Tyrande_Natures_Glimmer'], alert='Tyrande gained access to Light magic!'),
        tier({'Light': 360}, ['Tyrande_Natures_Flame'], removes=['Tyrande_Natures_Glimmer'], alert='Tyrande light evolved!'),
        tier({'Light': 420}, ['Tyrande_Archdryads_Wrath'], removes=['Tyrande_Natures_Flame'], alert='Tyrande light evolved!'),
        # Anima
        tier({'Anima': 1}, ['Tyrande_Fissure'], alert='Tyrande gained access to Anima magic!'),
        tier({'Anima': 360}, ['Tyrande_Chasm'], removes=['Tyrande_Fissure'], alert='Tyrande anima evolved!'),
        tier({'Anima': 480}, ['Tyrande_Upheaval'], removes=['Tyrande_Chasm'], alert='Tyrande anima evolved!'),
    ),

    'Vector': chain('Vector_Arsenal',
        # Bow
        tier({'Bow': 300}, ['Rearmed_Lightgun'], removes=['Improvised_Rifle'], alert='Vector Bow evolved!'),
        tier({'Bow': 360}, ['Exterminator_MK5'], removes=['Rearmed_Lightgun'], alert='Vector Bow evolved!', extra='u("Vector").wexp[\'Bow\']'),
        tier({'Bow': 480}, ['Vindicare_Exitus'], alert='Vector Bow evolved!', extra='u("Vector").wexp[\'Bow\']'),
    ),

    'Vespera': chain('Vespera_Arsenal',
        # Sword
        tier({'Sword': 120}, ['Roxiam'], removes=['Glimmer'], alert='Vespera sword evolved!'),
        tier({'Sword': 240}, ['Shivas_Sword'], removes=['Roxiam'], alert='Vespera sword evolved!'),
        tier({'Sword': 420}, ['Save_The_Queen'], removes=['Shivas_Sword'], alert='Vespera sword evolved!'),
        # Light
        tier({'Light': 1}, ['Pure_Devotion_Vespera'], alert='Vespera gained access to Light magic!'),
        tier({'Light': 180}, ['Innocent_Light_Vespera'], removes=['Pure_Devotion_Vespera'], alert='Vespera Light evolved!'),
        tier({'Light': 360}, ['Divine_Reward_Vespera'], removes=['Innocent_Light_Vespera'], alert='Vespera Light evolved!'),
        tier({'Light': 480}, ['Heavens_Tome_Vespera'], removes=['Divine_Reward_Vespera'], alert='Vespera sword evolved!'),
        # Staff
        tier({'Staff': 1}, ['Area_Heal'], alert='Vespera gained access to Staff magic!'),
        tier({'Staff': 180}, ['Area_Mend'], removes=['Area_Heal'], alert='Vespera Staff evolved!'),
        tier({'Staff': 360}, ['Area_Recover'], removes=['Area_Mend'], alert='Vespera Staff evolved!'),
        # Monster
        tier({'Monster': 1}, ['Training_Stone_Vespera'], alert='Vespera gained access to Monster PRFs!'),
        tier({'Monster': 300}, ['Holy_Breath'], removes=['Training_Stone_Vespera'], alert='Vespera Monster evolved!'),
        tier({'Monster': 480}, ['Divine_Resurgence'], removes=['Holy_Breath'], alert='Vespera Monster evolved!'),
    ),

    'Wally': chain('Wally_Arsenal',
        # Monster
        tier({'Monster': 1}, ['Shielded_Grasp'], alert='Wally gained access to Monster PRFs!'),
        tier({'Monster': 180}, ['Plated_Grasp'], removes=['Shielded_Grasp'], alert='Wally monster evolved!'),
        tier({'Monster': 240}, ['Runeguard_Grasp'], removes=['Plated_Grasp'], alert='Wally monster evolved!'),
        tier({'Monster': 480}, ['Undefeated_Grasp'], removes=['Runeguard_Grasp'], alert='Wally monster evolved!'),
        # Light
        tier({'Light': 1}, ['Blinding_Stare'], alert='Wally gained access to Light magic!'),
        tier({'Light': 180}, ['Radiant_Stare'], removes=['Blinding_Stare'], alert='Wally light evolved!'),
        tier({'Light': 360}, ['Overseers_Sight'], removes=['Radiant_Stare'], alert='Wally light evolved!'),
        # Staff
        # Area Heal (rank E) was never handed out by the old event, which only replaced it
        tier({'Staff': 1}, ['Area_Heal_Wally'], alert='Wally gained access to staves!'),
        tier({'Staff': 180}, ['Area_Mend_Wally'], removes=['Area_Heal_Wally'], alert='Wally staff evolved!'),
        tier({'Staff': 360}, ['Area_Recover_Wally'], removes=['Area_Mend_Wally'], alert='Wally staff evolved!'),
    ),

    'Claude': chain('Claude_Arsenal',
        # Bow
        tier({'Bow': 120}, ['Killer_Bow_Plus'], removes=['Training_Bow_Plus'], alert='Claude bow evolved!'),
        tier({'Bow': 240}, ['Bow_of_Zoltan'], removes=['Killer_Bow_Plus'], alert='Claude bow evolved!'),
        tier({'Bow': 360}, ['Dormant_Failnaught', 'Ashes_and_Dust'], removes=['Bow_of_Zoltan', 'Fusillade'], alert='Claude bow evolved!'),
        tier({'Bow': 480}, ['True_Failnaught'], removes=['Dormant_Failnaught'], alert='Claude bow evolved!'),
        # Sword
        tier({'Sword': 1}, ['Killing_Edge_Plus', 'Windsweep_C'], alert='Claude gained access to Sword PRFs!'),
        tier({'Sword': 300}, ['Sword_of_Zoltan_Plus', 'Windsweep_S'], removes=['Killing_Edge_Plus'], alert='Claude sword evolved!'),
        tier({'Sword': 420}, ['Sword_of_Begalta', 'Windsweep_SSS'], removes=['Sword_of_Zoltan_Plus'], alert='Claude sword evolved!'),
        # Axe
        tier({'Axe': 1}, ['Killer_Axe_Plus', 'Diamond_Axe_C'], alert='Claude gained access to PRF Axes!'),
        tier({'Axe': 300}, ['Axe_of_Zoltan_Plus', 'Diamond_Axe_S'], removes=['Killer_Axe_Plus'], alert='Claude axe evolved!'),
        tier({'Axe': 420}, ['Dahaka', 'Diamond_Axe_SSS'], removes=['Axe_of_Zoltan_Plus'], alert='Claude axe evolved!'),
    ),

    'Eclipso': chain('Eclipso_Arsenal',
        # Light
        tier({'Light': 240}, ['Blighted_Shine'], removes=['Blighted_Glow'], alert="Eclipso's light magic evolved!"),
        tier({'Light': 360}, ['Judgement_Light'], removes=['Blighted_Glow', 'Blighted_Shine'], alert="Eclipso's light magic evolved!"),
        tier({'Light': 480}, ['True_Judgement'], removes=['Blighted_Glow', 'Blighted_Shine', 'Judgement_Light'], alert="Eclipso's light magic evolved!"),
        # Staff
        tier({'Staff': 120}, ['Arcane_Mending'], removes=['Arcane_Healing'], alert="Eclipso's staff evolved!"),
        tier({'Staff': 240}, ['Arcane_Recovery'], removes=['Arcane_Healing', 'Arcane_Mending'], alert="Eclipso's staff evolved!"),
        tier({'Staff': 360}, ['Arcane_Multiheal'], removes=['Arcane_Healing', 'Arcane_Mending', 'Arcane_Recovery'], alert="Eclipso's staff evolved!"),
        tier({'Staff': 480}, ['Arcane_Reconstruction'], removes=['Arcane_Healing', 'Arcane_Mending', 'Arcane_Recovery', 'Arcane_Multiheal'], alert="Eclipso's staff evolved!"),
        tier({'Staff': 60}, ['Inflict_Curse'], alert='Eclipso gained access to prf Staff!'),
        tier({'Staff': 180}, ['Spread_Curse'], removes=['Inflict_Curse'], alert="Eclipso's staff evolved!"),
        tier({'Staff': 300}, ['Mass_Spread_Curse'], removes=['Inflict_Curse', 'Spread_Curse'], alert="Eclipso's staff evolved!"),
        tier({'Staff': 420}, ['Doom_All'], removes=['Inflict_Curse', 'Spread_Curse', 'Mass_Spread_Curse'], alert="Eclipso's staff evolved!"),
    ),

    'Davius': chain('Davius_Arsenal',
        # Sword
        tier({'Sword': 120}, ['Knights_Oblivion'], removes=['Nameless'], alert="Davius's Sword evolved!"),
        tier({'Sword': 240}, ['Victory'], removes=['Nameless', 'Knights_Oblivion'], alert="Davius's Sword evolved!"),
        tier({'Sword': 420}, ['Void_Cutter'], removes=['Nameless', 'Knights_Oblivion', 'Victory'], alert="Davius's Sword evolved!"),
        tier({'Sword': 480}, ['Soulmourne'], removes=['Nameless', 'Knights_Oblivion', 'Victory', 'Void_Cutter'], alert="Davius's Sword evolved!"),
        # Axe
        tier({'Axe': 1}, ['Hollow_Axe'], alert='Davius gained access to prf Axes!'),
        tier({'Axe': 240}, ['Dragon_Slayer'], removes=['Hollow_Axe'], alert="Davius's Axe evolved!"),
        tier({'Axe': 360}, ['Draco_Subjugator'], removes=['Hollow_Axe', 'Dragon_Slayer'], alert="Davius's Axe evolved!"),
        tier({'Axe': 480}, ['Faraam'], removes=['Hollow_Axe', 'Dragon_Slayer', 'Draco_Subjugator'], alert="Davius's Axe magic evolved!"),
    ),

    'Lyrallia': chain('Lyrallia_Arsenal',
        # Anima
        tier({'Anima': 120}, ['Lyrallia_Constructed_Arcfire'], removes=['Lyrallia_Crafted_Ember'], alert="Lyrallia's Anima magic evolved!"),
        tier({'Anima': 240}, ['Lyrallia_Improved_Bolganone'], removes=['Lyrallia_Crafted_Ember', 'Lyrallia_Constructed_Arcfire'], alert="Lyrallia's Anima magic evolved!"),
        tier({'Anima': 480}, ['Lyrallia_Perfected_Rexflame'], removes=['Lyrallia_Crafted_Ember', 'Lyrallia_Constructed_Arcfire', 'Lyrallia_Improved_Bolganone'], alert="Lyrallia's Anima magic evolved!"),
        tier({'Anima': 180}, ['Lyrallia_Gallian_Whirl'], removes=['Lyrallia_Gust'], alert="Lyrallia's Anima magic evolved!"),
        tier({'Anima': 300}, ['Lyrallia_Phoenincian_Tornado'], removes=['Lyrallia_Gust', 'Lyrallia_Gallian_Whirl'], alert="Lyrallia's Anima magic evolved!"),
        # Dark
        tier({'Dark': 120}, ['Lyrallia_Carreau'], removes=['Lyrallia_Worm'], alert="Lyrallia's Dark magic evolved!"),
        tier({'Dark': 240}, ['Lyrallia_Verrine'], removes=['Lyrallia_Worm', 'Lyrallia_Carreau'], alert="Lyrallia's Dark magic evolved!"),
        tier({'Dark': 360}, ['Lyrallia_Balberith'], removes=['Lyrallia_Worm', 'Lyrallia_Carreau', 'Lyrallia_Verrine'], alert="Lyrallia's Dark magic evolved!"),
        tier({'Dark': 480}, ['Lyrallia_Birthright_Denied'], removes=['Lyrallia_Worm', 'Lyrallia_Carreau', 'Lyrallia_Verrine', 'Lyrallia_Balberith'], alert="Lyrallia's Dark magic evolved!"),
        # Sword
        tier({'Sword': 1}, ['Lyrallia_Gallian_Khukri'], alert='Lyrallia gained access to PRF Swords!'),
        tier({'Sword': 240}, ['Lyrallia_Gallian_Tooth'], removes=['Lyrallia_Gallian_Khukri'], alert="Lyrallia's sword evolved!"),
        tier({'Sword': 360}, ['Lyrallia_Gallian_Fang'], removes=['Lyrallia_Gallian_Khukri', 'Lyrallia_Gallian_Tooth'], alert="Lyrallia's sword evolved!"),
    ),

    'Zoro': chain('Zoro_Arsenal',
        # Sword
        tier({'Sword': 120}, ['Steel_Katana'], removes=['Practice_Sword'], alert="Zoro's sword evolved!"),
        tier({'Sword': 240}, ['Wado_Ichimonji'], removes=['Practice_Sword', 'Steel_Katana'], alert="Zoro's sword evolved!"),
        tier({'Sword': 360}, ['Wano_Treasures'], removes=['Practice_Sword', 'Steel_Katana', 'Wado_Ichimonji'], alert="Zoro's sword evolved!"),
        tier({'Sword': 480}, ['Enma'], removes=['Practice_Sword', 'Steel_Katana', 'Wado_Ichimonji', 'Wano_Treasures'], alert="Zoro's sword evolved!"),
    ),

    'Karu': chain('Karu_Arsenal',
        # Sword
        tier({'Sword': 120}, ['Karu_Honoured_Katana'], removes=['Karu_Worn_Dachi'], alert="Karu's sword evolved!"),
        tier({'Sword': 240}, ['Karu_Vulpine_Oath'], removes=['Karu_Worn_Dachi', 'Karu_Honoured_Katana'], alert="Karu's sword evolved!"),
        tier({'Sword': 360}, ['Karu_Nine_fold_Vow'], removes=['Karu_Worn_Dachi', 'Karu_Honoured_Katana', 'Karu_Vulpine_Oath'], alert="Karu's sword evolved!"),
        tier({'Sword': 480}, ['Karu_Eternal_Commitment'], removes=['Karu_Worn_Dachi', 'Karu_Honoured_Katana', 'Karu_Vulpine_Oath', 'Karu_Nine_fold_Vow'], alert="Karu's sword evolved!"),
        tier({'Sword': 180}, ['Karu_Vulpine_Cunning'], alert='Karu drew a foxfire knife!'),
        tier({'Sword': 300}, ['Karu_Ninefold_Stiletto'], removes=['Karu_Vulpine_Cunning'], alert='Karu drew a foxfire knife!'),
        # Bow
        tier({'Bow': 120}, ['Karu_Oathsworns_Yumi'], alert='Karu took up a yumi!'),
        tier({'Bow': 240}, ['Karu_Deathsworn_Yumi'], removes=['Karu_Oathsworns_Yumi'], alert='Karu took up a yumi!'),
        tier({'Bow': 360}, ['Karu_Life_Harvester'], removes=['Karu_Oathsworns_Yumi', 'Karu_Deathsworn_Yumi'], alert='Karu took up a yumi!'),
        # Anima
        tier({'Anima': 240}, ['Karu_Kirisaku_Kaze'], alert='Karu channeled slicing wind!'),
        tier({'Anima': 360}, ['Karu_Kirisaku_Tatsumaki'], removes=['Karu_Kirisaku_Kaze'], alert='Karu channeled slicing wind!'),
        # Axe
        tier({'Axe': 1}, ['Karu_Iron_Rod'], alert='Karu hefted an iron rod!'),
        tier({'Axe': 240}, ['Karu_Hasaibo'], removes=['Karu_Iron_Rod'], alert='Karu hefted an iron rod!'),
        tier({'Axe': 360}, ['Karu_Yamahira_Bo'], removes=['Karu_Iron_Rod', 'Karu_Hasaibo'], alert='Karu hefted an iron rod!'),
    ),

    'Entoilan': chain('Entoilan_Arsenal',
        # Lance
        tier({'Lance': 120}, ['Entoilan_Dzemael_Spear'], removes=['Entoilan_Ishgardian_Spear'], alert="Entoilan's lance evolved!"),
        tier({'Lance': 240}, ['Entoilan_Brionac'], removes=['Entoilan_Ishgardian_Spear', 'Entoilan_Dzemael_Spear'], alert="Entoilan's lance evolved!"),
        tier({'Lance': 360}, ['Entoilan_Trishula'], removes=['Entoilan_Ishgardian_Spear', 'Entoilan_Dzemael_Spear', 'Entoilan_Brionac'], alert="Entoilan's lance evolved!"),
        tier({'Lance': 480}, ['Entoilan_Midgardsormrs_Fang'], removes=['Entoilan_Ishgardian_Spear', 'Entoilan_Dzemael_Spear', 'Entoilan_Brionac', 'Entoilan_Trishula'], alert="Entoilan's lance evolved!"),
        # Light
        tier({'Light': 1}, ['Entoilan_Holy_Spirit'], alert='Entoilan channeled holy light!'),
        tier({'Light': 240}, ['Entoilan_Lumiere_du_Repos'], removes=['Entoilan_Holy_Spirit'], alert='Entoilan channeled holy light!'),
        tier({'Light': 360}, ['Entoilan_Confietior'], removes=['Entoilan_Holy_Spirit', 'Entoilan_Lumiere_du_Repos'], alert='Entoilan channeled holy light!'),
        tier({'Light': 300}, ['Entoilan_Holy_Circle'], alert='Entoilan raised a Holy Circle!'),
        # Anima
        tier({'Anima': 1}, ['Entoilan_Blizzard'], alert='Entoilan loosed frigid spikes!'),
        tier({'Anima': 360}, ['Entoilan_Frozen_Fury'], removes=['Entoilan_Blizzard'], alert='Entoilan loosed frigid spikes!'),
        # Dark
        tier({'Dark': 1}, ['Entoilan_Nidhoggs_Gaze'], alert="Entoilan's draconic wrath surged!"),
        tier({'Dark': 360}, ['Entoilan_Akh_Morn'], removes=['Entoilan_Nidhoggs_Gaze'], alert="Entoilan's draconic wrath surged!"),
    ),

}
