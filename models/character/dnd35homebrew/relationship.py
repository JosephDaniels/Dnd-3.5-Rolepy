from dataclasses import dataclass, field
from typing import List, Dict, Optional
from enum import Enum

class IntimacyLevel(Enum):
    NONE = 0                    # No Intimacy
    FAMILIAR = 1               # Casual Familiarity
    EMOTIONAL_OPENNESS = 2    # Emotional Openness
    DEEP_BOND = 3             # Deep Emotional Bond
    PHYSICAL_AFFECTION = 4    # Physical Affection (Non-Sexual)
    FLIRTING = 5              # Romantic Tension / Flirting
    FIRST_CONTACT = 6         # First Sexual Contact
    CONSUMMATED = 7           # Consummated Intimacy
    PARTNERSHIP = 8           # Ongoing Physical/Emotional Partnership
    OBSESSION = 9             # Devotion / Obsession

class PromiscuityLevel(Enum):
    CHASTE = 0                # Avoids intimacy entirely
    GUARDED = 1               # Extremely selective, needs deep bonds
    ROMANTIC = 2              # Desires intimacy only in romance
    ADVENTUROUS = 3           # Open to casual encounters
    FREE_SPIRITED = 4         # Engages easily, enjoys freedom
    HEDONIST = 5              # Seeks pleasure actively and often

@dataclass
class Relationship:
    npc_id: str
    affinity: int = 0                # Long-term bond: -100 to +100
    mood: int = 0                    # Short-term feelings: -100 to +100
    state: str = "Neutral"          # e.g., Friend, Romantic Tension, In Love
    attracted: bool = False          # Player fits NPC's orientation
    intimacy_level: IntimacyLevel = IntimacyLevel.NONE  # See intimacy_levels doc
    promiscuity_level: PromiscuityLevel = PromiscuityLevel.ROMANTIC  # Tendency to seek intimacy
    style: str = "Unknown"          # Mono, Poly, Avoidant, Clingy, etc.
    orientation: str = "Unknown"    # Straight, Bi, Gay, Pan, Ace
    preferences: Dict[str, List[str]] = field(default_factory=lambda: {
        "likes": [],
        "dislikes": [],
        "turn_ons": [],
        "turn_offs": []
    })
    flags: List[str] = field(default_factory=list)  # e.g., jealous, obsessive
    milestones: List[str] = field(default_factory=list)  # Key emotional events
    history: List[str] = field(default_factory=list)     # Dialogue, memory logs

    def adjust_affinity(self, amount: int):
        self.affinity = max(-100, min(100, self.affinity + amount))
        self._evaluate_intimacy_progress()

    def adjust_mood(self, amount: int):
        self.mood = max(-100, min(100, self.mood + amount))

    def cool_down(self, amount: int = 1):
        if self.mood > 0:
            self.mood = max(0, self.mood - amount)
        elif self.mood < 0:
            self.mood = min(0, self.mood + amount)

    def add_flag(self, flag: str):
        if flag not in self.flags:
            self.flags.append(flag)

    def remove_flag(self, flag: str):
        if flag in self.flags:
            self.flags.remove(flag)

    def add_milestone(self, milestone: str):
        if milestone not in self.milestones:
            self.milestones.append(milestone)

    def log_event(self, event: str):
        self.history.append(event)

    def is_romantic_potential(self) -> bool:
        return self.intimacy_level.value >= IntimacyLevel.FLIRTING.value

    def is_platonic(self) -> bool:
        return self.intimacy_level.value <= IntimacyLevel.PHYSICAL_AFFECTION.value

    def can_initiate_intimacy(self) -> bool:
        return self.attracted and self.promiscuity_level.value >= PromiscuityLevel.ROMANTIC.value

    def describe(self) -> str:
        return (
            f"Affinity: {self.affinity}, Mood: {self.mood}, Intimacy: {self.intimacy_level.name}, "
            f"State: {self.state}, Attracted: {self.attracted}, Promiscuity: {self.promiscuity_level.name}"
        )

    def _evaluate_intimacy_progress(self):
        if self.affinity >= 75 and self.intimacy_level.value < IntimacyLevel.DEEP_BOND.value:
            self.intimacy_level = IntimacyLevel.DEEP_BOND
        elif self.affinity >= 50 and self.intimacy_level.value < IntimacyLevel.EMOTIONAL_OPENNESS.value:
            self.intimacy_level = IntimacyLevel.EMOTIONAL_OPENNESS
        elif self.affinity <= -50 and self.intimacy_level.value > IntimacyLevel.NONE.value:
            self.intimacy_level = IntimacyLevel.NONE
