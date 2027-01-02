#pragma once
// The part of Unreal's core that the game uses, written for the harness: containers, strings, names, math, delegates, files and JSON.
// Same names and same behaviour as in Unreal, as far as the game can tell. What only matters on a screen isn't here.
#include <algorithm>
#include <atomic>
#include <mutex>
#include <cfloat>
#include <climits>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <functional>
#include <initializer_list>
#include <memory>
#include <new>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

typedef int32_t int32; typedef uint32_t uint32; typedef long long int64; typedef unsigned long long uint64; typedef uint8_t uint8; typedef int8_t int8; typedef uint16_t uint16; typedef int16_t int16;
typedef char ANSICHAR; typedef char16_t TCHAR; typedef char8_t UTF8CHAR; typedef size_t SIZE_T; typedef wchar_t WIDECHAR; typedef intptr_t PTRINT; typedef uintptr_t UPTRINT;

#define TEXT_(x) u##x
#define TEXT(x) TEXT_(x)
#ifndef UE_TEST_WINDOWS
#define UE_TEST_WINDOWS 0
#endif
#define PLATFORM_WINDOWS UE_TEST_WINDOWS
#define PLATFORM_MAC (!UE_TEST_WINDOWS)
#ifndef PLATFORM_IOS
#define PLATFORM_IOS 0
#endif
#ifndef WITH_EDITOR
#define WITH_EDITOR 0
#endif
#define PI (3.1415926535897932f)
#define HALF_PI (1.57079632679f)
#define TWO_PI (6.28318530717f)
#define UE_PI (3.1415926535897932f)
#define UE_TWO_PI (6.28318530717f)
#define UE_HALF_PI (1.57079632679f)
#define UE_DOUBLE_PI (3.141592653589793238462643383279502884197169399)
#define UE_DOUBLE_TWO_PI (6.283185307179586476925286766559)
#define UE_SQRT_2 (1.4142135623730950488016887242097f)
#define UE_SMALL_NUMBER (1.e-8f)
#define UE_KINDA_SMALL_NUMBER (1.e-4f)
#define KINDA_SMALL_NUMBER UE_KINDA_SMALL_NUMBER
#define BIG_NUMBER (3.4e+38f)
#define ENUM_CLASS_FLAGS(E) inline constexpr E operator|(E A, E B) { return E(std::underlying_type_t<E>(A) | std::underlying_type_t<E>(B)); } inline constexpr E operator&(E A, E B) { return E(std::underlying_type_t<E>(A) & std::underlying_type_t<E>(B)); } inline constexpr E operator~(E A) { return E(~std::underlying_type_t<E>(A)); } inline E& operator|=(E& A, E B) { return A = A | B; } inline E& operator&=(E& A, E B) { return A = A & B; } inline constexpr bool operator!(E A) { return !std::underlying_type_t<E>(A); }
template <class E> constexpr bool EnumHasAnyFlags(E A, E B) { return (std::underlying_type_t<E>(A) & std::underlying_type_t<E>(B)) != 0; } template <class E> constexpr bool EnumHasAllFlags(E A, E B) { return (std::underlying_type_t<E>(A) & std::underlying_type_t<E>(B)) == std::underlying_type_t<E>(B); }
#define UE_BIG_NUMBER (3.4e+38f)
#define MAX_flt (3.402823466e+38F)
#define MAX_dbl 1.7976931348623158e+308
#define MAX_int32 ((int32)0x7fffffff)
#define MIN_int32 ((int32)0x80000000)
#define MAX_uint32 ((uint32)0xffffffff)
#define MAX_uint16 ((uint16)0xffff)
#define MAX_int16 ((int16)0x7fff)
#define MAX_uint8 ((uint8)0xff)
#define MAX_int64 ((int64)0x7fffffffffffffff)
#define MAX_uint64 ((uint64)0xffffffffffffffff)

/** Stops with the place in the game's code. In Unreal the same mistake would crash the game, so the harness reports it instead of going on with nonsense. */
[[noreturn]] void HarnessFail(const char* What, const char* File, int Line);
#define check(x) do { if (!(x)) HarnessFail("check(" #x ")", __FILE__, __LINE__); } while (0)
#define checkf(x, ...) check(x)
#define ensure(x) (!!(x))
#define ensureMsgf(x, ...) (!!(x))
enum { INDEX_NONE = -1 };
#define FORCEINLINE inline
template <class T, size_t N> char (&ArrayCountHelper_(const T (&)[N]))[N];
#define TCHAR_TO_UTF8(S) (ToUtf8(*FString(S)).c_str())
#define TCHAR_TO_ANSI(S) (ToUtf8(*FString(S)).c_str())
#define ANSI_TO_TCHAR(S) (*FString(S))
#define UTF8_TO_TCHAR(S) (*FString(S))
#define UE_ARRAY_COUNT(a) (sizeof(ArrayCountHelper_(a)))
#define UCLASS(...)
#define USTRUCT(...)
#define UENUM(...)
#define UPROPERTY(...)
#define UFUNCTION(...)
#define UMETA(...)
#define BODY_CAT_(A, B, C) BODY_CAT2_(A, B, C)
#define BODY_CAT2_(A, B, C) A##B##C
#define GENERATED_BODY(...) BODY_CAT_(CURRENT_FILE_ID, __LINE__, _GENERATED_BODY)
enum EFindName { FNAME_Find, FNAME_Add };
enum EName { NAME_None };
enum { NAME_SIZE = 1024 };
enum EForceInit { ForceInit, ForceInitToZero };
enum class EAllowShrinking : uint8 { No, Yes, Default = Yes };
extern bool GAreScreenMessagesEnabled; bool IsRunningCommandlet(); extern uint64 GFrameCounter; extern uint32 GFrameNumber; extern bool GIsEditor, GIsClient;
inline bool IsInGameThread() { return true; }

template <class T> constexpr std::remove_reference_t<T>&& MoveTemp(T&& x) { static_assert(std::is_lvalue_reference_v<T>, "MoveTemp called on an rvalue"); static_assert(!std::is_const_v<std::remove_reference_t<T>>, "MoveTemp called on a const object"); return static_cast<std::remove_reference_t<T>&&>(x); }
template <class T> constexpr T&& Forward(std::remove_reference_t<T>& x) { return static_cast<T&&>(x); }
template <class T> void Swap(T& A, T& B) { T C(std::move(A)); A = std::move(B); B = std::move(C); }
template <class T> T CopyTemp(const T& X) { return X; }
template <class T> struct TIdentity_ { using Type = T; };
template <class T> using Same_ = typename TIdentity_<T>::Type;

// ---- hashes
inline uint32 HashMix_(uint64 K) { K ^= K >> 33; K *= 0xff51afd7ed558ccdull; K ^= K >> 33; K *= 0xc4ceb9fe1a85ec53ull; K ^= K >> 33; return uint32(K); }
template <class T, class = std::enable_if_t<std::is_arithmetic_v<T> || std::is_enum_v<T> || std::is_pointer_v<T>>> uint32 GetTypeHash(const T& X)
{
	if constexpr (std::is_pointer_v<T>) return HashMix_(uint64(uintptr_t(X)));
	else if constexpr (std::is_same_v<T, float>) { uint32 B; std::memcpy(&B, &X, 4); return B; }
	else if constexpr (std::is_same_v<T, double>) { uint64 B; std::memcpy(&B, &X, 8); return uint32(B) + uint32(B >> 32) * 23; }
	else if constexpr (sizeof(T) == 8) return uint32(uint64(X)) + uint32(uint64(X) >> 32) * 23;
	else return uint32(X);
}
inline uint32 HashCombine(uint32 A, uint32 C)
{
	uint32 B = 0x9e3779b9; A += B;
	A -= B; A -= C; A ^= C >> 13; B -= C; B -= A; B ^= A << 8; C -= A; C -= B; C ^= B >> 13; A -= B; A -= C; A ^= C >> 12; B -= C; B -= A; B ^= A << 16;
	C -= A; C -= B; C ^= B >> 5; A -= B; A -= C; A ^= C >> 3; B -= C; B -= A; B ^= A << 10; C -= A; C -= B; C ^= B >> 15; return C;
}
inline uint32 HashCombineFast(uint32 A, uint32 B) { return A ^ (B + 0x9e3779b9 + (A << 6) + (A >> 2)); }
inline uint32 PointerHash(const void* P, uint32 C = 0) { return HashCombine(HashMix_(uint64(uintptr_t(P))), C); }
template <class T, class = void> struct HasHash_ : std::false_type {};
template <class T> struct HasHash_<T, std::void_t<decltype(GetTypeHash(std::declval<const T&>()))>> : std::true_type {};

// ---- functions
template <class F> struct TFunction; template <class F> struct TFunctionRef;
template <class R, class... A> struct TFunction<R(A...)>
{
private:
	std::function<R(A...)> F_;
public:
	TFunction(decltype(nullptr) = nullptr) {} TFunction(const TFunction&) = default; TFunction(TFunction&&) = default;
	template <class F, class = std::enable_if_t<!std::is_same_v<std::decay_t<F>, TFunction> && std::is_invocable_r_v<R, std::decay_t<F>&, A...>>> TFunction(F&& f) : F_(std::forward<F>(f)) { static_assert(std::is_copy_constructible_v<std::decay_t<F>>, "TFunction needs something that can be copied"); }
	TFunction& operator=(const TFunction&) = default; TFunction& operator=(TFunction&&) = default;
	R operator()(A... a) const { check(F_); return F_(std::forward<A>(a)...); }
	explicit operator bool() const { return bool(F_); } void Reset() { F_ = nullptr; } bool operator==(decltype(nullptr)) const { return !F_; }
};
template <class R, class... A> struct TFunctionRef<R(A...)>
{
private:
	void* P; R (*Call)(void*, A...);
public:
	template <class F, class = std::enable_if_t<!std::is_same_v<std::decay_t<F>, TFunctionRef> && std::is_invocable_r_v<R, std::remove_reference_t<F>&, A...>>> TFunctionRef(F&& f) : P(const_cast<void*>(static_cast<const void*>(std::addressof(f))))
	{
		if constexpr (std::is_function_v<std::remove_reference_t<F>>) { P = (void*)&f; Call = [](void* p, A... a) -> R { return reinterpret_cast<std::remove_reference_t<F>*>(p)(std::forward<A>(a)...); }; }
		else Call = [](void* p, A... a) -> R { return (*static_cast<std::remove_reference_t<F>*>(p))(std::forward<A>(a)...); };
	}
	R operator()(A... a) const { return Call(P, std::forward<A>(a)...); }
};

// ---- arrays
struct FDefaultAllocator {}; template <uint32 N> struct TInlineAllocator {}; template <uint32 N> struct TFixedAllocator {};
template <class T, class Alloc = FDefaultAllocator> struct TArray;
template <class T> struct Deref_ { using Type = T; }; template <class T> struct Deref_<T*> { using Type = T; };
template <class T> decltype(auto) DerefItem_(const T& X) { if constexpr (std::is_pointer_v<T>) return (*X); else return (X); }
template <class P, class T> constexpr bool Pred_ = std::is_invocable_r_v<bool, P, T>;
/** Sorts like Unreal: pointers are compared by what they point to. Equal ones keep their order, which Unreal doesn't promise. */
template <class T, class P> void SortItems_(T* A, int32 N, const P& Less)
{
	const auto L = [&](const T& X, const T& Y) { return bool(Less(DerefItem_(X), DerefItem_(Y))); };
	if (N > 24) { std::stable_sort(A, A + N, L); return; }
	for (int32 i = 1; i < N; ++i) { if (!L(A[i], A[i - 1])) continue; T X(std::move(A[i])); int32 k = i; do { A[k] = std::move(A[k - 1]); --k; } while (k > 0 && L(X, A[k - 1])); A[k] = std::move(X); }
}

