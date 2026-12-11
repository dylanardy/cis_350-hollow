
'''Character Class for the Hollows at Blackthorn horror game.
Each character has a name, role, traits, bio, special ability,
summary, strengths, and weaknesses. Their unqiue strengths and
weaknesses will affect how they interact with the environment.'''


class Character:
    def __init__(
        self, name, role, traits, bio, special, summary,
        strengths, weaknesses
    ):
        self.name = name
        self.role = role
        self.traits = traits
        self.bio = bio
        self.special = special
        self.summary = summary
        self.strengths = strengths
        self.weaknesses = weaknesses


Characters = {
    "Marcus": Character(
        name="Marcus Reed",
        role="The Athlete",
        traits={
            "strength": 3,
            "perception": 1,
            "stealth": 1,
            "technical": 1
        },
        bio="Protective, competitive, and quick to act.",
        special="Force weak barriers and cross physical obstacles.",
        summary="A former college athlete searching for his missing cousin.",
        strengths="Heavy doors, physical obstacles, direct confrontation.",
        weaknesses="Subtle clues, technical locks, quiet approaches."
    ),
    "Evelyn": Character(
        name="Evelyn Shaw",
        role="The Observer",
        traits={
            "strength": 1,
            "perception": 3,
            "stealth": 2,
            "technical": 1
        },
        bio="Skeptical and prone to overthinking.",
        special="Spot hidden evidence and notice inconsistencies.",
        summary=(
            "Notices patterns that others miss and discovers things "
            "hidden in plain sight."
        ),
        strengths="Spots clues and is able to read tracks and warnings.",
        weaknesses="Physical struggles and improvised mechanisms."
    ),
    "Noah": Character(
        name="Noah Vale",
        role="The Technician",
        traits={
            "strength": 1,
            "perception": 2,
            "stealth": 1,
            "technical": 3
        },
        bio="Practical, resourceful, and cautious.",
        special="Works with basic locks, panels, and other technology.",
        summary=(
            "A practical technician who understands machines, locks, "
            "and power systems. He can hesitate when the killer is close."
        ),
        strengths="Generators, fuse panels, locks, and tools.",
        weaknesses="Fistfighting, sprinting, and evading pursuit."
    ),
    "Sofia": Character(
        name="Sofia Reyes",
        role="The Survivor",
        traits={
            "strength": 1,
            "perception": 2,
            "stealth": 3,
            "technical": 1
        },
        bio="Independent and adaptable; she does not get scared easily.",
        special="Move quietly and conceal herself under pressure.",
        summary=(
            "An independent survivor who keeps moving in panicked "
            "situations. She knows how to stay silent, and it could "
            "save her life."
        ),
        strengths=(
            "Sneaking, hiding, avoiding pursuit, and finding escape routes."
        ),
        weaknesses=(
            "Breaking barriers and working with electrical equipment."
        )
    )
}
