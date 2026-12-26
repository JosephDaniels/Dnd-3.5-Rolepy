
"""
WorldClock: the in-game clock for the zombie survival simulation.

Responsibilities:
- Store the current in-game datetime.
- Advance in-game time by a requested duration.
- Provide a predictable API for other systems.

Example:
    from datetime import datetime
    from models.world.world_clock import WorldClock

    clock = WorldClock(start_time=datetime(2026, 1, 1, 8, 0))
    clock.advance(seconds=6)
    print(clock.current_time)
"""

from datetime import datetime, timedelta
import math


class WorldClock:
    """A standalone, manually advanced in-game clock."""

    DEFAULT_START_TIME = datetime(2026, 1, 1, 8, 0, 0)

    def __init__(self, start_time=None):
        """
        Create a world clock.

        Args:
            start_time (datetime, optional): Initial in-game date and time.
                If omitted, DEFAULT_START_TIME is used.

        Raises:
            TypeError: If start_time is not a datetime.
        """
        if start_time is None:
            start_time = self.DEFAULT_START_TIME

        if not isinstance(start_time, datetime):
            raise TypeError("start_time must be a datetime instance.")

        self._current_time = start_time

    @property
    def current_time(self):
        """Return the current in-game datetime."""
        return self._current_time

    def advance(self, seconds):
        """
        Advance the clock by a number of seconds.

        Args:
            seconds (int | float): Number of in-game seconds to advance.

        Returns:
            datetime: The updated in-game datetime.

        Raises:
            TypeError: If seconds is not a real number.
            ValueError: If seconds is negative, infinite, or NaN.
        """
        if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
            raise TypeError("seconds must be an int or float.")

        if not math.isfinite(seconds) or seconds < 0:
            raise ValueError("seconds must be a finite, non-negative number.")

        self._current_time += timedelta(seconds=seconds)
        return self._current_time

    def advance_minutes(self, minutes):
        """Advance the clock by a number of minutes."""
        self._validate_unit(minutes, "minutes")
        return self.advance(minutes * 60)

    def advance_hours(self, hours):
        """Advance the clock by a number of hours."""
        self._validate_unit(hours, "hours")
        return self.advance(hours * 60 * 60)

    def advance_days(self, days):
        """Advance the clock by a number of days."""
        self._validate_unit(days, "days")
        return self.advance(days * 24 * 60 * 60)

    @staticmethod
    def _validate_unit(value, unit_name):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{unit_name} must be an int or float.")
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"{unit_name} must be finite and non-negative.")

    def time_since(self, earlier_time):
        """
        Return the duration between an earlier datetime and the current time.

        This does not change the clock.
        """
        if not isinstance(earlier_time, datetime):
            raise TypeError("earlier_time must be a datetime instance.")

        difference = self._current_time - earlier_time
        if difference < timedelta(0):
            raise ValueError("earlier_time cannot be later than current_time.")

        return difference

    def reset(self, start_time=None):
        """
        Reset the clock to a supplied datetime or the default start time.

        This changes only the clock. It does not affect any other game system.
        """
        if start_time is None:
            start_time = self.DEFAULT_START_TIME

        if not isinstance(start_time, datetime):
            raise TypeError("start_time must be a datetime instance.")

        self._current_time = start_time
        return self._current_time
