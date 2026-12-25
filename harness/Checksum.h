#pragma once
// Canonical 64-bit FNV-1a state checksum helper for determinism verification in the harness.
#include "Core.h"
#include <cstring>

struct FStateHash
{
	uint64 H = 0xcbf29ce484222325ull;

	void Bytes(const void* P, size_t N)
	{
		const auto* B = static_cast<const uint8*>(P);
		for (size_t i = 0; i < N; ++i) H = (H ^ B[i]) * 0x100000001b3ull;
	}
	void Add(int32 V) { Bytes(&V, sizeof(V)); }
	void Add(uint32 V) { Bytes(&V, sizeof(V)); }
	void Add(int64 V) { Bytes(&V, sizeof(V)); }
	void Add(uint64 V) { Bytes(&V, sizeof(V)); }
	void Add(bool V) { const uint8 B = V ? 1 : 0; Bytes(&B, 1); }
	void Add(float V)
	{
		if (V == 0.f) V = 0.f;
		uint32 U = 0;
		std::memcpy(&U, &V, sizeof(U));
		Add(U);
	}
	void Add(double V)
	{
		if (V == 0.0) V = 0.0;
		uint64 U = 0;
		std::memcpy(&U, &V, sizeof(U));
		Add(U);
	}
	void Add(const FVector& V) { Add(V.X); Add(V.Y); Add(V.Z); }
	void Add(const FVector2f& V) { Add(V.X); Add(V.Y); }
	void Add(const FRotator& R) { Add(R.Pitch); Add(R.Yaw); Add(R.Roll); }
	void Add(FName N)
	{
		const FString S = N.ToString();
		Add(int32(S.Len()));
		if (S.Len()) Bytes(*S, size_t(S.Len()) * sizeof(TCHAR));
	}
	FString Hex() const { return FString::Printf(TEXT("%016llx"), (unsigned long long)H); }
};
