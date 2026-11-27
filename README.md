# Aura Clicker

A tiny Cookie-Clicker-style incremental game, built with pygame. Instead of a
cookie you click the **six seven** button and farm **aura**.

```
pip install -r requirements.txt
  python main.py
```

Start on the main menu. **Desafio T2** opens a timed run through two phases.
Choose a preset under **Dificuldade**, enter a name, and complete both phases
to enter the SQLite **Ranking**. **Modo Livre** opens the four save slots.
**Ajustes** has the music and SFX volume sliders.

* **Left click** the button (or press **SPACE**) to do the six seven.
* **ESC** returns to the main menu while playing (and saves); quits from the
  main menu.
* Scroll over the collection or shop to see the rest of the catalog.
* In **PHONK**, use the triangle for an 8-second preview. Click the track
  name to buy or select it. Click an owned **EGO** pose to equip or remove it.
* **Progresso** shows lifetime aura, clicks, time played and achievements.
* **PRES** shows your current prestige and the next ascension requirement.

[Relatório e manual do Desafio T2](docs/T2.md) · [GDD e economia do Modo Livre](docs/GDD.md)

## The two memes it's built on

**"6-7" (six seven)** is a 2025 internet / schoolyard meme that grew out of
Skrilla's track *Doot Doot (6 7)* and edits of the 6-foot-7 basketball player
LaMelo Ball. It has no real meaning — the joke is that it means nothing. It's
usually shouted in a sing-song "six-seveeen" while doing a hand gesture: **two
open palms bobbing up and down in opposition**, like weighing two options on an
old-fashioned scale. Dictionary.com made it their 2025 Word of the Year.

**"Aura farming"** is doing something to look effortlessly cool and rack up
imaginary "aura points" (`+1000 aura`, or `-1000 aura` when you embarrass
yourself). It went viral off a video of an Indonesian boy, Rayyan Arkan Dikha,
dancing calmly on the prow of a racing boat.

Put together: clicking the six seven **is** an aura-farming move. Each click is
`+1 aura`, and the two digits perform the bobbing scale gesture while you go.

Sources: [6-7 meme (Wikipedia)](https://en.wikipedia.org/wiki/6-7_meme) ·
[six seven (Merriam-Webster)](https://www.merriam-webster.com/slang/six-seven) ·
[Aura Farming (Know Your Meme)](https://knowyourmeme.com/memes/aura-farming)

## How the bob animation works

The requirement: the digits bob **continuously** while you click, and **a click
must never restart the animation**, no matter how fast you spam it.

The trick is to separate *phase* from *amplitude*:

* `SixSevenButton.anim_time` is a clock that **only ever increases** (`+= dt`
  every frame). The digits' vertical position is `sin(anim_time * ω + phase)`.
* A click calls `button.click()`, which sets `charge = 1.0` and **never touches
  `anim_time`**. `charge` decays linearly back to 0 over ~0.85 s.
* `energy` is a smoothed follower of `charge` and scales the wave's *amplitude*.

So clicking only changes *how far* the digits swing, never *where they are in
the swing*. Hammer the button 60x a second and the motion stays one unbroken
sine wave; stop and it eases back to rest. The `6` uses phase `0` and the `7`
uses phase `π`, so they're always in opposition — the scale gesture.

`tests/test_smoke.py` asserts this invariant directly (run `pytest`, or
`python tests/test_smoke.py`).

## Project layout

Modular package — one concern per module, each a seam you can extend without
touching the rest.

```
main.py                     launcher  (== python -m aura_clicker)
aura_clicker/
  app.py                    Game: window, loop, input, wiring
  config/settings.py        every tunable number, grouped and commented
  entities/
    sixseven_button.py      SixSevenButton: hit-testing + the two-digit bob
  effects/
    aura_glow.py            AuraGlow: the halo behind the button
    gain_text.py            GainText: one floating "+aura" number
    gain_emitter.py         GainEmitter: coalesces fast clicks, owns the pool
  systems/
    economy.py              Economy: aura balance, per-click / per-second
                             (derived from generators + every multiplier below)
    generators.py           Generators: the 20 Brainrot buildings
    phonks.py                Phonks: one-time upgrades, global % boost to aura/sec
    ego_poses.py             Ego Poses: one-time upgrades, global % boost to aura/click
    mewing.py                 Mewing: per-Brainrot leveling track, boosts one generator
    npc_mode.py               NPC Mode: tiered track, tiny % of aura/sec earned offline
    db.py                      SQLite save slots + settings, offline-earnings calculation
  ui/
    hud.py                  Hud: AURA label, counter, hint line
    shop.py                 Shop: Brainrot, Phonks, Ego Poses, Mewing, NPC and Prestige
    progress.py             Lifetime stats, achievements and prestige transitions
    menu.py                 MainMenu / SlotsMenu / SettingsMenu / RankingMenu
  utils/
    easing.py               clamp / smoothstep / lerp  (pure maths)
    fonts.py                font loading + cache
    render.py               gradient / glow builders, alpha-correct blitting
assets/                     fonts / images / sounds  (source art, tracked)
tests/test_smoke.py         headless invariant checks
tools/preview.py            render a few frames to PNG
```

## Checks

```text
pip install -r requirements-dev.txt
python -m pytest -q
python -m ruff check
python tools/preview.py renders
```
