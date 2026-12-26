
CLIMATES = [
    "temperate",
    "tropical",
    "arid",
    "desert",
    "mediterranean",
    "continental",
    "polar",
    "alpine"
]

SEASONS = [
    "spring",
    "summer",
    "autumn",
    "winter"
]


# --------------------------------------------------
# SEASONAL TEMPERATURE RANGES (CELSIUS)
# --------------------------------------------------

CLIMATE_TEMPERATURES = {
    "temperate": {
        "spring": (8, 20),
        "summer": (18, 30),
        "autumn": (5, 18),
        "winter": (-5, 10)
    },
    "tropical": {
        "spring": (22, 32),
        "summer": (25, 35),
        "autumn": (22, 32),
        "winter": (20, 30)
    },
    "arid": {
        "spring": (20, 35),
        "summer": (30, 42),
        "autumn": (18, 32),
        "winter": (5, 20)
    },
    "desert": {
        "spring": (22, 38),
        "summer": (32, 45),
        "autumn": (18, 35),
        "winter": (0, 20)
    },
    "mediterranean": {
        "spring": (15, 25),
        "summer": (25, 35),
        "autumn": (12, 23),
        "winter": (5, 15)
    },
    "continental": {
        "spring": (5, 18),
        "summer": (20, 32),
        "autumn": (0, 15),
        "winter": (-20, 5)
    },
    "polar": {
        "spring": (-20, -5),
        "summer": (0, 10),
        "autumn": (-25, -10),
        "winter": (-40, -15)
    },
    "alpine": {
        "spring": (-5, 10),
        "summer": (10, 22),
        "autumn": (-5, 10),
        "winter": (-20, 0)
    }
}


# --------------------------------------------------
# WEATHER TRANSITIONS
# --------------------------------------------------

# These weights influence what weather can follow
# the current weather category.

WEATHER_TRANSITIONS = {
    "clear": {
        "clear": 10,
        "cloud": 7,
        "wind": 3,
        "rain": 2,
        "storm": 1,
        "snow": 1,
        "atmospheric": 2
    },

    "cloud": {
        "clear": 5,
        "cloud": 8,
        "rain": 6,
        "storm": 2,
        "snow": 2,
        "wind": 4,
        "atmospheric": 3
    },

    "rain": {
        "rain": 9,
        "cloud": 6,
        "storm": 3,
        "clear": 3,
        "wind": 3,
        "snow": 1,
        "ice": 1,
        "atmospheric": 2
    },

    "storm": {
        "storm": 5,
        "rain": 8,
        "cloud": 7,
        "wind": 5,
        "clear": 1,
        "snow": 1
    },

    "snow": {
        "snow": 9,
        "cloud": 6,
        "wind": 4,
        "clear": 3,
        "ice": 3,
        "storm": 1
    },

    "ice": {
        "ice": 6,
        "snow": 6,
        "cloud": 5,
        "rain": 2,
        "clear": 3,
        "wind": 3
    },

    "wind": {
        "wind": 7,
        "cloud": 6,
        "clear": 5,
        "rain": 3,
        "storm": 2,
        "snow": 2,
        "atmospheric": 3
    },

    "atmospheric": {
        "atmospheric": 6,
        "clear": 4,
        "cloud": 6,
        "wind": 5,
        "rain": 3
    },

    "temperature": {
        "clear": 7,
        "cloud": 5,
        "wind": 3,
        "rain": 2,
        "atmospheric": 3
    }
}


# --------------------------------------------------
# WEATHER TEMPERATURE MODIFIERS
# --------------------------------------------------

WEATHER_TEMPERATURE_MODIFIERS = {
    "clear": 2,
    "cloud": 0,
    "rain": -2,
    "storm": -3,
    "snow": -5,
    "ice": -5,
    "wind": -2,
    "atmospheric": -1,
    "temperature": 5
}



