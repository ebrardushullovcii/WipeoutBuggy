#include "RaceSpectators.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SceneComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "RaceTrack.h"
#include "TunePanel.h"

namespace RaceSpectators
{
	enum { Snow, Airport, River, Sand };
	struct FShow
	{
		FName Course, Key;
		const TCHAR* Title;
		const TCHAR* File;
		float From, Until;
		bool bOn = true;
	};
	static FShow Shows[] = {
		{ "BlackRun", "RacePenguinSlide", TEXT("Penguins race to the ice bridge"), TEXT("pieces-Ship.json"), 1025.f, 1250.f },
		{ "FinalBoardingCall", "RacePigeonFlight", TEXT("Pigeons fly with hand luggage"), TEXT("pieces-Airport.json"), 1360.f, 1730.f },
		{ "DownTheDrain", "RaceDolphinLeap", TEXT("Dolphins leap in the stream"), TEXT("pieces-Ship.json"), 90.f, 480.f },
		{ "SaltRush", "RaceCrabWave", TEXT("The crabs do the wave"), TEXT("props.json"), 918.f, 1170.f }
	};

	static ARaceDirector* RaceIn(const UWorld* W)
	{
		const ARaceGameMode* Mode = W ? W->GetAuthGameMode<ARaceGameMode>() : nullptr;
		return Mode ? Mode->GetDirector() : nullptr;
	}

	static int32 SceneOf(const ARaceTrack* Road)
	{
		if (Road && Road->BuiltLength > 0.f)
			for (int32 i = 0; i < UE_ARRAY_COUNT(Shows); ++i)
				if (Road->TrackName == Shows[i].Course) return i;
		return INDEX_NONE;
	}

	static int32 SceneIn(const UWorld* W)
	{
		const ARaceDirector* R = RaceIn(W);
		return SceneOf(R ? R->GetTrack() : nullptr);
	}

	static FTunePageMaker Page(TEXT("Race spectators"), 39, [](FTunePage& P, UTunePanel& Panel)
	{
		for (int32 i = 0; i < UE_ARRAY_COUNT(Shows); ++i)
		{
			P.Switch(Shows[i].Title, Shows[i].Key, [i] { return Shows[i].bOn; }, [i](bool b) { Shows[i].bOn = b; })
				.Starts(1).EveryCar().Looks().When([i](UWorld* W) { return SceneIn(W) == i; });
		}
		P.Number(TEXT("How dark the soft shadows under them are"), TEXT("%"), "RaceSoftShadows", 10, 0, 200, 0, [] { return FSceneShade::Dark * 100.0; }, [](double V) { FSceneShade::Dark = float(V / 100.0); }).Starts(130).EveryCar().Looks();
		P.Action(TEXT("Start the race just before them"), [Me = &Panel]
		{
			ARaceDirector* R = RaceIn(Me->World());
			const int32 i = SceneIn(Me->World());
			if (R && i != INDEX_NONE) R->StartFrom(Shows[i].From);
		});
	}, [](UWorld* W) { return SceneIn(W) != INDEX_NONE; });

	constexpr int32 Sleds = 6, Steps = 8, Claws = 8;
	static float CrabAt(int32 i) { return 1006.f + 6.8f * i; }
}

ARaceSpectators::ARaceSpectators()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

void ARaceSpectators::Begin(ARaceDirector* Director)
{
	const int32 i = RaceSpectators::SceneOf(Director->GetTrack());
	if (i == INDEX_NONE || !Director->GetPlayer()) return;
	ARaceSpectators* Show = Director->GetWorld()->SpawnActor<ARaceSpectators>();
	if (!Show) return;
	Show->Scene = i;
	Show->Race = Director;
	Show->Course = Director->GetTrack();
	Show->AddTickPrerequisiteActor(Director);
	if (!Show->Prepare())
	{
		UE_LOG(LogTemp, Warning, TEXT("Race spectators: missing scenery or footing on %s"), *Show->Course->TrackName.ToString());
		Show->Destroy();
	}
}

