# Aura Clicker

A tiny Cookie-Clicker-style incremental game, built with pygame. Instead of a
cookie you click the **six seven** button and farm **aura**.

```
pip install -r requirements.txt
python main.py
```

* **Left click** the button (or press **SPACE**) to do the six seven.
* **ESC** quits.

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

`smoke_test.py` asserts this invariant directly (run `python smoke_test.py`).

## Project layout

| file | what's in it |
|------|--------------|
| `main.py`             | `Game`: the loop, input, HUD |
| `sixseven_button.py`  | `SixSevenButton`: hit-testing + the two-digit bob |
| `effects.py`          | `AuraGlow`, `GainText` (the floating `+aura`) |
| `util.py`             | fonts, easing, gradient / glow builders |
| `settings.py`         | every tunable number, grouped and commented |
| `smoke_test.py`       | headless invariant checks |
| `preview.py`          | render a few frames to PNG |

## Where it goes next

The obvious Cookie-Clicker directions: an upgrade / building panel that grants
passive aura-per-second, save/load, number abbreviations (`1.2K`, `3.4M`),
golden-cookie-style random "aura +10000" bonuses, sound. The structure is set up
for it — new systems get their own module and hang off `Game`.
