#pragma once
#include "CoreMinimal.h"
struct FCompactPoseBoneIndex { int32 i; }; struct FCompactPose { FTransform& operator[](const FCompactPoseBoneIndex&); const std::vector<FCompactPoseBoneIndex>& ForEachBoneIndex() const; };
struct FPoseContext { explicit FPoseContext(const FPoseContext&); void ResetToRefPose(); FCompactPose Pose; };
