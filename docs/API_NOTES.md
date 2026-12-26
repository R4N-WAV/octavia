# Unreal calls added by the night work, and how sure we are of each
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
- That a time gap while someone is off screen is passed on in one step. If not, a fade may finish a moment late.

Known limits: animation curves are taken from the newest clip, not blended. Animation notifies on these clips are not fired; the game code does not use any.

## Prop collision (`AOctDirector::Props`)
No new engine calls: the same `UBoxComponent` boxes as before, with sizes from a table for stalls, the hand cart and the well. Unsure: that the importer mirrors props north to south as it does the town, so an awning's counter side is +Y in the engine. If a stall is solid behind its counter instead of in front, swap the signs of Y in that table.

## Daily lives (`OctLives.h/.cpp`, `AOctLife::Routine`, `AOctDirector::People`)
`OctLives` is plain C++ with no engine calls; it is compiled and run by `Tools/check/lives.py`. The small part that connects it to the game was only checked for broken syntax. It uses calls already present in this project (`SetActorHiddenInGame`, `SetActorLocationAndRotation`, `FindRef`, `TransformPosition`). Unsure: `FTransform::Rotator()` was not looked up in Epic's documentation.