template <class T> struct TArray_
{
protected:
	T* P = nullptr; int32 N = 0, Cap = 0;
	TArray_() {} ~TArray_() { Clear_(); std::free(static_cast<void*>(const_cast<std::remove_const_t<T>*>(P))); }
	TArray_(const TArray_&) = delete; TArray_& operator=(const TArray_&) = delete;
	void Clear_() { if constexpr (!std::is_trivially_destructible_v<T>) for (int32 i = 0; i < N; ++i) P[i].~T(); N = 0; }
	void Grow_(int32 Want)
	{
		if (Want <= Cap) return;
		int32 C = Want; if (Want > 4) C = Want + 3 * Want / 8 + 16; else if (Want < 4) C = 4;
		Move_(C);
	}
	void Move_(int32 C)
	{
		if (C == Cap) return;
		if constexpr (std::is_trivially_copyable_v<T>) { P = static_cast<T*>(std::realloc(static_cast<void*>(P), size_t(C ? C : 1) * sizeof(T))); }
		else { T* Q = static_cast<T*>(std::malloc(size_t(C ? C : 1) * sizeof(T))); for (int32 i = 0; i < N; ++i) { ::new ((void*)(Q + i)) T(std::move(P[i])); P[i].~T(); } std::free(static_cast<void*>(P)); P = Q; }
		Cap = C;
	}
	void Copy_(const T* From, int32 Count) { Clear_(); Grow_(Count); for (int32 i = 0; i < Count; ++i) ::new ((void*)(P + i)) T(From[i]); N = Count; }
	void Steal_(TArray_& O) { std::swap(P, O.P); std::swap(N, O.N); std::swap(Cap, O.Cap); O.Clear_(); }
	void At_(int32 i) const { if (__builtin_expect(uint32(i) >= uint32(N), 0)) HarnessFail("array index out of range", __FILE__, __LINE__); }
	void Cut_(int32 C) { for (int32 i = C; i < N; ++i) P[i].~T(); N = C; }
	template <class Q> void Up_(int32 i, const Q& p) { while (i > 0) { const int32 u = (i - 1) / 2; if (!p(DerefItem_(P[i]), DerefItem_(P[u]))) break; ::Swap(P[i], P[u]); i = u; } }
	template <class Q> void Down_(int32 i, const Q& p) { for (;;) { int32 c = 2 * i + 1; if (c >= N) return; if (c + 1 < N && p(DerefItem_(P[c + 1]), DerefItem_(P[c]))) ++c; if (!p(DerefItem_(P[c]), DerefItem_(P[i]))) return; ::Swap(P[i], P[c]); i = c; } }

public:
	using ElementType = T;
	T& operator[](int32 i) { At_(i); return P[i]; } const T& operator[](int32 i) const { At_(i); return P[i]; }
	int32 Num() const { return N; } int32 Max() const { return Cap; } bool IsEmpty() const { return N == 0; } bool IsValidIndex(int32 i) const { return i >= 0 && i < N; }
	void Reset(int32 Want = 0) { Clear_(); Grow_(Want); } void Empty(int32 Want = 0) { Clear_(); if (Want > Cap || Want == 0) Move_(Want); } void Reserve(int32 Want) { if (Want > Cap) Move_(Want); } void Shrink() { Move_(N); }
	T* GetData() { return P; } const T* GetData() const { return P; } SIZE_T GetAllocatedSize() const { return size_t(Cap) * sizeof(T); }

	template <class... A> int32 Emplace(A&&... a) { if (N == Cap) { T X(std::forward<A>(a)...); Grow_(N + 1); ::new ((void*)(P + N)) T(std::move(X)); } else ::new ((void*)(P + N)) T(std::forward<A>(a)...); return N++; }
	template <class... A> T& Emplace_GetRef(A&&... a) { { const int32 At = Emplace(std::forward<A>(a)...); return P[At]; } }
	int32 Add(const T& X) { return Emplace(X); } int32 Add(T&& X) { return Emplace(std::move(X)); }
	int32 AddUnique(const T& X) { const int32 i = Find(X); return i != INDEX_NONE ? i : Add(X); } int32 AddUnique(T&& X) { const int32 i = Find(X); return i != INDEX_NONE ? i : Add(std::move(X)); }
	int32 AddDefaulted(int32 C = 1) { Grow_(N + C); for (int32 i = 0; i < C; ++i) ::new ((void*)(P + N + i)) T(); N += C; return N - C; }
	int32 AddZeroed(int32 C = 1) { Grow_(N + C); std::memset((void*)(P + N), 0, size_t(C) * sizeof(T)); N += C; return N - C; }
	int32 AddUninitialized(int32 C = 1) { if constexpr (std::is_trivially_default_constructible_v<T>) { Grow_(N + C); N += C; return N - C; } else return AddZeroed(C); }
	void Init(const T& X, int32 C) { const T Y(X); Clear_(); Grow_(C); for (int32 i = 0; i < C; ++i) Emplace(Y); }
	void SetNum(int32 C, EAllowShrinking = EAllowShrinking::Yes) { if (C > N) AddDefaulted(C - N); else Cut_(C); }
	void SetNumZeroed(int32 C, EAllowShrinking = EAllowShrinking::Yes) { if (C > N) AddZeroed(C - N); else Cut_(C); }
	void SetNumUninitialized(int32 C, EAllowShrinking = EAllowShrinking::Yes) { if (C > N) AddUninitialized(C - N); else Cut_(C); }
	T& Add_GetRef(const T& X) { { const int32 At = Emplace(X); return P[At]; } } T& Add_GetRef(T&& X) { { const int32 At = Emplace(std::move(X)); return P[At]; } } T& AddDefaulted_GetRef() { { const int32 At = AddDefaulted(); return P[At]; } } T& AddZeroed_GetRef() { { const int32 At = AddZeroed(); return P[At]; } }
	T& Last(int32 k = 0) { At_(N - 1 - k); return P[N - 1 - k]; } const T& Last(int32 k = 0) const { At_(N - 1 - k); return P[N - 1 - k]; } T& Top() { return Last(); }
	T Pop(EAllowShrinking = EAllowShrinking::Yes) { At_(N - 1); T X(std::move(P[N - 1])); P[--N].~T(); return X; } void Push(const T& X) { Emplace(X); } void Push(T&& X) { Emplace(std::move(X)); }

	void RemoveAt(int32 i) { RemoveAt(i, 1); } void RemoveAt(int32 i, EAllowShrinking) { RemoveAt(i, 1); }
	void RemoveAt(int32 i, int32 C, EAllowShrinking = EAllowShrinking::Yes) { if (C <= 0) return; At_(i); At_(i + C - 1); for (int32 k = i; k + C < N; ++k) P[k] = std::move(P[k + C]); Cut_(N - C); }
	void RemoveAtSwap(int32 i) { RemoveAtSwap(i, 1); } void RemoveAtSwap(int32 i, EAllowShrinking) { RemoveAtSwap(i, 1); }
	void RemoveAtSwap(int32 i, int32 C, EAllowShrinking = EAllowShrinking::Yes) { if (C <= 0) return; At_(i); At_(i + C - 1); const int32 After = N - (i + C), Take = After < C ? After : C; for (int32 k = 0; k < Take; ++k) P[i + k] = std::move(P[N - Take + k]); Cut_(N - C); }
	template <class Q> int32 RemoveAll(const Q& p) { static_assert(::Pred_<const Q&, const T&>); int32 k = 0; while (k < N && !p(P[k])) ++k; int32 To = k; for (; k < N; ++k) if (!p(P[k])) P[To++] = std::move(P[k]); const int32 Gone = N - To; Cut_(To); return Gone; }
	template <class Q> int32 RemoveAllSwap(const Q& p, EAllowShrinking = EAllowShrinking::Yes) { static_assert(::Pred_<const Q&, const T&>); const int32 Was = N; for (int32 i = 0; i < N;) if (p(P[i])) RemoveAtSwap(i); else ++i; return Was - N; }
	int32 Remove(const T& X) { const T Y(X); return RemoveAll([&](const T& Z) { return Z == Y; }); } int32 RemoveSwap(const T& X, EAllowShrinking = EAllowShrinking::Yes) { const T Y(X); return RemoveAllSwap([&](const T& Z) { return Z == Y; }); }
	int32 RemoveSingle(const T& X) { const int32 i = Find(X); if (i == INDEX_NONE) return 0; RemoveAt(i); return 1; } int32 RemoveSingleSwap(const T& X, EAllowShrinking = EAllowShrinking::Yes) { const int32 i = Find(X); if (i == INDEX_NONE) return 0; RemoveAtSwap(i); return 1; }

	int32 Find(const T& X) const { for (int32 i = 0; i < N; ++i) if (P[i] == X) return i; return INDEX_NONE; } bool Find(const T& X, int32& i) const { i = Find(X); return i != INDEX_NONE; }
	template <class K> bool Contains(const K& k) const { for (int32 i = 0; i < N; ++i) if (P[i] == k) return true; return false; } template <class K> int32 IndexOfByKey(const K& k) const { for (int32 i = 0; i < N; ++i) if (P[i] == k) return i; return INDEX_NONE; } int32 FindLast(const T& X) const { for (int32 i = N - 1; i >= 0; --i) if (P[i] == X) return i; return INDEX_NONE; }
	template <class K> const T* FindByKey(const K& k) const { const int32 i = IndexOfByKey(k); return i == INDEX_NONE ? nullptr : P + i; } template <class K> T* FindByKey(const K& k) { const int32 i = IndexOfByKey(k); return i == INDEX_NONE ? nullptr : P + i; }
	template <class Q> T* FindByPredicate(Q p) { static_assert(::Pred_<Q, T&>); for (int32 i = 0; i < N; ++i) if (p(P[i])) return P + i; return nullptr; }
	template <class Q> const T* FindByPredicate(Q p) const { static_assert(::Pred_<Q, const T&>); for (int32 i = 0; i < N; ++i) if (p(P[i])) return P + i; return nullptr; }
	template <class Q> int32 IndexOfByPredicate(Q p) const { static_assert(::Pred_<Q, const T&>); for (int32 i = 0; i < N; ++i) if (p(P[i])) return i; return INDEX_NONE; }
	template <class Q> bool ContainsByPredicate(Q p) const { return IndexOfByPredicate(p) != INDEX_NONE; }
	template <class Q> int32 FindLastByPredicate(Q p) const { static_assert(::Pred_<Q, const T&>); for (int32 i = N - 1; i >= 0; --i) if (p(P[i])) return i; return INDEX_NONE; }
	template <class Q> TArray<T> FilterByPredicate(Q p) const { static_assert(::Pred_<Q, const T&>); TArray<T> R; for (int32 i = 0; i < N; ++i) if (p(P[i])) R.Add(P[i]); return R; }

	template <class C> void Append(const C& c) requires requires { c.GetData(); } { const int32 Count = int32(c.Num()); Grow_(N + Count); auto* From = c.GetData(); for (int32 i = 0; i < Count; ++i) ::new ((void*)(P + N + i)) T(From[i]); N += Count; }
	void Append(TArray_&& O) { Grow_(N + O.N); for (int32 i = 0; i < O.N; ++i) ::new ((void*)(P + N + i)) T(std::move(O.P[i])); N += O.N; O.Clear_(); }
	void Append(std::initializer_list<T> L) { Append(L.begin(), int32(L.size())); } void Append(const T* From, int32 Count) { Grow_(N + Count); for (int32 i = 0; i < Count; ++i) ::new ((void*)(P + N + i)) T(From[i]); N += Count; }
	int32 Insert(const T& X, int32 At) { T Y(X); return Insert(std::move(Y), At); }
	int32 Insert(T&& X, int32 At) { check(At >= 0 && At <= N); T Y(std::move(X)); Grow_(N + 1); if (At == N) ::new ((void*)(P + N)) T(std::move(Y)); else { ::new ((void*)(P + N)) T(std::move(P[N - 1])); for (int32 k = N - 1; k > At; --k) P[k] = std::move(P[k - 1]); P[At] = std::move(Y); } ++N; return At; }
	int32 Insert(const TArray_& O, int32 At) { for (int32 i = 0; i < O.N; ++i) Insert(O.P[i], At + i); return At; }

	void Sort() { SortItems_(P, N, [](const auto& A, const auto& B) { return A < B; }); } template <class Q> void Sort(const Q& p) { SortItems_(P, N, p); } template <class Q> void StableSort(const Q& p) { SortItems_(P, N, p); }
	template <class Q> void Heapify(const Q& p) { for (int32 i = (N - 2) / 2; i >= 0; --i) Down_(i, p); }
	template <class Q> int32 HeapPush(const T& X, const Q& p) { Emplace(X); Up_(N - 1, p); return N - 1; } int32 HeapPush(const T& X) { return HeapPush(X, [](const auto& A, const auto& B) { return A < B; }); }
	template <class Q> void HeapPop(T& Out, const Q& p, EAllowShrinking = EAllowShrinking::Yes) { At_(0); Out = std::move(P[0]); RemoveAtSwap(0); if (N) Down_(0, p); } void HeapPop(T& Out, EAllowShrinking = EAllowShrinking::Yes) { HeapPop(Out, [](const auto& A, const auto& B) { return A < B; }); }
	void Swap(int32 A, int32 B) { At_(A); At_(B); if (A != B) ::Swap(P[A], P[B]); } void SwapMemory(int32 A, int32 B) { Swap(A, B); }
	T* begin() { return P; } T* end() { return P + N; } const T* begin() const { return P; } const T* end() const { return P + N; }
	bool operator==(const TArray_& O) const { if (N != O.N) return false; for (int32 i = 0; i < N; ++i) if (!(P[i] == O.P[i])) return false; return true; }
};

