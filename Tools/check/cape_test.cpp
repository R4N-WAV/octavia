// See cape.py. A stand-in heroine walks, runs, turns, stops and is teleported while the game's own cape code hangs on her shoulders.
#include "cape_world.h"
#include <chrono>
#include <cstdio>
#include <random>
struct UMaterialInterface {}; struct ELevelTick {}; struct FActorComponentTickFunction; struct FLinearColor {}; struct FProcMeshTangent {}; struct ECollisionEnabled { enum { NoCollision }; }; struct USceneComponent {}; struct FWorld0 { double T = 0; double GetTimeSeconds() const { return T; } } World;
struct AActor { USceneComponent* GetRootComponent() { return nullptr; } } Owner;
struct UProceduralMeshComponent { void SetupAttachment(USceneComponent*) {} void SetUsingAbsoluteLocation(bool) {} void SetUsingAbsoluteRotation(bool) {} void SetCollisionEnabled(int) {} void SetRenderCustomDepth(bool) {} void SetCustomDepthStencilValue(int) {} void RegisterComponent() {} void SetMaterial(int, UMaterialInterface*) {} void SetWorldLocation(const FVector&) {} template<class... A> void CreateMeshSection_LinearColor(int, A&&...) {} template<class... A> void UpdateMeshSection_LinearColor(int, A&&...) {} };
template<class T> T* NewObject(AActor*) { return new T; }
/** Mannequin-like bones in component space: X right, Y forward, Z up, feet at 0 (the mesh faces +Y) */
struct USkeletalMeshComponent
{
	FVector Pos; double Yaw = 0, Ph = 0, Sp = 0; FTransform GetComponentTransform() const { return { FQuat(FVector::UpVector, Yaw / 57.29578), Pos }; } FVector GetComponentLocation() const { return Pos; } FRotator GetComponentRotation() const { FRotator r; r.Yaw = Yaw; return r; }
	FVector Bone(const std::string& n) const
	{
		const double k = std::min(1., Sp / 210), a = std::sin(Ph) * .42 * k, lean = Sp > 330 ? .12 : .03, bob = 2 * std::fabs(std::sin(Ph)) * k, side = n.size() > 2 && n.substr(n.size() - 2) == "_l" ? 1 : -1; auto Up = [&](double x, double y, double z) { return FVector(x, y + (z - 95) * lean, z + bob); };
		if (n == "pelvis") return Up(0, 0, 95); if (n == "spine_05") return Up(0, -2, 128); if (n == "neck_01") return Up(0, -1, 147); const std::string b = n.substr(0, n.size() - 2); const double s = side * a, sx = side * -1.;
		if (b == "clavicle") return Up(sx * 3, 0, 143); if (b == "upperarm") return Up(sx * 17, -1, 141); if (b == "lowerarm") return Up(sx * 21, -1 - std::sin(s) * 26, 141 - std::cos(s) * 26); if (b == "hand") return Up(sx * 22, 4 - std::sin(s) * 48, 141 - std::cos(s) * 49); if (b == "thigh") return Up(sx * 9, 0, 92); if (b == "calf") return Up(sx * 9, std::sin(s) * 42, 92 - std::cos(s) * 42); if (b == "foot") return FVector(sx * 9, std::sin(s) * 82 - std::max(0., -std::sin(s)) * 10, 9 + std::max(0., -std::sin(s)) * 20); return {};
	}
	FVector GetSocketLocation(const char* n) const { return GetComponentTransform().TransformPosition(Bone(n)); } FTransform GetSocketTransform(const char* n) const { FTransform t = GetComponentTransform(); t.T = GetSocketLocation(n); t.Q = t.Q * FQuat(FVector(1, 0, 0), Sp > 330 ? -.12 : -.03); return t; }
};
struct UActorComponent { AActor* GetOwner() { return &Owner; } FWorld0* GetWorld() { return &World; } void TickComponent(float, ELevelTick, FActorComponentTickFunction*) {} void AddTickPrerequisiteComponent(void*) {} };
struct UOctCape : UActorComponent
{
	using Super = UActorComponent; UProceduralMeshComponent* Sheet = nullptr; USkeletalMeshComponent* Body = nullptr; bool bWater = false; void Start(USkeletalMeshComponent*, UMaterialInterface*); void TickComponent(float, ELevelTick, FActorComponentTickFunction*);
#include "cape_members.inc"
};
#include "cape.inc"
struct FOut { double Shake = 0, Stretch = 0, Sink = 0, Wild = 0, Ms = 0; std::vector<FVector> End; };
/** drive: 0 walk straight, 1 stand, run, turn hard, stop, 2 the same with a teleport */
static FOut Go(int Drive, double Fps, bool bHitch, double Secs = 12)
{
	World.T = 0; USkeletalMeshComponent B; B.Yaw = 30; UOctCape C; C.Start(&B, nullptr); std::mt19937 R(5); std::uniform_real_distribution<double> U(-1, 1); FOut O; const int NX = UOctCape::NX, NY = UOctCape::NY; std::vector<FVector> V0, V1; double Sum = 0, N = 0, D1 = 0; long Frames = 0; std::vector<double> Str; double T = 0;
	while (T < Secs)
	{
		double Dt = 1 / Fps * (1 + .06 * U(R)); if (bHitch && Frames % 97 == 50) Dt = .12; T += Dt; World.T = T; const double Was = B.Yaw; double Sp = Drive == 0 ? 160 : T < 2 ? 0 : T < 5 ? 480 : T < 8 ? 210 : 0; B.Sp += (Sp - B.Sp) * std::min(1., Dt * 6); if (Drive) { if (T > 5 && T < 5.4) B.Yaw += 420 * Dt; if (T > 9 && T < 9.6) B.Yaw -= 300 * Dt; } B.Pos += B.GetComponentTransform().GetUnitAxis(EAxis::Y) * (B.Sp * Dt); B.Ph += B.Sp * Dt / 38; if (Drive == 2 && T > 6 && T - Dt <= 6) { B.Pos += FVector(5000, -3000, 200); B.Yaw += 140; }
		const auto t0 = std::chrono::steady_clock::now(); C.TickComponent((float)Dt, {}, nullptr); O.Ms += std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count(); ++Frames;
		const FTransform X = B.GetComponentTransform(); std::vector<FVector> L(NX * NY); for (int k = 0; k < NX * NY; ++k) L[k] = X.InverseTransformPosition(C.P[k]); // seen from the body
		if (V0.size() && T > 1.5) { double s = 0; for (int k = NX; k < NX * NY; ++k) { const FVector v = (L[k] - V0[k]) * (1 / Dt); if (V1.size()) s += (v - V1[k]).Size() ; } if (V1.size()) { Sum += s / (NX * (NY - 1)); ++N; } } // change of speed from one frame to the next: what the eye reads as trembling
		if (V0.size()) { V1.resize(NX * NY); for (int k = 0; k < NX * NY; ++k) { V1[k] = (L[k] - V0[k]) * (1 / Dt); O.Wild = std::max(O.Wild, L[k].Size() > 1e4 || L[k].Size() != L[k].Size() ? 1e9 : (L[k] - B.Bone("spine_05")).Size()); } } V0 = L;
		for (int j = 0; j + 1 < NY; ++j) for (int i = 0; i < NX; ++i) Str.push_back((C.P[(j + 1) * NX + i] - C.P[j * NX + i]).Size() / C.RY);
		{ const FVector a = B.Bone("pelvis"), b = B.Bone("spine_05"), ab = b - a; for (int k = NX * 3; k < NX * NY; ++k) { const double t = std::clamp(((L[k] - a) | ab) / ab.SizeSquared(), 0., 1.); O.Sink = std::max(O.Sink, 14.5 - (L[k] - (a + ab * t)).Size()); } }
	}
	O.Shake = Sum / std::max(1., N); std::nth_element(Str.begin(), Str.begin() + Str.size() * 99 / 100, Str.end()); O.Stretch = Str[Str.size() * 99 / 100]; O.Ms /= Frames; O.End = V0; return O;
}
/** stretch: the first row lies bunched on the shoulders by design, 1.8 is its normal shape */
int main()
{
	bool bBad = false; std::vector<FVector> Ref; const char* D[] = { "steady walk", "run, turn, stop", "with a teleport" };
	for (int d = 0; d < 3; ++d) for (double f : { 30., 60., 75., 120. }) { const FOut O = Go(d, f, d == 1); const bool b = O.Wild > 160 || O.Stretch > 1.85 || O.Sink > 3 || O.Shake > 30; bBad |= b; std::printf("%-16s %4.0f fps  trembling %6.1f cm/s a frame  stretch %.2f  sinks into the back %4.1f cm  reach %4.0f cm  %.3f ms a frame%s\n", D[d], f, O.Shake, O.Stretch, std::max(0., O.Sink), O.Wild, O.Ms, b ? "  <-" : ""); }
	return bBad;
}
