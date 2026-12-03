class Character:
  def __init__(self, name, role, traits, bio,special, summary, strengths, weaknesses):

    self.name = name
    self.role = role
    self.traits = traits
    self.bio = bio
    self.special = special
    self.summary = summary
    self.strengths = strengths
    self. weaknesses = weaknesses

Characters = {
    "Marcus": Character(
      name = "Marcus Reed",
      role = "The Athlete",
      traits = {
          "strengths": 3,
          "perception": 1,
          "stealth": 1,
          "Technical": 1
      },
      bio = " protective, competitive, and wuick to act.",
      special = "force weak barriers and cross physical obsticals.",
      summary = "a former college athlete searching for his missing cousin.",
      strengths = "strengths: heavey doors, physical obsticals, direct confronttion.",
      weaknesses = "subtle clues, techical locks, quite approches"
  ),
    "Evelyn": Character(
      name = "Evelyn Shaw",
      role = 'The Observer',
      traits = {
          "strength": 1,
          "perception": 3,
          "stealth": 2,
          "Technical": 1
      },
      bio = "skeptical and prone to overthinking.",
      special = "spot hidden evidence and notices inconsistencies.",
      summary = "notices patterns that others don't often does not trust easy answers, she also discovers things hidden in plane sight",
      strengths = "spots clues and is able to read tracks and warnings",
      weaknesses = "physical struggle, improvised mechanisms"
  ),
    "Noah": Character(
        name = "Noah Vale",
        role = "The Technician",
        traits = {
            "strength": 1,
            "perception": 2,
            "stealth": 1,
            "Technical": 3
        },
        bio = "pratical, resorsful and cautious.",
        special = " work with basic locks pannels and other technology.",
        summary = " A pramatic techniction who understands macines lock and power systems. can hesitate when killer is close.",
        strengths = " generators, fuse pannels, locks, and tools",
        weaknesses = " fistfighting, sprinting and evading presuit"
    ),
    "sofia": Character(
        name = "Sofia Reyes",
        role = "The Survivor",
        traits = {
            "strength": 1,
            "perception": 2,
            "stealth": 3,
            "Technical": 1
        },
        bio = "independent, adaptable, does not get scared easy",
        special = "move quietly and conceal herself under presure",
        summary = " a independent suvivor who keeps moving in panicked situations, she knows how to stay silent and it could save her life.",
        strengths = "Seaking, hidding and avoiding pursuit, she is also good with escape routes.",
        weaknesses = "Breaking barriers, working with electrical equiptment"
  )

}
