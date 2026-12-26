#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "OctLives.h"
#include "OctBeasts.h"
#include "OctGame.generated.h"

/** A cape of real cloth: a sheet of linked points pinned at the shoulders, moved by gravity, wind, water and her own body. */
UCLASS() class UOctCape : public UActorComponent
{
	GENERATED_BODY()
public:
	UOctCape(); void Start(class USkeletalMeshComponent* InBody, class UMaterialInterface* Mat); virtual void TickComponent(float Dt, ELevelTick T, FActorComponentTickFunction* F) override;
	UPROPERTY() TObjectPtr<class UProceduralMeshComponent> Sheet; UPROPERTY() TObjectPtr<USkeletalMeshComponent> Body; bool bWater = false;
private:
	static const int32 NX = 19, NY = 20; TArray<FVector> P, Q, Pin, N; TArray<FVector2D> UV; TArray<int32> Tri; TArray<float> RX; float RY = 5.f, Was = 1.f / 120, LastYaw = 0; FVector Last = FVector::ZeroVector; struct FCap { FVector A, Ab; float R; double InvL; }; TArray<FCap> Cs; void Step(float h, const TArray<FVector>& Top, float Tm); void Draw(bool bNew);
};
UCLASS() class AOctHero : public ACharacter
{
	GENERATED_BODY()
public:
	AOctHero();
	virtual void Tick(float Dt) override;
	void Steer(float Dt);
	UPROPERTY() TObjectPtr<class USpringArmComponent> Arm;
	UPROPERTY() TObjectPtr<class UCameraComponent> Cam; UPROPERTY() TObjectPtr<class UOctCape> Cape;
	FVector Safe = FVector::ZeroVector, LastPos = FVector::ZeroVector; float Stride = 0, Zoom = 340, SafeT = 0; bool bLocked = false, bFly = false, bSwim = false, bUnder = false; int32 SwimAct = 0; float LogT = 0, Wet = 0, Climb = -1, DripT = 0, StrokeT = 0; FVector ClimbA = FVector::ZeroVector, ClimbB = FVector::ZeroVector; void Swim(float Dt);
};

/** One townsperson, animal or bird. */
UCLASS() class AOctLife : public AActor
{
	GENERATED_BODY()
public:
	AOctLife();
	virtual void Tick(float Dt) override;
	void Setup(const FString& MeshPath, const FString& Move, const FString& Rest, float InSpeed, float YawFix);
	void Play(class UAnimSequence* A, bool bLoop);
	void Greet(const FVector& From);
	UPROPERTY() TObjectPtr<class USkeletalMeshComponent> Mesh;
	UPROPERTY() TObjectPtr<UAnimSequence> MoveA; UPROPERTY() TObjectPtr<UAnimSequence> RestA; UPROPERTY() TObjectPtr<UAnimSequence> WaveA; UPROPERTY() TObjectPtr<UAnimSequence> Now; UPROPERTY() TObjectPtr<UAnimSequence> SitA; UPROPERTY() TObjectPtr<UAnimSequence> GrazeA; UPROPERTY() TObjectPtr<UAnimSequence> RunA; UPROPERTY() TObjectPtr<UAnimSequence> PetA; int32 Pack = -1; void Creature(); // Pack: place in AOctDirector::Beasts
	bool bReal = false; FString Name, Kind; int32 Mode = 0; // 0 stay, 1 walk streets, 2 fly, 3 swim, 4 wander
	TArray<int32> Path; int32 At = 0; float Speed = 120, Pause = 0, Greeting = 0, Phase = 0, Radius = 1000, Height = 1500, Lift = 0, Side = 0, Pace = 0, GreetYaw = 0; bool bTurnBack = false; FVector PaceWas = FVector::ZeroVector; FVector Home = FVector::ZeroVector, Goal = FVector::ZeroVector; FRotator RestRot = FRotator::ZeroRotator;
	int32 Who = -1; void Routine(); UPROPERTY() TMap<FString, TObjectPtr<UAnimSequence>> Acts; // Who: place in AOctDirector::Lives, which plans and walks the townsfolk
};

