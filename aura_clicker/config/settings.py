"""Tunable constants for Aura Clicker.

Everything you'd want to tweak lives here. Nothing in this file has side effects,
so it is safe to import from anywhere.
"""
import math

# --- window ----------------------------------------------------------------
SCENE_WIDTH = 720              # width of the original click scene; button/HUD
                                # centre on this, not on the full WINDOW_SIZE
COLLECTION_PANEL_WIDTH = 260
SHOP_PANEL_WIDTH = 260
WINDOW_SIZE = (SCENE_WIDTH + COLLECTION_PANEL_WIDTH + SHOP_PANEL_WIDTH, 640)
WINDOW_TITLE = "Aura Clicker"
FPS = 60                       # motion is dt-based, so this is only a cap
BACKGROUND_TOP = (120, 214, 255)     # bright sky cyan
BACKGROUND_BOTTOM = (60, 160, 235)   # deeper sky blue

# --- "brainrot mobile game" theme: outlines, text, bevel buttons ----------
OUTLINE_COLOR = (20, 12, 40)          # thick "cartoon ink" outline on everything
OUTLINE_WIDTH = 4
TEXT_OUTLINE_COLOR = (30, 15, 55)     # dark outline behind bold white UI text

# panels are dark violet cards (Aura Battles style), not flat white -- keeps
# the saturated accent colours from looking washed-out sitting on them
PANEL_BG_DARK = (32, 20, 58)
PANEL_BG_DARK_ALT = (42, 28, 72)      # alt row stripe
PANEL_BORDER = (150, 90, 230)         # bright purple trim around panels

BEVEL_SHADOW_OFFSET = 5      # px the bottom-shadow rect is offset down
BEVEL_BORDER_RADIUS = 12
TEXT_SHADOW_OFFSET = (2, 2)

# saturated accent colours, each with a darker "shadow" shade for the bevel
ACCENT_MAGENTA = (235, 45, 185)
ACCENT_MAGENTA_SHADOW = (150, 15, 115)
ACCENT_PURPLE = (150, 70, 240)
ACCENT_PURPLE_SHADOW = (90, 35, 160)
ACCENT_ORANGE = (255, 140, 20)
ACCENT_ORANGE_SHADOW = (185, 90, 5)
ACCENT_BLUE = (35, 150, 255)
ACCENT_BLUE_SHADOW = (10, 90, 175)
ACCENT_GREEN = (55, 210, 95)
ACCENT_GREEN_SHADOW = (20, 140, 55)
ACCENT_YELLOW = (255, 215, 30)
ACCENT_YELLOW_SHADOW = (195, 155, 5)
ACCENT_RED = (240, 55, 65)
ACCENT_RED_SHADOW = (160, 15, 25)

# --- the "six seven" button ----------------------------------------------
BUTTON_CENTER_Y = 0.58         # fraction of the window height
BUTTON_RADIUS = 132
BUTTON_BODY = ACCENT_MAGENTA
BUTTON_BODY_HOVER = (240, 110, 210)
BUTTON_RIM = OUTLINE_COLOR
BUTTON_RIM_HOT = (255, 235, 80)    # rim colour at full energy
BUTTON_RIM_WIDTH = 6
BUTTON_RIM_WIDTH_HOT = 11          # rim width at full energy

DIGIT_COLOR = (255, 255, 255)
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
GLOW_COLOR = ACCENT_YELLOW
GLOW_RADIUS = 225
GLOW_IDLE_ALPHA = 40          # peak alpha of the halo at rest
GLOW_ACTIVE_ALPHA = 104       # peak alpha of the halo while clicking
GLOW_BREATH_HZ = 0.22

# --- floating "+aura" numbers ---------------------------------------
GAIN_TEXT_COLOR = (70, 230, 110)
GAIN_TEXT_FONT_SIZE = 34
GAIN_TEXT_INTERVAL = 0.11     # min seconds between pop-ups (fast clicks accumulate)
GAIN_TEXT_LIFETIME = 0.7      # s
GAIN_TEXT_RISE = 104          # px/s upward
GAIN_TEXT_DRIFT = 30          # px/s of random horizontal drift

