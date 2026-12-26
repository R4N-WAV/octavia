# Good morning
All four jobs are written and saved on the branch `claude/night-work`. Your main branch is untouched. **Nothing has been compiled or seen in the game**, because the cloud machine has no Unreal. The first build may stop on an error or two; that is normal for code written this way.

## What is finished
**1. Smooth animation (written, needs Unreal to prove).** People, animals and birds now fade from one movement to the next in about a quarter of a second instead of snapping. Walking feet follow the real walking speed. When you greet someone, they turn to you smoothly. Cats walk a little slower, so their legs do not race.

**2. Low windows (new models needed).** Each house takes its floor height from the street in front, but the hill climbs beside and behind it. That put 332 windows too low, 63 of them at or below ground, in 112 buildings. Now every window sits at least 70 cm above the ground: most were raised or shortened, and 44 fully or mostly buried ones became plain wall. See `docs/pictures/low_windows_before_after.jpg` (left before, right after).

**3. Invisible walls (partly needs new models).** I found 51 places, about 675 square metres. The causes:
- The open Market Hall was one solid invisible block. It now has twelve posts, and you should be able to walk under it.
- Long houses had an invisible part up to 3 metres behind their back wall.
- Stalls and the hand cart pushed you away at the edge of the awning and the handles.
- Houses 0, 5, 47 and 48 left nothing behind in the current map data.

**A surprise: the front doors.** The "Enter" spots were in the wrong place for all 145 houses, usually about 5 metres from the door you see, and 14 were inside a house. They are now at the visible doors.

**4. Daily lives (written, simulated).** The same 46 people now live in 23 to 28 real homes, alone or in households of two or three. They sweep the step, work by trade, shop, fetch water, deliver to doors, visit friends, have lunch, spend the evening out and go home. Friends agree to meet, wait for each other and talk face to face. People keep to one side of the street and step round each other, you, and objects. Each day is different. You can no longer be offered to greet somebody who is indoors.

## What I tested, and how
| Check | Result |
|---|---|
| Animation fading logic, 200,000 random changes | no jumps. Only the arithmetic, not the look |
| Windows, with your real town generator | from 332 too low to 0 |
| Pictures of one house in Blender, two sides, before and after | looks right |
| Map of everything visible against everything solid | from 51 invisible walls to 0; all 145 doors can be walked to |
| Townsfolk, 5 days in 3 different random towns, with somebody standing in their way | nobody stuck, circling, in a building or in the canal |

In the townsfolk test, people brushed through an object or another person in about 0.02% of moments, and 4 to 11 planned stops per five days were not reached in time. The invisible-wall map uses the new models, so it holds only after step 3 below.

## What is untested because it needs Unreal
- Whether the code compiles, and the frame rate.
- How the fades look on the MetaHuman people, their faces and clothes, and on animals.
- The new house and collision models inside the game.
- The link between the townsfolk code and the game.
- Engine calls I am less sure of are listed in `docs/API_NOTES.md`.

## How to try it on the PC
The simplest way is to open Claude Code in the `Repo` folder and say: *"Follow the steps in docs/MORNING.md on the branch claude/night-work, fix any compile errors, and tell me when I can play."*

By hand, close Unreal, open Git Bash in `C:\Users\Ran\Desktop\Octavia\Repo`, and run these one at a time:
1. Get the work. If git says you have unsaved changes, stop and ask Claude Code.
   `git fetch` then `git checkout claude/night-work`
2. Build. Send any red error text to Claude Code.
   `. Tools/env.sh` then `ubt OctaviaEditor Win64 Development "-Project=$PROJ"`
3. Make the new houses and collision, then bring them in. This replaces the current town models, so first copy the folder `Content/Octavia/World` somewhere safe.
   `bash Tools/art/run.sh world_town.py` then `OCT_SET=town bash Tools/ue/run.sh meshes.py` then `bash Tools/ue/run.sh lightfix.py`
   Do **not** run `maps.py`: it would replant every tree and flower.
4. Open the project and press Play.

Look for: people easing between standing and walking; the back and sides of houses on steep streets; walking under the Market Hall; "Enter" at a visible door; two friends talking in the late morning or around four in the afternoon.

To go back: `git checkout claude/keen-ramanujan-skh3gn`, put the saved `World` folder back, and build again.

## What I gave up on, and why
- **Real stride length of the people's walk.** It is inside a file only on your PC, so I kept the pace you had tuned. The rabbit's hop is an estimate.
- **Sitting on benches.** People stand at the seats, because I could not check that a sitting animation is in the game.
- **Animals.** They got smooth fades only. Their aimless wandering is not changed.
- **More people, children and babies.** Not in tonight's four jobs. Still 46 people.
- **Three tight doorsteps** (doors 37, 74 and 118): you may be nudged about 40 cm when you step out.

## One thing for you to decide
At the Gatehouse, the ground is 4 to 5 metres higher than the first stretch of Gate Street, so the passage underneath is buried. The plan has a terrace over the gate, and the ground sheet cannot have a passage and a terrace in the same spot. I left it alone because the layout is approved, and the townsfolk avoid it. Should the arrival passage be opened up?
