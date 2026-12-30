#include "RaceTrack.h"
#include "Components/SceneComponent.h"

ARaceTrack::ARaceTrack()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
}

void ARaceTrack::BeginPlay()
{
	Super::BeginPlay();
	Bend.SetNumZeroed(Points.Num());
	for (int32 i = 3; i + 3 < Points.Num(); ++i)
	{
		const float In = (Points[i] - Points[i - 3]).Rotation().Yaw, Out = (Points[i + 3] - Points[i]).Rotation().Yaw;
		Bend[i] = FMath::DegreesToRadians(FMath::FindDeltaAngleDegrees(In, Out)) / (3.f * Step);
	}
	// Throw a car off every point at every speed, and see how far the road has bent away by the time it lands.
	constexpr float Fastest = 40.f, Room = 4.5f;
	Safe.Init(Fastest, Points.Num());
	for (int32 i = 1; i + 40 < Points.Num(); ++i)
	{
		if (GapAt(First + i * Step, 21.f) >= 0) continue; // the big jumps are straight
		const FVector2D From(Points[i]), Way = (FVector2D(Points[i + 1]) - FVector2D(Points[i - 1])).GetSafeNormal();
		const float Slope = (Points[i].Z - Points[i - 1].Z) * 0.01f / Step;
		for (float V = Fastest; V > 12.f; V -= 1.f)
		{
			int32 k = 1;
			for (; k < 38; ++k) { const float X = k * Step; if (Points[i].Z * 0.01f + Slope * X - 4.905f * FMath::Square(X / V) < Points[i + k].Z * 0.01f + 0.1f) break; }
			double Off = 1e9;
			for (int32 j = FMath::Max(k - 6, 0); j <= k + 6; ++j) if (Points.IsValidIndex(i + j)) Off = FMath::Min(Off, FVector2D::Distance(From + Way * (k * Step * 100.0), FVector2D(Points[i + j])) * 0.01);
			if (Off < Room + 1.f) { Safe[i] = V; break; } // the points are 2 m apart, which can look like up to a metre
		}
	}
}

float ARaceTrack::SafeAt(float S) const { return Safe.IsEmpty() ? 40.f : Safe[FMath::Clamp(FMath::RoundToInt((S - First) / Step), 0, Safe.Num() - 1)]; }

FVector ARaceTrack::At(float S, float U, int32 Cut, FVector* Dir) const
{
	const bool bCut = Cuts.IsValidIndex(Cut);
	const TArray<FVector>& P = bCut ? Cuts[Cut].Points : Points;
	if (P.Num() < 2) return FVector::ZeroVector;
	const float K = FMath::Clamp((bCut ? S : S - First) / Step, 0.f, P.Num() - 1.001f);
	const int32 i = (int32)K;
	const float F = K - i;
	const FVector D = (P[i + 1] - P[i]).GetSafeNormal();
	if (Dir) *Dir = D;
	const FVector R = (FVector::UpVector ^ D).GetSafeNormal();
	FVector Out = FMath::Lerp(P[i], P[i + 1], F) + R * U * 100.f;
	if (!bCut)
	{
		const float Tilt = FMath::Lerp(Bank[i], Bank[i + 1], F), W = FMath::Lerp(Half[i], Half[i + 1], F);
		Out.Z += (U * Tilt - 0.095f * FMath::Square(U / W)) * 100.f;
	}
	return Out;
}

float ARaceTrack::HalfAt(float S, int32 Cut) const
{
	const bool bCut = Cuts.IsValidIndex(Cut);
	const TArray<float>& H = bCut ? Cuts[Cut].Half : Half;
	return H.IsEmpty() ? 8.f : H[FMath::Clamp(FMath::RoundToInt((bCut ? S : S - First) / Step), 0, H.Num() - 1)];
}

float ARaceTrack::EdgeAt(float S) const
{
	const float Room = HalfAt(S) + 22.f;
	return Shoulder.IsEmpty() ? Room : FMath::Max(Room, Shoulder[FMath::Clamp(FMath::RoundToInt((S - First) / Step), 0, Shoulder.Num() - 1)] + 6.f);
}

bool ARaceTrack::BesideCut(const FVector& Where, float S, float Room) const
{
	for (int32 c = 0; c < Cuts.Num(); ++c)
	{
		const FRaceCut& C = Cuts[c];
		if (S < C.Start - 12.f || S > C.End + 12.f || C.Points.Num() < 2) continue;
		const FVector D = (C.Points.Last() - C.Points[0]).GetSafeNormal2D(), W = Where - C.Points[0];
		const float L = float(W | D) * 0.01f, V = float(W | (FVector::UpVector ^ D)) * 0.01f;
		// From below a deck there's no way back up.
		if (L > 0.f && L < C.Length && FMath::Abs(V) < HalfAt(L, c) + Room && Where.Z - At(L, 0.f, c).Z > -200.f) return true;
	}
	return false;
}

float ARaceTrack::BendAt(float S) const
{
	return Bend.IsEmpty() ? 0.f : Bend[FMath::Clamp(FMath::RoundToInt((S - First) / Step), 0, Bend.Num() - 1)];
}

