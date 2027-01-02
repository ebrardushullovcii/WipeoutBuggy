#pragma once

#include "CoreMinimal.h"

/** Puts numbers into a packet, lowest byte first on every device. */
struct FRaceWriter
{
	TArray<uint8> B;
	void U8(uint32 V) { B.Add(uint8(V)); }
	void U16(uint32 V) { U8(V & 255); U8((V >> 8) & 255); }
	void U32(uint32 V) { U16(V & 65535); U16(V >> 16); }
	void I8(int32 V) { U8(uint8(int8(FMath::Clamp(V, -127, 127)))); }
	void I16(int32 V) { U16(uint16(int16(FMath::Clamp(V, -32767, 32767)))); }
	void I24(int32 V) { const uint32 W = uint32(FMath::Clamp(V, -8388607, 8388607)); U16(W & 65535); U8((W >> 16) & 255); }
	void F32(float V) { uint32 W; FMemory::Memcpy(&W, &V, 4); U32(W); }
	/** In steps of 1/K. */
	void Step(double V, double K) { I16(FMath::RoundToInt(float(V * K))); }
	void Vector(const FVector& V, double K) { Step(V.X, K); Step(V.Y, K); Step(V.Z, K); }
	/** A place on the map, to half a millimetre, up to four kilometres away. */
	void Place(const FVector& V) { for (const double A : { V.X, V.Y, V.Z }) I24(int32(FMath::RoundToDouble(A * 20.))); }
	/** A turn in six bytes: the three smaller parts of it, 15 bits each. The biggest follows from them. */
	void Turn(FQuat Q)
	{
		Q.Normalize();
		const double P[4] = { Q.X, Q.Y, Q.Z, Q.W };
		int32 Big = 0;
		for (int32 i = 1; i < 4; ++i) if (FMath::Abs(P[i]) > FMath::Abs(P[Big])) Big = i;
		uint64 All = uint64(Big);
		for (int32 i = 0; i < 4; ++i) if (i != Big)
			All = (All << 15) | uint64(FMath::Clamp(int32(FMath::RoundToDouble((P[Big] < 0. ? -P[i] : P[i]) * 23169.)) + 16384, 0, 32767)); // 23169: 16384 times the root of 2
		U32(uint32(All & 0xffffffff)); U16(uint32(All >> 32));
	}
	/** Letters, at most Most of them. Plain ones take one byte. */
	void Text(const FString& S, int32 Most = 40)
	{
		const FString Cut = S.Left(Most);
		U8(Cut.Len());
		for (const TCHAR C : Cut) if (uint32(C) < 128) U8(uint32(C)); else { U8(128); U16(uint32(C) & 65535); }
	}
	void Name(FName N) { Text(N.IsNone() ? FString() : N.ToString()); }
};

/** Takes them out again. Whatever somebody sends, this never reads past the end: bBad says so, and everything is zero from there on. */
struct FRaceReader
{
	const uint8* P = nullptr;
	int32 Num = 0, At = 0;
	bool bBad = false;
	FRaceReader(const uint8* In, int32 N) : P(In), Num(N) {}
	explicit FRaceReader(const TArray<uint8>& In) : P(In.GetData()), Num(In.Num()) {}
	int32 Left() const { return Num - At; }
	uint32 U8() { if (bBad || At >= Num) { bBad = true; return 0; } return P[At++]; }
	uint32 U16() { const uint32 L = U8(); return L | (U8() << 8); }
	uint32 U32() { const uint32 L = U16(); return L | (U16() << 16); }
	int32 I8() { return int8(uint8(U8())); }
	int32 I16() { return int16(uint16(U16())); }
	int32 I24() { const uint32 L = U16(), W = L | (U8() << 16); return int32(W << 8) >> 8; }
	float F32() { const uint32 W = U32(); float V; FMemory::Memcpy(&V, &W, 4); if (!FMath::IsFinite(V)) { bBad = true; return 0.f; } return V; }
	double Step(double K) { return I16() / K; }
	FVector Vector(double K) { const double X = Step(K), Y = Step(K), Z = Step(K); return FVector(X, Y, Z); }
	FVector Place() { const double X = I24() / 20., Y = I24() / 20., Z = I24() / 20.; return FVector(X, Y, Z); }
	FQuat Turn()
	{
		uint64 All = U32(); All |= uint64(U16()) << 32;
		const int32 Big = int32((All >> 45) & 3);
		double Q[4] = {}, Sum = 0.;
		for (int32 i = 3; i >= 0; --i) if (i != Big) { Q[i] = (int32(All & 32767) - 16384) / 23169.; Sum += Q[i] * Q[i]; All >>= 15; }
		Q[Big] = FMath::Sqrt(FMath::Max(1. - Sum, 0.));
		FQuat Out(Q[0], Q[1], Q[2], Q[3]);
		Out.Normalize();
		return Out;
	}
	FString Text(int32 Most = 40)
	{
		const int32 N = int32(U8());
		if (N > Most || Left() < N) { bBad = true; return FString(); }
		FString S;
		for (int32 i = 0; i < N; ++i) { const uint32 First = U8(); const TCHAR C = TCHAR(First < 128 ? First : U16()); if (C >= 32 && C != 127) S.AppendChar(C); }
		return S;
	}
	FName Name() { const FString S = Text(); return S.IsEmpty() ? NAME_None : FName(*S); }
};
