'''
Interaction class for the Hollows at Blackthorn horror game.
Each interaction has an ID, label, description, requirements,
required items, required clues, required flags, item reward,
clue reward, flag reward, failure message, and repeatable status.
'''


class Interaction:
    """Represents an interaction the player can perform."""

    def __init__(
        self,
        interaction_id,
        label,
        description,
        requirements=None,
        required_items=None,
        required_clues=None,
        required_flags=None,
        item_reward=None,
        clue_reward=None,
        flag_reward=None,
        failure_message=None,
        repeatable=False
    ):
        self.interaction_id = interaction_id
        self.label = label
        self.description = description

        # Requirements for performing the interaction
        self.requirements = requirements or {}
        self.required_items = required_items or []
        self.required_clues = required_clues or []
        self.required_flags = required_flags or []

        # Rewards for successfully completing the interaction
        self.item_reward = item_reward
        self.clue_reward = clue_reward
        self.flag_reward = flag_reward

        self.failure_message = failure_message
        self.repeatable = repeatable
