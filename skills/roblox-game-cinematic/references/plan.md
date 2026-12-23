# The cutting plan (for edit.py)

Everything is counted in **beats**. Set `bpm` to the speed of the sound the user wants to put under the film in TikTok, and count the beat of its drop: then every cut lands. No sound chosen yet: 120 bpm (one beat is half a second) fits a lot. At 128 one beat is 0.47 s.

**The film is silent by default.** Add `"music": "file.wav"` only when the user asks for music in the file (their own file, or `python scripts/music.py music.wav --bpm 128 --drop 15 --beats 37`, an original beat).

```json
{ "bpm": 128, "open": 3.5, "close": 1.2,
  "clips": [
    { "src": "night.mp4", "shot": 1, "beats": 7, "punch": 0 },
    { "src": "day.mp4", "shot": 1, "beats": 4, "take": 1.75, "flash": 0.9, "shake": 22 } ],
  "texts": [
    { "text": "NAME\nA PET.", "at": 0, "beats": 4 },
    { "text": "RAREST\nANSWER\nWINS", "at": 31, "beats": 6, "style": "white", "y": 0.24, "size": 0.09, "width": 0.6 } ] }
```

| Key | Meaning |
|---|---|
| `size` | `[1080, 1920]` if left out; `[1920, 1080]` for YouTube |
| `frame` | shape of the moving picture, the rest is black: `1` = square for memes, `2.35` = cinema bars. Left out: full screen |
| `fade_in`, `fade_out` | beats from and to black |
| `open`, `close` | beats for the black bars to open and shut. 0 = none |
| `font` | path of a bold font. Left out: Builder Sans from the Roblox Studio folder |
| `grade` | `{ "contrast": 1.06, "saturation": 1.12, "brightness": 0, "vignette": 0.3 }` |
| clip `shot` | which shot of the recording, counted from 1 (`edit.py --clips file.mp4` lists them) |
| clip `beats` | how long it is in the film; the shot is sped up or slowed down to fit |
| clip `from`, `take` | use only a part: skip so many seconds, take so many |
| clip `punch` | tiny zoom when the cut lands (0.05; 0.1 for hard cuts; 0 for flights) |
| clip `flash`, `shake` | for the drop only: 0 to 1, and 0 to 30. One flash per film, never strobe |
| clip `calm` | melts flickering (lightning, sparks) into a glow: seconds, 0.12 to 0.2. Use it when study.py warns about flashes |
| text `at`, `beats` | when it comes and how long it stays |
| text `y`, `size`, `width` | height in the picture (0 top, 1 bottom), letter size, widest line |
| text `style` | `flip` = opposite colours of the picture, `white` = plain white, `caption` = small meme line above the picture, with emoji |
| text `sub` | a small wide line under a title ("COMING SOON") |

**TikTok covers** the right edge and the lowest fifth with buttons and the description. Words between `y` 0.12 and 0.7, `width` up to 0.88.

**A 37-beat film (17 s):** 4 question, 3 answer back, 4 faces, 4 slow push with the last beat silent, **drop at 15**, 4 big effect, 5 snaps, 6 heroes, 7 rise and close.
