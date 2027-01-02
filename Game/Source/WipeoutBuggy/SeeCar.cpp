#include "SeeCar.h"
#include "WeaponShow.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Engine/World.h"
#include "LensRoom.h"
#include "GameFramework/PlayerController.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "SpeedSwitches.h"
#include "TunePanel.h"

FSeeCar::FView FSeeCar::From(const FVector& Eye, const FVector& Car, float CarSize, bool bCar)
{
	FView V;
	V.bAny = true; V.Eye = Eye;
	const FVector To = Car - Eye;
	const FVector2f Flat{ FVector2D(To) };
	V.Far = FMath::Max(Flat.Size(), 1.f);
	V.Way = Flat / V.Far;
	V.Drop = float(To.Z);
	V.Radius = FMath::Max(CarSize, 160.f) * Room; // the motorcycle is small, and needs as much room as a buggy to be found
	V.Until = V.Far - CarSize * 0.6f;
	V.bCar = bCar && V.Until > 0.f;
	return V;
}

FSeeCar::FView FSeeCar::Look(const UWorld* World)
{
	const APlayerController* PC = bOn && World ? World->GetFirstPlayerController() : nullptr;
	const ABuggyPawn* Car = PC ? Cast<ABuggyPawn>(PC->GetPawn()) : nullptr;
	if (!Car || PC->GetViewTarget() != Car) return FView();
	return From(Car->CameraSpot(), Car->GetActorLocation() + FVector(0, 0, 50), float(Car->Model().Hull.X) * Car->GetSize(), !Car->View.IsBehind());
}

/** Written while the crowd loads, and only read afterwards. */
static TMap<FName, FBox>& Known() { static TMap<FName, FBox> All; return All; }

void FSeeCar::Learn(FName Who, const FBox& Box)
{
	if (!Box.IsValid || Box.Max.Z < 100.) return;
	Known().Add(Who, Box);
	UE_LOG(LogTemp, Display, TEXT("SeeCar: %s is %.1f m long, %.1f m wide and %.1f m high, his middle %.1f, %.1f"), *Who.ToString(), Box.GetSize().X / 100., Box.GetSize().Y / 100., Box.Max.Z / 100., Box.GetCenter().X / 100., Box.GetCenter().Y / 100.);
}

FSeeCar::FBody FSeeCar::BodyOf(const FSurfer& S, float Share)
{
	FBody B;
	const FName Who = S.Info->Name;
	if (Who == "SurfVan") { B.Long = 640.f; B.Wide = 330.f; B.Tall = 700.f; }
	else if (Who == "SurferKing" || Who == "PlanetGouda" || Who == "RiggedRita" || Who == "RedLightFred" || Who == "Lefty") B.Long = B.Wide = 340.f;
	else if (Who == "SharkRider" || Who == "LordThermidor") B.Long = 330.f;
	else if (Who == "ExcessBaggage") { const float K = S.Model % 4 == 0 ? 1.f : S.Model % 4 == 1 ? .7f : .4f; B.Long *= K; B.Wide *= K; B.Tall *= K; }
	FVector2f Mid = FVector2f::ZeroVector;
	if (const FBox* Is = Known().Find(Who))
	{
		const FVector Half = Is->GetExtent() * Share, At = Is->GetCenter() * Share;
		B.Long = float(Half.X); B.Wide = float(Half.Y); B.Tall = float(Is->Max.Z) * Share; Mid = FVector2f(float(At.X), float(At.Y)) * S.Size;
	}
	B.Long *= S.Size; B.Wide *= S.Size; B.Tall *= S.Size;
	B.At = S.Pos;
	const float Yaw = FMath::DegreesToRadians(S.Yaw);
	B.Way = FVector2f(FMath::Cos(Yaw), FMath::Sin(Yaw));
	B.At += FVector(B.Way.X * Mid.X - B.Way.Y * Mid.Y, B.Way.Y * Mid.X + B.Way.X * Mid.Y, 0.);
	return B;
}

float FSeeCar::FreeOf(const FBody& B, const FVector& From, const FVector& To, float Grow)
{
	const auto Own = [&B](const FVector& P) { const FVector D = P - B.At; return FVector(D.X * B.Way.X + D.Y * B.Way.Y, D.Y * B.Way.X - D.X * B.Way.Y, D.Z); };
	const FVector A = Own(From), Step = Own(To) - A, Low(-B.Long - Grow, -B.Wide - Grow, -Grow), High(B.Long + Grow, B.Wide + Grow, B.Tall + Grow);
	double Enter = 0., Leave = 1.;
	for (int32 i = 0; i < 3; ++i)
	{
		if (FMath::Abs(Step[i]) < 1e-6) { if (A[i] < Low[i] || A[i] > High[i]) return 1.f; continue; }
		double T0 = (Low[i] - A[i]) / Step[i], T1 = (High[i] - A[i]) / Step[i];
		if (T0 > T1) Swap(T0, T1);
		Enter = FMath::Max(Enter, T0); Leave = FMath::Min(Leave, T1);
		if (Enter > Leave) return 1.f;
	}
	return float(Enter);
}

