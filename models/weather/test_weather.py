
import unittest
from unittest.mock import patch

from models.weather.weather import (
    generate_weather,
    get_available_weather
)

from models.weather.weather_data import (
    WEATHER_CONDITIONS,
    CLIMATES,
    SEASONS
)


class TestWeatherGenerator(unittest.TestCase):

    # --------------------------------------------------
    # BASIC GENERATION
    # --------------------------------------------------

    def test_random_weather_generation(self):
        weather = generate_weather(mode="random")

        self.assertIsInstance(weather, dict)
        self.assertIn("name", weather)
        self.assertIn("category", weather)
        self.assertIn("intensity", weather)
        self.assertIn("description", weather)

    def test_filtered_weather_generation(self):
        weather = generate_weather(
            season="summer",
            climate="temperate",
            mode="filtered"
        )

        self.assertIsInstance(weather, dict)
        self.assertIn("name", weather)

    def test_default_generation_mode(self):
        weather = generate_weather(
            season="summer",
            climate="temperate"
        )

        self.assertIsInstance(weather, dict)

    # --------------------------------------------------
    # CLIMATE AND SEASON COVERAGE
    # --------------------------------------------------

    def test_all_climates_and_seasons(self):
        for climate in CLIMATES:
            for season in SEASONS:

                with self.subTest(
                    climate=climate,
                    season=season
                ):
                    available = get_available_weather(
                        season=season,
                        climate=climate
                    )

                    self.assertGreater(
                        len(available),
                        0,
                        f"No weather available for {climate} in {season}"
                    )

    def test_all_climates_generate_weather(self):
        for climate in CLIMATES:

            with self.subTest(climate=climate):
                weather = generate_weather(
                    season="summer",
                    climate=climate
                )

                self.assertIsInstance(weather, dict)

    def test_all_seasons_generate_weather(self):
        for season in SEASONS:

            with self.subTest(season=season):
                weather = generate_weather(
                    season=season,
                    climate="temperate"
                )

                self.assertIsInstance(weather, dict)

    # --------------------------------------------------
    # FILTERING
    # --------------------------------------------------

    def test_season_filtering(self):
        available = get_available_weather(
            season="winter"
        )

        for weather in available:
            self.assertIn("winter", weather["seasons"])

    def test_climate_filtering(self):
        available = get_available_weather(
            climate="desert"
        )

        for weather in available:
            self.assertIn("desert", weather["climates"])

    def test_combined_filtering(self):
        available = get_available_weather(
            season="summer",
            climate="tropical"
        )

        for weather in available:
            self.assertIn("summer", weather["seasons"])
            self.assertIn("tropical", weather["climates"])

    def test_unfiltered_weather(self):
        available = get_available_weather()

        self.assertEqual(
            len(available),
            len(WEATHER_CONDITIONS)
        )

    # --------------------------------------------------
    # INVALID INPUT
    # --------------------------------------------------

    def test_invalid_season(self):
        with self.assertRaises(ValueError):
            generate_weather(season="monsoon")

    def test_invalid_climate(self):
        with self.assertRaises(ValueError):
            generate_weather(climate="underwater")

    def test_invalid_mode(self):
        with self.assertRaises(ValueError):
            generate_weather(mode="invalid")

    # --------------------------------------------------
    # WEATHER DATA INTEGRITY
    # --------------------------------------------------

    def test_weather_entries_have_required_fields(self):
        required_fields = [
            "name",
            "category",
            "intensities",
            "seasons",
            "climates",
            "weight",
            "description"
        ]

        for weather in WEATHER_CONDITIONS:
            for field in required_fields:

                with self.subTest(
                    weather=weather["name"],
                    field=field
                ):
                    self.assertIn(field, weather)

    def test_weather_entries_have_valid_seasons(self):
        for weather in WEATHER_CONDITIONS:
            for season in weather["seasons"]:
                self.assertIn(season, SEASONS)

    def test_weather_entries_have_valid_climates(self):
        for weather in WEATHER_CONDITIONS:
            for climate in weather["climates"]:
                self.assertIn(climate, CLIMATES)

    def test_weather_entries_have_positive_weights(self):
        for weather in WEATHER_CONDITIONS:
            self.assertGreater(weather["weight"], 0)

    def test_weather_entries_have_intensities(self):
        for weather in WEATHER_CONDITIONS:
            self.assertGreater(len(weather["intensities"]), 0)

    # --------------------------------------------------
    # OUTPUT VALIDATION
    # --------------------------------------------------

    def test_generated_intensity_is_valid(self):
        weather = generate_weather(mode="random")

        possible_intensities = [
            intensity
            for entry in WEATHER_CONDITIONS
            if entry["name"] == weather["name"]
            for intensity in entry["intensities"]
        ]

        self.assertIn(
            weather["intensity"],
            possible_intensities
        )

    def test_generated_weather_has_valid_name(self):
        weather = generate_weather(mode="random")

        valid_names = [
            entry["name"]
            for entry in WEATHER_CONDITIONS
        ]

        self.assertIn(weather["name"], valid_names)

    # --------------------------------------------------
    # WEIGHTED SELECTION
    # --------------------------------------------------

    def test_weighted_selection_uses_weights(self):
        with patch(
                "models.weather.weather.random.choices"
        ) as mock_choices:

            mock_choices.return_value = [WEATHER_CONDITIONS[0]]

            generate_weather(mode="random")

            mock_choices.assert_called_once()

            kwargs = mock_choices.call_args.kwargs

            self.assertEqual(
                kwargs["weights"],
                [
                    weather["weight"]
                    for weather in WEATHER_CONDITIONS
                ]
            )

    # --------------------------------------------------
    # RUN ALL TESTS
    # --------------------------------------------------


if __name__ == "__main__":
    unittest.main(verbosity=2)
