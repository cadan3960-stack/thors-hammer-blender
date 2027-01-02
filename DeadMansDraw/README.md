# Dead Man's Draw

A 2D side-scrolling pixel-art Western: gunfights, quick-draw duels, a town to live in and a gang to hunt. Unity 6, C#, Windows PC first. All art, sound, music and writing were made for this project by the scripts in `Tools/`; nothing is taken from another game and nothing is paid for. The one outside ingredient is the lettering: the free fonts Rye and Jersey (SIL Open Font License, texts in `Tools/art/fonts`).

## Open and play

1. Install **Unity 6 (6000.0 LTS)** through Unity Hub, with *Windows Build Support (Mono)*.
2. In Unity Hub choose **Add > Add project from disk** and pick this folder (`DeadMansDraw`). If Hub offers a newer 6000.0 version than the one named in `ProjectSettings/ProjectVersion.txt`, accept it.
3. Wait for the first import, open `Assets/DeadMansDraw/Scenes/Main.unity` and press **Play**. The scene is nearly empty on purpose: the game builds itself when it starts.

**Windows build:** menu **Dead Man's Draw > Build for Windows**. The result goes to `Builds/Windows/DeadMansDraw.exe`. From a command line:

```
Unity.exe -batchmode -projectPath . -executeMethod DeadMansDraw.EditorTools.ProjectSetup.BuildWindows -logFile build.log
```

**Browser build** (the same game code, no Unity needed; .NET 10 SDK, its `wasm-tools` workload, Python 3 with Pillow, and ffmpeg):

```
cd Tools/Preview/Web && AOT=1 ./build_web.sh && python3 serve.py     # then open http://127.0.0.1:8123
```

## Controls

| | Keyboard and mouse | Controller |
|---|---|---|
| Move, climb, crouch | A D, W, S | Left stick |
| Jump, dodge roll, run | Space, Shift, Ctrl (C in the browser) | A, B, push the stick |
| Fire, hold facing | Left button or K, right button or L | RT, LT |
| Reload, draw or holster | R, X | X, nothing (firing draws) |
| **Dead Man's Sight** | V | RS |
| Talk, open, enter | E | Y |
| Change weapon, throw, quick item | Q Z or wheel, G, F | RB, LB, D-pad up |
| Whistle for the horse | H | LS |
| Bag, map, journal, pause | I, M, J, Esc or P | Back for the map, Start to pause |

The gun always points the way you face and has no kick. Shots find the right height for the enemy ahead, who is marked with corner brackets.

**Touch screens:** the game fills the screen, and turns sideways when the phone is held upright. Push a thumb on the left to walk. The gun draws, fires and reloads by itself at enemies ahead. **Eye** opens Dead Man's Sight when it glows.

**Two levels of challenge** (all numbers are in `Scripts/Core/Difficulty.cs`, chosen by what was last used to play):

| | Touch | Keyboard, mouse, controller |
|---|---|---|
| Damage taken / dealt | x0.5 / x1.4 | x1.25 / x0.92 |
| Enemy reaction and aim time | x1.5 | x0.82 |
| Enemy spread | x1.6 | x0.85 |
| Resting heals to | full, 6 a second | 30%, 2 a second |
| Duels | one tap after the word wins; tapping early is no foul; rivals are much slower and miss more | sight by hand, early draw is a foul, rivals slightly faster |

Keys can be changed in Settings. In a duel, keep still until the word **DRAW**, then fire.

## What is in the game