bool ARaceSpectators::Prepare()
{
	using namespace RaceSpectators;
	Art.Setup(this, Shows[Scene].File, true);
	Art.SetShadows(false);
	Spots.Setup(this);
	const auto Load = [this](FName Name)
	{
		if (!Art.HasModel(Name)) return false;
		Art.Prewarm(Name);
		return Art.IsHere(Name);
	};
	switch (Scene)
	{
	case Snow:
		if (!Load("Penguin")) return false;
		// The snow falls away just before the bridge. Sample each run only once, at load time.
		for (int32 i = 0; i < Sleds; ++i)
			for (int32 k = 0; k <= Steps; ++k)
				if (!Foot(1056.f + 12.f * i + 2.f * k, 17.5f, false)) return false;
		return true;
	case Airport: return Load("Pigeon");
	case River:
		if (Spots.Art.HasModel("Splash")) Spots.Art.Prewarm("Splash");
		if (!Load("Dolphin")) return false;
		// Their usual pale blue disappears in front of this water and sky. These here get a dark sea blue, and their bellies stay light.
		{
			TInlineComponentArray<UInstancedStaticMeshComponent*> Drawn(this);
			for (UInstancedStaticMeshComponent* C : Drawn)
			{
				if (!C->GetStaticMesh() || !C->GetStaticMesh()->GetName().StartsWith(TEXT("Dolphin"))) continue;
				for (int32 i = 0; i < C->GetNumMaterials(); ++i)
					if (UMaterialInterface* Paint = C->GetMaterial(i))
					{
						UMaterialInstanceDynamic* Sea = UMaterialInstanceDynamic::Create(Paint, C);
						Sea->SetVectorParameterValue(TEXT("Tint"), FLinearColor(.55f, .86f, .95f));
						C->SetMaterial(i, Sea);
					}
			}
		}
		return true;
	case Sand:
		if (!Load("Crab") || !Load("CrabKing")) return false;
		for (int32 i = 0; i < Claws; ++i) if (!Foot(CrabAt(i), i == Claws - 1 ? -23.f : -19.7f, true)) return false;
		return true;
	default: return false;
	}
}

bool ARaceSpectators::Foot(float Station, float Side, bool bFaceRoad)
{
	if (FMath::Abs(Side) < Course->HalfAt(Station) + 5.f) return false;
	FVector Way;
	const FVector At = Course->At(Station, Side, -1, &Way);
	FHitResult Hit;
	if (!GetWorld()->LineTraceSingleByObjectType(Hit, At + FVector(0, 0, 400), At - FVector(0, 0, 500),
		FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(SCENE_QUERY_STAT(RaceSpectators), true)) || Hit.ImpactNormal.Z < .85) return false;
	if (bFaceRoad) Way = Course->At(Station - 10.f) - At;
	Feet.Add(FTransform(FRotationMatrix::MakeFromZY(Hit.ImpactNormal, Way).ToQuat(), Hit.ImpactPoint));
	return true;
}

void ARaceSpectators::Tick(float Dt)
{
	using namespace RaceSpectators;
	Super::Tick(Dt);
	if (!Race || !Course.IsValid()) return;
	if (Run != Race->GetRuns())
	{
		Run = Race->GetRuns();
		Started[0] = Started[1] = -1.f;
	}
	const FRacer* Driver = Race->GetPlayer();
	const float Here = Driver ? Driver->Spot.S : -1.f;
	const FShow& Show = Shows[Scene];
	const bool bDraw = Driver && Show.bOn && Race->GetPhase() == ERacePhase::Race && Here >= Show.From - 110.f && Here <= Show.Until;
	if (!bDraw && !bDrew) return;
	if (bDraw && !bDrew && Race->IsTest())
		UE_LOG(LogTemp, Display, TEXT("Race spectators: %s at %.0f m"), Show.Title, Here);
	Art.Begin();
	Spots.Art.Begin();
	if (bDraw)
	{
		const float Clock = Race->GetClock();
		switch (Scene)
		{
		case Snow: Penguins(Here, Clock); break;
		case Airport: Pigeons(Here, Clock); break;
		case River: Dolphins(Here, Clock); break;
		case Sand: Crabs(Here, Clock); break;
		}
	}
	Art.End();
	Spots.Art.End();
	bDrew = bDraw;
}

