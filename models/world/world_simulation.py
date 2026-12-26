"""
WorldSimulation: the minimal owner of the running world simulation.

Responsibilities:
- Own the WorldClock.
- Expose the current in-game time.
- Advance in-game time when explicitly instructed.
- Track whether the simulation is running or paused.

This module does not simulate characters, locations, weather, events,
journals, or other world systems. Those concerns will be added separately.
"""

from datetime import datetime

from .world_clock import WorldClock


class WorldSimulation:
    """Minimal simulation coordinator built around a WorldClock."""

    def __init__(self, start_time=None):
        """
        Create a new simulation.

        Args:
            start_time (datetime, optional): Initial in-game datetime.
                Passed directly to WorldClock.
        """
        self.clock = WorldClock(start_time=start_time)
        self._is_running = False

    @property
    def current_time(self):
        """Current in-game datetime."""
        return self.clock.current_time

    @property
    def is_running(self):
        """Whether the simulation is currently marked as running."""
        return self._is_running
