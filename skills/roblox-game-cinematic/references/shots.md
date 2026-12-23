# Making it look like film

## Before you film
1. Get the map in numbers: positions and sizes of the big models, which way signs and seats look. Never guess a coordinate.
2. Vertical: `StudioDeviceSimulatorService:SetDeviceAsync("hd_1080")`, then `:SetResolutionAsync(1080, 1920)`. Works in Edit while a playtest runs. Afterwards `:StopSimulationAsync()`.
3. One still per shot first (start and end pose). Fix light and framing on stills: a film take costs a minute, a still two seconds.
4. `Director.check(SHOTS)`: the camera must not fly through walls, boards or fences. Low shots list the floor below them, that is fine.

## Shots
| Shot | How | Use |
|---|---|---|
| Rush | 3 or 4 points 40 to 70 studs apart, 5 to 9 studs above the ground, fov 75 to 85, `shake = 0.5` | the opening, down a street or path |
| Stare | 5 to 8 studs from a face, fov 36 to 42, `focus = "look"` | jokes, before a drop |
| Slow push | 10 to 6 studs, fov 50 to 36, `ease = "inout"`, 2 s | the hero, just before the drop |
| Snap | 13 to 8 studs in half a second, `ease = "out"` | one per beat: items, skins, places |
| Low hero | camera at knee height, 9 to 13 studs away, looking up | characters, auras |
| Rise | from the ground up and back, looking at the sign, `ease = "out"` | the end: shows how big it is |

- Something close to the lens (a chair back, a leaf) makes a shot deep. Something *covering* the hero kills it.
- Keep the hero's head in the upper half, words above it. In a 9:16 picture two things side by side do not fit: put them behind each other.
- The story of light: night before the drop, full day after it. The eye reads the change as an explosion.
- **A new world every cut:** `look = "sunset"` in a shot changes sky, sun and colours for this shot only. There are `day`, `night`, `sunset`, `blood`, `toxic`, `dream`, and own ones as a table. The moon hangs where the shot ends. Match them: fire with `blood`, magic with `dream`, machines with `toxic`, the ending with `sunset`.
- Fog does not colour Roblox's sky, that is why the director builds its own. It is 1,000 studs away: islands further out disappear behind it.
- For dark shapes against the light: `sunset`, camera low and behind the person, looking into the sun.
- Night needs lamps: `Director.lamp(from, to, 2)`. Over 4, yellow and white parts burn out.
- Bloom over 0.6 or a threshold under 1.5 turns glowing items into white blobs.
- Film flights and stares with `slow = 2` (the recorder writes 30 pictures a second, played twice as fast that is a smooth 60). Film effects and fights with `slow = 1` to `1.4`, or they look rushed.

- **Studio's recorder stops after 30 s.** Shots are slowed down and have a clapper: about 12 s of film per take. Plan several takes. The director warns when a take was too long.

## Actors
- Use the game's own characters, seats, chairs and effects. Put them in place on the server of the playtest; everything is gone when it stops.
- Trigger the game's own big effect (its remote, its module), then start the shot 0.1 to 0.3 s before it peaks. For a fixed time: server sets `workspace:SetAttribute("_T0", now + 9)`, the shot's `before` waits for it.
- The user's own avatar is a fine hero. Other players' avatars only if they agreed.
- Never sit through a real match or buy something for a shot: it changes the user's save. If it has to be, copy the save first and put it back.