void ARaceSpectators::Penguins(float Here, float Clock)
{
	using namespace RaceSpectators;
	if (Here >= 1028.f && Started[0] < 0.f) Started[0] = Clock;
	for (int32 i = 0; i < Sleds; ++i)
	{
		// The leader dives first, the last one needs a moment to get up the courage.
		const float T = Started[0] < 0.f ? -1.f : Clock - Started[0] - (Sleds - 1 - i) * .22f - (i ? 0.f : .55f);
		const float K = Steps * FMath::SmoothStep(.26f, 3.05f, T);
		const int32 j = FMath::Min(FMath::FloorToInt(K), Steps - 1), Base = i * (Steps + 1) + j;
		FTransform Pose;
		Pose.Blend(Feet[Base], Feet[Base + 1], K - j);
		Pose.SetScale3D(FVector(i == Sleds - 1 ? 2.2 : 1.7));
		FName Clip = "Penguin_Idle";
		float Age = Clock + i * .4f;
		if (T >= 0.f && T < .4f) { Clip = "Penguin_Flop"; Age = T; }
		else if (T >= .4f && T < 2.85f) { Clip = "Penguin_Slide"; Age = T - .4f; }
		else if (T >= 2.85f && T < 3.48f) { Clip = "Penguin_Rise"; Age = T - 2.85f; }
		Art.Put("Penguin", Pose, Clip, Age, &Memo[i]);
		const float Flat = FMath::SmoothStep(0.f, .4f, T) * (1.f - FMath::SmoothStep(2.85f, 3.48f, T)); // on its belly it covers more ground
		const double Size = Pose.GetScale3D().X * 100.;
		Spots.Put(Pose, FVector2D(.6, FMath::Lerp(.5, .95, double(Flat))) * Size);
	}
}

void ARaceSpectators::Pigeons(float Here, float Clock)
{
	if (Here < 1425.f) return;
	if (Started[0] < 0.f) Started[0] = Clock;
	const float T = Clock - Started[0];
	if (T > 9.f) return;
	// The airport birds already have neck pillows and hand luggage. One is late for the flight.
	FVector Forward;
	const FVector Origin = Course->At(1550.f, 0.f, -1, &Forward);
	Forward = Forward.GetSafeNormal2D();
	const FVector Right = FVector::UpVector ^ Forward;
	const FVector Heading = (Right - Forward * .35).GetSafeNormal();
	const FVector Wing = FVector::UpVector ^ Heading;
	for (int32 i = 0; i < 6; ++i)
	{
		const int32 Row = (i + 1) / 2;
		const double Tail = i == 5 ? 2700. * (1. - FMath::SmoothStep(1.f, 6.f, T)) : 0.;
		const double Along = (T - 3.65) * 2070. - Row * 850. - Tail;
		const double Climb = Along * .0002;
		const FVector At = Origin + Heading * Along + Wing * (Row * (i % 2 ? -1160. : 1160.)) + FVector(0., 0., 1570. + 480. * Climb * Climb);
		const FVector Way = Heading + FVector(0., 0., .192 * Climb);
		const FQuat Turn = FRotationMatrix::MakeFromYZ(Way, FVector::UpVector).ToQuat();
		const float Fade = FMath::SmoothStep(0.f, .55f, T) * (1.f - FMath::SmoothStep(8.f, 9.f, T));
		Art.Put("Pigeon", FTransform(Turn, At, FVector(2.65)), "Pigeon_Fly", T + i * .074f, &Memo[i], Fade);
	}
}

