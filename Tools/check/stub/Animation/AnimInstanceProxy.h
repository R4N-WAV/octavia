#pragma once
#include "Animation/AnimInstance.h"
struct FPoseContext; struct FAnimInstanceProxy { FAnimInstanceProxy(); FAnimInstanceProxy(UAnimInstance*); virtual ~FAnimInstanceProxy(); protected: virtual void PreUpdate(UAnimInstance*, float); virtual bool Evaluate(FPoseContext&); };
