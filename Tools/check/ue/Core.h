#pragma once
// Stand-ins for the Unreal types the game uses, just strict enough to catch wrong names, wrong argument types and missing brackets in our own code.
// NOT Unreal and not its text: declarations only, written from the public reference.
#include <cmath>
#include <cstdint>
#include <cstring>
#include <initializer_list>
#include <type_traits>
#include <utility>
#include <vector>
using int32 = int32_t; using uint8 = uint8_t; using int64 = int64_t; using uint32 = uint32_t; using TCHAR = char16_t; inline constexpr int INDEX_NONE = -1; extern uint64_t GFrameCounter;
#define TEXT(x) u##x
#define PI (3.1415926535897932f)
#define UCLASS(...)
#define USTRUCT(...)
#define UPROPERTY(...)
#define UFUNCTION(...)
#define GENERATED_BODY() using Super = SuperOf; 
#define UE_LOG(Cat, Level, Fmt, ...) OctLog(Fmt, ##__VA_ARGS__)
#define WITH_EDITOR 1
/** stands for any engine value nobody has described here */
struct FAny { FAny() {} template<class T> FAny(const T&) {} template<class T> operator T() const; template<class... A> FAny operator()(A&&...) const; template<class T> FAny& operator=(const T&); FAny* operator->() const; template<class T> FAny operator[](const T&) const; };
struct UObject; struct UClass; class FString; struct FName { FName() {} FName(const TCHAR*); FString ToString() const; }; inline const FName NAME_None;
template<class T> struct TObjectPtr { T* P = nullptr; TObjectPtr() {} TObjectPtr(T* p) : P(p) {} T* Get() const { return P; } operator T*() const { return P; } T* operator->() const { return P; } T& operator*() const { return *P; } friend bool operator==(const TObjectPtr& a, const TObjectPtr& b) { return a.P == b.P; } template<class U> friend bool operator==(const TObjectPtr& a, U* b) { return a.P == b; } };
template<class T> struct TWeakObjectPtr { T* P = nullptr; TWeakObjectPtr() {} TWeakObjectPtr(T* p) : P(p) {} bool IsValid() const; T* Get() const; T* operator->() const; };
template<class T> struct TSharedPtr { T* P = nullptr; T* operator->() const { return P; } T& operator*() const { return *P; } bool IsValid() const; };  template<class T> using TSharedRef = TSharedPtr<T>;
template<class K, class V> struct TPair { K Key; V Value; TPair() {} TPair(K k, V v) : Key(k), Value(v) {} };
template<class T> struct TArray
{
	std::vector<T> D; TArray() {} TArray(std::initializer_list<T> L) : D(L) {} TArray(const T*, int32);
	int32 Num() const; int32 Add(const T& t) { D.push_back(t); return 0; } int32 Emplace(); int32 AddUnique(const T&); void AddDefaulted(int32 = 1); void Append(const TArray&); void Append(std::initializer_list<T>); void Reserve(int32); void Reset(int32 = 0); void Empty(); void SetNum(int32); void SetNumUninitialized(int32); void Init(const T&, int32); void Insert(const T&, int32); void RemoveAt(int32); int32 Remove(const T&); bool Contains(const T&) const; bool IsValidIndex(int32) const; bool IsEmpty() const; void Sort(); T& Last(int32 = 0); const T& Last(int32 = 0) const;
	T* GetData(); const T* GetData() const; T& operator[](int32 i) { return D[(size_t)i]; } const T& operator[](int32 i) const { return D[(size_t)i]; } template<class F> T* FindByPredicate(F f) { bool b = f(*(const T*)nullptr); (void)b; return nullptr; } template<class F> void HeapPush(const T& a, F f) { f(a, a); } template<class F> void HeapPop(T& a, F f) { f(a, a); } T* begin(); T* end(); const T* begin() const; const T* end() const;
};
template<> struct TArray<bool> { int32 Num() const; };
template<class T> struct TSet { TSet() {} TSet(std::initializer_list<T>) {} bool Contains(const T&) const; };
template<class K, class V> struct TMap { using E = TPair<K, V>; TMap() {} TMap(std::initializer_list<E>) {} V* Find(const K&) { return nullptr; } const V* Find(const K&) const { return nullptr; } V FindRef(const K&) const; V& Add(const K&, const V& v) { static V x; return x = v; } V& Add(const K&) { static V x; return x; } int32 Num() const; E* begin(); E* end(); const E* begin() const; const E* end() const; };
struct ESearchCase { enum Type { CaseSensitive, IgnoreCase }; }; struct ESearchDir { enum Type { FromStart, FromEnd }; };
class FString { public: FString(); FString(const TCHAR*); FString(const FName&); const TCHAR* operator*() const; bool Split(const FString&, FString*, FString*, ESearchCase::Type = ESearchCase::IgnoreCase, ESearchDir::Type = ESearchDir::FromStart) const; bool IsEmpty() const; bool StartsWith(const FString&) const; FString ToLower() const; FString ToUpper() const; void AppendChar(TCHAR); int32 Len() const; TCHAR operator[](int32) const; template<class... A> static FString Printf(const TCHAR*, A...); friend FString operator+(const FString&, const FString&); friend FString operator+(const FString&, const TCHAR*); friend FString operator+(const TCHAR*, const FString&); friend FString operator/(const FString&, const FString&); friend FString operator/(const FString&, const TCHAR*); friend bool operator==(const FString&, const FString&); friend bool operator==(const FString&, const TCHAR*); friend bool operator!=(const FString&, const FString&); friend bool operator!=(const FString&, const TCHAR*); FString& operator+=(const FString&); };
inline FString::FString(const FName&) {}
template<class... A> void OctLog(const TCHAR*, A...) { static_assert((!std::is_class_v<A> && ...), "UE_LOG needs *String for a string"); }
struct FQuat; struct FRotator; struct FVector2D;
struct FVector { double X, Y, Z; FVector() {} explicit FVector(double); FVector(double, double, double); FVector(const FVector2D&, double); static const FVector ZeroVector, UpVector; FVector operator+(const FVector&) const; FVector operator-(const FVector&) const; FVector operator-() const; FVector operator*(double) const; FVector operator*(const FVector&) const; FVector operator/(double) const; FVector operator^(const FVector&) const; double operator|(const FVector&) const; FVector& operator+=(const FVector&); FVector& operator-=(const FVector&); FVector& operator*=(double); friend FVector operator*(double, const FVector&); double Size() const; double Size2D() const; double SizeSquared() const; FVector GetSafeNormal() const; FVector GetSafeNormal2D() const; bool IsZero() const; bool IsNearlyZero() const; FRotator Rotation() const; FString ToString() const; static double Dist(const FVector&, const FVector&); static double Dist2D(const FVector&, const FVector&); static double DistSquared(const FVector&, const FVector&); static double DistSquared2D(const FVector&, const FVector&); };
struct FVector4 { double X, Y, Z, W; FVector4(); FVector4(double, double, double, double); }; struct FVector2D { double X, Y; FVector2D() {} FVector2D(double, double); FVector2D(const FVector&); FVector2D operator+(const FVector2D&) const; FVector2D operator-(const FVector2D&) const; FVector2D operator*(double) const; FVector2D operator+(double) const; FVector2D operator-(double) const; FVector2D GetClampedToMaxSize(double) const; };
struct FRotator { double Pitch, Yaw, Roll; FRotator() {} FRotator(double, double, double); static const FRotator ZeroRotator; FVector Vector() const; FVector RotateVector(const FVector&) const; static double NormalizeAxis(double); };
struct EAxis { enum Type { None, X, Y, Z }; }; struct FRotationMatrix { explicit FRotationMatrix(const FRotator&); FVector GetUnitAxis(EAxis::Type) const; }; struct FMatrix {};
struct FQuat { static const FQuat Identity; FQuat(); FQuat(const FVector&, double); FQuat(const FRotator&); FVector RotateVector(const FVector&) const; };
struct FTransform { static const FTransform Identity; FTransform(); explicit FTransform(const FVector&); explicit FTransform(const FMatrix&); FTransform(const FRotator&, const FVector& = FVector::ZeroVector, const FVector& = FVector(1)); FTransform(const FQuat&, const FVector& = FVector::ZeroVector, const FVector& = FVector(1)); FVector TransformPosition(const FVector&) const; FVector InverseTransformPosition(const FVector&) const; FVector TransformVectorNoScale(const FVector&) const; FQuat GetRotation() const; FRotator Rotator() const; FVector GetLocation() const; FVector GetScale3D() const; void SetLocation(const FVector&); void SetScale3D(const FVector&); FTransform Inverse() const; FVector GetUnitAxis(EAxis::Type) const; FTransform operator*(const FTransform&) const; void BlendWith(const FTransform&, float); };
struct FBox { FVector Min, Max; FBox(); FBox(const FVector&, const FVector&); FVector GetExtent() const; FVector GetCenter() const; FVector GetSize() const; }; struct FBox2D { FVector2D Min, Max; FBox2D(); FBox2D(const FVector2D&, const FVector2D&); FVector2D GetSize() const; FVector2D GetCenter() const; bool IsInside(const FVector2D&) const; bool Intersect(const FBox2D&) const; };
struct FColor { FColor(int, int, int, int = 255); }; struct FLinearColor { float R, G, B, A; FLinearColor() {} FLinearColor(float, float, float, float = 1); FLinearColor(const FColor&); static const FLinearColor Black, White; FLinearColor operator*(float) const; };
struct FMath
{
	static float FRand(); static int32 RandRange(int32, int32); static int32 RandHelper(int32); static int32 Rand(); template<class T> static T Abs(T); template<class T> static T Square(T); template<class A, class B, class C> static std::common_type_t<A, B, C> Clamp(A, B, C); template<class A, class B> static std::common_type_t<A, B> Min(A, B); template<class A, class B> static std::common_type_t<A, B> Max(A, B);
	static double Sin(double); static float Sin(float); static double Cos(double); static float Cos(float); static float Exp(double); static double Sqrt(double); static float Sqrt(float); static float Pow(double, double); static double Atan2(double, double); static float Fmod(float, float); static float Frac(float); static float RoundToFloat(double); static int32 RoundToInt(double); static int32 CeilToInt(double); static double DegreesToRadians(double); static double RadiansToDegrees(double);
	template<class A, class B, class C> static auto Lerp(const A& a, const B& b, const C& c) { return a + (b - a) * c; } static float SmoothStep(float, float, float); static float FInterpTo(double, double, double, double); static FRotator RInterpTo(const FRotator&, const FRotator&, float, float); static float FixedTurn(float, float, float); static double FindDeltaAngleDegrees(double, double); static float PerlinNoise3D(const FVector&); static float PerlinNoise2D(const FVector2D&);
};
struct FMemory { static void Memcpy(void*, const void*, size_t); }; template<class T> T&& MoveTemp(T& t) { return static_cast<T&&>(t); }
struct FRandomStream { explicit FRandomStream(int32); float FRand() const; float FRandRange(float, float) const; int32 RandRange(int32, int32) const; int32 RandHelper(int32) const; };
struct FPaths { static FString ProjectContentDir(); static FString ProjectSavedDir(); static FString EngineContentDir(); static bool FileExists(const FString&); };
struct FFileHelper { static bool LoadFileToString(FString&, const TCHAR*); static bool LoadFileToArray(TArray<uint8>&, const TCHAR*); };
struct FParse { static bool Param(const TCHAR*, const TCHAR*); static bool Value(const TCHAR*, const TCHAR*, FString&); static bool Value(const TCHAR*, const TCHAR*, int32&); }; struct FCommandLine { static const TCHAR* Get(); }; struct FPackageName { static bool DoesPackageExist(const FString&); };
struct FJsonObject; struct FJsonValue { double AsNumber() const; TSharedPtr<FJsonObject> AsObject() const; const TArray<TSharedPtr<FJsonValue>>& AsArray() const; }; struct FJsonObject { TMap<FString, TSharedPtr<FJsonValue>> Values; const TSharedPtr<FJsonObject>& GetObjectField(const FString&) const; FString GetStringField(const FString&) const; double GetNumberField(const FString&) const; const TArray<TSharedPtr<FJsonValue>>& GetArrayField(const FString&) const; };
template<class C = TCHAR> struct TJsonReader {}; template<class C = TCHAR> struct TJsonReaderFactory { static TSharedRef<TJsonReader<C>> Create(const FString&); }; struct FJsonSerializer { template<class C> static bool Deserialize(const TSharedRef<TJsonReader<C>>&, TSharedPtr<FJsonObject>&); template<class C> static bool Deserialize(const TSharedRef<TJsonReader<C>>&, TArray<TSharedPtr<FJsonValue>>&); };