void ARaceSpectators::Dolphins(float Here, float Clock)
{
	// The stream is 2.7 m below the road. Two pods swim along it on successive bends, and each dolphin leaps twice, low over the water, with a splash on its way out and in.
	constexpr float Flight = 1.8f, Under = .55f, Wet = -270.f, Deep = -360.f, Far = 21.f;
	for (int32 Pod = 0; Pod < 2; ++Pod)
	{
		const float Bank = Pod ? 350.f : 205.f;
		if (Here < Bank - 82.f) continue;
		if (Started[Pod] < 0.f) Started[Pod] = Clock;
		for (int32 i = 0; i < 3; ++i)
		{
			const float Side = -34.f - 7.f * i;
			const auto OverStream = [this, Side](float Station)
			{
				FVector Way;
				const FVector Mid = Course->At(Station, 0.f, -1, &Way);
				return Mid + (FVector::UpVector ^ Way).GetSafeNormal() * (Side * 100.);
			};
			for (int32 Leap = 0; Leap < 2; ++Leap)
			{
				const float T = Clock - Started[Pod] - i * .38f - Leap * (Flight + Under), From = Bank + Leap * (Far + 6.f);
				if (T < 0.f || T > Flight + 1.3f) continue;
				const FVector A = OverStream(From), B = OverStream(From + Far);
				const auto Place = [&](float U) { return A + (B - A) * U + FVector(0., 0., 490.5 * Flight * Flight * U * (1.f - U) + Deep); };
				// Where the nose breaks the surface: a little after the start, and as long before the end.
				constexpr float Out = .06f;
				for (const float U : { Out, 1.f - Out })
				{
					const float Age = T - U * Flight;
					if (Age < 0.f || Age > 1.2f) continue;
					FVector Foam = Place(U);
					Foam.Z = A.Z + Wet;
					Spots.Art.Put("Splash", FTransform(FQuat(FVector::UpVector, i * 2.1f + U), Foam, FVector(.42)), "Splash_Burst", Age);
				}
				if (T > Flight) continue;
				const float U = T / Flight;
				const FVector Way = (B - A) / Flight + FVector(0., 0., 490.5 * (Flight - 2.f * T));
				// The minus takes the paint away from white, so they stand out from the pale water and sky.
				Art.Put("Dolphin", FTransform(FRotationMatrix::MakeFromYZ(Way, FVector::UpVector).ToQuat(), Place(U), FVector(2.6)),
					"Dolphin_Leap", T + i * .26f, Leap ? nullptr : &Memo[Pod * 3 + i], 1.f, -.32f);
			}
		}
	}
}

void ARaceSpectators::Crabs(float Here, float Clock)
{
	using namespace RaceSpectators;
	if (Here >= 925.f && Started[0] < 0.f) Started[0] = Clock;
	// The wave runs along the line, away from the car and faster than it, and starts again before the car is there. The king at the far end has the last word.
	constexpr float Next = .15f, Every = 2.1f;
	const float Since = Started[0] < 0.f ? -1.f : Clock - Started[0];
	for (int32 i = 0; i < Claws; ++i)
	{
		const bool bKing = i == Claws - 1;
		const FName Piece = bKing ? "CrabKing" : "Crab", Cheer = bKing ? "King_Cheer" : "Crab_Cheer";
		const float Mine = Since - i * Next, T = Mine < 0.f ? -1.f : FMath::Fmod(Mine, Every);
		const bool bCheer = T >= 0.f && T < 1.f;
		FTransform Pose = Feet[i];
		Pose.SetScale3D(FVector(bKing ? 4. : 3.8));
		Art.Put(Piece, Pose, bCheer ? Cheer : bKing ? FName("King_Hold") : FName("Crab_Hold"), bCheer ? T : Clock + i * .11f, &Memo[i]);
		Spots.Put(Pose, (bKing ? FVector2D(.6, .55) : FVector2D(.36, .32)) * Pose.GetScale3D().X * 100.);
	}
}
