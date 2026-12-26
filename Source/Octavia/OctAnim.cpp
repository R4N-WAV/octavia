#include "OctAnim.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimNodeBase.h"
#include "Animation/AnimationPoseData.h"
void UOctAnim::Play(UAnimSequence* A, bool bLoop, float Fade)
{
	if (!A) return; Held.AddUnique(A); const float Len = A->GetPlayLength();
	B.Play(A, Len, bLoop, !bLoop, Fade, bLoop && !B.Num ? FMath::FRand() * Len : 0.f); // the first loop starts anywhere, so a crowd does not move in step
}
void UOctAnim::Advance(float Dt)
{
	if (!B.Num) return; const UAnimSequence* C = B.L[B.Top].Clip; B.Advance(Dt, Rate * (C ? C->RateScale : 1.f));
}
void FOctAnimProxy::PreUpdate(UAnimInstance* I, float Dt) // game thread: hand the worker thread its own copy. Time runs in Advance, so somebody walking back into view is not half way through an old fade
{
	FAnimInstanceProxy::PreUpdate(I, Dt); if (const UOctAnim* A = Cast<UOctAnim>(I)) B = A->B;
}
bool FOctAnimProxy::Evaluate(FPoseContext& Out)
{
	if (!B.Num) { Out.ResetToRefPose(); return true; }
	// the same root motion choice the engine's own single clip player makes, so walk clips stay in place as before
	auto Pose = [](const FOctLayers::FLayer& L, FPoseContext& To) { FAnimationPoseData D(To); L.Clip->GetAnimationPose(D, FAnimExtractContext((double)L.Time, L.Clip->bEnableRootMotion, FDeltaTimeRecord(), L.bLoop)); };
	Pose(B.L[B.Top], Out); float Sum = B.Weight(B.Top);
	for (int32 i = 0; i < B.Num; ++i)
	{
		const float W = B.Weight(i); if (i == B.Top || W < .001f) continue;
		FPoseContext Old(Out); Pose(B.L[i], Old); Sum += W; const float A = W / Sum;
		for (const FCompactPoseBoneIndex k : Out.Pose.ForEachBoneIndex()) Out.Pose[k].BlendWith(Old.Pose[k], A);
	}
	return true;
}
