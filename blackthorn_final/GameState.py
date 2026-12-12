
"""Game State class for the Hollows at Blackthorn horror game.
The reference's story outcomes, skill checks and encounter timing live here.
Pygame rendering and audio remain in GUI.py; this module needs no display.
"""

from dataclasses import dataclass
from Items import Inventory, ITEMS, Item
from Interactions import Interaction
from Clues import CLUES


def resolve_item(value):
    if isinstance(value, Item):
        return value
    name = getattr(value, 'name', value)
    key = str(getattr(value, 'item_id', name)).casefold()
    for item_id, registered in ITEMS.items():
        if key in (item_id.casefold(), registered.name.casefold()):
            return registered
    return None


_ALTERNATIVE_REQUIREMENTS = {
    'stairs': [{}],
    'panel': [{'requirements': {'technical': 2}},
              {'required_items': ['small_screwdriver']}],
    'bookcase': [{'required_clues': ['hidden_passage_hint']},
                 {'requirements': {'perception': 3}}],
    'generator': [{'required_clues': ['generator_override']},
                  {'requirements': {'technical': 3}}],
    'steeldoor': [{'required_flags': ['generator_disabled']},
                  {'required_flags': ['panel_open']},
                  {'required_items': ['brass_key']},
                  {'required_items': ['maintenance_log']}],
    'service_gate': [{'required_items': ['bolt_cutters']},
                     {'requirements': {'strength': 3}}],
    'greenhouse_glass': [{'required_items': ['garden_shears']},
                         {'required_items': ['bolt_cutters']},
                         {'requirements': {'strength': 3}}],
}

# Feedback colors are theme keys understood by the GUI.
CYAN, GOLD, GREEN, RED, MUTED = (
    'accent', 'highlights', 'status', 'danger', 'second_text')
TRAVEL_ACTIONS = frozenset(
    ('gate', 'dining', 'stairs', 'steeldoor', 'continue', 'paths', 'back'))
ENDING_ACTIONS = frozenset(('service_gate', 'confront', 'greenhouse_glass',
                            'chapel_altar', 'crypt_seal'))

SCENES = {
    'road': {
        'title': 'The Stranded Car',
        'number': 1,
        'limit': 3,
        'description': [
            'Rain lashes the windshield. The engine has died,',
            'and your phone has no signal. An iron gate hangs',
            'open beside a stone pillar marked BLACKTHORN.',
            ' ',
            'Muddy footprints lead through the gate. Behind',
            'the car, a branch cracks in the darkness.'],
        'hotspots': [
            {'label': 'Car',
             'rect': (20, 230, 280, 240),
             'hint': 'The old sedan may still hide something useful.',
             'action': 'glovebox'},
            {'label': 'Footprints',
             'rect': (330, 355, 175, 190),
             'hint': 'Bootprints lead from the road toward the estate.',
             'action': 'footprints'},
            {'label': 'Gate',
             'rect': (390, 138, 230, 220),
             'hint': 'The Blackthorn gate stands open toward the mansion.',
             'action': 'gate'},
            {'label': 'Tree line',
             'rect': (0, 60, 250, 170),
             'hint': 'The woods behind the car are very still.',
             'action': 'listen'}]},
    'hall': {
        'title': 'The Entrance Hall',
        'number': 2,
        'limit': 2,
        'description': [
            'The front door swings inward before you touch it.',
            'Cold ash and wet plaster fill the air.',
            'A crooked chandelier taps softly overhead.',
            ' ',
            'Muddy footprints stop near the staircase. A family',
            'portrait has been slashed. A folded note rests on',
            'the table beneath it.'],
        'hotspots': [
            {'label': 'Double doors',
             'rect': (0, 120, 240, 260),
             'hint': 'The double doors to the left lead '
                     'deeper into the house.',
             'action': 'dining'},
            {'label': 'Staircase',
             'rect': (460, 115, 230, 380),
             'hint': 'The staircase looks old, broad, and '
                     'treacherously loud.',
             'action': 'stairs'},
            {'label': 'Portrait',
             'rect': (670, 30, 105, 268),
             'hint': 'Someone slashed every face in the family portrait.',
             'action': 'portrait'},
            {'label': 'Note',
             'rect': (645, 360, 130, 155),
             'hint': 'A folded note lies on the narrow table '
                     'below the portrait.',
             'action': 'read_note'}]},
    'dining': {
        'title': 'The Dining Room',
        'number': 3,
        'limit': 2,
        'description': [
            'Dusty plates line a table long enough to vanish',
            'into shadow. One chair is pulled back neatly.',
            'The pantry door stands slightly ajar.',
            ' ',
            'A swollen window rattles in the rain. A message',
            'has been scratched into the tabletop.'],
        'hotspots': [
            {'label': 'Pantry',
             'rect': (215, 95, 140, 200),
             'hint': 'A warm crack of light spills from the pantry beyond.',
             'action': 'pantry'},
            {'label': 'Window',
             'rect': (580, 70, 185, 260),
             'hint': 'Moonlight pours through the rain-streaked window.',
             'action': 'window'},
            {'label': 'Scratched message',
             'rect': (300, 320, 290, 150),
             'hint': 'Fresh scratches mark the polished tabletop.',
             'action': 'message'},
            {'label': 'Sideboard',
             'rect': (0, 130, 265, 230),
             'hint': 'A carved sideboard sits beneath an old portrait.',
             'action': 'sideboard'}]},
    'study': {
        'title': 'The Study',
        'number': 4,
        'limit': 2,
        'description': [
            'The study smells of mildew and hot copper.',
            'A desk lamp burns over an open ledger.',
            'A fuse panel hangs open on the wall.',
            ' ',
            'The floor near the bookcase is oddly clean, as if',
            'the shelf has been moved recently.'],
        'hotspots': [
            {'label': 'Bookcase',
             'rect': (0, 0, 300, 520),
             'hint': 'The heavy shelves are dense with books and dust.',
             'action': 'bookcase'},
            {'label': 'Desk ledger',
             'rect': (415, 300, 230, 105),
             'hint': 'The open maintenance ledger is lit by a warm lamp.',
             'action': 'ledger'},
            {'label': 'Desk drawer',
             'rect': (515, 385, 235, 155),
             'hint': 'A lower desk drawer is jammed partway open.',
             'action': 'drawer'},
            {'label': 'Fuse panel',
             'rect': (640, 100, 135, 190),
             'hint': 'The exposed panel hums faintly behind loose wires.',
             'action': 'panel'}]},
    'basement': {
        'title': 'The Basement',
        'number': 5,
        'limit': 2,
        'description': [
            'The cellar is wet and cold. Pipes tick behind the',
            'walls. A steel door stands on the left with a keypad.',
            'A generator judders on the right.',
            ' ',
            'Tallies gouged into the brick suggest other people',
            'counted time here before you arrived.'],
        'hotspots': [
            {'label': 'Steel door',
             'rect': (45, 135, 195, 245),
             'hint': 'The steel door is rusted shut behind a keypad lock.',
             'action': 'steeldoor'},
            {'label': 'Tally marks',
             'rect': (330, 170, 175, 200),
             'hint': 'Dozens of tally marks are scratched into the bricks.',
             'action': 'tallies'},
            {'label': 'Generator',
             'rect': (560, 235, 215, 260),
             'hint': 'The generator coughs, rattles, and spits sparks.',
             'action': 'generator'}]},
    'yard': {
        'title': 'The Rear Yard',
        'number': 6,
        'limit': 2,
        'description': [
            'Cold rain strikes a walled rear yard behind the',
            'estate. A chained service gate faces the tree line.',
            'A small shed leans against the wall.',
            ' ',
            'Footprints crisscross the mud. Some lead to the',
            'gate. Others circle back toward the house.'],
        'hotspots': [
            {'label': 'Shed',
             'rect': (0, 110, 240, 270),
             'hint': 'The shed window glows faintly in the rain.',
             'action': 'shed'},
            {'label': 'Footprints',
             'rect': (220, 330, 245, 150),
             'hint': 'Fresh and older tracks overlap in the muddy yard.',
             'action': 'yard_tracks'},
            {'label': 'Service gate',
             'rect': (600, 110, 175, 305),
             'hint': 'The iron service gate is chained shut.',
             'action': 'service_gate'}]},
    'upperlanding': {
        'title': 'The Upper Landing',
        'number': 7,
        'limit': 3,
        'description': [
            'The upper landing groans softly over the foyer below.',
            'Moonlight cuts through stained glass across the warped '
            'floorboards.',
            'A teddy-painted nursery door waits to the right.',
            'Every loose board threatens to carry your steps through the '
            'whole house.'],
        'hotspots': [
            {'label': 'Loose floorboard',
             'rect': (500, 385, 240, 125),
             'hint': 'A broken section of floorboard flexes dangerously '
                     'near the runner.',
             'action': 'landing_floor'},
            {'label': 'Banister',
             'rect': (160, 170, 315, 315),
             'hint': 'The railing overlooks the entrance hall below.',
             'action': 'landing_rail'},
            {'label': 'Linen cabinet',
             'rect': (555, 220, 155, 185),
             'hint': 'A cobwebbed cabinet sits beneath the family portrait.',
             'action': 'landing_cabinet'},
            {'label': 'Nursery door',
             'rect': (642, 95, 132, 338),
             'hint': "A worn child's door marked with a teddy bear "
                     'leads into the nursery.',
             'action': 'landing_door'}]},
    'nursery': {
        'title': 'The Locked Nursery',
        'number': 8,
        'limit': 3,
        'description': [
            'Moonlight settles over a nursery left exactly as '
            'someone abandoned it.',
            'The lace canopy over the crib stirs though no breeze '
            'reaches the room.',
            "A child's diary rests on the writing desk.",
            'An open music box glitters on the lace table by the window.'],
        'hotspots': [
            {'label': 'Canopy cradle',
             'rect': (282, 140, 250, 255),
             'hint': 'An ornate crib rests beneath a decayed lace canopy.',
             'action': 'nursery_cradle'},
            {'label': "Child's diary",
             'rect': (0, 298, 240, 182),
             'hint': 'A faded diary lies closed on the writing desk.',
             'action': 'nursery_diary'},
            {'label': 'Music box',
             'rect': (610, 295, 150, 170),
             'hint': 'An open gilded music box waits on the lace table.',
             'action': 'nursery_music'},
            {'label': 'Moonlit window',
             'rect': (480, 55, 225, 270),
             'hint': 'The window overlooks the roof and inner garden.',
             'action': 'nursery_window'}]},
    'greenhouse': {
        'title': 'The Glass Conservatory',
        'number': 9,
        'limit': 3,
        'description': [
            'The conservatory glass sweats with rain and '
            'moonlit condensation.',
            'Roots have burst through the paving stones around the central '
            'bed.',
            'A workbench glows by lantern light beneath the mansion windows.',
            'On the right, the heating pipes rattle around a shattered exit.'],
        'hotspots': [
            {'label': 'Workbench',
             'rect': (0, 286, 308, 250),
             'hint': 'Rusted tools lie across the lantern-lit workbench.',
             'action': 'greenhouse_tools'},
            {'label': 'Heating pipes',
             'rect': (605, 100, 160, 355),
             'hint': 'The greenhouse heating pipes strain and hiss '
                     'beside the boiler.',
             'action': 'greenhouse_heat'},
            {'label': 'Broken glass',
             'rect': (480, 105, 170, 255),
             'hint': 'Broken glazing and the torn roof suggest a '
                     'desperate escape route.',
             'action': 'greenhouse_glass'},
            {'label': 'Strange roots',
             'rect': (260, 132, 250, 345),
             'hint': 'The roots have wrapped themselves around '
                     'a carved stone base.',
             'action': 'greenhouse_roots'}]},
    'chapel': {
        'title': 'The Ruined Chapel',
        'number': 10,
        'limit': 4,
        'description': [
            'The estate chapel opens in cold moonlight '
            'and guttering candlefire.',
            'Broken stained glass frames the manor beyond the altar.',
            'A bell rope hangs beside the right archway.',
            'An old prayer book waits on a carved lectern.'],
        'hotspots': [
            {'label': 'Stone altar',
             'rect': (290, 248, 250, 220),
             'hint': 'An old altar bears a circular silver indentation.',
             'action': 'chapel_altar'},
            {'label': 'Candles',
             'rect': (15, 248, 185, 188),
             'hint': 'A bank of guttering candles burns on the side table.',
             'action': 'chapel_candle'},
            {'label': 'Bell rope',
             'rect': (622, 58, 118, 230),
             'hint': 'A torn bell rope hangs beside the archway.',
             'action': 'chapel_bell'},
            {'label': 'Prayer book',
             'rect': (574, 255, 180, 162),
             'hint': 'A weathered prayer book rests open on the lectern.',
             'action': 'chapel_prayer'}]},
    'crypt': {
        'title': 'The Family Crypt',
        'number': 11,
        'limit': 3,
        'description': [
            'A stone effigy sleeps atop the family sarcophagus.',
            'A ritual table lies in the candlelit dark to one side.',
            'Names of the dead cover the wall beside the gate.',
            'An ancient seal mechanism is set into the far stonework.'],
        'hotspots': [
            {'label': 'Stone coffin',
             'rect': (350, 210, 300, 250),
             'hint': 'A heavy lid bears the family coat of arms.',
             'action': 'crypt_coffin'},
            {'label': 'Ritual manuscript',
             'rect': (10, 360, 220, 155),
             'hint': 'A loose ritual page lies open on the wooden table.',
             'action': 'crypt_page'},
            {'label': 'Name wall',
             'rect': (28, 82, 200, 315),
             'hint': 'Rows of names and memorial plaques line the damp wall.',
             'action': 'crypt_names'},
            {'label': 'Stone seal',
             'rect': (622, 122, 140, 260),
             'hint': 'The circular stone seal can be opened '
                     'or closed at a price.',
             'action': 'crypt_seal'}]}}

