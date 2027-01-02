// Names, strings, math, files, JSON and CSV for the harness. See Core.h.
#include "Files.h"
#include "HarnessCounters.h"
#include <cstdlib>
#include <new>

static inline void TraceAllocSite(std::size_t Size, void* Ret0, void* Frame0)
{
	uintptr_t Pc0 = uintptr_t(Ret0), Pc1 = 0, Pc2 = 0;
	auto ValidFp = [](void** Cur, void** Prev) -> bool
	{
		const uintptr_t A = uintptr_t(Cur), B = uintptr_t(Prev);
		return Cur && (A & 7) == 0 && A > B && (A - B) < (1u << 20);
	};
	void** Fp = static_cast<void**>(Frame0);
	if (Fp && (uintptr_t(Fp) & 7) == 0)
	{
		void** Next1 = static_cast<void**>(Fp[0]);
		if (ValidFp(Next1, Fp))
		{
			Pc1 = uintptr_t(Next1[1]);
			void** Next2 = static_cast<void**>(Next1[0]);
			if (ValidFp(Next2, Next1)) Pc2 = uintptr_t(Next2[1]);
		}
	}
	FHarnessCounters::RecordAlloc(Pc0, Pc1, Pc2, uint64_t(Size));
}

void* operator new(std::size_t Size)
{
	if (FHarnessCounters::bActive.load(std::memory_order_relaxed))
	{
		FHarnessCounters::Allocs.fetch_add(1, std::memory_order_relaxed);
		FHarnessCounters::AllocBytes.fetch_add(uint64_t(Size), std::memory_order_relaxed);
		if (FHarnessCounters::bTraceAllocs.load(std::memory_order_relaxed))
			TraceAllocSite(Size, __builtin_return_address(0), __builtin_frame_address(0));
	}
	void* P = std::malloc(Size ? Size : 1);
	if (!P) std::abort();
	return P;
}
void* operator new(std::size_t Size, const std::nothrow_t&) noexcept
{
	if (FHarnessCounters::bActive.load(std::memory_order_relaxed))
	{
		FHarnessCounters::Allocs.fetch_add(1, std::memory_order_relaxed);
		FHarnessCounters::AllocBytes.fetch_add(uint64_t(Size), std::memory_order_relaxed);
		if (FHarnessCounters::bTraceAllocs.load(std::memory_order_relaxed))
			TraceAllocSite(Size, __builtin_return_address(0), __builtin_frame_address(0));
	}
	return std::malloc(Size ? Size : 1);
}
void operator delete(void* P) noexcept
{
	if (P && FHarnessCounters::bActive.load(std::memory_order_relaxed))
		FHarnessCounters::Frees.fetch_add(1, std::memory_order_relaxed);
	std::free(P);
}
void operator delete(void* P, std::size_t) noexcept
{
	if (P && FHarnessCounters::bActive.load(std::memory_order_relaxed))
		FHarnessCounters::Frees.fetch_add(1, std::memory_order_relaxed);
	std::free(P);
}
#include <chrono>
#include <ctime>
#include <dirent.h>
#include <fcntl.h>
#include <map>
#include <string_view>
#include <sys/stat.h>
#include <unistd.h>
#include <unordered_map>
#include <utime.h>
#include <zlib.h>

bool GAreScreenMessagesEnabled = false; uint64 GFrameCounter = 0; uint32 GFrameNumber = 0; bool GIsEditor = false, GIsClient = true; bool IsRunningCommandlet() { return false; }
const char* LogTemp = "LogTemp"; ELogVerbosity::Type GLogLevel = ELogVerbosity::Warning;
double FApp::Now_ = 0, FApp::Delta_ = 0; FString FCommandLine::Line;

void LogLine_(const char* Cat, ELogVerbosity::Type Level, const TCHAR* Text) { static const char* Names[] = {"", "Fatal", "Error", "Warning", "", "", "", ""}; std::fprintf(stderr, "[%7.2f] %s: %s%s%s\n", FApp::Now_, Cat, Names[Level], *Names[Level] ? ": " : "", ToUtf8(Text).c_str()); }

