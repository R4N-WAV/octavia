#include "OctTown.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonSerializer.h"
#include "Dom/JsonObject.h"
FOctTown& FOctTown::Get() { static FOctTown T; return T; }
float FOctTown::Sample(const TArray<float>& G, double X, double Y) const
{
	if (!G.Num()) return 0;
	const double x = FMath::Clamp((X * .01 + 8) * 2, 0., NX - 1.001), y = FMath::Clamp((-Y * .01 + 8) * 2, 0., NY - 1.001);
	const int32 i = (int32)y, j = (int32)x; const float fy = y - i, fx = x - j;
	return FMath::Lerp(FMath::Lerp(G[i * NX + j], G[i * NX + j + 1], fx), FMath::Lerp(G[(i + 1) * NX + j], G[(i + 1) * NX + j + 1], fx), fy);
}
static FVector V3(const TArray<TSharedPtr<FJsonValue>>& A, int32 o = 0, double Z = 0) { return FOctTown::ToWorld(A[o]->AsNumber(), A[o + 1]->AsNumber(), A.Num() > o + 2 ? A[o + 2]->AsNumber() : Z); }
bool FOctTown::Load()
{
	if (bLoaded) return true;
	const FString D = FPaths::ProjectContentDir() / TEXT("Data/");
	TArray<uint8> B;
	if (!FFileHelper::LoadFileToArray(B, *(D + TEXT("fields.bin")))) { UE_LOG(LogTemp, Error, TEXT("Octavia: fields.bin missing")); return false; }
	FMemory::Memcpy(&NY, B.GetData(), 4); FMemory::Memcpy(&NX, B.GetData() + 4, 4);
	const int32 N = NY * NX; if (B.Num() < 8 + N * 12) return false;
	auto Rd = [&](TArray<float>& G, int32 k) { G.SetNumUninitialized(N); FMemory::Memcpy(G.GetData(), B.GetData() + 8 + int64(k) * N * 4, N * 4); }; Rd(H, 0); Rd(Sd, 1); Rd(Cd, 2);
	if (FFileHelper::LoadFileToArray(B, *(D + TEXT("instances.bin"))))
	{
		int32 o = 0; auto I = [&]() { int32 v; FMemory::Memcpy(&v, B.GetData() + o, 4); o += 4; return v; };
		for (int32 k = 0, K = I(); k < K; ++k)
		{
			const int32 L = I(); FString Nm; for (int32 i = 0; i < L; ++i) Nm.AppendChar((TCHAR)B[o + i]); o += L; const int32 C = I(); TArray<FTransform>& T = Instances.Add(Nm); T.Reserve(C);
			for (int32 i = 0; i < C; ++i) { float f[7]; FMemory::Memcpy(f, B.GetData() + o, 28); o += 28; T.Add(FTransform(FRotator(f[4], -f[3], f[5]), ToWorld(f[0], f[1], f[2]), Nm == TEXT("Bunting") ? FVector(f[6], 1, 1) : FVector(f[6]))); }
		}
	}
	FString S; TSharedPtr<FJsonObject> J; if (!FFileHelper::LoadFileToString(S, *(D + TEXT("town.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S), J)) return false;
	const TMap<FString, int32> RK = { {TEXT("main"),0},{TEXT("lane"),1},{TEXT("back"),2},{TEXT("alley"),3} };
	for (auto& KV : J->GetObjectField(TEXT("routes"))->Values)
	{
		auto O = KV.Value->AsObject(); FOctRoute R; R.Name = O->GetStringField(TEXT("name")); R.Rank = RK.FindRef(O->GetStringField(TEXT("cls")));
		for (auto& Q : O->GetArrayField(TEXT("pts"))) { auto& A = Q->AsArray(); R.P.Add(V3(A)); R.W.Add(A[3]->AsNumber() * 100); }
		Routes.Add(MoveTemp(R));
	}
	for (auto& Q : J->GetArrayField(TEXT("lamps"))) { auto& A = Q->AsArray(); Lamps.Add({ V3(A), FVector(A[3]->AsNumber(), -A[4]->AsNumber(), 0), TEXT("lamp") }); }
	for (auto& Q : J->GetArrayField(TEXT("nooks"))) { auto O = Q->AsObject(); auto& C = O->GetArrayField(TEXT("c")); auto& K = O->GetArrayField(TEXT("back")); Nooks.Add({ ToWorld(C[0]->AsNumber(), C[1]->AsNumber(), O->GetNumberField(TEXT("h"))), FVector(-K[0]->AsNumber(), K[1]->AsNumber(), 0).GetSafeNormal(), TEXT("nook") }); }
	for (auto& Q : J->GetArrayField(TEXT("marks"))) Smoke.Add(V3(Q->AsArray(), 1));
	for (auto& Q : J->GetObjectField(TEXT("canal"))->GetArrayField(TEXT("xy"))) CanalPath.Add(V3(Q->AsArray(), 0, -1.5));
	for (auto& KV : J->GetObjectField(TEXT("rooms"))->Values) { auto& A = KV.Value->AsArray(); const FVector P = ToWorld(A[0]->AsNumber(), A[1]->AsNumber(), A[5]->AsNumber()); Rooms.Add(FString(KV.Key), FVector4(P.X, P.Y, P.Z, FMath::Max(A[2]->AsNumber(), A[3]->AsNumber()) * 100)); RoomSize.Add(FString(KV.Key), FVector(A[2]->AsNumber() * 100, A[3]->AsNumber() * 100, -A[4]->AsNumber())); }
	for (auto& KV : J->GetObjectField(TEXT("landmarks"))->Values) { auto& A = KV.Value->AsObject()->GetArrayField(TEXT("box")); FVector P = ToWorld(A[0]->AsNumber(), A[1]->AsNumber(), 0); P.Z = Ground(P.X, P.Y); Landmarks.Add(KV.Value->AsObject()->GetStringField(TEXT("name")), P); LandmarkSize.Add(KV.Value->AsObject()->GetStringField(TEXT("name")), FVector(A[2]->AsNumber() * 50, A[3]->AsNumber() * 50, -A[4]->AsNumber())); }
	for (auto& R : Routes) { int32 Prev = -1; for (const FVector& P : R.P) { const int32 i = Node.Add(P); Edge.AddDefaulted(); NodeRank.Add(R.Rank); if (Prev >= 0) { Edge[i].Add(Prev); Edge[Prev].Add(i); } Prev = i; } }
	for (int32 a = 0; a < Node.Num(); ++a) for (int32 b = a + 1; b < Node.Num(); ++b) if (FVector::DistSquared2D(Node[a], Node[b]) < 170 * 170 && FMath::Abs(Node[a].Z - Node[b].Z) < 70) { Edge[a].AddUnique(b); Edge[b].AddUnique(a); }
	TArray<int32> Sq; for (int32 a = 0; a < Node.Num(); ++a) if (FVector::Dist2D(Node[a], Heart) < 1080 && Node[a].Z < 60) Sq.Add(a);
	for (int32 a : Sq) for (int32 b : Sq) if (a != b) { const FVector M = (Node[a] + Node[b]) * .5; if (FVector::Dist2D(M, Heart) > 430) { Edge[a].AddUnique(b); } }
	bLoaded = true; UE_LOG(LogTemp, Display, TEXT("Octavia: town loaded, %d street nodes, %d kinds of prop"), Node.Num(), Instances.Num()); return true;
}
int32 FOctTown::Nearest(const FVector& P) const { int32 B = 0; double D = 1e18; for (int32 i = 0; i < Node.Num(); ++i) { const double d = FVector::DistSquared(P, Node[i]); if (d < D) { D = d; B = i; } } return B; }
TArray<int32> FOctTown::Path(int32 A, int32 B) const
{
	TArray<int32> Out; if (!Node.IsValidIndex(A) || !Node.IsValidIndex(B)) return Out;
	TArray<float> G; G.Init(1e9f, Node.Num()); TArray<int32> From; From.Init(-1, Node.Num()); TArray<TPair<float, int32>> Q; auto L = [](const TPair<float, int32>& a, const TPair<float, int32>& b) { return a.Key < b.Key; }; G[A] = 0; Q.HeapPush({ 0.f, A }, L);
	while (Q.Num()) { TPair<float, int32> T; Q.HeapPop(T, L); const int32 n = T.Value; if (n == B) break; for (int32 m : Edge[n]) { const float g = G[n] + FVector::Dist(Node[n], Node[m]); if (g < G[m]) { G[m] = g; From[m] = n; Q.HeapPush({ g + (float)FVector::Dist(Node[m], Node[B]), m }, L); } } }
	if (B != A && From[B] < 0) return Out; for (int32 n = B; n >= 0; n = From[n]) Out.Insert(n, 0); return Out;
}
FVector FOctTown::RandomStreetPoint(FRandomStream& R, float MaxRank) const { for (int32 k = 0; k < 60; ++k) { const int32 i = R.RandHelper(Node.Num()); if (NodeRank[i] <= MaxRank) return Node[i]; } return Node.Num() ? Node[0] : FVector::ZeroVector; }
