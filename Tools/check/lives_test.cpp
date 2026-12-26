// Runs the townsfolk code of the game over simulated days and judges it from outside. Started by lives.py.
#include "../../Source/Octavia/OctLives.h"
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <map>
#include <set>
#include <string>
using namespace OctLives;
struct Quad { double X[4], Y[4]; }; static double Dst(const FVec& A, const FVec& B) { return std::hypot(A.X - B.X, A.Y - B.Y); }
static bool In(const Quad& Q, double X, double Y, double M) { double A = 0; for (int i = 0; i < 4; ++i) { const int k = (i + 1) % 4; A += Q.X[i] * Q.Y[k] - Q.X[k] * Q.Y[i]; } for (int i = 0; i < 4; ++i) { const int k = (i + 1) % 4; const double ex = Q.X[k] - Q.X[i], ey = Q.Y[k] - Q.Y[i], d = (ex * (Y - Q.Y[i]) - ey * (X - Q.X[i])) / std::hypot(ex, ey) * (A > 0 ? 1 : -1); if (d < M) return false; } return true; }
int main(int, char** v)
{
	std::ifstream f(v[1]); std::string w; int n; FTown T; FWorld& W = T.W; std::vector<double> Half; std::vector<Quad> House; std::map<std::string, FPlace> Room, Mark; W.Heart = { 11800, -9800, 0 };
	f >> w >> n; W.Node.resize(n); W.Edge.resize(n); W.Rank.resize(n); Half.resize(n); for (int i = 0; i < n; ++i) f >> W.Node[i].X >> W.Node[i].Y >> W.Node[i].Z >> W.Rank[i] >> Half[i];
	f >> w >> n; for (int i = 0, a, b; i < n; ++i) { f >> a >> b; W.Edge[a].push_back(b); W.Edge[b].push_back(a); }
	f >> w >> n; W.Doors.resize(n); for (auto& d : W.Doors) f >> d.Pos.X >> d.Pos.Y >> d.Out.X >> d.Out.Y;
	f >> w >> n; W.Solids.resize(n); for (auto& s : W.Solids) f >> s.X >> s.Y >> s.Yaw >> s.HalfX >> s.HalfY;
	std::vector<FPlace> St; f >> w >> n; St.resize(n); for (auto& s : St) f >> s.Pos.X >> s.Pos.Y >> s.Yaw;
	f >> w >> n; W.Seats.resize(n); for (auto& s : W.Seats) f >> s.Pos.X >> s.Pos.Y >> s.Yaw;
	f >> w >> n; for (int i = 0; i < n; ++i) { std::string k; FPlace p; f >> k >> p.Pos.X >> p.Pos.Y >> p.HalfX >> p.HalfY >> p.Yaw; Room[k] = p; }
	f >> w >> n; for (int i = 0; i < n; ++i) { std::string k; FPlace p; f >> k >> p.Pos.X >> p.Pos.Y >> p.HalfX >> p.HalfY >> p.Yaw; Mark[k] = p; }
	f >> w >> n; House.resize(n); for (auto& q : House) for (int i = 0; i < 4; ++i) f >> q.X[i] >> q.Y[i];
	for (auto& s : St) { const double a = s.Yaw / 57.29578; W.Stalls.push_back({ { s.Pos.X + std::sin(a) * 75, s.Pos.Y - std::cos(a) * 75, 0 }, 0, 0, s.Yaw + 90 }); } // behind the counter, facing the customers
	std::ifstream b(v[2], std::ios::binary); int NY, NX; b.read((char*)&NY, 4); b.read((char*)&NX, 4); std::vector<float> G[3]; for (auto& g : G) { g.resize((size_t)NY * NX); b.read((char*)g.data(), (std::streamsize)g.size() * 4); }
	auto Smp = [&](int k, double X, double Y) { const double x = std::clamp((X * .01 + 8) * 2, 0., NX - 1.001), y = std::clamp((-Y * .01 + 8) * 2, 0., NY - 1.001); const int i = (int)y, j = (int)x; const double fy = y - i, fx = x - j; const auto& g = G[k]; return 100 * ((g[i * NX + j] * (1 - fx) + g[i * NX + j + 1] * fx) * (1 - fy) + (g[(i + 1) * NX + j] * (1 - fx) + g[(i + 1) * NX + j + 1] * fx) * fy); };
	W.Ground = [&](double X, double Y) { return Smp(0, X, Y); }; W.Street = [&](double X, double Y) { return Smp(1, X, Y); };
	W.Market = Room["market"]; W.Bell = Room["bell"]; W.Yard = Room["yard"]; W.Landing = Room["landing"]; W.Mill = Room["millyard"]; W.Outlook = Room["outlook"]; W.Inn = Mark["Inn"].Pos; W.Bakery = Mark["Bakery"].Pos; W.DyeHouse = Mark["Dye_House"].Pos; W.WaterMill = Mark["Watermill"].Pos; W.Well = { W.Yard.Pos.X + 260, W.Yard.Pos.Y - 120, 0 };
	const std::vector<FVec> AllNode = W.Node; W.Prepare(); const int Days = std::atoi(v[3]), People = std::atoi(v[4]); T.Start(People, (unsigned)std::atoi(v[5]));
	std::vector<Quad> Block = House; for (auto& k : Mark) if (k.first != "Market_Hall" && k.first != "Gatehouse") { const FPlace& p = k.second; const double a = p.Yaw / 57.29578, c = std::cos(a), s = std::sin(a); Quad q; const double sx[] = { -1, 1, 1, -1 }, sy[] = { -1, -1, 1, 1 }; for (int i = 0; i < 4; ++i) { q.X[i] = p.Pos.X + sx[i] * p.HalfX * c - sy[i] * p.HalfY * s; q.Y[i] = p.Pos.Y + sx[i] * p.HalfX * s + sy[i] * p.HalfY * c; } Block.push_back(q); }
	struct FRec { double Turned = 0, WasYaw = 0, Walk = 0, Still = 0, Slow = 0; FVec T0, S0; double Clock = 0; std::set<std::string> Done; }; std::vector<FRec> R(People); std::map<std::string, int> Why; std::ofstream Trail(v[6], std::ios::binary);
	double Hour = 18.2; const double Dt = 1 / 20.; long InHouse = 0, InWater = 0, InProp = 0, Stuck = 0, Circle = 0, Shown = 0, Touch = 0, Walked = 0, Late = 0, StillOut = 0, Jump = 0; double MsSum = 0, MsMax = 0, Met = 0, Faced = 0, Longest = 0; std::map<std::string, int> Said; long Chats = 0;
	auto Tell = [&](const char* k, int i) { if (Said[k]++ < 6) std::printf("  %s: person %d (trade %d) hour %.2f at %.0f %.0f, %s\n", k, i, T.P[i].Trade, Hour, T.P[i].Pos.X, T.P[i].Pos.Y, T.P[i].Day[(size_t)std::max(0, T.P[i].Stop)].Why); };
	const long Steps = (long)(Days * 24 * 75 / Dt); std::vector<FVec> Was(People); std::vector<int> WasStop(People, -1); std::vector<double> WasChat(People, 0); FVec Hero = W.Node[W.Nearest({ 11800, -7000, 0 })]; 
	for (long s = 0; s < Steps; ++s)
	{
		Hour = std::fmod(Hour + Dt / 75, 24.); if (s % 2400 == 0) { const FPerson& X = T.P[(size_t)(s / 2400) % T.P.size()]; Hero = X.Walking() ? X.Way[X.Way.size() / 2] : W.Node[W.Nearest(X.Pos)]; } // she stands in somebody's way for two minutes at a time
		const auto C0 = std::chrono::steady_clock::now(); T.Step(Dt, Hour, &Hero); const double Ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - C0).count(); MsSum += Ms; MsMax = std::max(MsMax, Ms);
		for (int i = 0; i < People; ++i)
		{
			const FPerson& Q = T.P[i]; FRec& r = R[i]; if (s && WasStop[i] >= 0 && Dst(Q.Pos, Was[i]) > 260 * Dt) { ++Jump; Tell("jumped", i); }
			r.Turned += Q.Yaw - r.WasYaw; r.WasYaw = Q.Yaw; if (Q.Chat > 0 && WasChat[i] <= 0) ++Chats; WasChat[i] = Q.Chat; Was[i] = Q.Pos;
			if (Q.Stop != WasStop[i]) { if (WasStop[i] >= 0 && Q.Stop != 0 && r.Clock > 0 && Q.Walking() && !r.Done.count(std::to_string(WasStop[i]))) ++Late; if (Q.Stop == 0) r.Done.clear(); WasStop[i] = Q.Stop; Why[Q.Day[(size_t)Q.Stop].Why]++; r.Clock = 0; r.S0 = Q.Pos; r.Still = 0; }
			if (Q.Walking() && Q.Chat <= 0) { r.Clock += Dt; r.Still += Dt; if (Dst(Q.Pos, r.S0) > 100) { r.S0 = Q.Pos; r.Still = 0; } Longest = std::max(Longest, r.Still); if (r.Still > 20) { ++Stuck; Tell("stuck", i); r.Still = -1e9; } } else { r.S0 = Q.Pos; r.Still = 0; if (!Q.Walking()) r.Done.insert(std::to_string(Q.Stop)); }
			if (!Q.Walking() && !Q.bHidden) { const FStop& G = Q.Day[(size_t)Q.Stop]; if (G.With >= 0) { const FPerson& O = T.P[G.With]; if (!O.Walking() && !O.bHidden && Dst(O.Pos, Q.Pos) < 200) { Met += Dt; const double d = std::fabs(std::remainder(Q.Yaw - std::atan2(O.Pos.Y - Q.Pos.Y, O.Pos.X - Q.Pos.X) * 57.29578, 360)); if (d < 15) Faced += Dt; } } }
			if ((Hour > 1 && Hour < 4) && !Q.bHidden && s % 1500 == 0) { ++StillOut; Tell("out at night", i); }
		}
		if (s % 1200 == 0) for (auto& r : R) { const size_t i = (size_t)(&r - R.data()); const FPerson& Q = T.P[i]; if (std::fabs(r.Turned) > 720 && Dst(r.T0, Q.Pos) < 300 && Q.Walking()) { ++Circle; Tell("circling", (int)i); } r.Turned = 0; r.T0 = Q.Pos; }
		if (s % 5 == 0) for (int i = 0; i < People; ++i)
		{
			const FPerson& Q = T.P[i]; if (Q.bHidden) continue; ++Shown; Walked += Q.Walking(); const float t[2] = { (float)Q.Pos.X, (float)Q.Pos.Y }; Trail.write((const char*)t, 8);
			for (auto& q : Block) if (In(q, Q.Pos.X, Q.Pos.Y, 5)) { ++InHouse; Tell("inside a building", i); break; }
			if (Smp(2, Q.Pos.X, Q.Pos.Y) < 0) { bool bDeck = false; for (size_t k = 0; k < AllNode.size() && !bDeck; ++k) bDeck = Dst(AllNode[k], Q.Pos) < Half[k] + 25; if (!bDeck) { ++InWater; Tell("in the canal", i); } }
			for (auto& p : W.Solids) { const double a = p.Yaw / 57.29578, c = std::cos(a), n0 = std::sin(a), dx = Q.Pos.X - p.X, dy = Q.Pos.Y - p.Y; if (std::fabs(dx * c + dy * n0) < p.HalfX - 2 && std::fabs(-dx * n0 + dy * c) < p.HalfY - 2) { ++InProp; Tell("inside a prop", i); break; } }
			for (int j = i + 1; j < People; ++j) if (!T.P[j].bHidden && Dst(T.P[j].Pos, Q.Pos) < 35) ++Touch;
		}
	}
	std::set<int> Homes; for (auto& q : T.P) Homes.insert(q.Home); size_t St0 = 99, St1 = 0; for (auto& q : T.P) { St0 = std::min(St0, q.Day.size()); St1 = std::max(St1, q.Day.size()); }
	const double Bump = 100. * Touch / std::max(1L, Shown), Prop = 100. * InProp / std::max(1L, Shown);
	std::printf("%d people, %zu homes, %d days, %zu to %zu stops a day, %.0f%% of time outdoors spent walking\n", People, Homes.size(), Days, St0, St1, 100. * Walked / std::max(1L, Shown));
	std::printf("stuck %ld (longest wait %.0f s), circling %ld, jumps %ld, inside a building %ld, in the canal %ld, out at night %ld\n", Stuck, Longest, Circle, Jump, InHouse, InWater, StillOut);
	std::printf("overlapping another person %.2f%% of samples, inside a prop %.2f%%, stops never reached in time %ld\n", Bump, Prop, Late); std::printf("friends together %.0f min, facing each other %.0f%% of it, %ld greetings in passing\n", Met / 60, 100 * Faced / std::max(1., Met), Chats / 2);
	std::printf("cost per frame %.3f ms, worst frame %.0f ms\n", MsSum / Steps, MsMax); std::printf("stops:"); for (auto& k : Why) std::printf(" %s %d;", k.first.c_str(), k.second); std::printf("\n");
	return Stuck || Circle || Jump || InHouse || InWater || StillOut || Bump > .5 || Prop > .2 || Faced < .9 * Met || Met <= 0;
}