WEATHER_CONDITIONS = [

    # CLEAR WEATHER

    {
        "name": "Clear Skies",
        "category": "clear",
        "intensities": ["Normal"],
        "seasons": ["spring", "summer", "autumn", "winter"],
        "climates": ["temperate", "tropical", "arid", "desert",
                     "mediterranean", "continental", "polar", "alpine"],
        "weight": 10,
        "description": "The sky is clear and visibility is excellent."
    },

    {
        "name": "Partly Cloudy",
        "category": "clear",
        "intensities": ["Light", "Moderate"],
        "seasons": ["spring", "summer", "autumn", "winter"],
        "climates": ["temperate", "tropical", "arid", "desert",
                     "mediterranean", "continental", "alpine"],
        "weight": 8,
        "description": "Scattered clouds drift across the sky."
    },

    {
        "name": "Overcast",
        "category": "cloud",
        "intensities": ["Light", "Moderate"],
        "seasons": ["spring", "summer", "autumn", "winter"],
        "climates": ["temperate", "tropical", "continental",
                     "mediterranean", "alpine"],
        "weight": 7,
        "description": "Thick clouds blanket the sky, obscuring the sun."
    },


    # RAIN

    {
        "name": "Drizzle",
        "category": "rain",
        "intensities": ["Light", "Moderate"],
        "seasons": ["spring", "summer", "autumn"],
        "climates": ["temperate", "tropical", "mediterranean", "continental"],
        "weight": 7,
        "description": "A fine drizzle falls from the clouds."
    },

    {
        "name": "Rain",
        "category": "rain",
        "intensities": ["Light", "Moderate", "Heavy"],
        "seasons": ["spring", "summer", "autumn", "winter"],
        "climates": ["temperate", "tropical", "mediterranean", "continental"],
        "weight": 6,
        "description": "Rain falls steadily across the surrounding landscape."
    },

    {
        "name": "Heavy Rain",
        "category": "rain",
        "intensities": ["Heavy", "Severe"],
        "seasons": ["spring", "summer", "autumn"],
        "climates": ["temperate", "tropical", "continental"],
        "weight": 3,
        "description": "Heavy rainfall makes travel difficult and reduces visibility."
    },

    {
        "name": "Thunderstorm",
        "category": "storm",
        "intensities": ["Moderate", "Heavy", "Severe"],
        "seasons": ["spring", "summer", "autumn"],
        "climates": ["temperate", "tropical", "continental"],
        "weight": 3,
        "description": "Thunder rumbles overhead as lightning illuminates the sky."
    },


    # SNOW AND ICE

    {
        "name": "Light Snow",
        "category": "snow",
        "intensities": ["Light", "Moderate"],
        "seasons": ["winter", "autumn"],
        "climates": ["temperate", "continental", "polar", "alpine"],
        "weight": 6,
        "description": "Light snowflakes drift gently through the air."
    },

    {
        "name": "Heavy Snow",
        "category": "snow",
        "intensities": ["Heavy", "Severe"],
        "seasons": ["winter"],
        "climates": ["continental", "polar", "alpine"],
        "weight": 3,
        "description": "Heavy snowfall blankets the landscape."
    },

    {
        "name": "Blizzard",
        "category": "snow",
        "intensities": ["Extreme"],
        "seasons": ["winter"],
        "climates": ["polar", "alpine", "continental"],
        "weight": 1,
        "description": "Violent winds drive snow through the air, severely limiting visibility."
    },

    {
        "name": "Freezing Rain",
        "category": "ice",
        "intensities": ["Moderate", "Heavy"],
        "seasons": ["winter"],
        "climates": ["temperate", "continental"],
        "weight": 2,
        "description": "Rain freezes on contact, coating exposed surfaces in ice."
    },


    # WIND

    {
        "name": "Light Breeze",
        "category": "wind",
        "intensities": ["Light"],
        "seasons": ["spring", "summer", "autumn", "winter"],
        "climates": ["temperate", "tropical", "arid", "desert",
                     "mediterranean", "continental", "polar", "alpine"],
        "weight": 8,
        "description": "A gentle breeze moves through the surrounding area."
    },

    {
        "name": "Strong Winds",
        "category": "wind",
        "intensities": ["Heavy"],
        "seasons": ["spring", "autumn", "winter"],
        "climates": ["temperate", "continental", "arid", "alpine"],
        "weight": 3,
        "description": "Strong winds sweep across the landscape."
    },


    # ATMOSPHERIC CONDITIONS

    {
        "name": "Fog",
        "category": "atmospheric",
        "intensities": ["Light", "Moderate", "Dense"],
        "seasons": ["spring", "autumn", "winter"],
        "climates": ["temperate", "continental", "alpine"],
        "weight": 4,
        "description": "Fog settles over the landscape, reducing visibility."
    },

    {
        "name": "Heatwave",
        "category": "temperature",
        "intensities": ["Heavy", "Extreme"],
        "seasons": ["summer"],
        "climates": ["arid", "desert", "mediterranean", "continental"],
        "weight": 2,
        "description": "Oppressive heat settles over the region."
    },

    {
        "name": "Dust Storm",
        "category": "atmospheric",
        "intensities": ["Moderate", "Heavy", "Severe"],
        "seasons": ["spring", "summer"],
        "climates": ["arid", "desert"],
        "weight": 3,
        "description": "Strong winds carry dust and sand through the air."
    }
]
