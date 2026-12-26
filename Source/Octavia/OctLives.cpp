#include "OctLives.h"
#include <algorithm>
#include <cmath>
#include <queue>
namespace OctLives
{
static const double HourSeconds = 75; // one game hour lasts 75 s, as in AOctDirector::DayNight
static double Delta(double A, double B) { double D = std::fmod(B - A, 360.); if (D > 180) D -= 360; if (D < -180) D += 360; return D; }
static double Clamp(double V, double A, double B) { return V < A ? A : V > B ? B : V; }
static const double Accel = 260, Brake = 340, Halt = 900; // cm/s2: setting off, easing to a stop, stopping short of something
double YawGap(double A, double B) { return Delta(A, B); }
void TurnEased(double& Yaw, double& Spin, double Want, double Most, double Dt)
{
	const double D = Delta(Yaw, Want), Rate = Clamp(D * 6, -Most, Most); Spin += Clamp(Rate - Spin, -1500 * Dt, 1500 * Dt); double S = Spin * Dt; if (S * D <= 0 && std::fabs(D) < 1) { Spin = 0; return; } if (std::fabs(S) > std::fabs(D) && S * D > 0) { S = D; Spin = 0; } Yaw += S;
}
// ---------------------------------------------------------------- the town as walkers see it
void FWorld::Prepare()
{
	for (size_t i = 0; i < Node.size(); ++i) if (std::fabs(Ground(Node[i].X, Node[i].Y) - Node[i].Z) > 12) { for (int k : Edge[i]) { auto& E = Edge[k]; E.erase(std::remove(E.begin(), E.end(), (int)i), E.end()); } Edge[i].clear(); }
	// keep only what can be reached from the Heart, so nobody is sent somewhere without a way back
	int S = -1; double Best = 1e18; for (size_t i = 0; i < Node.size(); ++i) if (!Edge[i].empty() && Dist(Node[i], Heart) < Best) { Best = Dist(Node[i], Heart); S = (int)i; }
	std::vector<char> Seen(Node.size(), 0); std::vector<int> Q; if (S >= 0) { Q.push_back(S); Seen[S] = 1; }
	while (!Q.empty()) { const int n = Q.back(); Q.pop_back(); for (int m : Edge[n]) if (!Seen[m]) { Seen[m] = 1; Q.push_back(m); } }
	for (size_t i = 0; i < Node.size(); ++i) if (!Seen[i]) Edge[i].clear();
	for (auto& s : Solids) { s.C = std::cos(s.Yaw / Deg); s.S = std::sin(s.Yaw / Deg); }
	double X1 = -1e18, Y1 = -1e18; CX0 = CY0 = 1e18; for (auto& s : Solids) { CX0 = std::min(CX0, s.X - 400); CY0 = std::min(CY0, s.Y - 400); X1 = std::max(X1, s.X + 400); Y1 = std::max(Y1, s.Y + 400); }
	if (Solids.empty()) return; CNX = (int)((X1 - CX0) / 200) + 1; CNY = (int)((Y1 - CY0) / 200) + 1; Cell.assign((size_t)CNX * CNY, {});
	for (size_t k = 0; k < Solids.size(); ++k) { const FSolid& s = Solids[k]; const double r = std::hypot(s.HalfX, s.HalfY) + 40; for (int j = (int)((s.Y - r - CY0) / 200); j <= (int)((s.Y + r - CY0) / 200); ++j) for (int i = (int)((s.X - r - CX0) / 200); i <= (int)((s.X + r - CX0) / 200); ++i) if (i >= 0 && j >= 0 && i < CNX && j < CNY) Cell[(size_t)j * CNX + i].push_back((int)k); }
	// a stall that backs onto a wall is minded from its end; one that cannot be reached at all is left alone
	std::vector<FPlace> Good; for (FPlace X : Stalls) { const FVec Behind = X.Pos; const double a = X.Yaw / Deg; for (double s : { 0., 175., -175. }) { X.Pos.X = Behind.X - std::sin(a) * s; X.Pos.Y = Behind.Y + std::cos(a) * s; if (Clear(X.Pos.X, X.Pos.Y) && Reach(X.Pos)) { Good.push_back(X); break; } } } Stalls = Good;
}
bool FWorld::Reach(const FVec& V) const { std::vector<FVec> T; const int n = Nearest(V); return Dist(V, Node[n]) < 1500 && (Open(Node[n], V) || Around(Node[n], V, T, 2)); }
bool FWorld::Clear(double X, double Y, bool bOffStreet, double Body) const
{
	const double St = Street(X, Y); if (St > -30 && (!bOffStreet || (Canal && Canal(X, Y) < 45))) return false; if (Body > 30) for (auto& O : Standing) if (std::hypot(O.X - X, O.Y - Y) < 48) return false; const int i = (int)std::floor((X - CX0) / 200), j = (int)std::floor((Y - CY0) / 200); if (i < 0 || j < 0 || i >= CNX || j >= CNY) return true;
	for (int k : Cell[(size_t)j * CNX + i]) { const FSolid& s = Solids[k]; const double dx = X - s.X, dy = Y - s.Y, u = std::max(0., std::fabs(dx * s.C + dy * s.S) - s.HalfX), v = std::max(0., std::fabs(dy * s.C - dx * s.S) - s.HalfY); if (u * u + v * v < Body * Body) return false; }
	return true;
}
bool FWorld::Open(const FVec& A, const FVec& B, bool bOff, double Body) const { const double L = Dist(A, B); const int N = (int)(L / 15) + 1; for (int k = 1; k < N; ++k) { const double u = (double)k / N; if (!Clear(A.X + (B.X - A.X) * u, A.Y + (B.Y - A.Y) * u, bOff, Body)) return false; } return true; }
/** A* over a 25 cm grid laid along the blocked stretch, then pulled straight. Finds a way whenever there is one within five metres either side, or ten on a second look, or for somebody squeezing sideways on a third; leaving the street costs three times as much as staying on it. */
bool FWorld::Around(const FVec& A, const FVec& B, std::vector<FVec>& Out, int Try) const
{
	const bool bWide = Try > 0; const double L = Dist(A, B), Cs = 25, Body = Try < 2 ? Wide : 28; if (Open(A, B, true, Body)) return true; if (L < 1 || L > 4000) return false; const double ux = (B.X - A.X) / L, uy = (B.Y - A.Y) / L; const int Mid = bWide ? 40 : 20, End = bWide ? 28 : 8, NA = (int)(L / Cs) + End * 2 + 1, NB = Mid * 2 + 1, S = End * NB + Mid, E = std::min(NA - 1, End + (int)std::lround(L / Cs)) * NB + Mid; // rows run along the way, some to spare at each end
	auto At = [&](int k) { const double a = (k / NB - End) * Cs, b = (k % NB - Mid) * Cs; return FVec{ A.X + ux * a - uy * b, A.Y + uy * a + ux * b, 0 }; };
	std::vector<signed char> Kind((size_t)NA * NB, -1); std::vector<float> G((size_t)NA * NB, 1e18f); std::vector<int> From((size_t)NA * NB, -1); using FItem = std::pair<float, int>; std::priority_queue<FItem, std::vector<FItem>, std::greater<FItem>> Q; G[S] = 0; Q.push({ 0.f, S });
	auto What = [&](int k) { if (Kind[k] < 0) { const FVec V = At(k); Kind[k] = k == S || k == E ? 1 : Clear(V.X, V.Y, false, Body) ? 1 : Clear(V.X, V.Y, true, Body) ? 2 : 0; } return Kind[k]; };
	while (!Q.empty())
	{
		const float f = Q.top().first; const int n = Q.top().second; Q.pop(); if (n == E) break; const int r = n / NB, q = n % NB; const float H0 = (float)std::hypot(r - E / NB, q - Mid); if (f > G[n] + H0 + 1e-3f) continue;
		for (int dr = -1; dr <= 1; ++dr) for (int dq = -1; dq <= 1; ++dq)
		{
			const int r2 = r + dr, q2 = q + dq, m = r2 * NB + q2; if ((!dr && !dq) || r2 < 0 || q2 < 0 || r2 >= NA || q2 >= NB || !What(m)) continue; if (dr && dq && (!What(r * NB + q2) || !What(r2 * NB + q))) continue; // never cut a corner
			const float g = G[n] + (dr && dq ? 1.4142f : 1.f) * (What(m) == 2 ? 3.f : 1.f); if (g < G[m] - 1e-4f) { G[m] = g; From[m] = n; Q.push({ g + (float)std::hypot(r2 - E / NB, q2 - Mid), m }); }
		}
	}
	if (From[E] < 0) return Try < 2 && Around(A, B, Out, Try + 1); std::vector<FVec> Way; std::vector<bool> On; for (int k = From[E]; k >= 0 && k != S; k = From[k]) { Way.push_back(At(k)); On.push_back(What(k) == 1); } std::reverse(Way.begin(), Way.end()); std::reverse(On.begin(), On.end());
	FVec P = A; for (size_t k = 0; k < Way.size();) { if (Open(P, B, false, Body)) break; size_t Far = k; bool bOn = On[k]; for (size_t m = k + 1; m < Way.size(); ++m) { bOn = bOn && On[m]; if (Open(P, Way[m], !bOn, Body)) Far = m; else if (m > Far + 6) break; } P = Way[Far]; Out.push_back(P); k = Far + 1; }
	return true;
}
int FWorld::Nearest(const FVec& P) const { int B = 0; double D = 1e18; for (size_t i = 0; i < Node.size(); ++i) if (!Edge[i].empty()) { const double d = std::hypot(Dist(P, Node[i]), P.Z - Node[i].Z); if (d < D) { D = d; B = (int)i; } } return B; }
std::vector<int> FWorld::Path(int A, int B) const
{
	std::vector<int> Out; std::vector<double> G(Node.size(), 1e18); std::vector<int> From(Node.size(), -1); using FItem = std::pair<double, int>; std::priority_queue<FItem, std::vector<FItem>, std::greater<FItem>> Q; G[A] = 0; Q.push({ 0., A });
	while (!Q.empty()) { const int n = Q.top().second; Q.pop(); if (n == B) break; for (int m : Edge[n]) { const double g = G[n] + Dist(Node[n], Node[m]); if (g < G[m]) { G[m] = g; From[m] = n; Q.push({ g + Dist(Node[m], Node[B]), m }); } } }
	if (A != B && From[B] < 0) return Out; for (int n = B; n >= 0; n = From[n]) Out.push_back(n); std::reverse(Out.begin(), Out.end()); return Out;
}
// ---------------------------------------------------------------- planning
double FTown::Rnd(double A, double B) { Rand = Rand * 1664525u + 1013904223u; return A + (B - A) * ((Rand >> 8) / 16777216.); }
void FTown::Reseed(unsigned A, unsigned B) { unsigned H = Seed0 * 2654435761u ^ (A + 1) * 2246822519u ^ (B + 1) * 3266489917u; H ^= H >> 15; H *= 2246822519u; H ^= H >> 13; Rand = H; }
int FTown::Pick(int N) { return N > 0 ? std::min(N - 1, (int)Rnd(0, N)) : 0; }
/** a free standing place inside an area, at arm's length from every other place given out today */
bool FTown::Spot(const FPlace& In, FVec& Out, double Gap)
{
	const double c = std::cos(In.Yaw / Deg), s = std::sin(In.Yaw / Deg);
	for (int k = 0; k < 80; ++k)
	{
		const double Grow = 1 + k * .015, x = Rnd(-In.HalfX, In.HalfX) * Grow, y = Rnd(-In.HalfY, In.HalfY) * Grow; FVec Q{ In.Pos.X + x * c - y * s, In.Pos.Y + x * s + y * c, 0 };
		if (!W.Clear(Q.X, Q.Y) || W.Street(Q.X, Q.Y) > -45 || Dist(Q, W.Heart) < 420) continue; bool bOk = true; for (auto& T : Taken) if (Dist(T, Q) < Gap) { bOk = false; break; } if (!bOk || !W.Reach(Q)) continue;
		Q.Z = W.Ground(Q.X, Q.Y); Taken.push_back(Q); Out = Q; return true;
	}
	return false;
}
FVec FTown::StreetSpot(int MaxRank)
{
	FVec Q; for (int k = 0; k < 200; ++k) { const int n = Pick((int)W.Node.size()); if (W.Edge[n].empty() || W.Rank[n] > MaxRank) continue; if (Spot({ W.Node[n], 160, 160, 0 }, Q)) return Q; } return W.Node[W.Nearest(W.Heart)];
}
/** a free place on the bench of some seat alcove, with company if there is any */
bool FTown::Bench(FStop& S)
{
	if (W.Seats.empty()) return false; for (int k = 0; k < 40; ++k)
	{
		const FPlace& X = W.Seats[Pick((int)W.Seats.size())]; const double a = X.Yaw + 180 + (Pick(5) - 2) * 26; const FVec V{ X.Pos.X + std::cos(a / Deg) * FPerson::SeatRing, X.Pos.Y + std::sin(a / Deg) * FPerson::SeatRing, 0 }; bool bOk = W.Clear(V.X, V.Y, true) && W.Reach(V), bMate = false; for (auto& T : Taken) { const double D = Dist(T, V); if (D < 65) bOk = false; else if (D < 200) bMate = true; } if (!bOk || (!bMate && k < 12 && Pick(2))) continue;
		S.Pos = V; S.Pos.Z = W.Ground(V.X, V.Y); S.Yaw = YawTo(V, X.Pos); S.Act = bMate ? EAct::SitTalk : EAct::Sit; Taken.push_back(S.Pos); return true;
	}
	return false;
}
FStop FTown::DoorStop(int Door, bool bInside, const char* Why) const { FStop S; const FDoor& D = W.Doors[Door]; S.Pos = D.Pos; S.Pos.Z = W.Ground(S.Pos.X, S.Pos.Y); S.Yaw = std::atan2(-D.Out.Y, -D.Out.X) * Deg; S.bInside = bInside; S.Door = Door; S.Why = Why; return S; }
double FTown::Hours(const FPerson& Q, const FVec& A, const FVec& B) const { double L = 0; const auto I = W.Path(W.Nearest(A), W.Nearest(B)); for (size_t i = 1; i < I.size(); ++i) L += Dist(W.Node[I[i - 1]], W.Node[I[i]]); return (L * 1.12 + 300) / Q.Speed / HourSeconds; }
void FTown::Start(int People, unsigned Seed)
{
	Seed0 = Seed; DayNo = 0; Reseed(0, 0); P.assign(People, {}); LastHour = -1; std::vector<char> Used(W.Doors.size(), 0);
	for (int i = 0, h = 0; i < People && !W.Doors.empty(); ++h) // households of one to three, each behind its own real front door
	{
		int D = -1; for (int k = 0; k < 400 && D < 0; ++k) { const int d = Pick((int)W.Doors.size()); const FDoor& X = W.Doors[d]; const int n = W.Nearest(X.Pos); const FVec Porch{ X.Pos.X + X.Out.X * 110, X.Pos.Y + X.Out.Y * 110, 0 }; if (!Used[d] && Dist(X.Pos, W.Node[n]) < 700 && std::fabs(W.Ground(X.Pos.X, X.Pos.Y) - W.Node[n].Z) < 90 && W.Clear(X.Pos.X, X.Pos.Y, true) && W.Open(X.Pos, Porch) && W.Open(Porch, W.Node[n])) D = d; }
		if (D < 0) D = Pick((int)W.Doors.size()); Used[D] = 1; const int Size = std::min(People - i, 1 + Pick(3)); for (int k = 0; k < Size; ++k, ++i) { P[i].Home = D; P[i].House = h; }
	}
	for (int i = 0; i < People; ++i) { FPerson& Q = P[i]; Q.Trade = i % TradeNum; Q.Speed = Q.Trade == Elder ? 88 : Rnd(118, 152); Q.Side = Rnd(45, 95); }
	for (int i = 0; i < People; ++i) while (P[i].Friends.size() < 2 && People > 6) { const int f = Pick(People); if (f != i && P[f].House != P[i].House && std::find(P[i].Friends.begin(), P[i].Friends.end(), f) == P[i].Friends.end()) { P[i].Friends.push_back(f); if (P[f].Friends.size() < 4) P[f].Friends.push_back(i); } }
	NewDay(); while (PlanSome()) {}
}
void FTown::NewDay()
{
	Taken.clear(); Reseed(++DayNo, 0); const int N = (int)P.size(); if (!N || W.Doors.empty() || W.Node.empty()) return;
	Meet.assign(N, {}); StallAt = ToMeet = 0; ToPlan = 0;
}
/** two chats a day with a friend: both get the same hour and stand facing each other. k counts everybody once for the morning, then once for the afternoon */
void FTown::Agree(int k0)
{
	const int N = (int)P.size(), i = k0 % N, Round = k0 / N; Reseed(DayNo, 1000 + k0); if (!i) Busy.assign(N, 0); const FPlace Square{ W.Heart, 880, 880, 0 };
	if (Busy[i] || P[i].Friends.empty()) return; const int f = P[i].Friends[Pick((int)P[i].Friends.size())]; if (Busy[f]) return;
	for (int k = 0; k < 30; ++k)
	{
		const int where = Pick(4); FPlace At = where == 0 ? W.Market : where == 1 ? Square : FPlace{ StreetSpot(1), 60, 60, 0 }; FVec A; if (!Spot(At, A)) continue;
		const double a = Rnd(0, 6.283); FVec B{ A.X + std::cos(a) * 115, A.Y + std::sin(a) * 115, 0 }; bool bOk = W.Clear(B.X, B.Y) && W.Street(B.X, B.Y) < -45 && W.Open(A, B, false); for (auto& T : Taken) if (Dist(T, B) < 100) bOk = false; if (!bOk) { Taken.pop_back(); continue; }
		B.Z = W.Ground(B.X, B.Y); Taken.push_back(B); const double H = Round ? Rnd(15.2, 16.4) : Rnd(10, 11.2), Stay = Rnd(.5, .9); FStop S; S.Why = "meeting a friend"; S.Pos = A; S.Yaw = YawTo(A, B); S.Act = EAct::TalkA; S.With = f; Meet[i].push_back({ H, S, Stay }); S.Pos = B; S.Yaw = YawTo(B, A); S.Act = EAct::TalkB; S.With = i; Meet[f].push_back({ H, S, Stay }); Busy[i] = Busy[f] = 1; break;
	}
}
bool FTown::PlanSome()
{
	const int N = (int)P.size(); if (Meet.empty()) return false; if (ToMeet < N * 2) { Agree(ToMeet++); return true; } if (ToPlan < N) { Plan(ToPlan++); return true; } return false;
}
/** one person's day: home, work by trade, errands, the agreed meetings, evening, home */
void FTown::Plan(int i)
{
	Reseed(DayNo, i + 1); const int N = (int)P.size(); if (i >= (int)Meet.size() || W.Doors.empty() || W.Node.empty()) return; const FPlace Square{ W.Heart, 880, 880, 0 };
	FPerson& Q = P[i]; const EAct T1 = i % 2 ? EAct::TalkA : EAct::TalkB; int Mate = 0; for (int k = 0; k < i; ++k) Mate += P[k].House == Q.House;
	std::vector<FStop> D; FVec Cur; double T = 0; // T: the hour at which this person is free to leave Cur
	auto Go = [&](FStop S, double Stay) { S.Hour = T; T += Hours(Q, Cur, S.Pos) + Stay; Cur = S.Pos; D.push_back(S); };
	auto Do = [&](const FPlace& In, EAct A, double Stay, const char* Why, const FVec* Look = nullptr) { FStop S; if (!Spot(In, S.Pos)) S.Pos = StreetSpot(1); S.Act = A; S.Yaw = Look ? YawTo(S.Pos, *Look) : Rnd(0, 360); S.Why = Why; Go(S, Stay); };
	auto By = [&](const FVec& X, double R) { return FPlace{ W.Node[W.Nearest(X)], R, R, 0 }; };
	{ FStop S = DoorStop(Q.Home, true, "asleep"); S.Hour = 0; D.push_back(S); Cur = S.Pos; }
	T = (Q.Trade == Baker ? Rnd(4.6, 5.2) : Rnd(5.6, 7)) + Mate * .18;
	if (Mate == 0) { const FDoor& X = W.Doors[Q.Home]; const FVec F{ X.Pos.X + X.Out.X * 130, X.Pos.Y + X.Out.Y * 130, 0 }; FStop S; if (Spot({ F, 90, 90, 0 }, S.Pos, 90)) { S.Act = EAct::Sweep; S.Yaw = YawTo(S.Pos, X.Pos); S.Why = "sweeping the step"; Go(S, Rnd(.3, .6)); } }
	int Stall = -1; if (Q.Trade == Baker || Q.Trade == Merchant) Stall = StallAt++;
	auto Work = [&](double Stay)
	{
		switch (Q.Trade)
		{
		case Baker: if (Stall % 2 == 0) { Do(By(W.Bakery, 180), EAct::TalkB, Stay * .4, "at the bakery"); Stay *= .6; } [[fallthrough]];
		case Merchant: if (!W.Stalls.empty() && Stall < (int)W.Stalls.size()) { const FPlace& X = W.Stalls[Stall]; FStop S; if (Spot({ X.Pos, 25, 15, X.Yaw }, S.Pos)) { S.Yaw = X.Yaw; S.Act = T1; S.Why = "minding the stall"; Go(S, Stay); break; } } Do(W.Market, T1, Stay, "trading in the market"); break;
		case Weaver: Do(i % 16 < 8 ? By(W.DyeHouse, 200) : W.Mill, EAct::TalkA, Stay, "at the dye house or mill"); break;
		case Fisher: Do(W.Landing, i % 2 ? EAct::Drink : EAct::Idle, Stay, "by the water"); break;
		case Gardener: for (int k = 0; k < 2; ++k) Do({ StreetSpot(3), 120, 120, 0 }, EAct::Sweep, Stay / 2, "tending the gardens"); break;
		case Smith: Do(W.Yard, EAct::Sweep, Stay, "in the yard", &W.Well); break;
		case Elder: { FStop B; if (bSeats && Bench(B)) { B.Why = "resting in a seat wall"; Go(B, Stay); break; } } if (!W.Seats.empty()) { const FPlace& X = W.Seats[Pick((int)W.Seats.size())]; FStop S; if (Spot({ X.Pos, 70, 70, 0 }, S.Pos)) { S.Yaw = X.Yaw; S.Why = "resting in a seat wall"; Go(S, Stay); break; } } Do(W.Bell, EAct::Idle, Stay, "on the terrace"); break;
		default: Do(Pick(2) ? W.Bell : W.Outlook, EAct::Idle, Stay, "looking at the view"); break;
		}
	};
	auto Errand = [&]()
	{
		switch ((Pick(3) + Q.Trade) % 6)
		{
		case 0: if (!W.Stalls.empty()) { const FPlace& X = W.Stalls[Pick((int)W.Stalls.size())]; const double a = X.Yaw / Deg; Do({ { X.Pos.X + std::cos(a) * 330, X.Pos.Y + std::sin(a) * 330, 0 }, 70, 110, X.Yaw }, EAct::TalkA, .35, "buying at a stall", &X.Pos); break; } [[fallthrough]];
		case 1: Do(By(W.Well, 220), EAct::Idle, .3, "fetching water", &W.Well); break;
		case 2: { FStop S = DoorStop(P[Q.Friends.empty() ? i : Q.Friends[0]].Home, true, "visiting a friend indoors"); Go(S, Rnd(.6, 1.1)); break; }
		case 3: { const FDoor& X = W.Doors[P[Pick(N)].Home]; Do({ { X.Pos.X + X.Out.X * 90, X.Pos.Y + X.Out.Y * 90, 0 }, 60, 60, 0 }, EAct::Wave, .12, "delivering to a door", &X.Pos); break; }
		case 4: Do(Square, EAct::WarmHands, .4, "warming hands at the Heart", &W.Heart); break;
		default: Do({ StreetSpot(2), 100, 100, 0 }, EAct::Idle, .25, "a walk"); break;
		}
	};
	auto Keep = [&](size_t k) { if (k >= Meet[i].size()) return; const FMeet& M = Meet[i][k]; const double Go0 = M.Hour - Hours(Q, Cur, M.S.Pos); if (Go0 > T) T = Go0; Go(M.S, M.Stay + std::max(0., M.Hour - T)); };
	Work(Rnd(1.2, 1.8)); if (T < 8.6) Errand(); Keep(0);
	if (T < 11.6) Work(Rnd(.5, .9)); if (Pick(2)) { T = std::max(T, Rnd(12, 12.5)); Go(DoorStop(Q.Home, true, "lunch at home"), Rnd(.6, 1)); } else Do(W.Market, i % 2 ? EAct::Drink : EAct::TalkA, Rnd(.5, .8), "lunch in the market");
	if (T < 14) Errand(); if (T < 14.3) Work(Rnd(.4, .8)); Keep(1); if (T < 17) Errand(); if (T < 17.2) Errand();
	// evening: the Heart, the inn, a seat wall, or a stroll, then home
	T = std::max(T, Rnd(16.8, 17.8)); const int g = Pick(5);
	if (g < 2) Do(Square, g ? EAct::TalkB : EAct::WarmHands, Rnd(.9, 1.6), "evening at the Heart", &W.Heart); else if (g == 2) Do(By(W.Inn, 260), EAct::Drink, Rnd(1, 1.8), "outside the inn"); else if (FStop B; g == 3 && bSeats && Bench(B)) { B.Why = "evening in a seat wall"; Go(B, Rnd(.8, 1.4)); } else if (g == 3 && !W.Seats.empty()) { const FPlace& X = W.Seats[Pick((int)W.Seats.size())]; Do({ X.Pos, 90, 90, 0 }, EAct::Drink, Rnd(.8, 1.4), "evening in a seat wall"); } else Do({ StreetSpot(1), 100, 100, 0 }, EAct::Idle, .3, "evening stroll");
	if (T < 20 && Pick(3)) Do(Pick(2) ? W.Market : W.Bell, i % 3 ? EAct::Drink : EAct::TalkA, Rnd(.6, 1.2), "evening company");
	T = std::min(Clamp(std::max(T, Rnd(20.2, 21.6)), 20, 22), 23.4 - Hours(Q, Cur, W.Doors[Q.Home].Pos)); { FStop S = DoorStop(Q.Home, true, "home for the night"); S.Hour = T; D.push_back(S); }
	for (size_t k = 1; k < D.size(); ++k) if (D[k].Hour > T) D[k].Hour = T; // a day that ran late is cut short, never past bedtime
	Q.Day = D;
}
// ---------------------------------------------------------------- walking
void FTown::Walk(FPerson& Q, const FStop& G)
{
	Q.Way.clear(); Q.Off.clear(); Q.At = 0; Q.Stuck = 0; if (Q.Since < 4) { Q.Mark = Q.Pos; Q.Since = 0; } auto Add = [&](const FVec& V, bool bOff) { Q.Way.push_back(V); Q.Off.push_back(bOff); };
	auto Porch = [&](const FVec& X) -> const FDoor* { for (auto& D : W.Doors) if (Dist(D.Pos, X) < 25) return &D; return nullptr; };
	auto Step = [&](const FDoor* D) { FVec V{ D->Pos.X + D->Out.X * 110, D->Pos.Y + D->Out.Y * 110, 0 }; V.Z = W.Ground(V.X, V.Y); return V; };
	const FDoor* D0 = Porch(Q.Pos); const FDoor* D1 = G.Door >= 0 ? &W.Doors[G.Door] : nullptr; const FVec A = D0 ? Step(D0) : Q.Pos, B = D1 ? Step(D1) : G.Pos; if (D0) Add(A, true);
	std::vector<FVec> Raw; const auto I = W.Path(W.Nearest(A), W.Nearest(B)); for (int i : I) if (Raw.empty() || Dist(Raw.back(), W.Node[i]) > 140) Raw.push_back(W.Node[i]);
	// do not walk back to a street point that lies behind, at either end
	while (Raw.size() > 1 && Dist(A, Raw[1]) < Dist(Raw[0], Raw[1])) Raw.erase(Raw.begin()); while (Raw.size() > 1 && Dist(B, Raw[Raw.size() - 2]) < Dist(Raw.back(), Raw[Raw.size() - 2])) Raw.pop_back(); { std::vector<FVec> Turns; if (Dist(A, B) < 260 && Raw.size() < 3 && W.Around(A, B, Turns)) Raw.clear(); } // a few steps, if there is a way
	for (int k = 0; k < 2; ++k) { auto S = Raw; for (size_t i = 1; i + 1 < Raw.size(); ++i) { S[i].X = (Raw[i - 1].X + Raw[i].X * 2 + Raw[i + 1].X) * .25; S[i].Y = (Raw[i - 1].Y + Raw[i].Y * 2 + Raw[i + 1].Y) * .25; S[i].Z = (Raw[i - 1].Z + Raw[i].Z * 2 + Raw[i + 1].Z) * .25; } Raw = S; }
	for (size_t i = 0; i < Raw.size(); ++i) // everyone keeps to the same hand of the street, so people coming the other way pass by
	{
		const FVec& U = Raw[i ? i - 1 : 0]; const FVec& V = Raw[std::min(i + 1, Raw.size() - 1)]; const double L = std::max(1., Dist(U, V)), nx = -(V.Y - U.Y) / L, ny = (V.X - U.X) / L; FVec X = Raw[i];
		bool bOk = false; for (double s : { 1., .6, .25, 0., -.4, -.8, 1.5, -1.3, 2.2, -2. }) { X.X = Raw[i].X + nx * Q.Side * s; X.Y = Raw[i].Y + ny * Q.Side * s; if (W.Clear(X.X, X.Y) && W.Street(X.X, X.Y) < -40) { bOk = true; break; } }
		if (bOk) Add(X, false); else if (W.Street(Raw[i].X, Raw[i].Y) > -40) Add(Raw[i], false); // a point with something standing on it is skipped, a very narrow one is kept
	}
	if (D1) Add(B, true); Add(G.Pos, D1 != nullptr);
	// walk round whatever stands on a leg of the way
	std::vector<FVec> Way{ Q.Pos }; std::vector<bool> Off{ false };
	for (size_t i = 0; i < Q.Way.size(); ++i) 
	{
		std::vector<FVec> Turns; if (!W.Around(Way.back(), Q.Way[i], Turns) && i + 1 < Q.Way.size()) continue; // no way to this point: leave it out and aim for the next
		Turns.push_back(Q.Way[i]); for (auto& X : Turns) { Off.push_back(!W.Open(Way.back(), X, false) || !W.Clear(X.X, X.Y)); Way.push_back(X); } // each leg knows whether it may leave the street
	}
	Way.erase(Way.begin()); Off.erase(Off.begin()); Q.Way = Way; Q.Off = Off;
}
void FTown::Step(double Dt, double Hour, const FVec* Player)
{
	const bool bLeap = LastHour >= 0 && std::fabs(Hour - LastHour) > .25 && std::fabs(Hour - LastHour) < 23.75; // the clock was moved: everybody is simply where they should be by now
	if (LastHour >= 0 && Hour < LastHour - (bLeap ? 0 : 12)) { NewDay(); while (bLeap && PlanSome()) {} } LastHour = Hour; const int N = (int)P.size(); PlanSome();
	int Routes = 1; // at most one new route a frame; the next person sets off a frame later
	for (int i = 0; i < N; ++i)
	{
		FPerson& Q = P[i]; if (Q.Day.empty()) continue; Q.Hello = std::max(0., Q.Hello - Dt); if (Q.bHold) { Q.bPlace |= bLeap; Q.Spin = 0; Coast(Q, Dt); Settle(Q, Dt); continue; } // she is talking to them: the game turns them to her
		int S = (int)Q.Day.size() - 1; for (int k = 0; k < (int)Q.Day.size(); ++k) if (Hour >= Q.Day[k].Hour) S = k;
		if ((bLeap || Q.bPlace) && Q.Stop != S) { Q.Stop = -1; Q.Chat = Q.Pace = Q.Seat = 0; } Q.bPlace = false; if (S != Q.Stop && Q.Stop >= 0 && Routes-- <= 0) S = std::min(Q.Stop, (int)Q.Day.size() - 1);
		const FStop& G = Q.Day[S]; if (S != Q.Stop) { const bool bFirst = Q.Stop < 0; Q.Stop = S; if (bFirst) { Q.Pos = G.Pos; Q.Yaw = G.Yaw; Q.Way.clear(); Q.Off.clear(); Q.At = 0; } else if (Dist(Q.Pos, G.Pos) > 5) Walk(Q, G); else if (Q.Walking()) Q.At = (int)Q.Way.size(); }
		if (Q.Chat > 0) // a word in passing
		{
			Q.Chat -= Dt; Coast(Q, Dt); Settle(Q, Dt); Q.bHidden = false; TurnEased(Q.Yaw, Q.Spin, YawTo(Q.Pos, P[Q.ChatWith].Pos), 210, Dt); Q.Act = Q.Pace > 30 ? EAct::Walk : i < Q.ChatWith ? EAct::Wave : EAct::TalkB; continue;
		}
		if (Q.Walking()) { Q.bHidden = false; if (Q.Seat > 0) { Q.Seat = std::max(0., Q.Seat - Dt / .9); Q.Act = EAct::Idle; Q.Mark = Q.Pos; Q.Since = 0; continue; } Move(i, Dt, Player); continue; } // up first, then off
		Q.bHidden = G.bInside; if (Q.bHidden) Q.Pace = 0; Coast(Q, Dt); Settle(Q, Dt); Q.Act = G.Act; double Face = G.Yaw;
		if (G.With >= 0) { const FPerson& O = P[G.With]; const bool bThere = !O.bHidden && !O.Walking() && Dist(O.Pos, Q.Pos) < 200; if (bThere) Face = YawTo(Q.Pos, O.Pos); else Q.Act = EAct::Idle; } // wait for the friend before talking
		if (!G.bInside) TurnEased(Q.Yaw, Q.Spin, Face, 150, Dt);
		if (G.Act == EAct::Sit || G.Act == EAct::SitTalk) { if (Q.Pace <= 0 && std::fabs(Delta(Q.Yaw, Face)) < 6) Q.Seat = std::min(1., Q.Seat + Dt / .9); if (Q.Seat <= 0) Q.Act = EAct::Idle; } else Q.Seat = 0;
	}
}
/** the last steps of somebody who has decided to stop */
void FTown::Coast(FPerson& Q, double Dt) const
{
	if (Q.Pace <= 0) return; Q.Pace = std::max(0., Q.Pace - Brake * 1.4 * Dt); const double X = Q.Pos.X + std::cos(Q.Go / Deg) * Q.Pace * Dt, Y = Q.Pos.Y + std::sin(Q.Go / Deg) * Q.Pace * Dt; if (W.Clear(X, Y, true)) { Q.Pos.X = X; Q.Pos.Y = Y; } else Q.Pace = 0;
}
/** feet on the ground, wherever they are on a sloping street */
void FTown::Settle(FPerson& Q, double Dt) const { Q.Pos.Z += (W.Ground(Q.Pos.X, Q.Pos.Y) - Q.Pos.Z) * std::min(1., Dt * 16); }
void FTown::Move(int i, double Dt, const FVec* Player)
{
	FPerson& Q = P[i]; int Last = (int)Q.Way.size() - 1;
	while (Q.At < Last)
	{
		const FVec T0 = Q.Way[Q.At], F = Q.At ? Q.Way[Q.At - 1] : Q.Pos, N0 = Q.Way[Q.At + 1]; const double D0 = Dist(Q.Pos, T0); const bool bPast = Q.At && (T0.X - Q.Pos.X) * (T0.X - F.X) + (T0.Y - Q.Pos.Y) * (T0.Y - F.Y) <= 0;
		if (D0 < 8) { ++Q.At; continue; } if (D0 >= 45 && !bPast) break;
		if (W.Open(Q.Pos, N0, true)) { ++Q.At; continue; } if (!bPast) break; // round a corner only when the next stretch is free
		std::vector<FVec> Turns; W.Around(Q.Pos, N0, Turns); ++Q.At; Q.Way.insert(Q.Way.begin() + Q.At, Turns.begin(), Turns.end()); Q.Off.insert(Q.Off.begin() + Q.At, Turns.size(), true); Last += (int)Turns.size(); break; // pushed aside while passing somebody: find the way back
	}
	const FVec T = Q.Way[Q.At]; const bool bOff = Q.Off[Q.At] || (Q.At > 0 && Q.Off[Q.At - 1]) || !W.Clear(Q.Pos.X, Q.Pos.Y); const double L = Dist(Q.Pos, T); if (Q.At == Last && (L < 4 || (L < 12 && Q.Since > 1))) { Q.At = Last + 1; return; }
	if (Dist(Q.Pos, Q.Mark) > 50) { Q.Mark = Q.Pos; Q.Since = 0; } else Q.Since += Dt;
	if (Q.Since > 4 && Q.Since - Dt <= 4) // no progress: think again from here, and go round whoever is standing in the way
	{
		if (Q.Again > 0) Q.Push = 6; Q.Again = 15; for (auto& O : P) if (&O != &Q && !O.bHidden && O.Pace < 20) { const double D = Dist(O.Pos, Q.Pos); if (D > 50 && D < 500) W.Standing.push_back(O.Pos); } Walk(Q, Q.Day[Q.Stop]); W.Standing.clear(); return;
	}
	if (Q.Since > 9) Q.Since = 0;
	const double dx = (T.X - Q.Pos.X) / std::max(L, 1e-6), dy = (T.Y - Q.Pos.Y) / std::max(L, 1e-6); double Steer = 0, V = Q.Speed;
	auto Avoid = [&](const FVec& O, double OYaw, double OPace, bool bPlayer)
	{
		const double rx = O.X - Q.Pos.X, ry = O.Y - Q.Pos.Y, D = std::hypot(rx, ry); if (D > 260) return; const double Ahead = rx * dx + ry * dy, Lat = dx * ry - dy * rx; if (Ahead < -10 || std::fabs(Lat) > 75 || Ahead > L + 60) return;
		const double Along = OPace * std::cos((OYaw - std::atan2(dy, dx) * Deg) / Deg); if (!bPlayer && Along > 40) { if (Ahead < 130) V = std::min(V, std::max(25., Along * (Ahead < 85 ? .6 : 1.))); return; } // same way: do not tread on heels
		const double Away = std::fabs(Lat) < 12 ? 1 : Lat > 0 ? -1 : 1; Steer += Away * std::atan2(78 - std::fabs(Lat), std::max(35., Ahead - 20)) * Deg; if (Ahead < 70) V = std::min(V, Q.Speed * .6);
	};
	for (int j = 0; j < (int)P.size(); ++j)
	{
		FPerson& O = P[j]; if (j == i || O.bHidden) continue; const double D = Dist(Q.Pos, O.Pos); if (D > 260) continue;
		if (j > i && D > 110 && D < 220 && Q.Hello <= 0 && O.Hello <= 0 && O.Walking() && O.Chat <= 0 && !O.bHold && !bOff && std::fabs(Delta(Q.Yaw, O.Yaw)) > 110 && std::find(Q.Friends.begin(), Q.Friends.end(), j) != Q.Friends.end()) { Q.Chat = O.Chat = 3.2; Q.ChatWith = j; O.ChatWith = i; Q.Hello = O.Hello = 150; return; }
		Avoid(O.Pos, O.Yaw, O.Pace, false);
	}
	if (Player) Avoid(*Player, 0, 0, true);
	Q.Lean += (Clamp(Steer, -75, 75) - Q.Lean) * std::min(1., Dt * 9); Steer = Q.Lean; const double Base = std::atan2(dy, dx) * Deg; double Go = Base; bool bWay = false; if (Q.Since > 6) Q.Push = 5; Q.Push = std::max(0., Q.Push - Dt); Q.Again = std::max(0., Q.Again - Dt); const bool bPush = Q.Stuck > 2.5 || Q.Push > 0, bFree = W.Clear(Q.Pos.X, Q.Pos.Y, bOff); // after waiting politely, squeeze past people, never through things
	for (double a : { bPush ? 0. : Steer, Steer * .5, -Steer, 0., 30., -30., 60., -60., 85., -85. })
	{
		const double y = (Base + a) / Deg, Look = a == 0 ? std::min(18., L) : 18, X = Q.Pos.X + std::cos(y) * Look, Y = Q.Pos.Y + std::sin(y) * Look; const double Near = std::max(2., Q.Pace * Dt); if (bFree && (!W.Clear(X, Y, bOff) || !W.Clear(Q.Pos.X + std::cos(y) * Near, Q.Pos.Y + std::sin(y) * Near, bOff))) continue;
		if (a != 0 && !bPush) { bool bHit = false; for (int j = 0; j < (int)P.size() && !bHit; ++j) if (j != i && !P[j].bHidden) { const double Was = Dist(Q.Pos, P[j].Pos); bHit = Was < 90 && std::hypot(P[j].Pos.X - X, P[j].Pos.Y - Y) < std::min(48., Was); } if (bHit) continue; }
		Go = Base + a; bWay = true; break;
	}
	if (V < Q.Speed * .3 || !bWay) Q.Stuck += Dt; else Q.Stuck = std::max(0., Q.Stuck - Dt * .5); if (Q.Stuck > 2.5) V = Q.Speed * .7; if (!bWay) V = 0;
	// what is left to walk, so the last metre is an easing down and not a dead stop
	double Left = L; for (int k = Q.At; k < Last && Left < 150; ++k) Left += Dist(Q.Way[k], Q.Way[k + 1]); V = std::min(V, std::sqrt(2 * Brake * Left) * .9 + 6);
	const double Bend = std::fabs(Delta(Q.Yaw, Go)); TurnEased(Q.Yaw, Q.Spin, Go, 230, Dt); V *= Bend > 100 ? 0 : Bend > 25 ? std::max(.15, std::cos((Bend - 25) / Deg)) : 1; // turn first, then go
	Q.Pace = V > Q.Pace ? std::min(V, Q.Pace + Accel * Dt) : std::max(V, Q.Pace - (bWay ? Brake : Halt) * Dt); Q.Go = Go;
	const double S = Go == Base ? std::min(Q.Pace * Dt, L) : Q.Pace * Dt, X = Q.Pos.X + std::cos(Go / Deg) * S, Y = Q.Pos.Y + std::sin(Go / Deg) * S; if (!bFree || W.Clear(X, Y, bOff)) { Q.Pos.X = X; Q.Pos.Y = Y; }
	Settle(Q, Dt); Q.Act = Q.Pace > (Q.Act == EAct::Walk ? 8 : 20) ? EAct::Walk : EAct::Idle;
}
}
