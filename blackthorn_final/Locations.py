'''
Location classes for the Hollows at Blackthorn horror game.
Each location has a name, scene ID, description, decision limit,
connected locations, and interaction spots. The player can move
between locations, interact with objects, and discover clues to
progress through the game. Each location has unique interactions
that may require specific traits, items, or clues to succeed.
'''
from Interactions import Interaction


class Location:
    """Base class for all game locations."""

    def __init__(
        self,
        name,
        scene_id,
        description,
        decision_limit,
        connected_locations=None,
        interaction_spots=None
    ):
        self.name = name
        self.scene_id = scene_id
        self.description = description
        self.decision_limit = decision_limit
        self.connected_locations = list(connected_locations or [])
        self.interaction_spots = list(interaction_spots or [])
        self.visited = False

    def get_description(self):
        return self.description

    def get_connected_locations(self):
        return self.connected_locations

    def get_interaction_spots(self):
        return self.interaction_spots

    def get_interaction(self, interaction_id):
        """Find an interaction using its ID."""

        for interaction in self.interaction_spots:
            if interaction.interaction_id.lower() == interaction_id.lower():
                return interaction

        return None

    def can_move_to(self, location_name):
        return location_name in self.connected_locations

    def display_location(self):
        print(f"Location: {self.name}")
        print(f"Description: {self.description}")

    def mark_visited(self):
        self.visited = True

    def is_visited(self):
        return self.visited


class Road(Location):

    def __init__(self, description):
        super().__init__(
            name="The Stranded Car",
            scene_id="road",
            description=description,
            decision_limit=3,
            connected_locations=["hall"],
            interaction_spots=[

                Interaction(
                    interaction_id="glovebox",
                    label="Search Glove Box",
                    description="You search the stranded car "
                    "for useful supplies.",
                    item_reward="flashlight"
                ),

                Interaction(
                    interaction_id="footprints",
                    label="Examine Footprints",
                    description="You examine the muddy footprints.",
                    requirements={"perception": 2},
                    clue_reward="two_trails",
                    failure_message="You cannot make out the"
                    " footprints clearly."
                ),

                Interaction(
                    interaction_id="gate",
                    label="Enter the Estate",
                    description="You pass through the iron "
                    "gate and enter the estate."
                ),

                Interaction(
                    interaction_id="listen",
                    label="Hide and Listen",
                    description="You hide near the trees and "
                    "listen for movement.",
                    requirements={"stealth": 3},
                    clue_reward="stopped_footsteps",
                    failure_message="You are not stealthy enough to"
                    " hide without being noticed."
                )

            ]
        )

        self.car_searched = False
        self.footprints_examined = False
        self.gate_examined = False
        self.tree_line_investigated = False


class EntranceHall(Location):

    def __init__(self, description):
        super().__init__(
            name="The Entrance Hall",
            scene_id="hall",
            description=description,
            decision_limit=2,
            connected_locations=["dining", "study", "landing"],
            interaction_spots=[

                Interaction(
                    interaction_id="read_note",
                    label="Read the Note",
                    description="You read the warning left on the table.",
                    item_reward="victim_note",
                    clue_reward="stairs_are_noisy"
                ),

                Interaction(
                    interaction_id="portrait",
                    label="Inspect Portrait",
                    description="You examine the damaged family portrait.",
                    requirements={"perception": 2},
                    clue_reward="portrait_scratches",
                    failure_message="You cannot make out the details"
                    " of the damaged portrait."
                ),

                Interaction(
                    interaction_id="dining",
                    label="Open Double Doors",
                    description="You open the double doors"
                    " leading to the Dining Room."
                ),

                Interaction(
                    interaction_id="stairs",
                    label="Take Staircase",
                    description="You attempt to climb the staircase.",
                    required_clues=["stairs_are_noisy"],
                    requirements={"stealth": 2},
                    failure_message="The staircase creaks loudly. "
                    "You need to find a quieter way upstairs."
                )

            ]
        )

        self.note_read = False
        self.portrait_examined = False
        self.staircase_examined = False
        self.double_doors_examined = False


