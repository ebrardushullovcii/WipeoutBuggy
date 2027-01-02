// What makes five cars feel at home somewhere, and what they do for the towers near them.
#include "HomeCars.h"

#if defined(WB_NEW_CARS)
#include "BuggyPawn.h"
#include "Crowd.h"
#include "FxField.h"
#include "GameData.h"
#include "MergedTowers.h"
#include "RoundGame.h"
#include "TowerActor.h"

const FName FHomeCars::Cat("SnowCat"), FHomeCars::Harvester("PopcornHarvester"), FHomeCars::Piano("RunawayPiano"), FHomeCars::Luggage("LostLuggage"), FHomeCars::Saucer("FlyingSaucer");

FName FHomeCars::HomeOf(FName Car)
{
	return Car == Cat ? FName("Ski") : Car == Harvester ? FName("Corn") : Car == Piano ? FName("Ship") : Car == Luggage ? FName("Airport") : Car == Saucer ? FName("Moon") : FName();
}

FMapForces FHomeCars::Felt(FName Car, const FMapForces& Map, const FVector& Way)
{
	FMapForces Is = Map;
	// Ice takes grip away. Claws bring a part of it back, and never more than a dry road has.
	if (Car == Cat) { if (Map.Grip < 1.f) Is.Grip = FMath::Lerp(Map.Grip, 1.f, FMath::Clamp(CatIce, 0.f, 1.f)); }
	// Half a ton of strings lies low and flat, and a pianist has seen worse seas.
	else if (Car == Piano) Is.Pull = Map.Pull * PianoLean;
	// Every belt was built for exactly this shape. The share goes over smoothly from one way to the other, or the car would jerk in a turn.
	else if (Car == Luggage)
	{
		if (!Map.Carry.IsZero())
		{
			const float Along = float(FVector::DotProduct(Way.GetSafeNormal2D(), Map.Carry.GetSafeNormal2D()));
			Is.Carry = Map.Carry * FMath::Lerp(LuggageAgainst, LuggageWith, FMath::Clamp(Along * .5f + .5f, 0.f, 1.f));
		}
	}
	else if (Car == Saucer) Is.AirGravity = Map.AirGravity * SaucerAir;
	return Is;
}

float FHomeCars::Through(FName Car, float Share) { return Car == Harvester ? FMath::Lerp(Share, 1.f, FMath::Clamp(HarvesterCorn, 0.f, 1.f)) : Share; }

void ABuggyPawn::SetPlace(const FMapForces& Is)
{
	MapSays = Is;
	const FMapForces Felt = FHomeCars::Felt(Shape->Name, Is, GetActorForwardVector());
	FScopeLock Lock(&Guard);
	Sim.Place = Felt;
}

void ABuggyPawn::SetThrough(float Share)
{
	CornSays = Share;
	const float Felt = FHomeCars::Through(Shape->Name, Share);
	FScopeLock Lock(&Guard);
	Sim.Through = Felt;
}

void ABuggyPawn::FeelHome() { SetPlace(MapSays); SetThrough(CornSays); }

FString FHomeCars::Say(const ABuggyPawn* Car)
{
	if (!Car) return FString();
	const FMapForces& Map = Car->GetMapForces();
	const FMapForces Is = Felt(Car->Model().Name, Map, Car->GetActorForwardVector());
	TArray<FString> Out;
	if (Map.Grip < 1.f) Out.Add(FString::Printf(TEXT("grip on ice %d%%, others %d%%"), FMath::RoundToInt(Is.Grip * 100.f), FMath::RoundToInt(Map.Grip * 100.f)));
	if (!Map.Pull.IsZero()) Out.Add(FString::Printf(TEXT("the ship pulls %.1f, others %.1f"), Is.Pull.Size() / 100., Map.Pull.Size() / 100.));
	if (!Map.Carry.IsZero()) Out.Add(FString::Printf(TEXT("the belt runs %.1f m/s, others %.1f"), Is.Carry.Size() / 100., Map.Carry.Size() / 100.));
	if (Car->GetThrough() < 1.f) Out.Add(FString::Printf(TEXT("speed in corn %d%%, others %d%%"), FMath::RoundToInt(Through(Car->Model().Name, Car->GetThrough()) * 100.f), FMath::RoundToInt(Car->GetThrough() * 100.f)));
	if (!FMath::IsNearlyEqual(Is.AirGravity, Map.AirGravity)) Out.Add(FString::Printf(TEXT("gravity in the air %d%%, others %d%%"), FMath::RoundToInt(Is.AirGravity * 100.f), FMath::RoundToInt(Map.AirGravity * 100.f)));
	return Out.Num() ? FString::Join(Out, TEXT(", ")) : FString(TEXT("nothing special here"));
}

// ---------------------------------------------------------------- what they do for towers

namespace HomeCars
{
	const FLinearColor Mint(.35f, .95f, .75f), Butter(1.f, .72f, .2f), Brass(1.f, .6f, .08f), Beam(.45f, 1.f, .4f), Label(1.f, .35f, .3f);
	/** When each tower gets its next one. */
	static TMap<TWeakObjectPtr<ATowerActor>, double> Next;
	static double Look = 0.;
	static float Away(const ATowerActor& T, const FVector& At) { return FVector::Dist2D(T.GetActorLocation(), At) / 100.f; }
	static bool IsFree(const ACrowd& C, const FSurfer& S) { return !S.bDead && !S.Info->bBoss && !C.InAir(S) && S.Mood != ESurferMood::Held && S.Mood != ESurferMood::Fly && C.Clock() >= S.FlatUntil; }
}