# --- HUD -------------------------------------------------------------
HUD_COLOR = (255, 255, 255)
HUD_DIM = (20, 60, 90)
AURA_FONT_SIZE = 60
LABEL_FONT_SIZE = 21
AURA_POP_DECAY_TIME = 0.22
AURA_POP_SCALE = 0.16         # how much the counter swells on a gain

# --- gameplay ------------------------------------------------------
AURA_PER_CLICK = 1

# --- Ohio special event ("in Ohio" / Abacatudo) ----------------------
OHIO_BUFF_DURATION = 120.0       # 2 minutes of double clicks
OHIO_CLICK_MULTIPLIER = 2.0      # 2x click yield
OHIO_COOLDOWN_MIN = 180.0        # 3 minutes min cooldown
OHIO_COOLDOWN_MAX = 300.0        # 5 minutes max cooldown
OHIO_SPAWN_LIFETIME = 25.0       # seconds Abacatudo stays on screen before despawning
OHIO_ABACATUDO_SIZE = (96, 120)  # width, height
OHIO_MUSIC_FILE = "down_in_ohio.mp3"

# --- collection panel (brainrot sprite strips) --------------------------
COLLECTION_PANEL_X = SCENE_WIDTH
COLLECTION_PANEL_BG = PANEL_BG_DARK
COLLECTION_PANEL_BG_ALT = PANEL_BG_DARK_ALT
COLLECTION_PANEL_BORDER = PANEL_BORDER
COLLECTION_TITLE_FONT_SIZE = 22
COLLECTION_TITLE_TEXT = (255, 255, 255)
COLLECTION_NAME_FONT_SIZE = 15
COLLECTION_NAME_TEXT = (235, 225, 255)
COLLECTION_ROW_HEIGHT = 92
COLLECTION_ROW_GAP = 8
COLLECTION_ROW_PADDING = 10
COLLECTION_TILE_SIZE = 28
COLLECTION_TILE_GAP = 4
COLLECTION_TILE_MAX_PER_ROW = 7
COLLECTION_TILE_LETTER_FONT_SIZE = 15
COLLECTION_SCROLLBAR_WIDTH = 5
COLLECTION_TITLE_BAR_HEIGHT = 44
COLLECTION_ROW_TOP = COLLECTION_TITLE_BAR_HEIGHT
COLLECTION_SCROLL_STEP = 3 * COLLECTION_ROW_HEIGHT
# one fixed colour per generator (indexed by position in GENERATOR_DEFS)
COLLECTION_TILE_PALETTE = (
    ACCENT_MAGENTA, ACCENT_PURPLE, ACCENT_ORANGE, ACCENT_BLUE,
    ACCENT_GREEN, ACCENT_YELLOW, ACCENT_RED,
    (30, 210, 210), (255, 120, 190), (170, 130, 60),
)

# --- shop panel (tab bar + rows) --------------------------------------
SHOP_PANEL_X = COLLECTION_PANEL_X + COLLECTION_PANEL_WIDTH
SHOP_PANEL_MARGIN = 14
SHOP_PANEL_BG = PANEL_BG_DARK
SHOP_PANEL_BORDER = PANEL_BORDER
SHOP_TITLE_FONT_SIZE = 24
SHOP_NAME_FONT_SIZE = 15
SHOP_DETAIL_FONT_SIZE = 14
SHOP_ROW_HEIGHT = 50
SHOP_ROW_GAP = 4
SHOP_ROW_AFFORDABLE_BG = ACCENT_BLUE
SHOP_ROW_AFFORDABLE_SHADOW = ACCENT_BLUE_SHADOW
SHOP_ROW_AFFORDABLE_TEXT = (255, 255, 255)
SHOP_ROW_UNAFFORDABLE_BG = (60, 50, 90)
SHOP_ROW_UNAFFORDABLE_SHADOW = (40, 32, 65)
SHOP_ROW_UNAFFORDABLE_TEXT = (165, 155, 190)
SHOP_ROW_OWNED_BG = ACCENT_GREEN            # fully bought / maxed row
SHOP_ROW_OWNED_SHADOW = ACCENT_GREEN_SHADOW
SHOP_ROW_OWNED_TEXT = (255, 255, 255)
SHOP_ROW_FLASH_COLOR = ACCENT_YELLOW
SHOP_FLASH_DECAY_TIME = 0.35

