# Roblox Game Cinematic

A Claude Code plugin that films your Roblox game and cuts the video. You say *"make a cinematic of my game"*, Claude finds the idea, flies the camera in Roblox Studio, cuts it and checks it.

- **Cinematic short films** for TikTok, Shorts and Reels: 1080x1920, 60 fps, camera flights, night to day, a new sky in every shot, cuts on the beat, bold flipped-colour words or meme captions
- **Gameplay videos for your Roblox page**, cut and checked against Roblox's own limits (a cinematic gets rejected there)
- **Silent by default**, so the sound you pick in TikTok fits: it tells you the bpm and the second of the drop
- **Safe:** warns about flashes that can cause seizures, checks that the words on screen are true, never posts or spends anything, and leaves your place as it was

## Install
```
/plugin marketplace add sneknified/roblox-game-cinematic
/plugin install roblox-game-cinematic@roblox-game-cinematic
```

You need [Claude Code](https://claude.com/claude-code), Roblox Studio with its MCP server connected, `ffmpeg`, and Python 3 with `numpy` and `pillow`. Not sure? Claude runs `scripts/studio.py` first: it says what is missing and how to get it.

## Or: three skills in one zip
Rather have loose skills than a plugin? Download [roblox-skills.zip](https://github.com/sneknified/roblox-game-cinematic/releases/latest/download/roblox-skills.zip) and drop the folders into your `.claude/skills` folder. The steps are in the zip.

- **roblox-game-cinematic**: the same as this plugin, so take one or the other
- **own-vfx-art**: replaces borrowed effect pictures with your own that look the same, and lists everything in your game that others uploaded
- **roblox-launch-check**: everything before you press Publish: page, questionnaire, risky words, settings

## Try
- "Make a cinematic of my game for TikTok"
- "Make a video for my Roblox page"
- "Study this TikTok and make something like it for my game"
- "How do I get players without ads?"

## Good to know
- Studio records at most 30 seconds in one go, so films are shot in several takes.
- Tested on Windows. The Mac and Linux paths are in there, but nobody has tried them yet.
- You post it yourself. No views are promised.

## License
Free for everybody: use it, change it, share it. Just keep the name in it (MIT, see `LICENSE`). Made by Snek.

## 1.1.0
- Real plugin with an install command (it was a loose skill)
- `studio.py`: checks the computer and loads the camera with one line instead of pasting 14,000 characters
- Faster drafts and films, recordings are scanned once
- Fixed: a draft could have slightly different cuts than the finished film
- Typos in a cutting plan are named instead of silently ignored
