class GameMap:
  def __init__(self, locations, connections):

        # Dictionary containing all Location objects
        # Key = scene_id, Value = Location object
        self.locations = {
            location.scene_id: location
            for location in locations
        }
        self.connections = connections

        self.current_location = "road"  #first location is the road so can initialiaze it with that
        self.visited_locations = {"road"}
        self.history = [] #stores the players route, updates as you advance or track backwards
        #will how to figure out how to appropriately update history when going backwards or "fast traveling"

  def get_current_location(self):
        return self.current_location

  def get_visited_locations(self):
        return self.visited_locations

  def get_available_paths(self):
        """Provide all available paths from current position."""
        return self.connections[self.current_location]  #access dictionary and return connected rooms

  def can_move(self, destination, fast_travel=False):
        """Check whether the player can move to a destination."""
        #must consider whether room is locked, unlocked or not connected to the current room
        #I also think we can implement the option to "fast travel" to a non connected room by clicking the map once visited

        if destination not in self.locations:
          return False

        #Fast travel only works for discovered rooms
        if fast_travel:
            return destination in self.visited_locations

        moves = self.get_available_paths()
        if destination not in moves:
          return False

        # TODO:
        # Check whether the connecting door is locked
        # Check if the player has a required item

        return True

  def move_to(self, destination, fast_travel=False):
        """Move the player to another location."""

        if not self.can_move(destination, fast_travel):
            return False

        if destination == self.current_location:
            return False

        # Remember where we came from
        self.history.append(self.current_location)

        # Update current location
        self.current_location = destination

        # Remember visited rooms
        self.visited_locations.add(destination)
        self.locations[destination].visited = True

        return True

  def go_back(self):
        """
        Return to the previous room.

        Should not reset the decisions
        or items already collected there.
        """
        pass

  def has_visited(self, location):
        """Check whether a room has been visited."""
        if location in self.visited_locations:
          return True

        return False

  def display_map(self):
        """
        Eventually display the estate map in Pygame.

        Current room = highlighted
        Visited rooms = visible
        Unvisited rooms = question marks
        """
        pass
