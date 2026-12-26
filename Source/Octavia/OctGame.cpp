#include "OctGame.h"
#include "OctTown.h"
#include "OctAnim.h"
#include "Animation/AnimSequence.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Animation/AnimInstance.h"
#include "AudioDevice.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/PostProcessComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/VolumetricCloudComponent.h"
#include "CanvasItem.h"
#include "Engine/Canvas.h"
#include "Engine/Texture2D.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "ProceduralMeshComponent.h"
#include "Rendering/SlateRenderer.h"
#include "Styling/CoreStyle.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/OverlapResult.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/GameUserSettings.h"
#include "GameFramework/SpringArmComponent.h"
#include "GroomAsset.h"
#include "GroomBindingAsset.h"
#include "GroomComponent.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Dom/JsonObject.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Serialization/JsonSerializer.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Misc/CommandLine.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "Scalability.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"
#include "UnrealClient.h"

static AOctDirector* Dir(const UObject* O) { AOctGameMode* G = Cast<AOctGameMode>(UGameplayStatics::GetGameMode(O)); return G ? G->Dir.Get() : nullptr; }
template<class T> static T* Ld(const FString& P) { FString N; P.Split(TEXT("/"), nullptr, &N, ESearchCase::CaseSensitive, ESearchDir::FromEnd); T* A = LoadObject<T>(nullptr, *(P + TEXT(".") + N)); if (!A) UE_LOG(LogTemp, Warning, TEXT("Octavia: missing %s"), *P); return A; }
static const FString GA = TEXT("/Game/Octavia/");
static float Rnd(double A, double B) { return (float)(A + (B - A) * FMath::FRand()); }

static void Hair(AActor* A, USkeletalMeshComponent* M, const FString& Who)
{
	const FString G = GA + TEXT("Groom/GR_") + Who; if (!FPackageName::DoesPackageExist(G)) return; UGroomAsset* Gr = Ld<UGroomAsset>(G); if (!Gr) return;
	UGroomComponent* C = NewObject<UGroomComponent>(A); C->SetupAttachment(M); C->SetGroomAsset(Gr); const FString B = GA + TEXT("Groom/GB_") + Who; if (FPackageName::DoesPackageExist(B)) C->SetBindingAsset(Ld<UGroomBindingAsset>(B)); if (UMaterialInterface* S = Ld<UMaterialInterface>(GA + TEXT("Mat/I/MI_") + Who + TEXT("_strand"))) for (int32 i = 0; i < FMath::Max(1, C->GetNumMaterials()); ++i) C->SetMaterial(i, S); C->RegisterComponent();
}
/** Dress a character in an assembled MetaHuman: body drives, face, hair and clothes follow. False if she has not been assembled yet. */
static bool Embody(AActor* H, USkeletalMeshComponent* M, const FString& Who, const FString& Clothes, bool bHero)
{
	const FString Dir = TEXT("/Game/MetaHumans/MHC_") + Who, BP = Dir + TEXT("/BP_MHC_") + Who; if (!FPackageName::DoesPackageExist(BP)) return false;
	struct FParts { TWeakObjectPtr<USkeletalMesh> Body, Face; TArray<TWeakObjectPtr<UMaterialInterface>> BM, FM; TWeakObjectPtr<UClass> FA; TArray<TPair<TWeakObjectPtr<UGroomAsset>, TWeakObjectPtr<UGroomBindingAsset>>> Hair; }; static TMap<FString, FParts> Cache; FParts* C = Cache.Find(Who);
	if (!C || !C->Body.IsValid())
	{
		UClass* K = LoadClass<AActor>(nullptr, *(BP + TEXT(".BP_MHC_") + Who + TEXT("_C"))); AActor* A = K ? H->GetWorld()->SpawnActor<AActor>(K, FTransform(FVector(0, 0, -50000))) : nullptr; if (!A) return false; FParts Q; TArray<USkeletalMeshComponent*> S; A->GetComponents(S);
		for (auto* X : S) { TArray<TWeakObjectPtr<UMaterialInterface>> Mt; for (int32 i = 0; i < X->GetNumMaterials(); ++i) { UMaterialInterface* U = X->GetMaterial(i); if (U) U->AddToRoot(); Mt.Add(U); } if (X->GetSkeletalMeshAsset()) X->GetSkeletalMeshAsset()->AddToRoot(); if (X->GetName() == TEXT("Body")) { Q.Body = X->GetSkeletalMeshAsset(); Q.BM = Mt; } else if (X->GetName() == TEXT("Face")) { Q.Face = X->GetSkeletalMeshAsset(); Q.FM = Mt; Q.FA = X->GetAnimClass(); } } A->Destroy();
		TArray<FAssetData> AD; IAssetRegistry& AR = FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry")).Get(); AR.GetAssetsByPath(FName(*(GA + TEXT("Hair/") + Who)), AD, true); if (!AD.Num()) AR.GetAssetsByPath(FName(*(Dir + TEXT("/Grooms"))), AD, true); for (auto& X : AD) if (auto* B = Cast<UGroomBindingAsset>(X.GetAsset())) if (UGroomAsset* G = B->GetGroom()) { B->AddToRoot(); G->AddToRoot(); Q.Hair.Add({ G, B }); }
		UE_LOG(LogTemp, Display, TEXT("Octavia: MetaHuman %s, %d hair parts"), *Who, Q.Hair.Num()); C = &Cache.Add(Who, Q); if (!C->Body.IsValid()) return false;
	}
	auto Sten = [bHero](UPrimitiveComponent* X) { if (bHero) { X->SetRenderCustomDepth(true); X->SetCustomDepthStencilValue(1); } }; M->SetSkeletalMesh(C->Body.Get()); for (int32 i = 0; i < C->BM.Num(); ++i) if (C->BM[i].IsValid()) M->SetMaterial(i, C->BM[i].Get()); Sten(M); USkeletalMeshComponent* F = nullptr;
	if (C->Face.IsValid()) { F = NewObject<USkeletalMeshComponent>(H); F->SetSkeletalMesh(C->Face.Get()); F->SetupAttachment(M); for (int32 i = 0; i < C->FM.Num(); ++i) if (C->FM[i].IsValid()) F->SetMaterial(i, C->FM[i].Get()); if (C->FA.IsValid()) F->SetAnimInstanceClass(C->FA.Get()); F->SetCollisionEnabled(ECollisionEnabled::NoCollision); if (!bHero) { F->SetForcedLOD(0); F->SetCullDistance(9000); } F->RegisterComponent(); if (!C->FA.IsValid()) F->SetLeaderPoseComponent(M); Sten(F); }
	for (auto& P : C->Hair) if (P.Key.IsValid()) { auto* X = NewObject<UGroomComponent>(H); static const bool bRigid = !FParse::Param(FCommandLine::Get(), TEXT("OctBound"));
		if (F && P.Value.IsValid() && !bRigid) { X->SetupAttachment(F); X->SetGroomAsset(P.Key.Get(), P.Value.Get()); }
		else // carried by the head bone; hair is authored on Epic's groom head, whose head bone sits at 0, 0.13, 143.36
		{ X->SetupAttachment(M, TEXT("head")); X->SetGroomAsset(P.Key.Get()); const USkeletalMesh* BM = C->Body.Get(); const int32 Hb = BM->GetRefSkeleton().FindBoneIndex(TEXT("head")); FTransform Std = Hb != INDEX_NONE ? FTransform(BM->GetComposedRefPoseMatrix(Hb)) : FTransform::Identity; Std.SetLocation(FVector(0, .13, 143.36)); Std.SetScale3D(FVector(1)); X->SetRelativeTransform(Std.Inverse()); }
		if (!bHero) X->SetCullDistance(5000); X->RegisterComponent(); Sten(X); }
	if (FPackageName::DoesPackageExist(Clothes)) { auto* X = NewObject<USkeletalMeshComponent>(H); X->SetSkeletalMesh(Ld<USkeletalMesh>(Clothes)); X->SetupAttachment(M); X->SetCollisionEnabled(ECollisionEnabled::NoCollision); if (!bHero) X->SetCullDistance(12000); X->RegisterComponent(); X->SetLeaderPoseComponent(M); Sten(X); } return true;
}
// ---------------------------------------------------------------- the cape
UOctCape::UOctCape() { PrimaryComponentTick.bCanEverTick = true; PrimaryComponentTick.TickGroup = TG_PostPhysics; }
void UOctCape::Start(USkeletalMeshComponent* B, UMaterialInterface* Mat)
{
	Body = B; const FTransform S5 = B->GetSocketTransform(TEXT("spine_05")), C = B->GetComponentTransform(); const FVector Nk = C.InverseTransformPosition(B->GetSocketLocation(TEXT("neck_01"))); P.SetNum(NX * NY); Q.SetNum(NX * NY); N.SetNum(NX * NY); UV.SetNum(NX * NY); RX.SetNum(NY);
	for (int32 i = 0; i < NX; ++i) { const float u = (float)i / (NX - 1) * 2 - 1, a = u * 1.92f; const FVector L(FMath::Sin(a) * 15.2f, -FMath::Cos(a) * 9.6f + 1.2f, -.8f - 3.4f * FMath::Square(FMath::Sin(a)) - 1.5f * (FMath::Abs(u) > .85f)); Pin.Add(S5.InverseTransformPosition(C.TransformPosition(Nk + L))); }
	const float W0 = 46; for (int32 j = 0; j < NY; ++j) { const float v = (float)j / (NY - 1); RX[j] = W0 * (1 + 1.75f * FMath::Pow(v, .75f)) / (NX - 1); for (int32 i = 0; i < NX; ++i) { const FVector T = S5.TransformPosition(Pin[i]); P[j * NX + i] = T + C.TransformVectorNoScale(FVector(((float)i / (NX - 1) * 2 - 1) * v * 14, -v * 16, -v * RY * (NY - 1))); UV[j * NX + i] = FVector2D(((float)i / (NX - 1) - .5) * RX[j] * (NX - 1) / 100, v * RY * (NY - 1) / 100); } } Q = P; Last = B->GetComponentLocation(); LastYaw = B->GetComponentRotation().Yaw;
	for (int32 j = 0; j < NY - 1; ++j) for (int32 i = 0; i < NX - 1; ++i) { const int32 a = j * NX + i; Tri.Append({ a, a + 1, a + NX, a + 1, a + NX + 1, a + NX }); }
	Sheet = NewObject<UProceduralMeshComponent>(GetOwner()); Sheet->SetupAttachment(GetOwner()->GetRootComponent()); Sheet->SetUsingAbsoluteLocation(true); Sheet->SetUsingAbsoluteRotation(true); Sheet->SetCollisionEnabled(ECollisionEnabled::NoCollision); Sheet->SetRenderCustomDepth(true); Sheet->SetCustomDepthStencilValue(1); Sheet->RegisterComponent(); Draw(true); if (Mat) Sheet->SetMaterial(0, Mat); AddTickPrerequisiteComponent(B);
}
void UOctCape::Step(float h, const TArray<FVector>& Top, float Tm)
{
	const float Drag = FMath::Pow(bWater ? .90f : .985f, h * 120) * h / Was; Was = h; /* the same cloth whatever the frame rate */ const FVector G(0, 0, bWater ? -45 : -980); const float Gu = .5f + .5f * FMath::Sin(Tm * .63f) * FMath::Sin(Tm * .27f + 1); const float Fl = Body->GetComponentLocation().Z + 2; const FVector Fwd = Body->GetComponentTransform().GetUnitAxis(EAxis::Y);
	for (int32 j = 1; j < NY; ++j) for (int32 i = 0; i < NX; ++i) { const int32 k = j * NX + i; const FVector X = P[k]; const FVector Wd = bWater ? FVector(FMath::Sin(Tm * .9f + j * .3f), FMath::Cos(Tm * .7f + i * .3f), .4f) * 38 : FVector(.72f, -.42f, .05f) * (22 + 75 * Gu) * (.6f + .8f * FMath::PerlinNoise3D(FVector(i * .22f, j * .16f - Tm * 1.7f, Tm * .5f))); const float Fc = FMath::Abs(N[k] | Wd.GetSafeNormal()); P[k] += (P[k] - Q[k]) * Drag + (G + Wd * (.35f + 1.3f * Fc) - Fwd * (bWater ? 0.f : 70.f)) * h * h; Q[k] = X; }
	for (int32 i = 0; i < NX; ++i) { P[i] = Top[i]; Q[i] = Top[i]; }
	auto Lk = [&](int32 a, int32 b, float r, float s, bool bA) { FVector D = P[b] - P[a]; const float l = D.Size(); if (l < 1e-3f) return; D *= (l - r) / l * s; if (bA) P[b] -= D; else { P[a] += D * .5f; P[b] -= D * .5f; } };
	for (int32 it = 0; it < 7; ++it)
	{
		for (int32 j = 0; j < NY; ++j) for (int32 i = 0; i < NX; ++i) { const int32 k = j * NX + i; if (j + 1 < NY) Lk(k, k + NX, RY, 1, j == 0); if (j && i + 1 < NX) Lk(k, k + 1, RX[j], .9f, false); if (j && j + 1 < NY && i + 1 < NX) { const float d = FMath::Sqrt(RY * RY + RX[j] * RX[j]); Lk(k, k + NX + 1, d, .35f, false); Lk(k + 1, k + NX, d, .35f, false); } if (j + 2 < NY) Lk(k, k + 2 * NX, RY * 2, .22f, j == 0); if (j && i + 2 < NX) Lk(k, k + 2, RX[j] * 2, .10f, false); }
		for (int32 k = NX; k < NX * NY; ++k) { for (const FCap& c : Cs) { const double t = FMath::Clamp(((P[k] - c.A) | c.Ab) * c.InvL, 0., 1.); const FVector D = P[k] - (c.A + c.Ab * t); const double l2 = D.SizeSquared(); if (l2 < c.R * c.R && l2 > 1e-6) { const float l = FMath::Sqrt(l2); P[k] += D * ((c.R - l) / l); Q[k] = FMath::Lerp(Q[k], P[k], .25f); } } { const FVector Rl = P[k] - Body->GetComponentLocation(); const float Fw = Rl | Fwd, Lim = 7 + .12f * FMath::Abs(Rl | (Fwd ^ FVector::UpVector)); if (Fw > Lim) { P[k] -= Fwd * (Fw - Lim); Q[k] = FMath::Lerp(Q[k], P[k], .4f); } } if (P[k].Z < Fl && !bWater) { P[k].Z = Fl; Q[k] = FMath::Lerp(Q[k], P[k], .5f); } }
	}
}
void UOctCape::Draw(bool bNew)
{
	const FVector O = Body->GetComponentLocation(); TArray<FVector> V; V.SetNumUninitialized(NX * NY); for (int32 k = 0; k < NX * NY; ++k) V[k] = P[k] - O; for (int32 j = 0; j < NY; ++j) for (int32 i = 0; i < NX; ++i) { const FVector A = P[j * NX + FMath::Min(i + 1, NX - 1)] - P[j * NX + FMath::Max(i - 1, 0)], B = P[FMath::Min(j + 1, NY - 1) * NX + i] - P[FMath::Max(j - 1, 0) * NX + i]; N[j * NX + i] = (B ^ A).GetSafeNormal(); }
	Sheet->SetWorldLocation(O); if (bNew) Sheet->CreateMeshSection_LinearColor(0, V, Tri, N, UV, TArray<FLinearColor>(), TArray<FProcMeshTangent>(), false); else Sheet->UpdateMeshSection_LinearColor(0, V, N, UV, TArray<FLinearColor>(), TArray<FProcMeshTangent>());
}
void UOctCape::TickComponent(float Dt, ELevelTick T, FActorComponentTickFunction* F)
{
	Super::TickComponent(Dt, T, F); if (!Body || !Sheet) return; const FVector O = Body->GetComponentLocation(); if (FVector::Dist(O, Last) > 220) { const FVector D = O - Last; for (int32 k = 0; k < P.Num(); ++k) { P[k] += D; Q[k] += D; } } Last = O;
	{ const float Y = Body->GetComponentRotation().Yaw, Dy = FMath::FindDeltaAngleDegrees(LastYaw, Y); LastYaw = Y; if (FMath::Abs(Dy) > .01f) { const FQuat R(FVector::UpVector, FMath::DegreesToRadians(Dy * (FMath::Abs(Dy) > 45 ? 1.f : .72f))); for (int32 k = 0; k < P.Num(); ++k) { P[k] = O + R.RotateVector(P[k] - O); Q[k] = O + R.RotateVector(Q[k] - O); } } } // the cloth turns with her; a little lags behind
	const FTransform S5 = Body->GetSocketTransform(TEXT("spine_05")); TArray<FVector> Top, Mid; for (int32 i = 0; i < NX; ++i) Top.Add(S5.TransformPosition(Pin[i])); const TArray<FVector> Old(P.GetData(), NX); if (Dt <= 0) return;
	{ auto L = [&](const TCHAR* K) { return Body->GetSocketLocation(K); }; auto Cap = [&](const FVector& A, const FVector& B, float R) { const FVector Ab = B - A; Cs.Add({ A, Ab, R, 1 / FMath::Max(Ab.SizeSquared(), 1.) }); }; Cs.Reset(); Cap(L(TEXT("pelvis")), S5.TransformPosition(FVector::ZeroVector), 14.5f); // the body she wears it over, looked up once a frame
	const FVector Ul = L(TEXT("upperarm_l")), Ur = L(TEXT("upperarm_r")), Ll = L(TEXT("lowerarm_l")), Lr = L(TEXT("lowerarm_r")), Kl = L(TEXT("calf_l")), Kr = L(TEXT("calf_r")); Cap(Ul, Ll, 7.f); Cap(Ur, Lr, 7.f); Cap(L(TEXT("clavicle_l")), Ul, 8.f); Cap(L(TEXT("clavicle_r")), Ur, 8.f); Cap(L(TEXT("thigh_l")), Kl, 13.5f); Cap(L(TEXT("thigh_r")), Kr, 13.5f); Cap(Kl, L(TEXT("foot_l")), 8.f); Cap(Kr, L(TEXT("foot_r")), 8.f); Cap(Ll, L(TEXT("hand_l")), 5.f); Cap(Lr, L(TEXT("hand_r")), 5.f); }
	// every frame is cut into equal slices of about 1/120 s that fill it exactly. Fixed slices left some frames with one and some with two, and the cloth trembled at 60 to 80 frames a second
	const float D = FMath::Min(Dt, .05f); const int32 n = FMath::Clamp(FMath::CeilToInt(D * 120 - .3f), 1, 6); const float h = D / n; Mid.SetNum(NX); for (int32 s = 0; s < n; ++s) { for (int32 i = 0; i < NX; ++i) Mid[i] = FMath::Lerp(Old[i], Top[i], (s + 1.f) / n); Step(h, Mid, GetWorld()->GetTimeSeconds() + s * h); }
	Draw(false);
}
// ---------------------------------------------------------------- heroine
AOctHero::AOctHero()
{
	PrimaryActorTick.bCanEverTick = true; GetCapsuleComponent()->InitCapsuleSize(32, 86); bUseControllerRotationYaw = false;
	UCharacterMovementComponent* M = GetCharacterMovement(); M->bOrientRotationToMovement = true; M->RotationRate = FRotator(0, 620, 0); M->MaxWalkSpeed = 210; M->MaxAcceleration = 1500; M->BrakingDecelerationWalking = 1500; M->GroundFriction = 9; M->JumpZVelocity = 420; M->AirControl = .3; M->MaxStepHeight = 48; M->SetWalkableFloorAngle(52); M->bEnablePhysicsInteraction = true; M->PushForceFactor = 90000;
	Arm = CreateDefaultSubobject<USpringArmComponent>(TEXT("Arm")); Arm->SetupAttachment(RootComponent); Arm->TargetArmLength = 340; Arm->SocketOffset = FVector(0, 38, 18); Arm->TargetOffset = FVector(0, 0, 52); Arm->bUsePawnControlRotation = true; Arm->bEnableCameraLag = false; Arm->bDoCollisionTest = true; Arm->ProbeSize = 14;
	Cam = CreateDefaultSubobject<UCameraComponent>(TEXT("Cam")); Cam->SetupAttachment(Arm, USpringArmComponent::SocketName); Cam->FieldOfView = 72;
	GetMesh()->SetRelativeLocationAndRotation(FVector(0, 0, -88), FRotator(0, -90, 0)); GetMesh()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}
