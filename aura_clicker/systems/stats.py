"""General statistics and lifetime metrics.

Tracks lifetime gameplay numbers that persist across prestige resets:
- total_clicks: historical manual clicks
- total_aura_earned: lifetime total aura earned (manual, passive, offline)
- time_played_seconds: active game time in seconds
"""


class Stats:
    def __init__(self, total_clicks=0, total_aura_earned=0, time_played_seconds=0.0):
        self.total_clicks = int(total_clicks)
        self.total_aura_earned = int(total_aura_earned)
        self.time_played_seconds = float(time_played_seconds)

    def add_click(self):
        """Record one manual click."""
        self.total_clicks += 1

    def add_aura(self, amount):
        """Record newly earned aura. Only positive amounts contribute."""
        if amount > 0:
            self.total_aura_earned += int(amount)

    def update(self, dt):
        """Advance time played."""
        if dt > 0:
            self.time_played_seconds += dt