// ---- text
std::string ToUtf8(const TCHAR* S, size_t N)
{
	std::string R; R.reserve(N);
	for (size_t i = 0; i < N; ++i)
	{
		uint32 C = S[i]; if (C >= 0xD800 && C < 0xDC00 && i + 1 < N) C = 0x10000 + ((C - 0xD800) << 10) + (uint32(S[++i]) - 0xDC00);
		if (C < 0x80) R += char(C); else if (C < 0x800) { R += char(0xC0 | C >> 6); R += char(0x80 | (C & 63)); } else if (C < 0x10000) { R += char(0xE0 | C >> 12); R += char(0x80 | (C >> 6 & 63)); R += char(0x80 | (C & 63)); } else { R += char(0xF0 | C >> 18); R += char(0x80 | (C >> 12 & 63)); R += char(0x80 | (C >> 6 & 63)); R += char(0x80 | (C & 63)); }
	}
	return R;
}
std::u16string FromUtf8(const char* S, size_t N)
{
	std::u16string R; R.reserve(N); size_t i = 0; if (N >= 3 && uint8(S[0]) == 0xEF && uint8(S[1]) == 0xBB && uint8(S[2]) == 0xBF) i = 3;
	while (i < N) { const uint8 B = uint8(S[i++]); uint32 C = B; int More = 0; if (B >= 0xF0) { C = B & 7; More = 3; } else if (B >= 0xE0) { C = B & 15; More = 2; } else if (B >= 0xC0) { C = B & 31; More = 1; } while (More-- && i < N) C = C << 6 | (uint8(S[i++]) & 63); if (C >= 0x10000) { C -= 0x10000; R += char16_t(0xD800 + (C >> 10)); R += char16_t(0xDC00 + (C & 1023)); } else R += char16_t(C); }
	return R;
}
void Format_(std::u16string& Out, const TCHAR* F, const FArg_* A)
{
	for (; *F; ++F)
	{
		if (*F != u'%') { Out += *F; continue; } if (F[1] == u'%') { Out += u'%'; ++F; continue; }
		std::string Spec = "%"; ++F; while (*F == u'-' || *F == u'+' || *F == u' ' || *F == u'0' || *F == u'#') Spec += char(*F++);
		int Width = -1, Prec = -1; if (*F == u'*') { Width = int((A++)->I); ++F; } else while (FChar::IsDigit(*F)) { Width = (Width < 0 ? 0 : Width) * 10 + (*F++ - u'0'); } if (*F == u'.') { ++F; Prec = 0; if (*F == u'*') { Prec = int((A++)->I); ++F; } else while (FChar::IsDigit(*F)) Prec = Prec * 10 + (*F++ - u'0'); }
		bool bLong = false; while (*F == u'l' || *F == u'h' || *F == u'z' || *F == u't') { bLong |= *F != u'h'; ++F; }
		const char C = char(*F); const FArg_ V = *A++; const bool bLeft = Spec.find('-') != std::string::npos;
		if (C == 's') { std::u16string T; if (!V.P) T = u"(null)"; else if (V.Kind == 'h') T = FromUtf8((const char*)V.P, std::strlen((const char*)V.P)); else T = (const TCHAR*)V.P; if (Prec >= 0 && size_t(Prec) < T.size()) T.resize(size_t(Prec)); const size_t Pad = Width > int(T.size()) ? size_t(Width) - T.size() : 0; if (!bLeft) Out.append(Pad, u' '); Out += T; if (bLeft) Out.append(Pad, u' '); continue; }
		if (C == 'c') { Out += TCHAR(V.I); continue; }
		if (Width >= 0) Spec += std::to_string(Width); if (Prec >= 0) { Spec += '.'; Spec += std::to_string(Prec); }
		char B[512]; if (C == 'd' || C == 'i') { Spec += "lld"; std::snprintf(B, sizeof B, Spec.c_str(), V.I); } else if (C == 'u' || C == 'x' || C == 'X') { Spec += "ll"; Spec += C; std::snprintf(B, sizeof B, Spec.c_str(), bLong ? (unsigned long long)V.I : (unsigned long long)uint32(V.I)); } else if (C == 'p') std::snprintf(B, sizeof B, "%p", V.P); else { Spec += C; std::snprintf(B, sizeof B, Spec.c_str(), V.F); }
		for (const char* P = B; *P; ++P) Out += TCHAR(uint8(*P));
	}
}
FString FString::SanitizeFloat(double X, int32 Min) { FString S = Printf(TEXT("%f"), X); int32 Dot; if (!S.FindChar(u'.', Dot)) return S; int32 N = S.Len(); while (N > Dot + 1 + Min && S.S[size_t(N - 1)] == u'0') --N; if (N == Dot + 1) --N; return S.Left(N); }
int32 FString::Compare(const FString& O, ESearchCase::Type C) const { return C == ESearchCase::CaseSensitive ? S.compare(O.S) : FCString::Stricmp(S.c_str(), O.S.c_str()); }
int32 FString::Find(const TCHAR* Sub, ESearchCase::Type C, ESearchDir::Type D, int32 Start) const
{
	const int32 N = Len(), M = FCString::Strlen(Sub); if (M == 0) return D == ESearchDir::FromStart ? 0 : N; const auto Same = [&](int32 i) { for (int32 k = 0; k < M; ++k) { const TCHAR a = S[size_t(i + k)], b = Sub[k]; if (C == ESearchCase::CaseSensitive ? a != b : FChar::ToLower(a) != FChar::ToLower(b)) return false; } return true; };
	if (D == ESearchDir::FromStart) { for (int32 i = Start < 0 ? 0 : Start; i + M <= N; ++i) if (Same(i)) return i; } else for (int32 i = (Start < 0 ? N : FMath::Min(Start, N)) - M; i >= 0; --i) if (Same(i)) return i; return INDEX_NONE;
}
int32 FString::ReplaceInline(const TCHAR* From, const TCHAR* To, ESearchCase::Type C) { const int32 M = FCString::Strlen(From); if (!M) return 0; int32 N = 0, At = 0; FString R; for (int32 i; (i = Find(From, C, ESearchDir::FromStart, At)) >= 0; At = i + M, ++N) { R.S.append(S, size_t(At), size_t(i - At)); R.S += To; } if (N) { R.S.append(S, size_t(At), S.npos); S = std::move(R.S); } return N; }
int32 FString::ParseIntoArray(TArray<FString>& Out, const TCHAR* Sep, bool bCull) const { const FString Me(*this); Out.Reset(); const int32 M = FCString::Strlen(Sep); int32 At = 0; if (M) for (int32 i; (i = Me.Find(Sep, ESearchCase::CaseSensitive, ESearchDir::FromStart, At)) >= 0; At = i + M) if (!bCull || i > At) Out.Add(Me.Mid(At, i - At)); if (!bCull || At < Me.Len()) Out.Add(Me.Mid(At)); return Out.Num(); }
int32 FString::ParseIntoArrayLines(TArray<FString>& Out, bool bCull) const { return Replace(TEXT("\r\n"), TEXT("\n")).Replace(TEXT("\r"), TEXT("\n")).ParseIntoArray(Out, TEXT("\n"), bCull); }
int32 FString::ParseIntoArrayWS(TArray<FString>& Out, const TCHAR* Extra, bool) const { const FString Me(*this); Out.Reset(); FString W; for (const TCHAR c : Me.S) if (FChar::IsWhitespace(c) || (Extra && *Extra && c == *Extra)) { if (!W.IsEmpty()) Out.Add(W); W.Empty(); } else W += c; if (!W.IsEmpty()) Out.Add(W); return Out.Num(); }
bool FCString::IsNumeric(const TCHAR* s) { return FString(s).IsNumeric(); }
bool FString::IsNumeric() const { size_t i = 0; if (i < S.size() && (S[i] == u'-' || S[i] == u'+')) ++i; if (i == S.size()) return false; bool bDot = false; for (; i < S.size(); ++i) if (S[i] == u'.') { if (bDot) return false; bDot = true; } else if (!FChar::IsDigit(S[i])) return false; return true; }
bool FString::ToBool() const { for (const TCHAR* T : {TEXT("True"), TEXT("Yes"), TEXT("On")}) if (*this == T) return true; return FCString::Atoi(**this) != 0; }
uint32 GetTypeHash(const FString& T) { uint32 H = 2166136261u; for (const TCHAR c : T.S) { H ^= uint32(FChar::ToUpper(c)); H *= 16777619u; } return H ^ H >> 15; }

