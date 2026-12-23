---
name: roblox-game-cinematic
description: Film and cut a video of a Roblox game straight from Roblox Studio - cinematic vertical TikToks, Shorts and Reels, or a gameplay video that fits the rules of the game's own Roblox page - and plan how to post it for free. Use for "cinematic", "trailer", "TikTok for my game", "promo video", "video for my Roblox page", "marketing", "how do I get players", or TikToks of Roblox games shared as a reference.
---

# Roblox game cinematic

Turns a Roblox game into a short film that makes people stop scrolling. Works for any game that is open in Roblox Studio with the Studio MCP connected.

**Start every time with `python scripts/studio.py`.** It says what is missing (`ffmpeg`, `numpy`, `pillow`, Studio) and how to get it, and puts the camera into Studio's own folder. (Paths here start at this skill's folder.)

Everything is filmed in a playtest: the place itself is not changed, nothing is posted, no Robux are spent.

**First: where will it be shown?** TikTok, Shorts, Reels: go on here. The game's own page on Roblox: other rules, a cinematic is rejected there. Read `references/roblox-page.md` and follow that instead.

## 1. Find the idea (most of the result)
Read `references/formats.md`. Look at the game first (map, scripts, items, its biggest effect), then answer three questions in one line each:
- **What does a player do?** One sentence a child understands.
- **What is the best picture in the game?** That one goes on the drop.
- **What can the viewer answer or guess in their head?** That is the opening.

Write the words of the film: at most six short lines. **Check every claim in the game's own data** (is that item really legendary?).
References from the user: download them, run `scripts/study.py` on each, look at the sheets. Copy timing and ideas, never pictures, names, words or music.

Tell the user the story in two lines, then go on. Ask only if two ideas are equally good.

## 2. Film
Read `references/shots.md`. In Studio (MCP):
1. Is a playtest running that you did not start? Leave it alone and wait or ask.
2. Start a playtest, set the vertical screen, build the scene.
3. Client `execute_luau`: `return require(game:GetObjects("rbxasset://cinematic/director.rbxmx")[1])`. It stays loaded as `_G.Director` until the playtest stops. Do not paste or read `director.luau`: everything needed is on this page and in `shots.md`.
4. Write the shots. `_G.Director.check(SHOTS)`, then a still of the start and end of the important ones with `screen_capture`. Fix light and framing here.
5. `video_capture` start, `_G.Director.film(SHOTS, { look = "night", slow = 2, hide = { character } })`, `video_capture` stop. One recording per light and speed.
6. `study.py` on every recording and LOOK: camera inside something? Hero hidden? Burnt-out white? Film that part again.

```lua
local v = Vector3.new
_G.SHOTS = {
	{ seconds = 4.7, shake = 0.5, points = { { v(0, 7, 16), v(0, 24, -43), 78 }, { v(0, 8, -43), v(0, 10, -150), 84 }, { v(0, 14, -163), v(0, 9, -189), 62 } } },
	{ seconds = 2, focus = "look", ease = "inout", points = { { v(0, 10, -180), v(0, 10.6, -190), 50 }, { v(0, 10, -184), v(0, 10.5, -190), 36 } } },
}
return _G.Director.check(_G.SHOTS)
```
A point = where the camera is, what it looks at, field of view.

Without the MCP: put the same line into the command bar on the client side of a playtest, and record the screen with OBS.

## 3. Cut
```bash
python scripts/edit.py --clips night.mp4                             # which shots are in there
python scripts/edit.py plan.json draft.mp4 --draft                   # small and quick, same cuts as the finished film
python scripts/study.py draft.mp4                                    # look at it
python scripts/edit.py plan.json film.mp4                            # full quality: a minute or two, run it in the background
```
The plan is explained in `references/plan.md`. **No music in the film unless the user asks for it.** Cuts are still counted in beats, so a sound added in TikTok fits: tell the user the bpm and the second of the drop.

## 4. Judge it before anybody sees it
Look at the sheet of the finished film and be strict:
- Would somebody who has never seen the game stop in the first second? Does it move, are there words?
- Can you say what the game is after watching once?
- Is the best picture on the drop?
- Can every word be read on a phone, outside TikTok's buttons?
- Is every word true?
- Does `study.py` report at most 3 flashes a second? If not: another shot, or `calm` in the plan. Never post it with the warning.

Two or more "no": change the idea or the opening, not the effects. Then show the user the film, and say what you could not check.

## 5. Leave Studio clean, then post
Stop your own playtest, `StopSimulationAsync()`, no leftovers in the place. Then `references/posting.md`: description, five tags, label, what to try next. The user posts.

## Files
| File | For |
|---|---|
| `scripts/studio.py` | first: checks the computer, puts the camera into Studio |
| `scripts/director.luau` | film camera for a playtest: smooth paths, own skies and light, blur, crash check |
| `scripts/edit.py` | cuts on the beat, words, captions, black bars, colours |
| `scripts/music.py` | only when somebody asks for music: an original beat with a drop |
| `scripts/gameplay.py` | cuts real gameplay for the Roblox page and checks Roblox's limits |
| `scripts/study.py` | any video as one picture with times, cuts, flashes and loudness |
| `references/` | formats, shots, plan, posting, roblox-page |