template <class T> struct TArrayView;
template <class T, class Alloc> struct TArray : TArray_<T>
{
	TArray() {} TArray(const TArray& O) { this->Copy_(O.GetData(), O.Num()); } TArray(TArray&& O) { this->Steal_(O); } TArray(std::initializer_list<T> L) { this->Copy_(L.begin(), int32(L.size())); } TArray(const T* From, int32 C) { this->Copy_(From, C); }
	template <class A2> requires (!std::is_same_v<A2, Alloc>) TArray(const TArray<T, A2>& O) { this->Copy_(O.GetData(), O.Num()); }
	template <class U, class A2> requires (!std::is_same_v<U, T> && std::is_constructible_v<T, U>) explicit TArray(const TArray<U, A2>& O) { this->Grow_(O.Num()); for (const U& X : O) this->Emplace(X); }
	explicit TArray(const TArrayView<const T>& V) { this->Copy_(V.GetData(), V.Num()); }
	TArray& operator=(const TArray& O) { if (this != &O) this->Copy_(O.GetData(), O.Num()); return *this; } TArray& operator=(TArray&& O) { if (this != &O) this->Steal_(O); return *this; } TArray& operator=(std::initializer_list<T> L) { this->Copy_(L.begin(), int32(L.size())); return *this; }
	template <class A2> requires (!std::is_same_v<A2, Alloc>) TArray& operator=(const TArray<T, A2>& O) { this->Copy_(O.GetData(), O.Num()); return *this; }
	TArray& operator+=(const TArray& O) { this->Append(O); return *this; }
};
template <class T> struct HasHash_<TArray<T>> : std::false_type {};

template <class E, class C> concept ArrLike_ = requires(C& c) { c.GetData(); c.Num(); } && std::is_convertible_v<decltype(std::declval<C&>().GetData()), E*>;
template <class T> struct TArrayView
{
private:
	T* P = nullptr; int32 N = 0;
public:
	using ElementType = T;
	TArrayView() {} TArrayView(T* p, int32 n) : P(p), N(n) {} template <size_t C> TArrayView(T (&A)[C]) : P(A), N(int32(C)) {} template <class C> requires (!std::is_same_v<std::decay_t<C>, TArrayView> && ArrLike_<T, C>) TArrayView(C&& c) : P(c.GetData()), N(int32(c.Num())) {}
	TArrayView(std::initializer_list<std::remove_const_t<T>> L) requires std::is_const_v<T> : P(L.begin()), N(int32(L.size())) {}
	int32 Num() const { return N; } bool IsEmpty() const { return N == 0; } bool IsValidIndex(int32 i) const { return i >= 0 && i < N; } T& operator[](int32 i) const { check(i >= 0 && i < N); return P[i]; } T* GetData() const { return P; } T* begin() const { return P; } T* end() const { return P + N; }
	TArrayView Slice(int32 At, int32 C) const { check(At >= 0 && C >= 0 && At + C <= N); return TArrayView(P + At, C); } TArrayView Left(int32 C) const { return TArrayView(P, C < N ? C : N); } TArrayView Right(int32 C) const { C = C < N ? C : N; return TArrayView(P + N - C, C); } T& Last(int32 k = 0) const { return (*this)[N - 1 - k]; }
	int32 Find(const T& X) const { for (int32 i = 0; i < N; ++i) if (P[i] == X) return i; return INDEX_NONE; } bool Find(const T& X, int32& i) const { i = Find(X); return i != INDEX_NONE; } template <class K> bool Contains(const K& k) const { for (int32 i = 0; i < N; ++i) if (P[i] == k) return true; return false; }
	template <class Q> int32 IndexOfByPredicate(Q p) const { for (int32 i = 0; i < N; ++i) if (p(P[i])) return i; return INDEX_NONE; } template <class Q> bool ContainsByPredicate(Q p) const { return IndexOfByPredicate(p) != INDEX_NONE; } template <class Q> T* FindByPredicate(Q p) const { const int32 i = IndexOfByPredicate(p); return i == INDEX_NONE ? nullptr : P + i; }
};
template <class T> using TConstArrayView = TArrayView<const T>;
template <class T> using TArray64 = TArray<T>; template <class T> using TArrayView64 = TArrayView<T>;
class FBitReference { bool& V_; public: explicit FBitReference(bool& v) : V_(v) {} operator bool() const { return V_; } FBitReference& operator=(bool b) { V_ = b; return *this; } FBitReference& operator=(const FBitReference& O) { V_ = O.V_; return *this; } };
template <class A = FDefaultAllocator> struct TBitArray { private: TArray<bool> B; public: TBitArray() {} TBitArray(bool V, int32 N) { B.Init(V, N); } void Init(bool V, int32 N) { B.Init(V, N); } int32 Num() const { return B.Num(); } FBitReference operator[](int32 i) { return FBitReference(B[i]); } bool operator[](int32 i) const { return B[i]; } int32 Add(bool V) { return B.Add(V); } void Reset() { B.Reset(); } void Empty(int32 = 0) { B.Empty(); } int32 CountSetBits() const { int32 N = 0; for (const bool b : B) N += b; return N; } bool Contains(bool V) const { return B.Contains(V); } int32 Find(bool V) const { return B.Find(V); } };
template <class C> auto MakeArrayView(C&& c) -> TArrayView<std::remove_pointer_t<decltype(c.GetData())>> { return {c.GetData(), int32(c.Num())}; } template <class T> TArrayView<T> MakeArrayView(T* P, int32 N) { return {P, N}; } template <class T, size_t N> TArrayView<T> MakeArrayView(T (&A)[N]) { return {A, int32(N)}; } template <class T> TArrayView<const T> MakeArrayView(std::initializer_list<T> L) { return {L.begin(), int32(L.size())}; }

// ---- maps and sets: insertion order, and a removed place is filled by the next new one, as in Unreal
template <class E, class K, class GetK> struct TSparse_
{
	struct FSlot { alignas(E) unsigned char B[sizeof(E)]; int32 Next; uint32 Hash; bool bUsed; E& Get() { return *reinterpret_cast<E*>(B); } const E& Get() const { return *reinterpret_cast<const E*>(B); } };
	FSlot* S = nullptr; int32 Size = 0, Cap = 0, Count = 0, Free = -1; std::vector<int32> Buckets;
	TSparse_() {} TSparse_(const TSparse_& O) { Take_(O); } TSparse_(TSparse_&& O) { Steal_(O); } TSparse_& operator=(const TSparse_& O) { if (this != &O) { Clear(true); Take_(O); } return *this; } TSparse_& operator=(TSparse_&& O) { if (this != &O) { Clear(true); Steal_(O); } return *this; } ~TSparse_() { Clear(true); std::free(S); }
	void Take_(const TSparse_& O) { for (int32 i = 0; i < O.Size; ++i) if (O.S[i].bUsed) New(O.S[i].Hash, O.S[i].Get()); }
	void Steal_(TSparse_& O) { std::swap(S, O.S); std::swap(Size, O.Size); std::swap(Cap, O.Cap); std::swap(Count, O.Count); std::swap(Free, O.Free); std::swap(Buckets, O.Buckets); }
	void Clear(bool) { for (int32 i = 0; i < Size; ++i) if (S[i].bUsed) S[i].Get().~E(); Size = Count = 0; Free = -1; std::fill(Buckets.begin(), Buckets.end(), -1); }
	int32 Find(const K& Key) const { if (!Count) return -1; const uint32 H = GetTypeHash(Key); for (int32 i = Buckets[H & (Buckets.size() - 1)]; i >= 0; i = S[i].Next) if (S[i].Hash == H && GetK::Of(S[i].Get()) == Key) return i; return -1; }
	void Room(int32 Want) { if (Want <= Cap) return; int32 C = Cap ? Cap * 2 : 8; if (C < Want) C = Want; FSlot* Q = static_cast<FSlot*>(std::malloc(size_t(C) * sizeof(FSlot))); for (int32 i = 0; i < Size; ++i) { Q[i].Next = S[i].Next; Q[i].Hash = S[i].Hash; Q[i].bUsed = S[i].bUsed; if (S[i].bUsed) { ::new ((void*)Q[i].B) E(std::move(S[i].Get())); S[i].Get().~E(); } } std::free(S); S = Q; Cap = C; }
	void Rehash() { size_t B = 16; while (B < size_t(Count + 1) * 2) B *= 2; Buckets.assign(B, -1); for (int32 i = 0; i < Size; ++i) if (S[i].bUsed) { int32& H = Buckets[S[i].Hash & (B - 1)]; S[i].Next = H; H = i; } }
	template <class... A> int32 New(uint32 H, A&&... a)
	{
		int32 i; if (Free >= 0) { i = Free; ::new ((void*)S[i].B) E(std::forward<A>(a)...); Free = S[i].Next; } else { if (Size == Cap) { E X(std::forward<A>(a)...); Room(Size + 1); i = Size++; ::new ((void*)S[i].B) E(std::move(X)); } else { i = Size++; ::new ((void*)S[i].B) E(std::forward<A>(a)...); } }
		S[i].bUsed = true; S[i].Hash = H; ++Count; if (Buckets.size() < size_t(Count)) Rehash(); else { int32& B = Buckets[H & (Buckets.size() - 1)]; S[i].Next = B; B = i; } return i;
	}
	/** Looks the place up only afterwards, because making room may move everything. */ template <class... A> E& Made(uint32 H, A&&... a) { const int32 i = New(H, std::forward<A>(a)...); return S[i].Get(); }
	void RemoveAt(int32 i) { int32* L = &Buckets[S[i].Hash & (Buckets.size() - 1)]; while (*L != i) L = &S[*L].Next; *L = S[i].Next; S[i].Get().~E(); S[i].bUsed = false; S[i].Next = Free; Free = i; --Count; }
	int32 Next(int32 i) const { while (i < Size && !S[i].bUsed) ++i; return i; }
	template <class Q> void Order(const Q& Less) { std::vector<E> All; All.reserve(size_t(Count)); for (int32 i = 0; i < Size; ++i) if (S[i].bUsed) All.push_back(std::move(S[i].Get())); std::stable_sort(All.begin(), All.end(), Less); Clear(true); for (E& X : All) { const uint32 H = GetTypeHash(GetK::Of(X)); New(H, std::move(X)); } }
	template <class C, class V> struct TIter { C* M; int32 I; V& operator*() const { return M->S[I].Get(); } V* operator->() const { return &M->S[I].Get(); } TIter& operator++() { I = M->Next(I + 1); return *this; } bool operator!=(const TIter& O) const { return I < M->Size && I != O.I; } bool operator==(const TIter& O) const { return !(*this != O); } };
};

template <class K, class V> struct TPair
{
	using KeyType = K; using ValueType = V; K Key; V Value;
	TPair() : Key(), Value() {} TPair(const TPair&) = default; TPair(TPair&&) = default; template <class A, class B> requires (std::is_constructible_v<K, A&&> && std::is_constructible_v<V, B&&>) TPair(A&& a, B&& b) : Key(std::forward<A>(a)), Value(std::forward<B>(b)) {} TPair& operator=(const TPair&) = default; TPair& operator=(TPair&&) = default;
	bool operator==(const TPair& O) const { return Key == O.Key && Value == O.Value; } template <int32 I> auto& Get() { if constexpr (I == 0) return Key; else return Value; } template <int32 I> const auto& Get() const { if constexpr (I == 0) return Key; else return Value; }
};
template <class K, class V> uint32 GetTypeHash(const TPair<K, V>& P) { return HashCombine(GetTypeHash(P.Key), GetTypeHash(P.Value)); }

