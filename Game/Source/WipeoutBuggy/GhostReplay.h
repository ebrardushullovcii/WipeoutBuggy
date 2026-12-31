#pragma once

#include "CoreMinimal.h"

// No targets, callbacks or live weapon instances survive in a recording. A repeated
// shot cannot fire another weapon, acquire a new target or spend the player's ammo.
struct FGhostFrame
{
	struct FImage
	{
		FName Of, Piece, Clip;
		FTransform At;
		float Time = 0, Fade = 1;
	};
	double When = 0;
	int32 Count = 0;
	FImage Images[8];

	// Blend successive poses of the same projectile. A different volley or a teleport cuts.
	FImage Pose(int32 Index, double Then, const FGhostFrame* Next) const
	{
		const FImage& A = Images[Index];
		if (!Next || Next->When - When > .1) return A;
		for (int32 i = 0; i < Next->Count; ++i)
		{
			const FImage& B = Next->Images[i];
			if (A.Of != B.Of || A.Piece != B.Piece || A.Clip != B.Clip
				|| FVector::DistSquared(A.At.GetLocation(), B.At.GetLocation()) > 500. * 500.) continue;
			FImage Out = A;
			const float U = float((Then - When) / (Next->When - When));
			Out.At.Blend(A.At, B.At, U);
			if (B.Time >= A.Time && B.Time - A.Time < .25f) Out.Time = FMath::Lerp(A.Time, B.Time, U);
			return Out;
		}
		return A;
	}

	void Add(FName Of, FName Piece, FName Clip, const FTransform& At, float Time, float Fade)
	{
		if (Count >= 8 || Of.IsNone() || Of == "GhostCars" || Of == "GhostArmy" || Of == "CarEffects" || Fade <= 0.f) return;
		// One of a volley, at most two distinct pieces per weapon.
		int32 Same = 0;
		for (int32 i = 0; i < Count; ++i)
			if (Images[i].Of == Of && (Images[i].Piece == Piece || ++Same == 2)) return;
		Images[Count++] = { Of, Piece, Clip, At, Time, Fade };
	}
};

struct FGhostImpact
{
	double When = 0;
	FName Of;
	FVector At = FVector::ZeroVector;
	float Radius = 0, Damage = 0;
};

// The two clocks are independent. Skipping a draw, or running headless, never changes combat.
template<class T, int32 Capacity>
struct TGhostHistory
{
	TArray<T> Items;
	int32 First = 0;
	void Clear() { Items.Reset(); First = 0; }
	const T& At(int32 I) const { return Items[(First + I) % Capacity]; }

	T* Sample(double When)
	{
		if (Items.Num() && When < At(Items.Num() - 1).When) Clear();
		if (Items.Num() && When - At(Items.Num() - 1).When < 1. / 30.) return nullptr;
		if (Items.IsEmpty()) Items.Reserve(Capacity);
		const int32 Slot = Items.Num() < Capacity ? Items.AddDefaulted() : First;
		if (Items.Num() == Capacity) First = (Slot + 1) % Capacity;
		Items[Slot].When = When;
		return &Items[Slot];
	}

	const T* Read(double When, const T** Next = nullptr) const
	{
		int32 Lo = 0, Hi = Items.Num();
		while (Lo < Hi)
		{
			const int32 Mid = (Lo + Hi) / 2;
			if (At(Mid).When <= When) Lo = Mid + 1;
			else Hi = Mid;
		}
		if (Next) *Next = Lo < Items.Num() ? &At(Lo) : nullptr;
		return Lo ? &At(Lo - 1) : nullptr;
	}
};

struct FGhostReplay
{
	static inline bool bEnabled = true;
	static inline int32 Visible = 6;
	static inline float DistantShare = .25f;
	bool bEquipped = false;
	TGhostHistory<FGhostFrame, 600> Frames;
	TGhostHistory<FGhostImpact, 600> Impacts;

	void Clear() { Frames.Clear(); Impacts.Clear(); }
	bool On() const { return bEquipped && bEnabled; }
	void Hit(double When, FName Of, const FVector& At, float Radius, float Damage)
	{
		if (!On() || Of.IsNone() || Of == "GhostCars" || Of == "GhostArmy") return;
		if (FGhostImpact* I = Impacts.Sample(When)) *I = { When, Of, At, Radius, Damage };
	}
};