void AOctHero::Steer(float Dt)
{
	APlayerController* P = Cast<APlayerController>(GetController()); if (!P || bLocked) return; if (AOctPC* Q = Cast<AOctPC>(P)) if (Q->Panel) return;
	const float S = Cast<AOctPC>(P) ? Cast<AOctPC>(P)->Sens : 1; float mx = 0, my = 0; P->GetInputMouseDelta(mx, my);
	P->AddYawInput(mx * .9f * S); { AOctPC* Q = Cast<AOctPC>(P); P->AddPitchInput((Q && Q->bInv ? 1 : -1) * my * .9f * S); } // the engine negates pitch input, so mouse up must be sent as negative
	auto Dz = [](float v) { return FMath::Abs(v) < .18f ? 0.f : v; };
	P->AddYawInput(Dz(P->GetInputAnalogKeyState(EKeys::Gamepad_RightX)) * 55 * Dt * S); P->AddPitchInput(-Dz(P->GetInputAnalogKeyState(EKeys::Gamepad_RightY)) * 40 * Dt * S);
	FVector2D V(Dz(P->GetInputAnalogKeyState(EKeys::Gamepad_LeftY)), Dz(P->GetInputAnalogKeyState(EKeys::Gamepad_LeftX)));
	if (P->IsInputKeyDown(EKeys::W) || P->IsInputKeyDown(EKeys::Up)) V.X += 1; if (P->IsInputKeyDown(EKeys::S) || P->IsInputKeyDown(EKeys::Down)) V.X -= 1; if (P->IsInputKeyDown(EKeys::D) || P->IsInputKeyDown(EKeys::Right)) V.Y += 1; if (P->IsInputKeyDown(EKeys::A) || P->IsInputKeyDown(EKeys::Left)) V.Y -= 1;
	V = V.GetClampedToMaxSize(1); const FRotationMatrix R(FRotator(0, P->GetControlRotation().Yaw, 0)); if (!bUnder) AddMovementInput(bFly ? P->GetControlRotation().Vector() : R.GetUnitAxis(EAxis::X), V.X); AddMovementInput(R.GetUnitAxis(EAxis::Y), V.Y);
	const float Wk = Cast<AOctPC>(P) ? Cast<AOctPC>(P)->Walk : 1; if (bFly) { AddMovementInput(FVector::UpVector, (P->IsInputKeyDown(EKeys::SpaceBar) ? 1 : 0) - (P->IsInputKeyDown(EKeys::LeftControl) ? 1 : 0)); GetCharacterMovement()->MaxFlySpeed = (P->IsInputKeyDown(EKeys::LeftShift) ? 3000 : 1000) * Wk; }
	if (bSwim) { AddMovementInput(bUnder ? P->GetControlRotation().Vector() : R.GetUnitAxis(EAxis::X), V.X * (bUnder ? 1 : 0)); }
	GetCharacterMovement()->MaxWalkSpeed = Wk * (P->IsInputKeyDown(EKeys::LeftShift) || P->IsInputKeyDown(EKeys::Gamepad_LeftThumbstick) ? 480 : 210);
	if (bFly || bSwim) {} else if (P->WasInputKeyJustPressed(EKeys::SpaceBar) || P->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Bottom)) Jump(); else if (P->WasInputKeyJustReleased(EKeys::SpaceBar) || P->WasInputKeyJustReleased(EKeys::Gamepad_FaceButton_Bottom)) StopJumping();
	if (P->WasInputKeyJustPressed(EKeys::MouseScrollUp)) Zoom -= 35; if (P->WasInputKeyJustPressed(EKeys::MouseScrollDown)) Zoom += 35; Zoom = FMath::Clamp(Zoom, 150.f, 620.f);
	if (P->WasInputKeyJustPressed(EKeys::E) || P->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Left)) if (AOctDirector* D = Dir(this)) D->Interact(this);
}
void AOctHero::Tick(float Dt)
{
	Super::Tick(Dt); Steer(Dt); Arm->TargetArmLength = FMath::FInterpTo(Arm->TargetArmLength, Zoom, Dt, 6);
	AOctDirector* D = Dir(this); if (!D) return; const FVector P = GetActorLocation(); FOctTown& T = FOctTown::Get(); const bool bG = GetCharacterMovement()->IsMovingOnGround(); const float St = T.Street(P.X, P.Y);
	if (bG) { Stride += FVector::Dist2D(P, LastPos); const float Need = GetVelocity().Size2D() > 330 ? 125 : 72; if (Stride > Need) { Stride = 0; D->Say(FString::Printf(TEXT("Step_%s_%d"), D->InHouse >= 0 ? TEXT("Wood") : St < 60 ? TEXT("Stone") : TEXT("Grass"), FMath::RandRange(0, 5)), P - FVector(0, 0, 80), .5f, Rnd(.93f, 1.07f)); if (FMath::RandRange(0, 3) == 0) D->Say(FString::Printf(TEXT("Cloth_%d"), FMath::RandRange(0, 2)), P, .22f); } }
	LastPos = P; SafeT += Dt; if (bG && St < -40 && SafeT > .5f) { Safe = P; SafeT = 0; }
	if (D->VoidState == 0 && !bFly && D->InHouse < 0) Swim(Dt);
	const bool bWet = false, bLost = D->VoidState == 0 && D->InHouse < 0 && !bSwim && (St > 9000 || P.Z < -1500);
	if ((LogT -= Dt) < 0) { LogT = 2; UE_LOG(LogTemp, Display, TEXT("OCTPOS %.0f %.0f %.0f yaw %.0f pitch %.0f"), P.X, P.Y, P.Z, GetControlRotation().Yaw, FRotator::NormalizeAxis(GetControlRotation().Pitch)); }
	if (!bFly && (bWet || bLost) && !Safe.IsZero()) { if (bWet) { D->Say(TEXT("Splash"), P, 1); D->Line = TEXT("Cold! You climb back out."); D->LineT = 3; } GetCharacterMovement()->StopMovementImmediately(); SetActorLocation(Safe + FVector(0, 0, 20), false, nullptr, ETeleportType::ResetPhysics); }
}

static const float WaterZ = -155;
void AOctHero::Swim(float Dt)
{
	FOctTown& T = FOctTown::Get(); AOctDirector* D = Dir(this); UCharacterMovementComponent* M = GetCharacterMovement(); APlayerController* PC = Cast<APlayerController>(GetController()); FVector P = GetActorLocation(); const bool bIn = T.Canal(P.X, P.Y) < 15;
	const float Eye = P.Z + 62; const bool bWasUnder = bUnder; bUnder = bSwim && Eye < WaterZ; Wet = bSwim ? 1 : FMath::Max(0.f, Wet - Dt / 75);
	if (Climb >= 0) { Climb += Dt * 1.5f; const float a = FMath::Clamp(Climb, 0.f, 1.f), u = FMath::SmoothStep(0.f, 1.f, FMath::Min(a * 1.7f, 1.f)), v = FMath::SmoothStep(0.f, 1.f, FMath::Clamp(a * 2 - 1, 0.f, 1.f)); SetActorLocation(FVector(FMath::Lerp(ClimbA.X, ClimbB.X, v), FMath::Lerp(ClimbA.Y, ClimbB.Y, v), FMath::Lerp(ClimbA.Z, ClimbB.Z, u))); if (Climb >= 1) { Climb = -1; bSwim = false; SetActorEnableCollision(true); M->SetMovementMode(MOVE_Falling); } return; }
	if (!bSwim && bIn && P.Z - 20 < WaterZ) { bSwim = true; D->Say(TEXT("Splash"), P, FMath::Clamp(-GetVelocity().Z / 700, .35f, 1.f)); M->SetMovementMode(MOVE_Flying); M->Velocity *= .35f; M->BrakingDecelerationFlying = 170; M->MaxAcceleration = 420; for (int32 i = 0; i < 26; ++i) D->Drip(FVector(P.X + Rnd(-50, 50), P.Y + Rnd(-50, 50), WaterZ), 0, true); }
	if (bSwim && PC && !bLocked)
	{
		const bool bFast = PC->IsInputKeyDown(EKeys::LeftShift); M->MaxFlySpeed = bFast ? 330 : 190; float Up = (PC->IsInputKeyDown(EKeys::SpaceBar) ? 1.f : 0.f) - (PC->IsInputKeyDown(EKeys::LeftControl) || PC->IsInputKeyDown(EKeys::C) ? 1.f : 0.f);
		const float Float = WaterZ - 38; // resting depth of the body centre: head clear of the water
		if (bUnder || Up < 0) AddMovementInput(FVector::UpVector, Up); else { const float Bob = 3 * FMath::Sin(GetWorld()->GetTimeSeconds() * 1.7f); M->Velocity.Z = FMath::FInterpTo(M->Velocity.Z, (Float + Bob - P.Z) * 3.f, Dt, 6); }
		if (Up == 0 && bUnder && M->GetLastInputVector().IsNearlyZero()) M->Velocity.Z += 26 * Dt; if (P.Z > Float + 8) M->Velocity.Z = FMath::Min(M->Velocity.Z, 0.f);
		const FVector F = GetActorForwardVector(); StrokeT -= Dt * (GetVelocity().Size() / 160 + .15f); if (StrokeT < 0) { StrokeT = 1.15f; D->Say(TEXT("Water_L"), P, .0f); if (!bUnder) D->Say(TEXT("Splash"), P + F * 60, .10f, Rnd(1.5, 1.9)); }
		if (!bUnder && (PC->IsInputKeyDown(EKeys::W) || PC->IsInputKeyDown(EKeys::SpaceBar))) for (float d : { 55.f, 85.f, 120.f, 160.f }) { const FVector Q = P + F * d; if (T.Canal(Q.X, Q.Y) > 25) { FHitResult R; if (GetWorld()->LineTraceSingleByChannel(R, Q + FVector(0, 0, 420), Q - FVector(0, 0, 60), ECC_Pawn) && R.ImpactPoint.Z > WaterZ && R.ImpactPoint.Z - WaterZ < 260) { ClimbA = P; ClimbB = R.ImpactPoint + F * 25 + FVector(0, 0, 90); Climb = 0; SetActorEnableCollision(false); D->Say(TEXT("Splash"), P, .3f, 1.4f); return; } } }
	}
	{ UAnimInstance* I = GetMesh()->GetAnimInstance(); const int32 Want = !bSwim ? 0 : GetVelocity().Size() > 55 ? 2 : 1; if (I && Want != SwimAct) { SwimAct = Want; if (!Want) I->StopAllMontages(.35f); else if (UAnimSequence* A = Ld<UAnimSequence>(GA + TEXT("Gestures/AN_P_") + (Want == 2 ? TEXT("Swim") : TEXT("Tread")))) I->PlaySlotAnimationAsDynamicMontage(A, TEXT("DefaultSlot"), .35f, .35f, 1, 9999); } }
	if (bSwim && !bIn && P.Z > WaterZ - 30) { bSwim = false; M->SetMovementMode(MOVE_Falling); }
	if (!bSwim && M->MaxAcceleration < 1000 && !bFly) M->MaxAcceleration = 1500;
	const float Pitch = bSwim ? (bUnder ? -78 : -58) * FMath::Clamp(GetVelocity().Size() / 150, 0.f, 1.f) : 0; const FRotator Rw = GetMesh()->GetRelativeRotation(); GetMesh()->SetRelativeRotation(FMath::RInterpTo(Rw, FRotator(0, -90, -Pitch), Dt, 4));
	if (Cape) Cape->bWater = bSwim;
	if (Wet > .05f && !bSwim) { DripT -= Dt; if (DripT < 0) { DripT = FMath::Lerp(.5f, .03f, Wet); D->Drip(P + FVector(Rnd(-24, 24), Rnd(-24, 24), Rnd(-60, 45)), 0, true); } }
	if (bUnder && FMath::FRand() < Dt * 5) D->Drip(P + FVector(0, 0, 60) + GetActorForwardVector() * 25, -1, true);
}

// ---------------------------------------------------------------- townsfolk, animals, birds
AOctLife::AOctLife()
{
	PrimaryActorTick.bCanEverTick = true; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); Mesh = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("Mesh")); Mesh->SetupAttachment(RootComponent); Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision); Mesh->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered; Mesh->bEnableUpdateRateOptimizations = true;
}
void AOctLife::Setup(const FString& MP, const FString& Mv, const FString& Rs, float S, float YawFix)
{
	Mesh->SetSkeletalMesh(Ld<USkeletalMesh>(MP)); Mesh->SetAnimInstanceClass(UOctAnim::StaticClass()); Mesh->SetRelativeRotation(FRotator(0, YawFix, 0)); if (!Mv.IsEmpty()) MoveA = Ld<UAnimSequence>(Mv); if (!Rs.IsEmpty()) RestA = Ld<UAnimSequence>(Rs); Speed = S; Phase = FMath::FRand() * 10; Play(Mode ? MoveA : RestA, true);
}
void AOctLife::Play(UAnimSequence* A, bool bLoop) { if (!A || A == Now) return; Now = A; if (UOctAnim* I = Cast<UOctAnim>(Mesh->GetAnimInstance())) I->Play(A, bLoop, Kind == TEXT("Person") ? .30f : .22f); else Mesh->PlayAnimation(A, bLoop); }
/** Ground speed at which each walk clip's feet do not slide. Cat, dog, deer: measured from the clips by Tools/check/strides.py; a rabbit is in the air for its whole hop.
	People: the pace this game was tuned to, until Tools/ue/stride.py has measured the real clip and written Content/Data/strides.json. */