template <class K, class V> struct TMapInit_ { K Key; V Value; TMapInit_(const K& k, const V& v) : Key(k), Value(v) {} TMapInit_(const TPair<K, V>& P) : Key(P.Key), Value(P.Value) {} };
template <class K, class V> struct TMap
{
private:
	static_assert(sizeof(K) > 0); using FPair_ = TPair<K, V>; struct Of_ { static const K& Of(const FPair_& P) { return P.Key; } }; using FBase = TSparse_<FPair_, K, Of_>; FBase M;
	template <class W> V& Put_(const K& k, W&& v) { const int32 i = M.Find(k); if (i >= 0) { M.S[i].Get().Value = std::forward<W>(v); return M.S[i].Get().Value; } return M.Made(GetTypeHash(k), k, std::forward<W>(v)).Value; }
	template <class C, class E, class W> struct TIt_ { private: C* M; int32 I; friend struct TMap; TIt_(C* m, int32 i) : M(m), I(i) {} public: explicit operator bool() const { return I < M->Size; } TIt_& operator++() { I = M->Next(I + 1); return *this; } const K& Key() const { return M->S[I].Get().Key; } W& Value() const { return M->S[I].Get().Value; } void RemoveCurrent() { M->RemoveAt(I); } E& operator*() const { return M->S[I].Get(); } E* operator->() const { return &M->S[I].Get(); } };
public:
	using KeyType = K; using ValueType = V;
	using TIterator = TIt_<FBase, FPair_, V>; using TConstIterator = TIt_<const FBase, const FPair_, const V>;
	TMap() {} TMap(std::initializer_list<TMapInit_<K, V>> L) { for (const auto& P : L) Add(P.Key, P.Value); } TMap& operator=(std::initializer_list<TMapInit_<K, V>> L) { Reset(); for (const auto& P : L) Add(P.Key, P.Value); return *this; } TMap(const TMap&) = default; TMap(TMap&&) = default; TMap& operator=(const TMap&) = default; TMap& operator=(TMap&&) = default;
	TIterator CreateIterator() { return {&M, M.Next(0)}; } TConstIterator CreateConstIterator() const { return {&M, M.Next(0)}; }
	int32 Remove(const K& k) { const int32 i = M.Find(k); if (i < 0) return 0; M.RemoveAt(i); return 1; } bool RemoveAndCopyValue(const K& k, V& Out) { const int32 i = M.Find(k); if (i < 0) return false; Out = std::move(M.S[i].Get().Value); M.RemoveAt(i); return true; } V FindAndRemoveChecked(const K& k) { V X; check(RemoveAndCopyValue(k, X)); return X; }
	V& Add(const K& k, const V& v) { return Put_(k, v); } V& Add(const K& k, V&& v) { return Put_(k, std::move(v)); } V& Add(const K& k) { return Put_(k, V()); } template <class... A> V& Emplace(const K& k, A&&... a) { return Put_(k, V(std::forward<A>(a)...)); }
	V& FindOrAdd(const K& k) { const int32 i = M.Find(k); return i >= 0 ? M.S[i].Get().Value : M.Made(GetTypeHash(k), k, V()).Value; } V& FindOrAdd(const K& k, const V& v) { const int32 i = M.Find(k); return i >= 0 ? M.S[i].Get().Value : M.Made(GetTypeHash(k), k, v).Value; }
	V* Find(const K& k) { const int32 i = M.Find(k); return i >= 0 ? &M.S[i].Get().Value : nullptr; } const V* Find(const K& k) const { const int32 i = M.Find(k); return i >= 0 ? &M.S[i].Get().Value : nullptr; } V& FindChecked(const K& k) { V* X = Find(k); check(X); return *X; } const V& FindChecked(const K& k) const { const V* X = Find(k); check(X); return *X; } V FindRef(const K& k) const { const V* X = Find(k); return X ? *X : V(); } V FindRef(const K& k, const V& d) const { const V* X = Find(k); return X ? *X : d; }
	const K* FindKey(const V& v) const { for (const auto& P : *this) if (P.Value == v) return &P.Key; return nullptr; } bool Contains(const K& k) const { return M.Find(k) >= 0; } void Reset() { M.Clear(false); } void Empty(int32 = 0) { M.Clear(true); } void Reserve(int32 C) { M.Room(C); } int32 Num() const { return M.Count; } bool IsEmpty() const { return M.Count == 0; } V& operator[](const K& k) { return FindChecked(k); } const V& operator[](const K& k) const { return FindChecked(k); }
	int32 GetKeys(TArray<K>& Out) const { Out.Reset(); for (const auto& P : *this) Out.Add(P.Key); return Out.Num(); } template <class A> void GenerateKeyArray(A& Out) const { Out.Reset(); for (const auto& P : *this) Out.Add(P.Key); } template <class A> void GenerateValueArray(A& Out) const { Out.Reset(); for (const auto& P : *this) Out.Add(P.Value); }
	template <class Q> void KeySort(const Q& p) { M.Order([&](const FPair_& A, const FPair_& B) { return bool(p(DerefItem_(A.Key), DerefItem_(B.Key))); }); } template <class Q> void ValueSort(const Q& p) { M.Order([&](const FPair_& A, const FPair_& B) { return bool(p(DerefItem_(A.Value), DerefItem_(B.Value))); }); } template <class Q> void KeyStableSort(const Q& p) { KeySort(p); } template <class Q> void ValueStableSort(const Q& p) { ValueSort(p); }
	void Append(const TMap& O) { for (const auto& P : O) Add(P.Key, P.Value); }
	auto begin() { return typename FBase::template TIter<FBase, FPair_>{&M, M.Next(0)}; } auto end() { return typename FBase::template TIter<FBase, FPair_>{&M, M.Size}; } auto begin() const { return typename FBase::template TIter<const FBase, const FPair_>{&M, M.Next(0)}; } auto end() const { return typename FBase::template TIter<const FBase, const FPair_>{&M, M.Size}; }
};
/** Several values under one key. */
template <class K, class V> struct TMultiMap
{
private:
	TMap<K, TArray<V>> Lists;
public:
	void Add(const K& k, const V& v) { Lists.FindOrAdd(k).Add(v); } void Reset() { Lists.Reset(); } void Empty() { Lists.Reset(); } bool Contains(const K& k) const { return Lists.Contains(k); }
	template <class A> void MultiFind(const K& k, TArray<V, A>& Out) const { if (const TArray<V>* L = Lists.Find(k)) Out.Append(*L); }
};
template <class T> struct TSet
{
private:
	struct Of_ { static const T& Of(const T& X) { return X; } }; using FBase = TSparse_<T, T, Of_>; FBase M;
	struct TIt_ { private: FBase* M; int32 I; friend struct TSet; TIt_(FBase* m, int32 i) : M(m), I(i) {} public: explicit operator bool() const { return I < M->Size; } TIt_& operator++() { I = M->Next(I + 1); return *this; } const T& operator*() const { return M->S[I].Get(); } const T* operator->() const { return &M->S[I].Get(); } void RemoveCurrent() { M->RemoveAt(I); } };
public:
	using ElementType = T; using TIterator = TIt_;
	TSet() {} TSet(std::initializer_list<T> L) { for (const T& X : L) Add(X); } explicit TSet(const TArray<T>& A) { Append(A); }
	TIterator CreateIterator() { return {&M, M.Next(0)}; }
	bool Contains(const T& X) const { return M.Find(X) >= 0; } const T* Find(const T& X) const { const int32 i = M.Find(X); return i >= 0 ? &M.S[i].Get() : nullptr; } void Add(const T& X) { Add(X, nullptr); } void Add(const T& X, bool* bWas) { const int32 i = M.Find(X); if (bWas) *bWas = i >= 0; if (i >= 0) M.S[i].Get() = X; else M.New(GetTypeHash(X), X); }
	int32 Remove(const T& X) { const int32 i = M.Find(X); if (i < 0) return 0; M.RemoveAt(i); return 1; } void Reset() { M.Clear(false); } void Empty(int32 = 0) { M.Clear(true); } void Reserve(int32 C) { M.Room(C); } int32 Num() const { return M.Count; } bool IsEmpty() const { return M.Count == 0; }
	TArray<T> Array() const { TArray<T> A; A.Reserve(Num()); for (const T& X : *this) A.Add(X); return A; } void Append(const TArray<T>& A) { for (const T& X : A) Add(X); } void Append(const TSet& A) { for (const T& X : A) Add(X); }
	auto begin() const { return typename FBase::template TIter<const FBase, const T>{&M, M.Next(0)}; } auto end() const { return typename FBase::template TIter<const FBase, const T>{&M, M.Size}; }
};
struct FNullOpt_ {}; inline constexpr FNullOpt_ NullOpt{};
template <class T> struct TOptional
{
private:
	std::unique_ptr<T> P;
public:
	TOptional() {} TOptional(FNullOpt_) {} TOptional(const T& X) : P(new T(X)) {} TOptional(T&& X) : P(new T(std::move(X))) {} TOptional(const TOptional& O) : P(O.P ? new T(*O.P) : nullptr) {} TOptional(TOptional&&) = default; TOptional& operator=(const TOptional& O) { P.reset(O.P ? new T(*O.P) : nullptr); return *this; } TOptional& operator=(TOptional&&) = default;
	bool IsSet() const { return bool(P); } explicit operator bool() const { return bool(P); } T& operator*() { check(P); return *P; } const T& operator*() const { check(P); return *P; } T* operator->() { check(P); return P.get(); } const T* operator->() const { check(P); return P.get(); } T& GetValue() { check(P); return *P; } const T& GetValue() const { check(P); return *P; } T Get(const T& D) const { return P ? *P : D; } void Reset() { P.reset(); } template <class... A> T& Emplace(A&&... a) { P.reset(new T(std::forward<A>(a)...)); return *P; } T* GetPtrOrNull() { return P.get(); } const T* GetPtrOrNull() const { return P.get(); }
};
template <class T> struct TGuardValue { T& Ref; T Was; TGuardValue(T& R, const Same_<T>& New) : Ref(R), Was(R) { R = New; } ~TGuardValue() { Ref = Was; } };
template <class T> struct TNumericLimits { static constexpr T Max() { return std::numeric_limits<T>::max(); } static constexpr T Min() { return std::numeric_limits<T>::min(); } static constexpr T Lowest() { return std::numeric_limits<T>::lowest(); } };
template <class T> struct TSpscQueue { private: TArray<T> Q; public: bool Enqueue(const T& X) { Q.Add(X); return true; } bool Dequeue(T& Out) { if (Q.IsEmpty()) return false; Out = Q[0]; Q.RemoveAt(0); return true; } TOptional<T> Dequeue() { T X; return Dequeue(X) ? TOptional<T>(X) : TOptional<T>(); } };

// ---- names and strings
struct FNumberFormattingOptions; struct FLinearColor; struct FColor;
namespace ESearchCase { enum Type { CaseSensitive, IgnoreCase }; }
namespace ESearchDir { enum Type { FromStart, FromEnd }; }
class FString; class FStringView; class FText;
namespace UE { template <typename CharType> class TSharedString; using FSharedString = TSharedString<TCHAR>; }
/** Names compare without looking at upper and lower case, like in Unreal. They keep the way they were first written. */
class FName
{
	int32 I = 0;
	friend uint32 GetTypeHash(const FName&);
public:
	FName() {} FName(EName) {} FName(const ANSICHAR*, EFindName = FNAME_Add); FName(const TCHAR*, EFindName = FNAME_Add); FName(const TCHAR*, int32 Number); FName(const ANSICHAR*, int32 Number); FName(int32 Len, const TCHAR*, EFindName = FNAME_Add); explicit FName(FStringView, EFindName = FNAME_Add);
	bool operator==(const FName& O) const { return I == O.I; } bool operator==(EName) const { return I == 0; } bool IsNone() const { return I == 0; } bool IsValid() const { return true; }
	FString ToString() const; void ToString(FString&) const; void AppendString(FString&) const; int32 GetNumber() const; int32 Compare(const FName&) const; bool LexicalLess(const FName& O) const { return Compare(O) < 0; } bool FastLess(const FName& O) const { return I < O.I; } static FString NameToDisplayString(const FString&, const bool); uint32 GetStringLength() const;
};
bool operator<(FName, FName) = delete; bool operator>(FName, FName) = delete; bool operator<=(FName, FName) = delete; bool operator>=(FName, FName) = delete;
struct FNameLexicalLess { bool operator()(const FName& A, const FName& B) const { return A.LexicalLess(B); } };
inline uint32 GetTypeHash(const FName& N) { return uint32(N.I) * 2654435761u; }

