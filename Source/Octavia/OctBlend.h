#pragma once
/** Cross-fade bookkeeping with no engine types, so Tools/check/blend_test.cpp can test it anywhere.
	Every clip that is still visible is one layer. The clip asked for last rises, all others fall, and the weights always add up to one.
	Asking for a looping clip that is still fading out picks it up where it is, so flickering between two clips never jumps. */
#include <cmath>
template<class TClip, int Max = 6> struct TOctBlend
{
	struct FLayer { TClip Clip; float Time, Length, Rise; bool bLoop; };
	FLayer L[Max]; int Num = 0, Top = -1; float Fade = .28f;
	/** bRestart plays from the start even if the clip is already there (one-shots). True if a new layer was made. */
	bool Play(TClip C, float Length, bool bLoop, bool bRestart, float InFade, float Start = 0)
	{
		Fade = InFade > .01f ? InFade : .01f;
		if (!bRestart) for (int i = Num - 1; i >= 0; --i) if (L[i].Clip == C && L[i].bLoop == bLoop) { Top = i; return false; }
		if (Num == Max) { int Low = Top == 0 ? 1 : 0; for (int i = 0; i < Num; ++i) if (i != Top && L[i].Rise < L[Low].Rise) Low = i; Drop(Low); }
		L[Num] = { C, Start, Length > .01f ? Length : .01f, Num ? 0.f : 1.f, bLoop }; Top = Num++; return true;
	}
	/** Rate speeds up or slows down the looping clip on top only; one-shots and clips on their way out keep their own pace. */
	void Advance(float Dt, float Rate)
	{
		const float Step = Dt / Fade;
		for (int i = Num - 1; i >= 0; --i)
		{
			FLayer& X = L[i]; X.Time += Dt * (i == Top && X.bLoop ? Rate : 1.f);
			if (X.bLoop) { X.Time = std::fmod(X.Time, X.Length); if (X.Time < 0) X.Time += X.Length; } else if (X.Time > X.Length) X.Time = X.Length;
			X.Rise += i == Top ? Step : -Step; if (X.Rise > 1) X.Rise = 1; if (X.Rise <= 0 && i != Top) Drop(i);
		}
	}
	float Weight(int i) const { float S = 0; for (int k = 0; k < Num; ++k) S += Ease(L[k].Rise); return S > 1e-6f ? Ease(L[i].Rise) / S : (i == Top ? 1.f : 0.f); }
	static float Ease(float x) { return x * x * (3 - 2 * x); }
private:
	void Drop(int i) { for (int k = i; k + 1 < Num; ++k) L[k] = L[k + 1]; --Num; if (Top > i) --Top; }
};
/** Ground speed in cm/s at which a walk clip's feet stand still at normal playback, and the playback rate for another speed. */
inline float OctClipRate(float Speed, float Natural) { const float R = Natural > 1 ? Speed / Natural : 1.f; return R < .35f ? .35f : R > 2.4f ? 2.4f : R; }
