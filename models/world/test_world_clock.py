from datetime import datetime
from models.world.world_clock import WorldClock

clock = WorldClock(
    start_time=datetime(2026, 1, 1, 8, 0)
)

clock.advance(seconds=6)
print(clock.current_time)

clock.advance_hours(2)
print(clock.current_time)