namespace { struct FNames { std::vector<std::u16string> Text; std::unordered_map<std::u16string, int32> Map; FNames() { Text.push_back(u"None"); Map[u"none"] = 0; } }; FNames& Names() { static FNames* N = new FNames; return *N; } int32 NameOf(std::u16string_view T, bool bAdd) { if (T.empty()) return 0; check(T.size() < NAME_SIZE); std::u16string K(T); for (char16_t& c : K) c = FChar::ToLower(c); FNames& N = Names(); const auto It = N.Map.find(K); if (It != N.Map.end()) return It->second; if (!bAdd) return 0; const int32 I = int32(N.Text.size()); N.Text.emplace_back(T); N.Map.emplace(std::move(K), I); return I; } }
namespace
{
	/** The game makes names from the same few words in its code all the time. Each word is remembered by where it stands, and compared, because a buffer can hold another one by now. */
	template <class C> int32 KnownName(const C* T, bool bAdd, int32 (*Look)(const C*, bool))
	{
		struct FKnown { const C* At = nullptr; int32 Is = 0; uint8 Len = 0; C Text[39]; }; static FKnown All[4096];
		size_t N = 0; while (N < 39 && T[N]) ++N; if (N >= 39) return Look(T, bAdd);
		FKnown& K = All[(reinterpret_cast<uintptr_t>(T) >> 1) * 2654435761u >> 7 & 4095]; if (K.At == T && K.Len == N && !std::memcmp(K.Text, T, N * sizeof(C))) return K.Is;
		const int32 Is = Look(T, bAdd); if (Is || !N) { K.At = T; K.Is = Is; K.Len = uint8(N); std::memcpy(K.Text, T, N * sizeof(C)); } return Is;
	}
}
FName::FName(const TCHAR* T, EFindName F) : I(T ? KnownName<TCHAR>(T, F == FNAME_Add, [](const TCHAR* X, bool b) { return NameOf(X, b); }) : 0) {}
FName::FName(const ANSICHAR* T, EFindName F) : I(T ? KnownName<ANSICHAR>(T, F == FNAME_Add, [](const ANSICHAR* X, bool b) { return NameOf(FromUtf8(X, std::strlen(X)), b); }) : 0) {} FName::FName(int32 N, const TCHAR* T, EFindName F) : I(NameOf(std::u16string_view(T, size_t(N)), F == FNAME_Add)) {}
FName::FName(const TCHAR* T, int32 Number) { FString S(T); if (Number > 0) S.Appendf(TEXT("_%d"), Number - 1); I = NameOf(S.S, true); }
FString FName::ToString() const { return FString(std::u16string(Names().Text[size_t(I)])); } void FName::ToString(FString& S) const { S.S = Names().Text[size_t(I)]; } void FName::AppendString(FString& S) const { S.S += Names().Text[size_t(I)]; } uint32 FName::GetStringLength() const { return uint32(Names().Text[size_t(I)].size()); }
int32 FName::GetNumber() const { const std::u16string& T = Names().Text[size_t(I)]; const size_t U = T.rfind(u'_'); if (U == T.npos || U + 1 >= T.size()) return 0; int32 N = 0; for (size_t i = U + 1; i < T.size(); ++i) { if (!FChar::IsDigit(T[i])) return 0; N = N * 10 + (T[i] - u'0'); } return T[U + 1] == u'0' && T.size() > U + 2 ? 0 : N + 1; }
int32 FName::Compare(const FName& O) const { return I == O.I ? 0 : FCString::Stricmp(Names().Text[size_t(I)].c_str(), Names().Text[size_t(O.I)].c_str()); }
FString FName::NameToDisplayString(const FString& T, const bool bBool) { FString S = bBool && T.Len() > 1 && T[0] == u'b' && FChar::IsUpper(T[1]) ? T.Mid(1) : T, R; for (int32 i = 0; i < S.Len(); ++i) { const TCHAR c = S[i]; if (i && FChar::IsUpper(c) && !FChar::IsUpper(S[i - 1]) && S[i - 1] != u' ') R += u' '; R += c == u'_' ? u' ' : c; } return R; }

// ---- time
FDateTime FDateTime::Now() { FDateTime D; D.T = std::chrono::duration<double>(std::chrono::system_clock::now().time_since_epoch()).count(); return D; }
int32 FDateTime::Part_(const TCHAR* F) const { return FCString::Atoi(*ToString(F)); }
FString FDateTime::ToString(const TCHAR* F) const { const time_t S = time_t(std::floor(T)); tm M; gmtime_r(&S, &M); FString R; for (; *F; ++F) { if (*F != u'%' || !F[1]) { R += *F; continue; } switch (*++F) { case u'Y': R.Appendf(TEXT("%04d"), M.tm_year + 1900); break; case u'm': R.Appendf(TEXT("%02d"), M.tm_mon + 1); break; case u'd': R.Appendf(TEXT("%02d"), M.tm_mday); break; case u'H': R.Appendf(TEXT("%02d"), M.tm_hour); break; case u'M': R.Appendf(TEXT("%02d"), M.tm_min); break; case u'S': R.Appendf(TEXT("%02d"), M.tm_sec); break; default: R += *F; } } return R; }
/** The clock on the wall is the clock of the round. Otherwise a round would look different on a slow computer. */
double FPlatformTime::Seconds() { return 1000 + FApp::Now_; }

