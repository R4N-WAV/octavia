#pragma once
/** Daily lives of the townsfolk: homes, households, work, errands, meetings, and walking without bumping into each other.
	No engine types on purpose. AOctDirector runs it in the game and Tools/check/lives_test.cpp runs the very same code over simulated days.
	Centimetres, X = east, Y = -north, yaw in degrees, as in the game. */
#include <functional>
#include <vector>
namespace OctLives
{
struct FVec { double X = 0, Y = 0, Z = 0; };
enum class EAct : int { Idle, Walk, Wave, TalkA, TalkB, Drink, Sweep, WarmHands, Num };
enum ETrade : int { Baker, Weaver, Fisher, Merchant, Elder, Gardener, Smith, Traveller, TradeNum }; // same order as the game's list of people
struct FDoor { FVec Pos, Out; };
struct FSolid { double X, Y, Yaw, HalfX, HalfY; };
struct FPlace { FVec Pos; double HalfX = 0, HalfY = 0, Yaw = 0; };
/** What people need to know about the town. The game and the test fill it from the same files. */
struct FWorld
{
	std::vector<FVec> Node; std::vector<std::vector<int>> Edge; std::vector<int> Rank;
	std::vector<FDoor> Doors; std::vector<FPlace> Stalls, Seats; std::vector<FSolid> Solids; FVec Heart;
	FPlace Market, Bell, Yard, Landing, Mill, Outlook; FVec Inn, Bakery, DyeHouse, WaterMill, Well;
	std::function<double(double, double)> Street, Ground; // Street: distance to the street edge, negative on it
	void Prepare(); // call once after filling: drops street points buried under the terrain, indexes the solids
	bool Clear(double X, double Y, bool bOffStreet = false) const;
	bool Open(const FVec& A, const FVec& B) const; void Detour(const FVec& A, const FVec& B, int Depth, std::vector<FVec>& Out) const; // nothing solid between two points; turns to add if there is
	int Nearest(const FVec& P) const; std::vector<int> Path(int A, int B) const;
private:
	std::vector<std::vector<int>> Cell; double CX0 = 0, CY0 = 0; int CNX = 0, CNY = 0;
};
struct FStop { double Hour = 0; FVec Pos; double Yaw = 0; EAct Act = EAct::Idle; bool bInside = false; int Door = -1, With = -1; const char* Why = ""; };
struct FPerson
{
	int Trade = 0, Home = 0, House = 0; double Speed = 135, Side = 70; std::vector<int> Friends; std::vector<FStop> Day;
	// state, read by the game every frame
	FVec Pos; double Yaw = 0, Pace = 0; EAct Act = EAct::Idle; bool bHidden = false, bHold = false;
	int Stop = -1, At = 0; std::vector<FVec> Way; std::vector<bool> Off; double Turn = 0, Stuck = 0, Chat = 0, Hello = 0; int ChatWith = -1; double Least = 1e18, Since = 0; int LeastAt = -1; // nearest yet to the next turn, and for how long there has been no progress
	bool Walking() const { return At < (int)Way.size(); }
};
class FTown
{
public:
	FWorld W; std::vector<FPerson> P;
	void Start(int People, unsigned Seed); // homes, households and friends, then the first day
	void NewDay();                         // same people, different errands: agrees the meetings; Step then plans one person a frame, so midnight costs nothing visible
	void Step(double Dt, double Hour, const FVec* Player);
private:
	struct FMeet { double Hour; FStop S; double Stay; }; std::vector<std::vector<FMeet>> Meet; int ToPlan = 1 << 30, StallAt = 0; void Plan(int i);
	unsigned Rand = 1; double LastHour = -1; std::vector<FVec> Taken;
	double Rnd(double A, double B); int Pick(int N);
	bool Spot(const FPlace& In, FVec& Out, double Gap = 100); FVec StreetSpot(int MaxRank); FStop DoorStop(int Door, bool bInside, const char* Why) const;
	double Hours(const FPerson& Q, const FVec& A, const FVec& B) const;
	void Walk(FPerson& Q, const FStop& G); void Move(int i, double Dt, const FVec* Player);
};
}
