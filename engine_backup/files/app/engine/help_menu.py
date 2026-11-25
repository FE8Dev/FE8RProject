from __future__ import annotations

from typing import List, Optional, TYPE_CHECKING

import app.engine.config as cf
from app.constants import WINHEIGHT, WINWIDTH
from app.data.database.database import DB
from app.engine import (base_surf, engine, icons, item_funcs,
                        item_system, skill_system, text_funcs)
from app.engine.fonts import FONT
from app.engine.game_state import game
from app.engine.graphics.text.text_renderer import (fix_tags, font_height, render_text,
                                                    text_width)
from app.engine.sprites import SPRITES
from app.utilities import utils
from app.utilities.enums import HAlignment
from app.utilities.typing import NID

if TYPE_CHECKING:
    from app.engine.objects.skill import SkillObject
    from app.engine.objects.unit import UnitObject
    from app.engine.objects.item import ItemObject

MAX_TEXT_WIDTH = WINWIDTH - 40

class HelpDialog():
    help_logo = SPRITES.get('help_logo')
    font: NID = 'convo'

    def __init__(self, desc:str='', name:str=''):
        self.name = name
        self.last_time = self.start_time = 0
        self.transition_in = False
        self.transition_out = 0

        
        desc = text_funcs.translate(desc)
        lines = self.build_lines(desc)
        num_lines = len(lines)

        if lines:
            self.greatest_line_len = text_funcs.get_max_width(self.font, lines)
        else:
            self.greatest_line_len = 8
        if self.name:
            self.greatest_line_len = max(self.greatest_line_len, text_width(self.font, self.name))
            num_lines += 1

        self.create_dialog(desc)

        height = font_height(self.font) * num_lines + 16
        self.help_surf = base_surf.create_base_surf(self.dlg.width, height, 'help_bg_base')
        self.h_surf = engine.create_surface((self.dlg.width, height + 3), transparent=True)

    def create_dialog(self, desc):
        from app.engine import dialog
        desc = desc.replace('\n', '{br}')
        self.dlg = \
            dialog.Dialog.from_style(game.speak_styles.get('__default_help'), desc,
                                     width=self.greatest_line_len + 16)
        self.dlg.position = (0, (16 if self.name else 0))

    def get_width(self):
        return self.help_surf.get_width()

    def get_height(self):
        return self.help_surf.get_height()

    def find_num_lines(self, desc: str) -> int:
        '''Returns the number of lines in the description'''
        # Split on \n, then go through each element in the list
        # and break it into further strings if too long
        desc = desc.replace('{br}', '\n')
        lines = desc.split("\n")
        total_lines = len(lines)
        for line in lines:
            desc_length = text_width(self.font, line)
            total_lines += desc_length // MAX_TEXT_WIDTH
        return total_lines

    def build_lines(self, desc: str) -> List[str]:
        # Hard set num lines if desc is very short
        if '\n' in desc:
            desc_lines = desc.splitlines()
            lines = []
            for line in desc_lines:
                num = self.find_num_lines(line)
                line = text_funcs.split(self.font, line, num, MAX_TEXT_WIDTH)
                lines.extend(line)
        else:
            num = self.find_num_lines(desc)
            lines = text_funcs.split(self.font, desc, num, MAX_TEXT_WIDTH)
        lines = fix_tags(lines)
        return lines

    def set_transition_in(self):
        self.transition_in = True
        self.transition_out = 0
        self.start_time = engine.get_time()

    def handle_transition_in(self, time, h_surf):
        if self.transition_in:
            progress = utils.clamp((time - self.start_time) / 130., 0, 1)
            if progress >= 1:
                self.transition_in = False
            else:
                h_surf = engine.transform_scale(h_surf, (int(progress * h_surf.get_width()), int(progress * h_surf.get_height())))
        return h_surf

    def set_transition_out(self):
        self.transition_out = engine.get_time()

    def handle_transition_out(self, time, h_surf):
        if self.transition_out:
            progress = 1 - (time - self.transition_out) / 100.
            if progress <= 0.1:
                self.transition_out = 0
                progress = 0.1
            h_surf = engine.transform_scale(h_surf, (int(progress * h_surf.get_width()), int(progress * h_surf.get_height())))
        return h_surf

    def top_left(self, pos, right=False):
        if right:
            pos = (pos[0] - self.help_surf.get_width(), pos[1])
        if pos[0] + self.help_surf.get_width() >= WINWIDTH:
            pos = (WINWIDTH - self.help_surf.get_width() - 8, pos[1])
        if pos[1] + self.help_surf.get_height() >= WINHEIGHT:
            pos = (pos[0], max(0, pos[1] - self.help_surf.get_height() - 16))
        if pos[0] < 0:
            pos = (0, pos[1])
        return pos

    def final_draw(self, surf, pos, time, help_surf):
        # Draw help logo
        h_surf = engine.copy_surface(self.h_surf)
        h_surf.blit(help_surf, (0, 3))
        h_surf.blit(self.help_logo, (9, 0))

        if self.transition_in:
            h_surf = self.handle_transition_in(time, h_surf)
        elif self.transition_out:
            h_surf = self.handle_transition_out(time, h_surf)

        surf.blit(h_surf, pos)
        return surf

    def draw(self, surf, pos, right=False):
        time = engine.get_time()
        if time > self.last_time + 1000:  # If it's been at least a second since last update
            self.start_time = time - 16
            self.transition_in = True
            self.transition_out = 0
            self.create_dialog(self.dlg.plain_text)
        self.last_time = time

        help_surf = engine.copy_surface(self.help_surf)
        if self.name:
            render_text(help_surf, [self.font], [self.name], [game.speak_styles.get('__default_help').font_color], (8, 8))

        self.dlg.update()
        self.dlg.draw(help_surf)
        surf = self.final_draw(surf, self.top_left(pos, right), time, help_surf)
        return surf

