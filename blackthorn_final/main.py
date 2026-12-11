'''
Main controller for the Blackthorn Estate game.
This file connects the game components and manages the main game loop.
'''
from Characters import Character, Characters

from Locations import Basement, Road, EntranceHall, DiningRoom, Study
from Locations import Yard, UpperLanding, Nursery, Crypt, Greenhouse, Chapel

from GameMap import GameMap
from GameState import GameState
from Items import Inventory
import time
from Clues import CLUES
from GUI import run_gui

# ==================================================
# 1. CREATE THE GAME WORLD
# ==================================================


def create_locations():
    """Create all the locations in the game."""

    road = Road(
        description="Your car has broken down outside the Blackthorn estate. "
                    "The road behind you is dark, and the estate stands ahead."
    )

    hall = EntranceHall(
        description="You enter the entrance hall. Dust covers the furniture, "
                    "and a strange silence fills the room."
    )

    dining = DiningRoom(
        description="You enter the dining room. An abandoned dinner table "
                    "sits in the middle of the room."
    )

    study = Study(
        description="You enter the study. Books cover the walls, "
                    "and an old electrical panel sits nearby."
    )

    basement = Basement(
        description="You descend into the basement. The air is cold, "
                    "and you hear a strange noise nearby."
    )

    yard = Yard(
        description="You enter the rear yard. A service gate stands "
                    "at the edge of the property."
    )

    upperlanding = UpperLanding(
        description="The upper landing groans softly over the foyer below. "
        "Moonlight cuts through stained glass across the warped "
        "floorboards. A nursery door waits to the right. Every "
        "loose board threatens to carry your steps through the "
        "whole house."
    )

    nursery = Nursery(
        description="An old child's room sits beneath a layer of dust. "
        "A cradle rests near the center of the room, and an "
        "old music box sits nearby."
    )

    crypt = Crypt(
        description="The cold stone crypt lies beneath the estate. "
        "Old coffins line the walls, and names have been "
        "carved into the stone. A heavy tomb sits in the center."
    )

    greenhouse = Greenhouse(
        description="The old greenhouse is filled with overgrown plants "
        "and tangled vines. Rain strikes the glass ceiling, "
        "and condensation covers the windows. A workbench "
        "and several heating pipes line the walls."
    )

    chapel = Chapel(
        description="A ruined chapel stands within the estate. An old "
        "altar rests beneath a damaged cross. Dust covers "
        "the pews, and an old bell hangs above the entrance."
    )

    return [road, hall, dining, study, basement,
            yard, upperlanding, nursery, crypt, greenhouse, chapel]


def create_game_map(locations):
    """Define which locations connect to one another."""

    connections = {
        "road": ["hall"],
        "hall": ["road", "dining", "study"],
        "dining": ["hall", "study"],
        "study": ["hall", "dining", "basement"],
        "basement": ["study", "yard"],
        "yard": ["basement"],
        "upperlanding": ["hall", "nursery", "study"],
        "nursery": ["upperlanding", "chapel"],
        "crypt": ["basement", "chapel"],
        "greenhouse": ["dining", "yard"],
        "chapel": ["hall", "nursery", "crypt"]
    }

    return GameMap(locations, connections)


# ==================================================
# 2. INITIALIZE THE GAME
# ==================================================

def create_game(character):
    """Connect the character, inventory, locations, map, and game state."""

    # Create the locations
    locations = create_locations()

    # Make a dictionary so locations can be accessed by scene ID
    location_dictionary = {
        location.scene_id: location
        for location in locations
    }

    # Create the map
    game_map = create_game_map(locations)

    # Create the player's inventory
    inventory = Inventory()

    # Create the game state
    game = GameState(
        character=character,
        map=game_map,
        items=inventory,
        locations=location_dictionary
    )

    # Start the player at the road
    game.start_game(character, "road")

    return game


# ==================================================
# 3. INTRO SCREEN AND CHARACTER SELECTION
# ==================================================
def introduction_screen():
    """Introduce the player to Blackthorn Estate."""

    print("\n" + "=" * 55)
    print("                 BLACKTHORN ESTATE")
    print("=" * 55)

    print("""
A place abandoned by time. A house filled with secrets.
And a nightmare waiting behind every door.

Blackthorn Estate was once a grand and beautiful home.
Now, its halls are silent, its rooms are decaying, and
something sinister lurks within its walls.

You have arrived at the estate, drawn into a mystery
that may be more dangerous than you realize.

As you explore the property, you will encounter locked
rooms, hidden clues, strange objects, and disturbing
discoveries.

Your survival will depend on the choices you make,
the clues you uncover, and the skills of the character
you choose.

Be careful. Not everything in Blackthorn Estate
is what it seems.
""")
    time.sleep(3)

    print("=" * 55)
    print("Are you ready to explore the estate?")
    print("=" * 55)

    # Ask the player if they are ready to begin
    while True:
        choice = input("Enter yes to begin: ").strip().lower()
        time.sleep(1)
        if choice == "yes":
            print("\nYou step forward and enter Blackthorn Estate...")
            return True

        elif choice == "no":
            print("\nYou decide not to enter the estate. Goodbye.")
            return False

        else:
            print("Please enter yes or no.")


