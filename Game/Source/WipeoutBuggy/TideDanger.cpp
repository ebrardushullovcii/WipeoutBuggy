// The last stretch of a road and the tank at its end show that a crowd gets close, before it costs lives: red curbs whose lights run to the tank, a tank whose eyes jump, and water
// that swashes over. The more lives the crowd would take out of those that are left, the stronger it is. Only for show: it reads the match and changes nothing.
#include "TideCrew.h"
#include "FxField.h"
#include "RoundGame.h"
#include "TankActor.h"
#include "TideMarks.h"

namespace TideDangerLocal
{
	/** From this share of the road on somebody counts, and from Close on all the way. */
	constexpr float From = .68f, Close = .88f;
	/** A crowd that would take this share of the lives left is as bad as it gets. */
	constexpr float Worst = .5f;
	constexpr float Step = 44.f, Aside = 41.f; // on the board
	const FLinearColor Red(1.f, .03f, .01f), Water(.06f, .42f, .85f);
}

void ATideCrew::DrawDanger(float Dt)
{
	using namespace TideDangerLocal;
	const TArray<ATankActor*, TInlineAllocator<2>> All = Tanks();
	const int32 Roads = int32(Match->Roads.size());
	if (Dangers.Num() != Roads) { Dangers.Reset(); Dangers.SetNumZeroed(Roads); }
	TArray<float, TInlineAllocator<4>> Takes;
	Takes.SetNumZeroed(Roads);
	if (bDanger && !bEnded) for (const Tide::Unit& U : Match->Pack)
	{
		if (U.Health <= 0 || U.Under > 0 || !Takes.IsValidIndex(U.Way)) continue;
		const float Near = FMath::SmoothStep(From, Close, U.Along / FMath::Max(Match->Roads[U.Way].Length, 1.f));
		if (Near > 0.f) Takes[U.Way] += Near * (U.Boss() ? FMath::Max(1.f, Tide::Visitors[U.Type].Leak * U.Health / U.Max) : float(Tide::Visitors[U.Type].Leak));
	}
	float Most = 0.f, Tank[2] = { 0.f, 0.f };
	for (int32 R = 0; R < Roads; ++R)
	{
		// It comes at once and goes slowly.
		const float Want = FMath::Clamp(Takes[R] / (Worst * FMath::Max(Match->Life, 1)), 0.f, 1.f);
		Dangers[R] = FMath::FInterpTo(Dangers[R], Want, Dt, Want > Dangers[R] ? 7.f : 1.8f);
		if (Dangers[R] < .004f) Dangers[R] = 0.f;
		Most = FMath::Max(Most, Dangers[R]);
		float& Its = Tank[All.Num() > 1 && R == 1 ? 1 : 0];
		Its = FMath::Max(Its, Dangers[R]);
	}
	DangerRun = FMath::Fmod(DangerRun + Dt * (1.1f + 1.6f * Most), 1000.f);
	for (int32 R = 0; R < Roads; ++R)
	{
		const float D = Dangers[R];
		if (D <= 0.f) continue;
		const Tide::Trail& Road = Match->Roads[R];
		const float In = FMath::Clamp(D * 5.f, 0.f, 1.f); // they grow out of the ground
		for (float S = Road.Length * (From + .04f); S < Road.Length - 70.f; S += Step)
		{
			const FVector Back = At(Road.At(S - Step * .5f)), Front = At(Road.At(S + Step * .5f)), Mid = (Back + Front) * .5;
			const FVector Way = (Front - Back).GetSafeNormal2D(), Out(-Way.Y, Way.X, 0);
			const float Phase = FMath::Frac(DangerRun - S / (Step * 7.f)), Lit = FMath::Square(FMath::Max(1.f - Phase * 1.6f, 0.f));
			for (const float Side : { -1.f, 1.f })
			{
				const FVector Where = Mid + Out * (Side * Aside * Unit);
				Marks.Curb(FVector(Where.X, Where.Y, At(Road.At(S) + Tide::Point{ float(Where.Y - Mid.Y), float(Mid.X - Where.X) } * (1.f / Unit)).Z), Way.Rotation().Yaw, FVector::Dist2D(Back, Front) * 1.02f, (.35f + .65f * D) * (.25f + .75f * Lit * (1.f - Hush)), In * FMath::Lerp(.7f, 1.35f, D) * (1.f - .3f * Hush));
			}
		}
	}
	for (int32 I = 0; I < All.Num(); ++I)
	{
		All[I]->Scared = Tank[I];
		const FVector Foot = All[I]->GetActorLocation();
		const float Beat = .6f + .4f * FMath::Sin(DangerRun * PI * 2.f), Gone = 1.f - FMath::Clamp(TankWas[I], 0.f, 1.f);
		if (bDanger && !bEnded && Gone > .04f)
		{
			// What it has lost lies around it: the puddle grows with every life, and in the last quarter the ground under it glows red all the time.
			const float Wide = FMath::Sqrt(Gone) * 2100.f * TankSize;
			for (int32 K = 0; K < 6; ++K)
			{
				const float A = K * 2.4f + I;
				const FVector Where = Foot + FVector(FMath::Cos(A), FMath::Sin(A), 0) * (Wide * (K ? .62f : 0.f));
				Round->Effects->Disc(Where + FVector(0, 0, 18. + K), Wide * (K ? .5f + .09f * (K % 3) : .95f), Water, .62f);
			}
			if (Gone > .75f) Round->Effects->Disc(Foot + FVector(0, 0, 36), 1900.f * TankSize, Red, .5f * Beat);
		}
		if (Tank[I] <= 0.f) { Spills[I] = .4f; continue; }
		Round->Effects->Disc(Foot + FVector(0, 0, 40), (1500.f + 500.f * Beat) * TankSize * (.7f + .5f * Tank[I]), Red, .65f * Tank[I] * Beat);
		// Some of the water goes over the rim.
		if ((Spills[I] -= Dt) > 0.f || Tank[I] < .25f) continue;
		Spills[I] = FMath::Lerp(.9f, .28f, Tank[I]);
		const float A = FMath::FRandRange(0.f, 2.f * PI);
		Round->Effects->Splash(Foot + FVector(FMath::Cos(A) * 620., FMath::Sin(A) * 620., 2150.) * TankSize, .8f + .9f * Tank[I]);
	}
}