class StatDialog(HelpDialog):
    text_font: NID = 'text'

    def __init__(self, desc, bonuses):
        self.last_time = self.start_time = 0
        self.transition_in = False
        self.transition_out = 0

        desc = text_funcs.translate(desc)
        self.plain_desc = desc
        self.bonuses = bonuses

        self.lines = fix_tags(text_funcs.line_wrap(self.font, desc, 144))
        height = font_height(self.font) * (len(self.lines) + len(self.bonuses)) + 16

        self.create_dialog(desc)

        self.help_surf = base_surf.create_base_surf(self.dlg.width, height, 'help_bg_base')
        self.h_surf = engine.create_surface((self.dlg.width, height + 3), transparent=True)

    def create_dialog(self, desc):
        from app.engine import dialog
        desc = desc.replace('\n', '{br}')

        bonuses = sorted(self.bonuses.items(), key=lambda x: x[0] != 'Base Value')
        color = game.speak_styles.get('__default_help').font_color
        for idx, (bonus, val) in enumerate(bonuses):
            if idx == 0:
                width = text_width(self.text_font, str(val))
                desc += '{br}<%s><%s>%s</></>' % (self.text_font, color, str(val))
            elif val > 0:
                width = text_width(self.text_font, '+' + str(val))
                desc += '{br}<%s><green>%s</></>' % (self.text_font, '+' + str(val))
            elif val < 0:
                width = text_width(self.text_font, str(val))
                desc += '{br}<%s><red>%s</></>' % (self.text_font, str(val))
            else:
                width = text_width(self.font, str(val))
                desc += '{br}<%s><%s>%s</></>' % (self.font, color, str(val))
            desc += '{max_speed}' + ('﹘' * (24 - width)) + '{starting_speed}<%s><%s>%s</></>' % (self.font, color, bonus)

        self.dlg = \
            dialog.Dialog.from_style(game.speak_styles.get('__default_help'), desc,
                                     width=160)
        self.dlg.position = (0, 0)

    def draw(self, surf, pos, right=False):
        time = engine.get_time()
        if time > self.last_time + 1000:  # If it's been at least a second since last update
            self.start_time = time - 16
            self.transition_in = True
            self.transition_out = 0
            self.create_dialog(self.plain_desc)
        self.last_time = time

        help_surf = engine.copy_surface(self.help_surf)

        if self.dlg:
            self.dlg.update()
            self.dlg.draw(help_surf)

        surf = self.final_draw(surf, self.top_left(pos, right), time, help_surf)
        return surf

