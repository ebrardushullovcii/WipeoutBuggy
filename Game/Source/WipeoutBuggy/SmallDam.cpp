// The dam's two small surprises: the Safety Inspection and the Plughole's burps. The art, its clips and the frames named here are in art/small-surprises/README.md.
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "GameData.h"
#include "LootField.h"
#include "SmallProgress.h"
#include "RoundGame.h"
#include "SmallSurprises.h"
#include "TankHats.h"

using namespace SmallTools;

namespace DamFacts
{
	/** Frame 1 is the first. */
	static constexpr float At(float Frame) { return (Frame - 1.f) / 30.f; }
	static const FLinearColor Dust(0.62f, 0.58f, 0.5f), Yellow(1.f, 0.8f, 0.1f);
}

// ---------------------------------------------------------------- the Safety Inspection

/** No helmet, no attack. The beaver whistles, up to 30 surfers queue for ten seconds, and whoever is still there then gets a hard hat and takes less damage. */
class FSafetyInspection : public FSmallSurprise
{
public:
	virtual FName Map() const override { return "Dam"; }
	virtual const TCHAR* Title() const override { return TEXT("Safety Inspection"); }
	virtual bool HasArt(const FPropArt& Art, const FWildArt& Wild) const override { return SmallCrowd::bHooked && Art.Has("InspectionSign") && Art.Has("HatCrate") && Wild.Has("Beaver") && Wild.Has("Checklist") && Wild.Has("Whistle"); }
	virtual void Need(FPropArt& Art, FWildArt& Wild) const override { Art.Need("InspectionSign"); Art.Need("HatCrate"); Wild.Need({ "Beaver", "Checklist", "Whistle" }); }

	virtual bool Start(ARoundGame& Game, bool bForced) override
	{
		// Where a road is fullest: the sign goes just in front of them, and the queue goes back along the road.
		constexpr float Window = 55.f;
		const ACrowd& Crowd = *Game.Crowd();
		TArray<const FSurfer*> All;
		for (const FSurfer& S : Crowd.Surfers) if (Suits(Game, S)) All.Add(&S);
		int32 Most = 0;
		for (const FSurfer* S : All)
		{
			const float Spot = S->Along + 6.f;
			if (Spot < 25.f || Spot > Game.Map().Roads[S->Road].Length() - 35.f) continue;
			int32 N = 0;
			for (const FSurfer* O : All) N += O->Road == S->Road && O->Along < Spot && O->Along > Spot - Window;
			if (N > Most) { Most = N; Road = S->Road; Front = Spot; Height = (float)S->Pos.Z; }
		}
		if (Most < (bForced ? 1 : 8)) return false;

		All.RemoveAll([&](const FSurfer* S) { return S->Road != Road || S->Along >= Front || S->Along <= Front - Window; });
		All.Sort([](const FSurfer& A, const FSurfer& B) { return A.Along > B.Along; });
		Queue.Reset(); Age = 0.f; Blasts = 0; Given = 0; bPreview = bForced;
		// Nobody queues behind the start of the road: this close to it, the queue is as long as the road before the sign. Step() puts seat i 1.6 + 1.15 i metres behind the sign.
		const int32 Count = FMath::Min3(All.Num(), FMath::RoundToInt(Num(TEXT("InspectionCount"))), FMath::FloorToInt((Front - 1.6f) / 1.15f) + 1);
		for (int32 i = 0; i < Count; ++i) Queue.Add({ All[i]->Id, i });

		const FRoad& R = Game.Map().Roads[Road];
		const FVector2f F = R.Forward(Front);
		Yaw = FMath::RadiansToDegrees(FMath::Atan2(-F.Y, -F.X)); // everything looks at the queue
		Sign = OnRoad(Game, 2.f, 430.f); Crate = OnRoad(Game, 1.6f, -330.f); Boss = OnRoad(Game, 1.2f, 120.f);
		Beaver.Set({ "Beaver", "Checklist", "Whistle" }, "Beaver_Whistle");
		Shout(Game, TEXT("SAFETY INSPECTION!"), TEXT("Get them before they get a helmet"));
		return true;
	}

