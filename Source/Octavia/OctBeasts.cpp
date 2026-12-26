#include "OctBeasts.h"
#include <algorithm>
#include <cmath>
namespace OctLives
{
static FVec Off(const FVec& A, double Yaw, double D) { return { A.X + std::cos(Yaw / Deg) * D, A.Y + std::sin(Yaw / Deg) * D, A.Z }; }
double FBeasts::Rnd(double A, double C) { Rand = Rand * 1664525u + 1013904223u; return A + (C - A) * ((Rand >> 8) / 16777216.); }
int FBeasts::Pick(int N) { return N > 0 ? std::min(N - 1, (int)Rnd(0, N)) : 0; }
/** open grass all the way: away from the street, the water and anything solid */
bool FBeasts::Meadow(const FWorld& W, const FVec& A, const FVec& C) const
{
	const double L = Dist(A, C); const int N = (int)(L / 40) + 1; for (int k = 1; k <= N; ++k) { const double u = (double)k / N, X = A.X + (C.X - A.X) * u, Y = A.Y + (C.Y - A.Y) * u; if (W.Street(X, Y) < 150 || (W.Canal && W.Canal(X, Y) < 150) || !W.Clear(X, Y, true, 40)) return false; } return true;
}
void FBeasts::Start(const FTown& T, int Cats, int Dogs, const std::vector<FVec>& Deer, const std::vector<FVec>& Rabbits, unsigned Seed)
{
	const FWorld& W = T.W; Rand = Seed * 2654435761u + 99; B.clear(); const int N = (int)T.P.size(); if (!N || W.Doors.empty() || W.Node.empty()) return;
	std::vector<char> Has(W.Doors.size(), 0); auto House = [&]() { int p = 0; for (int k = 0; k < 200; ++k) { p = Pick(N); if (!Has[T.P[p].Home]) break; } Has[T.P[p].Home] = 1; return p; }; // one animal to a household
	auto Step = [&](int p) { const FDoor& D = W.Doors[T.P[p].Home]; FVec V{ D.Pos.X + D.Out.X * 90, D.Pos.Y + D.Out.Y * 90, 0 }; V.Z = W.Ground(V.X, V.Y); return V; };
	for (int i = 0; i < Dogs; ++i) { FBeast Q; Q.Kind = EBeast::Dog; Q.Owner = House(); Q.Home = Q.Pos = Step(Q.Owner); Q.Speed = T.P[Q.Owner].Speed; B.push_back(Q); }
	for (int i = 0; i < Cats; ++i)
	{
		FBeast Q; Q.Kind = EBeast::Cat; Q.Home = Q.Pos = Step(House()); Q.Speed = Rnd(46, 58); Q.Haunt.push_back(Q.Home); Q.bSitter = true;
		for (int k = 0; k < 400 && Q.Haunt.size() < 5; ++k) // a wall seat, a neighbour's step, a corner of the street: all within a cat's walk of home
		{
			FVec V; if (k % 3 == 0 && !W.Seats.empty()) V = Off(W.Seats[Pick((int)W.Seats.size())].Pos, Rnd(0, 360), 110); else if (k % 3 == 1) { const FDoor& D = W.Doors[Pick((int)W.Doors.size())]; V = { D.Pos.X + D.Out.X * 80, D.Pos.Y + D.Out.Y * 80, 0 }; } else V = Off(W.Node[Pick((int)W.Node.size())], Rnd(0, 360), 130);
			if (Dist(V, Q.Home) > 2600 || !W.Clear(V.X, V.Y, true) || W.Street(V.X, V.Y) > 120 || !W.Reach(V)) continue; bool bNew = true; for (auto& H : Q.Haunt) bNew = bNew && Dist(H, V) > 350; if (bNew) { V.Z = W.Ground(V.X, V.Y); Q.Haunt.push_back(V); }
		}
		Q.Wait = Rnd(2, 20); B.push_back(Q);
	}
	for (int g = 0; g < 2; ++g) { const int First = (int)B.size(); for (const FVec& V : g ? Rabbits : Deer) { FBeast Q; Q.Kind = g ? EBeast::Rabbit : EBeast::Deer; Q.Home = Q.Pos = V; Q.Lead = g ? -1 : First; Q.Speed = g ? 130 : 105; Q.Yaw = Rnd(0, 360); Q.Wait = Rnd(1, 8); Q.Do = EDo::Graze; B.push_back(Q); } }
	for (auto& Q : B) { Q.Pos.Z = W.Ground(Q.Pos.X, Q.Pos.Y); Q.Mark = Q.Pos; } Trail.assign(B.size(), {}); Last.assign(B.size(), {});
}
void FBeasts::Pet(int i, const FVec& From) { if (i < 0 || i >= (int)B.size()) return; B[i].Petting = 4.2; B[i].Shy = 25; B[i].Mark = From; }
bool FBeasts::Route(const FWorld& W, FBeast& Q, const FVec& To) const
{
	std::vector<FVec> Go, Turns; if (Dist(Q.Pos, To) > 700 || !W.Around(Q.Pos, To, Turns)) { Turns.clear(); for (int n : W.Path(W.Nearest(Q.Pos), W.Nearest(To))) if (Go.empty() || Dist(Go.back(), W.Node[n]) > 180) Go.push_back(W.Node[n]); while (Go.size() > 1 && Dist(Q.Pos, Go[1]) < Dist(Go[0], Go[1])) Go.erase(Go.begin()); while (Go.size() > 1 && Dist(To, Go[Go.size() - 2]) < Dist(Go.back(), Go[Go.size() - 2])) Go.pop_back(); }
	Go.push_back(To); Q.Way.clear(); Q.At = 0; FVec A = Q.Pos; for (size_t k = 0; k < Go.size(); ++k) { std::vector<FVec> S; if (!W.Around(A, Go[k], S)) { if (k + 1 < Go.size()) continue; Q.Way.clear(); return false; } Q.Way.insert(Q.Way.end(), S.begin(), S.end()); Q.Way.push_back(Go[k]); A = Go[k]; }
	Q.Since = 0; return true;
}
/** walk the way in Way, or run it when Fast is high; ends by easing to a stop */
void FBeasts::Tread(const FWorld& W, FBeast& Q, double Dt, double Fast, bool bWild) const
{
	const int End = (int)Q.Way.size() - 1; while (Q.At < End && Dist(Q.Pos, Q.Way[Q.At]) < 30 && W.Open(Q.Pos, Q.Way[Q.At + 1], true, 24)) ++Q.At;
	const FVec G = Q.Way[Q.At]; double L = Dist(Q.Pos, G); if (L < 7) { ++Q.At; return; } double Left = L; for (int k = Q.At; k < End && Left < 300; ++k) Left += Dist(Q.Way[k], Q.Way[k + 1]);
	double V = std::min(Fast, std::sqrt(2 * 260. * Left) + 5); const double Go = YawTo(Q.Pos, G), Bend = std::fabs(YawGap(Q.Yaw, Go)); TurnEased(Q.Yaw, Q.Spin, Go, Fast > 200 ? 320 : 210, Dt); V *= Bend > 80 ? .1 : Bend > 20 ? std::max(.2, std::cos((Bend - 20) / Deg)) : 1;
	Q.Pace = V > Q.Pace ? std::min(V, Q.Pace + (Fast > 200 ? 700 : 240) * Dt) : std::max(V, Q.Pace - 500 * Dt); const FVec N = Off(Q.Pos, Go, std::min(Q.Pace * Dt, L));
	const bool bOk = bWild ? W.Clear(N.X, N.Y, true, 30) && W.Street(N.X, N.Y) > 60 : W.Clear(N.X, N.Y, true, 18) || !W.Clear(Q.Pos.X, Q.Pos.Y, true, 18); if (bOk) { Q.Pos.X = N.X; Q.Pos.Y = N.Y; } else Q.Pace = 0;
	if (Q.Pace < 5) { Q.Since += Dt; if (Q.Since > 3) { Q.Way.clear(); Q.At = 0; Q.Since = 0; } } else Q.Since = std::max(0., Q.Since - Dt); Q.Do = Q.Pace > (Q.Do == EDo::Run ? 150 : 200) ? EDo::Run : Q.Since < .4 ? EDo::Walk : EDo::Stand;
}
/** a dog at heel: it walks exactly where its person walked, so it never needs to look for a way */
void FBeasts::Follow(const FTown& T, int i, double Dt)
{
	const FWorld& W = T.W; FBeast& Q = B[i]; const FPerson& O = T.P[Q.Owner]; std::vector<FVec>& R = Trail[i];
	if (O.Stop == 0 && O.bHidden) { Q.bHidden = true; R.clear(); Q.Pos = O.Pos; Last[i] = O.Pos; Q.Pace = 0; return; } // both asleep indoors
	if (Q.bHidden) { if (O.bHidden) return; if (Dist(O.Pos, W.Doors[Q.Owner >= 0 ? O.Home : 0].Pos) < 60) return; Q.bHidden = false; Q.Pos = W.Doors[O.Home].Pos; Q.Pos.Z = O.Pos.Z; Q.Yaw = O.Yaw; Last[i] = Q.Pos; } // comes out behind them
	if (Dist(O.Pos, Last[i]) > 900) { R.clear(); Q.Pos = O.Pos; Last[i] = O.Pos; } // the clock was moved
	if (!O.bHidden && Dist(O.Pos, Last[i]) > 45) { R.push_back(O.Pos); Last[i] = O.Pos; }
	double Left = 0; { const FVec* A = &Q.Pos; for (auto& V : R) { Left += Dist(*A, V); A = &V; } }
	const double Heel = O.Walking() ? 105 : 85; if (R.empty() || (Left < Heel && Dist(Q.Pos, O.Pos) < Heel + 60) || (Q.Pace < 10 && Left < Heel + 70)) // there: stop, then sit if it takes long
	{
		Q.Pace = std::max(0., Q.Pace - 420 * Dt); if (Q.Pace > 0) { const FVec N = Off(Q.Pos, Q.Yaw, Q.Pace * Dt); if (W.Clear(N.X, N.Y, true, 18)) { Q.Pos.X = N.X; Q.Pos.Y = N.Y; } } Q.Wait += Dt; Q.Do = Q.Pace > 25 && Q.Do == EDo::Walk ? EDo::Walk : EDo::Stand; if (Q.Wait > 1 && !O.bHidden) TurnEased(Q.Yaw, Q.Spin, YawTo(Q.Pos, O.Pos), 120, Dt); return;
	}
	Q.Wait = 0; while (R.size() > 1 && Dist(Q.Pos, R[0]) < 25) R.erase(R.begin()); const FVec G = R[0]; const double L = Dist(Q.Pos, G), Go = YawTo(Q.Pos, G), Bend = std::fabs(YawGap(Q.Yaw, Go));
	double V = Clamp01((Left - Heel * .6) / 160) * O.Speed * 1.35 + 20; V *= Bend > 80 ? .15 : 1; TurnEased(Q.Yaw, Q.Spin, Go, 260, Dt); Q.Pace = V > Q.Pace ? std::min(V, Q.Pace + 300 * Dt) : std::max(V, Q.Pace - 400 * Dt); const double S = std::min(Q.Pace * Dt, L); const FVec N = Off(Q.Pos, Go, S); Q.Pos.X = N.X; Q.Pos.Y = N.Y; if (L < 8) R.erase(R.begin()); Q.Do = EDo::Walk;
}
/** a cat: long sits in favourite places, a stroll between them, a look at whoever passes, home at night */
void FBeasts::Prowl(const FTown& T, int i, double Dt, double Hour, const FVec* Player)
{
	const FWorld& W = T.W; FBeast& Q = B[i]; const bool bNight = Hour > 22.5 || Hour < 5;
	if (Q.Going()) { Tread(W, Q, Dt, Q.Speed, false); if (!Q.Going()) { Q.Wait = Rnd(35, 150); Q.bSitter = Rnd(0, 1) < .75; } return; }
	Q.Pace = 0; Q.Wait -= Dt; double Near = 1e9; if (Player) Near = Dist(*Player, Q.Pos);
	if (Near < 420) { if (std::fabs(YawGap(Q.Yaw, YawTo(Q.Pos, *Player))) > 50) TurnEased(Q.Yaw, Q.Spin, YawTo(Q.Pos, *Player), 90, Dt); if (Near > 190 && Q.Shy <= 0 && Q.Wait < 8) { Q.Shy = 60; const FVec C = Off(*Player, YawTo(*Player, Q.Pos), 95); if (Rnd(0, 1) < .6 && W.Clear(C.X, C.Y, true) && W.Open(Q.Pos, C)) { Q.Way = { C }; Q.At = 0; return; } } } // now and then it comes over
	Q.Do = Q.bSitter ? EDo::Sit : EDo::Stand; if (Q.Wait > 0 || Near < 160) return;
	if (bNight && Dist(Q.Pos, Q.Home) < 60) { Q.Wait = 30; Q.bSitter = true; return; }
	const FVec To = bNight ? Q.Home : Q.Haunt[Pick((int)Q.Haunt.size())]; if (Dist(To, Q.Pos) < 120 || !Route(W, Q, To)) Q.Wait = Rnd(4, 10);
}
void FBeasts::Wild(const FTown& T, int i, double Dt, const FVec* Player)
{
	const FWorld& W = T.W; FBeast& Q = B[i]; const bool bDeer = Q.Kind == EBeast::Deer; const double See = bDeer ? 1100 : 650, Bolt = bDeer ? 560 : 300; double Near = 1e9; if (Player) Near = Dist(*Player, Q.Pos); Q.Fear = std::max(0., Q.Fear - Dt);
	if (Near < Bolt && (Q.Fear < 2 || !Q.Going())) // away from her, across open grass
	{
		const double Out = YawTo(*Player, Q.Pos); FVec Best; double Score = -1e9; for (double a : { 0., 25., -25., 50., -50., 80., -80., 110., -110. }) for (double d : { 1000., 600., 300. }) { const FVec C = Off(Q.Pos, Out + a, d); if (!Meadow(W, Q.Pos, C)) continue; const double S = d * .6 + Dist(C, *Player) - std::max(0., Dist(C, Q.Home) - 1500) * .8; if (S > Score) { Score = S; Best = C; } break; }
		if (Score > -1e8) { Q.Way = { Best }; Q.At = 0; Q.Fear = 7; if (bDeer) for (auto& O : B) if (&O != &Q && O.Lead == Q.Lead && O.Lead >= 0 && O.Fear <= 0) O.Fear = 1.2; } // the others look up
	}
	if (Q.Going()) { Tread(W, Q, Dt, Q.Fear > 2 ? (bDeer ? 430 : 300) : Q.Speed, true); if (!Q.Going()) Q.Wait = Rnd(6, 16); return; }
	Q.Pace = 0; if (Near < See) Q.Fear = std::max(Q.Fear, 1.8); if (Q.Fear > 0) { if (Player && std::fabs(YawGap(Q.Yaw, YawTo(Q.Pos, *Player))) > 70) TurnEased(Q.Yaw, Q.Spin, YawTo(Q.Pos, *Player), 80, Dt); Q.Do = EDo::Stand; Q.Wait = std::max(Q.Wait, 2.5); return; } // still, watching
	Q.Wait -= Dt; Q.Do = EDo::Graze; if (Q.Wait > 0) return; const FVec C = Q.Lead >= 0 && Q.Lead != i ? B[Q.Lead].Pos : Q.Home; // the herd stays within sight of its leader
	for (int k = 0; k < 12; ++k) { const FVec G = Off(C, Rnd(0, 360), Rnd(Q.Lead == i || Q.Lead < 0 ? 150 : 180, Q.Lead == i ? 900 : 480)); bool bRoom = Meadow(W, Q.Pos, G) && Dist(G, Q.Pos) > 90; for (auto& O : B) if (&O != &Q && O.Kind == Q.Kind && Dist(O.Pos, G) < 170) bRoom = false; if (bRoom) { Q.Way = { G }; Q.At = 0; return; } } Q.Wait = Rnd(5, 12);
}
void FBeasts::Step(const FTown& T, double Dt, double Hour, const FVec* Player)
{
	for (int i = 0; i < (int)B.size(); ++i)
	{
		FBeast& Q = B[i]; Q.Shy = std::max(0., Q.Shy - Dt);
		if (Q.Petting > 0) { Q.Petting -= Dt; Q.Pace = 0; Q.Do = EDo::Petted; if (Player) TurnEased(Q.Yaw, Q.Spin, YawTo(Q.Pos, *Player), 100, Dt); }
		else if (Q.Kind == EBeast::Dog) Follow(T, i, Dt); else if (Q.Kind == EBeast::Cat) Prowl(T, i, Dt, Hour, Player); else Wild(T, i, Dt, Player);
		Q.Pos.Z += (T.W.Ground(Q.Pos.X, Q.Pos.Y) - Q.Pos.Z) * std::min(1., Dt * 16);
	}
}
}
