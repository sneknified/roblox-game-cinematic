# The video on the game's own Roblox page

It plays first on the page and may play on Home. **A TikTok film gets rejected there.** Roblox wants real gameplay, a person checks every video, and there are only 3 uploads a month: a rejected one counts.

## Rules (December 2026, read them again if this is old)
Sources: [video guidelines](https://create.roblox.com/docs/production/publishing/thumbnails), [Roblox staff on Home videos](https://devforum.roblox.com/t/gameplay-videos-on-home-help-your-games-get-discovered/4842601), the upload page in Creator Hub.

| | |
|---|---|
| File | mp4 or mov, 16:9, 640x360 to 1920x1080, at most 60 s and 100 MB, about 15 Mbps. One video per game |
| Fine | real rounds and screens, a best-of, free camera angles of real play, light colour correction, the game's logo, music without words from Roblox's catalogue |
| Rejected | cinematic trailers, skies and effects players never see, text on top that praises or sells, voices, songs with words, real-life pictures, things that are not in the game yet |

So: no `look`, no words, no flipped letters, no captions, no grading. The game has to be good enough on its own. Do not hide the interface: it is the gameplay.

## Make it
1. `StudioDeviceSimulatorService:SetDeviceAsync("hd_1080")` for a real 1920x1080 screen. Hide only what normal players do not have (owner and test buttons). Core chat and player list off, music off (`SoundService` group at 0), game sounds on.
2. Copy the save first and put it back afterwards: real rounds change coins and stats.
3. Play the real loop with the player's own camera. A temporary LocalScript may type and press for you, through the real box and buttons. Choosing good questions, items or levels that exist in the game is fine; inventing results is not. Say what was chosen.
4. Record in takes of under 30 s, one round each.
5. `python scripts/gameplay.py page.mp4 match.mp4:0-9.6 lobby.mp4:0.4-2.6 match.mp4:20-24.5` cuts and checks the limits. Then `study.py`.

## The cut
- Second 0 is the middle of the game, not a menu, a logo or a walk. Somebody who sees two seconds has to get it.
- One whole round, a second one with a funny moment, 4 to 5 s of the world and the things to earn, the finale, the win. 25 to 35 s.
- Nothing important at the bottom edge: Roblox puts the player count there.

The user uploads: Creator Hub, the game, Configure, Places, the place, Videos. The check takes about a day. Afterwards compare plays in Analytics with "Show annotations" on.
