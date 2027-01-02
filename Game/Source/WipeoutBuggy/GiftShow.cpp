#include "GiftShow.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "CarModels.h"
#include "EngineUtils.h"
#include "FxField.h"
#include "GameFramework/PlayerController.h"
#include "GameSettings.h"
#include "HAL/PlatformTime.h"
#include "Misc/App.h"
#include "PassportGifts.h"
#include "RaceDirector.h"
#include "RoadTrip.h"
#include "RoundGame.h"
#include "Surprises.h"

namespace
{
	double HonkedAt = -100.;
	constexpr float BusySeconds = 1.1f, BetweenHonks = .45f;
	const FLinearColor GiftColors[] = { FLinearColor(.95f, .25f, .2f), FLinearColor(1.f, .72f, .1f), FLinearColor(.1f, .75f, .7f), FLinearColor(.4f, .11f, .89f), FLinearColor(1.f, .35f, .65f) };
	FLinearColor Any() { return GiftColors[FMath::RandRange(0, int32(UE_ARRAY_COUNT(GiftColors)) - 1)]; }
}

AGiftShow::AGiftShow()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bTickEvenWhenPaused = true; // a win stands still behind its page, and the show goes on
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

AGiftShow* AGiftShow::Get(const UWorld* World)
{
	if (World) if (TActorIterator<AGiftShow> It(World); It) return *It;
	return nullptr;
}

AGiftShow* AGiftShow::Make(UWorld* World)
{
	AGiftShow* Is = Get(World);
	return Is || !World ? Is : World->SpawnActor<AGiftShow>();
}

void AGiftShow::Watch(UWorld* World)
{
	// A world is either one with a car or it isn't, so looking twice a second is plenty.
	static double Looked = -1.;
	const double T = FPlatformTime::Seconds();
	if (!World || FMath::Abs(T - Looked) < .5) return;
	Looked = T;
	if (Get(World)) return;
	const APlayerController* PC = World->GetFirstPlayerController();
	if (PC && Cast<ABuggyPawn>(PC->GetPawn())) Make(World);
}

float AGiftShow::Busy() { return float(FMath::Clamp(1. - (FPlatformTime::Seconds() - HonkedAt) / BusySeconds, 0., 1.)); }

bool AGiftShow::Honk(UWorld* World)
{
	const double T = FPlatformTime::Seconds();
	if (T - HonkedAt < BetweenHonks) return false;
	HonkedAt = T;
	++Honks;
	PassportGifts::Honk(World);
	return true;
}

bool AGiftShow::HasWon()
{
	if (TActorIterator<ARaceDirector> It(GetWorld()); It)
	{
		const FRacer* Me = It->GetPlayer();
		return Me && !It->IsTest() && It->GetPhase() == ERacePhase::Done && Me->bFinished && Me->Place == 1;
	}
	if (TActorIterator<ARoundGame> It(GetWorld()); It) if (const ARoadTrip* Trip = Cast<ARoadTrip>(*It)) return Trip->HasWon();
	if (TActorIterator<ARoundGame> It(GetWorld()); It) return It->HasSetup() && !It->bQuiet && !It->FromMoment() && It->GetPhase() == ERoundPhase::Won;
	return false;
}

void AGiftShow::Tick(float)
{
	const float Dt = FMath::Min(float(FApp::GetDeltaTime()), .1f);
	Clock = FMath::Fmod(Clock + Dt, 3600.f);
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const ABuggyPawn* Car = PC ? Cast<ABuggyPawn>(PC->GetPawn()) : nullptr;
	// Pages take their own keys, so what gets here was pressed at the wheel.
	const FGameSettings& Set = FGameSettings::Get();
	if (Car && !GetWorld()->IsPaused())
		for (int32 D = 0; D < FGameSettings::Devices; ++D)
			if (const FKey K = Set.KeyOf(EAct::Horn, D); K.IsValid() && PC->WasInputKeyJustPressed(K)) { Honk(GetWorld()); break; }

	const bool bNow = Car && HasWon();
	// A trip that goes on after its win was celebrated back then.
	if (bNow && !bWon && bLooked) Celebrate();
	bLooked |= Car != nullptr;
	if (Car && !bNow && bWon) Age = -1.f; // the next game begins
	bWon = bNow;

	const FPassportGift* Up = Car ? PassportGifts::Worn(EGift::Roof) : nullptr;
	// After a show the last figures are still to be taken away, and the last sparks still have to fall.
	Rest = Up || Age >= 0.f ? 4.f : Rest - Dt;
	if (Rest <= 0.f) return;
	if (!bSet) { bSet = true; Plays.Setup(this); }
	Plays.Begin();
	Worn = Up ? Up->Name : NAME_None;
	if (Up) DrawRoof(*Car);
	if (Age >= 0.f) DrawShow(Dt);
	Plays.End();
	if (Fx) { Fx->Advance(Dt); Fx->Draw(); }
}