// format strings are checked while compiling, like UE_VALIDATE_FORMAT_STRINGS does
template <class T> consteval int FmtKind_() { using D = std::decay_t<T>; if constexpr (std::is_same_v<D, const TCHAR*> || std::is_same_v<D, TCHAR*>) return 's'; else if constexpr (std::is_same_v<D, const char*> || std::is_same_v<D, char*>) return 'h'; else if constexpr (std::is_same_v<D, bool>) return 'i'; else if constexpr (std::is_enum_v<D>) return sizeof(D) == 8 ? 'l' : 'i'; else if constexpr (std::is_integral_v<D>) return sizeof(D) == 8 ? 'l' : 'i'; else if constexpr (std::is_floating_point_v<D>) return 'f'; else if constexpr (std::is_pointer_v<D>) return 'p'; else return 0; }
void WrongFormat_WrongNumberOfArguments(); void WrongFormat_StringNeedsTCHAR(); void WrongFormat_NeedsFloat(); void WrongFormat_NeedsInt(); void WrongFormat_Needs64Bit(); void WrongFormat_Unknown(); void WrongFormat_64BitWithout_ll();
template <class... A> struct TFmt_
{
	const TCHAR* S;
	template <size_t N> consteval TFmt_(const TCHAR (&T)[N]) : S(T)
	{
		constexpr int K[sizeof...(A) + 1] = { FmtKind_<A>()..., 0 }; size_t n = 0;
		for (size_t i = 0; i + 1 < N; ++i)
		{
			if (T[i] != u'%') continue; ++i; if (T[i] == u'%') continue; while (T[i] == u'-' || T[i] == u'+' || T[i] == u' ' || T[i] == u'0' || T[i] == u'#') ++i;
			if (T[i] == u'*') { if (n >= sizeof...(A)) WrongFormat_WrongNumberOfArguments(); if (K[n] != 'i') WrongFormat_NeedsInt(); ++n; ++i; } while (T[i] >= u'0' && T[i] <= u'9') ++i; if (T[i] == u'.') { ++i; if (T[i] == u'*') { if (n >= sizeof...(A)) WrongFormat_WrongNumberOfArguments(); if (K[n] != 'i') WrongFormat_NeedsInt(); ++n; ++i; } while (T[i] >= u'0' && T[i] <= u'9') ++i; }
			bool L = false, H = false; while (T[i] == u'l' || T[i] == u'h' || T[i] == u'z' || T[i] == u't') { if (T[i] == u'l' && T[i+1] == u'l') { L = true; ++i; } else if (T[i] == u'h') H = true; else if (T[i] == u'z' || T[i] == u't') L = true; ++i; }
			if (n >= sizeof...(A)) WrongFormat_WrongNumberOfArguments(); const int k = K[n++]; const TCHAR c = T[i];
			if (c == u's') { if (H ? k != 'h' : k != 's') WrongFormat_StringNeedsTCHAR(); } else if (c == u'd' || c == u'i' || c == u'u' || c == u'x' || c == u'X' || c == u'c') { if (k == 'l') { if (!L) WrongFormat_64BitWithout_ll(); } else if (k == 'i') { if (L) WrongFormat_Needs64Bit(); } else WrongFormat_NeedsInt(); } else if (c == u'f' || c == u'g' || c == u'e' || c == u'F' || c == u'G') { if (k != 'f') WrongFormat_NeedsFloat(); } else if (c == u'p') { if (k != 'p') WrongFormat_NeedsInt(); } else WrongFormat_Unknown();
		}
		if (n != sizeof...(A)) WrongFormat_WrongNumberOfArguments();
	}
};
template <class... A> using TFmt = TFmt_<Same_<std::decay_t<A>>...>;
struct FArg_ { int Kind; union { int64 I; double F; const void* P; }; };
template <class T> FArg_ MakeArg_(T X) { FArg_ A; A.Kind = FmtKind_<T>(); if constexpr (std::is_floating_point_v<T>) A.F = double(X); else if constexpr (std::is_pointer_v<T>) A.P = (const void*)X; else if constexpr (std::is_enum_v<T>) A.I = int64(X); else if constexpr (std::is_unsigned_v<T>) A.I = int64(uint64(X)); else A.I = int64(X); return A; }
void Format_(std::u16string& Out, const TCHAR* Fmt, const FArg_* Args);

struct FChar { static bool IsDigit(TCHAR c) { return c >= u'0' && c <= u'9'; } static bool IsUpper(TCHAR c) { return c >= u'A' && c <= u'Z'; } static bool IsLower(TCHAR c) { return c >= u'a' && c <= u'z'; } static bool IsAlpha(TCHAR c) { return IsUpper(c) || IsLower(c); } static bool IsAlnum(TCHAR c) { return IsAlpha(c) || IsDigit(c); } static TCHAR ToLower(TCHAR c) { return IsUpper(c) ? TCHAR(c + 32) : c; } static TCHAR ToUpper(TCHAR c) { return IsLower(c) ? TCHAR(c - 32) : c; } static bool IsPrint(TCHAR c) { return c >= 32 && c != 127; } static bool IsWhitespace(TCHAR c) { return c == u' ' || (c >= 9 && c <= 13) || c == 0xA0; } };
std::string ToUtf8(const TCHAR* S, size_t N); inline std::string ToUtf8(const TCHAR* S) { return ToUtf8(S, std::char_traits<char16_t>::length(S)); } std::u16string FromUtf8(const char* S, size_t N);
struct FTCHARToUTF8 { std::string B; explicit FTCHARToUTF8(const TCHAR* S) : B(ToUtf8(S)) {} const char* Get() const { return B.c_str(); } int32 Length() const { return int32(B.size()); } };
/** A name that nobody else has. */
enum class EGuidFormats { Digits, DigitsWithHyphens };
struct FGuid
{
	uint32 A = 0, B = 0, C = 0, D = 0;
	static FGuid NewGuid() { FGuid G; if (FILE* F = fopen("/dev/urandom", "rb")) { if (fread(&G, sizeof(G), 1, F) != 1) G.A = 1; fclose(F); } return G; }
	FString ToString(EGuidFormats = EGuidFormats::Digits) const { return FString::Printf(TEXT("%08X%08X%08X%08X"), A, B, C, D); }
};
struct FCStringAnsi { static int32 Strcmp(const ANSICHAR* A, const ANSICHAR* B) { return std::strcmp(A, B); } };
struct FCString { static bool IsNumeric(const TCHAR* s); static unsigned long long Strtoui64(const TCHAR* s, TCHAR**, int b) { return std::strtoull(ToUtf8(s).c_str(), nullptr, b); } static double Atod(const TCHAR* s) { return std::atof(ToUtf8(s).c_str()); } static float Atof(const TCHAR* s) { return float(Atod(s)); } static int32 Atoi(const TCHAR* s) { return int32(std::atoi(ToUtf8(s).c_str())); } static int64 Atoi64(const TCHAR* s) { return std::atoll(ToUtf8(s).c_str()); } static int32 Strcmp(const TCHAR* a, const TCHAR* b) { while (*a && *a == *b) ++a, ++b; return int32(*a) - int32(*b); } static int32 Stricmp(const TCHAR* a, const TCHAR* b) { while (*a && FChar::ToLower(*a) == FChar::ToLower(*b)) ++a, ++b; return int32(FChar::ToLower(*a)) - int32(FChar::ToLower(*b)); } static int32 Strlen(const TCHAR* s) { return int32(std::char_traits<char16_t>::length(s)); } static int32 Strncmp(const TCHAR* a, const TCHAR* b, size_t n) { for (; n; --n, ++a, ++b) if (*a != *b || !*a) return int32(*a) - int32(*b); return 0; } static TCHAR* Strncpy(TCHAR* To, const TCHAR* From, size_t n) { size_t i = 0; for (; i + 1 < n && From[i]; ++i) To[i] = From[i]; if (n) To[i] = 0; return To; } static int32 Strnicmp(const TCHAR* a, const TCHAR* b, size_t n) { for (; n; --n, ++a, ++b) if (FChar::ToLower(*a) != FChar::ToLower(*b) || !*a) return int32(FChar::ToLower(*a)) - int32(FChar::ToLower(*b)); return 0; } static const TCHAR* Stristr(const TCHAR* a, const TCHAR* b) { const size_t n = std::char_traits<char16_t>::length(b); for (; *a; ++a) { size_t i = 0; while (i < n && a[i] && FChar::ToLower(a[i]) == FChar::ToLower(b[i])) ++i; if (i == n) return a; } return nullptr; } static const TCHAR* Strstr(const TCHAR* a, const TCHAR* b) { const size_t p = std::u16string_view(a).find(b); return p == std::u16string_view::npos ? nullptr : a + p; } };

