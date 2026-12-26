# Unreal calls added by the night work, and how sure we are of each
**If the build stops, look here first, in this order:**
1. `FAnimExtractContext(double, bool, FDeltaTimeRecord, bool)` in `OctAnim.cpp`: the argument list may have changed by 5.9. The engine's own `AnimSingleNodeInstanceProxy.cpp` shows the current form.
2. `FPoseContext Old(Out)` and `FAnimationPoseData D(To)`: meant to make an empty pose beside the first one.
3. `for (auto& KV : J->Values)` in `Natural()`: written the same way as the older loops in `LoadHouses`.

`Tools/check/compile.py` builds every game file against small stand-ins (`Tools/check/ue`). It accepts the last version known to build on the PC (37d66c4) and caught mistakes planted on purpose. It cannot know what 5.9 changed.
Epic's site could not be opened from the cloud machine. A search tool returned summaries of Epic's own reference pages, and that is what "confirmed" means here. None of this has been compiled.

## Cross-fades (`OctAnim.h`, `OctAnim.cpp`)
| Call | Confirmed |
|---|---|
| `UAnimInstance::CreateAnimInstanceProxy`, own proxy struct | yes: API page and Epic's Animation Optimization guide |
| `FAnimInstanceProxy::PreUpdate(UAnimInstance*, float)`, `Evaluate(FPoseContext&)` returning true to skip the node graph | yes |
| `UAnimSequence::GetAnimationPose(FAnimationPoseData&, const FAnimExtractContext&)` | yes |
| `FAnimationPoseData(FPoseContext&)`, `FPoseContext(const FPoseContext&)` (new empty pose), `ResetToRefPose`, `Pose` | yes |
| `ForEachBoneIndex`, `operator[]` on poses, `FTransform::BlendWith` | yes |
| `USkeletalMeshComponent::SetAnimInstanceClass`, `GetAnimInstance`, `GetPlayLength`, `RateScale`, `bEnableRootMotion` | yes |
| `FAnimExtractContext(double, bool, FDeltaTimeRecord, bool)` | the four parameters are, the engine version they belong to is not. **First suspect if the compiler complains.** |

Unsure, from general knowledge only:
- That a native `UAnimInstance` with no animation blueprint behind it is accepted by `SetAnimInstanceClass` (Epic's own Live Link instance is built this way).
- That `SetSkeletalMesh` makes a new instance of the same class. The code is written to work whether it does or not.
- That faces and clothes following by leader pose need nothing extra. They copy the body's finished pose, so they should not notice who made it.
- That the default `DestroyAnimInstanceProxy` deletes a proxy made with `new`.
- Settled: fades now run on the owner's tick (`UOctAnim::Advance`), so it no longer matters how the engine passes time to people off screen. `PreUpdate` only copies the layers for the worker thread.

Known limits: animation curves are taken from the newest clip, not blended. Animation notifies on these clips are not fired; the game code does not use any.

## Prop collision (`AOctDirector::Props`)
No new engine calls: the same `UBoxComponent` boxes as before, with sizes from a table for stalls, the hand cart and the well. Unsure: that the importer mirrors props north to south as it does the town, so an awning's counter side is +Y in the engine. If a stall is solid behind its counter instead of in front, swap the signs of Y in that table.

## Daily lives (`OctLives.h/.cpp`, `AOctLife::Routine`, `AOctDirector::People`)
`OctLives` is plain C++ with no engine calls; it is compiled and run by `Tools/check/lives.py`. The small part that connects it to the game was only checked for broken syntax. It uses calls already present in this project (`SetActorHiddenInGame`, `SetActorLocationAndRotation`, `FindRef`, `TransformPosition`). `FTransform::Rotator()` is confirmed in Epic's reference.

## Later additions
| Call | Confirmed |
|---|---|
| `UAnimSequence::GetPlayLength` for the length of a greeting | yes |
| `TArray::Sort()` on floats, `FMath::CeilToInt` | long-standing core functions, from general knowledge |
| Console command `csvprofile start` / `stop` (only with `-OctCsv`) | from general knowledge; if it does nothing, no file appears and nothing else changes |
| Python `AnimPoseExtensions.get_anim_pose_at_time`, `AnimPose.get_bone_pose` in `Tools/ue/stride.py` | yes: Epic's Python API pages, and `Tools/ue/bones.py` already uses both |
| Python `AnimPoseSpaces.WORLD` | not confirmed; the script tries other names and says so if none fits |

Pages used: [FAnimInstanceProxy](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FAnimInstanceProxy), [UAnimInstance](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UAnimInstance), [FAnimExtractContext](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FAnimExtractContext), [AnimPoseExtensions](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/AnimPoseExtensions). They were read through search summaries: Epic's site itself could not be opened.