class DiningRoom(Location):

    def __init__(self, description):
        super().__init__(
            name="The Dining Room",
            scene_id="dining",
            description=description,
            decision_limit=2,
            connected_locations=["study", "greenhouse"],
            interaction_spots=[

                Interaction(
                    interaction_id="pantry",
                    label="Search Pantry",
                    description="You search the pantry for useful supplies.",
                    item_reward=["kitchen_knife", "bandage"],
                    clue_reward="pipe_clicking"
                ),

                Interaction(
                    interaction_id="window",
                    label="Check Window",
                    description="You examine the window and "
                    "attempt to open it.",
                    requirements={"strength": 3},
                    failure_message="You are not strong enough "
                    "to force the window open."
                ),

                Interaction(
                    interaction_id="message",
                    label="Read Scratched Message",
                    description="You examine the message "
                    "scratched into the wall.",
                    requirements={"perception": 2},
                    clue_reward="hidden_passage_hint",
                    failure_message="You cannot make out the "
                    "scratched message."
                ),

                Interaction(
                    interaction_id="sideboard",
                    label="Search Sideboard",
                    description="You search the sideboard for useful tools.",
                    requirements={"technical": 2},
                    item_reward="small_screwdriver",
                    failure_message="You cannot figure out how to "
                    "open the locked compartment."
                )

            ]
        )

        self.pantry_searched = False
        self.window_examined = False
        self.message_examined = False
        self.sideboard_searched = False


class Study(Location):

    def __init__(self, description):
        super().__init__(
            name="The Study",
            scene_id="study",
            description=description,
            decision_limit=2,
            connected_locations=["basement", "hall"],
            interaction_spots=[

                Interaction(
                    interaction_id="ledger",
                    label="Read Ledger",
                    description="You examine the ledger and "
                    "read the maintenance records.",
                    item_reward="maintenance_log",
                    clue_reward="generator_override"
                ),

                Interaction(
                    interaction_id="panel",
                    label="Inspect Fuse Panel",
                    description="You examine the fuse panel and "
                    "attempt to open it.",
                    requirements={"technical": 2},
                    required_items=["small_screwdriver"],
                    clue_reward="power_routes",
                    flag_reward="panel_open",
                    failure_message="You need technical knowledge and "
                    "the correct tool to open the fuse panel."
                ),

                Interaction(
                    interaction_id="bookcase",
                    label="Search Bookcase",
                    description="You search the bookcase for "
                    "a hidden passage.",
                    required_clues=["hidden_passage_hint"],
                    clue_reward="hidden_passage",
                    flag_reward="passage_open"
                ),

                Interaction(
                    interaction_id="drawer",
                    label="Open Desk Drawer",
                    description="You search the desk drawer for "
                    "anything useful.",
                    requirements={"technical": 2},
                    item_reward="brass_key",
                    failure_message="You cannot figure out how "
                    "to open the locked drawer."
                )

            ]
        )

        self.bookcase_examined = False
        self.ledger_read = False
        self.drawer_searched = False
        self.fuse_panel_examined = False
        self.power_disabled = False


class Basement(Location):

    def __init__(self, description):
        super().__init__(
            name="The Basement",
            scene_id="basement",
            description=description,
            decision_limit=2,
            connected_locations=["yard", "crypt"],
            interaction_spots=[

                Interaction(
                    interaction_id="generator",
                    label="Inspect Generator",
                    description="You examine the generator and "
                    "attempt to disable it.",
                    required_clues=["generator_override"],
                    clue_reward="generator_disabled",
                    flag_reward="generator_disabled",
                    failure_message="You need information about the "
                    "generator before attempting to disable it."
                ),

                Interaction(
                    interaction_id="steeldoor",
                    label="Try Steel Door",
                    description="You attempt to unlock and "
                    "open the steel door.",
                    required_items=["brass_key"],
                    required_flags=["generator_disabled"],
                    failure_message="The steel door is locked. You need to "
                    "disable the generator or find a way to unlock it."
                ),

                Interaction(
                    interaction_id="tallies",
                    label="Count Tally Marks",
                    description="You examine the tally marks "
                    "carved into the wall.",
                    clue_reward="victim_count"
                )

            ]
        )

        self.generator_disabled = False
        self.steel_door_unlocked = False
        self.tallies_examined = False


