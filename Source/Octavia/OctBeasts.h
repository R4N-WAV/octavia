#pragma once
/** What the town's cats and dogs, and the deer and rabbits outside it, are up to. Same rules as OctLives.h: no engine types, and
	Tools/check/beasts_test.cpp runs this very code. Dogs belong to a resident and walk the way they walked; cats have a few favourite
	places near one home; deer graze together, look up when somebody comes near, and run when they come nearer still. */
#include "OctLives.h"
namespace OctLives
{
enum class EBeast : int { Cat, Dog, Deer, Rabbit };
enum class EDo : int { Stand, Sit, Graze, Walk, Run, Petted, Num };
struct FBeast
{
	EBeast Kind = EBeast::Cat; int Owner = -1, Lead = -1; FVec Home; std::vector<FVec> Haunt; double Speed = 60; // Lead: whose herd this is
	// state, read by the game every frame
	FVec Pos; double Yaw = 0, Pace = 0; EDo Do = EDo::Stand; bool bHidden = false;
	double Spin = 0, Wait = 0, Fear = 0, Since = 0, Petting = 0, Shy = 0; std::vector<FVec> Way; int At = 0; bool bSitter = false; FVec Mark;
	bool Going() const { return At < (int)Way.size(); }
};
class FBeasts
{
public:
	std::vector<FBeast> B;
	void Start(const FTown& T, int Cats, int Dogs, const std::vector<FVec>& Deer, const std::vector<FVec>& Rabbits, unsigned Seed);
	void Step(const FTown& T, double Dt, double Hour, const FVec* Player);
	void Pet(int i, const FVec& From); // she kneels down to stroke it
private:
	unsigned Rand = 1; double Rnd(double A, double C); int Pick(int N); std::vector<std::vector<FVec>> Trail; std::vector<FVec> Last; // where each dog's owner has walked
	void Follow(const FTown& T, int i, double Dt); void Prowl(const FTown& T, int i, double Dt, double Hour, const FVec* Player); void Wild(const FTown& T, int i, double Dt, const FVec* Player);
	bool Meadow(const FWorld& W, const FVec& A, const FVec& C) const; bool Route(const FWorld& W, FBeast& Q, const FVec& To) const; void Tread(const FWorld& W, FBeast& Q, double Dt, double Fast, bool bWild) const;
};
}
