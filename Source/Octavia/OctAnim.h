#pragma once
#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimInstanceProxy.h"
#include "OctBlend.h"
#include "OctAnim.generated.h"
/** Cross-fading clip player for townsfolk, animals and birds. Needs no editor-made asset: the game thread keeps the layers, the proxy blends them on the worker thread. */
class UAnimSequence;
using FOctLayers = TOctBlend<const UAnimSequence*>;
USTRUCT() struct FOctAnimProxy : public FAnimInstanceProxy
{
	GENERATED_BODY()
	FOctAnimProxy() {} FOctAnimProxy(UAnimInstance* I) : FAnimInstanceProxy(I) {}
	virtual void PreUpdate(UAnimInstance* I, float Dt) override;
	virtual bool Evaluate(FPoseContext& Out) override;
	FOctLayers B;
};
UCLASS(Transient) class UOctAnim : public UAnimInstance
{
	GENERATED_BODY()
public:
	/** Fade to a clip. A looping clip that is already playing carries on; a one-shot starts again and then holds its last frame. */
	void Play(UAnimSequence* A, bool bLoop, float Fade = .28f);
	/** Once a frame from the owner's tick, whether or not anybody is looking. */
	void Advance(float Dt);
	float Rate = 1; FOctLayers B;
	UPROPERTY() TArray<TObjectPtr<UAnimSequence>> Held; // keeps every clip a layer may point at alive
protected:
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override { return new FOctAnimProxy(this); }
};