void AGiftShow::DrawRoof(const ABuggyPawn& Car)
{
	const FPassportGift* G = PassportGifts::Worn(EGift::Roof);
	if (!G || Car.IsHidden()) return;
	const FCarModel& M = Car.Model();
	const FTransform T = Car.Drawn();
	FVector Foot = M.Roof + FVector(0, 0, M.RoofSize.X - 6.f + RoofUp);
	if (TActorIterator<ARoundGame> It(GetWorld()); It)
	{
		// Dustin needs the whole roof.
		if (const ASurprises* S = ASurprises::Of(*It); S && S->Dustin.IsSucking()) return;
		// Some weapons stand on the roof as well. Then it stands on those.
		if (const AArsenal* Arms = It->Arms())
			for (const FCarried& C : Arms->Load.Weapons)
				for (const bool bRight : { false, true })
				{
					const FVector Part = T.InverseTransformPosition(Arms->PartPlace(C.Name, bRight).GetLocation());
					if (FVector::Dist2D(Part, Foot) < 65. && Part.Z > Foot.Z - 60. && Part.Z < Foot.Z + 90.) Foot.Z = FMath::Max(Foot.Z, Part.Z + 42.);
				}
	}
	const FVector At = T.TransformPosition(Foot);
	// The sizes in the table are true to life. From twelve metres behind, that is a speck.
	float Tall = G->Tall * 1.6f * RoofSize;
	// The road ahead stays free, like with Dustin: its head ends below the line from the camera to the road twelve metres ahead.
	const FVector Eye = Car.CameraSpot(), Ahead = Car.GetActorLocation() + Car.GetActorForwardVector().GetSafeNormal2D() * 1200., Line = Ahead - Eye;
	const double Far = Line.SizeSquared2D(), Along = (At.X - Eye.X) * Line.X + (At.Y - Eye.Y) * Line.Y;
	if (Far > 1. && Along > 0. && Along < Far) Tall = FMath::Min(Tall, FMath::Max(float(Eye.Z + Line.Z * Along / Far - At.Z), Tall * .55f));
	const float Act = Busy(), Hop = Act > 0.f && !FGameSettings::Live.bCalm ? FMath::Abs(FMath::Sin(Act * PI * 2.f)) * .16f * Act : 0.f;
	const bool bActs = Act > 0.f && !G->Busy.IsNone();
	const float Big = Plays.Fit(G->Piece, Tall);
	Plays.Props.Put(G->Piece, FTransform(T.GetRotation() * FPropArt::Facing(0.f), At + T.GetRotation().GetUpVector() * (Hop * Tall), FVector(Big * (1.f - Hop * .5f), Big * (1.f - Hop * .5f), Big * (1.f + Hop))),
		bActs ? G->Busy : G->Idle, bActs ? (1.f - Act) * BusySeconds : Clock, &Roof);
}

void AGiftShow::Celebrate()
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (const APawn* Car = PC ? PC->GetPawn() : nullptr) Celebrate(Car->GetActorLocation(), Car->GetActorRotation().Yaw, 1.f);
}

void AGiftShow::Celebrate(const FVector& Where, float Yaw, float Big)
{
	const FPassportGift* G = PassportGifts::Worn(EGift::Show);
	if (!G) return;
	Show = G->Name; Spot = Where; Facing = Yaw; Large = Big; Low = Big > 1.f ? 0.f : -55.f; Age = 0.f; Next = 0.f;
	if (!Fx) Fx = GetWorld()->SpawnActor<AFxField>();
}

