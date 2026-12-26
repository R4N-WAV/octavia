#pragma once
/** Daily lives of the townsfolk: homes, households, work, errands, meetings, and walking without bumping into each other.
	No engine types on purpose. AOctDirector runs it in the game and Tools/check/lives_test.cpp runs the very same code over simulated days.
	Centimetres, X = east, Y = -north, yaw in degrees, as in the game. */
#include <cmath>
#include <functional>
#include <vector>
namespace OctLives
{
struct FVec { double X = 0, Y = 0, Z = 0; };
inline constexpr double Deg = 57.29577951308232; inline double Dist(const FVec& A, const FVec& B) { return std::hypot(A.X - B.X, A.Y - B.Y); } inline double YawTo(const FVec& A, const FVec& B) { return std::atan2(B.Y - A.Y, B.X - A.X) * Deg; }
enum class EAct : int { Idle, Walk, Wave, TalkA, TalkB, Drink, Sweep, WarmHands, Sit, SitTalk, Num };
enum ETrade : int { Baker, Weaver, Fisher, Merchant, Elder, Gardener, Smith, Traveller, TradeNum }; // same order as the game's list of people
struct FDoor { FVec Pos, Out; };
struct FSolid { double X, Y, Yaw, HalfX, HalfY; double C = 1, S = 0; }; // C, S: filled by Prepare
struct FPlace { FVec Pos; double HalfX = 0, HalfY = 0, Yaw = 0; };
/** Shared by people and animals. The gap from one yaw to another, -180 to 180, and turning the way a body does: it speeds up, slows down and never overshoots. */
double YawGap(double From, double To); void TurnEased(double& Yaw, double& Spin, double Want, double Most, double Dt); inline double Clamp01(double V) { return V < 0 ? 0 : V > 1 ? 1 : V; }
/** What people need to know about the town. The game and the test fill it from the same files. */
struct FWorld
{
	std::vector<FVec> Node; std::vector<std::vector<int>> Edge; std::vector<int> Rank;
	std::vector<FDoor> Doors; std::vector<FPlace> Stalls, Seats; std::vector<FSolid> Solids; FVec Heart;
	FPlace Market, Bell, Yard, Landing, Mill, Outlook; FVec Inn, Bakery, DyeHouse, WaterMill, Well;
	std::function<double(double, double)> Street, Ground, Canal; // Street, Canal: distance to the edge, negative on the street or over water
	void Prepare(); // call once after filling: drops street points buried under the terrain, indexes the solids
	bool Clear(double X, double Y, bool bOffStreet = false, double Body = 28) const; // routes are planned with a wider body (Wide) than people walk with, so a route never grazes a corner
	static constexpr double Wide = 33; std::vector<FVec> Standing; // people to plan around, only while a blocked walker looks for another way
	bool Open(const FVec& A, const FVec& B, bool bOffStreet = true, double Body = 33) const; // nothing solid on the straight line between two points
	bool Around(const FVec& A, const FVec& B, std::vector<FVec>& Out, int Try = 0) const; // adds the turns needed to get from A to B past whatever stands there; false if there is no way nearby
	bool Reach(const FVec& P) const; // can somebody walk here from the nearest street point
	int Nearest(const FVec& P) const; std::vector<int> Path(int A, int B) const;
private:
	std::vector<std::vector<int>> Cell; double CX0 = 0, CY0 = 0; int CNX = 0, CNY = 0;
};
struct FStop { double Hour = 0; FVec Pos; double Yaw = 0; EAct Act = EAct::Idle; bool bInside = false; int Door = -1, With = -1; const char* Why = ""; };
struct FPerson
{
	int Trade = 0, Home = 0, House = 0; double Speed = 135, Side = 70; std::vector<int> Friends; std::vector<FStop> Day;
	// state, read by the game every frame. Pace is the real speed over the ground, so the walk clip can be matched to it
	FVec Pos; double Yaw = 0, Pace = 0; EAct Act = EAct::Idle; bool bHidden = false, bHold = false;
	int Stop = -1, At = 0; std::vector<FVec> Way; std::vector<bool> Off; double Go = 0, Spin = 0, Lean = 0, Stuck = 0, Chat = 0, Hello = 0; int ChatWith = -1; double Push = 0, Again = 0; bool bPlace = false; double Since = 0; FVec Mark; // Push: seconds left of squeezing past. Again: seconds in which a second failure counts as being blocked. bPlace: the clock was moved while they were held. // for how long they have been within half a metre of Mark while trying to walk
	double Seat = 0; // 0 on their feet, 1 sitting: they stop in front of the bench, turn round, then ease back onto it, and stand up before they leave
	FVec Shown() const { const double e = Seat * Seat * (3 - 2 * Seat) * SeatBack; return { Pos.X - std::cos(Yaw / Deg) * e, Pos.Y - std::sin(Yaw / Deg) * e, Pos.Z }; } // where to draw them
	static constexpr double SeatRing = 178, SeatBack = 38; // standing place and slide back, from the middle of a seat alcove: the bench runs from 1.92 to 2.39 m (nook() in world_props.py)
	bool Walking() const { return At < (int)Way.size(); }
};
class FTown
{
public:
	FWorld W; std::vector<FPerson> P; bool bSeats = true; // false if the sitting clips are missing: people then stand in the alcoves
	void Start(int People, unsigned Seed); // homes, households and friends, then the first day. The same seed always gives the same town and the same days
	void NewDay();                         // same people, different errands: Step then agrees one meeting or plans one person a frame, so midnight costs nothing visible
	void Step(double Dt, double Hour, const FVec* Player);
private:
	struct FMeet { double Hour; FStop S; double Stay; }; std::vector<std::vector<FMeet>> Meet; std::vector<char> Busy; int ToPlan = 1 << 30, ToMeet = 1 << 30, StallAt = 0; void Agree(int k); void Plan(int i); bool PlanSome();
	unsigned Rand = 1, Seed0 = 1, DayNo = 0; double LastHour = -1; void Reseed(unsigned A, unsigned B); std::vector<FVec> Taken;
	double Rnd(double A, double B); int Pick(int N);
	bool Spot(const FPlace& In, FVec& Out, double Gap = 100); FVec StreetSpot(int MaxRank); FStop DoorStop(int Door, bool bInside, const char* Why) const;
	double Hours(const FPerson& Q, const FVec& A, const FVec& B) const;
	void Walk(FPerson& Q, const FStop& G); void Move(int i, double Dt, const FVec* Player); void Coast(FPerson& Q, double Dt) const; void Settle(FPerson& Q, double Dt) const; bool Bench(FStop& S);
};
}
