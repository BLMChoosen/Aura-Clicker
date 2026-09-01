"""Tunable constants for Aura Clicker.

Everything you'd want to tweak lives here. Nothing in this file has side effects,
so it is safe to import from anywhere.
"""
import math

# --- window ----------------------------------------------------------------
WINDOW_SIZE = (900, 640)
WINDOW_TITLE = "Aura Clicker"
FPS = 60                       # motion is dt-based, so this is only a cap
BACKGROUND_TOP = (26, 17, 46)     # deep violet
BACKGROUND_BOTTOM = (7, 5, 14)    # nearly black

# --- the "six seven" button ----------------------------------------------
BUTTON_CENTER_Y = 0.58         # fraction of the window height
BUTTON_RADIUS = 132
BUTTON_BODY = (40, 30, 70)
BUTTON_BODY_HOVER = (54, 41, 94)
BUTTON_RIM = (129, 97, 201)
BUTTON_RIM_WIDTH = 6

DIGIT_COLOR = (244, 240, 255)
DIGIT_FONT_SIZE = 132
DIGIT_SPREAD = 74              # px from the button centre to each digit's centre

# --- the bob animation (the important part) -------------------------------
# The two digits ride ONE sine wave. Its phase is driven purely by an ever-
# increasing clock (SixSevenButton.anim_time), so a click can never rewind it.
# Clicking only tops up the wave's *amplitude* (via `energy`), which is why the
# motion stays continuous no matter how fast you click.
BOB_HZ = 1.5                   # bob cycles per second at full energy
BOB_AMPLITUDE = 24             # px of vertical travel at full energy
BOB_ROTATION = 7.0            # deg of counter-rotation at full energy (scale-pan feel)
BOB_PHASE_SIX = 0.0           # the "6" leads
BOB_PHASE_SEVEN = math.pi     # the "7" is exactly half a cycle behind -> opposition
ENERGY_DECAY_TIME = 0.85      # s for a single click's charge to bleed back to 0
ENERGY_SMOOTH_TAU = 0.09      # s; how softly the amplitude eases in and out

# --- per-click press feedback (separate from the bob) --------------------
PRESS_DECAY_TIME = 0.16
PRESS_SQUASH = 0.09           # fraction the button flattens on a press

# --- aura glow ---------------------------------------------------------
GLOW_COLOR = (150, 98, 240)
GLOW_RADIUS = 240
GLOW_IDLE_ALPHA = 42
GLOW_ACTIVE_ALPHA = 180
GLOW_BREATH_HZ = 0.22

# --- floating "+aura" numbers ---------------------------------------
GAIN_TEXT_COLOR = (151, 255, 191)
GAIN_TEXT_FONT_SIZE = 32
GAIN_TEXT_LIFETIME = 0.9      # s
GAIN_TEXT_RISE = 80           # px/s upward
GAIN_TEXT_DRIFT = 26          # px/s of random horizontal drift

# --- HUD -------------------------------------------------------------
HUD_COLOR = (238, 234, 250)
HUD_DIM = (150, 140, 178)
AURA_FONT_SIZE = 60
LABEL_FONT_SIZE = 21
AURA_POP_DECAY_TIME = 0.22
AURA_POP_SCALE = 0.16         # how much the counter swells on a gain

# --- gameplay ------------------------------------------------------
AURA_PER_CLICK = 1