def character_selection():
    """Allow the player to choose a character."""

    print("Choose your character:\n")

    # Get the names from the Characters dictionary
    character_names = list(Characters.keys())

    # Display each available character
    for number, character_name in enumerate(character_names, start=1):

        # Get the actual Character object from the dictionary
        character = Characters[character_name]

        print(f"{number}. {character.name}")
        print(f"   Role: {character.role}")
        print(f"   Description: {character.summary}")
        print(f"   Special Ability: {character.special}")
        print()

    # Ask the player to choose a character
    while True:
        choice = input("Enter your choice (Character Number): ")

        if choice.isdigit():
            choice = int(choice)

            if 1 <= choice <= len(character_names):
                selected_name = character_names[choice - 1]

                # Return the selected Character object
                return Characters[selected_name]

        print("Invalid choice. Please select a valid character.")


# ==================================================
# 4. DISPLAY THE CURRENT LOCATION
# ==================================================

def display_location(game):
    """Display the current room and its available exits."""

    location = game.current_location_obj

    print("\n========================================")
    print(location.name)
    print("========================================")

    print(location.get_description())

    print("\nAvailable paths:")

    paths = game.get_available_paths()

    if paths:
        for path in paths:
            print(f"- {game.locations[path].name}")
    else:
        print("No available paths.")

    remaining = game.get_remaining_decisions()

    if remaining is not None:
        print(f"\nRemaining decisions: {remaining}")


# ==================================================
# 5. LOCATION INTERACTIONS
# ==================================================

# Each interaction has:
# - An ID used to track whether it was completed.
# - A label displayed to the player.
# - A description of what happens.
# - An optional clue, item, or flag.
#
# These interactions are kept in the main controller
# so the GUI can eventually display them as hotspots.


def display_interactions(game):
    """Display the interactions available in the current room."""

    # Get the current location object
    location = game.current_location_obj

    # Get the interactions directly from the Location class
    interactions = location.get_interaction_spots()

    # Get the interactions already completed in this room
    completed = game.actions_by_location.get(game.current_location, [])

    # Only display interactions that have not been completed
    available = [
        interaction for interaction in interactions
        if interaction.interaction_id not in completed
        or interaction.repeatable
    ]

    print("\nAvailable interactions:")

    if not available:
        print("Nothing else to investigate.")
        return

    # Display each interaction with a number
    for number, interaction in enumerate(available, start=1):
        print(f"{number}. {interaction.label}")

# ==================================================
# 6. PROCESS AN INTERACTION
# ==================================================


def perform_interaction(game):
    """Let the player choose and perform an interaction."""

    # Get the current location object
    location = game.current_location_obj

    # Get the interactions stored in the Location class
    interactions = location.get_interaction_spots()

    # Get interactions already completed in this room
    completed = game.actions_by_location.get(game.current_location, [])

    # Filter out interactions that have already been completed
    available = [
        interaction for interaction in interactions
        if interaction.interaction_id not in completed
        or interaction.repeatable
    ]

    if not available:
        print("There is nothing else to investigate.")
        return

    # Display the available interactions
    display_interactions(game)

    # Ask the player to choose an interaction
    choice = input("\nChoose an interaction: ")

    if not choice.isdigit():
        print("Please enter a number.")
        return

    choice = int(choice)

    # Check that the selected number is valid
    if not 1 <= choice <= len(available):
        print("Invalid interaction.")
        return

    # Get the selected interaction
    interaction = available[choice - 1]

    # Get the interaction's ID
    interaction_id = interaction.interaction_id

    # Record the interaction and check the room's decision limit
    success = game.record_interaction(
        interaction_id,
        message=interaction.description,
        repeatable=interaction.repeatable
    )

    if not success:
        print("You cannot perform this interaction.")
        return

    # Send the interaction to GameState to execute its behavior
    game.process_interaction(interaction)

    # Display the result of the interaction
    print("\n" + game.message)

# ==================================================
# 7. DISPLAY PLAYER INFORMATION
# ==================================================


def display_inventory(game):
    """Display the player's collected items."""

    print("\n========== INVENTORY ==========")
    game.items.show_inventory()


