#pragma once
// Reads the town lives.py wrote out, into the same structures the game fills. Shared by lives_test.cpp and beasts_test.cpp.
#include "../../Source/Octavia/OctLives.h"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <map>
#include <string>
using namespace OctLives;
struct Quad { double X[4], Y[4]; };
struct FTownFile
{
	FTown T; std::vector<double> Half; std::vector<Quad> House; std::map<std::string, FPlace> Room, Mark; int NY = 0, NX = 0; std::vector<float> G[3]; std::function<double(int, double, double)> Smp; // 0 ground, 1 street, 2 canal
	FTownFile(const char* Town, const char* Fields)
	{
		std::ifstream f(Town); std::string w; int n; FWorld& W = T.W; W.Heart = { 11800, -9800, 0 };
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
		std::ifstream b(Fields, std::ios::binary); b.read((char*)&NY, 4); b.read((char*)&NX, 4); for (auto& g : G) { g.resize((size_t)NY * NX); b.read((char*)g.data(), (std::streamsize)g.size() * 4); }
		Smp = [this](int k, double X, double Y) { const double x = std::clamp((X * .01 + 8) * 2, 0., NX - 1.001), y = std::clamp((-Y * .01 + 8) * 2, 0., NY - 1.001); const int i = (int)y, j = (int)x; const double fy = y - i, fx = x - j; const auto& g = G[k]; return 100 * ((g[i * NX + j] * (1 - fx) + g[i * NX + j + 1] * fx) * (1 - fy) + (g[(i + 1) * NX + j] * (1 - fx) + g[(i + 1) * NX + j + 1] * fx) * fy); };
		W.Ground = [this](double X, double Y) { return Smp(0, X, Y); }; W.Street = [this](double X, double Y) { return Smp(1, X, Y); }; W.Canal = [this](double X, double Y) { return Smp(2, X, Y); };
		W.Market = Room["market"]; W.Bell = Room["bell"]; W.Yard = Room["yard"]; W.Landing = Room["landing"]; W.Mill = Room["millyard"]; W.Outlook = Room["outlook"]; W.Inn = Mark["Inn"].Pos; W.Bakery = Mark["Bakery"].Pos; W.DyeHouse = Mark["Dye_House"].Pos; W.WaterMill = Mark["Watermill"].Pos; W.Well = { W.Yard.Pos.X + 260, W.Yard.Pos.Y - 120, 0 };
	}
};