	virtual bool KeepActive(ARoundGame& Game, FMapKeep& K) override
	{
		if (Game.Map().Roads.IsEmpty()) return false;
		K(TEXT("road"), Road, 0, Game.Map().Roads.Num() - 1);
		K(TEXT("front"), Front, 0.f, Game.Map().Roads[Road].Length());
		K(TEXT("height"), Height); K(TEXT("yaw"), Yaw); K(TEXT("age"), Age, 0.f, 600.f); K(TEXT("end"), End, 0.f, 1e9f);
		K(TEXT("blasts"), Blasts, 0, 3); K(TEXT("given"), Given, 0, 1000); K(TEXT("preview"), bPreview);
		K(TEXT("sign"), Sign); K(TEXT("crate"), Crate); K(TEXT("boss"), Boss);
		K.List(TEXT("queue"), Queue, [](FMapKeep& One, FPlace& P)
		{
			One.Who(TEXT("who"), P.Id); One(TEXT("seat"), P.Seat, 0, 1000); One(TEXT("in"), P.bIn);
		}, 256);
		if (K.Reads())
		{
			Beaver.Set({ "Beaver", "Checklist", "Whistle" }, Age >= DamFacts::At(61) ? "Beaver_Point" : "Beaver_Whistle");
			Beaver.Advance(Age >= DamFacts::At(61) ? Age - DamFacts::At(61) : Age);
			Queue.RemoveAll([&Game](const FPlace& P)
			{
				FSurfer* S = Game.Crowd()->Find(P.Id);
				if (!S || S->Info->bBoss || S->bOurs) return true;
				if (P.bIn) { S->Mood = ESurferMood::Held; S->HoldUntil = Game.Crowd()->Clock() + .5; S->HoldClip = S->Clip; }
				return false;
			});
		}
		return true;
	}

	virtual bool Step(ARoundGame& Game, float Dt) override
	{
		ACrowd& Crowd = *Game.Crowd();
		Age += Dt;
		Beaver.Advance(Dt);
		if (Age >= DamFacts::At(61) && Age - Dt < DamFacts::At(61)) Beaver.Play("Beaver_Point", 0.15f);
		static constexpr float When[] = { DamFacts::At(17), DamFacts::At(28), DamFacts::At(39) };
		while (Blasts < 3 && Age >= When[Blasts]) { ++Blasts; Game.Noise("InspectionWhistle", Boss + FVector(0, 0, 100)); }

		const float Opens = Num(TEXT("InspectionSeconds"));
		for (int32 i = Queue.Num() - 1; i >= 0; --i)
		{
			FPlace& P = Queue[i];
			FSurfer* S = Find(Game, P.Id);
			// Beaten while they waited in line. That's what the hard hat for the tank is for.
			if (!S || S->bDead) { if (P.bIn && !bPreview) ++FTankHats::Queued; Queue.RemoveAt(i); continue; }
			if (Age < When[0]) continue;
			if (!P.bIn)
			{
				if (Suits(Game, *S) && Crowd.Hold(*S, 0.5f, ESurferClip::Run, true)) P.bIn = true;
				else { Queue.RemoveAt(i); continue; }
			}
			if (S->Mood != ESurferMood::Held) { Queue.RemoveAt(i); continue; }
			S->HoldUntil = Crowd.Clock() + 0.5;

			// One hat after the other, from the front.
			if (Age >= Opens + P.Seat * 0.07f)
			{
				SmallCrowd::Carry(*S, SmallCrowd::HardHat, true);
				Crowd.BackToRoad(*S);
				if (Given++ % 3 == 0) Game.Noise("InspectionHat", S->Pos);
				Queue.RemoveAt(i);
				continue;
			}
			const FVector Spot = OnRoad(Game, -1.6f - 1.15f * P.Seat, (P.Seat % 2 ? 22.f : -22.f));
			const FVector2f To = Flat(Spot) - S->Flat();
			const float Far = To.Size(), Want = Far > 40.f ? FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)) : Yaw + 180.f;
			S->HoldClip = Far > 40.f ? ESurferClip::Run : ESurferClip::Idle;
			const FVector2f Go = To.GetSafeNormal() * FMath::Min(Far, 560.f * Dt);
			S->Pos.X += Go.X; S->Pos.Y += Go.Y;
			S->Pos.Z = FMath::FInterpTo(S->Pos.Z, (double)Crowd.Ground(S->Flat(), (float)S->Pos.Z), Dt, 16.f);
			S->Yaw += FMath::FindDeltaAngleDegrees(S->Yaw, Want) * FMath::Min(9.f * Dt, 1.f);
		}
		End = Queue.IsEmpty() ? FMath::Min(End, Age + 1.2f) : Age + 1000.f;
		return Age < End;
	}

	virtual void Draw(ARoundGame& Game, FPropArt& Art, FWildArt& Wild) override
	{
		const float Size = Smooth(Age / 0.35f) * Smooth((End - Age) / 0.4f);
		if (Size <= 0.01f) return;
		const FQuat Turn = FPropArt::Facing(Yaw);
		Art.Put("InspectionSign", FTransform(Turn, Sign, FVector(Size)), NAME_None, 0.f, &SignMemo);
		Art.Put("HatCrate", FTransform(FPropArt::Facing(Yaw + 20.f), Crate, FVector(Size)), NAME_None, 0.f, &CrateMemo);
		// A bit bigger than his cousins at the lake, because he has a job.
		Beaver.Draw(Game, Wild, FTransform(Turn, Boss, FVector(Size * 1.6f)));
	}

	virtual void Stop(ARoundGame& Game) override
	{
		for (const FPlace& P : Queue) if (FSurfer* S = Find(Game, P.Id); S && P.bIn && !S->bDead && S->Mood == ESurferMood::Held) Game.Crowd()->BackToRoad(*S);
		Queue.Reset();
		End = 1e9f;
	}