static float Natural(const FString& Kind)
{
	static TMap<FString, float> Measured; static bool bRead = false; if (!bRead) { bRead = true; FString S; TSharedPtr<FJsonObject> J; const FString F = FPaths::ProjectContentDir() / TEXT("Data/strides.json"); if (FPaths::FileExists(F) && FFileHelper::LoadFileToString(S, *F) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S), J)) for (auto& KV : J->Values) Measured.Add(FString(KV.Key), (float)KV.Value->AsNumber()); }
	if (const float* M = Measured.Find(Kind)) if (*M > 20) return *M;
	return Kind == TEXT("Person") ? 150 : Kind == TEXT("Cat") ? 43 : Kind == TEXT("Dog") ? 119 : Kind == TEXT("Deer") ? 132 : Kind == TEXT("Rabbit") ? 90 : 0;
}
void AOctLife::Greet(const FVector& From) { Greeting = WaveA ? FMath::Clamp(WaveA->GetPlayLength() - .15f, 1.5f, 6.f) : 2.5f; if (!bTurnBack) RestRot = GetActorRotation(); GreetYaw = (From - GetActorLocation()).Rotation().Yaw; bTurnBack = Mode == 0; Now = nullptr; Play(WaveA, false); }
/** Show what this person is doing. Where they go and why is worked out in OctLives.cpp. */
void AOctLife::Routine()
{
	AOctDirector* D = Dir(this); if (!D || Who < 0 || Who >= (int32)D->Lives.P.size()) return; OctLives::FPerson& Q = D->Lives.P[Who]; Q.bHold = false;
	const OctLives::FVec At = Q.Shown(); SetActorHiddenInGame(Q.bHidden); SetActorLocationAndRotation(FVector(At.X, At.Y, At.Z), FRotator(0, FRotator::NormalizeAxis(Q.Yaw), 0)); if (Q.bHidden) return;
	static const TCHAR* Names[] = { TEXT(""), TEXT(""), TEXT("Wave"), TEXT("TalkA"), TEXT("TalkB"), TEXT("Drink"), TEXT("Sweep"), TEXT("WarmHands"), TEXT("Sit"), TEXT("SitTalk") }; // same order as OctLives::EAct
	UAnimSequence* A = Q.Act == OctLives::EAct::Walk ? MoveA.Get() : RestA.Get(); if (auto* F = Acts.Find(Names[(int32)Q.Act])) if (*F) A = *F; Play(A, true);
}
/** The same for a cat, dog, deer or rabbit: OctBeasts.cpp decides, this shows it. */
void AOctLife::Creature()
{
	AOctDirector* D = Dir(this); if (!D || Pack < 0 || Pack >= (int32)D->Beasts.B.size()) return; const OctLives::FBeast& Q = D->Beasts.B[Pack]; SetActorHiddenInGame(Q.bHidden); SetActorLocationAndRotation(FVector(Q.Pos.X, Q.Pos.Y, Q.Pos.Z), FRotator(0, FRotator::NormalizeAxis(Q.Yaw), 0)); if (Q.bHidden) return;
	UAnimSequence* A = RestA; switch (Q.Do) { case OctLives::EDo::Walk: A = MoveA; break; case OctLives::EDo::Run: A = RunA ? RunA : MoveA; break; case OctLives::EDo::Sit: if (SitA) A = SitA; break; case OctLives::EDo::Graze: if (GrazeA) A = GrazeA; break; case OctLives::EDo::Petted: if (PetA) A = PetA; break; default: break; } Play(A, true);
}
void AOctLife::Tick(float Dt)
{
	Super::Tick(Dt); Phase += Dt; FOctTown& T = FOctTown::Get();
	{ const FVector Here = GetActorLocation(); Pace = FMath::FInterpTo(Pace, (float)FMath::Min(FVector::Dist2D(Here, PaceWas) / FMath::Max(Dt, .001f), 400.), Dt, 8.f); PaceWas = Here; if (UOctAnim* I = Cast<UOctAnim>(Mesh->GetAnimInstance())) { I->Rate = Now == MoveA ? OctClipRate(Pace, Natural(Kind)) : 1.f; I->Advance(Dt); } } // feet keep step with the real ground speed
	if (Greeting > 0 || bTurnBack) { FRotator R = GetActorRotation(); const float To = Greeting > 0 ? GreetYaw : RestRot.Yaw, Gap = FMath::Abs(FMath::FindDeltaAngleDegrees(R.Yaw, To)); R.Yaw = FMath::FixedTurn(R.Yaw, To, FMath::Clamp(Gap * 5, 25.f, 220.f) * Dt); SetActorRotation(R); if (AOctDirector* D = Dir(this)) if (Who >= 0 && Who < (int32)D->Lives.P.size()) { OctLives::FPerson& Q = D->Lives.P[Who]; Q.bHold = Greeting > 0; Q.Yaw = R.Yaw; SetActorLocation(FVector(Q.Pos.X, Q.Pos.Y, Q.Pos.Z)); } }
	if (Greeting > 0) { Greeting -= Dt; if (Greeting <= 0) { if (Mode == 1) Routine(); else Play(RestA, true); } return; }
	if (bTurnBack && FMath::Abs(FMath::FindDeltaAngleDegrees(GetActorRotation().Yaw, RestRot.Yaw)) < 1) bTurnBack = false;
	const FVector P = GetActorLocation();
	if (Mode == 1) Routine();
	else if (Mode == 2)
	{
		AOctDirector* D = Dir(this); Lift = FMath::FInterpTo(Lift, D && D->Awake > .4f ? 700.f : 0.f, Dt, .5f); const float A = Phase * Speed / Radius; const FVector N = Home + FVector(FMath::Cos(A) * Radius, FMath::Sin(A) * Radius * .8f, Height + Lift + 140 * FMath::Sin(A * 2.3f + Side)); SetActorRotation(FRotator(0, (N - P).Rotation().Yaw, 12)); SetActorLocation(N);
	}
	else if (Mode == 4) Creature();
	else if (Mode == 3) // ducks and fish
	{
		if (Pause > 0) { Pause -= Dt; Play(RestA, true); return; }
		FVector To = Goal - P; To.Z = 0; if (To.Size() < 30) { Pause = 1; for (int32 k = 0; k < 12; ++k) { Goal = Home + FVector(Rnd(-Radius, Radius), Rnd(-Radius, Radius), 0); if (T.Canal(Goal.X, Goal.Y) < -90) break; Goal = P; } return; }
		Play(MoveA, true); { FRotator Rt = GetActorRotation(); Rt.Yaw = FMath::FixedTurn(Rt.Yaw, To.Rotation().Yaw, 140 * Dt); SetActorRotation(Rt); if (FMath::Abs(FMath::FindDeltaAngleDegrees(Rt.Yaw, To.Rotation().Yaw)) > 60) return; }
		FVector N = P + To.GetSafeNormal() * Speed * Dt; N.Z = Kind == TEXT("Fish") ? Height + 12 * FMath::Sin(Phase * .7f + Side) : -157 + 2 * FMath::Sin(Phase * 1.6f); SetActorLocation(N);
	}
}