class FString
{
	std::u16string S;
	explicit FString(std::u16string&& s) : S(std::move(s)) {}
	friend class FName; friend struct FFileHelper; friend class FCsvParser; friend class FJsonValue; friend class FConfigCacheIni; friend class FStringView;
	friend FString operator+(const FString&, const FString&); friend FString operator+(const FString&, const TCHAR*); friend FString operator+(const TCHAR*, const FString&); friend FString operator+(const FString&, TCHAR); friend FString operator+(const FString&, FStringView); friend FString operator+(FStringView, const FString&);
	friend uint32 GetTypeHash(const FString&); friend std::u16string& FStringRaw_(FString&); friend const std::u16string& FStringRaw_(const FString&); friend FString FStringFromU16_(std::u16string&&);
public:
	FString() {} FString(const TCHAR* s) : S(s ? s : u"") {} FString(const ANSICHAR* s) : S(s ? FromUtf8(s, std::strlen(s)) : std::u16string()) {} FString(const FString&) = default; FString(FString&&) = default;
	explicit FString(FStringView V); explicit FString(const UE::FSharedString& V);
	static FString ConstructFromPtrSize(const TCHAR* s, int32 N) { return FString(N > 0 && s ? std::u16string(s, size_t(N)) : std::u16string()); }
	FString& operator=(const FString&) = default; FString& operator=(FString&&) = default; FString& operator=(const TCHAR* s) { S = s ? s : u""; return *this; } FString& operator=(FStringView V); FString& operator=(const UE::FSharedString& V);
	TArrayView<TCHAR> GetCharArray() { return {S.data(), int32(S.size())}; } TArrayView<const TCHAR> GetCharArray() const { return {S.data(), int32(S.size())}; }
	template <class... A> static FString Printf(TFmt<A...> F, A... a) { FString R; const FArg_ V[sizeof...(A) + 1] = { MakeArg_(a)..., FArg_{} }; Format_(R.S, F.S, V); return R; }
	template <class... A> FString& Appendf(TFmt<A...> F, A... a) { const FArg_ V[sizeof...(A) + 1] = { MakeArg_(a)..., FArg_{} }; Format_(S, F.S, V); return *this; }
	static FString FromInt(int32 N) { return Printf(TEXT("%d"), N); } static FString SanitizeFloat(double, int32 MinDigits = 1); static FString Chr(TCHAR c) { return FString(std::u16string(1, c)); } static FString ChrN(int32 N, TCHAR c) { return FString(std::u16string(size_t(N), c)); }
	template <class R> static FString Join(const R& Items, const TCHAR* Sep) { FString Out; bool bFirst = true; for (const auto& X : Items) { if (!bFirst) Out += Sep; bFirst = false; Out += X; } return Out; }
	const TCHAR* operator*() const { return S.c_str(); } TCHAR& operator[](int32 i) { check(i >= 0 && i < Len()); return S[size_t(i)]; } const TCHAR& operator[](int32 i) const { check(i >= 0 && i < Len()); return S[size_t(i)]; }
	bool IsEmpty() const { return S.empty(); } int32 Len() const { return int32(S.size()); } void Empty() { S.clear(); } void Empty(int32) { S.clear(); } void Reset(int32 = 0) { S.clear(); } void Reserve(int32 N) { S.reserve(size_t(N)); }
	bool Contains(const TCHAR* s, ESearchCase::Type C = ESearchCase::IgnoreCase, ESearchDir::Type D = ESearchDir::FromStart) const { return Find(s, C, D) != INDEX_NONE; } bool Contains(const FString& s, ESearchCase::Type C = ESearchCase::IgnoreCase, ESearchDir::Type D = ESearchDir::FromStart) const { return Find(*s, C, D) != INDEX_NONE; }
	bool Equals(const FString& O, ESearchCase::Type C = ESearchCase::CaseSensitive) const { return Compare(O, C) == 0; } int32 Compare(const FString& O, ESearchCase::Type = ESearchCase::CaseSensitive) const;
	bool operator==(const FString& O) const { return Compare(O, ESearchCase::IgnoreCase) == 0; } bool operator==(const TCHAR* O) const { return Compare(FString(O), ESearchCase::IgnoreCase) == 0; } bool operator<(const FString& O) const { return Compare(O, ESearchCase::IgnoreCase) < 0; }
	FString& operator+=(const FString& O) { S += O.S; return *this; } FString& operator+=(const TCHAR* O) { S += O; return *this; } FString& operator+=(TCHAR c) { S += c; return *this; } FString& operator+=(FStringView V); FString& operator/=(const FString& O) { if (!S.empty() && S.back() != u'/') S += u'/'; S += O.S; return *this; }
	int32 Find(const TCHAR*, ESearchCase::Type = ESearchCase::IgnoreCase, ESearchDir::Type = ESearchDir::FromStart, int32 Start = INDEX_NONE) const; int32 Find(const FString& s, ESearchCase::Type C = ESearchCase::IgnoreCase, ESearchDir::Type D = ESearchDir::FromStart, int32 At = INDEX_NONE) const { return Find(*s, C, D, At); }
	bool FindChar(TCHAR c, int32& i) const { const size_t p = S.find(c); i = p == S.npos ? INDEX_NONE : int32(p); return p != S.npos; } bool FindLastChar(TCHAR c, int32& i) const { const size_t p = S.rfind(c); i = p == S.npos ? INDEX_NONE : int32(p); return p != S.npos; }
	bool StartsWith(const FString& s, ESearchCase::Type C = ESearchCase::IgnoreCase) const { return s.Len() <= Len() && Left(s.Len()).Equals(s, C); } bool StartsWith(const TCHAR* s, ESearchCase::Type C = ESearchCase::IgnoreCase) const { return StartsWith(FString(s), C); } bool EndsWith(const FString& s, ESearchCase::Type C = ESearchCase::IgnoreCase) const { return s.Len() <= Len() && Right(s.Len()).Equals(s, C); } bool EndsWith(const TCHAR* s, ESearchCase::Type C = ESearchCase::IgnoreCase) const { return EndsWith(FString(s), C); }
	FString Left(int32 N) const { return Mid(0, N); } FString Right(int32 N) const { N = N < 0 ? 0 : N > Len() ? Len() : N; return Mid(Len() - N); } FString Mid(int32 At) const { return Mid(At, MAX_int32); } FString Mid(int32 At, int32 N) const { if (N <= 0) return FString(); if (At < 0) { N += At; At = 0; } if (At >= Len() || N <= 0) return FString(); return FString(S.substr(size_t(At), size_t(N))); } FString LeftChop(int32 N) const { return Left(Len() - N); } FString RightChop(int32 N) const { return Mid(N); }
	FString ToUpper() const { FString R(*this); for (TCHAR& c : R.S) c = FChar::ToUpper(c); return R; } FString ToLower() const { FString R(*this); for (TCHAR& c : R.S) c = FChar::ToLower(c); return R; } FString TrimStart() const { size_t i = 0; while (i < S.size() && FChar::IsWhitespace(S[i])) ++i; return FString(S.substr(i)); } FString TrimEnd() const { size_t n = S.size(); while (n && FChar::IsWhitespace(S[n - 1])) --n; return FString(S.substr(0, n)); } FString TrimStartAndEnd() const { return TrimStart().TrimEnd(); } void TrimStartAndEndInline() { *this = TrimStartAndEnd(); } FString ReplaceCharWithEscapedChar(const TArray<TCHAR>* = nullptr) const { return Replace(TEXT("\\"), TEXT("\\\\")).Replace(TEXT("\""), TEXT("\\\"")); } FString TrimChar(TCHAR C) const { size_t a = 0, n = S.size(); if (n && S[0] == C) ++a; if (n > a && S[n - 1] == C) --n; return FString(S.substr(a, n - a)); } FString TrimQuotes(bool* = nullptr) const { return Len() >= 2 && S[0] == u'"' && S.back() == u'"' ? Mid(1, Len() - 2) : *this; } FString Reverse() const { return FString(std::u16string(S.rbegin(), S.rend())); }
	bool RemoveFromStart(const FString& s, ESearchCase::Type C = ESearchCase::IgnoreCase) { if (s.IsEmpty() || !StartsWith(s, C)) return false; S.erase(0, s.S.size()); return true; } bool RemoveFromStart(const TCHAR* s, ESearchCase::Type C = ESearchCase::IgnoreCase) { return RemoveFromStart(FString(s), C); } bool RemoveFromEnd(const FString& s, ESearchCase::Type C = ESearchCase::IgnoreCase) { if (s.IsEmpty() || !EndsWith(s, C)) return false; S.resize(S.size() - s.S.size()); return true; } bool RemoveFromEnd(const TCHAR* s, ESearchCase::Type C = ESearchCase::IgnoreCase) { return RemoveFromEnd(FString(s), C); }
	void RemoveAt(int32 i, int32 N = 1) { S.erase(size_t(i), size_t(N)); } void InsertAt(int32 i, TCHAR c) { S.insert(size_t(i), 1, c); } void InsertAt(int32 i, const FString& s) { S.insert(size_t(i), s.S); }
	bool Split(const FString& Sep, FString* L, FString* R, ESearchCase::Type C = ESearchCase::IgnoreCase, ESearchDir::Type D = ESearchDir::FromStart) const { const int32 i = Find(Sep, C, D); if (i < 0) return false; const FString Me(*this); if (L) *L = Me.Left(i); if (R) *R = Me.Mid(i + Sep.Len()); return true; }
	FString Replace(const TCHAR* From, const TCHAR* To, ESearchCase::Type C = ESearchCase::IgnoreCase) const { FString R(*this); R.ReplaceInline(From, To, C); return R; } int32 ReplaceInline(const TCHAR*, const TCHAR*, ESearchCase::Type = ESearchCase::IgnoreCase);
	int32 ParseIntoArray(TArray<FString>&, const TCHAR* Sep, bool bCullEmpty = true) const; int32 ParseIntoArrayLines(TArray<FString>&, bool bCullEmpty = true) const; int32 ParseIntoArrayWS(TArray<FString>&, const TCHAR* = nullptr, bool = true) const; bool IsNumeric() const; bool ToBool() const;
	void AppendChar(TCHAR c) { S += c; } void AppendInt(int32 N) { *this += FromInt(N); } FString& Append(const FString& s) { S += s.S; return *this; } FString& Append(const TCHAR* s) { S += s; return *this; } FString& Append(const TCHAR* s, int32 N) { S.append(s, size_t(N)); return *this; } FString& Append(FStringView V); FString LeftPad(int32 N) const { return Len() < N ? FString(std::u16string(size_t(N - Len()), u' ') + S) : *this; } FString RightPad(int32 N) const { return Len() < N ? FString(S + std::u16string(size_t(N - Len()), u' ')) : *this; }
	TCHAR* begin() { return S.data(); } TCHAR* end() { return S.data() + S.size(); } const TCHAR* begin() const { return S.data(); } const TCHAR* end() const { return S.data() + S.size(); }
};
inline std::u16string& FStringRaw_(FString& s) { return s.S; } inline const std::u16string& FStringRaw_(const FString& s) { return s.S; } inline FString FStringFromU16_(std::u16string&& s) { return FString(std::move(s)); }
inline FString operator+(const FString& A, const FString& B) { FString R(A); R.S += B.S; return R; } inline FString operator+(const FString& A, const TCHAR* B) { FString R(A); R.S += B; return R; } inline FString operator+(const TCHAR* A, const FString& B) { FString R(A); R.S += B.S; return R; } inline FString operator+(const FString& A, TCHAR B) { FString R(A); R.S += B; return R; } inline FString operator/(const FString& A, const FString& B) { FString R(A); R /= B; return R; } inline FString operator/(const FString& A, const TCHAR* B) { return A / FString(B); }
uint32 GetTypeHash(const FString&);

class FStringView
{
	const TCHAR* P = u""; int32 N = 0;
public:
	using ElementType = TCHAR;
	FStringView() {} FStringView(const TCHAR* s) : P(s ? s : u""), N(s ? int32(std::char_traits<char16_t>::length(s)) : 0) {} FStringView(const TCHAR* s, int32 n) : P(s ? s : u""), N(n > 0 ? n : 0) {} FStringView(const FString& s) : P(*s), N(s.Len()) {} FStringView(const UE::FSharedString& s);
	int32 Len() const { return N; } bool IsEmpty() const { return N == 0; } const TCHAR* GetData() const { return P; }
	const TCHAR& operator[](int32 i) const { check(i >= 0 && i < N); return P[i]; }
	const TCHAR* begin() const { return P; } const TCHAR* end() const { return P + N; }
	void RemovePrefix(int32 C) { P += C; N -= C; } void RemoveSuffix(int32 C) { N -= C; } void Reset() { P = u""; N = 0; }
	FStringView Left(int32 C) const { return FStringView(P, C < 0 ? 0 : C < N ? C : N); } FStringView Right(int32 C) const { C = C < 0 ? 0 : C < N ? C : N; return FStringView(P + N - C, C); } FStringView Mid(int32 At, int32 C = MAX_int32) const { if (C <= 0) return FStringView(); if (At < 0) { C += At; At = 0; } if (At >= N || C <= 0) return FStringView(); const int32 R = N - At; return FStringView(P + At, C < R ? C : R); } FStringView LeftChop(int32 C) const { return Left(N - C); } FStringView RightChop(int32 C) const { return Mid(C); }
	int32 Compare(FStringView O, ESearchCase::Type C = ESearchCase::CaseSensitive) const { const int32 M = N < O.N ? N : O.N; for (int32 i = 0; i < M; ++i) { const TCHAR a = C == ESearchCase::CaseSensitive ? P[i] : FChar::ToLower(P[i]), b = C == ESearchCase::CaseSensitive ? O.P[i] : FChar::ToLower(O.P[i]); if (a != b) return int32(a) - int32(b); } return N - O.N; }
	bool Equals(FStringView O, ESearchCase::Type C = ESearchCase::CaseSensitive) const { return N == O.N && Compare(O, C) == 0; }
	bool StartsWith(FStringView O, ESearchCase::Type C = ESearchCase::IgnoreCase) const { return O.N <= N && Left(O.N).Equals(O, C); } bool StartsWith(TCHAR c) const { return N >= 1 && P[0] == c; }
	bool EndsWith(FStringView O, ESearchCase::Type C = ESearchCase::IgnoreCase) const { return O.N <= N && Right(O.N).Equals(O, C); } bool EndsWith(TCHAR c) const { return N >= 1 && P[N - 1] == c; }
	bool FindChar(TCHAR c, int32& Out) const { for (int32 i = 0; i < N; ++i) if (P[i] == c) { Out = i; return true; } Out = INDEX_NONE; return false; } bool FindLastChar(TCHAR c, int32& Out) const { for (int32 i = N - 1; i >= 0; --i) if (P[i] == c) { Out = i; return true; } Out = INDEX_NONE; return false; }
	bool operator==(FStringView O) const { return Equals(O, ESearchCase::IgnoreCase); } bool operator==(const TCHAR* O) const { return Equals(FStringView(O), ESearchCase::IgnoreCase); }
	friend const TCHAR* GetData(FStringView V) { return V.P; } friend int32 GetNum(FStringView V) { return V.N; }
	friend uint32 GetTypeHash(FStringView V) { uint32 H = 2166136261u; for (int32 i = 0; i < V.N; ++i) { H ^= uint32(FChar::ToUpper(V.P[i])); H *= 16777619u; } return H ^ H >> 15; }
};

namespace UE
{
	/** Stand-in for UE 5.9 UE::TSharedString (Containers/SharedString.h): exposes only what real UE::FSharedString offers. */
	template <> class TSharedString<TCHAR>
	{
		std::shared_ptr<const std::u16string> S_;
		friend const TCHAR* GetData(const TSharedString& s) { return *s; }
		friend int32 GetNum(const TSharedString& s) { return s.Len(); }
		friend uint32 GetTypeHash(const TSharedString& s) { return GetTypeHash(s.ToView()); }
	public:
		using ElementType = TCHAR;
		TSharedString() = default; TSharedString(const TSharedString&) = default; TSharedString(TSharedString&&) = default;
		TSharedString& operator=(const TSharedString&) = default; TSharedString& operator=(TSharedString&&) = default;
		TSharedString(FStringView V) { if (!V.IsEmpty()) S_ = std::make_shared<std::u16string>(V.GetData(), size_t(V.Len())); }
		TSharedString(const TCHAR* s) : TSharedString(FStringView(s)) {}
		TSharedString& operator=(FStringView V) { return *this = TSharedString(V); }
		TSharedString& operator=(const TCHAR* s) { return *this = FStringView(s); }
		void Reset() { S_.reset(); }
		bool IsEmpty() const { return !S_ || S_->empty(); }
		int32 Len() const { return S_ ? int32(S_->size()) : 0; }
		const TCHAR* operator*() const { return S_ ? S_->c_str() : u""; }
		SIZE_T GetAllocatedSize() const { return sizeof(int32) * 2 + sizeof(TCHAR) * (size_t(Len()) + 1); }
		FStringView ToView() const { return FStringView(operator*(), Len()); }
		static const TSharedString Empty;
		bool operator==(const TSharedString& Rhs) const { return ToView().Equals(Rhs.ToView(), ESearchCase::IgnoreCase); }
		bool operator==(const TCHAR* Rhs) const { return ToView().Equals(FStringView(Rhs), ESearchCase::IgnoreCase); }
		bool operator<(const TSharedString& Rhs) const { return ToView().Compare(Rhs.ToView(), ESearchCase::IgnoreCase) < 0; }
		bool operator<(const TCHAR* Rhs) const { return ToView().Compare(FStringView(Rhs), ESearchCase::IgnoreCase) < 0; }
		bool operator>(const TSharedString& Rhs) const { return ToView().Compare(Rhs.ToView(), ESearchCase::IgnoreCase) > 0; }
		bool operator>(const TCHAR* Rhs) const { return ToView().Compare(FStringView(Rhs), ESearchCase::IgnoreCase) > 0; }
		bool operator<=(const TSharedString& Rhs) const { return !(Rhs < *this); }
		bool operator<=(const TCHAR* Rhs) const { return ToView().Compare(FStringView(Rhs), ESearchCase::IgnoreCase) <= 0; }
		bool operator>=(const TSharedString& Rhs) const { return !(*this < Rhs); }
		bool operator>=(const TCHAR* Rhs) const { return ToView().Compare(FStringView(Rhs), ESearchCase::IgnoreCase) >= 0; }
	};
	inline const TSharedString<TCHAR> TSharedString<TCHAR>::Empty;
}

