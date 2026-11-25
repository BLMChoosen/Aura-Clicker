# assets/

Game content loaded at runtime. Source files live here and are
tracked in git; anything *generated* from them (packed atlases, compressed audio,
`.import` sidecars) is ignored -- see `.gitignore`.

| folder | for |
|--------|-----|
| `fonts/`  | `.ttf` / `.otf` -- falls back to an OS font today (`aura_clicker/utils/fonts.py`) |
| `images/` | sprites, icons, backgrounds |
| `sounds/` | SFX and music |

The game loads transparent PNGs by catalog ID from `images/brainrots/`
and `images/ego_poses/`. The GOAT icon and NPC portrait are in `images/`.
See [art prompts](../docs/arte.md) for the source descriptions.