class Yard(Location):

    def __init__(self, description):
        super().__init__(
            name="The Rear Yard",
            scene_id="yard",
            description=description,
            decision_limit=2,
            connected_locations=["basement", "greenhouse"],
            interaction_spots=[

                Interaction(
                    interaction_id="shed",
                    label="Search Shed",
                    description="You search the shed "
                    "for useful equipment.",
                    requirements={"perception": 2},
                    item_reward="bolt_cutters",
                    failure_message="You cannot locate anything useful "
                    "in the cluttered shed."
                ),

                Interaction(
                    interaction_id="yard_tracks",
                    label="Read Footprints",
                    description="You examine the footprints to"
                    " look for an escape route.",
                    required_clues=["two_trails"],
                    clue_reward="escape_route",
                    failure_message="You need to compare these tracks with "
                    "the footprints you discovered earlier."
                ),

                Interaction(
                    interaction_id="service_gate",
                    label="Break Service Gate",
                    description="You attempt to break through "
                    "the service gate.",
                    required_items=["bolt_cutters"],
                    required_clues=["escape_route"],
                    failure_message="You need a way to cut through the gate "
                    "and a reason to believe it leads to safety."
                ),

                Interaction(
                    interaction_id="confront",
                    label="Confront Ghost",
                    description="You approach and confront the ghost.",
                    required_items=["maintenance_log"],
                    required_clues=["victim_count"],
                    failure_message="You do not have enough evidence "
                    "to understand what happened here."
                )

            ]
        )

        self.shed_searched = False
        self.footprints_examined = False
        self.escape_route_discovered = False
        self.killer_confronted = False


class UpperLanding(Location):

    def __init__(self, description):
        super().__init__(
            name="The Upper Landing",
            scene_id="landing",
            description=description,
            decision_limit=3,
            connected_locations=["hall", "nursery", "study"],
            interaction_spots=[

                Interaction(
                    interaction_id="landing_floor",
                    label="Check Floorboard",
                    description="You examine the loose floorboard for "
                    "anything hidden underneath.",
                    clue_reward="old_stairwell"
                ),

                Interaction(
                    interaction_id="landing_rail",
                    label="Inspect Railing",
                    description="You look over the railing and "
                    "observe the entrance hall below.",
                    requirements={"stealth": 2},
                    failure_message="The railing creaks as you lean over it."
                ),

                Interaction(
                    interaction_id="landing_cabinet",
                    label="Open Cabinet",
                    description="You search the cabinet for useful supplies.",
                    item_reward="bandage"
                ),

                Interaction(
                    interaction_id="landing_door",
                    label="Try Nursery Door",
                    description="You examine the door leading to the Nursery."
                )

            ]
        )


class Nursery(Location):

    def __init__(self, description):
        super().__init__(
            name="The Nursery",
            scene_id="nursery",
            description=description,
            decision_limit=3,
            connected_locations=["landing", "chapel"],
            interaction_spots=[

                Interaction(
                    interaction_id="nursery_cradle",
                    label="Inspect Cradle",
                    description="You search the cradle for "
                    "anything that may have been left behind.",
                    item_reward="silver_locket"
                ),

                Interaction(
                    interaction_id="nursery_diary",
                    label="Read Child's Diary",
                    description="You read the child's diary "
                    "to learn more about the Nursery and Chapel.",
                    clue_reward="nursery_diary"
                ),

                Interaction(
                    interaction_id="nursery_music",
                    label="Wind Music Box",
                    description="You wind the music box and "
                    "listen to the tune.",
                    flag_reward="watcher_attracted"
                ),

                Interaction(
                    interaction_id="nursery_window",
                    label="Check Window",
                    description="You look outside the window "
                    "for a possible escape route.",
                    clue_reward="greenhouse_roof"
                )

            ]
        )