bool FSeeCar::EdgeCovers(const FView& View, const FSurfer& S, const FVector& Foot, const FVector& ToCar)
{
	if (EdgeShare <= BodyShare) return false;
	FBody Body = BodyOf(S, EdgeShare);
	Body.At += Foot - S.Pos;
	const FVector Side(-View.Way.Y * View.Radius * .7f, View.Way.X * View.Radius * .7f, 0.);
	int32 Covered = 0;
	for (int32 i = -1; i <= 1; ++i) Covered += FreeOf(Body, View.Eye, View.Eye + ToCar + Side * i, 0.f) < 1.f;
	return Covered >= 2;
}

float FSeeCar::Keep(const FView& View, FSurfer& S, const FVector& Foot, float Wide, float Dt)
{
	if (S.Info->bBoss)
	{
		// ViewHold counts how long he has been in the way. The camera needs a moment to rise, and until then he is simply there, solid.
		FBody Body;
		if (View.bAny) { Body = BodyOf(S); Body.At += Foot - S.Pos; }
		const FVector ToCar = FVector(View.Way.X, View.Way.Y, 0.) * View.Until + FVector(0, 0, View.Drop);
		const bool bInside = View.bAny && FreeOf(Body, View.Eye, View.Eye + FVector(0, 0, 1), BossLens) < 1.f;
		const bool bBetween = View.bCar && (FreeOf(Body, View.Eye, View.Eye + ToCar, 0.f) < 1.f || EdgeCovers(View, S, Foot, ToCar));
		// Road Trip: one who is right in front of the lens fills the whole picture, with surfers all around the car. He goes four times as soon.
		const bool bFills = bBetween && FWeaponShow::MostOfView > 0.f && FVector::DistSquared2D(Body.At, View.Eye) < FMath::Square(FMath::Max(Body.Long, Body.Wide) * 2.);
		S.ViewHold = bInside ? FMath::Max(S.ViewHold + Dt, BossWait + 0.01f) : bBetween ? S.ViewHold + (bFills ? Dt * 4.f : Dt) : FMath::Max(FMath::Min(S.ViewHold, BossWait + 0.4f) - Dt, 0.f);
		const float Goal = S.ViewHold > BossWait && !bOnlyCounts ? 0.f : 1.f;
		S.ViewSize = FMath::FInterpConstantTo(S.ViewSize, Goal, Dt, 7.f);
		return S.ViewSize;
	}
	if (!View.bAny && S.ViewSize >= 1.f) { S.ViewHold = 0.f; return 1.f; }
	// With what they hold: a board beside them, and noodles or a flag above.
	const float Broad = FMath::Max(Wide, 1.f);
	if (View.bAny && Hides(View, Foot, 75.f * Broad * S.Size, 300.f * FMath::Min(Broad, 2.f) * S.Size)) S.ViewHold = 0.4f; else S.ViewHold -= Dt;
	const float Least = FMath::Clamp(Small, 0.f, 1.f);
	float To = S.ViewHold > 0.f && !bOnlyCounts ? Least : 1.f;
	// Road Trip: nobody fills the picture because they fly or run past right in front of the lens.
	if (To >= 1.f && FWeaponShow::MostOfView > 0.f && View.bAny && FVector::DistSquared(Foot, View.Eye) < FMath::Square(1200.))
		To = FMath::Max(FMath::Sqrt(FWeaponShow::Fits(Foot + FVector(0, 0, 90.f * S.Size), FVector(45.f * Broad, 45.f * Broad, 90.f) * S.Size)), Least);
	S.ViewSize = FMath::FInterpTo(S.ViewSize, To, Dt, To < S.ViewSize ? 12.f : 4.f);
	if (FMath::Abs(S.ViewSize - To) < 0.01f) S.ViewSize = To;
	return S.ViewSize;
}

float FSeeCar::Fit(const FView& View, const FSurfer& S, const FVector& Foot)
{
	if (!View.bAny || !S.Info->bBoss || FLensRoom::Most <= 0.f) return 1.f;
	const FBody B = BodyOf(S, 1.f); // with all that sticks out, such as the captain's kite
	return FMath::Max(FLensRoom::Fit(B.At + Foot - S.Pos + FVector(0, 0, B.Tall * 0.5f), FVector(B.Long, B.Wide, B.Tall * 0.5f), FLensRoom::Giants), 0.45f);
}

void FSeeCar::Apply(const FSurfer& S, float Keep, FTransform& At, FTransform& Was, float& Fade)
{
	if (S.Info->bBoss) { Fade *= Keep; return; }
	const float Size = FMath::Max(Keep, 0.001f);
	At.SetScale3D(At.GetScale3D() * Size);
	Was.SetScale3D(Was.GetScale3D() * Size);
}