ROUTES = {
    'road': [('hall', 'Enter the estate')],
    'hall': [('dining', 'Through the dining doors'),
             ('landing_quiet', 'Creep upstairs quietly'),
             ('landing_loud', 'Run up the creaking stairs'),
             ('chapel', 'Investigate the east wing')],
    'dining': [('hall', 'Return to entrance hall'),
               ('study', 'Enter the private study'),
               ('greenhouse', 'Follow pantry to conservatory')],
    'upperlanding': [('hall', 'Descend the staircase'),
                     ('nursery', 'Open the nursery door'),
                     ('study', 'Cross to the study')],
    'nursery': [('upperlanding', 'Back to the upper landing'),
                ('chapel', 'Take the narrow chapel stairs')],
    'study': [('dining', 'Back to the dining room'),
              ('upperlanding', 'Step onto the landing'),
              ('basement', 'Down the service stairs'),
              ('chapel_secret', 'Use the hidden passage')],
    'basement': [('study', 'Climb to the study'),
                 ('crypt', 'Through the stone arch'),
                 ('yard', 'Unlock the rear service door')],
    'crypt': [('basement', 'Back to the basement'),
              ('chapel', 'Up the burial stairs')],
    'chapel': [('hall', 'Return to the entrance hall'),
               ('crypt', 'Descend into the crypt'),
               ('nursery', 'Take the narrow stairs upstairs')],
    'greenhouse': [('dining', 'Return by the pantry'),
                   ('yard', 'Step into the rear yard')],
    'yard': [('basement', 'Return through the cellar'),
             ('greenhouse', 'Enter the conservatory')]}

ENCOUNTERS = {
    'road': (
        'Movement in the Pines',
        'A pale figure condenses out of the rain beside the pines. '
        'The Watcher was never entirely human.',
        ['Hide behind the car', 'Dash toward the gate',
         'Shine your flashlight']),
    'hall': (
        'A Shape on the Landing',
        'A spectral killer forms on the upper landing, coat drifting '
        'like smoke as a blade taps the banister.',
        ['Stay perfectly still', 'Charge across the hall',
         'Duck behind the banister']),
    'dining': (
        'The Chair Moves',
        'The chair at the far end drags backward. A ghostly figure '
        'gathers behind it, knife lowered.',
        ['Hide under the table', 'Block him with a chair',
         'Fight with your knife']),
    'study': (
        'He Found the Study',
        "Cold mist leaks under the study door. The Watcher's "
        'skull-like face forms in the gap beside the bookcase.',
        ['Jam the door', 'Dash past the desk', 'Blind him with flashlight']),
    'basement': (
        'The Watcher in the Dark',
        'The generator flickers and a hooded apparition coalesces '
        'in the aisle, blade scraping concrete.',
        ['Hide behind the pipes', 'Kill the lights', 'Push straight through']),
    'yard': (
        'One Last Pursuit',
        'A tall ghostly figure rises beside the iron gate, phasing '
        'through sheets of rain to cut you off.',
        ['Sprint for the wall', 'Fight with your knife', 'Stand your ground']),
    'upperlanding': (
        'Something Climbs the Stairs',
        'Each creak is answered from below. Pale hands appear '
        'between the banister posts, followed by the Watcher.',
        ['Hide behind the rail', 'Dash toward the nursery',
         'Flash the hallway light']),
    'nursery': (
        'The Music Box Stops',
        'The melody falters. A ghostly hood slowly forms beside the '
        'cradle, its eyes empty and fixed on you.',
        ['Duck beneath the crib', 'Throw the music box',
         'Hold the silver locket']),
    'greenhouse': (
        'Footsteps in Glass',
        'Condensation blooms across the greenhouse panes as the '
        'Watcher phases through the glass wall.',
        ['Hide among the vines', 'Shatter a glass pane',
         'Turn out the lamp']),
    'chapel': (
        'The Bell Answers',
        'After the bell echoes, the Watcher appears beneath the '
        'ruined cross. Its mist avoids the candle flame.',
        ['Step behind the altar', 'Hold up the candle',
         'Run for the crypt']),
    'crypt': (
        'The Stone Seal Breaks',
        'A cold voice speaks from the coffin. The Watcher rises in '
        'the doorway before the seal is restored.',
        ['Hide between coffins', 'Read the ritual page',
         'Force the stone seal shut'])}


@dataclass(frozen=True)
class GameItem:
    name: str
    description: str = ''