def display_clues(game):
    """Display discovered clues and their descriptions."""

    print("\n========== CLUE JOURNAL ==========")

    if not game.clues:
        print("You haven't discovered any clues yet.")
        return

    # Convert discovered clue IDs into a list
    discovered = sorted(game.clues)

    # Display all discovered clues
    for number, clue_id in enumerate(discovered, start=1):
        clue = CLUES.get(clue_id)

        if clue:
            print(f"{number}. {clue['name']}")
        else:
            print(f"{number}. {clue_id}")

    # Let the player select a clue
    choice = input("\nChoose a clue to investigate (0 to return): ")

    if not choice.isdigit():
        print("Invalid choice.")
        return

    choice = int(choice)

    if choice == 0:
        return

    if not 1 <= choice <= len(discovered):
        print("Invalid clue selection.")
        return

    # Retrieve the selected clue
    clue_id = discovered[choice - 1]
    clue = CLUES.get(clue_id)

    if not clue:
        print("Clue information could not be found.")
        return

    # Display the full clue information
    print("\n========== CLUE DETAILS ==========")
    print(f"\n{clue['name']}")
    print("\nDescription:")
    print(clue['description'])

    print("\nHint:")
    print(clue['hint'])


def display_character(game):
    """Display information about the selected character."""

    character = game.character

    print("\n========== CHARACTER ==========")
    print(f"Name: {character.name}")
    print(f"Role: {character.role}")
    print(f"Special ability: {character.special}")
    print(f"Strengths: {character.strengths}")
    print(f"Weaknesses: {character.weaknesses}")

# ==================================================
# 8. MOVEMENT BETWEEN LOCATIONS
# ==================================================


def move_player(game):
    """Allow the player to move to a connected location."""

    paths = game.get_available_paths()

    if not paths:
        print("There are no available paths.")
        return

    print("\nWhere would you like to go?")

    for number, path in enumerate(paths, start=1):
        print(f"{number}. {game.locations[path].name}")

    choice = input("Choose a destination: ")

    if not choice.isdigit():
        print("Please enter a number.")
        return

    choice = int(choice)

    if not 1 <= choice <= len(paths):
        print("Invalid destination.")
        return

    destination = paths[choice - 1]

    if game.change_location(destination):
        print(game.message)
    else:
        print("You cannot move there.")

# ==================================================
# 9. RETURN TO A PREVIOUS LOCATION
# ==================================================


def return_to_previous_location(game):
    """Move the player back to the previous room."""

    if game.go_back():
        print(game.message)
    else:
        print("There is no previous location to return to.")

# ==================================================
# 10. GAME ENDINGS
# ==================================================


def check_ending(game):
    """
    Check whether the player has reached an ending.

    This is a temporary example of an escape condition.
    The actual ending requirements can be expanded later.
    """

    if game.current_location == "yard":

        # The player must unlock the service gate to escape
        if game.has_flag("escape_route_discovered"):

            print("\nYou make your way through the service gate.")
            print("You escape the Blackthorn estate!")

            game.end_game("Escape Ending")
            return True

    return False

# ==================================================
# 11. MAIN GAME LOOP
# ==================================================


def game_loop(game):
    """
    Main gameplay loop.

    Continues running until the player exits or reaches an ending.
    """

    print("\n" + game.message)
    print(f"\nYou are playing as {game.character.name}.")

    time.sleep(3)

    while game.can_act():

        # Check whether the player has reached an ending
        if check_ending(game):
            break

        # Display the current room
        display_location(game)

        print("\n========== GAME MENU ==========")
        print("1. Investigate something")
        print("2. Move to another location")
        print("3. Return to previous location")
        print("4. View inventory")
        print("5. View discovered clues")
        print("6. View character")
        print("7. Quit game")

        choice = input("\nWhat would you like to do? ")

        if choice == "1":
            perform_interaction(game)

        elif choice == "2":
            move_player(game)

        elif choice == "3":
            return_to_previous_location(game)

        elif choice == "4":
            display_inventory(game)

        elif choice == "5":
            display_clues(game)

        elif choice == "6":
            display_character(game)

        elif choice == "7":
            print("\nYou leave the Blackthorn estate.")
            game.end_game("Quit")
            break

        else:
            print("Invalid choice. Please try again.")

    if game.ending and game.ending != "Quit":
        print(f"\nGAME OVER: {game.ending}")

# ==================================================
# 12. MAIN FUNCTION
# ==================================================


def main():
    """Start the game and connect all the components."""

    # Display the introduction before starting character selection
    if not introduction_screen():
        return

    # Let the player choose a character
    selected_character = character_selection()

    # Create the game using the selected character
    game = create_game(selected_character)

    # Begin gameplay
    game_loop(game)


# Run the main function when this file is executed
if __name__ == "__main__":
    main()
    run_gui(create_game, Characters, check_ending)
