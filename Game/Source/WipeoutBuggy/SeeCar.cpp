#include "SeeCar.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Engine/World.h"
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

float FSeeCar::Keep(const FView& View, FSurfer& S, const FVector& Foot, float Wide, float Dt)
{
	if (!View.bAny && S.ViewSize >= 1.f) { S.ViewHold = 0.f; return 1.f; }
	// With what they hold: a board beside them, and noodles or a flag above.
	const float Broad = FMath::Max(Wide, 1.f);
	if (View.bAny && Hides(View, Foot, 75.f * Broad * S.Size, 300.f * FMath::Min(Broad, 2.f) * S.Size)) S.ViewHold = 0.4f; else S.ViewHold -= Dt;
	const float Least = FMath::Clamp(S.Info->bBoss ? Boss : Small, 0.f, 1.f), To = S.ViewHold > 0.f && !bOnlyCounts ? Least : 1.f;
	S.ViewSize = FMath::FInterpTo(S.ViewSize, To, Dt, To < S.ViewSize ? 12.f : 4.f);
	if (FMath::Abs(S.ViewSize - To) < 0.01f) S.ViewSize = To;
	return S.ViewSize;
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
	P.Number(TEXT("So much of a boss in the way stays visible"), TEXT("%"), "SeeCarBoss", 5, 0, 100, 0, [] { return FSeeCar::Boss * 100.0; }, [](double V) { FSeeCar::Boss = float(V / 100.0); }).Starts(40).EveryCar();
	P.Number(TEXT("How much room around the car stays clear of them"), TEXT("%"), "SeeCarRoom", 10, 30, 250, 0, [] { return FSeeCar::Room * 100.0; }, [](double V) { FSeeCar::Room = float(V / 100.0); }).Starts(110).EveryCar();
	P.Number(TEXT("So far the camera rises for them, next to a thick crowd"), TEXT("%"), "SeeCarRises", 10, 0, 100, 0, [] { return FSeeCar::Rise * 100.0; }, [](double V) { FSeeCar::Rise = float(V / 100.0); }).Starts(50).EveryCar();
	P.Number(TEXT("It has risen that far with this many of them in the way"), TEXT("surfers"), "SeeCarRise", 1, 1, 100, 0, [] { return double(FSeeCar::RiseAt); }, [](double V) { FSeeCar::RiseAt = float(V); }).Starts(14).EveryCar();
	P.Number(TEXT("Surfers in the way right now"), TEXT(""), NAME_None, 1, 0, 1000, 0, [] { return double(FSeeCar::Now); }, [](double) {}).OnlyShown();
});
