#ITEMS AND INVENTORY
class Item:
    """Represents an item that the player can collect."""

    def __init__(self, item_id, name, description):
        self.item_id = item_id
        self.name = name
        self.description = description


# ==========================================================
# ALL AVAILABLE GAME ITEMS
# ==========================================================

ITEMS = {

    "flashlight": Item(
        "flashlight",
        "Flashlight",
        "A barely working flashlight. It is old and flickering."
    ),

    "victim_note": Item(
        "victim_note",
        "Victim's Note",
        "A warning left behind by someone who previously entered the estate."
    ),

    "kitchen_knife": Item(
        "kitchen_knife",
        "Kitchen Knife",
        "A sharp kitchen knife that could be useful for defending yourself."
    ),

    "small_screwdriver": Item(
        "small_screwdriver",
        "Small Screwdriver",
        "A small screwdriver that may be useful for opening electrical panels."
    ),

    "maintenance_log": Item(
        "maintenance_log",
        "Maintenance Log",
        "An old maintenance record containing information about the estate's electrical systems."
    ),

    "brass_key": Item(
        "brass_key",
        "Brass Key",
        "An old brass key that may unlock certain doors."
    ),

    "bolt_cutters": Item(
        "bolt_cutters",
        "Bolt Cutters",
        "Heavy bolt cutters capable of cutting through chains and locks."
    ),

    "bandage": Item(
        "bandage",
        "Bandage",
        "A medical bandage that can be used to treat injuries."
    ),

    "silver_locket": Item(
        "silver_locket",
        "Silver Locket",
        "An old silver locket that appears to have belonged to a child."
    ),

    "ritual_page": Item(
        "ritual_page",
        "Ritual Page",
        "A missing page containing instructions for an ancient ritual."
    ),

    "garden_shears": Item(
        "garden_shears",
        "Garden Shears",
        "A pair of sharp garden shears that may help cut through thick vegetation."
    ),

    "chapel_candle": Item(
        "chapel_candle",
        "Chapel Candle",
        "An old candle taken from the estate's chapel."
    )
}


# ==========================================================
# INVENTORY
# ==========================================================

def _normalize(value):
    return "_".join("".join(character.lower() if character.isalnum() else " "
                            for character in str(value)).split())


def resolve_item(value):
    """Accept notebook IDs, displayed names, Item objects and older named objects."""
    if isinstance(value, Item):
        return value
    name = getattr(value, "name", value)
    key = _normalize(getattr(value, "item_id", name))
    for item_id, registered in ITEMS.items():
        if key in (item_id, _normalize(registered.name)):
            return registered
    if not isinstance(value, str) and hasattr(value, "name"):
        return Item(key, str(name), getattr(value, "description", ""))
    return None


class Inventory:
    """Store Item objects; IDs and displayed names are accepted at every boundary."""

    def __init__(self):
        self.items = []

    def add_item(self, item):
        item = resolve_item(item)
        if item is None or self.has_item(item):
            return False
        self.items.append(item)
        return True

    def add_items(self, item):
        return self.add_item(item)

    def remove_item(self, item):
        wanted = resolve_item(item)
        if wanted is None:
            return False
        for existing in self.items:
            if existing.item_id == wanted.item_id:
                self.items.remove(existing)
                return True
        return False

    def has_item(self, item):
        wanted = resolve_item(item)
        return wanted is not None and any(existing.item_id == wanted.item_id
                                          for existing in self.items)

    def show_inventory(self):
        print("\n========== INVENTORY ==========")
        if not self.items:
            print("Your inventory is empty.")
        for item in self.items:
            print(f"\n{item.name}\nDescription: {item.description}")

    def get_items(self):
        return list(self.items)


class item(Item):
    """Compatibility with the original two-argument item constructor."""
    def __init__(self, name, description):
        registered = resolve_item(name)
        super().__init__(registered.item_id if registered else _normalize(name),
                         registered.name if registered else name, description)


flashlight = ITEMS["flashlight"]
