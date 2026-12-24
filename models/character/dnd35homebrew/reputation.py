from dataclasses import dataclass, field
from typing import Dict, List

@dataclass
class Reputation:
    faction_name: str
    score: int = 0  # -100 to +100: trust or hostility level
    standing: str = "Neutral"  # e.g., Reviled, Shunned, Distrusted, Tolerated, Accepted, Valued, Honored, Revered
    notes: List[str] = field(default_factory=list)

    def adjust_score(self, amount: int):
        self.score = max(-100, min(100, self.score + amount))
        self._update_standing()

    def add_note(self, note: str):
        if note:
            self.notes.append(note)

    def _update_standing(self):
        if self.score <= -90:
            self.standing = "Reviled"
        elif self.score <= -70:
            self.standing = "Shunned"
        elif self.score <= -40:
            self.standing = "Distrusted"
        elif self.score <= -10:
            self.standing = "Tolerated"
        elif self.score < 20:
            self.standing = "Neutral"
        elif self.score < 40:
            self.standing = "Accepted"
        elif self.score < 60:
            self.standing = "Valued"
        elif self.score < 80:
            self.standing = "Honored"
        else:
            self.standing = "Revered"

    def describe(self) -> str:
        return f"{self.faction_name}: {self.standing} ({self.score})\n  Notes: " + ", ".join(self.notes)

@dataclass
class ReputationTracker:
    reputations: Dict[str, Reputation] = field(default_factory=dict)
    faction_relations: Dict[str, List[str]] = field(default_factory=dict)  # e.g., {"Thieves Guild": ["City Guard"]}

    def get(self, faction: str) -> Reputation:
        if faction not in self.reputations:
            self.reputations[faction] = Reputation(faction_name=faction)
        return self.reputations[faction]

    def adjust(self, faction: str, amount: int, note: str = ""):
        rep = self.get(faction)
        rep.adjust_score(amount)
        rep.add_note(note)

        # Ripple effect: faction enemies may dislike you more
        for rival in self.faction_relations.get(faction, []):
            self.adjust(rival, -amount // 2, f"Increased standing with {faction}")

    def describe(self) -> str:
        return "\n".join(
            rep.describe() for rep in self.reputations.values()
        )
