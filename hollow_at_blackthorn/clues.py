#CLUES
"""
Clues.py

Stores all clues that the player can discover
throughout Blackthorn Estate.

Each clue contains:
- name: The title of the clue
- description: The full description shown in the Clue Journal
- hint: Additional guidance for the player
"""

CLUES = {

    # ==========================================
    # ROAD
    # ==========================================

    "two_trails": {
        "name": "Two Sets of Footprints",
        "description": (
            "You discover two distinct sets of footprints in the mud. "
            "One set leads toward the estate, while the other appears "
            "to return toward the road. It seems that someone may have "
            "recently left the property."
        ),
        "hint": (
            "Someone may have been leaving the estate while another "
            "person was approaching it. Look for more evidence of "
            "where the footprints lead."
        )
    },

    "stopped_footsteps": {
        "name": "The Stopped Footsteps",
        "description": (
            "While hiding near the stranded car, you hear footsteps "
            "approaching through the woods. Suddenly, they stop. "
            "Whatever is out there may have noticed your presence."
        ),
        "hint": (
            "Be careful when making noise. Something may be listening "
            "and following your movements."
        )
    },


    # ==========================================
    # ENTRANCE HALL
    # ==========================================

    "stairs_are_noisy": {
        "name": "The Noisy Staircase",
        "description": (
            "The victim's note warns that the staircase makes a loud "
            "creaking sound. Anyone climbing it could alert something "
            "inside the estate. The note suggests finding a way to "
            "move quietly."
        ),
        "hint": (
            "Consider using a character with strong Stealth before "
            "attempting to climb the staircase."
        )
    },

    "portrait_scratches": {
        "name": "Scratches on the Portrait",
        "description": (
            "You examine the family portrait and notice several "
            "fresh scratches across its surface. The damage appears "
            "deliberate rather than the result of ordinary wear. "
            "Someone may have been trying to hide or destroy something."
        ),
        "hint": (
            "Pay attention to unusual objects and damaged areas "
            "throughout the estate. They may reveal something "
            "about the family's history."
        )
    },


    # ==========================================
    # DINING ROOM
    # ==========================================

    "pipe_clicking": {
        "name": "The Clicking Pipes",
        "description": (
            "While searching the pantry, you hear a strange clicking "
            "sound coming from the walls. The sound appears to be "
            "coming from the heating pipes. Something may be wrong "
            "with the estate's heating system."
        ),
        "hint": (
            "Investigate the heating pipes in the Greenhouse. "
            "There may be a connection between the strange noises "
            "and the estate's mechanical systems."
        )
    },

    "hidden_passage_hint": {
        "name": "A Hidden Message",
        "description": (
            "You discover a message scratched into the furniture. "
            "The words read: BEHIND THE BOOKS. Someone appears to "
            "have left this message as a warning or instruction."
        ),
        "hint": (
            "Look closely at the bookcases in the Study. "
            "The message may be referring to something hidden "
            "behind the books."
        )
    },


    # ==========================================
    # STUDY
    # ==========================================

    "generator_override": {
        "name": "Generator Override",
        "description": (
            "The maintenance log contains information about the "
            "estate's generator. It explains how the generator "
            "can be disabled and includes the keypad code 0417. "
            "The information suggests that shutting down the "
            "generator may affect the basement's security systems."
        ),
        "hint": (
            "Use the information in the maintenance log to "
            "investigate the generator in the Basement. "
            "Remember the keypad code: 0417."
        )
    },

    "power_routes": {
        "name": "Electrical Power Routes",
        "description": (
            "After examining the fuse panel, you discover a diagram "
            "showing how electricity travels throughout the estate. "
            "Several circuits appear to connect to security systems "
            "and mechanical locks."
        ),
        "hint": (
            "The estate's electrical systems may be connected "
            "to locked doors and other obstacles. Investigate "
            "the Basement after learning how the power works."
        )
    },

    "hidden_passage": {
        "name": "The Hidden Passage",
        "description": (
            "Behind the bookcase, you discover a concealed passage. "
            "The opening appears to have been deliberately hidden "
            "from anyone entering the Study. Someone may have used "
            "this passage to move around the estate unnoticed."
        ),
        "hint": (
            "Explore the newly discovered passage. Hidden routes "
            "may provide another way to move through the estate."
        )
    },


    # ==========================================
    # BASEMENT
    # ==========================================

    "generator_disabled": {
        "name": "Disabled Generator",
        "description": (
            "You successfully disable the basement generator. "
            "The machinery falls silent, and the surrounding "
            "electrical systems begin to shut down. This may "
            "have affected the estate's security mechanisms."
        ),
        "hint": (
            "With the generator disabled, investigate the "
            "steel door and see whether you can now access "
            "the area beyond it."
        )
    },

    "victim_count": {
        "name": "The Victims' Tally",
        "description": (
            "You discover 47 tally marks carved into the basement "
            "wall. The marks appear to represent the number of "
            "victims connected to the estate. Some of the scratches "
            "look much newer than the others."
        ),
        "hint": (
            "The tally marks may reveal something about the history "
            "of Blackthorn Estate. Keep this information in mind "
            "when investigating the Watcher and the family's past."
        )
    },


    # ==========================================
    # REAR YARD
    # ==========================================

    "escape_route": {
        "name": "A Possible Escape Route",
        "description": (
            "You follow the footprints through the rear yard and "
            "discover a possible escape route. The tracks suggest "
            "that someone previously attempted to leave the estate "
            "through this area."
        ),
        "hint": (
            "Investigate the service gate. You may be able to "
            "escape the estate if you find a way to get through it."
        )
    },


    # ==========================================
    # UPPER LANDING
    # ==========================================

    "old_stairwell": {
        "name": "The Old Stairwell",
        "description": (
            "Beneath a loose floorboard, you discover an old drawing "
            "of a staircase. The drawing appears to show a route "
            "leading toward the chapel. The markings suggest that "
            "this staircase may have once been used as a hidden "
            "entrance."
        ),
        "hint": (
            "Investigate the Chapel and look for another way "
            "to access its lower areas."
        )
    },


    # ==========================================
    # NURSERY
    # ==========================================

    "nursery_diary": {
        "name": "The Child's Diary",
        "description": (
            "The diary belonged to a child who once lived in "
            "Blackthorn Estate. Its entries describe a narrow "
            "staircase connecting the Nursery to the Chapel. "
            "The diary also mentions a silver locket belonging "
            "to the family's lost daughter."
        ),
        "hint": (
            "Search the Nursery carefully for the silver locket. "
            "The Chapel may hold answers about what happened "
            "to the child."
        )
    },

    "greenhouse_roof": {
        "name": "The Broken Glass Roof",
        "description": (
            "You notice a damaged section of glass that appears "
            "to connect to the roof of the Greenhouse. The opening "
            "may provide a possible way out of the estate, "
            "although reaching it could be dangerous."
        ),
        "hint": (
            "Investigate the Greenhouse and search for tools "
            "that could help you get through the damaged roof."
        )
    },


    # ==========================================
    # GREENHOUSE
    # ==========================================

    "conservatory_vent": {
        "name": "The Conservatory Vent",
        "description": (
            "You examine the heating pipes and discover a ventilation "
            "system running throughout the Greenhouse. The pipes "
            "appear to be connected to the strange clicking sounds "
            "heard elsewhere in the estate."
        ),
        "hint": (
            "The ventilation system may be connected to the "
            "estate's hidden mechanical systems. Investigate "
            "the pipes and surrounding equipment carefully."
        )
    },

    "roots_of_the_curse": {
        "name": "The Roots of the Curse",
        "description": (
            "Beneath the overgrown plants, you discover a ritual "
            "stone bearing the Blackthorn family crest. The roots "
            "have grown around the stone as though they are "
            "protecting something buried beneath it. The discovery "
            "suggests that the family's history may be connected "
            "to something supernatural."
        ),
        "hint": (
            "Investigate the Chapel and Crypt for more information "
            "about the Blackthorn family and the source of the curse."
        )
    },


    # ==========================================
    # CHAPEL
    # ==========================================

    "chapel_prayer": {
        "name": "The Prayer Book",
        "description": (
            "The old prayer book contains a passage about releasing "
            "restless spirits. It describes a ritual involving "
            "objects connected to the deceased. The writing suggests "
            "that the spirit haunting the estate may not be "
            "entirely evil."
        ),
        "hint": (
            "Search the Crypt for information about the spirit "
            "and the ritual needed to release it. Pay attention "
            "to objects connected to the lost daughter."
        )
    },


    # ==========================================
    # CRYPT
    # ==========================================

    "buried_names": {
        "name": "The Names of the Buried",
        "description": (
            "You discover names carved into the stone walls of "
            "the family crypt. The names appear to belong to "
            "people connected to Blackthorn Estate. Their presence "
            "suggests that the family's history is darker than "
            "it first appeared."
        ),
        "hint": (
            "Look for connections between the names, the family "
            "history, and the Watcher. The crypt may contain "
            "more information about what happened here."
        )
    },

    "the_watchers_grief": {
        "name": "The Watcher's Grief",
        "description": (
            "Inside the stone coffin, you discover evidence "
            "suggesting that the Watcher was once a caretaker "
            "who suffered a terrible loss. The presence of this "
            "evidence suggests that the creature haunting the "
            "estate may be driven by grief rather than simple "
            "cruelty."
        ),
        "hint": (
            "Consider what happened to the caretaker and the "
            "lost daughter. Understanding the Watcher's past "
            "may reveal another way to end the haunting."
        )
    }

}