private:
	struct FPlace { int32 Id = 0, Seat = 0; bool bIn = false; };

	/** The hat is made for the usual surfer's head. */
	static bool Suits(const ARoundGame& Game, const FSurfer& S) { return IsNormal(S) && S.Kind == 0 && (S.Mood == ESurferMood::Walk || S.Mood == ESurferMood::GoHome) && Game.Map().Roads.IsValidIndex(S.Road) && !Game.Crowd()->IsOffRoad(S); }
	FVector OnRoad(const ARoundGame& Game, float Ahead, float Side) const
	{
		const FVector2f P = Game.Map().Roads[Road].At(FMath::Max(Front + Ahead, 0.f), Side);
		return FVector(P.X, P.Y, Game.Crowd()->Ground(P, Height));
	}

	TArray<FPlace> Queue;
	int32 Road = 0, Blasts = 0, Given = 0;
	bool bPreview = false;
	/** Metres along the road, and about how high it is there. */
	float Front = 0.f, Height = 0.f, Yaw = 0.f, Age = 0.f, End = 1e9f;
	FVector Sign = FVector::ZeroVector, Crate = FVector::ZeroVector, Boss = FVector::ZeroVector;
	FWildParts Beaver;
	FPropMemo SignMemo, CrateMemo;
};

// ---------------------------------------------------------------- the Plughole burps

/** A rumble, and then eight lost things fly out of the Plughole. Seven land where most surfers are. The eighth is a chest. Nothing of it hurts the car or a tower. */
class FPlugholeBurps : public FSmallSurprise
{
public:
	virtual FName Map() const override { return "Dam"; }
	virtual const TCHAR* Title() const override { return TEXT("The Plughole burps"); }
	virtual bool HasArt(const FPropArt& Art, const FWildArt&) const override
	{
		for (const FKind& K : Kinds) if (!Art.Has(K.Piece)) return false;
		return Art.Has("Burp_Shadow");
	}
	virtual void Need(FPropArt& Art, FWildArt&) const override { for (const FKind& K : Kinds) Art.Need(K.Piece); Art.Need("Burp_Shadow"); }