ITEM_HELP_WIDTH = 220

class ItemHelpDialog(HelpDialog):
    text_font: NID = 'text'

    def __init__(self, item: ItemObject, first:bool=True, unit_override:Optional[UnitObject]=None):
        self.last_time = self.start_time = 0
        self.transition_in = False
        self.transition_out = 0

        self.item = item
        self.unit = self._resolve_unit(self.item, unit_override)
        
        show_name: bool = item_system.show_item_name_in_help_dlg(self.unit, self.item)
        self.name_override: Optional[str] = None
        self.v_offset: int = 0
        if not first or show_name:
            self.name_override = item_system.multi_desc_name_override(self.unit, self.item)
            if self.name_override is None:
                self.name_override = self.item.name # We still want to show the name, so just show the default.
            else:
                # maintain parity with item evals allowing reference to the item object via the 'item' name
                self.name_override = text_funcs.translate_and_text_evaluate(self.name_override, self.unit, self=self.item, local_args={'item': self.item})
            self.v_offset += 16

        weapon_rank = item_system.weapon_rank(self.unit, self.item)
        if not weapon_rank:
            if item.prf_unit or item.prf_class or item.prf_tag:
                weapon_rank = 'Prf'
            else:
                weapon_rank = '--'

        might = item_system.damage(self.unit, self.item)
        hit = item_system.hit(self.unit, self.item)
        if DB.constants.value('crit'):
            crit = item_system.crit(self.unit, self.item)
        else:
            crit = None
        weight = self.item.weight.value if self.item.weight else None
        # Get range
        rng = item_funcs.get_range_string(self.unit, self.item)

        self.vals = [weapon_rank, rng, weight, might, hit, crit]

        desc = text_funcs.translate_and_text_evaluate(
            self.item.desc,
            unit=self.unit,
            self=self.item)

        self.num_present = len([v for v in self.vals if v is not None])

        self.dlg = self.create_dialog(desc)
        fake_dlg = self.create_dialog(desc)
        if fake_dlg:
            fake_dlg.warp_speed()
            num_lines = len(fake_dlg.text_indices)
        else:
            num_lines = 0

        if self.num_present > 3:
            height = 48 + font_height(self.font) * num_lines
        else:
            height = 32 + font_height(self.font) * num_lines

        height += self.v_offset

        self.help_surf = base_surf.create_base_surf(ITEM_HELP_WIDTH, height, 'help_bg_base')
        self.h_surf = engine.create_surface((ITEM_HELP_WIDTH, height + 3), transparent=True)

    def _resolve_unit(self, item: ItemObject, unit: Optional[UnitObject]) -> Optional[UnitObject]:
        if unit:
            return unit
        if item.owner_nid:
            return game.get_unit(item.owner_nid)
        return None

    def create_dialog(self, desc: str):
        if desc:
            from app.engine import dialog
            desc = desc.replace('\n', '{br}')
            dlg: dialog.Dialog = \
                dialog.Dialog.from_style(game.speak_styles.get('__default_help'), desc,
                                         width=ITEM_HELP_WIDTH)
            y_height = 32 if self.num_present > 3 else 16
            dlg.position = (0, y_height + self.v_offset)
        else:
            dlg = None
        return dlg

    def build_lines(self, desc, width):
        if not desc:
            desc = ''
        # Hard set num lines if desc is very short
        if '\n' in desc:
            lines = desc.splitlines()
            self.lines = []
            for line in lines:
                line = text_funcs.line_wrap(self.font, line, width)
                self.lines.extend(line)
        else:
            self.lines = text_funcs.line_wrap(self.font, desc, width)
        self.lines = fix_tags(self.lines)

    def draw(self, surf, pos, right=False):
        time = engine.get_time()
        if time > self.last_time + 1000:  # If it's been at least a second since last update
            self.start_time = time - 16
            self.transition_in = True
            self.transition_out = 0
            if self.dlg:
                self.create_dialog(self.dlg.plain_text)
        self.last_time = time

        help_surf = engine.copy_surface(self.help_surf)
        weapon_type = item_system.weapon_type(self.unit, self.item)
        if weapon_type:
            icons.draw_weapon(help_surf, weapon_type, (8, 8 + self.v_offset))
        render_text(help_surf, [self.text_font], [str(self.vals[0])], ['blue'], (50, 8 + self.v_offset), HAlignment.RIGHT)

        if self.name_override is not None:
            render_text(help_surf, ['text'], [self.name_override], ['blue'], (8, 6))

        name_positions = [(56, 8), (106, 8), (8, 24), (56, 24), (106, 24)]
        name_positions.reverse()
        val_positions = [(100, 8), (144, 8), (50, 24), (100, 24), (144, 24)]
        val_positions.reverse()
        names = ['Rng', 'Wt', 'Mt', 'Hit', 'Crit']
        for v, n in zip(self.vals[1:], names):
            if v is not None:
                name_pos = name_positions.pop()
                render_text(help_surf, [self.text_font], [n], ['yellow'], (name_pos[0], name_pos[1] + self.v_offset))
                val_pos = val_positions.pop()
                render_text(help_surf, [self.text_font], [str(v)], ['blue'], (val_pos[0], val_pos[1] + self.v_offset), HAlignment.RIGHT)

        if self.dlg:
            self.dlg.update()
            self.dlg.draw(help_surf)

        surf = self.final_draw(surf, self.top_left(pos, right), time, help_surf)
        return surf

