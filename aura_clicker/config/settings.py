"""Tunable constants for Aura Clicker.

Everything you'd want to tweak lives here. Nothing in this file has side effects,
so it is safe to import from anywhere.
"""
import math

# --- window ----------------------------------------------------------------
SCENE_WIDTH = 900              # width of the original click scene; button/HUD
                                # centre on this, not on the full WINDOW_SIZE
SHOP_PANEL_WIDTH = 320
WINDOW_SIZE = (SCENE_WIDTH + SHOP_PANEL_WIDTH, 640)
WINDOW_TITLE = "Aura Clicker"
FPS = 60                       # motion is dt-based, so this is only a cap
BACKGROUND_TOP = (26, 17, 46)     # deep violet
BACKGROUND_BOTTOM = (7, 5, 14)    # nearly black

# --- the "six seven" button ----------------------------------------------
BUTTON_CENTER_Y = 0.58         # fraction of the window height
BUTTON_RADIUS = 132
BUTTON_BODY = (30, 22, 52)
BUTTON_BODY_HOVER = (44, 33, 74)
BUTTON_RIM = (123, 92, 194)
BUTTON_RIM_HOT = (206, 178, 255)   # rim colour at full energy
BUTTON_RIM_WIDTH = 6
BUTTON_RIM_WIDTH_HOT = 11          # rim width at full energy

DIGIT_COLOR = (244, 240, 255)
DIGIT_FONT_SIZE = 140
DIGIT_SPREAD = 78              # px from the button centre to each digit's centre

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
GLOW_RADIUS = 225
GLOW_IDLE_ALPHA = 40          # peak alpha of the halo at rest
GLOW_ACTIVE_ALPHA = 104       # peak alpha of the halo while clicking
GLOW_BREATH_HZ = 0.22

# --- floating "+aura" numbers ---------------------------------------
GAIN_TEXT_COLOR = (151, 255, 191)
GAIN_TEXT_FONT_SIZE = 34
GAIN_TEXT_INTERVAL = 0.11     # min seconds between pop-ups (fast clicks accumulate)
GAIN_TEXT_LIFETIME = 0.7      # s
GAIN_TEXT_RISE = 104          # px/s upward
GAIN_TEXT_DRIFT = 30          # px/s of random horizontal drift

# --- HUD -------------------------------------------------------------
HUD_COLOR = (238, 234, 250)
HUD_DIM = (150, 140, 178)
AURA_FONT_SIZE = 60
LABEL_FONT_SIZE = 21
AURA_POP_DECAY_TIME = 0.22
AURA_POP_SCALE = 0.16         # how much the counter swells on a gain

# --- gameplay ------------------------------------------------------
AURA_PER_CLICK = 1

# --- shop panel (tab bar + rows) --------------------------------------
SHOP_PANEL_X = SCENE_WIDTH
SHOP_PANEL_MARGIN = 14
SHOP_PANEL_BG = (18, 13, 32)
SHOP_PANEL_BORDER = (60, 46, 92)
SHOP_TITLE_FONT_SIZE = 24
SHOP_NAME_FONT_SIZE = 15
SHOP_DETAIL_FONT_SIZE = 14
SHOP_ROW_HEIGHT = 50
SHOP_ROW_GAP = 4
SHOP_ROW_AFFORDABLE_BG = (44, 33, 74)
SHOP_ROW_AFFORDABLE_TEXT = (238, 234, 250)
SHOP_ROW_UNAFFORDABLE_BG = (26, 20, 42)
SHOP_ROW_UNAFFORDABLE_TEXT = (110, 100, 134)
SHOP_ROW_OWNED_BG = (24, 46, 38)          # muted green: fully bought / maxed row
SHOP_ROW_OWNED_TEXT = (150, 200, 178)
SHOP_ROW_FLASH_COLOR = (151, 255, 191)
SHOP_FLASH_DECAY_TIME = 0.35

# --- shop tab bar --------------------------------------------------------
SHOP_TAB_BAR_HEIGHT = 34
SHOP_TAB_FONT_SIZE = 12
SHOP_TAB_BG = (26, 20, 42)                # matches SHOP_ROW_UNAFFORDABLE_BG family
SHOP_TAB_ACTIVE_BG = (44, 33, 74)         # matches SHOP_ROW_AFFORDABLE_BG
SHOP_TAB_TEXT = (150, 140, 178)           # matches HUD_DIM
SHOP_TAB_ACTIVE_TEXT = (238, 234, 250)    # matches HUD_COLOR
SHOP_TAB_ACTIVE_UNDERLINE = (150, 98, 240)  # GLOW_COLOR, purple accent underline

SHOP_ROW_TOP = 56 + SHOP_TAB_BAR_HEIGHT   # rows start below title + tab bar
SHOP_SCROLL_STEP = 3 * SHOP_ROW_HEIGHT    # px scrolled per mouse-wheel notch
SHOP_SCROLLBAR_WIDTH = 4

# --- save / persistence -------------------------------------------------
SAVE_PATH = "savegame.json"
SAVE_INTERVAL_SECONDS = 30.0

# --- npc mode / offline earnings ----------------------------------------
NPC_WELCOME_BACK_MAX_OFFLINE_SECONDS = 30 * 24 * 3600   # cap absurd clock-skew credits
