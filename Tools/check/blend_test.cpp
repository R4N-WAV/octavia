// Checks the cross-fade bookkeeping of OctBlend.h. Build and run: g++ -std=c++17 -Wall -o /tmp/bt Tools/check/blend_test.cpp && /tmp/bt
#include "../../Source/Octavia/OctBlend.h"
#include <cstdio>
#include <cstdlib>
#include <map>
static int Bad = 0;
#define CHECK(x) do { if (!(x)) { ++Bad; std::printf("FAIL line %d: %s\n", __LINE__, #x); } } while (0)
using FB = TOctBlend<int>;
static float Sum(const FB& B) { float s = 0; for (int i = 0; i < B.Num; ++i) s += B.Weight(i); return s; }
static float Of(const FB& B, int c) { float s = 0; for (int i = 0; i < B.Num; ++i) if (B.L[i].Clip == c) s += B.Weight(i); return s; }
int main()
{
	const float Dt = 1 / 60.f;
	{ FB B; B.Play(1, 2, true, false, .28f, .7f); CHECK(B.Num == 1 && B.Weight(0) == 1); B.Advance(Dt, 1); CHECK(std::fabs(B.L[0].Time - .7f - Dt) < 1e-5f); }
	{ // the same looping clip again does not restart
		FB B; B.Play(1, 2, true, false, .28f); for (int i = 0; i < 30; ++i) B.Advance(Dt, 1); const float t = B.L[0].Time; CHECK(!B.Play(1, 2, true, false, .28f)); CHECK(B.L[0].Time == t && B.Num == 1); }
	{ // a change takes the time asked for, rises steadily, then leaves one layer
		FB B; B.Play(1, 2, true, false, .28f); B.Play(2, 3, true, false, .28f); CHECK(Of(B, 2) == 0); float w = 0, T = 0; while (B.Num > 1 && T < 2) { B.Advance(Dt, 1); T += Dt; CHECK(Of(B, 2) >= w); w = Of(B, 2); CHECK(std::fabs(Sum(B) - 1) < 1e-4f); } CHECK(T > .2f && T < .35f); CHECK(w == 1); }
	{ // changing back half way continues from where it is
		FB B; B.Play(1, 2, true, false, .3f); for (int i = 0; i < 20; ++i) B.Advance(Dt, 1); B.Play(2, 3, true, false, .3f); for (int i = 0; i < 8; ++i) B.Advance(Dt, 1); const float w = Of(B, 1); float t = 0; for (int i = 0; i < B.Num; ++i) if (B.L[i].Clip == 1) t = B.L[i].Time; B.Play(1, 2, true, false, .3f); CHECK(std::fabs(Of(B, 1) - w) < 1e-6f); CHECK(B.L[B.Top].Time == t); }
	{ // one-shot: restarts, holds its last frame, then fades back
		FB B; B.Play(1, 2, true, false, .28f); B.Play(9, 3, false, true, .28f); for (int i = 0; i < 192; ++i) B.Advance(Dt, 1); CHECK(B.L[B.Top].Time == 3); B.Play(1, 2, true, false, .28f); B.Play(9, 3, false, true, .28f); CHECK(B.L[B.Top].Time == 0); }
	{ // rate moves only the looping top layer
		FB B; B.Play(1, 5, true, false, .28f); B.Play(2, 5, true, false, 1.f); B.Advance(.1f, 2); CHECK(std::fabs(B.L[1].Time - .2f) < 1e-5f && std::fabs(B.L[0].Time - .1f) < 1e-5f); FB C; C.Play(9, 5, false, true, .28f); C.Advance(.1f, 2); CHECK(std::fabs(C.L[0].Time - .1f) < 1e-5f); }
	{ // no visible jump under random requests, including changes on every frame: no clip's weight may move faster than its fade allows
		std::srand(4); FB B; B.Play(0, 2, true, false, .25f); float Worst = 0; for (int f = 0; f < 200000; ++f) { std::map<int, float> A; for (int c = 0; c < 6; ++c) A[c] = Of(B, c); if (std::rand() % 6 == 0) { const int c = std::rand() % 6; B.Play(c, 2 + c, c != 5, c == 5 && B.L[B.Top].Clip != 5, .25f); } for (int c = 0; c < 6; ++c) { const float d = std::fabs(Of(B, c) - A[c]); if (d > Worst) Worst = d; } B.Advance(Dt, 1); CHECK(B.Num >= 1 && B.Num <= 6 && B.Top >= 0 && B.Top < B.Num); if (std::fabs(Sum(B) - 1) > 1e-3f) { CHECK(!"weights"); break; } } std::printf("largest weight jump at the moment of a request: %.5f\n", Worst); CHECK(Worst < .02f); }
	{ FB B; B.Play(1, 0, true, false, .28f); B.Advance(3, 1); CHECK(B.L[0].Time >= 0 && B.L[0].Time <= .011f); }
	for (float d : { 1 / 24.f, 1 / 30.f, 1 / 60.f, 1 / 75.f, 1 / 144.f }) // the same fade at any frame rate: 0.20 to 0.35 s, never a step larger than the time that passed allows, and phase kept
	{
		FB B; B.Play(1, 1.1f, true, false, .3f); B.Play(2, 1.3f, true, false, .3f); float T = 0, W0 = 0, Big = 0; while (B.Num > 1 && T < 1) { B.Advance(d, 1.2f); T += d; const float w = Of(B, 2); if (w - W0 > Big) Big = w - W0; W0 = w; } CHECK(T >= .29f && T <= .30f + d + 1e-4f); CHECK(Big <= 1.6f * d / .3f); const float want = std::fmod(T * 1.2f, 1.3f); CHECK(std::fabs(B.L[B.Top].Time - want) < 1e-3f);
		// walk, greet half way through a step, walk again before the wave has faded in: continuous throughout
		FB C; C.Play(1, 1.1f, true, false, .3f); float Jump = 0; for (int f = 0; f < (int)(3 / d); ++f) { const float a = Of(C, 1), b = Of(C, 9); if (f == (int)(.5f / d)) C.Play(9, 3, false, true, .3f); if (f == (int)(.62f / d)) C.Play(1, 1.1f, true, false, .3f); if (f == (int)(.74f / d)) C.Play(9, 3, false, true, .3f); C.Advance(d, 1); const float da = std::fabs(Of(C, 1) - a), db = std::fabs(Of(C, 9) - b); if (da > Jump) Jump = da; if (db > Jump) Jump = db; } CHECK(Jump <= 2.f * d / .3f); CHECK(C.Num <= 6);
	}
	{ FB B; B.Play(1, 2, true, false, .3f); B.Play(2, 2, true, false, .3f); B.Advance(4, 1); CHECK(B.Num == 1 && B.L[0].Clip == 2 && Of(B, 2) == 1); B.Advance(0, 1); CHECK(Of(B, 2) == 1); } // a long hitch lands cleanly, and so does a frame of no time
	CHECK(OctClipRate(150, 150) == 1); CHECK(OctClipRate(0, 150) == .35f); CHECK(OctClipRate(900, 80) == 2.4f);
	std::printf(Bad ? "%d checks failed\n" : "all cross-fade checks passed\n", Bad); return Bad != 0;
}
