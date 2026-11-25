"""
FE8R formshift as a skill instead of a class change.

A shifter has one class. That class's Fields say what its monster form looks like and which
weapon types each form wields:

    monster_map_sprite   map sprite of the monster form
    monster_anim         battle animation of the monster form
    monster_weapons      weapon types only the monster form wields, comma separated ("Monster")
    human_weapons        weapon types only the human form wields ("Lance,Axe,Bow")
    monster_movement     movement group of the monster form, where it differs ("Fliers")
    monster_tags         tags only the monster form has, comma separated ("Monster")

The class itself carries the human form's map sprite, battle animation, movement group and
tags, and marks every one of those weapon types usable. The unit always has exactly one of two skills, Form_Monster
or Form_Human, each with the `formshift_form` component below. Formshift swaps one for the other.
Nothing about the class changes, so stats, promotion gains and weapon ranks are untouched.
"""
from __future__ import annotations

from app.data.database.components import ComponentType
from app.data.database.database import DB
from app.data.database.skill_components import SkillComponent, SkillTags

def _field(unit, key: str) -> str:
    klass = DB.classes.get(unit.klass)
    if not klass:
        return ''
    for name, value in klass.fields:
        if name == key:
            return value
    return ''

def _weapon_types(unit, key: str) -> tuple:
    return tuple(part.strip() for part in _field(unit, key).split(',') if part.strip())

class FormshiftForm(SkillComponent):
    nid = 'formshift_form'
    desc = "The unit is in this form: 'monster' or 'human'. What each form looks like and wields comes from the unit's class Fields."
    tag = SkillTags.CUSTOM

    expose = ComponentType.String
    value = 'monster'

    def _monster(self) -> bool:
        return self.value.strip().lower() == 'monster'

    def forbidden_wtypes(self, unit):
        # A form cannot wield the other form's weapons
        return _weapon_types(unit, 'human_weapons' if self._monster() else 'monster_weapons')

    def change_map_sprite(self, unit):
        return _field(unit, 'monster_map_sprite') if self._monster() else None

    def change_animation(self, unit):
        return (_field(unit, 'monster_anim') or None) if self._monster() else None

    def movement_type(self, unit):
        return (_field(unit, 'monster_movement') or None) if self._monster() else None

    def additional_tags(self, unit, skill):
        return set(_weapon_types(unit, 'monster_tags')) if self._monster() else set()

    def after_add(self, unit, skill):
        if unit.sprite:
            unit.sprite.load_sprites()

    def after_add_from_restore(self, unit, skill):
        if unit.sprite:
            unit.sprite.load_sprites()

    def after_remove(self, unit, skill):
        if unit.sprite:
            unit.sprite.load_sprites()

def current_form(unit) -> str:
    """'monster', 'human', or '' for a unit that is not a shifter"""
    for skill in unit.skills:
        component = skill.components.get('formshift_form')
        if component:
            return component.value.strip().lower()
    return ''
