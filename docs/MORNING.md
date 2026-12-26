# Good morning
Everything is on the branch **`claude/adoring-knuth-e9crdq`**. It contains all of the earlier `claude/night-work` branch, checked, corrected and taken further, so you only need this one. Your main branch is untouched. (Built on commit `37d66c4`; `git log 37d66c4..` lists the work.)

**Nothing here has been built or seen in Unreal yet.** The cloud machine has no Unreal. All logic was run and measured outside it, and all game code was test-compiled against stand-ins that also accept your last working version. That catches typing mistakes. It cannot prove how anything looks.

## What you should notice when you play
- **People move like people.** They ease into a walk, slow down before stopping, turn smoothly, and keep their feet on sloping streets. Movements fade into each other instead of snapping.
- **They live here.** The same 46 people have fixed homes, housemates, work, errands and friends they agree to meet. In the evening some sit on the stone benches. The town is now the same every time you start.
- **Animals have reasons.** Five dogs each belong to somebody and walk at heel. Six cats sit in favourite places. Deer graze together, look up at you, then run.
- **The cape hangs steadier.** It was trembling at your frame rates; the drape is the same.
- **Houses sit properly on hills** (new models needed): no sunken windows, no doors buried in the street.
- **You can trust the ground:** no invisible walls, the Market Hall is open to walk under, and the stone seat alcoves are solid instead of letting you walk through them.

## Try it on the PC
The easy way: open Claude Code in the `Repo` folder and paste the text at the bottom of this page.

By hand, with Unreal closed: open Git Bash in the `Repo` folder inside your Desktop Octavia folder, and run one line at a time:
1. `git status -uno`. If it says anything is *modified*, **stop** and let Claude Code save it first. (Your models and sounds are not tracked by git and stay where they are.)
2. `git fetch` then `git checkout claude/adoring-knuth-e9crdq`
3. `. Tools/env.sh` then `ubt OctaviaEditor Win64 Development "-Project=$PROJ"`. Red text: give it to Claude Code. You can already play now; only the houses are still the old ones.
4. Back up the town models: `cp -r Content/Octavia/World ../Local/World_before_night`
5. `bash Tools/art/run.sh world_town.py` (makes the new houses)
6. `OCT_SET=town bash Tools/ue/run.sh meshes.py` then `bash Tools/ue/run.sh lightfix.py` (brings them into Unreal)
7. `bash Tools/ue/run.sh stride.py` (measures the walk so feet stop sliding; it should end with `STRIDE OK`)
8. Open the project and press Play.

**Do not run `maps.py`.** It would move every tree, flower and barrel in town.

To go back: `git checkout claude/keen-ramanujan-skh3gn`, put the saved `World` folder back, and build again.

I wrote these steps from your own scripts. None of them could be run here.

## Five-minute playtest
The game starts at about 18:10, and one game hour lasts 75 seconds.

| Where | Do | Good | Bad sign |
|---|---|---|---|
| Gate Street, at the start | Follow somebody, very close | Feet grip, soft stop, soft turn | Sliding feet, a snap, a frozen face or coat |
| Same | Press E on somebody walking | They stop, turn, wave once, walk on | Wave repeats, or they jump |
| Any stone seat alcove around 18:30 to 20:00 | Look at who is sitting | Hips on the bench, facing in | Floating, or sunk into the bench |
| Alcove back wall | Walk into it | It stops you | You pass through |
| Market Hall | Walk through the middle | Free between the posts | You bump into nothing |
| West end of Low Quay, where it climbs | Look at the doors (houses 99, 100, 103, 104) | Steps above the street | Door standing in the ground |
| Any steep street | Look along side and back walls | Windows well above the grass | Windows in the ground |
| Someone with a dog | Walk beside them, press E on the dog | Dog follows, then enjoys being stroked | Dog spins or stands still |
| Meadow outside the houses | Walk slowly at the deer | They look up, then run | They ignore you, or jump |
| Anywhere | Run, turn hard, stop | Cape swings and settles | Trembling, or cloth inside her back |