// What it costs and what it looks like without: -SpeedTest=crowd_1000 -SpeedOwnCamera -SpeedCompare=CarHidden
static FDelayedAutoRegisterHelper SeeCarSwitch(EDelayedRegisterRunPhase::ObjectSystemReady, []
{
	FCoreDelegates::GetOnPostEngineInit().AddLambda([]
	{
		FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
		Sw.Key = "CarHidden"; Sw.Category = TEXT("Camera"); Sw.Title = TEXT("Surfers between the camera and the car hide it, as until 28 December");
		Sw.bOffFirst = true;
		Sw.bPrice = true; // only to compare, never saved. For good it's a line on the page Camera
		// The third keeps the camera where it is with the rule, so it shows what the rule alone costs. The second also has less in the picture, because the camera stays lower.
		Sw.Choices = { { TEXT("Off"), 0.f }, { TEXT("On"), 1.f }, { TEXT("On, but the camera rises all the same"), 2.f } };
		Sw.Apply = [](float V) { FSeeCar::bOn = V < 0.5f || V > 1.5f; FSeeCar::bOnlyCounts = V > 1.5f; };
	});
});

static FTunePageMaker SeeCarLines(TEXT("Camera"), 20, [](FTunePage& P, UTunePanel& Panel)
{
	P.Switch(TEXT("Surfers between the camera and your car get small, so you always see the car"), "SeeCar", [] { return FSeeCar::bOn; }, [](bool b) { FSeeCar::bOn = b; }).Starts(1).EveryCar();
	P.Number(TEXT("So much of their size those surfers keep"), TEXT("%"), "SeeCarSize", 5, 0, 100, 0, [] { return FSeeCar::Small * 100.0; }, [](double V) { FSeeCar::Small = float(V / 100.0); }).Starts(30).EveryCar();
	P.Number(TEXT("So far it rises over a boss, before it comes closer instead"), TEXT("°"), "SeeCarBossRise", 5, 0, 60, 0, [] { return double(FSeeCar::BossRise); }, [](double V) { FSeeCar::BossRise = float(V); }).Starts(18).EveryCar();
	P.Number(TEXT("So far it steps aside for a boss"), TEXT("°"), "SeeCarBossSide", 3, 0, 60, 0, [] { return double(FSeeCar::BossSide); }, [](double V) { FSeeCar::BossSide = float(V); }).Starts(18).EveryCar();
	P.Number(TEXT("How big a boss counts for that, of the room his moves need"), TEXT("%"), "SeeCarBossBody", 5, 30, 120, 0, [] { return FSeeCar::BodyShare * 100.0; }, [](double V) { FSeeCar::BodyShare = float(V / 100.0); }).Starts(75).EveryCar();
	P.Number(TEXT("And how much of him counts when most of your car is behind it"), TEXT("%"), "SeeCarBossEdge", 5, 30, 120, 0, [] { return FSeeCar::EdgeShare * 100.0; }, [](double V) { FSeeCar::EdgeShare = float(V / 100.0); }).Starts(75).EveryCar();
	P.Number(TEXT("So far below the middle of the picture your car gets then, so you still see ahead"), TEXT("°"), "SeeCarBossLow", 2, 0, 28, 0, [] { return double(FSeeCar::BossLow); }, [](double V) { FSeeCar::BossLow = float(V); }).Starts(18).EveryCar();
	P.Number(TEXT("A boss with no room beside him isn't drawn after"), TEXT("s"), "SeeCarBossWait", 0.1, 0, 5, 1, [] { return double(FSeeCar::BossWait); }, [](double V) { FSeeCar::BossWait = float(V); }).Starts(0.7).EveryCar();
	P.Number(TEXT("How much room around the car stays clear of them"), TEXT("%"), "SeeCarRoom", 10, 30, 250, 0, [] { return FSeeCar::Room * 100.0; }, [](double V) { FSeeCar::Room = float(V / 100.0); }).Starts(110).EveryCar();
	P.Number(TEXT("So far the camera rises for them, next to a thick crowd"), TEXT("%"), "SeeCarRises", 10, 0, 100, 0, [] { return FSeeCar::Rise * 100.0; }, [](double V) { FSeeCar::Rise = float(V / 100.0); }).Starts(50).EveryCar();
	P.Number(TEXT("It has risen that far with this many of them in the way"), TEXT("surfers"), "SeeCarRise", 1, 1, 100, 0, [] { return double(FSeeCar::RiseAt); }, [](double V) { FSeeCar::RiseAt = float(V); }).Starts(14).EveryCar();
	P.Number(TEXT("Surfers in the way right now"), TEXT(""), NAME_None, 1, 0, 1000, 0, [] { return double(FSeeCar::Now); }, [](double) {}).OnlyShown();
});