// ---------------------------------------------------------------- the town itself
AOctDirector::AOctDirector() { PrimaryActorTick.bCanEverTick = true; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); }
UStaticMesh* AOctDirector::M(const FString& N) { return Ld<UStaticMesh>(GA + TEXT("World/SM_") + N); }
UStaticMeshComponent* AOctDirector::Put(const FString& N, bool bCol, bool bHid)
{
	UStaticMesh* S = M(N); if (!S) return nullptr; UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetStaticMesh(S); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(RootComponent); C->SetCollisionProfileName(bCol ? TEXT("BlockAll") : TEXT("NoCollision")); if (bHid) { C->SetHiddenInGame(true); C->SetCastShadow(false); } C->RegisterComponent(); return C;
}
USoundBase* AOctDirector::Snd(const FString& N) { if (auto* F = Sounds.Find(N)) return *F; USoundBase* S = Ld<USoundBase>(GA + TEXT("Audio/") + N); Sounds.Add(N, S); return S; }
void AOctDirector::Say(const FString& N, const FVector& P, float V, float Pt) { if (USoundBase* S = Snd(N)) UGameplayStatics::PlaySoundAtLocation(this, S, P, FRotator::ZeroRotator, V, Pt, 0, N.StartsWith(TEXT("Bell")) || N == TEXT("HeartAwake") ? Far : Near); }
void AOctDirector::Loop(const FString& N, float V, const FVector* P, float Fall)
{
	USoundBase* S = Snd(N); if (!S) return; UAudioComponent* A = NewObject<UAudioComponent>(this); A->SetupAttachment(RootComponent); A->SetSound(S); A->SetVolumeMultiplier(V); A->bAutoActivate = false;
	if (P) { A->SetWorldLocation(*P); A->bAllowSpatialization = true; A->bOverrideAttenuation = true; A->AttenuationOverrides.AttenuationShapeExtents = FVector(200); A->AttenuationOverrides.FalloffDistance = Fall; } else A->bAllowSpatialization = false; A->RegisterComponent(); A->Play(FMath::FRand());
}
void AOctDirector::Lights()
{
	Sun = NewObject<UDirectionalLightComponent>(this); Sun->SetupAttachment(RootComponent); Sun->SetMobility(EComponentMobility::Movable); Sun->SetWorldRotation(FRotator(-8.5, 48, 0)); Sun->Intensity = 14; Sun->LightColor = FColor(255, 214, 170); Sun->bAtmosphereSunLight = true; Sun->LightSourceAngle = 1.1; Sun->VolumetricScatteringIntensity = 1.6; Sun->RegisterComponent();
	Moon = NewObject<UDirectionalLightComponent>(this); Moon->SetupAttachment(RootComponent); Moon->SetMobility(EComponentMobility::Movable); Moon->SetWorldRotation(FRotator(-42, 200, 0)); Moon->Intensity = 0; Moon->LightColor = FColor(150, 180, 255); Moon->ForwardShadingPriority = 0; Moon->SetAtmosphereSunLight(true); Moon->SetAtmosphereSunLightIndex(1); Moon->RegisterComponent();
	auto* Atm = NewObject<USkyAtmosphereComponent>(this); Atm->SetupAttachment(RootComponent); Atm->MieScatteringScale = .009; Atm->RegisterComponent();
	if (UMaterialInterface* CM = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/EngineSky/VolumetricClouds/m_SimpleVolumetricCloud_Inst.m_SimpleVolumetricCloud_Inst"))) { auto* Cl = NewObject<UVolumetricCloudComponent>(this); Cl->SetupAttachment(RootComponent); Cl->Material = CM; Cl->RegisterComponent(); }
	auto* Sky = NewObject<USkyLightComponent>(this); Sky->SetupAttachment(RootComponent); Sky->SetMobility(EComponentMobility::Movable); Sky->bRealTimeCapture = true; Sky->Intensity = 2.2; Sky->bLowerHemisphereIsBlack = false; Sky->RegisterComponent();
	Fog = NewObject<UExponentialHeightFogComponent>(this); Fog->SetupAttachment(RootComponent); Fog->SetWorldLocation(FVector(0, 0, -200)); Fog->FogDensity = .011; Fog->FogHeightFalloff = .09; Fog->bEnableVolumetricFog = true; Fog->VolumetricFogScatteringDistribution = .55; Fog->VolumetricFogExtinctionScale = 1.1; Fog->VolumetricFogDistance = 9000; Fog->RegisterComponent();
	PP = NewObject<UPostProcessComponent>(this); PP->SetupAttachment(RootComponent); PP->bUnbound = true; FPostProcessSettings& S = PP->Settings;
	S.bOverride_AutoExposureMinBrightness = S.bOverride_AutoExposureMaxBrightness = S.bOverride_AutoExposureBias = true; S.AutoExposureMinBrightness = -1.5; S.AutoExposureMaxBrightness = 3; S.AutoExposureBias = .35; S.bOverride_BloomIntensity = true; S.BloomIntensity = .75; S.bOverride_VignetteIntensity = true; S.VignetteIntensity = .3; S.bOverride_WhiteTemp = true; S.WhiteTemp = 5900; S.bOverride_ColorSaturation = true; S.ColorSaturation = FVector4(1.05, 1.05, 1.05, 1); S.bOverride_MotionBlurAmount = true; S.MotionBlurAmount = .15; RealityM = Ld<UMaterialInterface>(GA + TEXT("Mat/M_reality")); if (RealityM) S.WeightedBlendables.Array.Add(FWeightedBlendable(0.f, RealityM)); PP->RegisterComponent();
	MapT = Ld<UTexture2D>(GA + TEXT("Tex/T_Map")); { auto* B = NewObject<UBoxComponent>(this); B->SetupAttachment(RootComponent); B->SetBoxExtent(FVector(90000, 90000, 50)); B->SetWorldLocation(FVector(0, 0, 900000 - 50)); B->SetCollisionProfileName(TEXT("BlockAll")); B->RegisterComponent(); }
	if (UStaticMesh* Sp = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"))) { Drops = NewObject<UInstancedStaticMeshComponent>(this); Drops->SetStaticMesh(Sp); Drops->SetupAttachment(RootComponent); Drops->SetCollisionEnabled(ECollisionEnabled::NoCollision); Drops->SetCastShadow(false); if (UMaterialInterface* DM = Ld<UMaterialInterface>(GA + TEXT("Mat/M_drop"))) Drops->SetMaterial(0, DM); Drops->RegisterComponent(); TArray<FTransform> X; X.Init(FTransform(FQuat::Identity, FVector(0, 0, -90000), FVector(.001)), 170); Drops->AddInstances(X, false, true); }
	if (USoundBase* Sv = Snd(TEXT("Wind_L"))) { VoidS = NewObject<UAudioComponent>(this); VoidS->SetupAttachment(RootComponent); VoidS->SetSound(Sv); VoidS->bAllowSpatialization = false; VoidS->bAutoActivate = false; VoidS->SetPitchMultiplier(.45f); VoidS->RegisterComponent(); }
	auto Lamp = [&](const FVector& P, float I, float R, FLinearColor C, float Draw) { auto* L = NewObject<UPointLightComponent>(this); L->SetupAttachment(RootComponent); L->SetMobility(EComponentMobility::Movable); L->SetWorldLocation(P); L->IntensityUnits = ELightUnits::Candelas; L->Intensity = I; L->AttenuationRadius = R; L->SetLightColor(C); L->SetCastShadows(false); L->SourceRadius = 8; L->MaxDrawDistance = Draw; L->MaxDistanceFadeRange = Draw * .25; L->VolumetricScatteringIntensity = 0; L->RegisterComponent(); return L; };
	FOctTown& T = FOctTown::Get(); const FLinearColor W(1, .56, .22);
	for (const TCHAR* K : { TEXT("LampPost"), TEXT("WallLamp") }) if (auto* A = T.Instances.Find(K)) { UStaticMesh* S2 = M(K); const FBox B = S2 ? S2->GetBoundingBox() : FBox(FVector(-10), FVector(10)); for (auto& X : *A) LampL.Add(Lamp(X.TransformPosition(FVector(B.GetCenter().X, B.GetCenter().Y, (K[0] == 'L' ? 262.f : -25.f))) , 3.2, 900, W, 5200)); }
	HeartLight = Lamp(T.Heart + FVector(0, 0, 260), 60, 2600, FLinearColor(1, .6, .3), 0);
}
void AOctDirector::Props()
{
	FOctTown& T = FOctTown::Get(); const TSet<FString> Loose = { TEXT("Barrel"), TEXT("Pot"), TEXT("FruitCrate") }, Solid = { TEXT("Crates"), TEXT("Barrels"), TEXT("Sacks"), TEXT("Stall_Bread"), TEXT("Stall_Fruit"), TEXT("Stall_Pottery"), TEXT("Well"), TEXT("Table"), TEXT("Bench"), TEXT("HandCart"), TEXT("Nook") };
	auto Box = [&](const FTransform& X, const FBox& B, float Thin) { auto* C = NewObject<UBoxComponent>(this); C->SetupAttachment(RootComponent); FVector E = B.GetExtent(); if (Thin > 0) E.X = E.Y = Thin; { const FVector At = X.TransformPosition(Thin > 0 ? FVector::ZeroVector : B.GetCenter()); Lives.W.Solids.push_back({ At.X, At.Y, X.Rotator().Yaw, E.X * X.GetScale3D().X, E.Y * X.GetScale3D().Y }); } C->SetBoxExtent(E); C->SetWorldTransform(FTransform(X.GetRotation(), X.TransformPosition(Thin > 0 ? FVector(0, 0, B.GetCenter().Z) : B.GetCenter()), X.GetScale3D())); C->SetCollisionProfileName(TEXT("BlockAll")); if (Thin > 0) C->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore); C->RegisterComponent(); };
	// what stands at body height, where the whole mesh is wider than that: awnings and cart shafts must not push people away. Engine space, front +Y. Tools/check/walls.py reads this table.
	const TMap<FString, TArray<FBox>> Body = {
		{ TEXT("Stall_Bread"), { FBox(FVector(-130, -22, 0), FVector(130, 87, 212)), FBox(FVector(-130, -87, 0), FVector(-114, -71, 250)), FBox(FVector(114, -87, 0), FVector(130, -71, 250)) } },
		{ TEXT("Stall_Fruit"), { FBox(FVector(-130, -22, 0), FVector(130, 87, 212)), FBox(FVector(-130, -87, 0), FVector(-114, -71, 250)), FBox(FVector(114, -87, 0), FVector(130, -71, 250)) } },
		{ TEXT("Stall_Pottery"), { FBox(FVector(-130, -22, 0), FVector(130, 87, 212)), FBox(FVector(-130, -87, 0), FVector(-114, -71, 250)), FBox(FVector(114, -87, 0), FVector(130, -71, 250)) } },
		{ TEXT("HandCart"), { FBox(FVector(-70, -124, 0), FVector(70, 100, 126)) } },
		{ TEXT("Well"), { FBox(FVector(-112, -60, 0), FVector(112, 60, 280)), FBox(FVector(-60, -112, 0), FVector(60, 112, 100)) } } };
	const int32 NookN = 9;
	for (auto& KV : T.Instances)
	{
		const FString& N = KV.Key; UStaticMesh* S = M(N); if (!S || !KV.Value.Num()) continue; const FBox B = S->GetBoundingBox();
		if (Loose.Contains(N)) { for (auto& X : KV.Value) { AActor* A = GetWorld()->SpawnActor<AActor>(); auto* C = NewObject<UBoxComponent>(A); A->SetRootComponent(C); C->SetBoxExtent(B.GetExtent() * .94f); C->SetWorldTransform(FTransform(X.GetRotation(), X.TransformPosition(B.GetCenter()) + FVector(0, 0, 3), X.GetScale3D())); C->SetCollisionProfileName(TEXT("PhysicsActor")); C->RegisterComponent(); C->SetMassOverrideInKg(NAME_None, N == TEXT("Barrel") ? 45 : 12); auto* V = NewObject<UStaticMeshComponent>(A); V->SetStaticMesh(S); V->SetupAttachment(C); V->SetRelativeLocation(-B.GetCenter()); V->SetCollisionEnabled(ECollisionEnabled::NoCollision); V->RegisterComponent(); C->SetLinearDamping(.4f); C->SetAngularDamping(.8f); C->SetSimulatePhysics(true); C->PutRigidBodyToSleep(); } continue; }
		const bool bGrass = N.StartsWith(TEXT("Grass")) || N == TEXT("Reeds"); UInstancedStaticMeshComponent* C = bGrass ? NewObject<UHierarchicalInstancedStaticMeshComponent>(this) : NewObject<UInstancedStaticMeshComponent>(this);
		C->SetStaticMesh(S); C->SetupAttachment(RootComponent); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); if (bGrass) { C->SetCastShadow(false); C->bAffectDistanceFieldLighting = false; C->SetCullDistances(3500, 6500); } if (bGrass || N.StartsWith(TEXT("Tree")) || N.StartsWith(TEXT("Conifer")) || N.StartsWith(TEXT("Bush")) || N.StartsWith(TEXT("Ivy"))) Plants.Add(C); C->RegisterComponent(); C->AddInstances(KV.Value, false, true);
		const bool bTree = N.StartsWith(TEXT("Tree")) || N.StartsWith(TEXT("Conifer")), bPost = N == TEXT("LampPost");
		if (N == TEXT("Nook")) for (auto& X : KV.Value) for (int32 k = 0; k < NookN; ++k) { const float a = PI * (.09f + .82f * (k + .5f) / NookN); Box(FTransform(FRotator(0, -FMath::RadiansToDegrees(a), 0), FVector(FMath::Cos(a) * 274, -FMath::Sin(a) * 274, 0)) * X, FBox(FVector(-23, -40, -30), FVector(23, 40, 136)), 0); } // the curved stone back, following Tools/art/world_props.py nook(); the seat itself stays open
		else if (const TArray<FBox>* Bs = Body.Find(N)) { for (auto& X : KV.Value) for (const FBox& b : *Bs) Box(X, b, 0); } else if (Solid.Contains(N) && N != TEXT("Nook")) for (auto& X : KV.Value) Box(X, B, 0); else if (bPost) for (auto& X : KV.Value) if (T.Street(X.GetLocation().X, X.GetLocation().Y) < 400) Box(X, FBox(FVector(-13, -13, 0), FVector(13, 13, 300)), 13); if (bTree) for (auto& X : KV.Value) if (T.Street(X.GetLocation().X, X.GetLocation().Y) < 1200) Box(X, FBox(FVector(-20, -20, 0), FVector(20, 20, 260)), 20);
	}
	for (const TCHAR* K : { TEXT("Reeds"), TEXT("Grass_B"), TEXT("Rock_0"), TEXT("Rock_1") }) if (UStaticMesh* S = M(K)) // the canal bed: weed beds, meadow grass and boulders
	{
		const bool bRock = K[0] == 'R' && K[1] == 'o'; auto* C = NewObject<UHierarchicalInstancedStaticMeshComponent>(this); C->SetStaticMesh(S); C->SetupAttachment(RootComponent); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(bRock); C->SetCullDistances(2500, 4200); C->RegisterComponent(); TArray<FTransform> X; const int32 Nn = bRock ? 90 : 1500; for (int32 i = 0; i < Nn * 3 && X.Num() < Nn; ++i) { FVector P = T.CanalPath[FMath::RandHelper(T.CanalPath.Num())] + FVector(Rnd(-380, 380), Rnd(-380, 380), 0); const float Pt = FMath::PerlinNoise2D(FVector2D(P.X, P.Y) * .0031) + .25f; if (T.Canal(P.X, P.Y) > -45 || (!bRock && Pt < Rnd(0, .35))) continue; P.Z = -560; X.Add(FTransform(FRotator(0, Rnd(0, 360), 0), P, FVector(bRock ? Rnd(.25, .8) : Rnd(.8, 1.7)))); } C->AddInstances(X, false, true);
	}
	if (UStaticMesh* S = M(TEXT("Mote"))) { auto* C = NewObject<UInstancedStaticMeshComponent>(this); C->SetStaticMesh(S); C->SetupAttachment(RootComponent); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->NumCustomDataFloats = 0; C->RegisterComponent(); TArray<FTransform> X; const float Sz = FMath::Max(S->GetBoundingBox().GetSize().X, .1f); for (int32 i = 0; i < 420; ++i) { const float a = FMath::FRand() * 2 * PI, r = 250 + 3600 * FMath::Square(FMath::FRand()); X.Add(FTransform(FRotator::ZeroRotator, T.Heart + FVector(FMath::Cos(a) * r, FMath::Sin(a) * r, Rnd(40, 650)), FVector(Rnd(1.2f, 3.2f) / Sz))); } C->AddInstances(X, false, true); }
}
void AOctDirector::People()
{
	FOctTown& T = FOctTown::Get(); const FString MA = TEXT("/Game/Characters/Mannequins/Anims/Unarmed/"), GP = GA + TEXT("Gestures/AN_P_"); const TCHAR* Who[] = { TEXT("Baker"), TEXT("Weaver"), TEXT("Fisher"), TEXT("Merchant"), TEXT("Elder"), TEXT("Gardener"), TEXT("Smith"), TEXT("Traveller") };
	auto Mk = [&](const FVector& P, float Yaw, int32 Mode) { AOctLife* L = GetWorld()->SpawnActor<AOctLife>(P, FRotator(0, Yaw, 0)); L->Mode = Mode; L->Home = P; L->Goal = P; Life.Add(L); return L; };
	auto Person = [&](int32 k, const FVector& P, float Yaw, int32 Mode, const FString& Rest) { AOctLife* L = Mk(P, Yaw, Mode); L->Name = Who[k % 8]; L->Kind = TEXT("Person"); L->WaveA = Ld<UAnimSequence>(GP + TEXT("Wave")); L->Setup(GA + TEXT("People/SK_") + L->Name, MA + TEXT("Walk/MF_Unarmed_Walk_Fwd"), Rest, 135, -90); if (Embody(L, L->Mesh, L->Name, GA + TEXT("People/SK_") + L->Name + TEXT("Dress"), false)) { L->bReal = true; UAnimSequence* N0 = L->Now; L->Now = nullptr; L->Play(N0, true); } L->Mesh->SetCullDistance(12000); if (Mode == 0 && !L->bReal) Hair(L, L->Mesh, L->Name); L->Side = Rnd(-120, 120); return L; };
	FRandomStream R(7); auto Gnd = [&](FVector P) { P.Z = T.Ground(P.X, P.Y); return P; };
	// tell the townsfolk code about the town: the same facts Tools/check/lives.py gives it
	OctLives::FWorld& W = Lives.W; auto V = [](const FVector& P) { return OctLives::FVec{ P.X, P.Y, P.Z }; }; auto Room = [&](const TCHAR* K) { const FVector4 Q = T.Rooms.FindRef(K); const FVector S = T.RoomSize.FindRef(K); return OctLives::FPlace{ { Q.X, Q.Y, Q.Z }, S.X, S.Y, S.Z }; };
	for (int32 i = 0; i < T.Node.Num(); ++i) { W.Node.push_back(V(T.Node[i])); W.Rank.push_back(T.NodeRank[i]); W.Edge.push_back({}); for (int32 k : T.Edge[i]) W.Edge.back().push_back(k); }
	for (const FDoor& D : Doors) W.Doors.push_back({ V(D.Pos), V(D.Out) }); for (auto& N : T.Nooks) W.Seats.push_back({ V(N.Pos), 0, 0, N.Dir.Rotation().Yaw });
	for (const TCHAR* K : { TEXT("Stall_Bread"), TEXT("Stall_Fruit"), TEXT("Stall_Pottery") }) if (auto* A = T.Instances.Find(K)) for (auto& X : *A) W.Stalls.push_back({ V(X.TransformPosition(FVector(0, -75, 0))), 0, 0, X.Rotator().Yaw + 90 }); // behind the counter, facing the customers
	for (auto& KV : T.LandmarkSize) if (KV.Key != TEXT("Market Hall") && KV.Key != TEXT("Gatehouse")) { const FVector P = T.Landmarks.FindRef(KV.Key); W.Solids.push_back({ P.X, P.Y, KV.Value.Z, KV.Value.X, KV.Value.Y }); }
	W.Heart = V(T.Heart); W.Market = Room(TEXT("market")); W.Bell = Room(TEXT("bell")); W.Yard = Room(TEXT("yard")); W.Landing = Room(TEXT("landing")); W.Mill = Room(TEXT("millyard")); W.Outlook = Room(TEXT("outlook"));
	W.Inn = V(T.Landmarks.FindRef(TEXT("Inn"))); W.Bakery = V(T.Landmarks.FindRef(TEXT("Bakery"))); W.DyeHouse = V(T.Landmarks.FindRef(TEXT("Dye House"))); W.WaterMill = V(T.Landmarks.FindRef(TEXT("Watermill"))); W.Well = { W.Yard.Pos.X + 260, W.Yard.Pos.Y - 120, 0 };
	W.Street = [](double X, double Y) { return (double)FOctTown::Get().Street(X, Y); }; W.Ground = [](double X, double Y) { return (double)FOctTown::Get().Ground(X, Y); }; W.Canal = [](double X, double Y) { return (double)FOctTown::Get().Canal(X, Y); }; W.Prepare(); int32 Seed = 46; FParse::Value(FCommandLine::Get(), TEXT("OctSeed="), Seed); Lives.bSeats = FPackageName::DoesPackageExist(GP + TEXT("Sit")) && FPackageName::DoesPackageExist(GP + TEXT("SitTalk")); Lives.Start(46, (unsigned)Seed); // the same households every time the game is started; -OctSeed=n tries another town
	for (int32 i = 0; i < (int32)Lives.P.size(); ++i)
	{
		AOctLife* L = Person(i % 8, Gnd(FVector(Lives.P[i].Day.empty() ? T.Heart.X + 700 : Lives.P[i].Day[0].Pos.X, Lives.P[i].Day.empty() ? T.Heart.Y : Lives.P[i].Day[0].Pos.Y, 0)), 0, 1, MA + TEXT("MM_Idle")); L->Who = i; L->Speed = (float)Lives.P[i].Speed; for (const TCHAR* K : { TEXT("Wave"), TEXT("TalkA"), TEXT("TalkB"), TEXT("Drink"), TEXT("Sweep"), TEXT("WarmHands"), TEXT("Sit"), TEXT("SitTalk") }) if (FPackageName::DoesPackageExist(GP + K)) L->Acts.Add(K, Ld<UAnimSequence>(GP + K));
	}
	auto Beast = [&](const FString& N, const FVector& P, int32 Mode, const FString& Mv, const FString& Rs, float Sp, float Rad) { FVector Q = P; if (Mode == 4) Q.Z = T.Ground(P.X, P.Y); AOctLife* L = Mk(Q, FMath::FRand() * 360, Mode); L->Kind = L->Name = N; const FString D = GA + TEXT("Animals/") + N + TEXT("/"); L->Setup(D + TEXT("SK_") + N, D + TEXT("AN_") + N + TEXT("_") + Mv, D + TEXT("AN_") + N + TEXT("_") + Rs, Sp, -90); L->Radius = Rad; L->Side = FMath::FRand() * 6; L->Mesh->SetCullDistance(Mode == 2 ? 40000 : 7000); return L; };
	std::vector<OctLives::FVec> Deer, Rabbits; for (int32 i = 0; i < 6000 && Deer.size() + Rabbits.size() < 7; ++i) // meadow outside the streets; the deer stand together
	{
		const bool bHerd = Deer.size() && Deer.size() < 3; const FVector P = bHerd ? FVector(Deer[0].X + R.FRandRange(-450, 450), Deer[0].Y + R.FRandRange(-450, 450), 0) : FVector(R.FRandRange(500, 21000), -R.FRandRange(500, 17500), 0); const float S = T.Street(P.X, P.Y); if (S > 500 && S < 1600 && T.Canal(P.X, P.Y) > 500 && W.Clear(P.X, P.Y, true, 60)) (Deer.size() < 3 ? Deer : Rabbits).push_back(V(Gnd(P)));
	}
	Beasts.Start(Lives, 6, 5, Deer, Rabbits, (unsigned)Seed); for (int32 i = 0; i < (int32)Beasts.B.size(); ++i)
	{
		const OctLives::FBeast& Q = Beasts.B[i]; const TCHAR* Names[] = { TEXT("Cat"), TEXT("Dog"), TEXT("Deer"), TEXT("Rabbit") }; const FString N = Names[(int32)Q.Kind]; AOctLife* L = Beast(N, FVector(Q.Pos.X, Q.Pos.Y, Q.Pos.Z), 4, N == TEXT("Rabbit") ? TEXT("Hop") : TEXT("Walk"), TEXT("Idle"), (float)Q.Speed, 0); L->Pack = i;
		auto Clip = [&](const TCHAR* K) -> UAnimSequence* { const FString F = GA + TEXT("Animals/") + N + TEXT("/AN_") + N + TEXT("_") + K; return FPackageName::DoesPackageExist(F) ? Ld<UAnimSequence>(F) : nullptr; }; L->SitA = Clip(TEXT("Sit")); L->GrazeA = Clip(TEXT("Graze")); L->RunA = Clip(TEXT("Run")); L->PetA = Clip(TEXT("Pet"));
	}
	for (int32 i = 0; i < 9 && T.CanalPath.Num() > 12; ++i) { FVector P = T.CanalPath[(i + 2) * T.CanalPath.Num() / 12]; P.Z = -157; Beast(TEXT("Duck"), P, 3, TEXT("Swim"), TEXT("Swim"), 35, 900); }
	for (int32 i = 0; i < 36 && T.CanalPath.Num() > 12; ++i) { FVector P = T.CanalPath[(i + 3) * T.CanalPath.Num() / 42] + FVector(Rnd(-160, 160), Rnd(-160, 160), 0); if (T.Canal(P.X, P.Y) > -70) continue; AOctLife* F = Beast(TEXT("Fish"), P, 3, TEXT("Swim"), TEXT("Swim"), 55, 700); F->Height = -Rnd(215, 420); F->Mesh->SetCullDistance(2600); }
	for (int32 i = 0; i < 26; ++i) { const TCHAR* N = i < 14 ? TEXT("Pigeon") : i < 20 ? TEXT("Finch") : TEXT("Gull"); AOctLife* L = Beast(N, i < 14 ? T.Heart : i < 20 ? FVector(17200, -9700, 0) : FVector(15000, -9000, 0), 2, i > 19 && i % 2 ? TEXT("Glide") : TEXT("Fly"), TEXT("Fly"), i < 20 ? 620 : 480, 1500 + 130 * (i % 9)); L->Height = i < 20 ? 1500 + 70 * (i % 7) : 2600 + 90 * (i % 5); L->Phase = i < 14 ? i * .23f : i * .6f; }
}
void AOctDirector::Build()
{
	FOctTown& T = FOctTown::Get(); if (!T.Load()) { Line = TEXT("Town data missing"); LineT = 999; return; }
	Near = NewObject<USoundAttenuation>(this); Near->Attenuation.AttenuationShapeExtents = FVector(250); Near->Attenuation.FalloffDistance = 2600; Far = NewObject<USoundAttenuation>(this); Far->Attenuation.AttenuationShapeExtents = FVector(2500); Far->Attenuation.FalloffDistance = 26000;
	MPC = Ld<UMaterialParameterCollection>(GA + TEXT("Mat/MPC_Oct"));
	for (int32 i = 0; i < 5; ++i) for (int32 j = 0; j < 4; ++j) { const FString N = FString::Printf(TEXT("Town_%d_%d"), i, j); if (FPackageName::DoesPackageExist(GA + TEXT("World/SM_") + N)) Put(N, false); }
	Put(TEXT("Landmarks"), false); Put(TEXT("Ground"), true); Put(TEXT("Stonework"), true); Put(TEXT("Collision"), true, true); Put(TEXT("FarLand"), false); if (auto* W = Put(TEXT("Water"), false)) W->SetCastShadow(false);
	for (const TCHAR* N : { TEXT("HeartRoots"), TEXT("HeartCore"), TEXT("HeartAura") }) if (auto* C = Put(N, false)) { C->SetWorldLocation(T.Heart); if (N[5] != 'R') C->SetCastShadow(false); if (N[5] == 'C') Core = C; }
	{ auto* C = NewObject<UCapsuleComponent>(this); C->SetupAttachment(RootComponent); C->SetCapsuleSize(190, 300); C->SetWorldLocation(T.Heart + FVector(0, 0, 200)); C->SetCollisionProfileName(TEXT("BlockAll")); C->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore); C->RegisterComponent(); }
	LoadHouses(); Lights(); Props(); People();
	Loop(TEXT("Wind_L"), .22f); Loop(TEXT("Leaves_L"), .16f); Loop(TEXT("Crickets_L"), .07f); Loop(TEXT("Music_Hearthlight"), .38f);
	for (int32 i = 1; i < 8 && T.CanalPath.Num() > 8; ++i) { const FVector P = T.CanalPath[i * T.CanalPath.Num() / 8]; Loop(TEXT("Water_L"), .55f, &P, 1900); }
	if (FVector4* Q = T.Rooms.Find(TEXT("market"))) { const FVector P(Q->X, Q->Y, Q->Z + 150); Loop(TEXT("Murmur_L"), .5f, &P, 2600); } if (FVector4* Q = T.Rooms.Find(TEXT("millyard"))) { const FVector P(Q->X, Q->Y, Q->Z); Loop(TEXT("Mill_L"), .6f, &P, 2600); }
	APlayerController* PC = GetWorld()->GetFirstPlayerController(); AOctHero* H = PC ? Cast<AOctHero>(PC->GetPawn()) : nullptr; if (PC && !H) { H = GetWorld()->SpawnActor<AOctHero>(); PC->Possess(H); }
	if (H)
	{
		const bool bMH = Embody(H, H->GetMesh(), TEXT("Maren"), GA + TEXT("People/SK_MarenTravel"), true); if (!bMH) H->GetMesh()->SetSkeletalMesh(Ld<USkeletalMesh>(GA + TEXT("People/SK_Maren"))); UE_LOG(LogTemp, Display, TEXT("Octavia: heroine %s"), bMH ? TEXT("MetaHuman") : TEXT("old sculpt")); if (UClass* A = LoadClass<UAnimInstance>(nullptr, TEXT("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed.ABP_Unarmed_C"))) H->GetMesh()->SetAnimInstanceClass(A); if (!bMH) Hair(H, H->GetMesh(), TEXT("Maren")); if (bMH) { H->Cape = NewObject<UOctCape>(H); H->Cape->RegisterComponent(); H->Cape->Start(H->GetMesh(), Ld<UMaterialInterface>(GA + TEXT("Mat/MT_cape"))); } H->GetMesh()->SetRenderCustomDepth(true); H->GetMesh()->SetCustomDepthStencilValue(1);
		const FOctRoute* G = T.Routes.FindByPredicate([](const FOctRoute& r) { return r.Name == TEXT("Gate Street"); }); const FVector A = G ? G->P[FMath::Min(34, G->P.Num() - 2)] : T.Node[0], B = G ? G->P[FMath::Min(46, G->P.Num() - 1)] : T.Heart; H->SetActorLocation(A + FVector(0, 0, 100)); H->Safe = A + FVector(0, 0, 95); H->LastPos = A; const float Y = (B - A).Rotation().Yaw; H->SetActorRotation(FRotator(0, Y, 0)); PC->SetControlRotation(FRotator(-4, Y, 0));
	}
	{ int32 Patch = 0; for (const FVector& N : T.Node) { FHitResult R; if (!GetWorld()->LineTraceSingleByChannel(R, N + FVector(0, 0, 60), N - FVector(0, 0, 25), ECC_Pawn)) { auto* C = NewObject<UBoxComponent>(this); C->SetupAttachment(RootComponent); C->SetBoxExtent(FVector(130, 130, 10)); C->SetWorldLocation(N - FVector(0, 0, 11)); C->SetCollisionProfileName(TEXT("BlockAll")); C->RegisterComponent(); ++Patch; } } UE_LOG(LogTemp, Display, TEXT("Octavia: %d floor gaps closed"), Patch); }
	bTour = FParse::Param(FCommandLine::Get(), TEXT("OctTour")); Line = TEXT("Octavia"); LineT = 0;
	if (bTour) { int32 Hit = 0, Off = 0, Miss = 0, Wall = 0; for (const FVector& N : T.Node) { FHitResult R; if (GetWorld()->LineTraceSingleByChannel(R, N + FVector(0, 0, 160), N - FVector(0, 0, 400), ECC_Pawn)) { ++Hit; if (FMath::Abs(R.ImpactPoint.Z - N.Z) > 30) { if (++Off < 9) UE_LOG(LogTemp, Display, TEXT("OCTTEST off by %.0f at %s"), R.ImpactPoint.Z - N.Z, *N.ToString()); } } else ++Miss; TArray<FOverlapResult> O; if (GetWorld()->OverlapMultiByChannel(O, N + FVector(0, 0, 150), FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(32, 86))) for (auto& o : O) if (o.bBlockingHit) { if (++Wall < 14) UE_LOG(LogTemp, Display, TEXT("OCTTEST blocked by %s at %s"), *GetNameSafe(Cast<UStaticMeshComponent>(o.GetComponent()) ? (UObject*)Cast<UStaticMeshComponent>(o.GetComponent())->GetStaticMesh() : (UObject*)o.GetComponent()), *N.ToString()); break; } } UE_LOG(LogTemp, Display, TEXT("OCTTEST street points %d floor %d off %d nofloor %d blocked %d"), T.Node.Num(), Hit, Off, Miss, Wall); }
}
void AOctDirector::Interact(AOctHero* H)
{
	FOctTown& T = FOctTown::Get(); const FVector P = H->GetActorLocation(); AOctLife* Best = nullptr; float D = 230; for (AOctLife* L : Life) { const float d = FVector::Dist(L->GetActorLocation(), P - FVector(0, 0, 86)); if (!L->IsHidden() && L->Mode != 2 && L->Mode != 3 && d < D) { D = d; Best = L; } }
	auto Act = [&](const TCHAR* G) { if (UAnimSequence* A = Ld<UAnimSequence>(GA + TEXT("Gestures/AN_P_") + G)) if (UAnimInstance* I = H->GetMesh()->GetAnimInstance()) I->PlaySlotAnimationAsDynamicMontage(A, TEXT("DefaultSlot"), .25f, .3f); };
	if (Best && Best->Kind == TEXT("Person"))
	{
		static const TMap<FString, FString> L = { {TEXT("Baker"),TEXT("Baker: Last loaves are still warm. Take one for the walk.")},{TEXT("Weaver"),TEXT("Weaver: That green suits you. Wool from the ridge, isn't it?")},{TEXT("Fisher"),TEXT("Fisher: The canal goes gold this time of day. I never catch a thing.")},{TEXT("Merchant"),TEXT("Merchant: Pears, pots, bread. Everything but bad news.")},{TEXT("Elder"),TEXT("Elder: Put your hand to the Heart. It beats a little slower at dusk.")},{TEXT("Gardener"),TEXT("Gardener: Mind the stepped beds. The beans are just up.")},{TEXT("Smith"),TEXT("Smith: Forge is banked. Even iron needs its evening.")},{TEXT("Traveller"),TEXT("Traveller: I meant to stay one night. That was spring.")} };
		const bool bSits = Best->Who >= 0 && Best->Who < (int32)Lives.P.size() && Lives.P[Best->Who].Seat > 0; if (Best->Greeting <= 0) { if (!bSits) Best->Greet(P); Act(TEXT("Wave")); Say(FString::Printf(TEXT("Hello_%d"), FMath::RandRange(0, 5)), Best->GetActorLocation() + FVector(0, 0, 150), .9f); } Line = L.FindRef(Best->Name); LineT = 5; return;
	}
	if (Best && (Best->Kind == TEXT("Cat") || Best->Kind == TEXT("Dog"))) { Act(TEXT("Pet")); Beasts.Pet(Best->Pack, OctLives::FVec{ P.X, P.Y, P.Z }); Say(Best->Kind == TEXT("Cat") ? TEXT("Meow_1") : TEXT("Bark_0"), Best->GetActorLocation(), .7f); return; }
	const int32 Dr = InHouse >= 0 ? (FVector::Dist2D(P, RoomDoor) < 120 ? 0 : -1) : DoorAt(P); if (Dr >= 0 && Swap < 0 && VoidState == 0) { SwapTo = InHouse >= 0 ? -1 : Dr; Swap = 0; H->bLocked = true; Say(TEXT("Step_Wood_2"), P, .8f, .55f); if (APlayerController* PC = Cast<APlayerController>(H->GetController())) if (PC->PlayerCameraManager) PC->PlayerCameraManager->StartCameraFade(0, 1, .26f, FLinearColor::Black, false, true); return; }
	if (VoidState == 0 && InHouse < 0 && FVector::Dist2D(P, T.Heart) < 520) { Act(TEXT("TouchHeart")); H->SetActorRotation(FRotator(0, (T.Heart - P).Rotation().Yaw, 0)); VoidFrom = P; VoidRot = H->GetActorRotation(); VoidCam = H->GetControlRotation(); VoidState = 1; Void = 0; H->bLocked = true; }
}
void AOctDirector::Reality(float Dt)
{
	static const FVector Plain(0, 0, 900000); AOctHero* H = Cast<AOctHero>(UGameplayStatics::GetPlayerPawn(this, 0)); APlayerController* PC = GetWorld()->GetFirstPlayerController(); UMaterialParameterCollectionInstance* I = MPC ? GetWorld()->GetParameterCollectionInstance(MPC) : nullptr; if (!H || !PC || !I) return; FOctTown& T = FOctTown::Get();
	float R = -1000, On = 0; auto Move = [&](const FVector& P, const FRotator& Body, const FRotator& Look) { H->GetCharacterMovement()->StopMovementImmediately(); H->SetActorLocationAndRotation(P, Body, false, nullptr, ETeleportType::ResetPhysics); PC->SetControlRotation(Look); H->LastPos = P; };
	if (VoidState == 1)      // the touch: a held breath, then dust races outward from the Heart
	{
		Void += Dt; if (Void > .9f && Void - Dt <= .9f) { Say(TEXT("HeartAwake"), H->GetActorLocation(), 1); for (int32 i = 0; i < 3; ++i) Say(FString::Printf(TEXT("Wings_%d"), i), H->GetActorLocation() + FVector(0, 0, 500), .5f, .7f); }
		const float a = FMath::Clamp((Void - .9f) / 1.15f, 0.f, 1.f); Awake = FMath::Clamp(Void / .9f, 0.f, 1.f); R = 120 + 90000 * a * a * a * a; if (Void < .9f) R = -400 + 500 * FMath::Square(Void / .9f);
		if (a >= 1) { VoidState = 2; Void = 0; Move(Plain + FVector(0, 0, 90), H->GetActorRotation(), PC->GetControlRotation()); H->bLocked = false; Line = TEXT("Everything is Heart."); LineT = 4; if (VoidS) VoidS->FadeIn(1.5f, .8f); }
	}
	if (VoidState == 2)
	{
		On = 1; R = 90000; Void += Dt; Awake = .3f; const bool bE = PC->IsInputKeyDown(EKeys::E) || PC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Left); Hold = Void > 1.5f ? FMath::Clamp(Hold + (bE ? Dt : -Dt * 2), 0.f, 1.f) : 0; const FVector P = H->GetActorLocation(); if (FVector::Dist2D(P, Plain) > 40000 || P.Z < Plain.Z - 200) Move(Plain + FVector(0, 0, 90), H->GetActorRotation(), PC->GetControlRotation());
		if (Hold >= 1) { VoidState = 3; Void = 0; Hold = 0; Move(VoidFrom, VoidRot, VoidCam); H->bLocked = true; Say(TEXT("HeartAwake"), VoidFrom, .9f, .62f); if (VoidS) VoidS->FadeOut(1.2f, 0); }
	}
	else if (VoidState == 3) // time runs backwards: the dust falls home into the Heart
	{
		Void += Dt; const float a = FMath::Clamp(Void / 1.7f, 0.f, 1.f); R = 120 + 90000 * FMath::Pow(1 - a, 4); Awake = 1 - a; if (a >= 1) { VoidState = 0; H->bLocked = false; R = -1000; Awake = 0; }
	}
	I->SetScalarParameterValue(TEXT("VoidR"), R); I->SetScalarParameterValue(TEXT("VoidOn"), On); I->SetScalarParameterValue(TEXT("VoidZ"), Plain.Z); I->SetScalarParameterValue(TEXT("Under"), H->bUnder ? 1 : 0); I->SetScalarParameterValue(TEXT("Wet"), H->Wet);
	if (PP && RealityM && PP->Settings.WeightedBlendables.Array.Num()) PP->Settings.WeightedBlendables.Array[0].Weight = VoidState || H->bUnder ? 1 : 0;
}
void AOctDirector::DayNight(float Dt)
{
	if (VoidState == 0) Hour = FMath::Fmod(Hour + Dt / 75.f, 24.f); AOctPC* PC = Cast<AOctPC>(GetWorld()->GetFirstPlayerController()); if (!Sun || !PC || PC->bSunManual) return;
	const float d = (Hour - 6) / 14.f; const float El = Hour > 6 && Hour < 20 ? 52 * FMath::Sin(d * PI) : -8, Az = FMath::Lerp(210.f, 48.f + 360, FMath::Clamp(d, 0.f, 1.f)); const float Up = FMath::SmoothStep(-1.f, 7.f, El);
	Sun->SetWorldRotation(FRotator(-FMath::Max(El, -8.f), Az, 0)); Sun->SetIntensity(14 * Up); Sun->SetVisibility(PC->bSun && Up > .01f); if (Moon) { const float N = 1 - FMath::SmoothStep(0.f, 5.f, El); Moon->SetIntensity(.55f * N); Moon->SetVisibility(N > .02f); }
}
void AOctDirector::Drip(const FVector& P, float Dt, bool bEmit)
{
	if (bEmit) { if (DropP.Num() > 160) { DropP.RemoveAt(0); DropV.RemoveAt(0); } DropP.Add(FVector4(P.X, P.Y, P.Z, Dt < 0 ? -2.5 : 1.4)); DropV.Add(Dt < 0 ? FVector(Rnd(-12, 12), Rnd(-12, 12), 45) : FVector(Rnd(-45, 45), Rnd(-45, 45), Rnd(0, 160))); }
}
FString AOctDirector::Prompt(AOctHero* H) const
{
	const FVector P = H->GetActorLocation(); for (AOctLife* L : Life) if (!L->IsHidden() && L->Mode != 2 && L->Mode != 3 && L->Greeting <= 0 && FVector::Dist(L->GetActorLocation(), P - FVector(0, 0, 86)) < 230) { if (L->Kind == TEXT("Person")) return TEXT("E   Greet the ") + L->Name.ToLower(); if (L->Kind == TEXT("Cat") || L->Kind == TEXT("Dog")) return TEXT("E   Pet the ") + L->Kind.ToLower(); }
	if (VoidState == 0 && Swap < 0) { if (InHouse >= 0) { if (FVector::Dist2D(P, RoomDoor) < 120) return TEXT("E   Leave"); return FString(); } if (DoorAt(P) >= 0) return TEXT("E   Enter"); }
	if (VoidState == 2) return Void > 3 ? FString(TEXT("Hold E   Return")) : FString(); return VoidState == 0 && FVector::Dist2D(P, FOctTown::Get().Heart) < 520 ? TEXT("E   Touch the Heart") : FString();
}
void AOctDirector::Tick(float Dt)
{
	Super::Tick(Dt); Clock += Dt; LineT -= Dt; FOctTown& T = FOctTown::Get(); APawn* P = UGameplayStatics::GetPlayerPawn(this, 0); const FVector H = P ? P->GetActorLocation() : T.Heart;
	BeatT += Dt; if (BeatT > 1.9f) { BeatT = 0; Say(TEXT("Heartbeat"), T.Heart + FVector(0, 0, 200), .8f); } const float Beat = FMath::Exp(-FMath::Square((BeatT - .12f) / .10f)) + .65f * FMath::Exp(-FMath::Square((BeatT - .46f) / .13f));
	Reality(Dt); DayNight(Dt); House(Dt); { const OctLives::FVec Me{ H.X, H.Y, H.Z }; const OctLives::FVec* You = P && InHouse < 0 && VoidState == 0 ? &Me : nullptr; Lives.Step(FMath::Min(Dt, .1f), Hour, You); Beasts.Step(Lives, FMath::Min(Dt, .1f), Hour, You); }
	if (Drops) { TArray<FTransform> X; X.Init(FTransform(FQuat::Identity, FVector(0, 0, -90000), FVector(.001)), 170); for (int32 i = DropP.Num() - 1; i >= 0; --i) { FVector4& D = DropP[i]; const bool bBub = D.W < 0; DropV[i].Z += (bBub ? 60 : -980) * Dt; if (bBub) DropV[i].Z = FMath::Min(DropV[i].Z, 90.); D.X += DropV[i].X * Dt; D.Y += DropV[i].Y * Dt; D.Z += DropV[i].Z * Dt; D.W += bBub ? Dt : -Dt; if ((bBub && (D.W >= 0 || D.Z > -156)) || (!bBub && D.W <= 0)) { DropP.RemoveAt(i); DropV.RemoveAt(i); } } for (int32 i = 0; i < FMath::Min(DropP.Num(), 170); ++i) X[i] = FTransform(FQuat::Identity, FVector(DropP[i].X, DropP[i].Y, DropP[i].Z), DropP[i].W < 0 ? FVector(.012 + .012 * FMath::Frac(i * .37)) : FVector(.006, .006, .015)); Drops->BatchUpdateInstancesTransforms(0, X, true, true, true); }
	if (Wave >= 0) { Wave += Dt; Awake = FMath::Clamp(Wave * .8f, 0.f, 1.f) * FMath::Clamp((16 - Wave) / 5, 0.f, 1.f); if (Wave > 16) { Wave = -1; Awake = 0; } }
	if (MPC) if (auto* I = GetWorld()->GetParameterCollectionInstance(MPC)) { I->SetScalarParameterValue(TEXT("Beat"), Beat); I->SetScalarParameterValue(TEXT("Awake"), Awake); I->SetScalarParameterValue(TEXT("Lamps"), 1 + .6f * Awake); I->SetScalarParameterValue(TEXT("Wind"), 1 + .25f * FMath::Sin(Clock * .21f)); I->SetScalarParameterValue(TEXT("WaveR"), Wave < 0 ? -10 : Wave * 14); }
	if (HeartLight) HeartLight->SetIntensity(10 + 12 * Beat + 40 * Awake); if (Core) Core->SetWorldScale3D(FVector(1 + .035f * Beat));
	for (int32 i = 0; i < LampL.Num(); ++i) if (((i + GFrameCounter) & 3) == 0) { const float d = FVector::Dist2D(LampL[i]->GetComponentLocation(), T.Heart); const float k = Wave < 0 ? 0 : FMath::Exp(-FMath::Square((d - Wave * 1400) / 900)); LampL[i]->SetIntensity(3.2f * (.94f + .06f * FMath::Sin(Clock * 7 + i * 1.7f)) * (1 + .5f * Awake + 2.2f * k)); }
	if ((BirdT -= Dt) < 0) { BirdT = Rnd(1.8f, 6); Say(FMath::RandRange(0, 4) ? FString::Printf(TEXT("Bird_%d"), FMath::RandRange(0, 7)) : FString::Printf(TEXT("Dove_%d"), FMath::RandRange(0, 2)), H + FVector(Rnd(-1600, 1600), Rnd(-1600, 1600), 600), .4f); }
	if ((BellT -= Dt) < 0) { BellT = 150; if (FVector* B = T.Landmarks.Find(TEXT("Bell Tower"))) Say(TEXT("Bell"), *B + FVector(0, 0, 1800), .8f); }
	if (bTour) { static TArray<FVector> P0; static TArray<float> Yaw, Len, Was; static TArray<FVector> Pv; static float Tm = 0; Tm += Dt; if (!P0.Num() && Tm > 5) for (AOctLife* L : Life) { P0.Add(L->GetActorLocation()); Pv.Add(P0.Last()); Yaw.Add(0); Len.Add(0); Was.Add(L->GetActorRotation().Yaw); } else if (P0.Num()) { for (int32 i = 0; i < FMath::Min(Life.Num(), P0.Num()); ++i) { const FVector Q = Life[i]->GetActorLocation(); const float Y = Life[i]->GetActorRotation().Yaw; Yaw[i] += FMath::FindDeltaAngleDegrees(Was[i], Y); Was[i] = Y; Len[i] += FVector::Dist2D(Q, Pv[i]); Pv[i] = Q; } if (Tm > 60 && Tm - Dt <= 60) { int32 Circ = 0, Walk = 0, Ppl = 0; for (int32 i = 0; i < FMath::Min(Life.Num(), P0.Num()); ++i) if (Life[i]->Kind == TEXT("Person")) { ++Ppl; if (Len[i] > 300) ++Walk; if (Len[i] > 300 && FMath::Abs(Yaw[i]) > 700 && FVector::Dist2D(P0[i], Pv[i]) < 300) ++Circ; } UE_LOG(LogTemp, Display, TEXT("OCTTEST people %d walked %d circling %d hour %.1f"), Ppl, Walk, Circ, Hour); } } Tour(Dt); }
}
void AOctDirector::Tour(float Dt)
{
	AOctPC* PC = Cast<AOctPC>(GetWorld()->GetFirstPlayerController()); AOctHero* H = PC ? Cast<AOctHero>(PC->GetPawn()) : nullptr; if (!H) return; FOctTown& T = FOctTown::Get(); H->bLocked = true;
	struct FS { FVector P; float Yaw, Pitch, Dist, Face; }; static TArray<FS> S; if (!S.Num()) {
		const float Y0 = PC->GetControlRotation().Yaw; S.Add({ H->Safe, Y0, -4, 340, 0 }); S.Add({ H->Safe, Y0 + 155, -5, 170, -155 }); auto At = [&](FVector P, FVector L, float Pi, float D) { const int32 n = T.Nearest(P); P = T.Node[n]; S.Add({ P + FVector(0, 0, 95), (float)(L - P).Rotation().Yaw, Pi, D, 0 }); };
		At(T.Heart + FVector(-300, 900, 0), T.Heart, -3, 380); auto Rm = [&](const TCHAR* K, FVector O) { FVector4 Q = T.Rooms.FindRef(K); return FVector(Q.X, Q.Y, Q.Z) + O; }; At(Rm(TEXT("market"), FVector(-700, 200, 0)), Rm(TEXT("market"), FVector(200, 0, 0)), -4, 380); At(FVector(14700, -9600, 0), FVector(14900, -7600, 0), -7, 420); At(Rm(TEXT("bell"), FVector::ZeroVector), T.Heart, -12, 480); At(T.Heart + FVector(-300, 900, 0), T.Heart, -3, 380); S.Add({ T.CanalPath[T.CanalPath.Num() / 2] - FVector(0, 0, 130), 30, 4, 330, 0 }); At(T.Heart + FVector(-300, 900, 0), T.Heart, -3, 380); S.Add({ H->Safe, Y0 + 160, -4, 105, -160 }); S.Add({ H->Safe, Y0 + 125, -3, 300, -125 }); }
	static TArray<float> Ft; if (Shot < 0 && FParse::Param(FCommandLine::Get(), TEXT("OctCsv"))) PC->ConsoleCommand(TEXT("csvprofile start")); // game thread, render thread and GPU apart: read with Tools/check/frames.py
	ShotT += Dt; if (Shot < 0) { int32 Fr = 0; if (FParse::Value(FCommandLine::Get(), TEXT("OctFrom="), Fr)) Shot = Fr - 1; } static bool bFirst = true; if (bFirst || Shot < 0 || ShotT > 8) { bFirst = false; Ft.Sort(); auto At = [&](float q) { return Ft.Num() ? 1000 * Ft[FMath::Clamp(FMath::RoundToInt(q * (Ft.Num() - 1)), 0, Ft.Num() - 1)] : 0.f; }; int32 Slow = 0; for (float f : Ft) Slow += f > 1 / 60.f; if (Shot >= 0) UE_LOG(LogTemp, Display, TEXT("OCTTEST shot %d mean %.1f fps, frame ms p50 %.1f p95 %.1f p99 %.1f worst %.1f, over 16.7 ms %.0f%%, heroZ %.0f ground %.0f"), Shot, FrameN / FMath::Max(FrameSum, .001f), At(.5f), At(.95f), At(.99f), At(1), Ft.Num() ? 100.f * Slow / Ft.Num() : 0.f, H->GetActorLocation().Z, T.Ground(H->GetActorLocation().X, H->GetActorLocation().Y)); if (++Shot >= S.Num()) { if (FParse::Param(FCommandLine::Get(), TEXT("OctCsv"))) PC->ConsoleCommand(TEXT("csvprofile stop")); UKismetSystemLibrary::QuitGame(this, PC, EQuitPreference::Quit, true); return; } ShotT = FrameSum = 0; FrameN = 0; Ft.Reset(); bShot = false; const FS& Q = S[Shot]; H->GetCharacterMovement()->StopMovementImmediately(); H->SetActorLocation(Q.P, false, nullptr, ETeleportType::ResetPhysics); H->SetActorRotation(FRotator(0, Q.Yaw + Q.Face, 0)); PC->SetControlRotation(FRotator(Q.Pitch, Q.Yaw, 0)); H->Zoom = Q.Dist; if (Shot == 1 || Shot == 2) { const int32 k = Shot == 1 ? 12 : 57; BuildRoom(k); InHouse = k; H->SetActorLocation(RoomDoor + FVector(0, 15, 92), false, nullptr, ETeleportType::ResetPhysics); H->SetActorRotation(FRotator(0, 90, 0)); PC->SetControlRotation(FRotator(-9, 90, 0)); H->Zoom = 215; } else if (InHouse >= 0) { InHouse = -1; BuildRoom(-1); }
		if (Shot >= 9) { VoidState = 0; Void = 0; if (PP && PP->Settings.WeightedBlendables.Array.Num()) PP->Settings.WeightedBlendables.Array[0].Weight = 0; if (MPC) if (auto* I = GetWorld()->GetParameterCollectionInstance(MPC)) { I->SetScalarParameterValue(TEXT("VoidOn"), 0); I->SetScalarParameterValue(TEXT("VoidR"), -1000); } }
		if (Shot == 6) PC->bMap = true; else PC->bMap = false; if (Shot == 7) { H->SetActorLocation(T.CanalPath[T.CanalPath.Num() / 2] - FVector(0, 0, 130), false, nullptr, ETeleportType::ResetPhysics); } if (Shot == 8) { Swap = -1; InHouse = -1; BuildRoom(-1); VoidFrom = H->GetActorLocation(); VoidRot = H->GetActorRotation(); VoidCam = PC->GetControlRotation(); VoidState = 1; Void = 0; } }
	if (ShotT > 4 && ShotT < 7) { FrameSum += Dt; ++FrameN; Ft.Add(Dt); } if (ShotT > 3 && ShotT - Dt <= 3 && Shot < 4) { if (auto* C = IConsoleManager::Get().FindConsoleVariable(TEXT("r.ProfileGPU.ShowUI"))) C->Set(0); PC->ConsoleCommand(TEXT("ProfileGPU")); } if (!bShot && ShotT > 7) { bShot = true; FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / FString::Printf(TEXT("Tour/shot_%d.png"), Shot), false, false); }
}

