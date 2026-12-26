#pragma once
// Tiny stand-ins for the handful of engine types OctAnim uses, written from Epic's public reference. They catch typing mistakes only; they are not Unreal.
#include <cstdint>
#include <vector>
#define USTRUCT(...)
#define UCLASS(...)
#define UPROPERTY(...)
#define GENERATED_BODY()
using int32 = int32_t; struct FMath { static float FRand(); }; template<class T> struct TObjectPtr { T* P; TObjectPtr(T* p) : P(p) {} }; template<class T> struct TArray { void AddUnique(T); };
struct FTransform { void BlendWith(const FTransform&, float); }; template<class T, class U> T* Cast(U* u) { return static_cast<T*>(u); }
