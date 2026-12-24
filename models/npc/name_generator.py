"""
NPC name and description generator.

Uses modular data from models/npc/data/.
Human first names live in data/names.py (other races fall back to human for now).
"""

import random

from models.npc.data.races import RACES
from models.npc.data.builds import BUILDS_BY_RACE
from models.npc.data.hair import HAIR_LENGTHS, HAIR_STYLES, HAIR_COLORS_BY_RACE, HAIR_COLORS_OLD
from models.npc.data.eyes import EYE_COLORS, EYE_DESCRIPTIONS
from models.npc.data.ages import AGE_RANGES
from models.npc.data.jobs import JOBS
from models.npc.data.names import TITLES, get_first_names, generate_last_name


def generate_name(gender: str = "any", race: str = "Human", include_title: bool = False) -> str:
    """Generate a first + last name, optionally with a title. Race-aware."""
    if gender == "any":
        gender = random.choice(["male", "female", "non_binary"])

    first_names = get_first_names(race, gender)
    first = random.choice(first_names)
    last = generate_last_name(race)

    if include_title:
        return f"{first} {last} the {random.choice(TITLES)}"
    return f"{first} {last}"


def generate_npc(
    gender: str = "any",
    race: str = None,
    include_title: bool = False,
    include_job: bool = False,
) -> dict:
    """
    Generate a full NPC description.

    Returns a dict with name, race, gender, age, build, hair, eyes, and a description string.
    """
    if race is None:
        race = random.choice(RACES)

    race_key = race.lower().replace("-", " ")

    if gender == "any":
        gender = random.choice(["male", "female", "non_binary"])

    name = generate_name(gender, race, include_title)

    # Age
    age_cats = list(AGE_RANGES.get(race_key, AGE_RANGES["human"]).keys())
    age_category = random.choice(age_cats)

    # Build
    builds = BUILDS_BY_RACE.get(race_key, BUILDS_BY_RACE["human"])
    build = random.choice(builds)

    # Hair
    hair_colors = HAIR_COLORS_BY_RACE.get(race_key, HAIR_COLORS_BY_RACE["human"])
    if age_category in ("older", "elderly", "middle aged") and random.random() < 0.6:
        hair_color = random.choice(HAIR_COLORS_OLD)
    else:
        hair_color = random.choice(hair_colors)
    hair_length = random.choice(HAIR_LENGTHS)
    hair_style = random.choice(HAIR_STYLES)

    # Eyes
    eye_color = random.choice(EYE_COLORS)
    eye_desc = random.choice(EYE_DESCRIPTIONS)

    # Job (optional)
    job = random.choice(JOBS) if include_job else None

    # Description
    job_str = f", a {job}," if job else ""
    description = (
        f"{name} is a {age_category} {build} {gender} {race}{job_str} "
        f"with {hair_length} {hair_style} {hair_color} hair and {eye_desc} {eye_color} eyes."
    )

    return {
        "name": name,
        "race": race,
        "gender": gender,
        "age_category": age_category,
        "build": build,
        "hair_length": hair_length,
        "hair_style": hair_style,
        "hair_color": hair_color,
        "eye_color": eye_color,
        "eye_description": eye_desc,
        "job": job,
        "description": description,
    }


def generate_npcs(count: int = 5, **kwargs) -> list[dict]:
    """Generate multiple NPCs."""
    return [generate_npc(**kwargs) for _ in range(count)]


def test_1():
    get_random_name()


def poll_names():
    num_masculine_names = 0
    num_feminine_names = 0
    num_non_binary_names = 0

    for name in MASCULINE_NAMES:
        num_masculine_names += 1
    for name in FEMININE_NAMES:
        num_feminine_names += 1
    for name in NON_BINARY_NAMES:
        num_non_binary_names += 1

    print("There are %s masculine names, %s feminine names and %s non binary names." % (
        num_masculine_names, num_feminine_names, num_non_binary_names))


def test_2():
    poll_names()


def test_3():
    debug = True
    ## Put it all together now...
    full_name = ""
    first_name = ""
    last_name = ""
    title = ""
    genders = ["male", "female", "nonbinary"]  ## Not all encompassing!
    gender_choice = random.choice(genders)
    if gender_choice == "male":
        if debug == True: print("male name...")
        first_name = random.choice(MASCULINE_NAMES)
    if gender_choice == "female":
        if debug == True: print("female name...")
        first_name = random.choice(FEMININE_NAMES)
    if gender_choice == "nonbinary":
        if debug == True: print("enby name...")
        first_name == random.choice(NON_BINARY_NAMES)
    last_name = random.choice(LAST_NAMES)
    title = random.choice(TITLES)
    full_name = "%s %s the %s" % (first_name, last_name, title)

    print(full_name)


def test_4():
    # Something broke with non binary names, gotta fix it...

    name = random.choice(NON_BINARY_NAMES)
    print(name)


def generate_random_name(gender_choice="any", give_title=False, debug=False):
    # Initializing...
    genders = ["male", "female", "non_binary"]  ## Not all encompassing!
    full_name = ""
    first_name = ""
    last_name = ""
    title = ""

    if gender_choice == "any":
        gender_choice = random.choice(genders)
    if gender_choice == "male":
        if debug == True: print("male name...")
        first_name = random.choice(MASCULINE_NAMES)
    if gender_choice == "female":
        if debug == True: print("female name...")
        first_name = random.choice(FEMININE_NAMES)
    if gender_choice == "non_binary":
        if debug == True: print("enby name...")
        first_name = random.choice(NON_BINARY_NAMES)
    last_name = random.choice(LAST_NAMES)
    if give_title == True:
        title = random.choice(TITLES)
        full_name = "%s %s the %s" % (first_name, last_name, title)
    else:
        full_name = "%s %s" % (first_name, last_name)
    return full_name


def test_5():
    name = generate_random_name()
    print(name)


def test_6():
    names = []
    for n in range(10):
        name = generate_random_name(debug=True)
        names.append(name)
    print(names)

def test_7():
    print("=== NPC Generator (modular) ===\n")
    for npc in generate_npcs(6, include_title=True, include_job=True):
        print(npc["description"])
        print()


## MAIN TEST LOOP

## Put stuff down here if you wanna run it!

if __name__ == "__main__":
    test_7()