# --- shop tab bar --------------------------------------------------------
SHOP_TAB_BAR_HEIGHT = 34
SHOP_TAB_FONT_SIZE = 12
SHOP_TAB_BG = (48, 34, 78)
SHOP_TAB_ACTIVE_BG = ACCENT_ORANGE
SHOP_TAB_TEXT = (180, 170, 205)
SHOP_TAB_ACTIVE_TEXT = (255, 255, 255)
SHOP_TAB_ACTIVE_UNDERLINE = ACCENT_YELLOW

SHOP_ROW_TOP = 56 + SHOP_TAB_BAR_HEIGHT   # rows start below title + tab bar
SHOP_SCROLL_STEP = 3 * SHOP_ROW_HEIGHT    # px scrolled per mouse-wheel notch
SHOP_SCROLLBAR_WIDTH = 4

# --- save / persistence -------------------------------------------------
DB_PATH = "aura_clicker.db"
SAVE_SLOT_COUNT = 4
SAVE_INTERVAL_SECONDS = 30.0

# --- npc mode / offline earnings ----------------------------------------
NPC_WELCOME_BACK_MAX_OFFLINE_SECONDS = 30 * 24 * 3600   # cap absurd clock-skew credits

# --- audio settings --------------------------------------------------
DEFAULT_MUSIC_VOLUME = 0.6
DEFAULT_SFX_VOLUME = 0.8

# --- menu screens (main menu / slots / settings / ranking) -------------
MENU_TITLE_FONT_SIZE = 64
MENU_SUBTITLE_FONT_SIZE = LABEL_FONT_SIZE
MENU_BUTTON_FONT_SIZE = 26
MENU_BUTTON_WIDTH = 320
MENU_BUTTON_HEIGHT = 56
MENU_BUTTON_GAP = 18
MENU_BUTTON_BG = ACCENT_PURPLE
MENU_BUTTON_SHADOW = ACCENT_PURPLE_SHADOW
MENU_BUTTON_BG_HOVER = (170, 110, 245)
MENU_BUTTON_TEXT = (255, 255, 255)
MENU_BUTTON_BORDER = OUTLINE_COLOR
MENU_BACK_BUTTON_SIZE = (120, 40)

SLOT_CARD_WIDTH = 480
SLOT_CARD_HEIGHT = 100
SLOT_CARD_GAP = 20
SLOT_CARD_BG = ACCENT_BLUE
SLOT_CARD_SHADOW = ACCENT_BLUE_SHADOW
SLOT_CARD_EMPTY_BG = (225, 225, 225)
SLOT_CARD_EMPTY_SHADOW = (180, 180, 180)
SLOT_DELETE_SIZE = 26

SLIDER_WIDTH = 360
SLIDER_HEIGHT = 8
SLIDER_HANDLE_RADIUS = 12
SLIDER_GAP = 100

# --- welcome back screen (offline progress summary) ---------------------
WELCOME_BACK_TITLE_FONT_SIZE = 44
WELCOME_BACK_SUBTITLE_FONT_SIZE = 22
WELCOME_BACK_AMOUNT_FONT_SIZE = 48
WELCOME_BACK_LABEL_FONT_SIZE = LABEL_FONT_SIZE
WELCOME_BACK_CARD_WIDTH = 460
WELCOME_BACK_CARD_HEIGHT = 220
WELCOME_BACK_CARD_BG = PANEL_BG_DARK
WELCOME_BACK_CARD_BORDER = PANEL_BORDER
WELCOME_BACK_AMOUNT_COLOR = ACCENT_YELLOW
WELCOME_BACK_BUTTON_WIDTH = 280
WELCOME_BACK_BUTTON_HEIGHT = 56
WELCOME_BACK_BUTTON_BG = ACCENT_GREEN
WELCOME_BACK_BUTTON_SHADOW = ACCENT_GREEN_SHADOW