	virtual bool Start(ARoundGame& Game, bool bForced) override
	{
		if (!Game.Car() || (!bForced && Game.Crowd()->Alive() < 12)) return false;
		// On other maps, so only from the F1 menu, they come from somewhere behind the tank.
		const FVector2f P = Game.MapName() == Map() ? ToGame(170.f, 238.f) : Game.Map().Tank + Way(Luck(Game).FRandRange(0.f, 360.f)) * 6000.f;
		Hole = Put(Game, P, 6000.f);
		Age = 0.f; Next = 0;
		Things.Reset();
		Game.Noise2D("BurpRumble");
		return true;
	}

	virtual bool KeepActive(ARoundGame& Game, FMapKeep& K) override
	{
		K(TEXT("hole"), Hole); K(TEXT("age"), Age); K(TEXT("next"), Next, 0, 40);
		K.List(TEXT("things"), Things, [](FMapKeep& One, FThing& T)
		{
			One(TEXT("kind"), T.Kind, 0, 7); One(TEXT("chest"), T.bChest);
			One(TEXT("from"), T.From); One(TEXT("to"), T.To); One(TEXT("axis"), T.Axis);
			One(TEXT("rest"), T.Rest); One(TEXT("lean"), T.Lean);
			One(TEXT("age"), T.Age); One(TEXT("flight"), T.Fly, .01f, 600.f); One(TEXT("turns"), T.Turns);
			if (One.Reads() && !T.Axis.Normalize()) T.Axis = FVector::RightVector;
		}, 40);
		return true;
	}

	virtual bool Step(ARoundGame& Game, float Dt) override
	{
		Age += Dt;
		const int32 Count = FMath::Clamp(FMath::RoundToInt(Num(TEXT("BurpCount"))), 1, 40);
		if (Next < Count && Age >= 1.2f + Next * Num(TEXT("BurpEverySeconds"))) Launch(Game, Next++, Count);
		for (int32 i = Things.Num() - 1; i >= 0; --i)
		{
			FThing& T = Things[i];
			const float Was = T.Age;
			T.Age += Dt;
			if (T.Age >= T.Fly && Was < T.Fly) Land(Game, T);
			// The chest makes room for a real one.
			if (T.bChest && T.Age >= T.Fly + 0.5f) { Game.Loot()->Drop(T.To, false); Game.Fx()->Foam(T.To + FVector(0, 0, 80), 1.f); Things.RemoveAt(i); }
			else if (T.Age > T.Fly + Stays) { Game.Fx()->Foam(T.To + FVector(0, 0, 80), 0.8f); Things.RemoveAt(i); }
		}
		return Next < Count || Things.Num() > 0;
	}

	virtual void Draw(ARoundGame&, FPropArt& Art, FWildArt&) override
	{
		const float Warns = Num(TEXT("BurpWarnSeconds")), Wide = Num(TEXT("BurpMetres")) / 4.f;
		for (FThing& T : Things)
		{
			const FKind& K = Kinds[T.Kind];
			const FVector Up(0, 0, K.High * 100.f);
			if (T.Age < T.Fly)
			{
				// Turning and turning, and right way up when it lands.
				const float A = T.Age / T.Fly;
				Art.Put(K.Piece, FTransform(FQuat(T.Axis, (1.f - A) * T.Turns * UE_TWO_PI) * T.Rest, On(T, A) + Up), NAME_None, 0.f, &T.Memo);
				// The shadow says where, and grows until it's as wide as the blow.
				if (const float Soon = T.Age - (T.Fly - Warns); Soon > 0.f && !T.bChest)
					Art.Put("Burp_Shadow", FTransform(T.Lean, T.To + FVector(0, 0, 12), FVector(FMath::Lerp(0.35f, 1.f, FMath::Clamp(Soon / FMath::Max(Warns, 0.1f), 0.f, 1.f)) * Wide)), NAME_None, 0.f, &T.ShadowMemo);
			}
			else
			{
				// Squashed for a blink, then it lies there for a moment.
				const float S = T.Age - T.Fly, Squash = 1.f - 0.35f * FMath::Exp(-7.f * S) * FMath::Cos(18.f * S), Size = Smooth((Stays - S) / 0.3f);
				Art.Put(K.Piece, FTransform(T.Rest, T.To + Up * Squash, FVector(Size, Size, Size * Squash)), NAME_None, 0.f, &T.Memo);
			}
		}
	}

