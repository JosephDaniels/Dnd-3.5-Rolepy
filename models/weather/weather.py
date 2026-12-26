
import random

from .weather_data import (
    WEATHER_CONDITIONS,
    CLIMATES,
    SEASONS
)



def get_available_weather(season=None, climate=None):
    available = []

    for weather in WEATHER_CONDITIONS:

        if season and season not in weather["seasons"]:
            continue

        if climate and climate not in weather["climates"]:
            continue

        available.append(weather)

    return available


def generate_weather(season=None, climate=None, mode="filtered"):

    if season is not None and season not in SEASONS:
        raise ValueError(f"Invalid season: {season}")

    if climate is not None and climate not in CLIMATES:
        raise ValueError(f"Invalid climate: {climate}")

    if mode == "random":
        available = WEATHER_CONDITIONS

    elif mode == "filtered":
        available = get_available_weather(season, climate)

    else:
        raise ValueError(f"Unknown weather mode: {mode}")

    if not available:
        raise ValueError(
            "No weather conditions available for this season and climate."
        )

    selected = random.choices(
        available,
        weights=[weather["weight"] for weather in available],
        k=1
    )[0]

    intensity = random.choice(selected["intensities"])

    return {
        "name": selected["name"],
        "category": selected["category"],
        "intensity": intensity,
        "description": selected["description"]
    }