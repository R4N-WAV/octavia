#pragma once
#include "CoreMinimal.h"
/** The approved map at run time: heights, street distance, canal distance, routes. Town metres (east, north) <-> Unreal cm (X = east, Y = -north). */
struct FOctRoute { FString Name; int32 Rank = 0; TArray<FVector> P; TArray<float> W; };
struct FOctSpot { FVector Pos; FVector Dir; FString Kind; };
class FOctTown
{
public:
	static FOctTown& Get();
	bool Load();
	float Ground(double X, double Y) const { return Sample(H, X, Y) * 100.f; }
	float Street(double X, double Y) const { return Sample(Sd, X, Y) * 100.f; }   // negative on the street
	float Canal(double X, double Y) const { return Sample(Cd, X, Y) * 100.f; }    // negative over water
	static FVector ToWorld(double E, double N, double Z) { return FVector(E * 100, -N * 100, Z * 100); }
	FVector RandomStreetPoint(FRandomStream& R, float MaxRank = 3) const;
	TArray<FOctRoute> Routes; TArray<FOctSpot> Nooks, Lamps; TArray<FVector> Smoke, CanalPath; TMap<FString, FVector4> Rooms; TMap<FString, FVector> Landmarks; TMap<FString, FVector> RoomSize, LandmarkSize; // half width, half depth, yaw
	TMap<FString, TArray<FTransform>> Instances;
	/** street graph: every route point, joined where streets meet */
	TArray<FVector> Node; TArray<TArray<int32>> Edge; TArray<uint8> NodeRank;
	int32 Nearest(const FVector& P) const;
	TArray<int32> Path(int32 A, int32 B) const;
	const FVector Heart = FVector(11800, -9800, 0);
private:
	float Sample(const TArray<float>& G, double X, double Y) const;
	int32 NY = 0, NX = 0; TArray<float> H, Sd, Cd; bool bLoaded = false;
};
