"""Transient flourishes -- purely cosmetic, no gameplay state.

``aura_glow``     the soft halo behind the button
``gain_text``     one floating "+aura" number
``gain_emitter``  coalesces fast clicks into readable pop-ups and owns their lifecycle
"""
from aura_clicker.effects.aura_glow import AuraGlow
from aura_clicker.effects.gain_emitter import GainEmitter
from aura_clicker.effects.gain_text import GainText

__all__ = ["AuraGlow", "GainEmitter", "GainText"]