UCLASS() class AOctDirector : public AActor
{
	GENERATED_BODY()
public:
	AOctDirector();
	void Build();
	virtual void Tick(float Dt) override;
	void Interact(AOctHero* H);
	FString Prompt(AOctHero* H) const;
	class USoundBase* Snd(const FString& N);
	void Say(const FString& N, const FVector& P, float Vol = 1, float Pitch = 1);
	void Tour(float Dt);
	UPROPERTY() TMap<FString, TObjectPtr<USoundBase>> Sounds;
	UPROPERTY() TObjectPtr<class USoundAttenuation> Near; UPROPERTY() TObjectPtr<USoundAttenuation> Far;
	UPROPERTY() TObjectPtr<class UPointLightComponent> HeartLight; UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> LampL;
	UPROPERTY() TObjectPtr<class UMaterialParameterCollection> MPC; UPROPERTY() TArray<TObjectPtr<AOctLife>> Life; UPROPERTY() TObjectPtr<UStaticMeshComponent> Core; UPROPERTY() TObjectPtr<class UDirectionalLightComponent> Sun; UPROPERTY() TObjectPtr<class UExponentialHeightFogComponent> Fog; UPROPERTY() TObjectPtr<class UPostProcessComponent> PP; UPROPERTY() TArray<TObjectPtr<UPrimitiveComponent>> Plants;
	FString Line; float Hour = 18.2f, Void = -1, Hold = 0; int32 VoidState = 0; FVector VoidFrom = FVector::ZeroVector; FRotator VoidRot = FRotator::ZeroRotator, VoidCam = FRotator::ZeroRotator; void Reality(float Dt); void DayNight(float Dt); UPROPERTY() TObjectPtr<class UMaterialInterface> RealityM; UPROPERTY() TObjectPtr<class UDirectionalLightComponent> Moon; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Drops; TArray<FVector4> DropP; TArray<FVector> DropV; void Drip(const FVector& P, float Dt, bool bEmit); UPROPERTY() TObjectPtr<class UTexture2D> MapT; UPROPERTY() TObjectPtr<class UAudioComponent> VoidS;
	float LineT = 0, Awake = 0, Wave = -1, BeatT = 0, BirdT = 3, BellT = 40, Clock = 0; bool bBeat2 = false;
	int32 Shot = -1; float ShotT = 0, FrameSum = 0; int32 FrameN = 0; bool bTour = false, bShot = false;
private:
	UStaticMeshComponent* Put(const FString& N, bool bCollide, bool bHidden = false);
	class UStaticMesh* M(const FString& N);
	void Loop(const FString& N, float Vol, const FVector* P = nullptr, float Falloff = 2500);
	void Lights(); void Props(); void People();
public:
	OctLives::FTown Lives; OctLives::FBeasts Beasts;
	struct FDoor { FVector Pos; FVector Out; float W, D; }; TArray<FDoor> Doors; struct FScan { FString Path; FVector Lo, Hi; }; TMap<FString, FScan> Scans; int32 InHouse = -1; float Swap = -1; int32 SwapTo = -1; FVector RoomDoor = FVector::ZeroVector; UPROPERTY() TArray<TObjectPtr<AActor>> RoomA; UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Flames; void LoadHouses(); void BuildRoom(int32 I); void House(float Dt); int32 DoorAt(const FVector& P) const;
};

UCLASS() class AOctPC : public APlayerController
{
	GENERATED_BODY()
public:
	AOctPC();
	virtual void BeginPlay() override;
	virtual void PlayerTick(float Dt) override;
	bool bMenu = false; int32 Quality = 2; float Volume = 1, Sens = 1, Scale = 67; bool bVsync = false; void Apply();
	int32 Panel = 0; bool bMap = false; float MapA = 0; TArray<FString> Rows; TArray<FBox2D> Hits; TArray<int32> HitId; void Open(int32 P); void Refresh(); void Change(int32 Row, int32 Dir);
	float Fov = 72, Expo = .35f, SunH = 8.5f, SunY = 48, Walk = 1, Fps = 60; bool bSunManual = false, bInv = false, bLit = true, bSun = true, bLamps = true, bHeart = true, bFog = true, bShadow = true, bGI = true, bBloom = true, bPlants = true, bLife = true, bFps = false;
};
UCLASS() class AOctHUD : public AHUD { GENERATED_BODY() public: virtual void DrawHUD() override; void Text(const FString& S, float X, float Y, float Sc, FLinearColor C, bool bMid = true, bool bBold = true); FVector2D Measure(const FString& S, float Sc, bool bBold = true); void Key(const FString& K, const FString& S, float Y, float Fill = 0); };
UCLASS() class AOctGameMode : public AGameModeBase { GENERATED_BODY() public: AOctGameMode(); virtual void StartPlay() override; UPROPERTY() TObjectPtr<AOctDirector> Dir; };

UCLASS() class UOctTools : public UBlueprintFunctionLibrary { GENERATED_BODY() public: UFUNCTION(BlueprintCallable, Category = "Octavia") static FString KeepProportions(class USkeleton* S); };
