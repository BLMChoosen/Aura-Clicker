"""Owns the pool of floating "+aura" numbers.

Fast clicks are coalesced into one "+N" pop-up instead of an unreadable stack:
:meth:`add` just accumulates, and :meth:`update` spawns at most one
:class:`~aura_clicker.effects.gain_text.GainText` every ``GAIN_TEXT_INTERVAL``.
"""
from aura_clicker.config import settings as cfg
from aura_clicker.effects.gain_text import GainText
from aura_clicker.utils import load_font


class GainEmitter:
    def __init__(self, anchor, font=None):
        self.anchor = anchor
        self._font = font or load_font(cfg.GAIN_TEXT_FONT_SIZE)
        self._items = []
        self._pending = 0
        self._pending_pos = None
        self._timer = 0.0

    def add(self, amount, pos=None):
        """Queue ``amount`` of aura to show. It may merge with a pending pop-up."""
        self._pending += amount
        if pos is not None:
            self._pending_pos = pos

    def update(self, dt):
        self._timer = max(0.0, self._timer - dt)
        if self._pending and self._timer == 0.0:
            spawn_pos = self._pending_pos if self._pending_pos is not None else self.anchor
            self._items.append(GainText(spawn_pos, self._pending, self._font))
            self._pending = 0
            self._pending_pos = None
            self._timer = cfg.GAIN_TEXT_INTERVAL

        for g in self._items:
            g.update(dt)
        self._items = [g for g in self._items if not g.done]

    def draw(self, surface):
        for g in self._items:
            g.draw(surface)

    @property
    def items(self):
        """Live pop-ups (read-only view, handy for tests)."""
        return tuple(self._items)
