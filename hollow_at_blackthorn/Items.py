
class item:
  def __init__(self, name, description):
    self.name = name
    self.description = description

flashlight = item(
    "flashlight",
    "barely working flashlight, old, and flickering"
)

class Inventory:
   def __init__(self):
    self.items = []


   # adding items and removing items and checking items.

   def add_items(self, item):
    self.items.append(item)

   def remove_item(self, item):
      self.items.remove(item)

   def has_item(self, item):
    return item in self.item


  #showing items for testing purposes

   def show_inventory(self):
    if len(self.items) == 0:
      print('inventory is empty')
    else:
      for items in self.items: print(items.name, items.description)


P_invontory = Inventory()
#P_invontory.add_items(flashlight)
P_invontory.show_inventory()
