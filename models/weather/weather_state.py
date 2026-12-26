
import random
from copy import deepcopy

from .weather import get_available_weather
from .weather_data import (
    CLIMATES,
    SEASONS,
    CLIMATE_TEMPERATURES,
    WEATHER_TRANSITIONS,
    WEATHER_TEMPERATURE_MODIFIERS
)


INTENSITY_LEVELS = {
    "Light": 1,
    "Normal": 2,
    "Moderate": 2,
    "Heavy": 3,
    "Dense": 3,
    "Severe": 4,
    "Extreme": 5
}


class WeatherState:

    def __init__(
        self,
        climate,
        season,
        game_day=1,
        surprise_chance=0.08
    ):
        if climate not in CLIMATES:
            raise ValueError(f"Invalid climate: {climate}")

        if season not in SEASONS:
            raise ValueError(f"Invalid season: {season}")

        if not 0 <= surprise_chance <= 1:
            raise ValueError("Surprise chance must be between 0 and 1.")

        if game_day < 1:
            raise ValueError("Game day must be at least 1.")

        self.climate = climate
        self.season = season
        self.game_day = game_day
        self.surprise_chance = surprise_chance

        self.current_weather = None
        self.temperature = None
        self.history = []

        self.initialize_weather()

    # --------------------------------------------------
    # INITIALIZATION
    # --------------------------------------------------

    def initialize_weather(self):

        available = get_available_weather(
            season=self.season,
            climate=self.climate
        )

        if not available:
            raise ValueError("No available weather for this location.")

        selected = random.choices(
            available,
            weights=[entry["weight"] for entry in available],
            k=1
        )[0]

        intensity = random.choice(selected["intensities"])

        self.current_weather = self._format_weather(
            selected,
            intensity
        )

        self.temperature = self._calculate_temperature()

        self._record_history()

        return self.get_current_weather()

    # --------------------------------------------------
    # WEATHER FORMATTING
    # --------------------------------------------------

    def _format_weather(self, selected, intensity):

        return {
            "name": selected["name"],
            "category": selected["category"],
            "intensity": intensity,
            "description": selected["description"]
        }

    # --------------------------------------------------
    # TEMPERATURE
    # --------------------------------------------------

    def _calculate_temperature(self):

        minimum, maximum = CLIMATE_TEMPERATURES[
            self.climate
        ][self.season]

        target_temperature = random.uniform(
            minimum,
            maximum
        )

        modifier = WEATHER_TEMPERATURE_MODIFIERS.get(
            self.current_weather["category"],
            0
        )

        target_temperature += modifier

        # Weather should not cause enormous
        # temperature changes overnight.

        if self.temperature is not None:
            difference = target_temperature - self.temperature

            difference = max(
                -5,
                min(5, difference)
            )

            temperature = self.temperature + difference

        else:
            temperature = target_temperature

        return round(temperature, 1)

    # --------------------------------------------------
    # INTENSITY PROGRESSION
    # --------------------------------------------------

    def _choose_intensity(self, selected):

        possible = selected["intensities"]

        previous_intensity = self.current_weather["intensity"]

        previous_level = INTENSITY_LEVELS.get(
            previous_intensity,
            2
        )

        weights = []

        for intensity in possible:

            level = INTENSITY_LEVELS.get(intensity, 2)

            difference = abs(level - previous_level)

            # Staying near the previous intensity is
            # more likely than making a large jump.

            weights.append(
                max(1, 6 - (difference * 2))
            )

        return random.choices(
            possible,
            weights=weights,
            k=1
        )[0]

    # --------------------------------------------------
    # NEXT WEATHER SELECTION
    # --------------------------------------------------

    def _choose_next_weather(self):

        available = get_available_weather(
            season=self.season,
            climate=self.climate
        )

        if not available:
            raise ValueError(
                "No weather conditions available."
            )

        previous_category = self.current_weather["category"]

        # Surprise weather ignores normal transition
        # preferences, but still respects climate
        # and season.

        surprise = random.random() < self.surprise_chance

        if surprise:

            weights = [
                entry["weight"]
                for entry in available
            ]

        else:

            transitions = WEATHER_TRANSITIONS.get(
                previous_category,
                {}
            )

            weights = [
                transitions.get(entry["category"], 1)
                * entry["weight"]
                for entry in available
            ]

        selected = random.choices(
            available,
            weights=weights,
            k=1
        )[0]

        # If the weather condition stays the same,
        # allow its intensity to increase or decrease.

        if selected["name"] == self.current_weather["name"]:

            intensity = self._choose_intensity(selected)

        else:

            intensity = self._choose_intensity(selected)

        return self._format_weather(
            selected,
            intensity
        ), surprise

    # --------------------------------------------------
    # ADVANCE WEATHER
    # --------------------------------------------------

    def advance_day(self, season=None):

        if season is not None:

            if season not in SEASONS:
                raise ValueError(f"Invalid season: {season}")

            self.season = season

        previous_weather = deepcopy(self.current_weather)

        self.game_day += 1

        self.current_weather, surprise = (
            self._choose_next_weather()
        )

        self.temperature = self._calculate_temperature()

        self._record_history(
            previous_weather=previous_weather,
            surprise=surprise
        )

        return self.get_current_weather()

    # --------------------------------------------------
    # HISTORY
    # --------------------------------------------------

    def _record_history(
        self,
        previous_weather=None,
        surprise=False
    ):

        record = {
            "game_day": self.game_day,
            "previous_weather": deepcopy(previous_weather),
            "season": self.season,
            "climate": self.climate,
            "weather": deepcopy(self.current_weather),
            "temperature": self.temperature,
            "surprise": surprise
        }

        self.history.append(record)

    # --------------------------------------------------
    # CURRENT WEATHER
    # --------------------------------------------------

    def get_current_weather(self):

        return {
            "game_day": self.game_day,
            "season": self.season,
            "climate": self.climate,
            "weather": deepcopy(self.current_weather),
            "temperature": self.temperature
        }

    # --------------------------------------------------
    # WEATHER HISTORY
    # --------------------------------------------------

    def get_history(self):

        return deepcopy(self.history)

    # --------------------------------------------------
    # SAVE / RESTORE SUPPORT
    # --------------------------------------------------

    def to_dict(self):

        return {
            "climate": self.climate,
            "season": self.season,
            "game_day": self.game_day,
            "surprise_chance": self.surprise_chance,
            "current_weather": deepcopy(self.current_weather),
            "temperature": self.temperature,
            "history": deepcopy(self.history)
        }

    @classmethod
    def from_dict(cls, data):

        state = cls.__new__(cls)

        state.climate = data["climate"]
        state.season = data["season"]
        state.game_day = data["game_day"]
        state.surprise_chance = data["surprise_chance"]
        state.current_weather = deepcopy(
            data["current_weather"]
        )
        state.temperature = data["temperature"]
        state.history = deepcopy(data["history"])

        if state.climate not in CLIMATES:
            raise ValueError("Invalid saved climate.")

        if state.season not in SEASONS:
            raise ValueError("Invalid saved season.")

        if not 0 <= state.surprise_chance <= 1:
            raise ValueError("Invalid saved surprise chance.")

        if state.game_day < 1:
            raise ValueError("Invalid saved game day.")

        if not state.current_weather:
            raise ValueError("Saved weather is missing.")

        if not isinstance(state.history, list):
            raise ValueError("Invalid saved weather history.")

        return state
