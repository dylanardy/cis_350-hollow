'''
Entry point for the game. This file is responsible for
 running the GUI and starting the game loop.
'''
from main import Characters, create_game, check_ending
from GUI import run_gui


if __name__ == "__main__":
    run_gui(create_game, Characters, check_ending)