class GameState:
    """Own gameplay while keeping the existing Character, GameMap and
    Inventory API."""

    def __init__(self, character, map, items, locations):
        self.character = character
        self.gamemap = map
        self.items = items if items is not None else Inventory()
        self.locations = {self.normalize_scene_id(key): room
                          for key, room in locations.items()}
        for key, room in self.locations.items():
            room.scene_id = key
        if self.gamemap is not None:
            self.gamemap.locations = self.locations
            self.gamemap.current_location = self.normalize_scene_id(
                self.gamemap.current_location)
        self.game_started = False
        self.game_over = False
        self.paused = False
        self.ending = None
        self.ending_title = ''
        self.message = ''
        self.flags = set()
        self.clues = set()
        self.actions_by_location = {}
        self.action_history = []
        self.story_progress = 0
        self._current_location = 'road'
        self._visited_locations = set()
        self._history = []
        self.health = 100
        self.noise = 0
        self.threat = 0
        self.encounter = None
        self.encounter_pending = None
        self.encounter_delay = 0.0
        self.encounter_warning = None
        self.encounter_warned = False
        self.encountered = set()
        self.killer_visible = False
        self.pursuit_active = False
        self.used_actions = set()
        self.room_remaining = {}
        self.room_actions = {}
        self.actions_in_scene = 0
        self.decisions = 0
        self.navigation_open = False
        self.map_open = False
        self.popup = None
        self.last_action = None
        self.inventory_message = 'Select an item to inspect or use it.'
        self._configure_world()

    @staticmethod
    def normalize_scene_id(scene_id):
        if (scene_id == 'landing'
                or scene_id in ('landing_quiet', 'landing_loud')):
            return 'upperlanding'
        return 'chapel' if scene_id == 'chapel_secret' else scene_id

    def _configure_world(self):
        # Locations owns the notebook's Interaction objects and decision
        # limits. Retain the playable branch graph and optional scene
        # artwork rectangles.
        for scene_id, room in self.locations.items():
            definition = SCENES.get(scene_id, {})
            rectangles = {spot['action']: spot['rect']
                          for spot in definition.get('hotspots', [])}
            for interaction in room.get_interaction_spots():
                if getattr(interaction, 'rect', None) is None:
                    interaction.rect = rectangles.get(
                        self.normalize_action_id(interaction.interaction_id))
            room.connected_locations = list(dict.fromkeys(
                self.normalize_scene_id(route)
                for route, _ in ROUTES.get(scene_id, ())
            ))
        if self.gamemap is not None:
            self.gamemap.connections = {
                scene: list(room.connected_locations)
                for scene, room in self.locations.items()
            }

    @staticmethod
    def normalize_action_id(action):
        return 'footprints' if action == 'tracks' else action

    def get_interaction(self, interaction_id):
        interaction_id = self.normalize_action_id(interaction_id)
        room = self.current_location_obj
        return next(
            (interaction for interaction in room.get_interaction_spots()
             if self.normalize_action_id(interaction.interaction_id)
             == interaction_id),
            None) if room else None

    @property
    def current_location(self):
        return (self.gamemap.current_location if self.gamemap is not None
                else self._current_location)

    @property
    def scene(self):
        return self.current_location

    @scene.setter
    def scene(self, value):
        if self.gamemap is not None:
            self.gamemap.current_location = value
        else:
            self._current_location = value
        room = self.locations.get(value)
        if room is not None:
            room.visited = True

    @property
    def current_location_obj(self):
        return self.locations.get(self.current_location)

    @property
    def visited_locations(self):
        return (self.gamemap.visited_locations if self.gamemap is not None
                else self._visited_locations)

    @property
    def visited(self):
        return self.visited_locations

    @property
    def back_stack(self):
        return (self.gamemap.history if self.gamemap is not None
                else self._history)

    @property
    def inventory(self):
        # The original rules use item names; the rest of the project uses
        # item objects.
        return [str(getattr(item, 'name', item))
                for item in self.get_inventory()]

    def start_game(self, character, starting_location='road'):
        if character is not None:
            self.character = character
        starting_location = self.normalize_scene_id(starting_location)
        if self.character is None:
            raise ValueError(
                'Choosing a character is required to start a game.')
        if (starting_location not in self.locations
                or starting_location not in SCENES):
            raise ValueError(
                f'Unknown starting location: {starting_location!r}')
        self.game_started = True
        self.game_over = self.paused = False
        self.ending = None
        self.ending_title = ''
        self.flags.clear()
        self.clues.clear()
        self.actions_by_location.clear()
        self.action_history.clear()
        self.used_actions.clear()
        self.encountered.clear()
        self.room_remaining.clear()
        self.room_actions.clear()
        self.story_progress = 0
        self.health = 100
        self.noise = self.threat = self.actions_in_scene = 0
        self.encounter = self.encounter_pending = self.encounter_warning = None
        self.encounter_delay = 0.0
        self.encounter_warned = self.killer_visible = False
        self.pursuit_active = False
        self.navigation_open = self.map_open = False
        self.last_action = None
        self._recorded_interaction = None
        collection = getattr(self.items, 'items', self.items)
        collection.clear()
        self.back_stack.clear()
        self.visited.clear()
        for room in self.locations.values():
            room.visited = False
        self.scene = starting_location
        self.visited.add(starting_location)
        self.decisions = self.locations[starting_location].decision_limit
        self.room_remaining[starting_location] = self.decisions
        self.set_feedback(
            'The Blackthorn Gate',
            'Search the car before entering the house; the woods are still.',
            GOLD)
        return True

    def current_character(self):
        # Accommodate the existing lowercase traits and Marcus's
        # 'strengths' key.
        raw = getattr(self.character, 'traits', {})
        normalized = {str(key).lower(): value for key, value in raw.items()}
        return {'traits': {
            'Strength': normalized.get('strength',
                                       normalized.get('strengths', 1)),
            'Perception': normalized.get('perception', 1),
            'Stealth': normalized.get('stealth', 1),
            'Technical': normalized.get('technical', 1),
        }}

    def can_act(self):
        return (self.game_started and not self.game_over
                and not self.paused and self.encounter is None)

    def get_available_paths(self):
        return [route for route, _ in ROUTES.get(self.scene, ())
                if self.normalize_scene_id(route) in self.locations]

    def get_path_label(self, route):
        return next(
            (label for key, label in ROUTES.get(self.scene, ())
             if key == route),
            self.locations[self.normalize_scene_id(route)].name
            if self.normalize_scene_id(route) in self.locations
            else str(route))

    def change_location(self, destination, fast_travel=False):
        if not self.can_act():
            return False
        if destination == 'landing':
            destination = 'upperlanding'
        previous = self.scene
        if fast_travel:
            destination = self.normalize_scene_id(destination)
            if destination not in self.visited or destination == self.scene:
                self.set_message(
                    'Only previously visited rooms are available on the map.')
                return False
            self.enter_scene(destination)
        else:
            if destination not in self.get_available_paths():
                self.set_message(
                    'There is no path to that location from here.')
                return False
            self.use_route(destination)
        return self.scene != previous

    def go_back(self):
        if not self.can_act():
            return False
        if not self.back_stack:
            self.set_feedback(
                'No Previous Room',
                'This is the first location. Use PATHS to explore.', MUTED)
            return False
        destination = self.back_stack.pop()
        self.enter_scene(
            destination, backtracking=True,
            feedback='You retrace your route, watching for familiar hazards.')
        return True

    def add_flag(self, flag):
        self.flags.add(flag)

    def has_flag(self, flag):
        return flag in self.flags

    def add_clue(self, clue):
        if clue in self.clues:
            return False
        self.clues.add(clue)
        return True

    def get_clue_journal(self):
        return [dict(id=clue_id, **CLUES.get(clue_id, {
            'name': clue_id.replace('_', ' ').title(),
            'description': 'No further information has been recorded.',
            'hint': ''
        })) for clue_id in sorted(self.clues)]

    def get_clue_details(self, clue_id):
        return next((entry for entry in self.get_clue_journal()
                     if entry['id'] == clue_id), None)

    def has_clue(self, clue):
        return clue in self.clues

    def set_message(self, message):
        self.message = str(message)

    def set_feedback(self, title, text, color=CYAN):
        self.message = text
        self.popup = {'title': title, 'text': text, 'color': color}

    def get_remaining_decisions(self, scene_id=None):
        scene_id = (self.scene if scene_id is None
                    else self.normalize_scene_id(scene_id))
        if scene_id == self.scene:
            return self.decisions
        room = self.locations.get(scene_id)
        return self.room_remaining.get(
            scene_id, getattr(room, 'decision_limit', None))

    def get_interactions(self):
        room = self.current_location_obj
        return list(room.get_interaction_spots()) if room else []

    @staticmethod
    def _rewards(value):
        return (value if isinstance(value, (list, tuple))
                else ([] if value is None else [value]))

    def _requirements_met(self, group):
        traits = {
            key.lower(): value
            for key, value in self.current_character()['traits'].items()}
        return (all(traits.get(key.lower(), 0) >= value
                    for key, value in group.get('requirements', {}).items())
                and all(self.has_item(item)
                        for item in group.get('required_items', []))
                and all(self.has_clue(clue)
                        for clue in group.get('required_clues', []))
                and all(self.has_flag(flag)
                        for flag in group.get('required_flags', [])))

    def can_perform_interaction(self, interaction):
        base = {name: getattr(interaction, name) for name in
                ('requirements', 'required_items', 'required_clues',
                 'required_flags')}
        alternatives = _ALTERNATIVE_REQUIREMENTS.get(
            self.normalize_action_id(interaction.interaction_id))
        if alternatives is not None:
            return any(self._requirements_met(group) for group in alternatives)
        alternatives = getattr(interaction, 'any_of', [])
        return self._requirements_met(base) and (
            not alternatives
            or any(self._requirements_met(group) for group in alternatives))

    def process_interaction(self, interaction):
        """Validate, spend and execute once, then award notebook metadata
        rewards."""
        acknowledgement = getattr(self, '_recorded_interaction', None)
        if (isinstance(interaction, Interaction)
                and acknowledgement == (id(interaction), self.scene)):
            self._recorded_interaction = None
            return True
        self._recorded_interaction = None
        if not self.can_act():
            return False
        interaction_id = (
            interaction.interaction_id
            if isinstance(interaction, Interaction) else interaction)
        interaction = self.get_interaction(interaction_id)
        if interaction is None:
            self.set_message('Unknown interaction in this room.')
            return False
        action = self.normalize_action_id(interaction.interaction_id)
        if self.decision_already_made(action):
            self.show_decision_already_made(action)
            return False
        requirements_met = self.can_perform_interaction(interaction)
        if action in ENDING_ACTIONS and not requirements_met:
            self.set_feedback(
                'Requirements Not Met', interaction.failure_message or
                'You need more skills, items or evidence for this '
                'interaction.', GOLD)
            return False
        rewards = self._rewards(interaction.item_reward)
        if any(resolve_item(reward) is None for reward in rewards):
            self.set_message('This interaction refers to an unknown item.')
            return False
        old_clues = set(self.clues)
        self.set_feedback(interaction.label, interaction.description)
        if not self._execute_action(action):
            return False
        if self.health <= 0 and not self.game_over:
            self.end_game(self.message, fatal=True)
        if not requirements_met:
            self.check_decisions_exhausted()
            return True
        # Known story actions may already have granted their rewards. Both
        # registries reject duplicates, so one action can never pay out twice.
        for reward in rewards:
            self.add_item(reward)
        for clue in self._rewards(interaction.clue_reward):
            self.add_clue(clue)
        for flag in self._rewards(interaction.flag_reward):
            self.add_flag(flag)
        new_clues = sorted(self.clues - old_clues)
        if new_clues and not self.game_over:
            names = [CLUES.get(clue, {}).get('name', clue)
                     for clue in new_clues]
            self.message += '\nNew clues: ' + ', '.join(names)
            if self.popup is not None:
                self.popup['text'] = self.message
        self.check_decisions_exhausted()
        return True

    def perform_action(self, action):
        if not self.can_act() or not isinstance(action, str):
            return False
        self._recorded_interaction = None
        action = self.normalize_action_id(action)
        interaction = self.get_interaction(action)
        return (self.process_interaction(interaction)
                if interaction is not None else self._execute_action(action))

    def _execute_action(self, action):
        if not self.can_act() or not isinstance(action, str):
            return False
        known = {key for _, key in self.action_cards_for_scene()}
        controls = {'continue', 'paths', 'map', 'back', 'close_paths',
                    'close_map'}
        if action not in known | controls and not action.startswith('route:'):
            self.set_message('Unknown interaction.')
            return False
        old_scene = self.scene
        old_remaining = self.decisions
        self._perform_action(action)
        spent = old_remaining - self.room_remaining.get(
            old_scene, old_remaining)
        if spent > 0:
            self.used_actions.add((old_scene, action))
            self.actions_by_location.setdefault(old_scene, []).append(action)
            self.action_history.append((old_scene, action))
            self.story_progress += spent
        return (self.game_over or spent > 0 or self.scene != old_scene
                or action in controls
                or (action == 'stairs' and self.navigation_open))

    def record_interaction(self, interaction_id, *, message=None,
                           repeatable=False):
        """Support the original MAIN's record-then-process pair exactly
        once."""
        interaction = self.get_interaction(interaction_id)
        success = self.perform_action(interaction_id)
        if success and interaction is not None:
            self._recorded_interaction = (id(interaction), self.scene)
        return success

    def act(self, action):
        return self.perform_action(action)

    def get_inventory(self):
        return list(getattr(self.items, 'items', self.items))

    @staticmethod
    def _matches_item(item, wanted):
        left, right = resolve_item(item), resolve_item(wanted)
        if left is not None and right is not None:
            return left.item_id == right.item_id
        return (str(getattr(item, 'name', item)).casefold()
                == str(getattr(wanted, 'name', wanted)).casefold())

    def has_item(self, wanted):
        return any(self._matches_item(item, wanted)
                   for item in self.get_inventory())

    def add_item(self, item):
        item = resolve_item(item)
        if item is None or self.has_item(item):
            return False
        if hasattr(self.items, 'add_item'):
            return self.items.add_item(item)
        if hasattr(self.items, 'add_items'):
            result = self.items.add_items(item)
            return result is not False
        self.items.append(item)
        return True

    def remove_item(self, wanted):
        found = next((item for item in self.get_inventory()
                      if self._matches_item(item, wanted)), None)
        if found is None:
            return False
        if hasattr(self.items, 'remove_item'):
            self.items.remove_item(found)
        else:
            self.items.remove(found)
        return True

    def pause_game(self):
        if self.game_started and not self.game_over:
            self.paused = not self.paused
        return self.paused

    def end_game(self, ending, fatal=False, title=None):
        if not self.game_started:
            return False
        self.game_over = True
        self.paused = False
        self.ending = self.message = ending
        self.ending_title = title or (
            'GAME OVER' if fatal else 'ESCAPED BLACKTHORN')
        self.popup = None
        self.navigation_open = self.map_open = False
        self.encounter = self.encounter_pending = self.encounter_warning = None
        self.encounter_delay = 0.0
        self.killer_visible = False
        if fatal:
            self.health = 0
        return True

    def get_encounter(self):
        return ENCOUNTERS.get(self.encounter)

    def check_decisions_exhausted(self):
        if not self.can_act():
            return False
        for scene, room in self.locations.items():
            for interaction in room.get_interaction_spots():
                action = self.normalize_action_id(interaction.interaction_id)
                if action in TRAVEL_ACTIONS:
                    continue
                if (action not in ENDING_ACTIONS
                        and self.get_remaining_decisions(scene) <= 0):
                    continue
                if (not interaction.repeatable
                        and (scene, action) in self.used_actions):
                    continue
                if (action not in ENDING_ACTIONS
                        or self.can_perform_interaction(interaction)):
                    return False
        self.end_game(
            'You have exhausted every opportunity. No escape or ritual '
            'remains. The Watcher appears before you, raises its blade, '
            'and strikes. Blackthorn claims another victim.',
            fatal=True, title='ENDING: CLAIMED BY THE WATCHER')
        self.killer_visible = True
        return True

    def update(self, dt):
        if dt < 0:
            raise ValueError('dt must not be negative')
        if not self.game_started or self.game_over or self.paused:
            return
        if self.check_decisions_exhausted():
            return
        if self.encounter_pending is not None:
            self.encounter_delay -= dt
            if self.encounter_delay <= 1.8 and not self.encounter_warned:
                self.encounter_warned = True
                if self.encounter_warning:
                    self.set_feedback('THE WATCHER IS NEAR',
                                      self.encounter_warning, RED)
            if self.encounter_delay <= 0:
                self.trigger_encounter(self.encounter_pending)

    def queue_encounter(self, scene, delay=3.0, warning=None):
        if self.game_over or scene in self.encountered or self.encounter:
            return False
        if (self.scene != scene
                or getattr(self, 'encounter_pending', None) == scene):
            return False
        self.encounter_pending = scene
        self.encounter_delay = float(delay)
        self.encounter_warning = warning
        self.encounter_warned = False
        return True

    def enter_scene(self, scene_id, feedback=None, backtracking=False):
        if not self.can_act():
            return
        if scene_id not in SCENES or scene_id == self.scene:
            return
        old_scene = self.scene
        already_visited = scene_id in self.visited
        self.room_remaining[old_scene] = self.decisions
        self.room_actions[old_scene] = self.actions_in_scene
        if not backtracking:
            self.back_stack.append(old_scene)
        self.scene = scene_id
        self.navigation_open = False
        self.map_open = False
        self.encounter = None
        self.encounter_pending = None
        self.encounter_delay = 0.0
        self.encounter_warning = None
        self.encounter_warned = False
        self.killer_visible = False
        self.decisions = self.room_remaining.setdefault(
            scene_id, self.locations[scene_id].decision_limit)
        self.actions_in_scene = self.room_actions.get(scene_id, 0)
        self.visited.add(scene_id)
        if feedback is None:
            feedback = (
                'You return to ' + self.locations[scene_id].name + '.'
                if already_visited
                else 'You enter ' + self.locations[scene_id].name + '.')
        if already_visited:
            feedback += (f' Decisions here remain at {self.decisions}; '
                         'used actions do not refresh.')
        self.set_feedback(self.locations[scene_id].name, feedback, GOLD)
        if (not already_visited and self.pursuit_active
                and (scene_id in ('upperlanding', 'nursery', 'study'))):
            self.queue_encounter(
                scene_id, delay=4.6,
                warning='The staircase groans behind you. Slow, dragging '
                        'steps are following you into this room. Hide or '
                        'prepare for the Watcher.')
        elif (not already_visited and scene_id == 'basement'
                and (self.noise >= 4)):
            self.queue_encounter(
                scene_id, delay=4.0,
                warning='Your earlier noise echoes down the service shafts. '
                        'A metal scrape answers from the dark.')
        elif (not already_visited and scene_id == 'yard'
                and (self.noise >= 5)):
            self.queue_encounter(
                scene_id, delay=5.0,
                warning='A shadow slips along the wet wall outside. Your '
                        'noisy passage through the house was not '
                        'forgotten.')

    def use_route(self, route_id):
        if not self.can_act():
            return
        if self.game_over or self.encounter:
            return
        route_ids = [key for key, _ in ROUTES[self.scene]]
        if route_id not in route_ids:
            return
        target = route_id
        if route_id in ('landing_quiet', 'landing_loud'):
            target = 'upperlanding'
            if route_id == 'landing_loud':
                self.noise += 3
                self.flags.add('stair_noise')
                self.pursuit_active = True
                warning = ('You sprint up the old stairs. Each step cracks '
                           'like a gunshot; footsteps start climbing behind '
                           'you.')
            elif ('stairs_are_noisy' in self.clues
                  or self.current_character()['traits']['Stealth'] >= 2):
                warning = ('You keep to the quiet edges of the stairs. '
                           'Nothing follows you up.')
            else:
                self.noise += 1
                warning = ('You try to creep, but a weak tread groans. '
                           'The darkness below seems to listen.')
            self.enter_scene(target, feedback=warning)
            return
        if route_id == 'chapel_secret':
            target = 'chapel'
            if 'passage_open' not in self.flags:
                self.set_feedback(
                    'Hidden Passage Shut',
                    'You have to discover the bookcase catch before you can '
                    'take this passage.', MUTED)
                return
        if self.scene == 'basement' and route_id == 'yard':
            if (not {'generator_disabled', 'panel_open'} & self.flags
                    and (not {'Maintenance Log', 'Brass Key'}
                         & set(self.inventory))):
                self.set_feedback(
                    'The Rear Door Is Locked',
                    'You need the maintenance code, a brass key, or the '
                    'generator override to open it.', MUTED)
                return
            if ('Brass Key' in self.inventory
                    and 'Maintenance Log' not in self.inventory
                    and ('generator_disabled' not in self.flags)):
                self.remove_item('Brass Key')
        if (self.scene == 'nursery' and route_id == 'chapel'
                and ('nursery_diary' not in self.clues)):
            self.set_feedback(
                'Narrow Staircase',
                'The panel door has no handle. The diary may reveal its '
                'latch.', MUTED)
            return
        if (self.scene == 'yard' and route_id == 'basement'
                and ('yard' not in self.visited)):
            return
        self.enter_scene(target)

    def spend_decision(self):
        if self.decisions <= 0:
            self.set_feedback(
                'No Decisions Left',
                'This room is exhausted. Use PATHS or BACK to explore other '
                'places; revisiting will not restore decisions.', GOLD)
            return False
        self.decisions -= 1
        self.room_remaining[self.scene] = self.decisions
        return True

    def use_item(self, item):
        if not self.can_act():
            return
        resolved = resolve_item(item)
        if resolved is None:
            return
        item = resolved.name
        if item not in self.inventory:
            return
        if item == 'Bandage':
            if self.health >= 100:
                self.set_feedback(
                    'Not Needed',
                    "You're unhurt. Save the bandage for a real injury.",
                    GOLD)
            else:
                healed = min(30, 100 - self.health)
                self.health += healed
                self.remove_item(item)
                self.set_feedback(
                    'Bandage Used',
                    f'You dress the wound and recover {healed} health. '
                    'The bandage is removed from inventory.', GREEN)
        elif item == "Victim's Note":
            self.set_feedback(
                "Victim's Note",
                "He hears the stairs. Don't use them when the house is "
                "quiet. The handwriting ends in a desperate scrawl.", CYAN)
        elif item == 'Maintenance Log':
            self.set_feedback(
                'Maintenance Log',
                'The basement override code is 0417. Handwritten dates '
                'suggest someone carefully counted each disappearance.',
                CYAN)
        elif item == 'Brass Key' and self.scene == 'basement':
            self.use_route('yard')
        else:
            self.set_feedback(
                item, resolved.description or f'{item} is ready to use.',
                MUTED)

    def trigger_encounter(self, scene=None):
        scene = scene or self.scene
        if (not self.game_started or self.paused or scene != self.scene
                or scene not in ENCOUNTERS):
            return
        if self.game_over or scene in self.encountered:
            return
        self.encountered.add(scene)
        self.encounter = scene
        self.encounter_pending = None
        self.encounter_delay = 0.0
        self.encounter_warning = None
        self.encounter_warned = False
        self.navigation_open = False
        self.map_open = False
        self.killer_visible = True
        self.threat += 1
        self.popup = None
        self.message = ENCOUNTERS[scene][1]

    def hurt(self, damage, narrative):
        self.health = max(0, self.health - damage)
        self.flags.add('injured')
        if damage:
            self.threat += 1
        if self.health <= 0:
            self.end_game(
                narrative + ' You collapse before reaching safety.', True)
        else:
            self.set_feedback(
                'INJURED  -' + str(damage) + ' HP', narrative, RED)

    def encounter_choice(self, index):
        if not self.game_started or self.game_over or self.paused:
            return
        scene = getattr(self, 'encounter', None)
        if scene is None or index not in (0, 1, 2):
            return
        c = self.current_character()['traits']
        inv = self.inventory
        self.encounter = None
        self.killer_visible = False
        self.flags.add('killer_alerted')
        damage = 0
        note = ''
        if scene == 'road':
            if index == 0:
                damage = 0 if c['Stealth'] >= 2 else 12
                note = (
                    'You crouch low behind the car as the Watcher drifts '
                    'by. Its blade brushes the metal inches from your face.'
                    if not damage else
                    'The Watcher phases around the trunk and slashes your '
                    'leg before slipping back into the rain.')
            elif index == 1:
                damage = 8 if c['Strength'] >= 3 else 15
                note = ('You sprint through the muddy gate. An icy blade '
                        'catches your coat before the apparition thins into '
                        'the storm.')
                self.enter_scene('hall')
            elif 'Flashlight' in inv:
                self.remove_item('Flashlight')
                note = ('You flare the flashlight into its hollow mask. '
                        'The battery dies, and the spectral figure peels '
                        'apart into mist. The flashlight is gone.')
            else:
                damage = 17
                note = ('You reach for a flashlight you never found. The '
                        'Watcher closes the gap and cuts your shoulder '
                        'before vanishing into the trees.')
        elif scene == 'hall':
            if index == 0:
                damage = 0 if c['Stealth'] >= 2 else 14
                note = (
                    "You don't move. The Watcher studies you from the "
                    "landing, then unravels into smoke upstairs."
                    if not damage else
                    'You shift your weight on a creaking floorboard. The '
                    'Watcher charges and wounds your arm before fading '
                    'from the staircase.')
            elif index == 1:
                damage = 8 if c['Strength'] >= 3 else 24
                note = ('You shoulder past the apparition toward the dining '
                        'wing. Its blade glances off you before the figure '
                        'scatters into ash-like vapor.')
            else:
                damage = 0 if c['Perception'] >= 2 else 16
                note = (
                    'You find a narrow hiding space beside the stair rail '
                    'and watch the ghost pass through the banister, then '
                    'dissolve.'
                    if not damage else
                    'You crouch in the wrong shadow. A spectral boot '
                    'strikes your ribs before the Watcher flickers away.')
        elif scene == 'dining':
            if index == 0:
                damage = 0 if c['Stealth'] >= 2 else 17
                note = (
                    "You slide soundlessly under the table while the "
                    "Watcher's hem drifts past inches away, then "
                    "disappears."
                    if not damage else
                    'A chair snaps loudly beneath you. The Watcher reaches '
                    'under the table and slices your calf before '
                    'withdrawing into the dark.')
            elif index == 1:
                damage = 3 if c['Strength'] >= 3 else 21
                note = ('You topple a heavy chair into its path. It slows '
                        'the specter long enough for you to escape, though '
                        'a glancing blow opens your side.')
            elif 'Kitchen Knife' in inv:
                self.remove_item('Kitchen Knife')
                note = ('You block its strike with the kitchen knife. The '
                        'blade snaps in two, and the ghost recoils into a '
                        'blur of smoke. The knife is gone.')
            else:
                damage = 25
                note = ("You reach for a weapon you don't have. The Watcher "
                        "drives you against the table before melting back "
                        "into shadow.")
        elif scene == 'study':
            if index == 0:
                if c['Technical'] >= 2:
                    note = ('You wedge the study door shut with a quick '
                            'adjustment of its lock. Frost spreads under '
                            'the frame as the handle rattles, then falls '
                            'still.')
                elif 'Small Screwdriver' in inv:
                    self.remove_item('Small Screwdriver')
                    note = ('You sacrifice the screwdriver to jam the '
                            'latch. Metal bends behind the door, and when '
                            'the pressure stops, the ghost is gone.')
                else:
                    damage = 19
                    note = ('You slam the study door, but the warped latch '
                            'gives way. A spectral blade catches your wrist '
                            'before the Watcher recedes.')
            elif index == 1:
                damage = 6 if c['Strength'] >= 3 else 21
                note = ('You vault the desk as the Watcher lunges. Broken '
                        'glass bites into your palm before the apparition '
                        'dissolves behind you.')
            elif 'Flashlight' in inv:
                self.remove_item('Flashlight')
                note = ('You blast its mask with the flashlight and hurl '
                        'it. The final charge tears the Watcher apart into '
                        'white mist. The flashlight is gone.')
            else:
                damage = 24
                note = ("You fumble in your bag for a light. The Watcher is "
                        "already within arm's reach when it rakes your "
                        "shoulder and flickers away.")
        elif scene == 'basement':
            if index == 0:
                damage = 0 if c['Stealth'] >= 2 else 25
                note = (
                    'You slip behind the exposed pipes and hold your '
                    'breath as the Watcher glides past and evaporates '
                    'into the generator haze.'
                    if not damage else
                    'Your boot strikes a pipe and the Watcher drives its '
                    'blade into your side before breaking into cold vapor.')
            elif index == 1:
                damage = (0 if 'generator_override' in self.clues
                          or c['Technical'] >= 3 else 22)
                if not damage:
                    self.flags.add('generator_disabled')
                    note = ('You flip the correct breaker. The generator '
                            'dies, and the apparition loses its outline, '
                            'dissolving into the sudden darkness.')
                else:
                    note = ('You grab an unmarked switch. The generator '
                            'erupts in sparks, scorching your hands as the '
                            'Watcher closes in and then vanishes.')
            else:
                damage = 9 if c['Strength'] >= 3 else 32
                note = ('You barrel through the Watcher and reach the '
                        'opposite wall, but its knife catches you on the '
                        'way through before it disperses.')
        elif scene == 'yard':
            if index == 0:
                damage = 2 if c['Stealth'] >= 3 else 26
                note = ('You vault the low wall behind the shed. The '
                        'Watcher scrapes you with its blade but loses '
                        'shape in the rain.')
            elif index == 1:
                if 'Kitchen Knife' in inv:
                    self.remove_item('Kitchen Knife')
                    note = ('The knives clash. Your kitchen blade breaks '
                            'as you force the ghost back; it unravels into '
                            'fog and the knife is gone.')
                else:
                    damage = 31
                    note = ('You swing an empty hand. The Watcher counters '
                            'brutally, leaving you barely able to stand '
                            'before it melts into darkness.')
            else:
                damage = 11 if c['Strength'] >= 3 else 28
                note = ('You hold your ground long enough to drive the '
                        'Watcher back, but not without paying for it in '
                        'blood before it dissipates.')
        elif scene == 'upperlanding':
            if index == 0:
                damage = 0 if c['Stealth'] >= 2 else 18
                note = (
                    'You stay motionless behind the rail as the Watcher '
                    'dissolves into drifting dust.'
                    if not damage else
                    'The banister cracks beneath you. An icy hand tears '
                    'your shoulder before fading away.')
            elif index == 1:
                damage = 4 if c['Strength'] >= 3 else 19
                note = ('You race across the gallery. A blade catches '
                        'you, but the spectral killer loses its form '
                        'before reaching the door.')
            elif 'Flashlight' in inv:
                self.remove_item('Flashlight')
                note = ('The flashlight floods the landing with white '
                        'light. The Watcher tears apart into fog; the '
                        'dead flashlight is discarded.')
            else:
                damage = 22
                note = ('You fumble for a missing flashlight. The Watcher '
                        'strikes, then vanishes through the floor.')
        elif scene == 'nursery':
            if index == 0:
                damage = 0 if c['Stealth'] >= 2 else 15
                note = (
                    "You slip under the cradle. The Watcher's feet hover "
                    "above the floor, then dissolve into candle-smoke."
                    if not damage else
                    'The crib rocks violently and splinters against your '
                    'arm before the spirit goes.')
            elif index == 1:
                damage = 8
                note = ('The music box breaks against the door. The ghost '
                        'shivers apart, but the flying metal cuts your '
                        'hand.')
            elif 'Silver Locket' in inv:
                note = ('You raise the silver locket. The Watcher recoils '
                        'as if recognizing it, fading without a sound.')
            else:
                damage = 26
                note = ('Your hands are empty. The ghost rushes you and a '
                        'supernatural chill seizes your chest before it '
                        'fades.')
        elif scene == 'greenhouse':
            if index == 0:
                damage = 0 if c['Stealth'] >= 2 else 16
                note = (
                    'You crouch behind the thick vines while the Watcher '
                    'glides past and slips through glass.'
                    if not damage else
                    'The thorny vines snap as you move. A sudden icy '
                    'strike bruises your ribs.')
            elif index == 1:
                damage = 18
                self.noise += 1
                note = ('The window shatters. You escape the grasp but '
                        'glass slices your palms before the apparition '
                        'fades.')
            else:
                damage = (0 if 'Chapel Candle' in inv or 'Flashlight' in inv
                          else 20)
                note = (
                    'The light goes out; with no light left to bind it, '
                    'the Watcher unravels.'
                    if not damage else
                    'You reach for a light you cannot find. The ghost '
                    'cuts your forearm before retreating.')
        elif scene == 'chapel':
            if index == 0:
                damage = 0 if c['Stealth'] >= 2 else 15
                note = (
                    'Behind the altar you feel the Watcher glide past, '
                    'unable to cross the worn blessing.'
                    if not damage else
                    'The old altar splinters. Its flying stone chips '
                    'wound your leg before the ghost disappears.')
            elif index == 1:
                damage = 0 if 'Chapel Candle' in inv else 22
                note = (
                    'You hold the chapel candle aloft. A ring of warm '
                    'light drives the spirit back into the floor.'
                    if not damage else
                    'You cannot find a candle; the ghost answers with a '
                    'blade of freezing air.')
            else:
                damage = 7 if c['Strength'] >= 3 else 19
                note = ('You tumble down the burial stairs with the '
                        'Watcher at your heels, but it loses shape before '
                        'catching you.')
                self.enter_scene('crypt')
        elif scene == 'crypt':
            if index == 0:
                damage = 0 if c['Stealth'] >= 2 else 18
                note = (
                    'You press against a stone coffin until the ghost '
                    'floats away, leaving only damp air.'
                    if not damage else
                    'Your foot slips on stone. The Watcher catches you '
                    'before it vanishes between the tombs.')
            elif index == 1:
                damage = 0 if 'Ritual Page' in inv else 24
                note = (
                    "You speak the old words. The Watcher recoils and "
                    "retreats behind the crypt's closed stone doors."
                    if not damage else
                    'You have no words to speak. The spirit attacks '
                    'before thinning to mist.')
            else:
                damage = 9 if c['Strength'] >= 3 else 26
                note = ('You shove the seal closed. It costs you blood and '
                        'breath, but the apparition is driven out of the '
                        'room.')
        self.pursuit_active = False
        if damage:
            self.hurt(damage, note)
        else:
            self.threat = max(0, self.threat - 1)
            self.set_feedback('THE WATCHER FADES', note, GREEN)
        if not self.game_over and self.health < 30:
            self.flags.add('limping')

    def after_player_action(self, old_scene, old_decisions, action=None):
        if self.game_over or self.encounter or self.scene != old_scene:
            return
        if self.decisions >= old_decisions:
            return
        scene = self.scene
        self.actions_in_scene += 1
        self.room_actions[scene] = self.actions_in_scene
        self.used_actions.add((scene, action))
        if (scene in self.encountered
                or getattr(self, 'encounter_pending', None)):
            return
        if scene == 'road' and self.actions_in_scene >= 2:
            self.queue_encounter(
                scene, 4.0,
                'The footprints stop at the tree line. Pale mist is '
                'gathering beyond your headlights; something is coming '
                'closer.')
        elif (scene in ('hall', 'dining', 'study') and self.noise >= 2
                and (self.actions_in_scene >= 1)):
            self.queue_encounter(
                scene, 3.8,
                'Your earlier noise has traveled through the house. A '
                'slow scraping sound answers from the corridor.')
        elif scene == 'nursery' and action == 'nursery_music':
            self.queue_encounter(
                scene, 3.4,
                'The music box starts playing by itself. Something cold '
                'is taking shape beside the cradle.')
        elif scene == 'greenhouse' and (action == 'greenhouse_heat'
                                        or self.noise >= 4):
            self.queue_encounter(
                scene, 3.5,
                'Condensation spreads in the shape of a handprint. The '
                'Watcher has heard you among the glass.')
        elif scene == 'chapel' and action == 'chapel_bell':
            self.queue_encounter(
                scene, 3.6,
                'The bell reverberates deep below the chapel. A cold '
                'shape is climbing toward the sound.')
        elif (scene == 'crypt' and action == 'crypt_coffin'
                and (self.noise >= 3)):
            self.queue_encounter(
                scene, 3.6,
                'The heavy lid echoes off the stone walls. The breathing '
                'sound comes from outside the crypt door.')

    def decision_already_made(self, action):
        interaction = self.get_interaction(action)
        repeatable = interaction is not None and interaction.repeatable
        return (action not in TRAVEL_ACTIONS and not repeatable
                and (self.scene, action) in self.used_actions)

    def show_decision_already_made(self, action):
        label = next((name for name, key in self.action_cards_for_scene()
                      if key == action), None)
        if label is None:
            label = action.replace('_', ' ').capitalize()
        self.set_feedback(
            'DECISION ALREADY MADE',
            f"You already chose '{label}' in this room. It stays marked in "
            "the room-decisions panel and cannot be repeated, even after "
            "returning here. No decision was spent.", MUTED)

    def _perform_action(self, action):
        if self.game_over or getattr(self, 'encounter', None):
            return
        if action in ('continue', 'paths', 'stairs'):
            self.navigation_open = True
            self.map_open = False
            self.popup = None
            return
        if action == 'map':
            self.map_open = not getattr(self, 'map_open', False)
            self.navigation_open = False
            self.popup = None
            return
        if action == 'back':
            self.map_open = False
            self.go_back()
            return
        if action == 'close_paths':
            self.navigation_open = False
            return
        if action == 'close_map':
            self.map_open = False
            return
        if action.startswith('route:'):
            self.use_route(action.split(':', 1)[1])
            return
        if action in ('gate', 'dining', 'steeldoor'):
            self.use_route(
                {'gate': 'hall', 'dining': 'dining',
                 'steeldoor': 'yard'}[action])
            return
        if action == 'watch_killer':
            return
        if self.decision_already_made(action):
            self.show_decision_already_made(action)
            return
        oldscene, olddec = (self.scene, self.decisions)
        self._act(action)
        self.after_player_action(oldscene, olddec, action)

    def auto_advance(self):
        self.navigation_open = True

    def _act(self, action):
        if self.game_over:
            return
        if action == 'continue':
            self.auto_advance()
            return
        if action == 'watch_killer':
            if self.scene not in self.encountered:
                self.trigger_encounter()
            else:
                self.set_feedback(
                    'He Is Still Here',
                    'The masked watcher waits at the edge of the light, '
                    'holding his blade without a word. He knows where you '
                    'are.', RED)
            return
        if self.decision_already_made(action):
            self.show_decision_already_made(action)
            return
        if action not in ENDING_ACTIONS and not self.spend_decision():
            return
        char = self.current_character()
        scene = self.scene
        self.last_action = action
        if scene == 'road':
            if action == 'footprints':
                if char['traits']['Perception'] >= 2:
                    self.add_clue('two_trails')
                    self.set_feedback(
                        'Clue Found',
                        'You spot a second trail of prints turning back '
                        'toward the road. Something walked in and then '
                        'returned.', CYAN)
                else:
                    self.set_feedback(
                        'Tracks Blurred',
                        'Rain has softened the edges of the footprints. '
                        'You can tell they lead in, but not what '
                        'returned.', MUTED)
            elif action == 'glovebox':
                if 'Flashlight' not in self.inventory:
                    self.add_item('Flashlight')
                    self.set_feedback(
                        'Item Found',
                        'Inside the glove box is a flashlight. The beam '
                        'flickers, but it still works.', GREEN)
                else:
                    self.set_feedback(
                        'Already Searched',
                        'You check the glove compartment again. Nothing '
                        'else useful remains inside.', MUTED)
            elif action == 'gate':
                self.enter_scene(
                    'hall',
                    'You pass through the iron gate and force your way '
                    'into the estate.')
            elif action == 'listen':
                if char['traits']['Stealth'] >= 3:
                    self.add_clue('stopped_footsteps')
                    self.set_feedback(
                        'You Hear Something',
                        'The distant footsteps stop the moment you stop '
                        'breathing. Whatever is out there is listening '
                        'too.', CYAN)
                else:
                    self.flags.add('killer_alerted')
                    self.noise += 1
                    self.set_feedback(
                        'Too Much Noise',
                        'A shape shifts in the darkness behind the car. '
                        'Your movement gives away your position.', RED)
            return
        if scene == 'hall':
            if action == 'read_note':
                if "Victim's Note" not in self.inventory:
                    self.add_clue('stairs_are_noisy')
                    self.add_item("Victim's Note")
                    self.set_feedback(
                        'Note Read',
                        "The note warns: 'He hears the stairs. Don't use "
                        "them when the house is quiet.'", CYAN)
                else:
                    self.set_feedback(
                        'Nothing New',
                        'It is the same note. The warning about the stairs '
                        'still chills you.', MUTED)
            elif action == 'stairs':
                if ('stairs_are_noisy' in self.clues
                        and char['traits']['Stealth'] >= 2):
                    self.enter_scene(
                        'study',
                        'You test the outer edge of each step and manage '
                        'to climb the staircase in eerie silence.')
                elif char['traits']['Strength'] >= 3:
                    self.flags.add('killer_alerted')
                    self.enter_scene(
                        'study',
                        'You bound up the steps before caution can stop '
                        'you. The staircase groans loud enough to wake '
                        'the house.')
                else:
                    self.flags.add('killer_alerted')
                    self.health -= 25
                    if self.health <= 0:
                        self.end_game(
                            'A rotted tread splits beneath you. The fall '
                            'is bad—but what reaches you in the dark is '
                            'worse.', True)
                    else:
                        self.enter_scene(
                            'study',
                            'A board snaps under your weight. You escape '
                            'upward, but not before something below turns '
                            'toward the noise.')
            elif action == 'dining':
                self.enter_scene(
                    'dining',
                    'The double doors yield with a dry groan and open into '
                    'the dining room.')
            elif action == 'portrait':
                if char['traits']['Perception'] >= 2:
                    self.add_clue('portrait_scratches')
                    self.set_feedback(
                        'Fresh Damage',
                        'The slashes are newer than the dust around the '
                        'frame. Someone defaced the portrait recently.',
                        CYAN)
                else:
                    self.set_feedback(
                        'Disturbing Sight',
                        'The ruined portrait tells you only one thing for '
                        'certain: rage still lives in this house.', MUTED)
            return
        if scene == 'dining':
            if action == 'pantry':
                if 'pantry_checked' not in self.flags:
                    self.flags.add('pantry_checked')
                    self.add_item('Kitchen Knife')
                    self.add_item('Bandage')
                    self.add_clue('pipe_clicking')
                    self.set_feedback(
                        'Pantry Searched',
                        'Behind a crate, you recover a kitchen knife and a '
                        'clean bandage. Click the bandage in inventory to '
                        'heal an injury.', GREEN)
                else:
                    self.set_feedback(
                        'Pantry Empty',
                        'Only dusty jars and the same rattling pipe wait '
                        'in the pantry now.', MUTED)
            elif action == 'window':
                if char['traits']['Strength'] >= 3:
                    self.flags.add('window_broken')
                    self.noise += 2
                    self.health = max(0, self.health - 10)
                    self.set_feedback(
                        'Window Forced',
                        'You wrench the swollen frame apart, cutting your '
                        'palm. The drop outside is steep and littered with '
                        'broken stone.', RED)
                else:
                    self.flags.add('killer_alerted')
                    self.noise += 2
                    self.set_feedback(
                        'No Good',
                        'The frame barely shifts. All you gain is a burst '
                        'of noise and a stronger fear that something heard '
                        'it.', RED)
            elif action == 'message':
                if char['traits']['Perception'] >= 2:
                    self.add_clue('hidden_passage_hint')
                    self.set_feedback(
                        'Clue Found',
                        "Beneath the scratched warning, you make out older "
                        "letters: 'BEHIND THE BOOKS.'", CYAN)
                else:
                    self.set_feedback(
                        'Half a Clue',
                        'The carved warning is obvious, but the older '
                        'writing underneath refuses to resolve into '
                        'words.', MUTED)
            elif action == 'sideboard':
                if char['traits']['Technical'] >= 2:
                    self.add_item('Small Screwdriver')
                    self.set_feedback(
                        'Tool Found',
                        'A loose panel in the sideboard reveals a small '
                        'screwdriver wrapped in cloth.', GREEN)
                else:
                    self.set_feedback(
                        'Warped Shut',
                        'The sideboard drawers are warped shut. You '
                        'suspect there is something hidden there, but '
                        'forcing it would take more than bare hands.',
                        MUTED)
            return
        if scene == 'study':
            if action == 'ledger':
                if 'Maintenance Log' not in self.inventory:
                    self.add_clue('generator_override')
                    self.add_item('Maintenance Log')
                    self.set_feedback(
                        'Record Found',
                        'The maintenance log mentions a basement override '
                        'and a margin code: 0417.', CYAN)
                else:
                    self.set_feedback(
                        'Old Record',
                        'The ledger still shows the same note about the '
                        'basement override and the code 0417.', MUTED)
            elif action == 'panel':
                if (char['traits']['Technical'] >= 2
                        or 'Small Screwdriver' in self.inventory):
                    self.flags.add('panel_open')
                    if char['traits']['Technical'] < 2:
                        self.remove_item('Small Screwdriver')
                    self.add_clue('power_routes')
                    self.set_feedback(
                        'Panel Isolated',
                        'You isolate a live wire. Lights die elsewhere in '
                        'the manor, and far below you hear a magnetic lock '
                        'release.', GREEN)
                else:
                    self.health -= 15
                    self.flags.add('killer_alerted')
                    self.noise += 2
                    if self.health <= 0:
                        self.end_game(
                            'The fuse panel erupts in a flash of white '
                            'fire. Your last sight is your own shadow '
                            'burning across the wall.', True)
                    else:
                        self.set_feedback(
                            'Shock',
                            'The panel bites your hand and spits sparks '
                            'into the room. The flash is bright enough to '
                            'betray your position.', RED)
            elif action == 'bookcase':
                if ('hidden_passage_hint' in self.clues
                        or char['traits']['Perception'] >= 3):
                    self.flags.add('passage_open')
                    self.add_clue('hidden_passage')
                    self.set_feedback(
                        'Passage Found',
                        'A catch behind the books gives way. The shelf '
                        'shifts, revealing a narrow service passage.',
                        GREEN)
                else:
                    self.set_feedback(
                        'Almost Something',
                        'The dust pattern on the floor suggests the '
                        'bookcase moves, but you cannot find the '
                        'release.', MUTED)
            elif action == 'drawer':
                if char['traits']['Technical'] >= 2:
                    self.add_item('Brass Key')
                    self.set_feedback(
                        'Key Found',
                        'You ease the jammed drawer open and find a '
                        'tarnished brass key tucked inside.', GREEN)
                else:
                    self.set_feedback(
                        'Jammed Drawer',
                        'The drawer catches hard on swollen wood. You need '
                        'a tool or steadier hands to free it.', MUTED)
            return
        if scene == 'basement':
            if action == 'generator':
                if ('generator_override' in self.clues
                        or char['traits']['Technical'] >= 3):
                    self.flags.add('generator_disabled')
                    self.add_clue('generator_disabled')
                    self.set_feedback(
                        'Power Cut',
                        'You use the override and kill the generator. The '
                        'basement falls into a deeper, more dangerous '
                        'silence.', GREEN)
                else:
                    self.flags.add('killer_alerted')
                    self.noise += 2
                    self.set_feedback(
                        'Wrong Lever',
                        'The machine snarls louder when you touch it. '
                        'Somewhere upstairs, something answers.', RED)
            elif action == 'steeldoor':
                if ('generator_disabled' in self.flags
                        or 'Brass Key' in self.inventory):
                    if 'generator_disabled' not in self.flags:
                        self.remove_item('Brass Key')
                    self.enter_scene(
                        'yard',
                        'The steel door unlocks with a reluctant clank and '
                        'opens onto the rear yard.')
                elif 'Maintenance Log' in self.inventory:
                    self.enter_scene(
                        'yard',
                        'You tap in 0417. The keypad accepts it, and the '
                        'steel door opens into the night.')
                else:
                    self.set_feedback(
                        'Locked',
                        'The keypad flashes red. You need a code, a key, '
                        'or a way to kill the power feeding the lock.',
                        MUTED)
            elif action == 'tallies':
                self.add_clue('victim_count')
                self.set_feedback(
                    'A Count of the Lost',
                    'There are forty-seven tally marks here. The newest '
                    'scratches are pale and recent.', CYAN)
            return
        if scene == 'yard':
            if action == 'service_gate':
                if ('Bolt Cutters' in self.inventory
                        or char['traits']['Strength'] >= 3):
                    if 'Bolt Cutters' in self.inventory:
                        self.remove_item('Bolt Cutters')
                    if self.noise >= 4 and char['traits']['Stealth'] < 3:
                        self.health -= 35
                        if self.health <= 0:
                            self.end_game(
                                'The chain gives, but a figure crashes '
                                'into you from the dark before you can '
                                'reach the trees.', True)
                        else:
                            self.end_game(
                                'You force the gate and escape into the '
                                'forest, wounded and breathless, with only '
                                'fragments of the truth.')
                    else:
                        self.end_game(
                            'You slip through the service gate and vanish '
                            'into the storm. Blackthorn remains behind '
                            'you—for now.')
                else:
                    self.set_feedback(
                        'Too Strong',
                        'The chain is too thick to break by hand. You need '
                        'better leverage, a cutting tool, or far more '
                        'strength.', MUTED)
            elif action == 'shed':
                if ('Bolt Cutters' not in self.inventory
                        and char['traits']['Perception'] >= 2):
                    self.add_item('Bolt Cutters')
                    self.set_feedback(
                        'Tool Found',
                        'Behind rotting boards in the shed, you uncover a '
                        'pair of rusted but usable bolt cutters.', GREEN)
                else:
                    self.set_feedback(
                        'Nothing Else',
                        'The shed is damp, cramped, and full of rust. If '
                        'anything useful was here, you already found it.',
                        MUTED)
            elif action == 'yard_tracks':
                if 'two_trails' in self.clues:
                    self.add_clue('escape_route')
                    self.set_feedback(
                        'Tracks Read',
                        'The freshest prints match the ones by the road. '
                        'One trail avoids the light and skirts the broken '
                        'wall.', CYAN)
                else:
                    self.set_feedback(
                        'Tracks Confused',
                        'The rain and overlapping prints make the yard '
                        'hard to read. Too many paths begin here and '
                        'fail.', MUTED)
            elif action == 'confront':
                if ('Maintenance Log' in self.inventory
                        and 'victim_count' in self.clues):
                    self.end_game(
                        'You call out the forty-seven names from the '
                        'maintenance records. The Watcher rises in the '
                        'yard, but each name strips away a layer of its '
                        'mask. The spirit retreats, and you carry its '
                        'history into daylight.',
                        title='ENDING: THE NAMES REMEMBERED')
                else:
                    self.health = max(0, self.health - 50)
                    if self.health <= 0:
                        self.end_game(
                            'You step into the yard and call for the '
                            'ghost. It answers from just behind you.', True)
                    else:
                        self.end_game(
                            'The Watcher nearly claims you. You escape the '
                            'yard battered, with no proof that anyone will '
                            'believe.', title='ENDING: THE WOUNDED WITNESS')
            return
        if scene == 'upperlanding':
            if action == 'landing_floor':
                self.add_clue('old_stairwell')
                self.set_feedback(
                    'A Hidden Passage',
                    'Under the warped board is a pencil drawing of the '
                    'chapel stairs. Someone once used them to avoid the '
                    'Watcher.', CYAN)
            elif action == 'landing_rail':
                if char['traits']['Stealth'] >= 2:
                    self.set_feedback(
                        'Quiet View',
                        'From here, you can watch the whole hall unseen. '
                        'The railing has a narrow path along the wall.',
                        GREEN)
                else:
                    self.noise += 1
                    self.set_feedback(
                        'Creaking Rail',
                        'The loose railing protests when you lean on it. '
                        'A sound answers from below.', RED)
            elif action == 'landing_cabinet':
                if 'landing_bandage_taken' not in self.flags:
                    self.flags.add('landing_bandage_taken')
                    self.add_item('Bandage')
                    self.set_feedback(
                        'Item Found',
                        'A clean bandage lies among the old linen. It can '
                        'heal you when used from inventory.', GREEN)
                else:
                    self.set_feedback(
                        'Empty Cabinet',
                        'Only dust and yellow linen remain inside.', MUTED)
            elif action == 'landing_door':
                self.set_feedback(
                    'Nursery Door',
                    "The old child's room is at the end of the landing. "
                    "Use PATHS to enter it.", GOLD)
            return
        if scene == 'nursery':
            if action == 'nursery_cradle':
                if 'nursery_locket_taken' not in self.flags:
                    self.flags.add('nursery_locket_taken')
                    self.add_item('Silver Locket')
                    self.set_feedback(
                        'Silver Locket Found',
                        "A tarnished locket rests under the cradle "
                        "mattress. A child's picture has been folded "
                        "inside.", GREEN)
                else:
                    self.set_feedback(
                        'Empty Cradle',
                        'The locket is gone. A slow rocking motion carries '
                        'on for another moment.', MUTED)
            elif action == 'nursery_diary':
                self.add_clue('nursery_diary')
                self.set_feedback(
                    'Diary Fragment',
                    "The caretaker wrote: 'Her room connects to the chapel "
                    "through a narrow stair. The locket belonged to the "
                    "lost daughter.'", CYAN)
            elif action == 'nursery_music':
                self.noise += 3
                self.set_feedback(
                    'The Music Box Starts',
                    'A broken lullaby echoes through the nursery. The tune '
                    'travels down the hall—and something follows the '
                    'sound.', RED)
            elif action == 'nursery_window':
                self.add_clue('greenhouse_roof')
                self.set_feedback(
                    'A Way Out',
                    'You glimpse the conservatory roof through the rain. '
                    'One glass panel is broken near the outer wall.', CYAN)
            return
        if scene == 'greenhouse':
            if action == 'greenhouse_tools':
                if 'garden_shears_taken' not in self.flags:
                    self.flags.add('garden_shears_taken')
                    self.add_item('Garden Shears')
                    self.set_feedback(
                        'Garden Shears Found',
                        'Sharp shears lie beneath a pot. They may be '
                        'strong enough to cut the garden netting.', GREEN)
                else:
                    self.set_feedback(
                        'Empty Workbench',
                        'Broken pots, soil, and rust are all that remain.',
                        MUTED)
            elif action == 'greenhouse_heat':
                self.noise += 2
                if char['traits']['Technical'] >= 2:
                    self.add_clue('conservatory_vent')
                    self.set_feedback(
                        'Pipe Valve Open',
                        'You vent the steam safely. Outside air rushes '
                        'through a narrow escape gap.', GREEN)
                else:
                    self.hurt(
                        13,
                        'Hot steam erupts from the pipe and burns your '
                        'arm. The valve shrieks loudly.')
            elif action == 'greenhouse_glass':
                if ('Garden Shears' in self.inventory
                        or 'Bolt Cutters' in self.inventory
                        or char['traits']['Strength'] >= 3):
                    if 'Garden Shears' in self.inventory:
                        self.remove_item('Garden Shears')
                    elif 'Bolt Cutters' in self.inventory:
                        self.remove_item('Bolt Cutters')
                    self.end_game(
                        'You cut through the tangled wire and climb '
                        'through the fractured conservatory roof. At dawn, '
                        'you find the road and leave Blackthorn without '
                        'ever learning what stalked you.',
                        title='ENDING: THE GLASS ESCAPE')
                else:
                    self.noise += 1
                    self.set_feedback(
                        'Still Sealed',
                        'The glass is cracked, but a heavy trellis bars the '
                        'opening. You need shears, cutters, or unusual '
                        'strength.', MUTED)
            elif action == 'greenhouse_roots':
                self.add_clue('roots_of_the_curse')
                self.set_feedback(
                    'A Family Sigil',
                    'The roots have coiled around a ritual stone carved '
                    'with the Blackthorn family crest. The same symbol '
                    'appears on chapel records.', CYAN)
            return
        if scene == 'chapel':
            if action == 'chapel_candle':
                if 'chapel_candle_taken' not in self.flags:
                    self.flags.add('chapel_candle_taken')
                    self.add_item('Chapel Candle')
                    self.set_feedback(
                        'Chapel Candle Found',
                        'You shield the last votive flame and take it with '
                        'you. A faint warmth pushes back the cold.', GREEN)
                else:
                    self.set_feedback(
                        'No Candle Left',
                        'You took the only candle. The altar looks darker '
                        'now.', MUTED)
            elif action == 'chapel_prayer':
                self.add_clue('chapel_prayer')
                self.set_feedback(
                    'The Binding Prayer',
                    "The stone reads: 'Return the daughter's silver, light "
                    "a flame, and speak the words from below. The house "
                    "will release her.'", CYAN)
            elif action == 'chapel_bell':
                self.noise += 3
                self.set_feedback(
                    'The Bell Rings',
                    'A harsh bell echoes through the walls. Something '
                    'restless beneath the floor has heard it.', RED)
            elif action == 'chapel_altar':
                needs = {'Silver Locket', 'Ritual Page', 'Chapel Candle'}
                if needs.issubset(self.inventory):
                    self.remove_item('Silver Locket')
                    self.remove_item('Ritual Page')
                    self.remove_item('Chapel Candle')
                    self.end_game(
                        "At the altar, the locket opens as you speak the "
                        "ritual words. The Watcher's mask fractures, and "
                        "the lost daughter finally leaves Blackthorn in a "
                        "column of silver light. The curse ends; you "
                        "survive with the truth.",
                        title='ENDING: THE CURSE BROKEN')
                else:
                    missing = ', '.join(sorted(needs - set(self.inventory)))
                    self.set_feedback(
                        'An Unfinished Rite',
                        'The altar will not answer yet. You still need: '
                        + missing + '. Find the missing pieces, then '
                        'return if you have decisions remaining.', MUTED)
            return
        if scene == 'crypt':
            if action == 'crypt_page':
                if 'ritual_page_taken' not in self.flags:
                    self.flags.add('ritual_page_taken')
                    self.add_item('Ritual Page')
                    self.set_feedback(
                        'Ritual Page Found',
                        'You recover a brittle page describing the silver '
                        'locket and candle that can release the restless '
                        'dead.', GREEN)
                else:
                    self.set_feedback(
                        'The Page Is Gone',
                        'You already removed the ritual manuscript from '
                        'under the lid.', MUTED)
            elif action == 'crypt_names':
                self.add_clue('buried_names')
                self.set_feedback(
                    'The Forgotten Family',
                    "The carved names show the Watcher was a grieving "
                    "caretaker, bound by a ritual after the daughter's "
                    "death.", CYAN)
            elif action == 'crypt_coffin':
                self.noise += 2
                if char['traits']['Strength'] >= 3:
                    self.add_clue('the_watchers_grief')
                    self.set_feedback(
                        'A Hidden Portrait',
                        'You force the coffin lid open. Inside is a '
                        'photograph of the child, wrapped in black '
                        'fabric.', CYAN)
                else:
                    self.hurt(
                        12,
                        'The stone lid slips and crushes your fingertips. '
                        'Its grinding echo rolls through the chamber.')
            elif action == 'crypt_seal':
                if ('Ritual Page' in self.inventory
                        and 'Maintenance Log' in self.inventory):
                    self.end_game(
                        'You recite the binding and seal the Watcher '
                        'inside the crypt. The doors lock behind you. '
                        'Blackthorn is safe for the living, but you will '
                        'never leave the tomb.',
                        title='ENDING: THE LAST WARDEN')
                else:
                    self.set_feedback(
                        'Seal Not Understood',
                        'The stone shudders under your touch, but you lack '
                        'the page and maintenance records to bind it '
                        'permanently.', MUTED)
            return

    def action_cards_for_scene(self):
        return [(interaction.label,
                 self.normalize_action_id(interaction.interaction_id))
                for interaction in self.get_interactions()]
