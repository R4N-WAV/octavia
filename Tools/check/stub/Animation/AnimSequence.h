#pragma once
#include "Animation/AnimationPoseData.h"
struct FDeltaTimeRecord {}; struct FAnimExtractContext { explicit FAnimExtractContext(double, bool = false, FDeltaTimeRecord = {}, bool = false); };
class UAnimSequence { public: float RateScale; bool bEnableRootMotion; virtual float GetPlayLength() const; virtual void GetAnimationPose(FAnimationPoseData&, const FAnimExtractContext&) const; };
