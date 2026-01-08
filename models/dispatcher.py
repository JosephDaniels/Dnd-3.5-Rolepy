from modules.parser import detect_action_tags
from modules.roll_manager import handle_roll_prompt
from modules.narrator import generate_narration

def dispatch_player_input(text, character, scene_context):
    tags = detect_action_tags(text)
    responses = []

    # Handle each tag
    for tag in tags:
        if tag == "combat":
            responses.append(handle_roll_prompt("combat", character))
        elif tag == "movement":
            responses.append("You begin to move. Are you sneaking, sprinting, or just walking?")
        elif tag == "perception":
            responses.append(handle_roll_prompt("perception", character))
        elif tag == "social":
            responses.append(handle_roll_prompt("social", character))
        elif tag == "dialogue":
            responses.append(generate_narration(text, character, scene_context))
        elif tag == "narration":
            responses.append(generate_narration(text, character, scene_context))

    return responses
