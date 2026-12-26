#pragma once
#include "CoreMinimal.h"
struct FAnimInstanceProxy; class UAnimInstance { public: virtual ~UAnimInstance() {} protected: virtual FAnimInstanceProxy* CreateAnimInstanceProxy(); };
