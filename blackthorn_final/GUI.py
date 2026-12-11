'''
GUI for The Hollow at Blackthorn, using pygame.
This module is responsible for rendering the game
state to the screen and handling user input events.
'''

import sys
from pathlib import Path
import pygame
import math
import re
import warnings

# Resolve assets relative to this file, including when launched elsewhere.
ROOT = (Path(__file__).resolve().parent
        if "__file__" in globals()
        else Path.cwd()
        )
ASSET_DIR = ROOT / "assets"


class GUI:
    TITLE = "The Hollow at Blackthorn"

    def __init__(self, theme_name="og"):
        pygame.init()

        self._theme = self.choose_theme(theme_name)
        self.width = 1200
        self.height = 800
        self.screen = pygame.display.set_mode((self.width, self.height),
                                              pygame.RESIZABLE)
        pygame.display.set_caption("The Hollow at Blackthorn")
        self.clock = pygame.time.Clock()

        self.buttons = []
        self.show_inventory = False
        self.show_map = False
        self.show_clues = False
        self.selected_clue = None
        self._state = None
        self._images = {}
        self._scaled_images = {}
        self._sounds = {}
        self._ambient_track = None
        self._ambience = None
        self._effects = None
        if pygame.mixer.get_init():
            pygame.mixer.set_reserved(2)
            self._ambience = pygame.mixer.Channel(0)
            self._effects = pygame.mixer.Channel(1)
            self._ambience.set_volume(0.35)
            self._effects.set_volume(0.55)

    @staticmethod
    def asset_key(value):
        return re.sub(r"[^a-z0-9]+", "_", str(value).lower()).strip("_")

    @staticmethod
    def scene_asset(scene_id):
        return "landing" if scene_id == "upperlanding" else scene_id

    def load_image(self, filename):
        if filename not in self._images:
            try:
                self._images[filename] = (
                    pygame.image.load(
                        str(ASSET_DIR / filename)
                    ).convert_alpha()
                )
            except (OSError, pygame.error) as error:
                self._images[filename] = None
                warnings.warn(f"Could not load image {filename}: {error}",
                              RuntimeWarning)
        return self._images[filename]

    def draw_image(self, filename, rect, *, cover=True, dim=0):
        """Fit cached artwork into a rectangle without stretching it."""
        rect = pygame.Rect(rect)
        source = self.load_image(filename)
        if source is None or rect.width <= 0 or rect.height <= 0:
            return False
        key = (filename, rect.size, cover, dim)
        if key not in self._scaled_images:
            ratios = (rect.width / source.get_width(),
                      rect.height / source.get_height())
            scale = max(ratios) if cover else min(ratios)
            size = (tuple(max(1, round(side * scale))
                    for side in source.get_size()))
            scaled = pygame.transform.smoothscale(source, size)
            canvas = pygame.Surface(rect.size, pygame.SRCALPHA)
            canvas.blit(scaled,
                        scaled.get_rect(center=canvas.get_rect().center))
            if dim:
                shade = pygame.Surface(rect.size, pygame.SRCALPHA)
                shade.fill((0, 0, 0, dim))
                canvas.blit(shade, (0, 0))
            self._scaled_images[key] = canvas
        self.screen.blit(self._scaled_images[key], rect)
        return True

    def portrait_asset(self, character):
        first_name = str(getattr(character, "name", "")).split()
        return (f"portrait_{self.asset_key(first_name[0])}.png"
                if first_name else None)

    def item_asset(self, item):
        name = self.asset_key(getattr(item, "name", item))
        filename = f"item_{name}.png"
        return filename if (ASSET_DIR / filename).is_file() else None

    def load_sound(self, filename):
        if not pygame.mixer.get_init():
            return None
        if filename not in self._sounds:
            try:
                self._sounds[filename] = pygame.mixer.Sound(
                    str(ASSET_DIR / filename))
            except (OSError, pygame.error) as error:
                self._sounds[filename] = None
                warnings.warn(
                    f"Could not load sound {filename}: {error}",
                    RuntimeWarning)
        return self._sounds[filename]

    def sync_audio(self, state=None):
        if self._ambience is None:
            return
        filename = "ambient_drone.wav"
        if state is not None and not state.game_over:
            filename = (
                f"{self.scene_asset(state.current_location)}_ambience.wav"
            )
        if filename != self._ambient_track:
            self._ambience.stop()
            sound = self.load_sound(filename)
            if sound is not None:
                self._ambience.play(sound, loops=-1, fade_ms=350)
            self._ambient_track = filename
        if state is not None and state.paused:
            self._ambience.pause()
            self._effects.pause()
        else:
            self._ambience.unpause()
            self._effects.unpause()

    def play_interaction_sound(self):
        if self._effects is not None:
            sound = self.load_sound("interact.wav")
            if sound is not None:
                self._effects.play(sound)

    def choose_theme(self, theme_name):
        # original color scheme/ palette & font - with # on right side is
        # what it is called in prototype
        if theme_name not in ("og", "red"):
            raise ValueError("Unknown theme: " + str(theme_name))
        if theme_name == 'og':
            self.main_bg = (5, 11, 18)  # INK
            self.ui_panel = (7, 19, 29)  # PANEL
            self.ui_panel2 = (10, 28, 40)  # PANEL2
            self.border = (37, 111, 139)  # LINE
            self.accent = (95, 210, 239)  # CYAN
            self.main_text = (208, 228, 238)  # PALE
            self.second_text = (130, 163, 180)  # MUTED
            self.danger = (194, 63, 67)  # RED
            self.highlights = (207, 167, 103)  # GOLD
            self.status = (91, 202, 162)  # GREEN
            self.bright_text = (241, 244, 239)  # WHITE
            self.dark_bg = (4, 10, 17)  # DARK
            self.font_name = "consolas"

    # ai generated color scheme/ palette with one of my chosen fonts
        if theme_name == 'red':
            self.main_bg = (19, 11, 16)
            self.ui_panel = (35, 19, 27)
            self.ui_panel2 = (50, 25, 35)
            self.border = (132, 57, 77)
            self.accent = (240, 120, 145)
            self.main_text = (247, 231, 234)
            self.second_text = (196, 155, 167)
            self.danger = (238, 83, 88)
            self.highlights = (218, 172, 120)
            self.status = (134, 181, 161)
            self.bright_text = (255, 248, 246)
            self.dark_bg = (11, 7, 10)
            self.font_name = "georgia"

        # fonts
        self.font = pygame.font.SysFont(self.font_name, 17)
        self.small_font = pygame.font.SysFont(self.font_name, 14)
        self.tiny_font = pygame.font.SysFont(self.font_name, 12)
        self.title_font = pygame.font.SysFont(self.font_name, 25, bold=True)
        self.big_font = pygame.font.SysFont(self.font_name, 34, bold=True)

        self.colors = {name: getattr(self, name) for name in (
            "main_bg", "ui_panel", "ui_panel2", "border", "accent",
            "main_text", "second_text", "danger", "highlights", "status",
            "bright_text", "dark_bg")}
        self.fonts = {"normal": self.font, "small": self.small_font,
                      "tiny": self.tiny_font, "title": self.title_font,
                      "big": self.big_font}
        return theme_name

    # theme getter/setter, may not need in end, not sure
    @property
    def theme(self):
        return self._theme

    @theme.setter
    def theme(self, theme_name):
        self._theme = self.choose_theme(theme_name)

    # !! needed help from AI past this point onward

    def update_game_state(self, state):
        self._state = state

    def draw_text(self, text, x, y, *, font="normal", color="main_text"):
        """Draw a single line. Names refer to theme fonts/colors."""
        text = str(text)
        font_obj = self.fonts[font]
        ink = self.colors[color] if isinstance(color, str) else color
        surface = font_obj.render(text, True, ink)
        self.screen.blit(surface, (x, y))
        return surface.get_rect(topleft=(x, y))

    def draw_wrapped(self, text, x, y, max_width, *, font="normal",
                     color="main_text", max_lines=None):
        """Draw wrapped text; returns the y coordinate below the last line."""
        font_obj = self.fonts[font]
        line_height = font_obj.get_linesize() + 4
        lines_drawn = 0
        for paragraph in str(text).splitlines() or [""]:
            words = paragraph.split()
            line = ""
            for word in words:
                candidate = f"{line} {word}".strip()
                if line and font_obj.size(candidate)[0] > max_width:
                    self.draw_text(line, x, y, font=font, color=color)
                    y += line_height
                    lines_drawn += 1
                    if max_lines is not None and lines_drawn >= max_lines:
                        return y
                    line = word
                else:
                    line = candidate
            if line or not words:
                self.draw_text(line, x, y, font=font, color=color)
                y += line_height
                lines_drawn += 1
                if max_lines is not None and lines_drawn >= max_lines:
                    return y
        return y

    def draw_panel(self, rect, *, elevated=False):
        rect = pygame.Rect(rect)
        color = "ui_panel2" if elevated else "ui_panel"
        pygame.draw.rect(self.screen, self.colors[color], rect,
                         border_radius=8)
        pygame.draw.rect(self.screen, self.colors["border"], rect, width=1,
                         border_radius=8)

    def draw_button(self, text, rect, action):
        """Register one button. Actions are data; GUI does not run game
        rules."""
        rect = pygame.Rect(rect)
        hovered = rect.collidepoint(pygame.mouse.get_pos())
        background = (self.colors["ui_panel2"] if hovered
                      else self.colors["ui_panel"])
        outline = self.colors["accent"] if hovered else self.colors["border"]
        pygame.draw.rect(self.screen, background, rect, border_radius=6)
        pygame.draw.rect(self.screen, outline, rect, width=2, border_radius=6)
        font = self.fonts["small"]
        # Trim button captions if a collaborator adds longer scene names.
        label = str(text)
        while label and font.size(label)[0] > rect.width - 16:
            label = label[:-1]
        if label != str(text) and len(label) > 3:
            label = label[:-3] + "..."
        rendered = font.render(label, True, self.colors["bright_text"])
        self.screen.blit(rendered, rendered.get_rect(center=rect.center))
        self.buttons.append((rect, action))

    def draw_menu(self):
        self.screen.fill(self.colors["main_bg"])
        self.draw_image("road.png", self.screen.get_rect(), dim=165)
        self.buttons.clear()
        center = self.width // 2
        title = self.fonts["big"].render(self.TITLE, True,
                                         self.colors["accent"])
        self.screen.blit(title,
                         title.get_rect(center=(center, self.height // 3)))
        self.draw_text("A branching horror story", center - 145,
                       self.height // 3 + 48, color="second_text")
        self.draw_button("Start Game",
                         (center - 120, self.height // 2, 240, 52),
                         {"type": "start_game"})
        other = "Red" if self.theme == "og" else "Original"
        self.draw_button(f"Switch Theme ({other})",
                         (center - 120, self.height // 2 + 68, 240, 48),
                         {"type": "toggle_theme"})

    def draw_character_select(self, characters):
        """Optional future screen for the notebook's character dictionary."""
        self.screen.fill(self.colors["main_bg"])
        self.buttons.clear()
        self.draw_text("Choose Your Character", 48, 48, font="title",
                       color="accent")
        if isinstance(characters, dict):
            entries = list(characters.items())
        else:
            entries = [(getattr(person, "name", str(i)), person)
                       for i, person in enumerate(characters)]
        y = 120
        for key, character in entries:
            name = getattr(character, "name", str(key))
            role = getattr(character, "role", "")
            portrait = self.portrait_asset(character)
            if portrait:
                self.draw_image(portrait, (48, y, 120, 120))
            self.draw_button(f"{name} - {role}".strip(" -"),
                             (188, y, self.width - 236, 54),
                             {"type": "select_character", "value": key})
            traits = list(character.traits.items())
            highest = max(value for _, value in traits)
            x = 188
            for trait, value in traits:
                label = self.fonts["small"].render(
                    trait.title(), True, self.colors["second_text"])
                color = "highlights" if value == highest else "accent"
                score = self.fonts["normal"].render(
                    str(value), True, self.colors[color])
                rect = pygame.Rect(
                    x, y + 62,
                    label.get_width() + score.get_width() + 34, 28)
                badge_fill = tuple(int(channel * 0.18)
                                   for channel in self.colors[color])
                pygame.draw.rect(self.screen, badge_fill, rect,
                                 border_radius=5)
                self.screen.blit(label, (rect.x + 10, rect.y + 6))
                self.screen.blit(
                    score, (rect.right - score.get_width() - 10, rect.y + 4))
                x = rect.right + 10
            self.draw_wrapped(getattr(character, "summary", ""), 188, y + 96,
                              self.width - 236, font="small",
                              color="second_text", max_lines=2)
            self.draw_wrapped(getattr(character, "special", ""), 188, y + 138,
                              self.width - 236, font="small",
                              color="highlights", max_lines=1)
            y += 160

    def draw_header(self, state):
        self.draw_panel((24, 16, self.width - 48, 70))
        self.draw_text(self.TITLE, 44, 34, font="title", color="accent")
        self.draw_text(f"THEME: {self.theme.upper()}", self.width - 260, 42,
                       font="small", color="second_text")

        # adding pause button to top right corner
        self.draw_button("Pause (Esc)", (self.width - 165, 30, 120, 40),
                         {"type": "pause_game"})

    def draw_location(self, state, rect):
        """Display the room image with interactions along the bottom."""

        self.draw_panel(rect)

        # Draw room background
        location_id = getattr(state, "current_location", "road")
        self.draw_image(f"{self.scene_asset(location_id)}.png",
                        rect.inflate(-4, -4), dim=170)

        # Room title and description stay near the top
        x = rect.x + 20
        y = rect.y + 18

        location = getattr(state, "current_location_obj", None)

        title = getattr(
            location,
            "name",
            str(location_id).replace("_", " ").title()
            )

        description = (
            location.get_description()
            if location else "This location is being developed."
        )

        if isinstance(description, tuple) and len(description) == 1:
            description = description[0]

        self.draw_text(
            title, x, y,
            font="title",
            color="highlights"
            )

        y = self.draw_wrapped(
            description,
            x, y + 40,
            rect.width - 40,
            max_lines=2
            )

        # Display remaining decisions near the top
        remaining = (
            state.get_remaining_decisions()
            if hasattr(state, "get_remaining_decisions")
            else None
            )

        remaining_text = (
            "No decision limit"
            if remaining is None
            else f"Decisions remaining: {remaining}"
        )

        self.draw_text(
            remaining_text,
            x, y + 5,
            font="small",
            color="second_text" if remaining != 0 else "danger"
            )

        # Get available interactions
        hotspots = state.get_interactions()

        if hotspots:

            # Create a translucent panel at the BOTTOM of the scene
            columns = 2 if rect.width >= 560 else 1

            button_height = 38
            button_gap = 8
            rows = math.ceil(len(hotspots) / columns)

            panel_height = (
                24 +  # heading and spacing
                rows * button_height +
                (rows - 1) * button_gap +
                24    # padding
                )

            panel_rect = pygame.Rect(
                rect.x + 12,
                rect.bottom - panel_height - 12,
                rect.width - 24,
                panel_height
                )

            # Transparent dark background
            overlay = pygame.Surface(
                panel_rect.size,
                pygame.SRCALPHA
                )

            overlay.fill((*self.colors["dark_bg"], 220))

            self.screen.blit(
                overlay,
                panel_rect.topleft
                )

            pygame.draw.rect(
                self.screen,
                self.colors["border"],
                panel_rect,
                width=1,
                border_radius=8
                )

            # Interaction heading
            self.draw_text(
                "INTERACTIONS",
                panel_rect.x + 12,
                panel_rect.y + 8,
                font="small",
                color="accent"
                )

            # Calculate button dimensions
            padding = 12
            button_width = (
                panel_rect.width -
                (padding * 2) -
                (button_gap * (columns - 1))
                ) // columns

            # Draw interaction buttons
            completed = state.actions_by_location.get(
                state.current_location, []
            )

            for i, spot in enumerate(hotspots):

                action_id = spot.interaction_id
                label = spot.label

                if action_id in completed and not spot.repeatable:
                    label = "USED: " + label

                column = i % columns
                row = i // columns

                button_x = (
                    panel_rect.x + padding +
                    column * (button_width + button_gap)
                )

                button_y = (
                    panel_rect.y + 30 +
                    row * (button_height + button_gap)
                )

                button_rect = pygame.Rect(
                    button_x,
                    button_y,
                    button_width,
                    button_height
                )

                self.draw_button(
                    label,
                    button_rect,
                    {
                        "type": "interact",
                        "value": str(action_id)
                    }
                )

    def draw_sidebar(self, state, rect):
        self.draw_panel(rect, elevated=True)
        x, y = rect.x + 18, rect.y + 18
        person = getattr(state, "character", None)
        portrait = self.portrait_asset(person)
        if portrait:
            self.draw_image(portrait, (rect.right - 100, y, 80, 96))
        self.draw_text("CHARACTER", x, y, font="small", color="accent")
        self.draw_text(getattr(person, "name", "Not selected"), x, y + 28,
                       font="title")
        self.draw_text(getattr(person, "role", ""), x, y + 65,
                       font="small", color="second_text")
        self.draw_text("INVENTORY", x, y + 124, font="small", color="accent")
        inventory = (state.get_inventory()
                     if hasattr(state, "get_inventory") else [])
        if not inventory:
            self.draw_text("(empty)", x, y + 152, font="small",
                           color="second_text")
        for i, item in enumerate(inventory[:5]):
            top = y + 152 + i * 26
            icon = self.item_asset(item)
            if icon:
                self.draw_image(icon, (x, top, 22, 22), cover=False)
            self.draw_text(str(getattr(item, "name", item)), x + 30, top,
                           font="small")
        if len(inventory) > 5:
            self.draw_text(f"+ {len(inventory)-5} more", x, y + 285,
                           font="small", color="second_text")

        self.draw_text("CLUES", x, y + 324, font="small", color="accent")
        clues = getattr(state, "clues", ())
        self.draw_text(f"Discovered: {len(clues)}", x, y + 354, font="small")
        self.draw_text("SURVIVAL", x, y + 399, font="small", color="accent")
        health_color = "danger" if state.health < 30 else "status"
        self.draw_text(f"Health: {state.health}/100", x, y + 429,
                       font="small", color=health_color)
        self.draw_text(f"Noise: {state.noise}   Threat: {state.threat}", x,
                       y + 454, font="small")

    def draw_bottom(self, state):
        rect = pygame.Rect(24, self.height - 180, self.width - 48, 156)
        self.draw_panel(rect)
        feedback = state.popup or {}
        self.draw_text(feedback.get("title", "BLACKTHORN"), rect.x + 18,
                       rect.y + 10, font="small",
                       color=feedback.get("color", "accent"))
        self.draw_wrapped(state.message, rect.x + 18, rect.y + 32,
                          rect.width - 36, font="small", max_lines=3)
        btn_y = rect.bottom - 52
        actions = [
            ("Paths (Space)", {"type": "open_paths"}),
            ("Inventory (I)", {"type": "toggle_inventory"}),
            ("Map (M)", {"type": "toggle_map"}),
            ("Clues (C)", {"type": "toggle_clues"}),
            ("Back", {"type": "go_back"}),
            ]

        gap = 40
        button_w = min(
            185, (rect.width - 36 - gap * (len(actions) - 1)) // len(actions))

        # Calculate total width and center the entire bottom row
        total_width = len(actions) * button_w + (len(actions) - 1) * gap
        start_x = rect.x + (rect.width - total_width) // 2

        for i, (caption, action) in enumerate(actions):
            button_x = start_x + i * (button_w + gap)
            self.draw_button(caption, (button_x, btn_y, button_w, 40), action)

    def draw_game(self, state):
        """Render the existing objects without modifying gameplay data."""
        self.update_game_state(state)
        self.width, self.height = self.screen.get_size()
        self.screen.fill(self.colors["main_bg"])
        self.buttons.clear()
        self.draw_header(state)
        content_top = 100
        content_bottom = self.height - 198
        content_height = max(240, content_bottom - content_top)
        sidebar_width = min(365, max(290, self.width // 3))
        main_width = self.width - sidebar_width - 68
        self.draw_location(state, pygame.Rect(24, content_top, main_width,
                                              content_height))
        self.draw_sidebar(state, pygame.Rect(44 + main_width, content_top,
                                             sidebar_width, content_height))
        self.draw_bottom(state)

        # Overlay buttons take priority over those behind the overlay.
        if getattr(state, "game_over", False):
            self.buttons.clear()
            self.draw_game_over(state)
        elif getattr(state, "paused", False):
            self.buttons.clear()
            self.draw_pause()
        elif state.encounter is not None:
            self.show_inventory = self.show_map = self.show_clues = False
            self.buttons.clear()
            self.draw_encounter(state)
        elif state.navigation_open:
            self.show_inventory = self.show_map = self.show_clues = False
            self.buttons.clear()
            self.draw_paths(state)
        elif self.show_clues:
            self.buttons.clear()
            self.draw_clues(state)
        elif self.show_inventory:
            self.buttons.clear()
            self.draw_inventory(state)
        elif self.show_map:
            self.buttons.clear()
            self.draw_map(state)

    def _overlay(self, title, size=(620, 500)):
        shade = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 195))
        self.screen.blit(shade, (0, 0))
        panel = pygame.Rect(0, 0, *size)
        panel.center = (self.width // 2, self.height // 2)
        self.draw_panel(panel, elevated=True)
        self.draw_text(title, panel.x + 26, panel.y + 20, font="title",
                       color="accent")
        return panel

    def draw_inventory(self, state):
        panel = self._overlay("Inventory - select an item to inspect or use",
                              (880, 620))
        inventory = state.get_inventory()
        if not inventory:
            self.draw_text("You have not collected any items.",
                           panel.x + 26, panel.y + 90, color="second_text")
        for index, item in enumerate(inventory):
            name = getattr(item, "name", str(item))
            left = panel.x + 26 + (index % 2) * 420
            top = panel.y + 84 + (index // 2) * 58
            icon = self.item_asset(item)
            if icon:
                self.draw_image(icon, (left, top, 38, 38), cover=False)
            self.draw_button(name, (left + 50, top, 334, 40),
                             {"type": "use_item", "value": name})
        self.draw_wrapped(state.message, panel.x + 26, panel.bottom - 170,
                          panel.width - 52, font="small", max_lines=4)
        self.draw_button("Close (Esc)",
                         (panel.right - 167, panel.bottom - 64, 140, 40),
                         {"type": "close_overlay"})

    def draw_clues(self, state):
        panel = self._overlay("Clue Journal", (1120, 720))
        clues = state.get_clue_journal()
        if not clues:
            self.draw_text("You have not discovered any clues yet.",
                           panel.x + 26, panel.y + 90,
                           color="second_text")
        if clues and self.selected_clue not in {clue['id'] for clue in clues}:
            self.selected_clue = clues[0]['id']
        for index, clue in enumerate(clues):
            self.draw_button(clue['name'],
                             (panel.x + 26, panel.y + 74 + index * 27,
                              324, 24),
                             {"type": "select_clue", "value": clue['id']})
        details = state.get_clue_details(self.selected_clue)
        if details:
            left, top = panel.x + 380, panel.y + 80
            top = self.draw_wrapped(details['name'], left, top,
                                    panel.width - 410, font="title",
                                    color="highlights", max_lines=2)
            top = self.draw_wrapped(details['description'], left, top + 24,
                                    panel.width - 410, max_lines=13)
            self.draw_text("HINT", left, top + 24, font="small",
                           color="accent")
            self.draw_wrapped(details['hint'], left, top + 54,
                              panel.width - 410, font="small",
                              color="second_text", max_lines=6)
        self.draw_button("Close (Esc)",
                         (panel.right - 167, panel.bottom - 64, 140, 40),
                         {"type": "close_overlay"})

    def draw_paths(self, state):
        panel = self._overlay("Available Paths", (820, 560))
        self.draw_text("Travel is free. Used decisions stay used.",
                       panel.x + 26, panel.y + 70,
                       font="small", color="second_text")
        for index, route in enumerate(state.get_available_paths()):
            self.draw_button(state.get_path_label(route),
                             (panel.x + 26, panel.y + 112 + index * 56,
                              panel.width - 52, 44),
                             {"type": "move", "value": route})
        self.draw_wrapped(state.message, panel.x + 26, panel.bottom - 176,
                          panel.width - 52, font="small", max_lines=4)
        self.draw_button("Close (Esc)",
                         (panel.right - 167, panel.bottom - 64, 140, 40),
                         {"type": "close_paths"})

    def draw_encounter(self, state):
        title, description, choices = state.get_encounter()
        panel = self._overlay(title, (1000, 620))
        if state.killer_visible:
            self.draw_image("the_watcher.png",
                            (panel.x + 24, panel.y + 76, 270, 440),
                            cover=False)
        self.draw_wrapped(description, panel.x + 320, panel.y + 90,
                          panel.width - 350, max_lines=6)
        self.draw_text(f"Health: {state.health}/100", panel.x + 320,
                       panel.y + 260,
                       color="danger" if state.health < 30 else "status")
        for index, caption in enumerate(choices):
            self.draw_button(caption,
                             (panel.x + 320, panel.y + 308 + index * 64,
                              640, 48),
                             {"type": "encounter_choice", "value": index})
        self.draw_text("Choose how to survive. Exploration is blocked "
                       "during this encounter.",
                       panel.x + 26, panel.bottom - 42, font="small",
                       color="second_text")

    def draw_map(self, state):
        panel = self._overlay("Estate Map", (1120, 720))
        self.draw_image("estate_map.png",
                        (panel.x + 24, panel.y + 64, 720, 540), cover=False)
        visited = getattr(state, "visited_locations", set())
        for index, (scene_id, room) in enumerate(
                list(state.locations.items())):
            top = panel.y + 74 + index * 46
            left = panel.x + 770
            discovered = scene_id in visited
            if scene_id == state.current_location:
                caption = f"{room.name} (current)"
                self.draw_text(caption, left, top + 8, font="small",
                               color="status")
            elif discovered:
                # GameMap only permits fast travel to visited rooms.
                self.draw_button(getattr(room, "name", scene_id),
                                 (left, top, 278, 37),
                                 {"type": "move", "value": scene_id,
                                  "fast_travel": True})
            else:
                self.draw_text("??? (unexplored)", left, top + 8,
                               font="small", color="second_text")
        self.draw_button("Close (Esc)",
                         (panel.right - 167, panel.bottom - 64, 140, 40),
                         {"type": "close_overlay"})

    def draw_pause(self):
        panel = self._overlay("Paused")
        self.draw_text("Press Escape to resume.", panel.x + 26, panel.y + 94)
        self.draw_button("Resume",
                         (panel.x + 26, panel.bottom - 74, 160, 44),
                         {"type": "pause_game"})

    def draw_game_over(self, state):
        panel = self._overlay(state.ending_title or "Game Over", (900, 540))
        text_x = panel.x + 26
        if state.killer_visible:
            self.draw_image("the_watcher.png",
                            (text_x, panel.y + 80, 250, 350), cover=False)
            text_x += 280
        self.draw_wrapped(
            str(getattr(state, "ending", "")),
            text_x, panel.y + 94, panel.right - text_x - 26
            )
        self.draw_button(
            "Main Menu", (panel.x + 26, panel.bottom - 74, 174, 44),
            {"type": "main_menu"}
            )

    def draw(self, state=None):
        """Draw the proper screen."""
        if state is None:
            state = self._state
        if state is None or not getattr(state, "game_started", False):
            self.draw_menu()
        else:
            self.draw_game(state)

    def update_screen(self, state=None):
        """Convenience for a simple loop that wants drawing + screen flip."""
        self.draw(state)
        pygame.display.flip()
        self.sync_audio(state if state is not None else self._state)

    def handle_event(self, event):
        """Return an action dict, or None if the event was not handled.

        The controller decides what to do with start_game, move, interact,
        go_back, pause_game, select_character, and main_menu.  This method
        never changes GameState itself.
        """
        if event.type == pygame.KEYDOWN:
            if self._state and self._state.game_over:
                return None
            if (
                self._state
                and self._state.paused
                and event.key != pygame.K_ESCAPE
            ):
                return None
            if event.key == pygame.K_ESCAPE:
                if self._state and self._state.navigation_open:
                    return {"type": "close_paths"}
                if self.show_inventory or self.show_map or self.show_clues:
                    self.show_inventory = False
                    self.show_map = False
                    self.show_clues = False
                    return {"type": "ui_changed"}
                if self._state and getattr(self._state, "game_started", False):
                    return {"type": "pause_game"}
            if self._state and self._state.encounter is not None:
                return None
            if (
                event.key == pygame.K_SPACE
                and self._state
                and self._state.game_started
            ):
                return {"type": "open_paths"}
            if (
                event.key == pygame.K_c
                and self._state
                and self._state.game_started
            ):
                self.show_clues = not self.show_clues
                self.show_inventory = self.show_map = False
                return {"type": "ui_changed"}
            if (
                event.key == pygame.K_i
                and self._state
                and self._state.game_started
            ):
                self.show_inventory = not self.show_inventory
                self.show_map = self.show_clues = False
                return {"type": "ui_changed"}
            if (
                event.key == pygame.K_m
                and self._state
                and self._state.game_started
            ):
                self.show_map = not self.show_map
                self.show_inventory = self.show_clues = False
                return {"type": "ui_changed"}

        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return None

        for rect, action in reversed(self.buttons):
            if not rect.collidepoint(event.pos):
                continue
            kind = action["type"]
            if kind == "select_clue":
                self.selected_clue = action["value"]
                return {"type": "ui_changed"}
            if kind == "toggle_clues":
                self.show_clues = not self.show_clues
                self.show_inventory = self.show_map = False
                return {"type": "ui_changed"}
            if kind == "toggle_inventory":
                self.show_inventory = not self.show_inventory
                self.show_map = self.show_clues = False
                return {"type": "ui_changed"}
            if kind == "toggle_map":
                self.show_map = not self.show_map
                self.show_inventory = self.show_clues = False
                return {"type": "ui_changed"}
            if kind == "close_overlay":
                self.show_map = self.show_inventory = False
                return {"type": "ui_changed"}
            if kind == "toggle_theme":
                self.theme = "red" if self.theme == "og" else "og"
                return {"type": "ui_changed"}
            if kind == "main_menu":
                self.show_map = self.show_inventory = False
            if kind == "move":
                self.show_map = self.show_inventory = False
            return action.copy()
        return None


def run_gui(create_game, characters, check_ending):
    gui = GUI("og")
    game = None
    screen = "menu"
    running = True
    try:
        while running:
            dt = gui.clock.tick(60) / 1000
            if screen == "menu":
                gui.draw_menu()
            elif screen == "characters":
                gui.draw_character_select(characters)
            else:
                game.update(dt)
                gui.draw_game(game)
            pygame.display.flip()
            gui.sync_audio(game)

            events = pygame.event.get()
            if any(event.type == pygame.QUIT for event in events):
                running = False
                continue
            for event in events:
                action = gui.handle_event(event)
                if action is None:
                    continue
                kind = action["type"]
                if kind == "ui_changed":
                    break
                if screen == "menu" and kind == "start_game":
                    screen = "characters"
                elif screen == "characters" and kind == "select_character":
                    game = create_game(characters[action["value"]])
                    gui.update_game_state(game)
                    screen = "game"
                elif screen == "game":
                    if kind == "main_menu":
                        game = None
                        gui.update_game_state(None)
                        gui.show_inventory = False
                        gui.show_map = False
                        gui.show_clues = False
                        screen = "menu"
                    elif kind == "pause_game":
                        game.pause_game()
                    elif kind == "encounter_choice":
                        game.encounter_choice(action["value"])
                        gui.play_interaction_sound()
                    elif game.can_act():
                        if kind == "move":
                            game.change_location(
                                action["value"],
                                fast_travel=action.get("fast_travel", False)
                            )
                        elif kind == "go_back":
                            game.go_back()
                        elif kind == "interact":
                            if perform_gui_interaction(game, action["value"]):
                                gui.play_interaction_sound()
                        elif kind == "use_item":
                            previous_room = game.current_location
                            game.use_item(action["value"])
                            if game.current_location != previous_room:
                                gui.show_inventory = False
                            gui.play_interaction_sound()
                        elif kind == "open_paths":
                            game.perform_action("paths")
                        elif kind == "close_paths":
                            game.perform_action("close_paths")
                # Redraw before accepting another click against old buttons.
                break
    finally:
        pygame.quit()


def perform_gui_interaction(game, interaction_id):
    """Delegate each choice to the gameplay rules exactly once."""
    return game.process_interaction(interaction_id)