// ---------------------------------------------------------------- player, menu, screen text
AOctPC::AOctPC() { bShouldPerformFullTickWhenPaused = true; PrimaryActorTick.bTickEvenWhenPaused = true; }
void AOctPC::BeginPlay()
{
	Super::BeginPlay(); SetInputMode(FInputModeGameOnly()); bShowMouseCursor = false; PlayerCameraManager->ViewPitchMin = -65; PlayerCameraManager->ViewPitchMax = 55; Apply();
	FString X; if (!FParse::Value(FCommandLine::Get(), TEXT("ResX="), X)) if (UGameUserSettings* G = GEngine->GetGameUserSettings()) { G->SetFullscreenMode(EWindowMode::WindowedFullscreen); G->SetScreenResolution(G->GetDesktopResolution()); G->ApplyResolutionSettings(false); }
}
void AOctPC::Open(int32 P) { Panel = P; bMenu = P == 1; SetPause(P == 1); bShowMouseCursor = P != 0; if (P) { FInputModeGameAndUI M; M.SetHideCursorDuringCapture(false); SetInputMode(M); } else SetInputMode(FInputModeGameOnly()); if (AOctDirector* D = Dir(this)) if (auto* S = D->Snd(TEXT("UI_Accept"))) UGameplayStatics::PlaySound2D(this, S, .6f); Refresh(); }
void AOctPC::Refresh()
{
	Rows.Reset(); auto B = [](const TCHAR* N, bool b) { return FString::Printf(TEXT("%s: %s"), N, b ? TEXT("on") : TEXT("off")); }; auto V = [](const TCHAR* N, float v, const TCHAR* U) { return FString::Printf(TEXT("<   %s: %.1f%s   >"), N, v, U); }; AOctHero* H = Cast<AOctHero>(GetPawn());
	if (Panel == 1) { Rows = { TEXT("Return to town"), V(TEXT("Quality"), Quality, TEXT(" of 3")), V(TEXT("Drawn size before upscaling"), Scale, TEXT("%")), B(TEXT("Vertical sync"), bVsync), V(TEXT("Volume"), Volume * 100, TEXT("%")), V(TEXT("Mouse speed"), Sens, TEXT("")), B(TEXT("Invert up/down look"), bInv), TEXT("Dev tools (F1)"), TEXT("Leave Octavia") }; }
	if (Panel == 2) { Rows = { V(TEXT("Field of view"), Fov, TEXT("")), B(TEXT("Lighting"), bLit), B(TEXT("Sun"), bSun), B(TEXT("Lamps"), bLamps), B(TEXT("Heart light"), bHeart), B(TEXT("Shadows"), bShadow), B(TEXT("Bounce light"), bGI), B(TEXT("Fog"), bFog), B(TEXT("Glow"), bBloom), V(TEXT("Brightness"), Expo, TEXT("")), V(TEXT("Sun height"), SunH, TEXT("")), V(TEXT("Sun direction"), SunY, TEXT("")), B(TEXT("Plants"), bPlants), B(TEXT("People and animals"), bLife), V(TEXT("Move speed"), Walk, TEXT("x")), B(TEXT("Fly through walls (Space up, Ctrl down)"), H && H->bFly), B(TEXT("Frame rate"), bFps), TEXT("Reset all"), TEXT("Close (F1)") }; }
}
void AOctPC::Change(int32 Row, int32 S)
{
	AOctDirector* D = Dir(this); AOctHero* H = Cast<AOctHero>(GetPawn()); if (!D || !H) return; auto Add = [S](float& v, float st, float a, float b) { v = FMath::Clamp(v + S * st, a, b); }; auto Cv = [](const TCHAR* N, int32 X) { if (auto* C = IConsoleManager::Get().FindConsoleVariable(N)) C->Set(X, ECVF_SetByConsole); };
	if (Panel == 1) { switch (Row) { case 0: Open(0); return; case 1: Quality = FMath::Clamp(Quality + S, 0, 3); break; case 2: Add(Scale, 5, 40, 100); break; case 3: bVsync = !bVsync; break; case 4: Add(Volume, .1f, 0, 1); break; case 5: Add(Sens, .1f, .2f, 4); break; case 6: bInv = !bInv; break; case 7: Open(2); return; case 8: UKismetSystemLibrary::QuitGame(this, this, EQuitPreference::Quit, true); return; } Apply(); Refresh(); return; }
	switch (Row) { case 0: Add(Fov, 5, 40, 120); break; case 1: bLit = !bLit; break; case 2: bSun = !bSun; break; case 3: bLamps = !bLamps; break; case 4: bHeart = !bHeart; break; case 5: bShadow = !bShadow; break; case 6: bGI = !bGI; break; case 7: bFog = !bFog; break; case 8: bBloom = !bBloom; break; case 9: Add(Expo, .25f, -4, 5); break; case 10: bSunManual = true; Add(SunH, 2, -6, 85); break; case 11: bSunManual = true; SunY = FMath::Fmod(SunY + S * 15 + 360, 360.f); break; case 12: bPlants = !bPlants; break; case 13: bLife = !bLife; break; case 14: Add(Walk, .25f, .25f, 6); break; case 15: H->bFly = !H->bFly; break; case 16: bFps = !bFps; break;
	case 17: bSunManual = false; Fov = 72; Expo = .35f; SunH = 8.5f; SunY = 48; Walk = 1; bLit = bSun = bLamps = bHeart = bFog = bShadow = bGI = bBloom = bPlants = bLife = true; H->bFly = false; break; case 18: Open(0); return; }
	H->Cam->SetFieldOfView(Fov); if (UGameViewportClient* V = GetWorld()->GetGameViewport()) V->EngineShowFlags.SetLighting(bLit); Cv(TEXT("ShowFlag.Lighting"), bLit ? 2 : 0); if (D->Sun) { D->Sun->SetVisibility(bSun); if (bSunManual) { D->Sun->SetWorldRotation(FRotator(-SunH, SunY, 0)); D->Sun->SetIntensity(14); } } for (auto& L : D->LampL) L->SetVisibility(bLamps); if (D->HeartLight) D->HeartLight->SetVisibility(bHeart); if (D->Fog) D->Fog->SetVisibility(bFog); if (D->PP) { D->PP->Settings.AutoExposureBias = Expo; D->PP->Settings.BloomIntensity = bBloom ? .75f : 0; } Cv(TEXT("ShowFlag.DynamicShadows"), bShadow ? 2 : 0); Cv(TEXT("r.Lumen.DiffuseIndirect.Allow"), bGI ? 1 : 0);
	for (auto& C : D->Plants) C->SetVisibility(bPlants); for (auto& L : D->Life) { L->SetActorHiddenInGame(!bLife); L->SetActorTickEnabled(bLife); }
	UCharacterMovementComponent* M = H->GetCharacterMovement(); if (H->bFly && M->MovementMode != MOVE_Flying) { M->SetMovementMode(MOVE_Flying); M->BrakingDecelerationFlying = 6000; M->MaxAcceleration = 6000; H->SetActorEnableCollision(false); H->Arm->bDoCollisionTest = false; } else if (!H->bFly && M->MovementMode == MOVE_Flying) { H->SetActorEnableCollision(true); H->Arm->bDoCollisionTest = true; M->MaxAcceleration = 900; M->SetMovementMode(MOVE_Falling); } Refresh();
}
void AOctPC::Apply()
{
	const int32 q = FMath::Clamp(Quality, 1, 3); Scalability::FQualityLevels Q; Q.SetFromSingleQualityLevel(q); Q.SetTextureQuality(3); Q.SetViewDistanceQuality(q); Q.SetPostProcessQuality(FMath::Min(q, 2)); Q.SetEffectsQuality(FMath::Min(q, 2)); Q.ResolutionQuality = Scale; Scalability::SetQualityLevels(Q);
	auto V = [](const TCHAR* N, float X) { if (auto* C = IConsoleManager::Get().FindConsoleVariable(N)) C->Set(X, ECVF_SetByConsole); };
	V(TEXT("r.VSync"), bVsync ? 1 : 0); V(TEXT("t.MaxFPS"), bVsync ? 0 : 120); V(TEXT("r.ScreenPercentage"), Scale); V(TEXT("r.OneFrameThreadLag"), 1); V(TEXT("r.GTSyncType"), 1); V(TEXT("r.MaxAnisotropy"), 8);
	V(TEXT("r.DynamicRes.OperationMode"), 2); V(TEXT("r.DynamicRes.FrameTimeBudget"), 15.4f); V(TEXT("r.DynamicRes.MinScreenPercentage"), FMath::Max(42.f, Scale - 18)); V(TEXT("r.DynamicRes.MaxScreenPercentage"), Scale + 8); if (GEngine) GEngine->SetDynamicResolutionUserSetting(true);
	V(TEXT("r.Lumen.HardwareRayTracing"), 0); V(TEXT("r.Lumen.ScreenProbeGather.DownsampleFactor"), q == 3 ? 16 : 24); V(TEXT("r.Lumen.Reflections.DownsampleFactor"), q == 3 ? 1 : 2); V(TEXT("r.Lumen.TranslucencyVolume.Enable"), 0); V(TEXT("r.Shadow.Virtual.ResolutionLodBiasDirectional"), q == 3 ? -.5f : .3f); V(TEXT("r.Shadow.Virtual.SMRT.RayCountDirectional"), 4); V(TEXT("r.VolumetricFog.GridPixelSize"), 16); V(TEXT("r.VolumetricFog.GridSizeZ"), 64); V(TEXT("r.VolumetricCloud.ViewRaySampleMaxCount"), 96); V(TEXT("r.SkyLight.RealTimeReflectionCapture.TimeSlice"), 1); V(TEXT("r.TSR.History.ScreenPercentage"), 100); V(TEXT("foliage.DensityScale"), q == 1 ? .5f : 1.f);
	if (FAudioDevice* A = GetWorld()->GetAudioDeviceRaw()) A->SetTransientPrimaryVolume(Volume);
}
void AOctPC::PlayerTick(float Dt)
{
	Super::PlayerTick(Dt); if (Dt > 0) Fps = FMath::Lerp(Fps, 1 / Dt, .05f); auto Hit = [&](const FKey& K) { return WasInputKeyJustPressed(K); };
	if (Hit(EKeys::Escape) || Hit(EKeys::Gamepad_Special_Right)) Open(Panel ? 0 : 1); else if (Hit(EKeys::F1)) Open(Panel == 2 ? 0 : 2); else if (!Panel && (Hit(EKeys::M) || Hit(EKeys::Gamepad_Special_Left))) { bMap = !bMap; if (auto* D = Dir(this)) if (auto* S = D->Snd(TEXT("UI_Move"))) UGameplayStatics::PlaySound2D(this, S, .6f); } MapA = FMath::FInterpTo(MapA, bMap ? 1.f : 0.f, Dt, 12);
	if (Panel && Hit(EKeys::LeftMouseButton)) { float x = 0, y = 0; if (GetMousePosition(x, y)) for (int32 i = 0; i < Hits.Num(); ++i) if (Hits[i].IsInside(FVector2D(x, y))) { Change(HitId[i], x < Hits[i].GetCenter().X ? -1 : 1); break; } }
}
// One look for every word: heavy condensed capitals for actions, plain bold for speech, bone white on ink, one ember accent. Drawn from real outlines at screen size, so it is always sharp.
static const FLinearColor Bone(.93f, .86f, .72f), Ink(.012f, .010f, .009f), Ember(1.f, .30f, .055f);
static FSlateFontInfo Fnt(bool bBold, float Px) { return FSlateFontInfo(FPaths::EngineContentDir() / (bBold ? TEXT("Slate/Fonts/Roboto-BoldCondensed.ttf") : TEXT("Slate/Fonts/Roboto-Medium.ttf")), FMath::Max(6, FMath::RoundToInt(Px * .75f))); }
static UFont* RtFont() { static UFont* F = nullptr; if (!F) { F = NewObject<UFont>(GetTransientPackage()); F->AddToRoot(); F->FontCacheType = EFontCacheType::Runtime; F->LegacyFontSize = 24; } return F; }
FVector2D AOctHUD::Measure(const FString& S, float Sc, bool bB) { return FVector2D(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(S, Fnt(bB, Sc * 17 * Canvas->ClipY / 1080))); }
void AOctHUD::Text(const FString& S, float X, float Y, float Sc, FLinearColor C, bool bMid, bool bB)
{
	const FVector2D M = Measure(S, Sc, bB); const FVector2D P(FMath::RoundToFloat(X * Canvas->ClipX - (bMid ? M.X * .5 : 0)), FMath::RoundToFloat(Y * Canvas->ClipY)); const FSlateFontInfo F = Fnt(bB, Sc * 17 * Canvas->ClipY / 1080);
	FCanvasTextItem Sh(P + FVector2D(0, 2), FText::FromString(S), F, FLinearColor(0, 0, 0, C.A * .8f)); Sh.Font = RtFont(); Sh.BlendMode = SE_BLEND_Translucent; Canvas->DrawItem(Sh); FCanvasTextItem I(P, FText::FromString(S), F, C); I.Font = RtFont(); I.BlendMode = SE_BLEND_Translucent; Canvas->DrawItem(I);
}
void AOctHUD::Key(const FString& K, const FString& S, float Y, float Fill)
{
	const float U = Canvas->ClipY / 1080, Hh = 46 * U; const FString Up = S.ToUpper(); const FVector2D A = Measure(K, 1.7), B = Measure(Up, 1.7); const float Kw = FMath::Max<float>(Hh, A.X + 22 * U), W = Kw + B.X + 40 * U, X = (Canvas->ClipX - W) * .5f, y = Y * Canvas->ClipY;
	DrawRect(FLinearColor(Ink.R, Ink.G, Ink.B, .86f), X, y, W, Hh); DrawRect(Ember, X, y, Kw, Hh); if (Fill > 0) DrawRect(FLinearColor(1, .3f, .055f, .55f), X + Kw, y, (W - Kw) * Fill, Hh);
	Text(K, (X + Kw * .5f) / Canvas->ClipX, (y + (Hh - A.Y) * .5f) / Canvas->ClipY, 1.7, Ink); Text(Up, (X + Kw + 18 * U) / Canvas->ClipX, (y + (Hh - B.Y) * .5f) / Canvas->ClipY, 1.7, Bone, false);
}
void AOctHUD::DrawHUD()
{
	Super::DrawHUD(); AOctDirector* D = Dir(this); AOctPC* PC = Cast<AOctPC>(PlayerOwner); AOctHero* H = PC ? Cast<AOctHero>(PC->GetPawn()) : nullptr; if (!D || !H || !Canvas || (D->bTour && !PC->Panel && !PC->bMap && D->Shot != 2)) return; const float CX = Canvas->ClipX, CY = Canvas->ClipY, U = CY / 1080;
	if (PC->bFps) Text(FString::Printf(TEXT("%.0f"), PC->Fps), .965, .02, 1.8, Ember); PC->Hits.Reset(); PC->HitId.Reset();
	if (PC->Panel)
	{
		const bool bM = PC->Panel == 1; const float X0 = bM ? .5f - .19f : .02f, W = bM ? .38f : .27f, RH = bM ? .056f : .0405f, Y0 = bM ? .34f : .13f; float mx = -1, my = -1; PC->GetMousePosition(mx, my);
		if (bM) DrawRect(FLinearColor(Ink.R, Ink.G, Ink.B, .78f), 0, 0, CX, CY); else DrawRect(FLinearColor(Ink.R, Ink.G, Ink.B, .88f), 0, 0, (X0 * 2 + W) * CX, CY); Text(bM ? TEXT("OCTAVIA") : TEXT("DEV TOOLS"), bM ? .5f : X0 + W * .5f, bM ? .17f : .045f, bM ? 6.f : 2.6f, Bone);
		DrawRect(Ember, (bM ? .5f - .03f : X0 + W * .5f - .03f) * CX, (bM ? .295f : .105f) * CY, .06f * CX, 4 * U);
		for (int32 i = 0; i < PC->Rows.Num(); ++i) { const FBox2D B(FVector2D(X0 * CX, (Y0 + RH * i) * CY), FVector2D((X0 + W) * CX, (Y0 + RH * (i + 1)) * CY)); PC->Hits.Add(B); PC->HitId.Add(i); const bool bOn = B.IsInside(FVector2D(mx, my)); if (bOn) DrawRect(Ember, B.Min.X, B.Min.Y + 2, B.GetSize().X, B.GetSize().Y - 4); const float s = bM ? 1.75f : 1.3f; Text(PC->Rows[i].ToUpper(), X0 + W * .5f, Y0 + RH * i + (RH - Measure(TEXT("A"), s).Y / CY) * .5f, s, bOn ? Ink : Bone); }
		return;
	}
	if (PC->MapA > .01f && D->MapT)
	{
		const float a = PC->MapA, S = CY * .86f, W = S * 240 / 200, X = (CX - W) * .5f, Y = (CY - S) * .5f + (1 - a) * 40 * U; DrawRect(FLinearColor(Ink.R, Ink.G, Ink.B, .6f * a), 0, 0, CX, CY); DrawTexture(D->MapT, X, Y, W, S, 0, 0, 1, 1, FLinearColor(1, 1, 1, a), BLEND_Translucent);
		auto Pt = [&](const FVector& P) { return FVector2D(X + W * P.X / 24000, Y + S * (1 + P.Y / 20000)); }; const TPair<const TCHAR*, FVector> Lb[] = { { TEXT("THE HEART"), FOctTown::Get().Heart } }; for (auto& L : Lb) { const FVector2D q = Pt(L.Value); Text(L.Key, q.X / CX, q.Y / CY + .022f, 1.35, FLinearColor(Ember.R, Ember.G, Ember.B, a)); }
		for (auto& KV : FOctTown::Get().Landmarks) { const FVector2D q = Pt(KV.Value); Text(KV.Key.ToUpper(), q.X / CX, q.Y / CY - .010f, 1.1, FLinearColor(Bone.R, Bone.G, Bone.B, a)); }
		const FVector2D c = Pt(D->VoidState == 2 ? D->VoidFrom : D->InHouse >= 0 ? D->Doors[D->InHouse].Pos : H->GetActorLocation()); const FVector2D f = FVector2D(H->GetActorForwardVector().X, H->GetActorForwardVector().Y) * 15 * U, s(-f.Y, f.X); FCanvasTriangleItem Tr(c + f * 1.25, c - f * .8 + s * .8, c - f * .8 - s * .8, GWhiteTexture); Tr.SetColor(FLinearColor(1, 1, 1, a)); Canvas->DrawItem(Tr); return;
	}
	const float t = D->Clock; if (t < 7 && !D->bTour) { const float A = FMath::Clamp(FMath::Min(t - .5f, 6.5f - t), 0.f, 1.f); Text(TEXT("OCTAVIA"), .5, .16, 7, FLinearColor(Bone.R, Bone.G, Bone.B, A)); }
	if (D->LineT > 0) { const FVector2D M = Measure(D->Line, 1.55, false); DrawRect(FLinearColor(Ink.R, Ink.G, Ink.B, .62f), CX * .5f - M.X * .5f - 20 * U, .855f * CY - 9 * U, M.X + 40 * U, M.Y + 18 * U); Text(D->Line, .5, .855, 1.55, Bone, true, false); }
	const FString P = D->Prompt(H); if (!P.IsEmpty() && D->VoidState != 1 && D->VoidState != 3) { FString K, S; if (P.StartsWith(TEXT("Hold E"))) { K = TEXT("HOLD E"); S = TEXT("Return"); } else P.Split(TEXT("   "), &K, &S); Key(K, S, .77, D->Hold); }
}
// ---------------------------------------------------------------- inside every house: one room each, always the same for that house, never the same as its neighbour's
void AOctDirector::LoadHouses()
{
	const FString D = FPaths::ProjectContentDir() / TEXT("Data/"); FString S; TArray<TSharedPtr<FJsonValue>> A; FOctTown& T = FOctTown::Get();
	if (FFileHelper::LoadFileToString(S, *(D + TEXT("doors.json"))) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S), A)) for (auto& Q : A) { auto& a = Q->AsArray(); FVector P = FOctTown::ToWorld(a[0]->AsNumber(), a[1]->AsNumber(), 0); P.Z = T.Ground(P.X, P.Y); Doors.Add({ P, FVector(a[2]->AsNumber(), -a[3]->AsNumber(), 0).GetSafeNormal(), (float)a[4]->AsNumber() * 100, (float)a[5]->AsNumber() * 100 }); if (a.Num() > 10) Lives.W.Solids.push_back({ a[7]->AsNumber() * 100, -a[8]->AsNumber() * 100, FMath::RadiansToDegrees(FMath::Atan2(-a[2]->AsNumber(), -a[3]->AsNumber())), a[9]->AsNumber() * 100, a[10]->AsNumber() * 100 }); }
	TSharedPtr<FJsonObject> J; if (FFileHelper::LoadFileToString(S, *(D + TEXT("scans.json"))) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S), J)) for (auto& KV : J->Values) { FScan B; float Best = -1; for (auto& Q : KV.Value->AsArray()) { auto O = Q->AsObject(); auto& L = O->GetArrayField(TEXT("lo")); auto& H = O->GetArrayField(TEXT("hi")); const FVector l(L[0]->AsNumber(), L[1]->AsNumber(), L[2]->AsNumber()), u(H[0]->AsNumber(), H[1]->AsNumber(), H[2]->AsNumber()); const float V = (u - l).X + (u - l).Y + (u - l).Z; if (V > Best) { Best = V; B = { O->GetStringField(TEXT("p")), l, u }; } } if (Best > 0) Scans.Add(FString(KV.Key), B); }
	UE_LOG(LogTemp, Display, TEXT("Octavia: %d front doors, %d scanned furnishings"), Doors.Num(), Scans.Num());
}
int32 AOctDirector::DoorAt(const FVector& P) const { int32 B = -1; float D = 165; for (int32 i = 0; i < Doors.Num(); ++i) { const float d = FVector::Dist2D(P, Doors[i].Pos); if (d < D && FMath::Abs(P.Z - 90 - Doors[i].Pos.Z) < 190) { D = d; B = i; } } return B; }
void AOctDirector::BuildRoom(int32 I)
{
	for (AActor* A : RoomA) if (A) { Life.Remove(Cast<AOctLife>(A)); A->Destroy(); } RoomA.Reset(); Flames.Reset(); if (!Doors.IsValidIndex(I)) return;
	FRandomStream R(9176 + I * 7919); const FVector O(I * 2500.f, 300000, 500000); const float W = FMath::Clamp(Doors[I].W * 1.15f, 500.f, 840.f), D = FMath::Clamp(Doors[I].D * 1.2f, 430.f, 740.f), H = R.FRandRange(248, 292); const int32 Trade = R.RandRange(0, 7); const bool bFlip = R.FRand() < .5f;
	AActor* A = GetWorld()->SpawnActor<AActor>(); USceneComponent* Rt = NewObject<USceneComponent>(A); A->SetRootComponent(Rt); Rt->RegisterComponent(); A->SetActorLocation(O); RoomA.Add(A); UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")); TArray<FBox2D> Used;
	auto Mat = [&](const TCHAR* N, FLinearColor C) -> UMaterialInterface* { UMaterialInterface* B = Ld<UMaterialInterface>(GA + TEXT("Mat/M_room_") + N); if (!B) return nullptr; auto* X = UMaterialInstanceDynamic::Create(B, A); X->SetVectorParameterValue(TEXT("Tint"), C); return X; };
	const FLinearColor Wl[] = { {1.35f,1.32f,1.22f}, {1.25f,1.08f,.86f}, {1.02f,1.12f,1.02f}, {1.30f,1.02f,.90f}, {1.0f,1.08f,1.18f}, {1.28f,1.20f,.92f} }, Rg[] = { {.42f,.10f,.07f}, {.10f,.20f,.24f}, {.38f,.24f,.08f}, {.14f,.20f,.09f}, {.28f,.12f,.24f} }; UMaterialInterface* MW = Mat(TEXT("wall"), Wl[R.RandRange(0, 5)]); UMaterialInterface* MF = Mat(TEXT("floor"), FLinearColor(1, 1, 1) * R.FRandRange(.6, 1.15)); UMaterialInterface* MB = Mat(TEXT("beam"), FLinearColor(1, 1, 1) * R.FRandRange(.35, .8)); UMaterialInterface* MS = Mat(TEXT("stone"), FLinearColor(1, 1, 1) * R.FRandRange(.7, 1.05)); UMaterialInterface* MR = Mat(TEXT("rug"), Rg[R.RandRange(0, 4)]); UMaterialInterface* MG = Mat(TEXT("glow"), FLinearColor(1, .62, .32));
	auto Bx = [&](FVector C, FVector E, UMaterialInterface* M, bool bCol = true, FRotator Ro = FRotator::ZeroRotator) { auto* X = NewObject<UStaticMeshComponent>(A); X->SetStaticMesh(Cube); X->SetupAttachment(Rt); X->SetRelativeLocationAndRotation(C, Ro); X->SetRelativeScale3D(E / 100); if (M) X->SetMaterial(0, M); X->SetCollisionProfileName(bCol ? TEXT("BlockAll") : TEXT("NoCollision")); X->RegisterComponent(); return X; };
	auto Lm = [&](FVector P, float C, float Rd, FLinearColor Cl, bool bSh) { auto* L = NewObject<UPointLightComponent>(A); L->SetupAttachment(Rt); L->SetMobility(EComponentMobility::Movable); L->SetRelativeLocation(P); L->IntensityUnits = ELightUnits::Candelas; L->Intensity = C; L->AttenuationRadius = Rd; L->SetLightColor(Cl); L->SetCastShadows(bSh); L->SourceRadius = 9; L->RegisterComponent(); return L; };
	auto Put3 = [&](const FString& N, FVector P, float Yaw, float Sc = 1, bool bCol = false) { const FScan* S = Scans.Find(N); if (!S) return FVector::ZeroVector; UStaticMesh* M = Ld<UStaticMesh>(S->Path); if (!M) return FVector::ZeroVector; const FVector Md((S->Lo.X + S->Hi.X) * .5, (S->Lo.Y + S->Hi.Y) * .5, S->Lo.Z); auto* X = NewObject<UStaticMeshComponent>(A); X->SetStaticMesh(M); X->SetupAttachment(Rt); const FRotator Ro(0, Yaw, 0); X->SetRelativeLocationAndRotation(P - Ro.RotateVector(Md * Sc), Ro); X->SetRelativeScale3D(FVector(Sc)); X->SetCollisionEnabled(ECollisionEnabled::NoCollision); X->RegisterComponent(); const FVector Z = (S->Hi - S->Lo) * Sc; if (bCol) { auto* B = NewObject<UBoxComponent>(A); B->SetupAttachment(Rt); B->SetBoxExtent(Z * .5); B->SetRelativeLocationAndRotation(P + FVector(0, 0, Z.Z * .5), Ro); B->SetCollisionProfileName(TEXT("BlockAll")); B->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore); B->RegisterComponent(); } return Z; };
	// shell: floor, plastered walls, posts, rails and ceiling beams
	Bx({ 0, 0, -10 }, { W + 40, D + 40, 20 }, MF); Bx({ 0, 0, H + 10 }, { W + 40, D + 40, 20 }, MW); Bx({ -W / 2 - 10, 0, H / 2 }, { 20, D + 40, H }, MW); Bx({ W / 2 + 10, 0, H / 2 }, { 20, D + 40, H }, MW); Bx({ 0, -D / 2 - 10, H / 2 }, { W, 20, H }, MW); Bx({ 0, D / 2 + 10, H / 2 }, { W, 20, H }, MW);
	const int32 Nb = FMath::RoundToInt(W / R.FRandRange(85, 125)); for (int32 k = 0; k <= Nb; ++k) Bx({ -W / 2 + W * k / Nb, 0, H - 8 + R.FRandRange(-1, 1) }, { R.FRandRange(13, 17), D, 18 }, MB, false, FRotator(0, R.FRandRange(-.4, .4), 0)); Bx({ 0, 0, H - 24 }, { W, 20, 22 }, MB, false); for (float x : { -1.f, 1.f }) for (float y : { -1.f, 1.f }) Bx({ x * (W / 2 - 6), y * (D / 2 - 6), H / 2 }, { 18, 18, H }, MB, false); for (float y : { -1.f, 1.f }) Bx({ 0, y * (D / 2 - 2), 96 }, { W, 6, 11 }, MB, false); for (float x : { -1.f, 1.f }) Bx({ x * (W / 2 - 2), 0, 96 }, { 6, D, 11 }, MB, false);
	// front door in the near wall, windows either side
	const float Dx = R.FRandRange(-W * .22, W * .22); RoomDoor = O + FVector(Dx, -D / 2 + 55, 0); Bx({ Dx, -D / 2 + 1, 101 }, { 96, 9, 202 }, MB, false); for (float s : { -1.f, 1.f }) Bx({ Dx + s * 54, -D / 2 + 2, 106 }, { 12, 14, 212 }, MB, false); Bx({ Dx, -D / 2 + 2, 210 }, { 120, 14, 13 }, MB, false); Bx({ Dx + 34, -D / 2 + 8, 100 }, { 4, 6, 12 }, MS, false); Used.Add(FBox2D(FVector2D(Dx - 75, -D / 2), FVector2D(Dx + 75, -D / 2 + 150)));
	auto Win = [&](FVector C, bool bSide) { const FVector E = bSide ? FVector(5, 104, 92) : FVector(104, 5, 92); Bx(C, E, MG, false); for (int32 k = -1; k <= 1; ++k) Bx(C + (bSide ? FVector(0, k * 52, 0) : FVector(k * 52, 0, 0)), bSide ? FVector(9, 6, 100) : FVector(6, 9, 100), MB, false); for (float z : { -48.f, 0.f, 48.f }) Bx(C + FVector(0, 0, z), bSide ? FVector(9, 112, z == 0 ? 3 : 8) : FVector(112, 9, z == 0 ? 3 : 8), MB, false); }; for (float s : { -1.f, 1.f }) { const float x = s < 0 ? (-W / 2 + Dx - 60) / 2 : (W / 2 + Dx + 60) / 2; if (FMath::Abs(x - Dx) > 118) Win({ x, -D / 2 + 1, 150 }, false); }
	// hearth on a side wall
	const float Sx = bFlip ? 1 : -1, Hy = R.FRandRange(-D * .10, D * .22); { const float X = Sx * (W / 2 - 24); Bx({ X, Hy - 62, 62 }, { 50, 32, 124 }, MS); Bx({ X, Hy + 62, 62 }, { 50, 32, 124 }, MS); Bx({ X, Hy, 135 }, { 56, 168, 26 }, MS); Bx({ X + Sx * 6, Hy, 148 + (H - 148) / 2 }, { 38, 118, H - 148 }, MS); Bx({ X - Sx * 4, Hy, 152 }, { 66, 182, 9 }, MB, false); Bx({ X - Sx * 26, Hy, 3 }, { 110, 170, 7 }, MS); for (int32 k = 0; k < 4; ++k) Bx({ X + R.FRandRange(-5, 5), Hy + R.FRandRange(-12, 12), 12 + k * 6.f }, { 9, 58, 9 }, MB, false, FRotator(R.FRandRange(-9, 9), R.FRandRange(-28, 28), 0)); for (int32 k = 0; k < 7; ++k) Bx({ X + R.FRandRange(-9, 9), Hy + R.FRandRange(-20, 20), 16 + R.FRandRange(0, 18) }, { 4, 9, 6 }, MG, false, FRotator(R.FRandRange(-40, 40), R.FRandRange(0, 90), 0)); Flames.Add(Lm({ X - Sx * 44, Hy, 58 }, 26, 1300, FLinearColor(1, .47, .17), true)); Lm({ 0, D * .15f, H - 45 }, 2.6f, 1000, FLinearColor(1, .66, .38), false); Used.Add(FBox2D(FVector2D(FMath::Min(X - Sx * 95, X + Sx * 24), Hy - 95), FVector2D(FMath::Max(X - Sx * 95, X + Sx * 24), Hy + 95))); if (USoundBase* Fs = Snd(TEXT("Fire_L"))) { auto* Au = NewObject<UAudioComponent>(A); Au->SetupAttachment(Rt); Au->SetSound(Fs); Au->SetRelativeLocation({ X, Hy, 40 }); Au->SetVolumeMultiplier(.7f); Au->RegisterComponent(); Au->Play(); }
		const TCHAR* Mt[] = { TEXT("mantel_clock_01"), TEXT("brass_goblets"), TEXT("ceramic_vase_01"), TEXT("wooden_candlestick"), TEXT("jug_01"), TEXT("ceramic_vase_03") }; for (float q : { -56.f, 4.f, 58.f }) if (R.FRand() < .8f) Put3(Mt[R.RandRange(0, 5)], { X - Sx * 8, Hy + q, 156.5 }, Sx > 0 ? 90 : -90); }
	// against the walls, facing in; nothing overlaps
	auto Fit = [&](const FString& N, float Face, bool bPreferBack = false, float Sc = 1) -> bool { const FScan* S = Scans.Find(N); if (!S) return false; const FVector Z = (S->Hi - S->Lo) * Sc; for (int32 t = 0; t < 26; ++t) { const int32 w = bPreferBack && t < 14 ? 0 : R.RandRange(0, 2); const float a = Z.X, b = Z.Y; FVector P; float Y; FVector2D E; if (w == 0) { P = { R.FRandRange(-W / 2 + a / 2 + 12, FMath::Max(-W / 2 + a / 2 + 13, W / 2 - a / 2 - 12)), D / 2 - b / 2 - 6, 0 }; Y = 180; E = { a / 2, b / 2 }; } else { const float s = w == 1 ? 1 : -1; P = { s * (W / 2 - b / 2 - 6), R.FRandRange(-D / 2 + a / 2 + 12, FMath::Max(-D / 2 + a / 2 + 13, D / 2 - a / 2 - 12)), 0 }; Y = s > 0 ? 90 : -90; E = { b / 2, a / 2 }; } const FBox2D B(FVector2D(P.X, P.Y) - E - 4, FVector2D(P.X, P.Y) + E + 4); bool bHit = false; for (auto& U : Used) if (U.Intersect(B)) { bHit = true; break; } if (bHit) continue; Used.Add(B); Put3(N, P, Y + Face, Sc, true); return true; } return false; };
	Fit(TEXT("GothicBed_01"), 0, true, .92f); const TCHAR* Tall[] = { TEXT("wooden_bookshelf_worn"), TEXT("painted_wooden_cabinet"), TEXT("vintage_cabinet_01"), TEXT("GothicCabinet_01") }; const int32 t0 = R.RandRange(0, 3); Fit(Tall[t0], 0); if (R.FRand() < .6f) Fit(Tall[(t0 + 1 + R.RandRange(0, 2)) % 4], 0);
	// the table, set for whoever lives here
	const TCHAR* Tb[] = { TEXT("WoodenTable_01"), TEXT("WoodenTable_02"), TEXT("round_wooden_table_01") }; const TCHAR* Ch[] = { TEXT("WoodenChair_01"), TEXT("dining_chair_02"), TEXT("wooden_stool_01") }; for (int32 t = 0; t < 30; ++t) { const FString N = Tb[(R.RandRange(0, 2) + t / 10) % 3]; const FScan* S = Scans.Find(N); if (!S) continue; const FVector Z = S->Hi - S->Lo; const FVector P(R.FRandRange(-W * .2, W * .2), R.FRandRange(-D * .10, D * .16), 0); const FBox2D B(FVector2D(P.X - Z.X / 2 - 42, P.Y - Z.Y / 2 - 42), FVector2D(P.X + Z.X / 2 + 42, P.Y + Z.Y / 2 + 42)); bool bHit = false; for (auto& U : Used) if (U.Intersect(B)) bHit = true; if (bHit && t < 29) continue; Used.Add(B); Bx({ P.X, P.Y, .8f }, { Z.X + R.FRandRange(90, 160), Z.Y + R.FRandRange(90, 140), 1.6f }, MR, false, FRotator(0, R.FRandRange(-7, 7), 0)); Put3(N, P + FVector(0, 0, 1.6), 0, 1, true); const FString C = Ch[R.RandRange(0, 2)]; for (int32 k = 0; k < 4; ++k) if (R.FRand() < .72f) { const float a = k * 90; const FVector Q = P + FRotator(0, a, 0).Vector() * ((k % 2 ? Z.Y : Z.X) / 2 + 22); Put3(C, Q + FVector(0, 0, 1.6), a + 90 + R.FRandRange(-16, 16)); } const TCHAR* Fd[] = { TEXT("croissant"), TEXT("food_apple_01"), TEXT("wooden_bowl_01"), TEXT("jug_01"), TEXT("brass_goblets"), TEXT("chess_set"), TEXT("book_encyclopedia_set_01") }; const float Tz = Z.Z + 1.6f; Put3(TEXT("Lantern_01"), P + FVector(R.FRandRange(-10, 10), R.FRandRange(-8, 8), Tz), R.FRandRange(0, 360), .8f); Flames.Add(Lm(P + FVector(0, 0, Tz + 34), 16, 900, FLinearColor(1, .55, .22), false)); for (int32 k = 0; k < 5; ++k) { const float an = k * 72 + R.FRandRange(-20, 20); Put3(Fd[(Trade * 3 + k * 2 + R.RandRange(0, 1)) % 7], P + FVector(FMath::Cos(FMath::DegreesToRadians(an)) * Z.X * .32, FMath::Sin(FMath::DegreesToRadians(an)) * Z.Y * .32, Tz), R.FRandRange(0, 360)); } break; }
	// tools of the trade
	const TArray<TArray<FString>> Td = { { TEXT("wicker_basket_01"), TEXT("wooden_crate_01"), TEXT("wine_barrel_01") }, { TEXT("spinning_wheel_01"), TEXT("wicker_basket_02"), TEXT("Rockingchair_01") }, { TEXT("wooden_bucket_01"), TEXT("wine_barrel_01"), TEXT("wicker_basket_01") }, { TEXT("wooden_crate_01"), TEXT("wine_barrel_01"), TEXT("vintage_wooden_drawer_01") }, { TEXT("Rockingchair_01"), TEXT("wooden_bookshelf_worn"), TEXT("wicker_basket_02") }, { TEXT("fern_02"), TEXT("wooden_bucket_01"), TEXT("shrub_01") }, { TEXT("brass_pot_01"), TEXT("wooden_crate_01"), TEXT("wooden_bucket_01") }, { TEXT("painted_wooden_bench"), TEXT("wooden_crate_01"), TEXT("wooden_lantern_01") } }; for (auto& N : Td[Trade]) Fit(N, 0); if (R.FRand() < .5f) Fit(TEXT("painted_wooden_bench"), 0); if (R.FRand() < .5f) Fit(TEXT("vintage_wooden_drawer_01"), 0);
	for (int32 k = 0; k < 3; ++k) if (R.FRand() < .75f) { const FString N = k % 2 ? TEXT("hanging_picture_frame_01") : TEXT("fancy_picture_frame_01"); Put3(N, { -W * .3 + k * W * .3 + R.FRandRange(-20, 20), D / 2 - 4, 158 + R.FRandRange(-8, 14) }, 180); }
	if (R.FRand() < .75f) { const TCHAR* Who[] = { TEXT("Baker"), TEXT("Weaver"), TEXT("Fisher"), TEXT("Merchant"), TEXT("Elder"), TEXT("Gardener"), TEXT("Smith"), TEXT("Traveller") }; const FVector P = O + FVector(-Sx * W * .18, D * .22, 0); AOctLife* L = GetWorld()->SpawnActor<AOctLife>(P, FRotator(0, (RoomDoor - P).Rotation().Yaw, 0)); const FString GP = GA + TEXT("Gestures/AN_P_"); L->Name = Who[Trade]; L->Kind = TEXT("Person"); L->WaveA = Ld<UAnimSequence>(GP + TEXT("Wave")); L->Home = L->Goal = P; L->Setup(GA + TEXT("People/SK_") + L->Name, FString(), GP + (R.FRand() < .5f ? TEXT("Drink") : TEXT("TalkA")), 0, -90); if (Embody(L, L->Mesh, L->Name, GA + TEXT("People/SK_") + L->Name + TEXT("Dress"), false)) { L->bReal = true; UAnimSequence* N0 = L->Now; L->Now = nullptr; L->Play(N0, true); } else Hair(L, L->Mesh, L->Name); Life.Add(L); RoomA.Add(L); }
}
void AOctDirector::House(float Dt)
{
	for (int32 i = 0; i < Flames.Num(); ++i) if (Flames[i]) Flames[i]->SetIntensity((i ? 7 : 26) * (.86f + .10f * FMath::Sin(Clock * 9.1f + i) + .08f * FMath::Sin(Clock * 23.7f + i * 2)));
	if (Swap < 0) return; const float Was = Swap; Swap += Dt; APlayerController* PC = GetWorld()->GetFirstPlayerController(); AOctHero* H = PC ? Cast<AOctHero>(PC->GetPawn()) : nullptr; if (!H) return;
	if (Was < .28f && Swap >= .28f)
	{
		H->GetCharacterMovement()->StopMovementImmediately(); if (SwapTo >= 0) { BuildRoom(SwapTo); InHouse = SwapTo; H->SetActorLocationAndRotation(RoomDoor + FVector(0, 15, 92), FRotator(0, 90, 0), false, nullptr, ETeleportType::ResetPhysics); PC->SetControlRotation(FRotator(-8, 90, 0)); H->Zoom = 215; }
		else { const FDoor& D = Doors[InHouse]; const float Y = D.Out.Rotation().Yaw; H->SetActorLocationAndRotation(D.Pos + D.Out * 45 + FVector(0, 0, 100), FRotator(0, Y, 0), false, nullptr, ETeleportType::ResetPhysics); PC->SetControlRotation(FRotator(-5, Y, 0)); InHouse = -1; H->Zoom = 340; BuildRoom(-1); } H->LastPos = H->GetActorLocation(); if (PC->PlayerCameraManager) PC->PlayerCameraManager->StartCameraFade(1, 0, .45f, FLinearColor::Black, false, false);
	}
	if (Swap > .7f) { Swap = -1; H->bLocked = bTour; }
}
AOctGameMode::AOctGameMode() { DefaultPawnClass = AOctHero::StaticClass(); PlayerControllerClass = AOctPC::StaticClass(); HUDClass = AOctHUD::StaticClass(); }
void AOctGameMode::StartPlay() { Dir = GetWorld()->SpawnActor<AOctDirector>(); Super::StartPlay(); Dir->Build(); }

#if WITH_EDITOR
#include "Animation/Skeleton.h"
#endif
FString UOctTools::KeepProportions(USkeleton* S)
{
#if WITH_EDITOR
	if (!S) return TEXT("none"); const FReferenceSkeleton& R = S->GetReferenceSkeleton(); const int32 Sp = R.FindBoneIndex(TEXT("spine_03")), Pv = R.FindBoneIndex(TEXT("pelvis")); const FString Was = FString::Printf(TEXT("spine %d pelvis %d"), Sp >= 0 ? (int32)S->GetBoneTranslationRetargetingMode(Sp) : -1, Pv >= 0 ? (int32)S->GetBoneTranslationRetargetingMode(Pv) : -1);
	S->SetBoneTranslationRetargetingMode(0, EBoneTranslationRetargetingMode::Skeleton, true); S->SetBoneTranslationRetargetingMode(0, EBoneTranslationRetargetingMode::Animation, false); if (Pv >= 0) S->SetBoneTranslationRetargetingMode(Pv, EBoneTranslationRetargetingMode::AnimationScaled, false); S->MarkPackageDirty(); return Was;
#else
	return TEXT("");
#endif
}
