// Does everything you fight in Road Trip still work? play foes <repo>: sends every event, elite, boss and theme once at a driving car that can't break, then drives through a stretch of the endless part.
// Prints one line for each check and returns 1 if one failed.
#include "Stage.h"
#include "BuggyPawn.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "FxField.h"
#include "RoadTrip.h"
#include "TripBot.h"
#include "TripFoes.h"
#include "TripSettings.h"
#include "ViewCull.h"
#include <cstdio>
#include <unistd.h>

int TestFoes(const std::string& Repo)
{
	int Failed = 0;
	const auto Say = [&](bool bGood, const std::string& What) { Failed += !bGood; std::printf("%s  %s\n", bGood ? "ok  " : "FAIL", What.c_str()); std::fflush(stdout); };
	FHarnessFiles::Saved = "/tmp/foes/" + std::to_string(getpid()) + "/";
	FStage::Wake(Repo); FStage::LoadMap("", TEXT("Blank"));
	UWorld* W = FStage::Open(TEXT("-TripSeed=1"), 1); ARoadTrip* T = ARoadTrip::In(W); if (!T) return 1;
	FTripBot Bot; Bot.Who = "good"; Bot.Dice.Initialize(1);
	FTripFoes& Foes = T->Enemies();
	bool bSound = true;
	const auto Drive = [&](float Seconds)
	{
		for (const float End = T->News.RoundSeconds + Seconds; T->News.RoundSeconds < End && !T->IsOver();)
		{
			T->HealCar(T->CarMax()); Bot.Drive(*T, 1.f / 60.f); W->Step(1.f / 60.f);
			const FVector At = T->Car()->GetActorLocation();
			bSound &= !At.ContainsNaN() && FMath::IsFinite(T->CarHealth()) && T->Crowd()->Alive() <= TripSettings::Limit + 400;
		}
		return !T->IsOver() && bSound;
	};
	const auto Name = [](FName N) { return ToUtf8(*N.ToString()); };
	Drive(5.f);
	// What the ground shows is where it hits, for every shape: nearly all of the inside is painted, and next to nothing outside.
	for (const auto& [Kind, What, Radius, Length] : { std::tuple{ FTripDanger::EKind::Lane, "lane", 300.f, 4000.f }, { FTripDanger::EKind::Donut, "ring", 2100.f, 850.f }, { FTripDanger::EKind::Cone, "cone", 2700.f, .5f } })
	{
		const TArray<FTripDanger> Others = Foes.Dangers;
		FTripDanger D; D.Kind = Kind; D.Radius = Radius; D.Length = Length; D.Way = FVector2f(.6f, .8f); D.Born = T->Crowd()->Clock(); D.Lands = D.Born + 1.; D.Ends = D.Lands + .1;
		const FVector Car = T->Car()->GetActorLocation(); D.At = FVector2f(Car.X, Car.Y);
		const TGuardValue<bool> Culls(FViewCull::bFxCull, false);
		Foes.Dangers = { D }; Drive(.3f);
		TArray<UInstancedStaticMeshComponent*> Pools; for (TObjectIterator<UInstancedStaticMeshComponent> It; It; ++It) Pools.Add(*It);
		TArray<FTransform> Bands;
		for (const UInstancedStaticMeshComponent* P : Pools) if (P->GetStaticMesh() && P->GetStaticMesh()->GetName() == TEXT("Plane")) for (int32 i = 0; i < P->GetInstanceCount(); ++i) { FTransform X; P->GetInstanceTransform(i, X); if (X.GetScale3D().X > .01 && !FMath::IsNearlyEqual(X.GetScale3D().X, X.GetScale3D().Y)) Bands.Add(X); /* the rest are discs */ }
		int32 In = 0, Painted = 0, Out = 0, Spilled = 0, Buried = 0;
		FRandomStream Dice(7);
		for (int32 i = 0; i < 6000; ++i)
		{
			const FVector2f P = D.At + FVector2f(Dice.FRandRange(-5000.f, 5000.f), Dice.FRandRange(-5000.f, 5000.f));
			const float Floor = T->FloorAt(P);
			bool bPaint = false; double High = -1e9;
			for (const FTransform& X : Bands)
			{
				const FVector Up = X.GetUnitAxis(EAxis::Z), L = X.InverseTransformPosition(FVector(P.X, P.Y, X.GetLocation().Z - ((P.X - X.GetLocation().X) * Up.X + (P.Y - X.GetLocation().Y) * Up.Y) / Up.Z));
				if (FMath::Abs(L.X) <= 50. && FMath::Abs(L.Y) <= 50.) { bPaint = true; High = FMath::Max(High, X.GetLocation().Z - ((P.X - X.GetLocation().X) * Up.X + (P.Y - X.GetLocation().Y) * Up.Y) / Up.Z - Floor); }
			}
			if (D.Covers(P, -25.f)) { ++In; Painted += bPaint; Buried += bPaint && High < 0.; }
			else if (!D.Covers(P, 40.f)) { ++Out; Spilled += bPaint; }
		}
		Say(In > 50 && Painted > In * .97 && Spilled < Out * .01 && Buried < In * .06, std::string("the ground shows a ") + What + ": " + std::to_string(Bands.Num()) + " strips, " + std::to_string(100 * Painted / FMath::Max(In, 1)) + "% of it painted, " + std::to_string(Spilled) + " of " + std::to_string(Out) + " places outside, " + std::to_string(100 * Buried / FMath::Max(In, 1)) + "% under the ground");
		Foes.Dangers = Others;
	}
	TripSettings::ShowEvery = 0.f; T->Shows.NewLand(); // both kinds of land events wait for each other
	// The land sends its own events too, and only one runs at a time.
	for (const FName Each : FTripFoes::Events()) { for (int32 i = 0; i < 40 && (T->BossId || Foes.Show.Left > 0); ++i) { if (T->BossId) T->BeatBoss(); Drive(1.f); } const bool bKnown = Foes.Event(*T, Each); const TMap<FString, float> Old = T->News.CarBy; const bool bFine = Drive(10.f); const FString Key = TEXT("Trip ") + Each.ToString(); const float Cost = T->News.CarBy.FindRef(Key) - Old.FindRef(Key); Say(bKnown && bFine, "event " + Name(Each) + (Cost > 0.f ? ", cost " + std::to_string(int(100.f * Cost / T->CarMax())) + "% of a car" : std::string())); }
	// Every land's own events: each comes, hits somebody of a crowd in its way, and is gone again. Then the gates: both can be driven through, and only one counts.
	for (const FTripShow& Show : T->Shows.All())
	{
		const int32 Was = T->Shows.Hits;
		const bool bCame = T->Shows.Begin(*T, Show.Name) && Drive(Show.Warning + Show.Long / FMath::Max(Show.Speed, 30.f) + 1.f);
		bool bGone = bCame;
		for (int32 i = 0; i < 20 && T->Shows.IsOn(); ++i) bGone = Drive(1.f);
		// A good driver gets away with the whole crowd behind him now and then, so it may try again.
		for (int32 Again = 0; Again < 3 && T->Shows.Hits == Was; ++Again) { bGone = T->Shows.Begin(*T, Show.Name); for (int32 i = 0; i < 30 && T->Shows.IsOn(); ++i) bGone &= Drive(1.f); }
		Say(bCame && bGone && !T->Shows.IsOn() && T->Shows.Hits > Was, "land event " + Name(Show.Name) + ", hit " + std::to_string(T->Shows.Hits - Was) + " of " + std::to_string(T->Crowd()->Alive()));
	}
	// Head on up the ice cube's ramp: over the top, without a scratch.
	{
		// The driver may have gone through an exit meanwhile, and a new land takes its shows away.
		for (int32 Try = 0; Try < 5 && T->Shows.Front().IsZero(); ++Try)
		{
			T->Shows.Begin(*T, "IceCube");
			for (int32 i = 0; i < 600 && T->Shows.IsOn() && T->Shows.Front().IsZero(); ++i) Drive(1.f / 60.f);
		}
		for (const float End = T->News.RoundSeconds + .2f; T->News.RoundSeconds < End;) Drive(1.f / 60.f);
		const FVector2f One = T->Shows.Front(); Drive(.1f);
		const FVector2f Ice = T->Shows.Front(), Way = (Ice - One).GetSafeNormal(), From = Ice + Way * 6000.f;
		const float Before = T->News.CarBy.FindRef(TEXT("IceCube"));
		T->Car()->PlaceAt(FVector(From.X, From.Y, T->FloorAt(From) + 145.), FVector(-Way.X, -Way.Y, 0.));
		double High = 0.;
		for (int32 i = 0; i < 240; ++i) { T->Car()->AutoInput = FBuggyInput(); T->Car()->AutoInput.Throttle = 1.f; T->HealCar(T->CarMax()); if (T->Loot()->IsPicking()) T->Choose(0); W->Step(1.f / 60.f); const FVector P = T->Car()->GetActorLocation(); High = FMath::Max(High, P.Z - T->FloorAt(FVector2f(P.X, P.Y))); }
		Say(High > 800. && T->News.CarBy.FindRef(TEXT("IceCube")) == Before, "up the ice ramp, " + std::to_string(int(High * .01)) + " m high");
		for (int32 i = 0; i < 20 && T->Shows.IsOn(); ++i) Drive(1.f);
	}
	TripSettings::ShowEvery = 55.f;
	for (int32 Side = 0; Side < 2; ++Side)
	{
		T->Exits.Open(*T, 3 + Side, 5 + Side);
		Drive(1.5f);
		const bool bEarly = T->Exits.Taken() >= 0;
		// A wall of people can turn him around, and then the gate moves on.
		for (int32 Try = 0; Try < 4 && T->Exits.Taken() < 0; ++Try)
		{
		const FVector Gate = T->Exits.Where(Side), Way = (Gate - T->Car()->GetActorLocation()).GetSafeNormal2D();
		T->Car()->PlaceAt(FVector(Gate.X - Way.X * 2500., Gate.Y - Way.Y * 2500., T->FloorAt(FVector2f(float(Gate.X - Way.X * 2500.), float(Gate.Y - Way.Y * 2500.))) + 145.), Way);
		for (int32 i = 0; i < 600 && T->Exits.Taken() < 0; ++i) { T->Car()->AutoInput = FBuggyInput(); T->Car()->AutoInput.Throttle = 1.f; T->HealCar(T->CarMax()); if (T->Loot()->IsPicking()) T->Choose(0); W->Step(1.f / 60.f); }
		}
		Say(!bEarly && T->Exits.Taken() == Side, std::string(Side ? "right gate" : "left gate") + (bEarly ? ", early" : "") + ", took " + std::to_string(T->Exits.Taken()) + ", " + std::to_string(int((T->Car()->GetActorLocation() - T->Exits.Where(Side)).Size() * .01)) + " m off");
		T->Exits.Close();
		Say(!T->Exits.IsOpen() && T->Exits.Taken() == -1, "gates gone");
	}
	for (int32 i = 1; i < int32(ETripTwist::Num); ++i) { Foes.SendElite(*T, ETripTwist(i)); Say(Drive(6.f), "elite " + ToUtf8(FTripFoes::TwistName(ETripTwist(i)))); }
	for (int32 i = 0; i < Foes.Minutes.Num(); ++i)
	{
		bool bKnown = true;
		for (const auto& E : Foes.Minutes[i].Events) bKnown &= FTripFoes::Events().Contains(E.Key);
		for (const auto& M : Foes.Minutes[i].Mix) bKnown &= FGameData::Get().Enemies.Contains(M.Key);
		Foes.SetTheme(*T, i); Say(bKnown && Drive(4.f), "theme " + Name(Foes.Minutes[i].Name));
	}
	for (int32 i = 0; i < Foes.Bosses.Num(); ++i)
	{
		const FName Who = Foes.Bosses[i].Name;
		const int32 Before = Foes.BossesAlive();
		T->CallBoss(Who);
		const bool bCame = Foes.BossesAlive() == Before + 1;
		Say(bCame && Drive(14.f), "boss " + Name(Who));
	}
	Foes.GoEndless(*T);
	for (int32 i = 1; i <= 7; ++i) { const bool bFine = Drive(60.f); int32 Many = 0; for (const auto& C : Foes.Curses) Many += C.Value; Say(bFine && Many >= i, "endless minute " + std::to_string(i) + ", dangers so far " + std::to_string(Many)); }
	std::printf("%d failed\n", Failed);
	return Failed ? 1 : 0;
}