// ---- math
namespace { uint64 GRandom = 0x9E3779B97F4A7C15ull; }
void SeedRandom(uint64 S) { GRandom = S * 0x9E3779B97F4A7C15ull + 0x1234567; } uint64 RandomState_() { return GRandom; } uint32 NextRandomBits_() { uint64 Z = (GRandom += 0x9E3779B97F4A7C15ull); Z = (Z ^ (Z >> 30)) * 0xBF58476D1CE4E5B9ull; Z = (Z ^ (Z >> 27)) * 0x94D049BB133111EBull; return uint32((Z ^ (Z >> 31)) >> 32); } float NextRandom_() { return float(NextRandomBits_() >> 8) / float(0x00ffffff); }
const FIntPoint FIntPoint::ZeroValue(0, 0), FIntPoint::NoneValue(-1, -1); const FIntVector FIntVector::ZeroValue(0); const FVector2f FVector2f::ZeroVector(0, 0), FVector2f::UnitVector(1, 1), FVector2f::One(1, 1), FVector2f::Zero(0, 0); const FVector2D FVector2D::ZeroVector(0, 0), FVector2D::UnitVector(1, 1); const FVector3f FVector3f::ZeroVector(0.f);
const FVector FVector::ZeroVector(0, 0, 0), FVector::UpVector(0, 0, 1), FVector::ForwardVector(1, 0, 0), FVector::BackwardVector(-1, 0, 0), FVector::RightVector(0, 1, 0), FVector::LeftVector(0, -1, 0), FVector::OneVector(1, 1, 1), FVector::DownVector(0, 0, -1), FVector::XAxisVector(1, 0, 0), FVector::YAxisVector(0, 1, 0), FVector::ZAxisVector(0, 0, 1);
const FRotator FRotator::ZeroRotator(0, 0, 0); const FQuat FQuat::Identity(0, 0, 0, 1); const FMatrix FMatrix::Identity; const FTransform FTransform::Identity; const FColor FColor::White(255, 255, 255), FColor::Black(0, 0, 0), FColor::Red(255, 0, 0), FColor::Green(0, 255, 0), FColor::Blue(0, 0, 255), FColor::Yellow(255, 255, 0), FColor::Transparent(0, 0, 0, 0); const FLinearColor FLinearColor::White(1, 1, 1), FLinearColor::Black(0, 0, 0), FLinearColor::Red(1, 0, 0), FLinearColor::Green(0, 1, 0), FLinearColor::Blue(0, 0, 1), FLinearColor::Yellow(1, 1, 0), FLinearColor::Gray(0.5f, 0.5f, 0.5f), FLinearColor::Transparent(0, 0, 0, 0);
float FMath::PerlinNoise1D(float X) { const float Fl = std::floor(X); const int32 I = int32(Fl); X -= Fl; const auto G = [](int32 i, float x) { return (float(HashMix_(uint64(i & 255) + 77) & 15) / 7.5f - 1.f) * x; }; const float U = X * X * X * (X * (X * 6.f - 15.f) + 10.f); return Lerp(G(I, X), G(I + 1, X - 1.f), U) * 2.f; }
FRotator FMath::Lerp(const FRotator& A, const FRotator& B, float K) { return A + (B - A).GetNormalized() * K; }
float FMath::GetMappedRangeValueClamped(const FVector2f& I, const FVector2f& O, const float X) { return Lerp(O.X, O.Y, Clamp(GetRangePct(I.X, I.Y, X), 0.f, 1.f)); } double FMath::GetMappedRangeValueClamped(const FVector2D& I, const FVector2D& O, const double X) { return Lerp(O.X, O.Y, Clamp(GetRangePct(I.X, I.Y, X), 0.0, 1.0)); }
float FMath::FixedTurn(float Cur, float To, float Step) { if (Step == 0.f) return float(FRotator::ClampAxis(Cur)); float R = float(FRotator::ClampAxis(Cur)); const float C = R; To = float(FRotator::ClampAxis(To)); if (C > To) R = C - To < 180.f ? C - Min(C - To, Abs(Step)) : C + Min(To + 360.f - C, Abs(Step)); else R = To - C < 180.f ? C + Min(To - C, Abs(Step)) : C - Min(C + 360.f - To, Abs(Step)); return float(FRotator::ClampAxis(R)); }
FVector FMath::VInterpTo(const FVector& C, const FVector& T, float Dt, float S) { if (S <= 0) return T; const FVector D = T - C; return D.SizeSquared() < 1e-4 ? T : C + D * Clamp(Dt * S, 0.f, 1.f); } FVector FMath::VInterpConstantTo(const FVector& C, const FVector& T, float Dt, float S) { const FVector D = T - C; const double M = D.Size(), K = S * Dt; return M > K ? (K > 0 ? C + D * (K / M) : C) : T; } FVector2D FMath::Vector2DInterpTo(const FVector2D& C, const FVector2D& T, float Dt, float S) { if (S <= 0) return T; const FVector2D D = T - C; return D.SizeSquared() < 1e-4 ? T : C + D * Clamp(Dt * S, 0.f, 1.f); }
FRotator FMath::RInterpTo(const FRotator& C, const FRotator& T, float Dt, float S) { if (Dt == 0 || C == T) return C; if (S <= 0) return T; const FRotator D = (T - C).GetNormalized(); return D.IsNearlyZero() ? T : (C + D * Clamp(Dt * S, 0.f, 1.f)).GetNormalized(); } FQuat FMath::QInterpTo(const FQuat& C, const FQuat& T, float Dt, float S) { return S <= 0 || C.Equals(T) ? T : FQuat::Slerp(C, T, Clamp(S * Dt, 0.f, 1.f)); } FLinearColor FMath::CInterpTo(const FLinearColor& C, const FLinearColor& T, float Dt, float S) { return S <= 0 ? T : C + (T - C) * Clamp(Dt * S, 0.f, 1.f); }
FVector FMath::VRand() { FVector V; double L; do { V.X = FRand() * 2.f - 1.f; V.Y = FRand() * 2.f - 1.f; V.Z = FRand() * 2.f - 1.f; L = V.SizeSquared(); } while (L > 1.0 || L < 1e-4); return V * (1.0 / std::sqrt(L)); }
namespace { FVector Cone(const FVector& Dir, float Half, float U, float V) { if (Half <= 0) return Dir.GetSafeNormal(); const float Th = 2.f * UE_PI * U, Ph = std::fmod(std::acos(2.f * V - 1.f), Half); FMatrix M = FRotationMatrix(Dir.Rotation()); const FVector X = M.GetScaledAxis(EAxis::X), Z = M.GetScaledAxis(EAxis::Z); return X.RotateAngleAxis(Ph * 180.0 / UE_DOUBLE_PI, Z).RotateAngleAxis(Th * 180.0 / UE_DOUBLE_PI, X).GetSafeNormal(); } }
FVector FMath::VRandCone(const FVector& D, float H) { const float U = FRand(), V = FRand(); return Cone(D, H, U, V); } FVector FRandomStream::VRandCone(const FVector& D, float H) const { const float U = FRand(), V = FRand(); return Cone(D, H, U, V); }
FVector FMath::ClosestPointOnSegment(const FVector& P, const FVector& A, const FVector& B) { const FVector S = B - A; const double D1 = (P - A) | S; if (D1 <= 0) return A; const double D2 = S | S; return D2 <= D1 ? B : A + S * (D1 / D2); } float FMath::PointDistToSegment(const FVector& P, const FVector& A, const FVector& B) { return (P - ClosestPointOnSegment(P, A, B)).Size(); } float FMath::PointDistToSegmentSquared(const FVector& P, const FVector& A, const FVector& B) { return (P - ClosestPointOnSegment(P, A, B)).SizeSquared(); } float FMath::PointDistToLine(const FVector& P, const FVector& Dir, const FVector& O) { const FVector D = Dir.GetSafeNormal(); return (O + D * ((P - O) | D) - P).Size(); }
FVector FVector::RotateAngleAxisRad(double A, const FVector& Ax) const { const double S = std::sin(A), C = std::cos(A), O = 1 - C, XX = Ax.X * Ax.X, YY = Ax.Y * Ax.Y, ZZ = Ax.Z * Ax.Z, XY = Ax.X * Ax.Y, YZ = Ax.Y * Ax.Z, ZX = Ax.Z * Ax.X; return {(O * XX + C) * X + (O * XY - Ax.Z * S) * Y + (O * ZX + Ax.Y * S) * Z, (O * XY + Ax.Z * S) * X + (O * YY + C) * Y + (O * YZ - Ax.X * S) * Z, (O * ZX - Ax.Y * S) * X + (O * YZ + Ax.X * S) * Y + (O * ZZ + C) * Z}; }
FRotator FVector::ToOrientationRotator() const { return {std::atan2(Z, std::sqrt(X * X + Y * Y)) * (180.0 / UE_DOUBLE_PI), std::atan2(Y, X) * (180.0 / UE_DOUBLE_PI), 0}; } FRotator FVector::Rotation() const { return ToOrientationRotator(); } FQuat FVector::ToOrientationQuat() const { return ToOrientationRotator().Quaternion(); }
FQuat FRotator::Quaternion() const { const double K = UE_DOUBLE_PI / 360.0, P = std::fmod(Pitch, 360.0) * K, Y = std::fmod(Yaw, 360.0) * K, R = std::fmod(Roll, 360.0) * K, SP = std::sin(P), CP = std::cos(P), SY = std::sin(Y), CY = std::cos(Y), SR = std::sin(R), CR = std::cos(R); return {CR * SP * SY - SR * CP * CY, -CR * SP * CY - SR * CP * SY, CR * CP * SY - SR * SP * CY, CR * CP * CY + SR * SP * SY}; }
FRotator::FRotator(const FQuat& Q) { *this = Q.Rotator(); } FVector FRotator::RotateVector(const FVector& V) const { return Quaternion().RotateVector(V); } FVector FRotator::UnrotateVector(const FVector& V) const { return Quaternion().UnrotateVector(V); } FRotator FRotator::GetInverse() const { return Quaternion().Inverse().Rotator(); }
FRotator FQuat::Rotator() const { const double S = Z * X - W * Y, YY = 2 * (W * Z + X * Y), YX = 1 - 2 * (Y * Y + Z * Z), D = 180.0 / UE_DOUBLE_PI, T = 0.4999995; FRotator R; R.Yaw = std::atan2(YY, YX) * D; if (S < -T) { R.Pitch = -90; R.Roll = FRotator::NormalizeAxis(-R.Yaw - 2 * std::atan2(X, W) * D); } else if (S > T) { R.Pitch = 90; R.Roll = FRotator::NormalizeAxis(R.Yaw - 2 * std::atan2(X, W) * D); } else { R.Pitch = std::asin(2 * S) * D; R.Roll = std::atan2(-2 * (W * X + Y * Z), 1 - 2 * (X * X + Y * Y)) * D; } return R; }
FQuat::FQuat(const FMatrix& A) { const auto& M = A.M; const double T = M[0][0] + M[1][1] + M[2][2]; if (T > 0) { const double I = 1.0 / std::sqrt(T + 1), S = 0.5 * I; W = 0.5 / I; X = (M[1][2] - M[2][1]) * S; Y = (M[2][0] - M[0][2]) * S; Z = (M[0][1] - M[1][0]) * S; } else { int i = 0; if (M[1][1] > M[0][0]) i = 1; if (M[2][2] > M[i][i]) i = 2; const int j = (i + 1) % 3, k = (i + 2) % 3; const double I = 1.0 / std::sqrt(M[i][i] - M[j][j] - M[k][k] + 1), S = 0.5 * I; double Q[3]; Q[i] = 0.5 / I; Q[j] = (M[i][j] + M[j][i]) * S; Q[k] = (M[i][k] + M[k][i]) * S; X = Q[0]; Y = Q[1]; Z = Q[2]; W = (M[j][k] - M[k][j]) * S; } }
FQuat FQuat::Between_(const FVector& A, const FVector& B, double N) { const double w = N + (A | B); FQuat R; if (w >= 1e-6 * N) { const FVector C = A ^ B; R = FQuat(C.X, C.Y, C.Z, w); } else R = std::fabs(A.X) > std::fabs(A.Y) ? FQuat(-A.Z, 0, A.X, 0) : FQuat(0, -A.Z, A.Y, 0); R.Normalize(); return R; }
FQuat FQuat::Slerp(const FQuat& A, const FQuat& B, double T) { const double C0 = A | B, C = std::fabs(C0); double S0, S1; if (C < 0.9999) { const double O = std::acos(C), I = 1.0 / std::sin(O); S0 = std::sin((1 - T) * O) * I; S1 = std::sin(T * O) * I; } else { S0 = 1 - T; S1 = T; } if (C0 < 0) S1 = -S1; return (A * S0 + B * S1).GetNormalized(); }
FMatrix::FMatrix() { std::memset(M, 0, sizeof M); M[0][0] = M[1][1] = M[2][2] = M[3][3] = 1; } FMatrix::FMatrix(const FVector& x, const FVector& y, const FVector& z, const FVector& w) { const FVector* V[4] = {&x, &y, &z, &w}; for (int i = 0; i < 4; ++i) { M[i][0] = V[i]->X; M[i][1] = V[i]->Y; M[i][2] = V[i]->Z; M[i][3] = i == 3; } } FMatrix FMatrix::operator*(const FMatrix& B) const { FMatrix R; for (int i = 0; i < 4; ++i) for (int j = 0; j < 4; ++j) { R.M[i][j] = 0; for (int k = 0; k < 4; ++k) R.M[i][j] += M[i][k] * B.M[k][j]; } return R; }
FRotationMatrix::FRotationMatrix(const FRotator& R) { const FQuat Q = R.Quaternion(); static_cast<FMatrix&>(*this) = FMatrix(Q.GetAxisX(), Q.GetAxisY(), Q.GetAxisZ(), FVector()); } FTransform::FTransform(const FMatrix& m) : S(m.GetScaledAxis(EAxis::X).Size(), m.GetScaledAxis(EAxis::Y).Size(), m.GetScaledAxis(EAxis::Z).Size()) { R = FQuat(FMatrix(m.GetUnitAxis(EAxis::X), m.GetUnitAxis(EAxis::Y), m.GetUnitAxis(EAxis::Z), FVector())); T = FVector(m.M[3][0], m.M[3][1], m.M[3][2]); }
namespace { FVector Other(const FVector& A) { return std::fabs(A.Z) < 1 - 1e-4 ? FVector(0, 0, 1) : FVector(1, 0, 0); } FVector Second(const FVector& A, const FVector& B) { const FVector N = B.GetSafeNormal(); return std::fabs(std::fabs(A | N) - 1) < 1e-8 ? Other(A) : N; } FMatrix Axes(const FVector& X, const FVector& Y, const FVector& Z) { return FMatrix(X, Y, Z, FVector()); } }
FMatrix FRotationMatrix::MakeFromXZ(const FVector& A, const FVector& B) { const FVector X = A.GetSafeNormal(), N = Second(X, B), Y = (N ^ X).GetSafeNormal(); return Axes(X, Y, X ^ Y); } FMatrix FRotationMatrix::MakeFromXY(const FVector& A, const FVector& B) { const FVector X = A.GetSafeNormal(), N = Second(X, B), Z = (X ^ N).GetSafeNormal(); return Axes(X, Z ^ X, Z); } FMatrix FRotationMatrix::MakeFromYX(const FVector& A, const FVector& B) { const FVector Y = A.GetSafeNormal(), N = Second(Y, B), Z = (N ^ Y).GetSafeNormal(); return Axes(Y ^ Z, Y, Z); } FMatrix FRotationMatrix::MakeFromYZ(const FVector& A, const FVector& B) { const FVector Y = A.GetSafeNormal(), N = Second(Y, B), X = (Y ^ N).GetSafeNormal(); return Axes(X, Y, X ^ Y); } FMatrix FRotationMatrix::MakeFromZX(const FVector& A, const FVector& B) { const FVector Z = A.GetSafeNormal(), N = Second(Z, B), Y = (Z ^ N).GetSafeNormal(); return Axes(Y ^ Z, Y, Z); } FMatrix FRotationMatrix::MakeFromZY(const FVector& A, const FVector& B) { const FVector Z = A.GetSafeNormal(), N = Second(Z, B), X = (N ^ Z).GetSafeNormal(); return Axes(X, Z ^ X, Z); }
FMatrix FRotationMatrix::MakeFromX(const FVector& A) { return MakeFromXZ(A, Other(A.GetSafeNormal())); } FMatrix FRotationMatrix::MakeFromY(const FVector& A) { return MakeFromYZ(A, Other(A.GetSafeNormal())); } FMatrix FRotationMatrix::MakeFromZ(const FVector& A) { const FVector Z = A.GetSafeNormal(), X = (Other(Z) ^ Z).GetSafeNormal(); return Axes(X, Z ^ X, Z); }
FColor FColor::FromHex(const FString& H) { FString S = H; S.RemoveFromStart(TEXT("#")); const uint32 V = uint32(std::strtoul(ToUtf8(*S).c_str(), nullptr, 16)); return S.Len() == 8 ? FColor(uint8(V >> 24), uint8(V >> 16), uint8(V >> 8), uint8(V)) : FColor(uint8(V >> 16), uint8(V >> 8), uint8(V)); } FLinearColor FColor::ReinterpretAsLinear() const { return {float(R) / 255.f, float(G) / 255.f, float(B) / 255.f, float(A) / 255.f}; }
FLinearColor FLinearColor::FromSRGBColor(const FColor& C) { const auto L = [](uint8 V) { const float X = float(V) / 255.f; return X <= 0.04045f ? X / 12.92f : std::pow((X + 0.055f) / 1.055f, 2.4f); }; return {L(C.R), L(C.G), L(C.B), float(C.A) / 255.f}; } FColor FLinearColor::ToFColor(bool bS) const { const auto Q = [](float X) { return uint8(FMath::Clamp(X, 0.f, 1.f) * 255.999f); }; const auto L = [&](float X) { X = FMath::Clamp(X, 0.f, 1.f); return Q(!bS ? X : X <= 0.0031308f ? X * 12.92f : 1.055f * std::pow(X, 1.f / 2.4f) - 0.055f); }; return {L(R), L(G), L(B), Q(A)}; }
FLinearColor FLinearColor::LinearRGBToHSV() const { const float Lo = FMath::Min3(R, G, B), Hi = FMath::Max3(R, G, B), D = Hi - Lo; const float H = D == 0 ? 0 : Hi == R ? std::fmod((G - B) / D * 60.f + 360.f, 360.f) : Hi == G ? (B - R) / D * 60.f + 120.f : (R - G) / D * 60.f + 240.f; return {H, Hi == 0 ? 0 : D / Hi, Hi, A}; } FLinearColor FLinearColor::HSVToLinearRGB() const { const float H = R / 60.f, F = H - std::floor(H), V[4] = {B, B * (1 - G), B * (1 - F * G), B * (1 - (1 - F) * G)}; static const int S[6][3] = {{0, 3, 1}, {2, 0, 1}, {1, 0, 3}, {1, 2, 0}, {3, 1, 0}, {0, 1, 2}}; const int* I = S[int(H) % 6]; return {V[I[0]], V[I[1]], V[I[2]], A}; } FLinearColor FLinearColor::LerpUsingHSV(const FLinearColor& A, const FLinearColor& B, float K) { FLinearColor X = A.LinearRGBToHSV(), Y = B.LinearRGBToHSV(); if (X.R - Y.R > 180) Y.R += 360; else if (Y.R - X.R > 180) X.R += 360; FLinearColor Z = X + (Y - X) * K; Z.R = std::fmod(Z.R, 360.f); return Z.HSVToLinearRGB(); } FLinearColor FLinearColor::MakeFromHSV8(uint8 H, uint8 S, uint8 V) { return FLinearColor(float(H) * 360.f / 255.f, float(S) / 255.f, float(V) / 255.f).HSVToLinearRGB(); }

