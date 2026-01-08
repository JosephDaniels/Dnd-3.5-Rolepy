import re

# Basic keyword-based parser for action detection
def detect_action_tags(text):
    text = text.lower()
    tags = set()

    if any(word in text for word in ["shoot", "fire", "stab", "slash", "swing", "punch", "kick"]):
        tags.add("combat")

    if any(word in text for word in ["run", "sprint", "dash", "move", "sneak", "crawl"]):
        tags.add("movement")

    if any(word in text for word in ["look", "inspect", "check", "examine", "search"]):
        tags.add("perception")

    if re.search(r'["“”]', text):  # detect dialogue quotes
        tags.add("dialogue")

    if any(word in text for word in ["threaten", "intimidate", "bluff", "convince", "persuade"]):
        tags.add("social")

    if not tags:
        tags.add("narration")

    return list(tags)
