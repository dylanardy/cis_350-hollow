
class Location:
  def __init__(self, name, scene_id, description, decision_limit, connected_locations, interaction_spots):
    self.name = name
    self.scene_id = scene_id
    self.description = description,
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

  def get_interaction(self, label):
    for interaction in self.interaction_spots:
      if interaction["label"].lower() == label.lower():
        return interaction
    return None

  def can_move_to(self, location_name):
    return location_name in self.connected_locations

  def display_location(self):
    print(f"Location: {self.name}")
    print(f"Description: {self.description}")


class Road(Location):
  def __init__(self, description, interaction_spots=None):
    super().__init__(
        name = "The Stranded Car",
        scene_id = "road",
        description = description,
        decision_limit = 3,
        interaction_spots = interaction_spots,
        connected_locations = ["hall"]
    )
    self.car_searched = False
    self.footprints_examined = False
    self.gate_examined = False
    self.tree_line_investigated = False

  def search_car(self):
    pass

  def examine_footprints(self):
    pass

  def examine_gate(self):
    pass

  def investigate_tree_line(self):
    pass

class EntranceHall(Location):
    def __init__(self, description, interaction_spots=None):
          super().__init__(
              name="The Entrance Hall",
              scene_id="hall",
              description=description,
              decision_limit=2,
              interaction_spots=interaction_spots,
              connected_locations=["dining", "study"]
          )


          self.note_read = False
          self.portrait_examined = False
          self.staircase_examined = False
          self.double_doors_examined = False


    def read_note(self):
      pass

    def examine_portrait(self):
      pass

    def examine_staircase(self):
      pass

    def open_double_doors(self):
      pass

class DiningRoom(Location):
  def __init__(self, description, interaction_spots=None):
        super().__init__(
            name="The Dining Room",
            scene_id="dining",
            description=description,
            decision_limit=2,
            interaction_spots=interaction_spots,
            connected_locations=["study"]
        )


        self.pantry_searched = False
        self.window_examined = False
        self.message_examined = False
        self.sideboard_searched = False


  def search_pantry(self):
    pass

  def examine_window(self):
    pass

  def examine_message(self):
    pass

  def search_sideboard(self):
    pass

class Study(Location):
  def __init__(self, description, interaction_spots=None):
        super().__init__(
            name="The Study",
            scene_id="study",
            description=description,
            decision_limit=2,
            interaction_spots=interaction_spots,
            connected_locations=["basement"]
        )


        self.bookcase_examined = False
        self.ledger_read = False
        self.drawer_searched = False
        self.fuse_panel_examined = False
        self.power_disabled = False


  def examine_bookcase(self):
    pass

  def read_ledger(self):
    pass

  def search_drawer(self):
    pass

  def inspect_fuse_panel(self):
    pass

  def disable_power(self):
    pass

class Basement(Location):
  def __init__(self, description, interaction_spots=None):
        super().__init__(
            name="The Basement",
            scene_id="basement",
            description=description,
            decision_limit=2,
            interaction_spots=interaction_spots,
            connected_locations=["yard"]
        )


        self.generator_disabled = False
        self.steel_door_unlocked = False
        self.tallies_examined = False


  def inspect_generator(self):
    pass

  def disable_generator(self):
    pass

  def examine_tally_marks(self):
    pass

  def unlock_steel_door(self):
    pass

class Yard(Location):
  def __init__(self, description, interaction_spots=None):
        super().__init__(
            name="The Rear Yard",
            scene_id="yard",
            description=description,
            decision_limit=2,
            interaction_spots=interaction_spots,
            connected_locations=[]
        )


        self.shed_searched = False
        self.footprints_examined = False
        self.escape_route_discovered = False
        self.killer_confronted = False


  def search_shed(self):
    pass

  def examine_footprints(self):
    pass

  def unlock_service_gate(self):
    pass

  def confront_killer(self):
    pass

  def escape(self):
    pass



class UpperLanding(Location):
    def __init__(self, description, interaction_spots=None):
        super().__init__(
            name='The Upper Landing',
            scene_id='upperlanding',
            description=description,
            decision_limit=2,
            connected_locations=['hall', 'nursery', 'study'],
            interaction_spots=interaction_spots,
        )


class Nursery(Location):
    def __init__(self, description, interaction_spots=None):
        super().__init__(
            name='The Nursery',
            scene_id='nursery',
            description=description,
            decision_limit=2,
            connected_locations=['upperlanding', 'chapel'],
            interaction_spots=interaction_spots,
        )


class Crypt(Location):
    def __init__(self, description, interaction_spots=None):
        super().__init__(
            name='The Crypt',
            scene_id='crypt',
            description=description,
            decision_limit=2,
            connected_locations=['basement', 'chapel'],
            interaction_spots=interaction_spots,
        )


class Greenhouse(Location):
    def __init__(self, description, interaction_spots=None):
        super().__init__(
            name='The Greenhouse',
            scene_id='greenhouse',
            description=description,
            decision_limit=2,
            connected_locations=['dining', 'yard'],
            interaction_spots=interaction_spots,
        )


class Chapel(Location):
    def __init__(self, description, interaction_spots=None):
        super().__init__(
            name='The Chapel',
            scene_id='chapel',
            description=description,
            decision_limit=2,
            connected_locations=['hall', 'nursery', 'crypt'],
            interaction_spots=interaction_spots,
        )

