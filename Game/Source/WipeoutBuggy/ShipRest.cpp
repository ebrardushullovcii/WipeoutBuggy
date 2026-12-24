// The cruise ship's loungers and beach balls rest in the picture until you could see that they moved. See ShipRest.h.
#include "ShipRest.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "SpeedSwitches.h"
#include "UnrealClient.h"

FShipRest::FShipRest(const UWorld* World) : View(FViewCull::Current(World))
{
	const FViewport* Screen = GEngine && GEngine->GameViewport ? GEngine->GameViewport->Viewport : nullptr;
	const int32 DotsHigh = Screen ? Screen->GetSizeXY().Y : 0;
	DotPerDeep = 2. * View.TanV / double(DotsHigh > 0 ? DotsHigh : 1080);
	// Without a camera nobody can say what is seen, so everything follows.
	if (!bOn || !View.bValid) bFollows[0] = bFollows[1] = true;
}

void FShipRest::Look(const FShown& Shown, const FVector2f& At, float Turn, int32 Kind)
{
	if (bFollows[Kind]) return;
	if (!Shown.bSet) { bFollows[Kind] = true; return; }
	if (At == Shown.At && Turn == Shown.Turn) return;
	const FVector Drawn(Shown.At.X, Shown.At.Y, Shown.High), Real(At.X, At.Y, Shown.High);
	// A lounger is 2 m long and a ball 1.2 m thick, so a turn moves its far end by up to a metre.
	const double Off = FVector::Dist2D(Drawn, Real) + FMath::Abs(FMath::DegreesToRadians(FMath::FindDeltaAngleDegrees(Shown.Turn, Turn))) * 100.;
	const double Far = FMath::Min(FVector::Dist(Drawn, View.Eye), FVector::Dist(Real, View.Eye));
	// The rim: 3 m around the thing and a sixth of how far it is, which is about 9 degrees. The camera doesn't turn that far between two pictures.
	const float Rim = float(300. + Far / 6.);
	if (!View.InFrustum(Drawn, Rim) && !View.InFrustum(Real, Rim)) return;
	if (Off > double(Dots) * DotPerDeep * Far) bFollows[Kind] = true;
}

void FShipRest::Done()
{
	++Pictures; ++AllPictures;
	if (bFollows[0] || bFollows[1]) { ++Sent; ++AllSent; }
	if (Pictures >= 100) { SentOfHundred = Sent; Pictures = Sent = 0; }
}

namespace ShipRestLocal
{
	static void AddSwitch()
	{
		FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
		Sw.Key = "ShipThingsRest";
		Sw.Category = TEXT("MapSpeed");
		Sw.Title = TEXT("Ship: loungers and beach balls are sent");
		// Off to start with, and not one of the switches that -SpeedOff=all and -SpeedCompare=switches turn: nobody has seen it on a screen yet.
		Sw.Choices = { { TEXT("In every picture (as before)"), 0.f }, { TEXT("When you could see them move"), 1.f } };
		Sw.Apply = [](float Val) { FShipRest::bOn = Val > 0.5f; };
	}

	// After the engine is up and before the first map starts, so that -SpeedOff= and -SpeedCompare= find it.
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&AddSwitch); });
}