void FHomeCars::Reset() { HomeCars::Next.Reset(); HomeCars::Look = 0.; FHomeMoves::Get() = FHomeMoves(); }

void FHomeCars::Advance(ARoundGame& Round, ABuggyPawn& Car, float Dt)
{
	using namespace HomeCars;
	const FName Name = Car.Model().Name;
	ACrowd& C = *Round.Crowd();
	const double Now = C.Clock();
	// Five times a second is often enough for all of these.
	if (Now < Look) return;
	const float Step = Look > 0. ? FMath::Min(float(Now - Look) + .2f, .5f) : .2f;
	Look = Now + .2;
	const FVector At = Car.GetActorLocation();
	const float Reach = FNewCars::Num(Name, "TowerBonusRadius"), Value = FNewCars::Num(Name, "TowerBonusValue"), Every = FMath::Max(FNewCars::Num(Name, "TowerBonusSeconds"), .2f);
	const float Speed = Car.GetState().Velocity.Size2D() / 100.f;
	for (ATowerActor* T : Round.AllTowers())
	{
		if (T->IsKnockedOut() || MergedTowers::Whole(Round, *T) || Away(*T, At) > Reach) continue;
		const FVector Foot = T->GetActorLocation();
		if (Name == Cat)
		{
			// ---- purring heals. Everybody knows that
			if (T->Health >= T->MaxHealth) continue;
			T->Health = FMath::Min(T->Health + T->MaxHealth * Value * Step, T->MaxHealth);
			if (double& When = Next.FindOrAdd(T); When <= Now) { When = Now + 2.; Round.Fx()->Ring(Foot, 420.f, Mint, .8f); }
			continue;
		}
		double& When = Next.FindOrAdd(T);
		if (When > Now) continue;
		if (Name == Harvester)
		{
			// ---- free samples: whoever is about to hit a tower has a snack first
			int32 Fed = 0;
			for (FSurfer* S : C.Gather(FVector2f(Foot.X, Foot.Y), T->Girth() + 450.f))
			{
				if (!IsFree(C, *S) || FMath::Abs(S->Pos.Z - Foot.Z) > 500.) continue;
				C.Stop(*S, Value, false);
				Round.Fx()->Burst(S->Pos + FVector(0, 0, 190), 5, .4f, FLinearColor(1.f, .93f, .75f), Butter);
				if (++Fed >= 4) break;
			}
			if (!Fed) continue;
			Round.Noise("PopcornSample", Foot);
		}
		else if (Name == Piano)
		{
			// ---- encore: one more, all together
			T->FireNow();
			if (MergedTowers::IsMerged(*T)) if (FMergedAct* M = static_cast<FMergedAct*>(T->Character()))
				for (int32 i : { 0, 1 }) if (ATowerActor* P = M->Part(i); P && !P->IsKnockedOut()) P->FireNow();
			Round.Fx()->Ring(Foot, 460.f, Brass, .4f);
			Round.Noise("PianoEncore", Foot, .7f, 1.f + .12f * (T->GetUniqueID() % 5));
		}
		else if (Name == Luggage)
		{
			// ---- lost and found: something useful falls out for everybody it races past
			if (Speed < 9.f) continue;
			ATowerActor* Fed = T->BarSize() > 0.f ? T : nullptr;
			if (!Fed && MergedTowers::IsMerged(*T)) if (FMergedAct* M = static_cast<FMergedAct*>(T->Character()))
				for (int32 i : { 0, 1 }) if (ATowerActor* P = M->Part(i); P && !P->IsKnockedOut() && P->BarSize() > 0.f) { Fed = P; break; }
			if (!Fed) continue;
			Fed->Feed(Fed->BarSize() * Value);
			Round.Fx()->Burst(Foot + FVector(0, 0, 160), 8, .7f, Label, Butter);
			Round.Noise("LuggageDrops", Foot);
		}
		else
		{
			// ---- the beam: one of them goes up, and comes down somewhere else
			FSurfer* Best = nullptr;
			float Close = T->Girth() + 700.f;
			for (FSurfer* S : C.Gather(FVector2f(Foot.X, Foot.Y), Close))
				if (const float D = FVector2f::Distance(S->Flat(), FVector2f(Foot.X, Foot.Y)); IsFree(C, *S) && D < Close && FMath::Abs(S->Pos.Z - Foot.Z) < 500.) { Best = S; Close = D; }
			if (!Best) continue;
			const FVector2f Out = (Best->Flat() - FVector2f(Foot.X, Foot.Y)).GetSafeNormal();
			Round.Fx()->Ring(Best->Pos, 180.f, Beam, .5f);
			for (int32 i = 0; i < 6; ++i) Round.Fx()->Puff(Best->Pos + FVector(0, 0, i * 90.), 90.f, Beam, .6f, .35f, 3.f, FVector(0, 0, 260));
			C.KnockDown(*Best, FVector(Out.X * 420.f, Out.Y * 420.f, 950.f) * Value);
			Round.Noise("SaucerBeam", Best->Pos);
		}
		When = Now + Every;
	}
	for (auto It = Next.CreateIterator(); It; ++It) if (!It.Key().IsValid()) It.RemoveCurrent();
}
#endif