float ARaceTrack::Around(const FVector& Where, float From, float To, float& OutU) const
{
	const int32 A = FMath::Clamp(FMath::FloorToInt((From - First) / Step), 0, Points.Num() - 2);
	const int32 B = FMath::Clamp(FMath::CeilToInt((To - First) / Step), A + 1, Points.Num() - 1);
	double Best = TNumericLimits<double>::Max();
	float S = From;
	for (int32 i = A; i < B; ++i)
	{
		const FVector2D P(Points[i]), D = FVector2D(Points[i + 1]) - P, W = FVector2D(Where) - P;
		const double T = FMath::Clamp((W | D) / D.SizeSquared(), 0.0, 1.0);
		const FVector2D Off = W - D * T;
		if (const double Far = Off.SizeSquared(); Far < Best)
		{
			Best = Far;
			S = First + (i + T) * Step;
			OutU = FMath::Sqrt(Far) * 0.01 * ((D ^ W) >= 0 ? 1.f : -1.f);
		}
	}
	return S;
}

void ARaceTrack::Follow(const FVector& Where, FTrackSpot& Spot) const
{
	if (Points.Num() < 2) return;
	// Looking only a little way around the last place means nobody can gain by hopping to another part of the course.
	float U = 0.f;
	float S = Around(Where, Spot.S - 45.f, Spot.S + 45.f, U);

	int32 On = -1;
	float L = 0.f, V = 0.f;
	for (int32 c = 0; c < Cuts.Num(); ++c)
	{
		const FRaceCut& C = Cuts[c];
		if (Spot.S < C.Start - 12.f || Spot.S > C.End + 12.f || C.Points.Num() < 2) continue;
		const FVector D = (C.Points.Last() - C.Points[0]).GetSafeNormal2D(), W = Where - C.Points[0];
		L = (W | D) * 0.01f;
		V = (W | (FVector::UpVector ^ D)) * 0.01f;
		// Join it well past the fork, once the two lines have separated. Stay on it until the join or a fall.
		const bool bWas = Spot.Cut == c;
		const float Room = HalfAt(L, c) + (bWas ? 3.f : 0.6f);
		const float Edge = HalfAt(S) - 0.6f;
		if (L > (bWas ? 6.f : 24.f) && L < C.Length - 6.f && FMath::Abs(V) < Room && FMath::Abs(U) > (bWas ? 0.f : Edge)
			&& (Where.Z - At(L, 0.f, c).Z) > -260.f) { On = c; break; }
	}
	Spot.Cut = On;
	if (On >= 0)
	{
		const FRaceCut& C = Cuts[On];
		Spot.CutS = L;
		Spot.S = FMath::Lerp(C.Start, C.End, L / C.Length);
		Spot.U = V;
		const FVector On2 = At(L, V, On, &Spot.Dir);
		Spot.Above = (Where.Z - On2.Z) * 0.01f;
		Spot.Half = HalfAt(L, On);
	}
	else
	{
		Spot.S = S;
		Spot.U = U;
		Spot.CutS = 0.f;
		Spot.Half = HalfAt(S);
		const FVector On2 = At(S, FMath::Clamp(U, -Spot.Half - 4.f, Spot.Half + 4.f), -1, &Spot.Dir);
		Spot.Above = (Where.Z - On2.Z) * 0.01f;
	}
	Spot.Right = (FVector::UpVector ^ Spot.Dir).GetSafeNormal();
}

FTrackSpot ARaceTrack::Find(const FVector& Where) const
{
	FTrackSpot Spot;
	if (Points.Num() < 2) return Spot;
	float U = 0.f;
	Spot.S = Around(Where, First, First + Points.Num() * Step, U);
	Follow(Where, Spot);
	return Spot;
}

int32 ARaceTrack::GapAt(float S, float Slack) const
{
	for (int32 i = 0; i < Lips.Num(); ++i) if (S > Lips[i] - Slack && S < Lips[i] + Gaps[i] + Slack) return i;
	return -1;
}

float ARaceTrack::ToLip(float S) const
{
	for (float L : Lips) if (L > S) return L - S;
	return 1e6f;
}

int32 ARaceTrack::Laps() const { return Lap > 0.f ? FMath::Max(FMath::CeilToInt((Length - LapFrom) / Lap), 1) : 1; }

int32 ARaceTrack::LapAt(float S) const { return Lap > 0.f ? FMath::Clamp(FMath::FloorToInt((S - LapFrom) / Lap) + 1, 1, Laps()) : 1; }

float ARaceTrack::SameSpot(float S, float Here) const
{
	if (Lap <= 0.f) return S;
	const FVector Place = At(S);
	float Best = S;
	for (int32 k = -Laps(); k <= Laps(); ++k)
	{
		// The last lap leaves the loop somewhere, so ask the line itself whether it really comes by here again.
		const float Other = S + k * Lap;
		if (Other < 0.f || Other > Length || FMath::Abs(Other - Here) >= FMath::Abs(Best - Here)) continue;
		if (FVector::DistSquared(At(Other), Place) < FMath::Square(150.0)) Best = Other;
	}
	return Best;
}

bool ARaceTrack::IsFirstCut(int32 Cut) const { return Cut <= 0 || LapAt(Cuts[Cut].Start) != LapAt(Cuts[Cut - 1].Start); }