// ---- files
std::string FHarnessFiles::Project, FHarnessFiles::Saved; namespace { std::map<std::string, std::string>& Over() { static std::map<std::string, std::string> M; return M; } std::string U(const TCHAR* P) { return FHarnessFiles::Clean(ToUtf8(P)); } }
std::string FHarnessFiles::Clean(const std::string& P) { std::string R; for (const char c : P) { const char d = c == '\\' ? '/' : c; if (d == '/' && !R.empty() && R.back() == '/') continue; R += d; } return R; }
bool FHarnessFiles::Read(const std::string& P0, std::string& Out) { const std::string P = Clean(P0); const auto It = Over().find(P); if (It != Over().end()) { Out = It->second; return true; } const int F = open(P.c_str(), O_RDONLY); if (F < 0) return false; struct stat S; if (fstat(F, &S) || !S_ISREG(S.st_mode)) { close(F); return false; } Out.resize(size_t(S.st_size)); size_t N = 0; while (N < Out.size()) { const ssize_t R = read(F, &Out[N], Out.size() - N); if (R <= 0) break; N += size_t(R); } close(F); Out.resize(N); return true; } void FHarnessFiles::Put(const std::string& P, std::string C) { Over()[Clean(P)] = std::move(C); }
bool FParse::Param(const TCHAR* S, const TCHAR* P) { const FString T(S), K = FString(TEXT("-")) + P; for (int32 At = 0; (At = T.Find(K, ESearchCase::IgnoreCase, ESearchDir::FromStart, At)) >= 0; At += K.Len()) { const int32 E = At + K.Len(); if ((At == 0 || FChar::IsWhitespace(T[At - 1])) && (E == T.Len() || FChar::IsWhitespace(T[E]))) return true; } return false; }
bool FParse::Value(const TCHAR* S, const TCHAR* M, FString& Out, bool bStop, const TCHAR**) { const FString T(S); const int32 L = FCString::Strlen(M); for (int32 At = 0; (At = T.Find(M, ESearchCase::IgnoreCase, ESearchDir::FromStart, At)) >= 0; At += L) { if (At > 0 && FChar::IsAlnum(T[At - 1]) ) continue; int32 i = At + L; Out.Empty(); if (i < T.Len() && T[i] == u'"') { for (++i; i < T.Len() && T[i] != u'"'; ++i) Out += T[i]; } else for (; i < T.Len() && !FChar::IsWhitespace(T[i]) && !(bStop && (T[i] == u',' || T[i] == u')')); ++i) Out += T[i]; return true; } return false; }
FString FPaths::ProjectDir() { return FString(FHarnessFiles::Project.c_str()); } FString FPaths::ProjectSavedDir() { return FString(FHarnessFiles::Saved.c_str()); }
bool FPaths::FileExists(const FString& P) { const std::string N = U(*P); if (Over().count(N)) return true; struct stat S; return !stat(N.c_str(), &S) && S_ISREG(S.st_mode); } bool FPaths::DirectoryExists(const FString& P) { struct stat S; return !stat(U(*P).c_str(), &S) && S_ISDIR(S.st_mode); } FString FPaths::GetPath(const FString& P) { int32 i; return P.FindLastChar(u'/', i) ? P.Left(i) : FString(); } FString FPaths::GetCleanFilename(const FString& P) { int32 i; return P.FindLastChar(u'/', i) ? P.Mid(i + 1) : P; } FString FPaths::GetBaseFilename(const FString& P, bool b) { const FString N = b ? GetCleanFilename(P) : P; int32 i; return N.FindLastChar(u'.', i) ? N.Left(i) : N; } FString FPaths::GetExtension(const FString& P, bool bDot) { const FString N = GetCleanFilename(P); int32 i; return N.FindLastChar(u'.', i) ? N.Mid(bDot ? i : i + 1) : FString(); } FString FPaths::ChangeExtension(const FString& P, const FString& E) { int32 i; return P.FindLastChar(u'.', i) ? P.Left(i + 1) + E : P; }
bool FFileHelper::LoadFileToString(FString& Out, const TCHAR* P, int, uint32) { std::string B; if (!FHarnessFiles::Read(ToUtf8(P), B)) return false; if (B.size() >= 2 && uint8(B[0]) == 0xFF && uint8(B[1]) == 0xFE) Out.S.assign((const char16_t*)(B.data() + 2), (B.size() - 2) / 2); else Out.S = FromUtf8(B.data(), B.size()); return true; } bool FFileHelper::LoadFileToStringArray(TArray<FString>& Out, const TCHAR* P, int) { FString S; if (!LoadFileToString(S, P)) return false; S.ParseIntoArrayLines(Out, false); return true; } bool FFileHelper::LoadFileToArray(TArray<uint8>& Out, const TCHAR* P, uint32) { std::string B; if (!FHarnessFiles::Read(ToUtf8(P), B)) return false; Out = TArray<uint8>((const uint8*)B.data(), int32(B.size())); return true; }
namespace { void MakeFolders(const std::string& P) { for (size_t i = 1; (i = P.find('/', i)) != P.npos; ++i) mkdir(P.substr(0, i).c_str(), 0755); } bool WriteAll(const std::string& P, const void* D, size_t N, bool bAppend) { MakeFolders(P); FILE* F = std::fopen(P.c_str(), bAppend ? "ab" : "wb"); if (!F) return false; const bool b = std::fwrite(D, 1, N, F) == N; return std::fclose(F) == 0 && b; } }
bool FFileHelper::SaveStringToFile(const FString& S, const TCHAR* P, EEncodingOptions, IFileManager*, uint32 F) { const std::string B = ToUtf8(*S, size_t(S.Len())); return WriteAll(U(P), B.data(), B.size(), F & FILEWRITE_Append); } bool FFileHelper::SaveStringArrayToFile(const TArray<FString>& A, const TCHAR* P, EEncodingOptions E, IFileManager* M, uint32 F) { FString S; for (const FString& L : A) { S += L; S += TEXT("\n"); } return SaveStringToFile(S, P, E, M, F); } bool FFileHelper::SaveArrayToFile(TArrayView<const uint8> A, const TCHAR* P, IFileManager*, uint32 F) { return WriteAll(U(P), A.GetData(), size_t(A.Num()), F & FILEWRITE_Append); }
bool IFileManager::Delete(const TCHAR* P, bool, bool, bool) { return !unlink(U(P).c_str()); } bool IFileManager::Move(const TCHAR* To, const TCHAR* From, bool, bool, bool, bool) { return !rename(U(From).c_str(), U(To).c_str()); } uint32 IFileManager::Copy(const TCHAR* To, const TCHAR* From, bool) { std::string B; return FHarnessFiles::Read(ToUtf8(From), B) && WriteAll(U(To), B.data(), B.size(), false) ? 0u : 1u; } bool IFileManager::MakeDirectory(const TCHAR* P, bool) { MakeFolders(U(P) + "/"); return FPaths::DirectoryExists(P); } int64 IFileManager::FileSize(const TCHAR* P) { struct stat S; return stat(U(P).c_str(), &S) ? -1 : int64(S.st_size); } FDateTime IFileManager::GetTimeStamp(const TCHAR* P) { FDateTime D; struct stat S; if (!stat(U(P).c_str(), &S)) D.T = double(S.st_mtime); return D; } bool IFileManager::SetTimeStamp(const TCHAR* P, FDateTime D) { const utimbuf T = {time_t(D.T), time_t(D.T)}; return !utime(U(P).c_str(), &T); } bool IFileManager::DeleteDirectory(const TCHAR* P, bool, bool) { return !rmdir(U(P).c_str()); }
namespace { bool Matches(const char* P, const char* N) { for (; *P; ++P, ++N) { if (*P == '*') { for (;; ++N) { if (Matches(P + 1, N)) return true; if (!*N) return false; } } if (*P != '?' && *P != *N) return false; if (!*N) return false; } return !*N; } }
void IFileManager::FindFiles(TArray<FString>& Out, const TCHAR* W, bool bFiles, bool bDirs) { const std::string P = U(W); const size_t S = P.rfind('/'); const std::string Dir = S == P.npos ? "." : P.substr(0, S), Pat = S == P.npos ? P : P.substr(S + 1); std::vector<std::string> L; if (DIR* D = opendir(Dir.c_str())) { while (const dirent* E = readdir(D)) if (E->d_name[0] != '.' && Matches(Pat.c_str(), E->d_name)) { struct stat T; if (!stat((Dir + "/" + E->d_name).c_str(), &T) && (S_ISDIR(T.st_mode) ? bDirs : bFiles)) L.push_back(E->d_name); } closedir(D); } std::sort(L.begin(), L.end()); for (const std::string& N : L) Out.Add(FString(N.c_str())); } void IFileManager::FindFiles(TArray<FString>& Out, const TCHAR* Dir, const TCHAR* Ext) { FindFiles(Out, *(FString(Dir) / (Ext ? FString(TEXT("*.")) + FString(Ext).Replace(TEXT("."), TEXT("")) : FString(TEXT("*")))), true, false); }
bool HasAsset_(const FString& Path);
bool FPackageName::DoesPackageExist(const FString& Path, FString*, bool) { return Path != MissingPackage && HasAsset_(Path); }
FConfigCacheIni* GConfig = new FConfigCacheIni; FString GGameIni(TEXT("Game")), GGameUserSettingsIni(TEXT("GameUserSettings")), GEngineIni(TEXT("Engine")), GInputIni(TEXT("Input"));
bool FConfigCacheIni::Find_(const TCHAR* Section, const TCHAR* Key, FString& Out, const FString& File) { std::string B; if (!FHarnessFiles::Read(FHarnessFiles::Project + "/Config/Default" + ToUtf8(*File) + ".ini", B)) return false; TArray<FString> L; FString(FromUtf8(B.data(), B.size())).ParseIntoArrayLines(L); const FString Want = FString(TEXT("[")) + Section + TEXT("]"); bool bIn = false, bHit = false; for (const FString& X : L) { const FString T = X.TrimStartAndEnd(); if (T.StartsWith(TEXT(";"))) continue; if (T.StartsWith(TEXT("["))) bIn = T == Want; else if (bIn) { FString K, V; if (T.Split(TEXT("="), &K, &V) && K.TrimStartAndEnd() == Key) { Out = V.TrimStartAndEnd(); bHit = true; } } } return bHit; }
int32 FCompression::CompressMemoryBound(FName, int32 N) { return int32(compressBound(uLong(N))); }
bool FCompression::CompressMemory(FName, void* To, int32& ToN, const void* From, int32 FromN) { uLongf N = uLongf(ToN); if (compress((Bytef*)To, &N, (const Bytef*)From, uLong(FromN)) != Z_OK) return false; ToN = int32(N); return true; }
const FName NAME_Zlib(TEXT("Zlib")), NAME_Gzip(TEXT("Gzip")); bool FCompression::UncompressMemory(FName Kind, void* To, int32 ToN, const void* From, int32 FromN, int, int64) { z_stream Z; std::memset(&Z, 0, sizeof Z); if (inflateInit2(&Z, Kind == NAME_Gzip ? 31 : 15) != Z_OK) return false; Z.next_in = (Bytef*)From; Z.avail_in = uInt(FromN); Z.next_out = (Bytef*)To; Z.avail_out = uInt(ToN); const int R = inflate(&Z, Z_FINISH); inflateEnd(&Z); return R == Z_STREAM_END && Z.total_out == uLong(ToN); }

