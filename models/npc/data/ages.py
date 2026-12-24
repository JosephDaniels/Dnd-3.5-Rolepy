"""Age ranges by race. Full data from original generator."""

AGE_RANGES = {
    "human": {
        "baby": [
            0,
            1
        ],
        "toddler": [
            2,
            3
        ],
        "very young": [
            4,
            6
        ],
        "child": [
            7,
            10
        ],
        "pre-teen": [
            11,
            12
        ],
        "young teen": [
            13,
            15
        ],
        "teen": [
            16,
            18
        ],
        "young adult": [
            19,
            24
        ],
        "adult": [
            25,
            35
        ],
        "middle aged": [
            36,
            49
        ],
        "over the hill": [
            50,
            64
        ],
        "senior": [
            65,
            79
        ],
        "geriatric": [
            80,
            120
        ]
    },
    "half elf": {
        "baby": [
            0,
            3
        ],
        "toddler": [
            4,
            5
        ],
        "very young": [
            6,
            8
        ],
        "child": [
            9,
            12
        ],
        "pre-teen": [
            13,
            16
        ],
        "young teen": [
            17,
            21
        ],
        "teen": [
            22,
            27
        ],
        "young adult": [
            28,
            34
        ],
        "adult": [
            35,
            61
        ],
        "middle aged": [
            62,
            92
        ],
        "over the hill": [
            93,
            124
        ],
        "senior": [
            125,
            184
        ],
        "geriatric": [
            185,
            200
        ]
    },
    "elf": {
        "baby": [
            0,
            5
        ],
        "toddler": [
            6,
            10
        ],
        "very young": [
            11,
            19
        ],
        "child": [
            20,
            29
        ],
        "pre-teen": [
            30,
            39
        ],
        "young teen": [
            40,
            55
        ],
        "teen": [
            56,
            74
        ],
        "young adult": [
            75,
            109
        ],
        "adult": [
            110,
            174
        ],
        "middle aged": [
            175,
            262
        ],
        "over the hill": [
            263,
            349
        ],
        "senior": [
            350,
            449
        ],
        "geriatric": [
            450,
            750
        ]
    },
    "dwarf": {
        "baby": [
            0,
            3
        ],
        "toddler": [
            4,
            7
        ],
        "very young": [
            8,
            12
        ],
        "child": [
            13,
            18
        ],
        "pre-teen": [
            19,
            23
        ],
        "young teen": [
            24,
            28
        ],
        "teen": [
            29,
            33
        ],
        "young adult": [
            34,
            39
        ],
        "adult": [
            40,
            124
        ],
        "middle aged": [
            125,
            187
        ],
        "over the hill": [
            188,
            249
        ],
        "senior": [
            250,
            349
        ],
        "geriatric": [
            350,
            450
        ]
    },
    "half orc": {
        "baby": [
            0,
            1
        ],
        "toddler": [
            2,
            3
        ],
        "very young": [
            4,
            6
        ],
        "child": [
            7,
            9
        ],
        "pre-teen": [
            10,
            11
        ],
        "young teen": [
            12,
            14
        ],
        "teen": [
            15,
            17
        ],
        "young adult": [
            18,
            19
        ],
        "adult": [
            20,
            29
        ],
        "middle aged": [
            30,
            44
        ],
        "over the hill": [
            45,
            59
        ],
        "senior": [
            60,
            79
        ],
        "geriatric": [
            80,
            90
        ]
    },
    "gnome": {
        "baby": [
            0,
            2
        ],
        "toddler": [
            3,
            6
        ],
        "very young": [
            7,
            10
        ],
        "child": [
            11,
            14
        ],
        "pre-teen": [
            15,
            19
        ],
        "young teen": [
            20,
            24
        ],
        "teen": [
            25,
            31
        ],
        "young adult": [
            32,
            39
        ],
        "adult": [
            40,
            99
        ],
        "middle aged": [
            100,
            149
        ],
        "over the hill": [
            150,
            199
        ],
        "senior": [
            200,
            299
        ],
        "geriatric": [
            300,
            400
        ]
    },
    "halfling": {
        "baby": [
            0,
            2
        ],
        "toddler": [
            3,
            5
        ],
        "very young": [
            6,
            8
        ],
        "child": [
            9,
            11
        ],
        "pre-teen": [
            12,
            14
        ],
        "young teen": [
            15,
            18
        ],
        "teen": [
            19,
            23
        ],
        "young adult": [
            24,
            29
        ],
        "adult": [
            30,
            49
        ],
        "middle aged": [
            50,
            74
        ],
        "over the hill": [
            75,
            99
        ],
        "senior": [
            100,
            149
        ],
        "geriatric": [
            150,
            175
        ]
    }
}

AGES = [
    "very young",
    "baby",
    "toddler",
    "child",
    "geriatric",
    "senior",
    "middle aged",
    "adult",
    "young",
    "teenaged",
    "rickety old",
    "retired"
]


def get_age_category(race: str, age: int) -> str:
    """Return the age category for a given race and numeric age."""
    key = race.lower().replace("-", " ")
    ranges = AGE_RANGES.get(key, AGE_RANGES.get("human", {}))
    for category, bounds in ranges.items():
        if isinstance(bounds, (list, tuple)) and len(bounds) == 2:
            low, high = bounds
            if low <= age <= high:
                return category
    return "adult"
