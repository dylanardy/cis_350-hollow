"""Render proposed GUI changes without editing the game's source files."""
from pathlib import Path
import difflib
import hashlib
import os
import sys

os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import pygame
import GUI as gui_module
from Characters import Characters

source = ROOT / 'GUI.py'
original_bytes = source.read_bytes()
original = original_bytes.decode('utf-8').replace('\r\n', '\n')
anchor = '            y += 145\n'
assert original.count(anchor) == 1

hybrid = '''            traits = list(character.traits.items())
            highest = max(value for _, value in traits)
            best = " / ".join(trait.title() for trait, value in traits if value == highest)
            badge = self.fonts["small"].render(f"Best: {best} {highest}", True, self.colors["highlights"])
            badge_rect = pygame.Rect(self.width - badge.get_width() - 80, y + 12, badge.get_width() + 20, 30)
            badge_fill = tuple(int(channel * 0.18) for channel in self.colors["highlights"])
            pygame.draw.rect(self.screen, badge_fill, badge_rect, border_radius=5)
            self.screen.blit(badge, badge.get_rect(center=badge_rect.center))
            trait_width = (self.width - 272) // 4
            for index, (trait, value) in enumerate(traits):
                x = 188 + index * (trait_width + 12)
                color = "highlights" if value == highest else "accent"
                self.draw_text(f"{trait.title()}: {value}", x, y + 122, font="small", color=color)
                segment_width = (trait_width - 8) // 3
                for segment in range(3):
                    rect = (x + segment * (segment_width + 4), y + 142, segment_width, 5)
                    fill = color if segment < value else "ui_panel2"
                    pygame.draw.rect(self.screen, self.colors[fill], rect, border_radius=1)
            y += 160
'''

badges = '''            traits = list(character.traits.items())
            highest = max(value for _, value in traits)
            x = 188
            for trait, value in traits:
                label = self.fonts["small"].render(trait.title(), True, self.colors["second_text"])
                color = "highlights" if value == highest else "accent"
                score = self.fonts["normal"].render(str(value), True, self.colors[color])
                rect = pygame.Rect(x, y + 120, label.get_width() + score.get_width() + 34, 28)
                badge_fill = tuple(int(channel * 0.18) for channel in self.colors[color])
                pygame.draw.rect(self.screen, badge_fill, rect, border_radius=5)
                self.screen.blit(label, (rect.x + 10, rect.y + 6))
                self.screen.blit(score, (rect.right - score.get_width() - 10, rect.y + 4))
                x = rect.right + 10
            y += 160
'''

for name, replacement in [('bars-and-badge', hybrid), ('trait-badges', badges)]:
    proposal = original.replace(anchor, replacement, 1)
    directory = Path(__file__).resolve().parent / name
    directory.mkdir(exist_ok=True)
    (directory / 'GUI.proposed.py').write_text(proposal, encoding='utf-8')
    diff = ''.join(difflib.unified_diff(original.splitlines(True), proposal.splitlines(True),
                                       fromfile='a/GUI.py', tofile='b/GUI.py', n=2))
    (directory / 'proposed.patch').write_text(diff, encoding='utf-8')
    exec(compile(proposal, str(source), 'exec'), gui_module.__dict__)
    gui = gui_module.GUI('og')
    try:
        gui.draw_character_select(Characters)
        pygame.image.save(gui.screen, str(directory / 'example.png'))
        print(f'{name}: rendered {len(gui.buttons)} character selections')
        print(diff)
    finally:
        pygame.quit()

assert hashlib.sha256(source.read_bytes()).digest() == hashlib.sha256(original_bytes).digest()
print('Confirmed: game GUI.py is unchanged.')