	virtual void Stop(ARoundGame& Game) override
	{
		// The chest was on its way, so it still comes.
		for (const FThing& T : Things) if (T.bChest && !Game.IsOver() && !bRoundGone) Game.Loot()->Drop(T.To, false);
		Things.Reset();
	}

	virtual bool Lookout(FVector2f& At, FVector2f& Look) const override { At = ToGame(170.f, 190.f); Look = FVector2f(0.f, -1.f); return true; }

private:
	/** The origin is in the middle of each thing. High is how far that is above the ground, in metres. */
	struct FKind { const TCHAR* Piece; float High; const TCHAR* Sound; };
	static inline const FKind Kinds[8] = { { TEXT("Piano"), 0.9f, TEXT("BurpPiano") }, { TEXT("Fridge"), 1.2f, TEXT("BurpMetal") }, { TEXT("LeftBoot"), 1.55f, TEXT("BurpSoft") }, { TEXT("TelephoneBox"), 1.75f, TEXT("BurpMetal") },
		{ TEXT("Sofa"), 0.9f, TEXT("BurpSoft") }, { TEXT("OldBathtub"), 0.7f, TEXT("BurpMetal") }, { TEXT("FishingRod"), 0.4f, TEXT("BurpSoft") }, { TEXT("WeedyChest"), 0.8f, TEXT("BurpSoft") } };
	static constexpr float Stays = 2.8f;
	struct FThing
	{
		int32 Kind = 0;
		bool bChest = false;
		FVector From = FVector::ZeroVector, To = FVector::ZeroVector, Axis = FVector::RightVector;
		FQuat Rest = FQuat::Identity, Lean = FQuat::Identity;
		float Age = 0.f, Fly = 3.f, Turns = 2.f;
		FPropMemo Memo, ShadowMemo;
	};

	static FVector On(const FThing& T, float A)
	{
		FVector P = FMath::Lerp(T.From, T.To, (double)A);
		P.Z += (2500. + FVector::Dist2D(T.From, T.To) * 0.12) * 4. * A * (1.f - A);
		return P;
	}

	/** Where a surfer will be in so many seconds. */
	static FVector2f Later(const ARoundGame& Game, const FSurfer& S, float Seconds)
	{
		if (S.Mood != ESurferMood::Walk || !Game.Map().Roads.IsValidIndex(S.Road)) return S.Flat();
		const FRoad& R = Game.Map().Roads[S.Road];
		return R.At(FMath::Min(S.Along + S.Info->Speed * Seconds, R.Length()), S.Off);
	}

	FVector Aim(const ARoundGame& Game, float Seconds) const
	{
		const TArray<FSurfer>& All = Game.Crowd()->Surfers;
		const float Wide = Num(TEXT("BurpMetres")) * 100.f;
		int32 Most = -1;
		FVector Best = FVector::ZeroVector;
		// Forty looks into the crowd find the thick of it.
		for (int32 Try = 0; Try < 40 && All.Num(); ++Try)
		{
			const FSurfer& S = All[Luck(Game).RandHelper(All.Num())];
			if (S.bDead || S.bOurs || S.Info->bFlies) continue;
			const FVector2f P = Later(Game, S, Seconds);
			// Not where another one comes down already.
			if (Things.ContainsByPredicate([&](const FThing& T) { return FVector2f::Distance(Flat(T.To), P) < Wide * 1.5f; })) continue;
			int32 N = 0;
			Game.Crowd()->Near(S.Flat(), Wide, [&N](FSurfer&) { ++N; });
			if (N > Most) { Most = N; Best = Put(Game, P, (float)S.Pos.Z + 300.f); }
		}
		return Most < 0 ? Spot(Game) : Best;
	}

