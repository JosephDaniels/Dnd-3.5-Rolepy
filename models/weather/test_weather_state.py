
import unittest
import json

from models.weather.weather_state import WeatherState
from models.weather.weather_data import (
    CLIMATES,
    SEASONS,
    WEATHER_CONDITIONS
)


class TestWeatherState(unittest.TestCase):

    def setUp(self):
        self.state = WeatherState(
            climate="temperate",
            season="summer"
        )

    # --------------------------------------------------
    # INITIALIZATION
    # --------------------------------------------------

    def test_initial_weather_exists(self):
        result = self.state.get_current_weather()

        self.assertIsNotNone(result["weather"])
        self.assertIsNotNone(result["temperature"])

    def test_initial_game_day(self):
        self.assertEqual(self.state.game_day, 1)

    def test_initial_history_exists(self):
        self.assertEqual(len(self.state.history), 1)

    def test_initial_weather_matches_climate(self):
        self.assertEqual(self.state.climate, "temperate")

    # --------------------------------------------------
    # WEATHER PROGRESSION
    # --------------------------------------------------

    def test_weather_advances_one_day(self):
        self.state.advance_day()

        self.assertEqual(self.state.game_day, 2)

    def test_weather_changes_are_valid(self):
        for _ in range(30):
            result = self.state.advance_day()

            valid_names = [
                entry["name"]
                for entry in WEATHER_CONDITIONS
            ]

            self.assertIn(
                result["weather"]["name"],
                valid_names
            )

    def test_history_grows_with_each_day(self):
        for _ in range(5):
            self.state.advance_day()

        self.assertEqual(len(self.state.history), 6)

    def test_history_records_game_days(self):
        for _ in range(5):
            self.state.advance_day()

        days = [
            entry["game_day"]
            for entry in self.state.history
        ]

        self.assertEqual(
            days,
            [1, 2, 3, 4, 5, 6]
        )

    def test_history_records_temperature(self):
        self.state.advance_day()

        for entry in self.state.history:
            self.assertIsNotNone(entry["temperature"])

    def test_history_records_previous_weather(self):
        previous = self.state.current_weather.copy()

        self.state.advance_day()

        self.assertEqual(
            self.state.history[-1]["previous_weather"],
            previous
        )

    # --------------------------------------------------
    # SEASON CHANGES
    # --------------------------------------------------

    def test_season_can_change(self):
        self.state.advance_day(season="autumn")

        self.assertEqual(self.state.season, "autumn")

    def test_invalid_season_change(self):
        with self.assertRaises(ValueError):
            self.state.advance_day(season="monsoon")

    # --------------------------------------------------
    # TEMPERATURE
    # --------------------------------------------------

    def test_temperature_is_numeric(self):
        self.assertIsInstance(
            self.state.temperature,
            float
        )

    def test_temperature_changes_gradually(self):
        previous = self.state.temperature

        self.state.advance_day()

        difference = abs(
            self.state.temperature - previous
        )

        self.assertLessEqual(difference, 5)

    # --------------------------------------------------
    # SURPRISE WEATHER
    # --------------------------------------------------

    def test_surprise_weather_can_be_forced(self):
        state = WeatherState(
            climate="temperate",
            season="summer",
            surprise_chance=1.0
        )

        state.advance_day()

        self.assertTrue(
            state.history[-1]["surprise"]
        )

    def test_surprise_weather_can_be_disabled(self):
        state = WeatherState(
            climate="temperate",
            season="summer",
            surprise_chance=0.0
        )

        state.advance_day()

        self.assertFalse(
            state.history[-1]["surprise"]
        )

    def test_invalid_surprise_chance(self):
        with self.assertRaises(ValueError):
            WeatherState(
                climate="temperate",
                season="summer",
                surprise_chance=2.0
            )

    # --------------------------------------------------
    # CLIMATE VALIDATION
    # --------------------------------------------------

    def test_all_climates_initialize(self):
        for climate in CLIMATES:

            with self.subTest(climate=climate):
                state = WeatherState(
                    climate=climate,
                    season="summer"
                )

                self.assertIsNotNone(
                    state.current_weather
                )

    def test_all_seasons_initialize(self):
        for season in SEASONS:

            with self.subTest(season=season):
                state = WeatherState(
                    climate="temperate",
                    season=season
                )

                self.assertIsNotNone(
                    state.current_weather
                )

    # --------------------------------------------------
    # SAVE AND RESTORE
    # --------------------------------------------------

    def test_state_can_be_converted_to_dictionary(self):
        data = self.state.to_dict()

        self.assertIsInstance(data, dict)
        self.assertIn("current_weather", data)
        self.assertIn("history", data)

    def test_state_can_be_serialized_to_json(self):
        data = self.state.to_dict()

        serialized = json.dumps(data)

        self.assertIsInstance(serialized, str)

    def test_state_can_be_restored(self):
        self.state.advance_day()
        self.state.advance_day()

        saved_data = self.state.to_dict()

        restored = WeatherState.from_dict(saved_data)

        self.assertEqual(
            restored.current_weather,
            self.state.current_weather
        )

        self.assertEqual(
            restored.temperature,
            self.state.temperature
        )

        self.assertEqual(
            restored.game_day,
            self.state.game_day
        )

        self.assertEqual(
            restored.history,
            self.state.history
        )

    # --------------------------------------------------
    # HISTORY INTEGRITY
    # --------------------------------------------------

    def test_history_preserves_previous_weather(self):
        self.state.advance_day()

        previous_record = self.state.history[-1]

        self.assertIn(
            "previous_weather",
            previous_record
        )

    def test_history_records_surprise_status(self):
        self.state.advance_day()

        self.assertIn(
            "surprise",
            self.state.history[-1]
        )

    def test_history_is_independent_copy(self):
        history = self.state.get_history()

        history.clear()

        self.assertGreater(
            len(self.state.history),
            0
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