inline FStringView::FStringView(const UE::FSharedString& s) : P(*s), N(s.Len()) {}
inline FString::FString(FStringView V) : S(V.GetData(), size_t(V.Len())) {}
inline FString::FString(const UE::FSharedString& V) : S(*V, size_t(V.Len())) {}
inline FString& FString::operator=(FStringView V) { S.assign(V.GetData(), size_t(V.Len())); return *this; }
inline FString& FString::operator=(const UE::FSharedString& V) { S.assign(*V, size_t(V.Len())); return *this; }
inline FString& FString::Append(FStringView V) { S.append(V.GetData(), size_t(V.Len())); return *this; }
inline FString& FString::operator+=(FStringView V) { return Append(V); }
inline FString operator+(const FString& A, FStringView B) { FString R(A); R.Append(B); return R; }
inline FString operator+(FStringView A, const FString& B) { FString R(A); R += B; return R; }
inline FName::FName(FStringView V, EFindName F) : FName(V.Len(), V.GetData(), F) {}

class FText { FString T; public: FText() {} static FText FromString(const FString& s) { FText t; t.T = s; return t; } static FText FromString(FString&& s) { FText t; t.T = std::move(s); return t; } static FText FromStringView(FStringView s) { FText t; t.T = s; return t; } static FText FromName(const FName& n) { return FromString(n.ToString()); } static FText AsNumber(int32 n) { return FromString(FString::FromInt(n)); } static const FText& GetEmpty() { static FText t; return t; } const FString& ToString() const { return T; } bool IsEmpty() const { return T.IsEmpty(); } };
inline FString LexToString(int32 N) { return FString::FromInt(N); } inline FString LexToString(float F) { return FString::Printf(TEXT("%f"), F); } inline FString LexToString(bool b) { return b ? TEXT("true") : TEXT("false"); } inline FString LexToString(const FString& s) { return s; }
struct FMemory { static void* Malloc(SIZE_T N, uint32 = 0) { return std::malloc(N); } static void Free(void* P) { std::free(P); } static void* Memcpy(void* A, const void* B, SIZE_T N) { return std::memcpy(A, B, N); } template <class T> static void Memcpy(T& A, const T& B) { std::memcpy(&A, &B, sizeof(T)); } static int32 Memcmp(const void* A, const void* B, SIZE_T N) { return std::memcmp(A, B, N); } static void* Memset(void* A, uint8 V, SIZE_T N) { return std::memset(A, V, N); } static void* Memzero(void* A, SIZE_T N) { return std::memset(A, 0, N); } template <class T> static void Memzero(T& A) { std::memset((void*)&A, 0, sizeof(T)); } };

#include "CoreMath.h"

// ---- smart pointers
enum class ESPMode : uint8 { NotThreadSafe, ThreadSafe };
template <class T, ESPMode M = ESPMode::ThreadSafe> class TSharedPtr; template <class T, ESPMode M = ESPMode::ThreadSafe> class TWeakPtr; template <class T> class TSharedFromThis;
template <class A, class B> concept PtrTo_ = std::is_convertible_v<A*, B*>;
template <class T> struct TMakeRaw_ { T* P; };
template <class T, ESPMode M = ESPMode::ThreadSafe> class TSharedRef
{
	std::shared_ptr<T> P;
	explicit TSharedRef(std::shared_ptr<T> p, int) : P(std::move(p)) { check(P); }
	template <class, ESPMode> friend class TSharedRef; template <class, ESPMode> friend class TSharedPtr; template <class, ESPMode> friend class TWeakPtr; template <class> friend class TSharedFromThis;
	template <class U, ESPMode UM, class... A> friend TSharedRef<U, UM> MakeShared(A&&...);
	template <class To, class From, ESPMode UM> friend TSharedRef<To, UM> StaticCastSharedRef(const TSharedRef<From, UM>&);
public:
	template <class U> requires PtrTo_<U, T> TSharedRef(const TSharedRef<U, M>& O) : P(O.P) {} TSharedRef(const TSharedRef&) = default; template <class U> requires PtrTo_<U, T> TSharedRef(TMakeRaw_<U> R) : P(R.P) {} TSharedRef& operator=(const TSharedRef&) = default;
	T& Get() const { return *P; } T* operator->() const { return P.get(); } T& operator*() const { return *P; } TSharedPtr<T, M> ToSharedPtr() const { return TSharedPtr<T, M>(*this); } bool operator==(const TSharedRef& O) const { return P == O.P; }
};
template <class T, ESPMode M> class TSharedPtr
{
	std::shared_ptr<T> P;
	explicit TSharedPtr(std::shared_ptr<T> p, int) : P(std::move(p)) {}
	template <class, ESPMode> friend class TSharedPtr; template <class, ESPMode> friend class TSharedRef; template <class, ESPMode> friend class TWeakPtr;
	template <class A, class B, ESPMode UM> friend bool operator==(const TSharedPtr<A, UM>&, const TSharedPtr<B, UM>&);
	template <class A, ESPMode UM> friend bool operator==(const TSharedPtr<A, UM>&, decltype(nullptr));
	template <class To, class From, ESPMode UM> friend TSharedPtr<To, UM> StaticCastSharedPtr(const TSharedPtr<From, UM>&);
public:
	TSharedPtr() {} TSharedPtr(decltype(nullptr)) {} TSharedPtr(const TSharedPtr&) = default; TSharedPtr(TSharedPtr&&) = default;
	template <class U> requires PtrTo_<U, T> TSharedPtr(const TSharedPtr<U, M>& O) : P(O.P) {} template <class U> requires PtrTo_<U, T> TSharedPtr(const TSharedRef<U, M>& O) : P(O.P) {} template <class U> requires PtrTo_<U, T> TSharedPtr(TMakeRaw_<U> R) : P(R.P) {} template <class U> requires PtrTo_<U, T> explicit TSharedPtr(U* p) : P(p) {}
	TSharedPtr& operator=(const TSharedPtr&) = default; TSharedPtr& operator=(TSharedPtr&&) = default; TSharedPtr& operator=(decltype(nullptr)) { P.reset(); return *this; }
	T* Get() const { return P.get(); } T* operator->() const { check(P); return P.get(); } T& operator*() const { check(P); return *P; } explicit operator bool() const { return bool(P); } bool IsValid() const { return bool(P); } void Reset() { P.reset(); } TSharedRef<T, M> ToSharedRef() const { return TSharedRef<T, M>(P, 0); } TWeakPtr<T, M> ToWeakPtr() const { return TWeakPtr<T, M>(*this); } int32 GetSharedReferenceCount() const { return int32(P.use_count()); } bool IsUnique() const { return P.use_count() == 1; }
};
template <class A, class B, ESPMode M> bool operator==(const TSharedPtr<A, M>& X, const TSharedPtr<B, M>& Y) { return X.P == Y.P; } template <class A, ESPMode M> bool operator==(const TSharedPtr<A, M>& X, decltype(nullptr)) { return !X.P; }
template <class T, ESPMode M> class TWeakPtr { std::weak_ptr<T> P; template <class, ESPMode> friend class TWeakPtr; public: TWeakPtr() {} template <class U> requires PtrTo_<U, T> TWeakPtr(const TSharedPtr<U, M>& O) : P(O.P) {} template <class U> requires PtrTo_<U, T> TWeakPtr(const TSharedRef<U, M>& O) : P(O.P) {} template <class U> requires PtrTo_<U, T> TWeakPtr(const TWeakPtr<U, M>& O) : P(O.P) {} TSharedPtr<T, M> Pin() const { return TSharedPtr<T, M>(P.lock(), 0); } bool IsValid() const { return !P.expired(); } void Reset() { P.reset(); } };
template <class T, ESPMode M> uint32 GetTypeHash(const TSharedPtr<T, M>& X) { return GetTypeHash(X.Get()); }
template <class T, ESPMode M = ESPMode::ThreadSafe, class... A> TSharedRef<T, M> MakeShared(A&&... a) { return TSharedRef<T, M>(std::shared_ptr<T>(new T(std::forward<A>(a)...)), 0); }
template <class T> TMakeRaw_<T> MakeShareable(T* P) { return {P}; }
template <class To, class From, ESPMode M> TSharedPtr<To, M> StaticCastSharedPtr(const TSharedPtr<From, M>& O) { return TSharedPtr<To, M>(std::static_pointer_cast<To>(O.P), 0); } template <class To, class From, ESPMode M> TSharedRef<To, M> StaticCastSharedRef(const TSharedRef<From, M>& O) { return TSharedRef<To, M>(std::static_pointer_cast<To>(O.P), 0); }
template <class T> class TSharedFromThis : public std::enable_shared_from_this<T> { public: TSharedRef<T> AsShared() { return TSharedRef<T>(this->shared_from_this(), 0); } TSharedRef<const T> AsShared() const { return TSharedRef<const T>(this->shared_from_this(), 0); } template <class O> TSharedRef<O> SharedThis(O* X) { return TSharedRef<O>(std::shared_ptr<O>(this->shared_from_this(), X), 0); } TWeakPtr<T> AsWeak() { return TWeakPtr<T>(AsShared()); } };
template <class T> class TUniquePtr { T* P = nullptr; public: TUniquePtr() {} TUniquePtr(decltype(nullptr)) {} explicit TUniquePtr(T* p) : P(p) {} TUniquePtr(const TUniquePtr&) = delete; TUniquePtr(TUniquePtr&& O) : P(O.Release()) {} template <class U> requires PtrTo_<U, T> TUniquePtr(TUniquePtr<U>&& O) : P(O.Release()) {} TUniquePtr& operator=(TUniquePtr&& O) { if (this != &O) Reset(O.Release()); return *this; } TUniquePtr& operator=(decltype(nullptr)) { Reset(); return *this; } TUniquePtr& operator=(const TUniquePtr&) = delete; ~TUniquePtr() { static_assert(sizeof(T) > 0, "TUniquePtr of an incomplete type"); delete P; } T* Get() const { return P; } T* operator->() const { check(P); return P; } T& operator*() const { check(P); return *P; } explicit operator bool() const { return P; } bool IsValid() const { return P; } void Reset(T* p = nullptr) { T* Was = P; P = p; delete Was; } T* Release() { T* p = P; P = nullptr; return p; } };
template <class T, class... A> TUniquePtr<T> MakeUnique(A&&... a) { return TUniquePtr<T>(new T(std::forward<A>(a)...)); }