	/** Free ground that the car can reach, not too far away. */
	static FVector Spot(const ARoundGame& Game)
	{
		const ABuggyPawn* Car = Game.Car();
		const FVector C = Car ? Car->GetActorLocation() : Put(Game, Game.Map().Tank, 2000.f);
		const FWalkGrid& Grid = Game.Crowd()->Grid;
		for (int32 Try = 0; Try < 60; ++Try)
		{
			const FVector2f P = Flat(C) + Way(Luck(Game).FRandRange(0.f, 360.f)) * Luck(Game).FRandRange(2000.f, 3500.f);
			if (Grid.IsLoaded() && !Grid.CanWalk(P)) continue;
			const FVector At = Put(Game, P, Grid.IsLoaded() ? Grid.HeightAt(P) + 200.f : (float)C.Z + 300.f);
			if (FMath::Abs(At.Z - C.Z) < 900.) return At;
		}
		return Put(Game, Flat(C) + FVector2f(1500.f, 0.f), (float)C.Z + 300.f);
	}

	void Launch(ARoundGame& Game, int32 i, int32 Count)
	{
		FThing& T = Things.AddDefaulted_GetRef();
		T.Fly = FMath::Max(Num(TEXT("BurpFlySeconds")), Num(TEXT("BurpWarnSeconds")) + 0.3f);
		T.bChest = i == Count - 1;
		T.Kind = T.bChest ? 7 : i % 7;
		T.From = Hole;
		T.To = FVector(1e9); // so Aim doesn't take this one for one that comes down already
		const FVector Goal = T.bChest ? Spot(Game) : Aim(Game, T.Fly);
		T.To = Goal;
		T.Lean = Leaning(Game, Goal);
		T.Rest = T.Lean * FQuat(FVector::UpVector, FMath::FRandRange(0.f, UE_TWO_PI));
		T.Axis = Raise(Way(FMath::FRandRange(0.f, 360.f)), 0.3).GetSafeNormal();
		T.Turns = (float)FMath::RandRange(2, 4);
		Game.Noise("Burp", Hole, 1.f, FMath::FRandRange(0.85f, 1.15f));
		Game.Fx()->Splash(Hole + FVector(0, 0, 100), 1.6f);
		if (i == 0) Shout(Game, TEXT("THE PLUGHOLE BURPS!"), TEXT("One of these is a chest"));
	}

	void Land(ARoundGame& Game, const FThing& T)
	{
		Game.Noise(Kinds[T.Kind].Sound, T.To);
		Game.Fx()->Puff(T.To + FVector(0, 0, 40), 320.f, DamFacts::Dust, 0.6f);
		if (T.bChest) return;
		const float Wide = Num(TEXT("BurpMetres")) * 100.f;
		Game.Fx()->Ring(T.To + FVector(0, 0, 20), Wide, DamFacts::Dust, 0.35f);
		// Half of what a basic surfer of this wave has, whoever it lands on.
		const FWaveInfo* W = Game.WaveInfo();
		const float Hits = Num(TEXT("BurpDamage")) * FGameData::Get().Enemy("Surfer").Health * (W ? W->HealthMultiplier : 1.f) * Game.DifficultyInfo().EnemyHealth;
		const FDamageFrom From{ INDEX_NONE, NAME_None, "Plughole" };
		for (FSurfer* S : Game.Crowd()->Gather(Flat(T.To), Wide))
		{
			if (FMath::Abs(S->Pos.Z - T.To.Z) > 400. || Game.Crowd()->InAir(*S)) continue;
			FVector2f Off = S->Flat() - Flat(T.To);
			Off = Off.IsNearlyZero() ? FVector2f(1.f, 0.f) : Off.GetSafeNormal();
			S->Kick = Raise(Off * 520.f, 560.f);
			Game.Crowd()->Hurt(*S, Hits, From);
			S->Kick = FVector::ZeroVector;
			if (!S->bDead && IsNormal(*S)) Game.Crowd()->KnockDown(*S, Raise(Off * 380.f, 300.f));
		}
	}

	TArray<FThing> Things;
	FVector Hole = FVector::ZeroVector;
	float Age = 0.f;
	int32 Next = 0;
};

TUniquePtr<FSmallSurprise> MakeSafetyInspection() { return MakeUnique<FSafetyInspection>(); }
TUniquePtr<FSmallSurprise> MakePlugholeBurps() { return MakeUnique<FPlugholeBurps>(); }
