# assets/

Hand-authored game content, loaded at runtime. Source files live here and are
tracked in git; anything *generated* from them (packed atlases, compressed audio,
`.import` sidecars) is ignored -- see `.gitignore`.

| folder | for |
|--------|-----|
| `fonts/`  | `.ttf` / `.otf` -- falls back to an OS font today (`aura_clicker/utils/fonts.py`) |
| `images/` | sprites, icons, backgrounds |
| `sounds/` | SFX and music |

Add a loader in `aura_clicker/utils/` (e.g. `assets.py` resolving paths relative
to this folder) when the first real asset lands.
