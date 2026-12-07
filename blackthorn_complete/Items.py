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

class Inventory:
    """Manages the items collected by the player."""

    def __init__(self):
        # Stores actual Item objects, not strings
        self.items = []

    def add_item(self, item):
        """Add an item to the inventory."""

        # If a string ID was provided, look up the Item object
        if isinstance(item, str):
            item = ITEMS.get(item)

        # Make sure the item exists
        if item is None:
            print("This item does not exist.")
            return False

        # Prevent duplicate items
        if self.has_item(item.item_id):
            print(f"You already have {item.name}.")
            return False

        # Add the actual Item object
        self.items.append(item)

        return True

    def add_items(self, item):
        """Compatibility method for existing GameState code."""

        return self.add_item(item)

    def remove_item(self, item):
        """Remove an item from the inventory."""

        # Accept either an Item object or an item ID
        if isinstance(item, Item):
            item_id = item.item_id
        else:
            item_id = item

        for inventory_item in self.items:
            if inventory_item.item_id == item_id:
                self.items.remove(inventory_item)
                return True

        return False

    def has_item(self, item):
        """Check whether the inventory contains an item."""

        # Accept either an Item object or an item ID
        if isinstance(item, Item):
            item_id = item.item_id
        else:
            item_id = item

        return any(
            inventory_item.item_id == item_id
            for inventory_item in self.items
        )

    def show_inventory(self):
        """Display all items in the inventory."""

        print("\n========== INVENTORY ==========")

        if not self.items:
            print("Your inventory is empty.")
            return

        for item in self.items:
            print(f"\n{item.name}")
            print(f"Description: {item.description}")

        print("\n===============================")

    def get_items(self):
        """Return the list of collected Item objects."""

        return self.items