For frame times, start the game with `-OctTour -OctCsv`. The log then gives typical and worst frame times for every view, and `python Tools/check/frames.py <the newest file in Saved/Profiling/CSV>` says whether the processor or the graphics card is the limit. Keep the same "Drawn size" menu setting when comparing.

## What was done, and how far it is proven
| Item | Before | Now | Proof so far |
|---|---|---|---|
| Animation fades | hard cuts | 0.22 to 0.30 s, safe when interrupted | Logic tested at 24 to 144 fps. Look: **needs Unreal** |
| Low windows | 229 too low, 58 touching or under the ground | 0 | Measured on the finished models. 293 raised or shortened, 40 buried ones left out |
| Buried front doors (new) | 4 clearly buried, 1 with steps in the air | 0 | Measured, and a picture |
| Invisible walls | 671 m² in 44 places | 0 | Map check, which also catches a wall planted on purpose |
| Seat alcoves (new) | all 21 could be walked through | solid | Map check. In-game collision: **needs Unreal** |
| Front doors | all 145 "Enter" spots misplaced | at the visible doors, all reachable on foot | Map check |
| Daily lives | random spots, instant stops, up to 68 cm off the ground | homes, errands, meetings; at most 2 cm off in even running | 24 test towns, 144 simulated days: nobody stuck, circling, inside a wall or in the canal |
| Animals (new) | aimless | owners, habits, a herd | Simulated for days. Look: **needs Unreal** |
| Animal feet (new) | walk speed off by about half | matches their own clips | Measured. Pendulum legs still slide a little |
| Cape (new) | trembling 79 at 75 fps | 3 | Your cape code run on a stand-in body |

The 46 people and 18 land animals together cost about 0.02 ms a frame here. A new plan or route can cost 1 to 4 ms once in a while, about once a minute. Of roughly 2,500 planned stops in six simulated days, 5 to 22 are reached too late, and people brush against each other in 0.03% of moments.

Pictures: `docs/pictures/low_windows_before_after.jpg`, `raised_doors_before_after.jpg` (brightened), `lives_paths.png` (where people walked in six days).

`python Tools/check/all.py` repeats all nine checks in about a minute.

## Honest limits
- **The first build may still stop on an engine detail.** The calls I am least sure of are in `docs/API_NOTES.md`, most likely first.
- **People appear and disappear at their front door.** Doors do not open. Making them open is a visual decision for you.
- **Sitting** uses the clips from `gestures.py`. If they are not in your project, people stand in the alcoves instead.
- **Hands in the body, coat through the cape:** not fixed, because it needs eyes on the real characters. `gestures.py` now prints how close hands come to the body in each gesture, so you know where to look first.
- **Faces and roof patches:** not touched. Both need the real assets.
- **Three tight doorsteps** (37, 74, 118) may nudge you about 40 cm as you step out.

## Two things for you to decide
1. **Gatehouse.** The ground is 4 to 5 m higher than the start of Gate Street, so the passage under the gate is buried. Should it be opened up?
2. **Dormer windows.** About 416 little windows in dormers and roof sides are only 5 to 10 cm tall, because a formula goes below zero. It has always looked like this and you approved the houses, so I left it. Should they become real windows?

## Paste this into Claude Code on the PC
> Read docs/MORNING.md on the branch claude/adoring-knuth-e9crdq. First make sure nothing uncommitted or local-only is lost: check git status, do not clean, reset or overwrite, and keep everything inside the Desktop Octavia folder. Then follow the steps in order: build, back up Content/Octavia/World, make and import the town models, run stride.py. Never run maps.py. Fix compile errors using docs/API_NOTES.md. Then play through the five-minute playtest, take close-up pictures of a walking villager, a greeting, somebody sitting, a dog at heel and a raised door, record frame times with -OctTour -OctCsv, and tell me plainly what works, what does not, and what you changed.