// ---- logs, delegates, time
#define DEFINE_LOG_CATEGORY_STATIC(N, ...) static const char* N = #N
#define DECLARE_LOG_CATEGORY_EXTERN(N, ...) extern const char* N
#define DEFINE_LOG_CATEGORY(N) const char* N = #N
extern const char* LogTemp;
namespace ELogVerbosity { enum Type { NoLogging, Fatal, Error, Warning, Display, Log, Verbose, VeryVerbose }; }
class FOutputDevice { public: virtual ~FOutputDevice() {} virtual bool CanBeUsedOnAnyThread() const { return false; } virtual void Serialize(const TCHAR*, ELogVerbosity::Type, const FName&) {} };
struct FOutputDeviceRedirector { void AddOutputDevice(FOutputDevice*) {} void RemoveOutputDevice(FOutputDevice*) {} void Flush() {} }; inline FOutputDeviceRedirector* GLog = nullptr;
void LogLine_(const char* Cat, ELogVerbosity::Type Level, const TCHAR* Text); extern ELogVerbosity::Type GLogLevel;
#define TRACE_CPUPROFILER_EVENT_SCOPE(...)
#define TRACE_CPUPROFILER_EVENT_SCOPE_STR(...)
#define TRACE_CPUPROFILER_EVENT_SCOPE_TEXT(...)
#define UE_LOG(Cat, Level, Fmt, ...) do { (void)Cat; if (ELogVerbosity::Level <= GLogLevel) LogLine_(Cat, ELogVerbosity::Level, *FString::Printf(Fmt, ##__VA_ARGS__)); } while (0)
/** A real one, because a save can be written on a thread of its own. Copying gives a new one that nobody holds. */
struct FCriticalSection { std::recursive_mutex M_; FCriticalSection() {} FCriticalSection(const FCriticalSection&) {} FCriticalSection& operator=(const FCriticalSection&) { return *this; } void Lock() { M_.lock(); } void Unlock() { M_.unlock(); } };
struct FScopeLock { FCriticalSection* On_; FScopeLock(FCriticalSection* C) : On_(C) { if (On_) On_->Lock(); } FScopeLock(const FScopeLock&) = delete; ~FScopeLock() { Unlock(); } void Unlock() { if (On_) On_->Unlock(); On_ = nullptr; } };
struct FDelegateHandle { uint64 Id = 0; bool IsValid() const { return Id != 0; } void Reset() { Id = 0; } bool operator==(const FDelegateHandle& O) const { return Id == O.Id; } static FDelegateHandle New() { static uint64 Next = 0; FDelegateHandle H; H.Id = ++Next; return H; } };
class UObject; bool ObjectAlive_(const UObject*);
template <class S> struct TDelegate; template <class S> struct TMulticastDelegate;
/** What a call belongs to: nothing, an object of the engine, or something shared. Calls of dead objects are dropped. */
struct FOwner_ { const void* Id = nullptr; const UObject* Obj = nullptr; std::weak_ptr<const void> Shared; bool bShared = false; bool Alive() const { return Obj ? ObjectAlive_(Obj) : bShared ? !Shared.expired() : true; } };
template <class R, class... A> struct TDelegate<R(A...)>
{
	std::function<R(A...)> F; FOwner_ Who;
	template <class G> static TDelegate CreateLambda(G&& f) { static_assert(std::is_invocable_r_v<R, std::decay_t<G>&, A...>); TDelegate D; D.F = std::forward<G>(f); return D; }
	template <class O, class G> static TDelegate CreateWeakLambda(O* o, G&& f) { static_assert(std::is_base_of_v<UObject, O>); TDelegate D = CreateLambda(std::forward<G>(f)); D.Who.Id = D.Who.Obj = o; return D; }
	template <class O, class C, class... P, class... V> static TDelegate CreateUObject(O* o, R (C::*M)(A..., P...), V... v) { TDelegate D; D.F = [o, M, v...](A... a) -> R { return (o->*M)(std::forward<A>(a)..., v...); }; D.Who.Id = D.Who.Obj = o; return D; } template <class O, class C, class... P, class... V> static TDelegate CreateUObject(O* o, R (C::*M)(A..., P...) const, V... v) { TDelegate D; D.F = [o, M, v...](A... a) -> R { return (o->*M)(std::forward<A>(a)..., v...); }; D.Who.Id = D.Who.Obj = o; return D; }
	template <class O, class C> static TDelegate CreateSP(O* o, R (C::*M)(A...)) { TDelegate D = CreateRaw(o, M); D.Who.bShared = true; D.Who.Shared = o->shared_from_this(); return D; } template <class O, class C> static TDelegate CreateRaw(O* o, R (C::*M)(A...)) { TDelegate D; D.F = [o, M](A... a) -> R { return (o->*M)(std::forward<A>(a)...); }; D.Who.Id = o; return D; } template <class G> static TDelegate CreateStatic(G f) { return CreateLambda(f); }
	template <class G> void BindLambda(G&& f) { *this = CreateLambda(std::forward<G>(f)); } template <class O, class G> void BindWeakLambda(O* o, G&& f) { *this = CreateWeakLambda(o, std::forward<G>(f)); } template <class O, class C> void BindUObject(O* o, R (C::*M)(A...)) { *this = CreateUObject(o, M); }
	void Unbind() { F = nullptr; } bool IsBound() const { return F && Who.Alive(); } R Execute(A... a) const { check(F); return F(std::forward<A>(a)...); } bool ExecuteIfBound(A... a) const { if (!IsBound()) return false; F(std::forward<A>(a)...); return true; }
};
template <class R, class... A> struct TMulticastDelegate<R(A...)>
{
	struct FOne { FDelegateHandle H; TDelegate<R(A...)> D; }; mutable std::vector<std::shared_ptr<FOne>> L; using FD = TDelegate<R(A...)>;
	FDelegateHandle Add(const FD& D) { auto P = std::make_shared<FOne>(); P->H = FDelegateHandle::New(); P->D = D; L.push_back(P); return P->H; } template <class F> FDelegateHandle AddLambda(F&& f) { return Add(FD::CreateLambda([g = std::decay_t<F>(std::forward<F>(f))](A... a) mutable { g(std::forward<A>(a)...); })); } template <class O, class F> FDelegateHandle AddWeakLambda(O* o, F&& f) { return Add(FD::CreateWeakLambda(o, [g = std::decay_t<F>(std::forward<F>(f))](A... a) mutable { g(std::forward<A>(a)...); })); } template <class O, class F> FDelegateHandle AddSPLambda(const O*, F&& f) { return AddLambda(std::forward<F>(f)); }
	template <class O, class C> FDelegateHandle AddUObject(O* o, R (C::*M)(A...)) { return Add(FD::CreateUObject(o, M)); } template <class O, class C> FDelegateHandle AddRaw(O* o, R (C::*M)(A...)) { return Add(FD::CreateRaw(o, M)); } template <class O, class C> FDelegateHandle AddSP(O* o, R (C::*M)(A...)) { return Add(FD::CreateSP(o, M)); } template <class F> FDelegateHandle AddStatic(F f) { return Add(FD::CreateStatic(f)); }
	void Remove(FDelegateHandle H) { for (size_t i = 0; i < L.size(); ++i) if (L[i]->H == H) { L[i]->D.Unbind(); L.erase(L.begin() + long(i)); return; } } int32 RemoveAll(const void* Id) { int32 N = 0; for (size_t i = 0; i < L.size();) if (L[i]->D.Who.Id == Id) { L[i]->D.Unbind(); L.erase(L.begin() + long(i)); ++N; } else ++i; return N; }
	void Broadcast(A... a) const { if (L.empty()) return; const auto Now = L; for (size_t i = Now.size(); i-- > 0;) if (Now[i]->D.IsBound()) Now[i]->D.F(a...); } bool IsBound() const { return !L.empty(); } bool IsBoundToObject(const void* Id) const { for (const auto& P : L) if (P->D.Who.Id == Id) return true; return false; } void Clear() { L.clear(); }
};
template <class R, class... A> struct TDynamicMulticast_ { struct FOne { const void* O; const UObject* U; std::function<void(A...)> F; }; std::vector<FOne> L; template <class O, class C> void AddDynamic(O* o, R (C::*M)(A...)) { L.push_back({o, o, [o, M](A... a) { (o->*M)(a...); }}); } template <class O, class C> void RemoveDynamic(O* o, R (C::*)(A...)) { std::erase_if(L, [o](const FOne& X) { return X.O == o; }); } template <class O, class C> void AddUniqueDynamic(O* o, R (C::*M)(A...)) { RemoveDynamic(o, M); AddDynamic(o, M); } void Broadcast(A... a) { const auto Now = L; for (const FOne& X : Now) if (ObjectAlive_(X.U)) X.F(a...); } };
#define DECLARE_MULTICAST_DELEGATE(N) typedef TMulticastDelegate<void()> N
#define DECLARE_MULTICAST_DELEGATE_OneParam(N, A) typedef TMulticastDelegate<void(A)> N
#define DECLARE_MULTICAST_DELEGATE_TwoParams(N, A, B) typedef TMulticastDelegate<void(A, B)> N
#define DECLARE_MULTICAST_DELEGATE_ThreeParams(N, A, B, C) typedef TMulticastDelegate<void(A, B, C)> N
#define DECLARE_DELEGATE(N) typedef TDelegate<void()> N
#define DECLARE_DELEGATE_OneParam(N, A) typedef TDelegate<void(A)> N
#define DECLARE_DELEGATE_TwoParams(N, A, B) typedef TDelegate<void(A, B)> N
#define DECLARE_DELEGATE_ThreeParams(N, A, B, C) typedef TDelegate<void(A, B, C)> N
#define DECLARE_DELEGATE_FourParams(N, A, B, C, D) typedef TDelegate<void(A, B, C, D)> N
typedef TMulticastDelegate<void()> FSimpleMulticastDelegate; typedef TDelegate<void()> FSimpleDelegate;
struct FTimespan { double T = 0; static FTimespan FromHours(double H) { return {H * 3600}; } static FTimespan FromMinutes(double M) { return {M * 60}; } static FTimespan FromDays(double D) { return {D * 86400}; } static FTimespan FromSeconds(double S) { return {S}; } double GetTotalSeconds() const { return T; } double GetTotalDays() const { return T / 86400; } double GetTotalHours() const { return T / 3600; } bool operator<(const FTimespan& O) const { return T < O.T; } bool operator>(const FTimespan& O) const { return T > O.T; } bool operator<=(const FTimespan& O) const { return T <= O.T; } bool operator>=(const FTimespan& O) const { return T >= O.T; } };
/** Seconds since 1970. */
struct FDateTime { double T = -62135596800.0; FDateTime() {} static FDateTime Now(); static FDateTime UtcNow() { return Now(); } static FDateTime MinValue() { return FDateTime(); } FString ToString() const { return ToString(TEXT("%Y.%m.%d-%H.%M.%S")); } FString ToString(const TCHAR*) const; FTimespan operator-(const FDateTime& O) const { return {T - O.T}; } FDateTime operator-(const FTimespan& S) const { FDateTime D; D.T = T - S.T; return D; } FDateTime operator+(const FTimespan& S) const { FDateTime D; D.T = T + S.T; return D; } bool operator<(const FDateTime& O) const { return T < O.T; } bool operator>(const FDateTime& O) const { return T > O.T; } bool operator==(const FDateTime& O) const { return T == O.T; } int64 ToUnixTimestamp() const { return int64(T); } int32 Part_(const TCHAR* F) const; int32 GetYear() const { return Part_(TEXT("%Y")); } int32 GetMonth() const { return Part_(TEXT("%m")); } int32 GetDay() const { return Part_(TEXT("%d")); } int32 GetHour() const { return Part_(TEXT("%H")); } int32 GetMinute() const { return Part_(TEXT("%M")); } int32 GetSecond() const { return Part_(TEXT("%S")); } int64 GetTicks() const { return int64((T + 62135596800.0) * 1e7); } };
struct FPlatformTime { static double Seconds(); static uint32 Cycles() { return uint32(Cycles64()); } static uint64 Cycles64() { return uint64(Seconds() * 1e7); } static float ToMilliseconds(uint32 C) { return float(C * 1e-4); } static double ToMilliseconds64(uint64 C) { return double(C) * 1e-4; } };
inline bool GClosing_ = false; inline bool IsEngineExitRequested() { return GClosing_; } struct FPlatformMisc { static void RequestExit(bool, const TCHAR* = nullptr); static void RequestExitWithStatus(bool, uint8, const TCHAR* = nullptr); static int32 NumberOfCores() { return 4; } static int32 NumberOfCoresIncludingHyperthreads() { return 8; } static FString GetCPUBrand() { return TEXT("Harness CPU "); } static void GetOSVersions(FString& A, FString& B) { A = TEXT("Harness"); B = TEXT(""); } };
#define ON_SCOPE_EXIT_CAT2_(a, b) a##b
#define ON_SCOPE_EXIT_CAT_(a, b) ON_SCOPE_EXIT_CAT2_(a, b)
struct FScopeExitHelp_ { template <class F> struct G { F f; ~G() { f(); } }; template <class F> G<F> operator+(F&& f) { return G<F>{std::forward<F>(f)}; } };