class Crypt(Location):

    def __init__(self, description):
        super().__init__(
            name="The Family Crypt",
            scene_id="crypt",
            description=description,
            decision_limit=3,
            connected_locations=["basement", "chapel"],
            interaction_spots=[

                Interaction(
                    interaction_id="crypt_coffin",
                    label="Open Sarcophagus",
                    description="You examine the sarcophagus "
                    "and attempt to open it.",
                    requirements={"strength": 3},
                    clue_reward="the_watchers_grief",
                    failure_message="The sarcophagus is "
                    "too heavy for you to open."
                ),

                Interaction(
                    interaction_id="crypt_page",
                    label="Take Ritual Page",
                    description="You search the crypt for the"
                    " missing page of the ritual.",
                    item_reward="ritual_page"
                ),

                Interaction(
                    interaction_id="crypt_names",
                    label="Read Names",
                    description="You examine the names carved into the crypt.",
                    clue_reward="buried_names"
                ),

                Interaction(
                    interaction_id="crypt_seal",
                    label="Seal Tomb",
                    description="You examine the tomb and attempt to seal it.",
                    required_items=["ritual_page", "maintenance_log"],
                    failure_message="You need the ritual page and "
                    "maintenance records to seal the tomb."
                )

            ]
        )


class Greenhouse(Location):

    def __init__(self, description):
        super().__init__(
            name="The Greenhouse",
            scene_id="greenhouse",
            description=description,
            decision_limit=3,
            connected_locations=["dining", "yard"],
            interaction_spots=[

                Interaction(
                    interaction_id="greenhouse_tools",
                    label="Search Workbench",
                    description="You search the workbench for"
                    " useful gardening tools.",
                    item_reward="garden_shears"
                ),

                Interaction(
                    interaction_id="greenhouse_heat",
                    label="Adjust Heating Pipes",
                    description="You examine the heating pipes "
                    "and attempt to adjust them.",
                    requirements={"technical": 2},
                    clue_reward="conservatory_vent",
                    failure_message="You cannot figure out how "
                    "to adjust the heating system."
                ),

                Interaction(
                    interaction_id="greenhouse_glass",
                    label="Escape Via Roof",
                    description="You attempt to escape through "
                    "the greenhouse roof.",
                    required_items=["garden_shears", "bolt_cutters"],
                    required_clues=["greenhouse_roof"],
                    failure_message="You need the right tools and a "
                    "way to reach the damaged roof."
                ),

                Interaction(
                    interaction_id="greenhouse_roots",
                    label="Inspect Roots",
                    description="You examine the roots for clues "
                    "about the Blackthorn family.",
                    clue_reward="roots_of_the_curse"
                )

            ]
        )


class Chapel(Location):

    def __init__(self, description):
        super().__init__(
            name="The Chapel",
            scene_id="chapel",
            description=description,
            decision_limit=3,
            connected_locations=["hall", "crypt", "nursery"],
            interaction_spots=[

                Interaction(
                    interaction_id="chapel_altar",
                    label="Inspect Altar",
                    description="You examine the altar and"
                    " attempt to perform the ritual.",
                    required_items=[
                        "silver_locket",
                        "chapel_candle",
                        "ritual_page"
                    ],
                    flag_reward="curse_broken",
                    failure_message="You are missing something "
                    "needed to perform the ritual."
                ),

                Interaction(
                    interaction_id="chapel_candle",
                    label="Take Candle",
                    description="You search the Chapel and "
                    "take the candle.",
                    item_reward="chapel_candle"
                ),

                Interaction(
                    interaction_id="chapel_bell",
                    label="Ring Old Bell",
                    description="You ring the old bell "
                    "and listen for a response.",
                    flag_reward="watcher_attracted"
                ),

                Interaction(
                    interaction_id="chapel_prayer",
                    label="Read Prayer",
                    description="You read the prayer and look "
                    "for clues about the ritual.",
                    clue_reward="chapel_prayer"
                )

            ]
        )
