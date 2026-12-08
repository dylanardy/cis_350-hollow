BLACKTHORN NOTEBOOK STANDALONE GAME

Start the desktop game:
    Double-click START_GAME.bat
or, in this directory:
    python run_game.py

Pygame 2.6.1 is already installed on this computer.
On another computer, install dependencies with:
    python -m pip install -r requirements.txt

Notebook cell mapping:
1 main.py (original console controller; imported by the desktop launcher)
2 GameState.py
3 GameMap.py
4 Characters.py
5 Locations.py
6 Items.py
7 Interactions.py
8 Clues.py
9 cell_09_gui_heading.py (markdown heading, preserved as comments)
10 GUI.py

All nine code-cell exports are unchanged. run_game.py is the additional
Pygame launcher so the notebook's original main.py need not be edited.
Assets are copied locally; this folder does not rely on the original project.
The notebook and original project files were not modified.