// ---- JSON
bool FJsonValue::TryGetString(FString& X) const { if (Type == EJson::String) X = S; else if (Type == EJson::Number) X = N == std::floor(N) && std::fabs(N) < 1e15 ? FString::Printf(TEXT("%lld"), int64(N)) : FString::SanitizeFloat(N, 0); else if (Type == EJson::Boolean) X = N != 0 ? TEXT("true") : TEXT("false"); else return false; return true; }
bool FJsonValue::CompareEqual(const FJsonValue& A, const FJsonValue& B) { if (A.Type != B.Type) return false; switch (A.Type) { case EJson::Number: case EJson::Boolean: return A.N == B.N; case EJson::String: return FStringRaw_(A.S) == FStringRaw_(B.S); case EJson::Array: if (A.A.Num() != B.A.Num()) return false; for (int32 i = 0; i < A.A.Num(); ++i) if (!CompareEqual(*A.A[i], *B.A[i])) return false; return true; case EJson::Object: if (A.O->Values.Num() != B.O->Values.Num()) return false; for (const auto& P : A.O->Values) { const auto* V = B.O->Values.Find(P.Key); if (!V || !CompareEqual(*P.Value, **V)) return false; } return true; default: return true; } }
struct FJsonIn_
{
	const char16_t *P, *E; int Depth = 0; void Skip() { while (P < E && FChar::IsWhitespace(*P)) ++P; }
	bool Str(FString& Out) { if (P >= E || *P != u'"') return false; ++P; while (P < E && *P != u'"') { char16_t c = *P++; if (c == u'\\' && P < E) { c = *P++; switch (c) { case u'n': c = u'\n'; break; case u't': c = u'\t'; break; case u'r': c = u'\r'; break; case u'b': c = 8; break; case u'f': c = 12; break; case u'u': { uint32 V = 0; for (int i = 0; i < 4 && P < E; ++i, ++P) { const char16_t h = FChar::ToLower(*P); V = V * 16 + uint32(FChar::IsDigit(h) ? h - u'0' : h - u'a' + 10); } c = char16_t(V); break; } default: break; } } FStringRaw_(Out) += c; } if (P >= E) return false; ++P; return true; }
	bool Val(TSharedPtr<FJsonValue>& Out)
	{
		Skip(); if (P >= E || ++Depth > 200) return false; TSharedPtr<FJsonValue> V = MakeShared<FJsonValue>(); Out = V; const char16_t c = *P;
		if (c == u'{') { ++P; V->Type = EJson::Object; V->O = MakeShared<FJsonObject>(); Skip(); if (P < E && *P == u'}') { ++P; --Depth; return true; } for (;;) { Skip(); FString K; if (!Str(K)) return false; Skip(); if (P >= E || *P++ != u':') return false; TSharedPtr<FJsonValue> X; if (!Val(X)) return false; V->O->Values.Add(UE::FSharedString(FStringView(K)), X); Skip(); if (P >= E) return false; if (*P == u',') { ++P; continue; } if (*P++ == u'}') break; return false; } }
		else if (c == u'[') { ++P; V->Type = EJson::Array; Skip(); if (P < E && *P == u']') { ++P; --Depth; return true; } for (;;) { TSharedPtr<FJsonValue> X; if (!Val(X)) return false; V->A.Add(X); Skip(); if (P >= E) return false; if (*P == u',') { ++P; continue; } if (*P++ == u']') break; return false; } }
		else if (c == u'"') { V->Type = EJson::String; if (!Str(V->S)) return false; }
		else { std::string W; while (P < E && *P < 128 && !FChar::IsWhitespace(*P) && *P != u',' && *P != u'}' && *P != u']') W += char(*P++); if (W == "true" || W == "false") { V->Type = EJson::Boolean; V->N = W == "true"; } else if (W == "null") V->Type = EJson::Null; else { char* End; V->N = std::strtod(W.c_str(), &End); if (W.empty() || *End) return false; V->Type = EJson::Number; } }
		--Depth; return true;
	}
};
namespace
{
	void Quote(FString& Out, FStringView S) { Out += u'"'; for (const char16_t c : S) if (c == u'"') Out += TEXT("\\\""); else if (c == u'\\') Out += TEXT("\\\\"); else if (c == u'\n') Out += TEXT("\\n"); else if (c == u'\r') Out += TEXT("\\r"); else if (c == u'\t') Out += TEXT("\\t"); else if (c < 32) Out.Appendf(TEXT("\\u%04x"), int32(c)); else Out += c; Out += u'"'; }
}
bool ParseJson_(const FString& T, TSharedPtr<FJsonValue>& V) { const std::u16string& Raw = FStringRaw_(T); FJsonIn_ I{Raw.data(), Raw.data() + Raw.size()}; if (!I.Val(V)) return false; I.Skip(); return I.P == I.E; }
void WriteJson_(FString& Out, const FJsonValue& V, bool bP, int32 D)
{
	++FJsonValue::Written;
	const auto Line = [&](int32 d) { if (bP) { Out += u'\n'; Out += FString::ChrN(d, u'\t'); } };
	switch (V.Type) { case EJson::String: Quote(Out, FStringView(V.S)); break; case EJson::Boolean: Out += V.N != 0 ? TEXT("true") : TEXT("false"); break; case EJson::Number: if (V.N == std::floor(V.N) && std::fabs(V.N) < 1e15) Out.Appendf(TEXT("%lld"), int64(V.N)); else if (std::isfinite(V.N)) Out.Appendf(TEXT("%.17g"), V.N); else Out += TEXT("0"); break;
	case EJson::Array: { Out += u'['; bool b = false; for (const auto& X : V.A) { if (b) Out += u','; b = true; Line(D + 1); WriteJson_(Out, *X, bP, D + 1); } if (b) Line(D); Out += u']'; break; } case EJson::Object: { Out += u'{'; bool b = false; for (const auto& X : V.O->Values) { if (b) Out += u','; b = true; Line(D + 1); Quote(Out, X.Key.ToView()); Out += bP ? TEXT(": ") : TEXT(":"); WriteJson_(Out, *X.Value, bP, D + 1); } if (b) Line(D); Out += u'}'; break; } default: Out += TEXT("null"); }
}
FCsvParser::FCsvParser(FString S)
{
	// cells are cut out in place: each one ends with a zero in Text
	const std::u16string& I = S.S; struct FCell { size_t At; bool bRowEnd; }; std::vector<FCell> C; Text.reserve(I.size() + 8); size_t i = 0; while (i < I.size()) { FCell K{Text.size(), false}; if (I[i] == u'"') { ++i; while (i < I.size()) { if (I[i] == u'"') { if (i + 1 < I.size() && I[i + 1] == u'"') { Text += u'"'; i += 2; continue; } ++i; break; } Text += I[i++]; } } while (i < I.size() && I[i] != u',' && I[i] != u'\n' && I[i] != u'\r') Text += I[i++]; Text += u'\0'; if (i >= I.size()) K.bRowEnd = true; else if (I[i] == u',') { ++i; if (i >= I.size()) { C.push_back(K); K = {Text.size(), true}; Text += u'\0'; } } else { K.bRowEnd = true; if (I[i] == u'\r' && i + 1 < I.size() && I[i + 1] == u'\n') ++i; ++i; } C.push_back(K); }
	bool bNew = true; for (const FCell& K : C) { if (bNew) Rows.AddDefaulted(); bNew = K.bRowEnd; Rows.Last().Add(Text.data() + K.At); }
}
FString FLinearColor::ToString() const { return FString::Printf(TEXT("(R=%f,G=%f,B=%f,A=%f)"), R, G, B, A); }
FName::FName(const ANSICHAR* S, int32 Number) : FName(*FString(S), Number) {}
