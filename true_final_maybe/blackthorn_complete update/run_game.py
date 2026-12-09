"""Desktop entry point; the exported notebook cells remain unchanged."""
from main import Characters, create_game, check_ending
from GUI import run_gui


if __name__ == "__main__":
    run_gui(create_game, Characters, check_ending)
