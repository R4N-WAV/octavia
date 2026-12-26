# Octavia: state of the project
An original, cozy third-person fantasy town for Windows, Unreal 5.9 (C++), art built by Blender 5.3 and editor Python. A living Heart in the square powers the town.

**Not in this repository:** `Content/*.uasset`, meshes, textures, sound, characters. They exist only on the owner's PC. Nothing here can be cooked or run without them.

## Layout
- `Source/Octavia/OctTown.*` map data at run time: heights, street and canal distance, street graph, path finding. World is centimetres, X = east, Y = -north.
- `Source/Octavia/OctLives.*` homes, schedules, meetings and walking of the 46 townsfolk; `OctBeasts.*` cats, dogs, deer, rabbits. No engine types: `Tools/check` runs the same files.
- `Source/Octavia/OctAnim.*`, `OctBlend.h` cross-fading clip player for people and animals.
- `Source/Octavia/OctGame.*` everything else: heroine (`AOctHero`), people/animals/birds (`AOctLife`), town director (`AOctDirector`), simulated cape (`UOctCape`), menus, map, text (`AOctPC`, `AOctHUD`).
- `Tools/art/` Blender and numpy generators (`world_town.py` houses, terrain, canal, collision; `house_shapes.py` facades; `world_far.py` mountains; `outfit2.py` clothes; `gestures.py`).
- `Tools/check/` checks that need no Unreal. `python Tools/check/all.py` runs them all.
- `Tools/ue/` editor Python (materials, imports, MetaHuman steps). `Content/Data/` map, doors, furniture sizes.
- Scripts contain absolute paths under `C:/Users/Ran/Desktop/Octavia/`.

## Works (automatic test, 2560x1440, dynamic resolution): 59-80 fps, close-up 50; 46 people, none circling
Heart's other world, swimming and diving, wetness, day cycle, daily routines, 145 enterable rooms, map, cape.

## Written, waiting for a build and a look in Unreal (see `docs/MORNING.md`)
Cross-fades, daily lives, sitting, animals, steadier cape, solid seat alcoves. New town models must be generated and imported for the window, door and collision fixes. Do not re-run `maps.py`: its random planting depends on the number of windows, so every plant and prop would move.

## Known faults
1. Hands clip into the body in some gestures (`gestures.py` prints the closest approach). Coat and satchel poke through the cape.
2. No children, teens or babies. Ducks, fish and birds still move on simple paths.
3. Faces do not move. Hair is carried rigidly by the head bone.
4. Dark patches on roofs: finer Lumen data was added, result unconfirmed.
5. People appear and disappear at closed front doors.
6. The passage under the Gatehouse is buried by the terrain. About 416 dormer windows are 5 to 10 cm tall (a height formula goes negative).
