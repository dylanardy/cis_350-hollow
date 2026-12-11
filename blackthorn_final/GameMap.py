
'''Game Map class for the Hollows at Blackthorn horror game.
The GameMap class manages the locations, connections,
and player movement within the game world. It keeps track of the
current location, visited locations, and movement history.
'''


class GameMap:
    def __init__(self, locations, connections):
        self.locations = {
            location.scene_id: location
            for location in locations
        }
        self.connections = connections

        self.current_location = "road"
        self.visited_locations = {"road"}
        self.history = []

    def get_current_location(self):
        return self.current_location

    def get_visited_locations(self):
        return self.visited_locations

    def get_available_paths(self):
        return self.connections[self.current_location]

    def can_move(self, destination, fast_travel=False):
        if destination not in self.locations:
            return False

        if fast_travel:
            return destination in self.visited_locations

        moves = self.get_available_paths()
        if destination not in moves:
            return False

        return True

    def move_to(self, destination, fast_travel=False):
        if not self.can_move(destination, fast_travel):
            return False

        if destination == self.current_location:
            return False

        self.history.append(self.current_location)

        self.current_location = destination

        self.visited_locations.add(destination)
        self.locations[destination].visited = True

        return True

    def go_back(self):
        pass

    def has_visited(self, location):
        if location in self.visited_locations:
            return True

        return False

    def display_map(self):
        pass
