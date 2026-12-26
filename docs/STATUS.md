# Octavia: state of the project
An original, cozy third-person fantasy town for Windows, Unreal 5.9 (C++), art built by Blender 5.3 and editor Python. A living Heart in the square powers the town.

**Not in this repository:** `Content/*.uasset`, meshes, textures, sound, characters. They exist only on the owner's PC. Nothing here can be cooked or run without them.

## Layout
- `Source/Octavia/OctTown.*` map data at run time: heights, street and canal distance, street graph, path finding. World is centimetres, X = east, Y = -north.
- `Source/Octavia/OctGame.*` everything else: heroine (`AOctHero`), people/animals/birds (`AOctLife`), town director (`AOctDirector`), simulated cape (`UOctCape`), menus, map, text (`AOctPC`, `AOctHUD`).
- `Tools/art/` Blender and numpy generators (`world_town.py` houses, terrain, canal, collision; `house_shapes.py` facades; `world_far.py` mountains; `outfit2.py` clothes; `gestures.py`).
- `Tools/ue/` editor Python (materials, imports, MetaHuman steps). `Content/Data/` map, doors, furniture sizes.
- Scripts contain absolute paths under `C:/Users/Ran/Desktop/Octavia/`.

## Works (automatic test, 2560x1440, dynamic resolution): 59-80 fps, close-up 50; 46 people, none circling
Heart's other world, swimming and diving, wetness, day cycle, daily routines, 145 enterable rooms, map, cape.

## Known faults
1. Villagers snap between animations: `AOctLife::Play` calls `PlayAnimation`, a hard cut.
2. Some house windows sit too low in the ground (sloping streets).
3. Invisible walls in open areas. Suspects: `SM_Collision` in `world_town.py`, boxes made in `AOctDirector::Props`.
4. Hands clip into the body in some gestures. Coat and satchel poke through the cape.
5. Animals wander without purpose and look unrealistic. No children, teens or babies.
6. Faces do not move. Hair is carried rigidly by the head bone.
7. Dark patches on roofs: finer Lumen data was added, result unconfirmed.