class SkillHelpDialog(HelpDialog):
    def __init__(self, skill: SkillObject, first:bool=True, unit_override:Optional[UnitObject]=None):
        # old behavior where the charge is just shown next to the name
        self.name = skill.name + self._get_charge_str(skill)
        self.last_time = self.start_time = 0
        self.transition_in = False
        self.transition_out = 0
        
        unit = self._resolve_unit(skill, unit_override)
        
        name_override: Optional[str] = skill_system.get_multi_desc_name_override(skill, unit)
        if not first and name_override is not None:
            # maintain parity with skill evals allowing access to the skill object via the 'skill' name
            self.name = text_funcs.translate_and_text_evaluate(name_override, unit, self=skill, local_args={'skill': skill})

        desc = skill.desc
        desc = text_funcs.translate_and_text_evaluate(desc, unit=unit_override)
        lines = self.build_lines(desc)
        num_lines = len(lines)

        if lines:
            self.greatest_line_len = text_funcs.get_max_width(self.font, lines)
        else:
            self.greatest_line_len = 8
        if self.name:
            self.greatest_line_len = max(self.greatest_line_len, text_width(self.font, self.name))
            num_lines += 1

        self.create_dialog(desc)

        height = font_height(self.font) * num_lines + 16
        self.help_surf = base_surf.create_base_surf(self.dlg.width, height, 'help_bg_base')
        self.h_surf = engine.create_surface((self.dlg.width, height + 3), transparent=True)

    def _get_charge_str(self, skill: SkillObject) -> str:
        if skill.data.get('total_charge'): # this is so programmer-coded
            charge = ' %d / %d' % (skill.data['charge'], skill.data['total_charge'])
        else:
            charge = ''
        return charge

    def _resolve_unit(self, skill: SkillObject, unit: Optional[UnitObject]) -> Optional[UnitObject]:
        if unit:
            return unit
        if skill.owner_nid:
            return game.get_unit(skill.owner_nid)
        return None