- **Story:** 8 missions in order, from waking in your own grave to the last duel in Mercy, and **23 side missions**. Story and free roaming share one world: take a job or ignore it.
- **World:** 5 regions, 31 places (town streets, 11 interiors, desert, mine, canyon, caves, mountain pass, ghost town, three gang hideouts, Boot Hill and a moving train), day and night, weather, fast travel, discoveries.
- **On the road:** every minute or so something comes up: ambushes, travellers in trouble, guarded wagons, strangers who want a duel, a trader, a pedlar of maps, wolves, a legendary wolf, revenge gangs and a running robber.
- **Dead Man's Sight and kill chains:** kills fill the eye; opening it slows the world and steadies every shot. Kills close together pay more and refill it.
- **Things to chase:** 3 hideouts that fill up again after two days, endless waves on Boot Hill, 6 businesses to buy, improve and defend, 8 buried treasures with maps, safes to crack, a duelling ladder without an end, fresh bounties every morning, and 15 feats with three medals each, the last of which gives something for good.
- **The Night Express:** a fight along a moving train, on the decks and the roofs, to the safe and the brake.
- **Fighting:** 11 weapons with parts, finishes and upgrades; gatling guns to stand behind; cover, rolling, throwing weapons, explosives; gunmen, riflemen, cutthroats, powder men, captains, brutes, bounty hunters and the dead of Mercy; 4 bosses with phases.
- **Duels:** tension, feints, false bells, reaction time and aim, a rating, 6 named duellists and the ladder. Losing to somebody makes him a little easier to read.
- **Living in it:** bounties (dead or alive), a wanted level, honour and standing by region, shops, gunsmith, stable and horses, skills, coats, poker, the shooting yard and a horse race.
- **Interface:** a carved wood, leather and brass kit throughout; 3 save slots and autosave; saddlebag with weapons, items, skills, journal, feats and holdings; map; settings with accessibility options (slower duels, less flashing, high contrast, larger text, screen shake).

## What has been tested, and how

The Unity Editor was not available where this was made. Everything below was run on the game's own scripts, compiled unmodified against a small stand-in for the Unity engine (`Tools/Preview`).

| Check | Result |
|---|---|
| Every level builds; every door, chest, person and landmark can be reached; no one-way traps | passes, 31 levels |
| Every conversation, every branch, in every story state | passes, 39 conversations |
| 21 screens, 1,500 random presses each; saving and loading gives back the same game | passes |
| Each kind of road meeting on each road (80), hideouts, holdings, treasure, the stand, the ladder, safes, the gatling, the train, 30 days of bounties, the Sight; quest items and weapons from chests survive walking away | passes (most of these are staged and resolved by the check, not fought) |
| A bot plays the whole game with button presses, all 31 missions, computer rules | finished on seeds 1 and 3, 4 deaths and 1 death |
| The same with touch rules (never presses fire in fights, answers duels in 0.40 to 0.75 s) | finished on seed 2, no deaths, 9 duels won and none lost |
| Browser build: loads, starts, takes keyboard, mouse and touch input, draws every level and screen | checked in Chromium |
| Scripts compile against Unity 2021.3 reference libraries, editor scripts against 2021.1 | 0 errors |

The bot is helped in places: it leaves Boot Hill and buys a share of a business directly, it spends skill points, buys supplies, takes and collects bounties and buys its horse without working through those menus, it is given cartridges if it runs dry, and the clock is moved on when it has to wait for somebody.

**Not tested**

- The project has **not been opened in Unity**, and no Windows build exists yet. Unity 6 may raise warnings or small errors the older reference libraries do not.
- No person has played it from start to finish, so difficulty, pacing and feel are judged from a bot's results only.
- The sound and music have not been listened to, only generated and measured.
- The browser version has been tried on an emulated phone, not on a real one.
- Controllers are supported in code but no physical one has been tried. In Unity the axis numbers follow the Windows Xbox layout.

## Where things are

```
Assets/DeadMansDraw/
  Scripts/       game code by system: Core, World, Actors, Combat, Duel, Systems, UI, Rendering, Data
  Resources/     Art (atlases), Audio, Data (weapons, levels, missions, dialogue as ScriptableObjects), Shaders
  Editor/        art import settings, project check, Windows build
Tools/
  content/       the source of all data: levels.py, missions.py, data.py, story.txt. `python3 build.py` checks and writes the assets
  art/           the sculpting and painting scripts behind every sprite
  Preview/       stand-in engine, automated checks (`./run_checks.sh`) and the browser build
```

To change content, edit the files in `Tools/content` and run `python3 Tools/content/build.py`, or edit the assets in the Inspector. Running the script overwrites changes made in the Inspector.