void AGiftShow::DrawShow(float Dt)
{
	const FPassportGift* G = PassportGifts::Find(Show);
	Age += Dt;
	if (!G || Age > ShowSeconds || !Fx) { Age = -1.f; return; }
	const bool bCalm = FGameSettings::Live.bCalm;
	// They follow the car, because most people drive on for a moment.
	if (const APlayerController* PC = GetWorld()->GetFirstPlayerController(); Large == 1.f && PC && PC->GetPawn()) Spot = PC->GetPawn()->GetActorLocation();
	const float K = Large, In = FMath::Clamp(Age / .45f, 0.f, 1.f) * FMath::Clamp((ShowSeconds - Age) / .4f, 0.f, 1.f);
	const bool bBeat = Age >= Next;
	if (bBeat && Large == 1.f)
	{
		FHitResult Hit;
		Low = GetWorld()->LineTraceSingleByObjectType(Hit, Spot + FVector(0, 0, 50), Spot - FVector(0, 0, 600), FCollisionObjectQueryParams(ECC_WorldStatic)) ? float(Hit.ImpactPoint.Z - Spot.Z) : -55.f;
	}
	const auto Around = [&](float Degrees, float Far, float High) { const float A = FMath::DegreesToRadians(Degrees); return Spot + FVector(FMath::Cos(A) * Far, FMath::Sin(A) * Far, High) * K; };
	// Everybody in a circle, feet on the ground around the car, looking along the circle or at the middle.
	const auto Circle = [&](int32 Many, float Far, float High, float Turn, float Look, FName Clip, float Hops)
	{
		for (int32 i = 0; i < Many; ++i)
		{
			const float D = Facing + i * 360.f / Many + (bCalm ? 0.f : Age * Turn), Up = bCalm ? 0.f : FMath::Abs(FMath::Sin(Age * 6.f + i * .9f)) * Hops;
			Plays.Put(G->Piece, Around(D, Far, High + Up), D + Look, FMath::Max(G->Tall * K * In, 1.f), Clip, Age + i * .17f, &Ring[i]);
		}
	};
	const float Every = Large > 1.f ? .5f : .32f;
	if (bBeat) Next = Age + Every;

	if (G->Piece == "Confetti") { if (bBeat) for (int32 i = 0; i < 3; ++i) Fx->Confetti(Around(FMath::FRandRange(0.f, 360.f), FMath::FRandRange(100.f, 520.f), FMath::FRandRange(320.f, 620.f)), bCalm ? 8 : 26); }
	else if (G->Piece == "Fireworks")
	{
		// Low and in front of the car: the sparks fly up by themselves, and higher up they leave the picture.
		if (bBeat) for (int32 i = 0; i < 2; ++i)
		{
			const FVector At = Around(Facing + FMath::FRandRange(-75.f, 75.f), FMath::FRandRange(450.f, 1100.f), FMath::FRandRange(150.f, 420.f));
			Fx->Burst(At, bCalm ? 10 : 30, 1.5f, Any(), Any(), 2.f, 320.f);
			if (i == 0) Fx->Ring(At, 200.f * K, Any(), .5f);
		}
	}
	else if (G->Piece == "Fountains")
	{
		if (bBeat) for (int32 i = 0; i < 6; ++i) Fx->Splash(Around(Facing + 30.f + i * 60.f, 480.f, Low), (bCalm ? 1.f : 1.6f + .8f * FMath::Sin(Age * 3.f + i)) * K);
	}
	else if (G->Piece == "Bandleader") Circle(7, 460.f, Low, 38.f, 90.f, G->Idle, 14.f);
	else if (G->Piece == "Flamingo") Circle(6, 430.f, Low, -32.f, -90.f, FMath::Fmod(Age, 3.f) > 2.3f ? G->Busy : G->Idle, 26.f);
	else if (G->Piece == "Crab") Circle(10, 400.f, Low, 0.f, 180.f, G->Idle, 46.f);
	else if (G->Piece == "UFO")
	{
		Circle(3, 420.f, 420.f, 46.f, 90.f, G->Idle, 40.f);
		for (int32 i = 0; i < 3; ++i) { const float D = Facing + i * 120.f + (bCalm ? 0.f : Age * 46.f); Fx->LightBeam(Around(D, 420.f, 400.f), Around(D, 420.f, Low), 150.f * K * In, GiftColors[i + 1], .8f, .25f); }
	}
	else if (G->Piece == "DiscoBall")
	{
		const float Down = FMath::Lerp(1100.f, 470.f, FMath::Clamp(Age / .8f, 0.f, 1.f));
		Plays.Put(G->Piece, Around(Facing, 0.f, Down), Facing + Age * 60.f, G->Tall * K, G->Idle, Age, &Ring[11]);
		for (int32 i = 0; i < 5; ++i) Fx->LightBeam(Around(0.f, 0.f, Down + 60.f), Around(Facing + i * 72.f + (bCalm ? 0.f : Age * 70.f), 520.f, Low), 90.f * K * In, GiftColors[i], .9f, .3f);
		for (int32 i = 0; i < 6; ++i) { const float D = Facing + i * 60.f; Plays.Put(G->Busy, Around(D, 430.f, Low), D + 180.f, FMath::Max(185.f * K * In, 1.f), FMath::Fmod(Age + i, 6.f) < 3.f ? FName("Flex") : FName("Cheer"), FMath::Fmod(Age + i * .4f, 3.f), &Ring[i]); }
	}
	if (bBeat && G->Tall > 0.f) Fx->Confetti(Around(FMath::FRandRange(0.f, 360.f), 300.f, 420.f), 10);
}
