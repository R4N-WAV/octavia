// Runs the game's animals (Source/Octavia/OctBeasts.cpp) among the game's townsfolk for some days and judges them from outside. Started by lives.py.
#include "town_file.h"
#include "../../Source/Octavia/OctBeasts.h"
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <set>
static double Dst(const FVec& A, const FVec& B) { return std::hypot(A.X - B.X, A.Y - B.Y); }
int main(int argc, char** v)
{
	if (argc < 5) return 2; FTownFile F(v[1], v[2]); FTown& T = F.T; T.W.Prepare(); T.Start(46, 46); const int Days = std::atoi(v[3]); std::srand((unsigned)std::atoi(v[4])); auto Rn = [](double A, double B) { return A + (B - A) * (std::rand() / (RAND_MAX + 1.)); };
	std::vector<FVec> Deer, Rab; for (int i = 0; i < 4000 && Deer.size() + Rab.size() < 7; ++i) { FVec P{ Rn(500, 21000), -Rn(500, 17500), 0 }; if (Deer.size() && Deer.size() < 3) P = { Deer[0].X + Rn(-450, 450), Deer[0].Y + Rn(-450, 450), 0 }; const double S = T.W.Street(P.X, P.Y); if (S > 500 && S < 1600 && T.W.Canal(P.X, P.Y) > 500 && T.W.Clear(P.X, P.Y, true, 60)) (Deer.size() < 3 ? Deer : Rab).push_back(P); }
	FBeasts Z; Z.Start(T, 6, 5, Deer, Rab, (unsigned)std::atoi(v[4])); const int N = (int)Z.B.size(); const char* KN[] = { "cat", "dog", "deer", "rabbit" }; const char* DN[] = { "stand", "sit", "graze", "walk", "run", "petted" };
	double Share[4][6] = {}, Tot[4] = {}, Hour = 18.2, Ms = 0, MsMax = 0, Herd = 0, HerdN = 0; long Bad[4] = {}, Jump = 0, Twitch = 0, Switch[4] = {}, Fled = 0, Caught = 0, Spin = 0; double Heel = 0, Out = 0, NightHome = 0, Night = 0, CatWalk = 0, Lost = 0; std::vector<FVec> Was(N); std::vector<EDo> Did(N); std::vector<double> Since(N, 9), Yaw(N); std::vector<char> Hid(N, 1); std::vector<std::set<int>> Seen(N); std::vector<double> Close(N, 1e9);
	auto Tell = [&, Said = 0](const char* k, int i) mutable { if (Said++ < 12) std::printf("  %s: %s %d hour %.2f at %.0f %.0f %s\n", k, KN[(int)Z.B[i].Kind], i, Hour, Z.B[i].Pos.X, Z.B[i].Pos.Y, DN[(int)Z.B[i].Do]); };
	std::map<std::string, int> Which; FVec Me{ 11800, -7000, 0 }; const long Steps = (long)Days * 24 * 75 * 30; double Dt = 1 / 30.; int Prey = 0; double PreyD = 1e9;
	for (long s = 0; s < Steps; ++s)
	{
		Dt = std::rand() % 500 == 0 ? .1 : 1. / (25 + std::rand() % 50); Hour = std::fmod(Hour + Dt / 75, 24.); if (s % 1800 == 0) { if (PreyD < 1e8) { ++Fled; Caught += PreyD < 90; } Prey = std::rand() % N; PreyD = 1e9; if (Z.B[Prey].bHidden) Prey = N - 1; Me = { Z.B[Prey].Pos.X + 1500, Z.B[Prey].Pos.Y, 0 }; } // she walks up to one animal after another
		{ const FVec& G = Z.B[Prey].Pos; const double D = Dst(Me, G); if (D > 130) { Me.X += (G.X - Me.X) / D * 210 * Dt; Me.Y += (G.Y - Me.Y) / D * 210 * Dt; } else if (s % 1800 == 1500 && (int)Z.B[Prey].Kind < 2) Z.Pet(Prey, Me); if ((int)Z.B[Prey].Kind > 1) PreyD = std::min(PreyD, D); }
		T.Step(Dt, Hour, &Me); const auto C0 = std::chrono::steady_clock::now(); Z.Step(T, Dt, Hour, &Me); const double m = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - C0).count(); Ms += m; MsMax = std::max(MsMax, m);
		for (int i = 0; i < N; ++i)
		{
			const FBeast& Q = Z.B[i]; const int k = (int)Q.Kind; Since[i] += Dt; if (Q.bHidden) { Hid[i] = 1; continue; }
			if (!Hid[i]) { if (Dst(Q.Pos, Was[i]) > 480 * Dt + 1) { ++Jump; Tell("jumped", i); } if (std::fabs(YawGap(Yaw[i], Q.Yaw)) > 340 * Dt + 1) ++Spin; if (Did[i] != Q.Do) { ++Switch[k]; if (Since[i] < .25) { ++Twitch; ++Which[std::string(KN[k]) + " " + DN[(int)Did[i]] + " to " + DN[(int)Q.Do]]; } Since[i] = 0; } }
			Hid[i] = 0; Was[i] = Q.Pos; Yaw[i] = Q.Yaw; Did[i] = Q.Do; Share[k][(int)Q.Do] += Dt; Tot[k] += Dt;
			if (s % 6 == 0) { bool b = F.Smp(2, Q.Pos.X, Q.Pos.Y) < 0; if (b) for (size_t n = 0; n < T.W.Node.size() && b; ++n) b = Dst(T.W.Node[n], Q.Pos) > F.Half[n] + 25; for (auto& S : T.W.Solids) { const double a = S.Yaw / 57.29578, c = std::cos(a), z = std::sin(a), x = Q.Pos.X - S.X, y = Q.Pos.Y - S.Y; if (std::fabs(x * c + y * z) < S.HalfX - 2 && std::fabs(y * c - x * z) < S.HalfY - 2) { b = true; break; } } if (b) { ++Bad[k]; Tell("in a wall or in the water", i); } }
			if (Q.Kind == EBeast::Dog && !T.P[Q.Owner].bHidden) { Out += Dt; const double D = Dst(Q.Pos, T.P[Q.Owner].Pos); Heel += D < 300 ? Dt : 0; Lost = std::max(Lost, D); }
			if (Q.Kind == EBeast::Cat) { if (Hour > 1 && Hour < 4.5) { Night += Dt; NightHome += Dst(Q.Pos, Q.Home) < 200 ? Dt : 0; } for (size_t h = 0; h < Q.Haunt.size(); ++h) if (Dst(Q.Haunt[h], Q.Pos) < 40) Seen[i].insert((int)h); }
			if (Q.Kind == EBeast::Deer && Q.Lead != i) { Herd += Dst(Q.Pos, Z.B[Q.Lead].Pos) * Dt; HerdN += Dt; }
		}
	}
	for (int k = 0; k < 4; ++k) { std::printf("%-7s", KN[k]); for (int d = 0; d < 6; ++d) if (Share[k][d] > 0) std::printf(" %s %.0f%%", DN[d], 100 * Share[k][d] / Tot[k]); int n = 0; for (auto& Q : Z.B) n += (int)Q.Kind == k; std::printf(" | %.1f changes a minute each, in walls or water %ld\n", Switch[k] / std::max(1., Tot[k] / 60), Bad[k]); }
	double S0 = 0; int Sc = 0; for (int i = 0; i < N; ++i) if (Z.B[i].Kind == EBeast::Cat) { S0 += (double)Seen[i].size() / (double)Z.B[i].Haunt.size(); ++Sc; } (void)CatWalk;
	std::printf("dogs within 3 m of their person %.0f%% of the time out, farthest %.0f m | cats visited %.0f%% of their places, at home at night %.0f%% | herd spread %.1f m\n", 100 * Heel / std::max(1., Out), Lost / 100, 100 * S0 / std::max(1, Sc), 100 * NightHome / std::max(1., Night), Herd / std::max(1., HerdN) / 100);
	std::printf("deer and rabbits walked up to %ld times, reached %ld times | jumps %ld, twitches %ld, turning too fast %ld | cost %.4f ms a frame, worst %.2f\n", Fled, Caught, Jump, Twitch, Spin, Ms / Steps, MsMax);
	for (auto& w : Which) std::printf("  flicker: %s %d\n", w.first.c_str(), w.second);
	return Bad[0] + Bad[1] + Bad[2] + Bad[3] > 0 || Jump || Heel < .9 * Out || Caught > Fled / 10 || Spin || Twitch > Days * N * 1.5;
}
