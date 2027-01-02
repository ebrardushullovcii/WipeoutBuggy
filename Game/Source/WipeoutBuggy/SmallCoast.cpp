// The coast's two small surprises: Lunch Break and the Gull Heist. The art, its clips and the frames named here are in art/small-surprises/README.md.
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "FxField.h"
#include "Misc/PackageName.h"
#include "RoundGame.h"
#include "SmallSurprises.h"
#include "PhoneCpu.h"
#include "SmallProgress.h"
#include "Surprises.h"

using namespace SmallTools;

namespace CoastFacts
{
	/** Frame 1 is the first. */
	static constexpr float At(float Frame) { return (Frame - 1.f) / 30.f; }
	static const FLinearColor Straw(0.9f, 0.72f, 0.3f), Sand(0.86f, 0.72f, 0.5f);
}

// ---------------------------------------------------------------- Lunch Break

/** A factory horn, and every normal surfer sits down where they are and unwraps a sandwich. They can be hit as always. It only makes them chew faster. */
class FLunchBreak : public FSmallSurprise
{
public:
	virtual FName Map() const override { return "Coast"; }
	virtual const TCHAR* Title() const override { return TEXT("Lunch Break"); }
	virtual bool HasArt(const FPropArt& Art, const FWildArt&) const override { return SmallCrowd::bHooked && Art.Has("LunchHorn"); }
	virtual void Need(FPropArt& Art, FWildArt&) const override { Art.Need("LunchHorn"); }

	virtual bool Start(ARoundGame& Game, bool bForced) override
	{
		Eaters.Reset(); Age = 0.f; Blasts = 0;
		for (FSurfer& S : Game.Crowd()->Surfers)
			if (IsNormal(S) && IsFree(S) && Game.Crowd()->Has(S, SmallCrowd::Sit)) Eaters.Add(S.Id, { CoastFacts::At(13) + float(Luck(Game).FRandRange(0.f, 1.3f)), S.Health });
		if (Eaters.Num() < (bForced ? 1 : 8)) return false;
		bHorn = BesideRoad(Game, 1000.f, Horn, Yaw);
		return true;
	}

	virtual bool KeepActive(ARoundGame& Game, FMapKeep& K) override
	{
		K(TEXT("horn"), Horn); K(TEXT("yaw"), Yaw); K(TEXT("age"), Age); K(TEXT("long"), Long);
		K(TEXT("blasts"), Blasts, 0, 3); K(TEXT("hasHorn"), bHorn);
		struct FSeat { int32 Who = INDEX_NONE; };
		TArray<FSeat> Seats;
		if (K.Reads()) Eaters.Reset();
		else for (const FSurfer& S : Game.Crowd()->Surfers) if (!S.bDead && Eaters.Contains(S.Id)) Seats.Add({ S.Id });
		K.List(TEXT("eaters"), Seats, [this](FMapKeep& One, FSeat& Seat)
		{
			One.Who(TEXT("id"), Seat.Who);
			if (Seat.Who == INDEX_NONE) return;
			FEater& E = Eaters.FindOrAdd(Seat.Who);
			One(TEXT("late"), E.Late); One(TEXT("health"), E.Health); One(TEXT("hurry"), E.Hurry);
			One(TEXT("sat"), E.bSat); One(TEXT("until"), E.Until);
		}, 1600);
		return true;
	}

	virtual bool Step(ARoundGame& Game, float Dt) override
	{
		constexpr float SitSeconds = 36.f / 30.f, UpSeconds = 34.f / 30.f;
		Age += Dt;
		Long = FMath::Max(Num(TEXT("LunchSeconds")), SitSeconds + UpSeconds + 0.5f);
		// Three blasts, each one a bit more muffled by the bag.
		static constexpr float When[] = { CoastFacts::At(13), CoastFacts::At(37), CoastFacts::At(61) };
		while (Blasts < 3 && Age >= When[Blasts])
		{
			if (bHorn) Game.Noise("LunchHorn", Horn + FVector(0, 0, 700), 1.f - 0.2f * Blasts, 1.f - 0.06f * Blasts); else Game.Noise2D("LunchHorn", 1.f - 0.2f * Blasts);
			if (Blasts++ == 0) Shout(Game, TEXT("LUNCH BREAK!"), TEXT("Everybody sits down"));
		}

		ACrowd& Crowd = *Game.Crowd();
		for (FSurfer& S : Crowd.Surfers)
		{
			FEater* E = Eaters.Find(S.Id);
			if (!E) continue;
			SmallCrowd::Carry(S, SmallCrowd::Sandwich | SmallCrowd::Bitten, false);
			const float T = Age - E->Late;
			if (T < 0.f && !S.bDead) continue;
			// Somebody in the air when the horn blows has no lunch.
			if (S.bDead || T >= Long || (!E->bSat && !IsFree(S))) { if (E->bSat) PutAway(S, *E, Crowd.Clock()); Eaters.Remove(S.Id); continue; }
			if (!E->bSat)
			{
				E->bSat = true;
				E->Health = S.Health;
				// This stop is on the house: it doesn't use up the rest that protects them from the next one.
				const double Rest = S.StopRest;
				E->Was = Crowd.Clock() < S.StopUntil ? S.StopClip : ESurferClip::Hit;
				Crowd.Stop(S, Long, false, INDEX_NONE, true);
				S.StopRest = Rest;
				E->Until = Crowd.Clock() + Long;
				if (FMath::FRand() < 0.12f) Game.Noise("LunchPaper", S.Pos, 0.7f);
			}
			if (S.Health < E->Health - 0.01f) E->Hurry = T;
			E->Health = S.Health;
			const float Up = T - (Long - UpSeconds);
			S.StopClip = T < SitSeconds ? SmallCrowd::Sit : Up >= 0.f ? SmallCrowd::GetUp : T - E->Hurry < 1.f ? SmallCrowd::ChewFast : SmallCrowd::Chew;
			// Whoever was knocked over holds no sandwich until they sit again.
			if (S.Clip != SmallCrowd::Sit && S.Clip != SmallCrowd::Chew && S.Clip != SmallCrowd::ChewFast && S.Clip != SmallCrowd::GetUp) continue;
			if (T >= CoastFacts::At(20) && Up < CoastFacts::At(10)) SmallCrowd::Carry(S, T < SitSeconds + CoastFacts::At(14) ? SmallCrowd::Sandwich : SmallCrowd::Bitten, true);
			if (T > SitSeconds && FMath::FRand() < Dt * 2.f / FMath::Max(Eaters.Num() * 0.25f, 1.f)) Game.Noise("LunchChew", S.Pos, 0.6f);
		}
		return (Eaters.Num() > 0 && Age < Long + 3.f) || Age < CoastFacts::At(91); // somebody who left the map halfway is never crossed off
	}

	virtual void Draw(ARoundGame& Game, FPropArt& Art, FWildArt&) override
	{
		if (!bHorn) return;
		// Up out of the ground, and back into it with the last bite.
		const float Size = Smooth(Age / 0.35f) * Smooth((Long + 2.2f - Age) / 0.5f);
		if (Size <= 0.01f) return;
		const bool bBlows = Age < CoastFacts::At(91);
		Art.Put("LunchHorn", FTransform(FPropArt::Facing(Yaw), Horn, FVector(Size)), bBlows ? "Horn_Blow" : "Horn_Idle", bBlows ? Age : Age - CoastFacts::At(91), &Memo);
	}

	virtual void Stop(ARoundGame& Game) override
	{
		const double Now = Game.Crowd()->Clock();
		for (FSurfer& S : Game.Crowd()->Surfers)
		{
			const FEater* E = Eaters.Find(S.Id);
			if (!E) continue;
			SmallCrowd::Carry(S, SmallCrowd::Sandwich | SmallCrowd::Bitten, false);
			// Only the lunch's own stop ends with it. A longer one that a tower put on somebody meanwhile stays.
			if (E->bSat && !S.bDead && Now >= S.FrozenUntil && S.StopUntil <= E->Until + 0.05) { S.StopUntil = Now; S.StopClip = ESurferClip::Hit; }
			else if (E->bSat && !S.bDead) PutAway(S, *E, Now);
		}
		Eaters.Reset();
	}

private:
	struct FEater { float Late = 0.f, Health = 0.f, Hurry = -100.f; bool bSat = false; double Until = 0; ESurferClip Was = ESurferClip::Hit; };
	/** Whoever still stands for another reason, such as the wait at the tank after a breaking wave, goes back to that and doesn't chew on without a sandwich. */
	static void PutAway(FSurfer& S, const FEater& E, double Now)
	{
		if (Now < S.StopUntil && (S.StopClip == SmallCrowd::Sit || S.StopClip == SmallCrowd::Chew || S.StopClip == SmallCrowd::ChewFast || S.StopClip == SmallCrowd::GetUp)) S.StopClip = E.Was;
	}
	TMap<int32, FEater> Eaters;
	FVector Horn = FVector::ZeroVector;
	float Yaw = 0.f, Age = 0.f, Long = 8.f;
	int32 Blasts = 0;
	bool bHorn = false;
	FPropMemo Memo;
};

// ---------------------------------------------------------------- Gull Heist

/** Twelve gulls carry off the stars that lie around. Whoever jumps into their nest in time gets double back. */
class FGullHeist : public FSmallSurprise
{
public:
	virtual FName Map() const override { return "Coast"; }
	virtual const TCHAR* Title() const override { return TEXT("Gull Heist"); }
	virtual bool HasArt(const FPropArt& Art, const FWildArt&) const override { return Art.Has("Nest") && Art.Has("Gull") && Art.Has("Gull_XP"); }
	virtual void Need(FPropArt& Art, FWildArt&) const override { for (const FName N : { FName("Nest"), FName("Gull"), FName("Gull_XP") }) Art.Need(N); }

	virtual bool Start(ARoundGame& Game, bool bForced) override
	{
		if (Game.MapName() != Map()) return false;
		Nest = FVector(12600., -4000., 1166.);
		// The nest leans with the hill it's on: so much up for each metre, along X and along Y of the map.
		Lean = FQuat::FindBetweenNormals(FVector::UpVector, FVector(-0.040, 0.048, 1.).GetSafeNormal());
		if (const ABuggyPawn* Car = Game.Car(); Car && FVector::Dist2D(Car->GetActorLocation(), Nest) < 1200.) return false; // it would grow right under the car
		float Lies = 0.f;
		for (const FXpDrop& D : Game.Stars()) if (D.Fly < 0.f) Lies += D.Xp;
		const float Most = Num(TEXT("GullXp"));
		if (Lies < Most * 0.3f)
		{
			if (!bForced) return false;
			// From the F1 menu there is always something to steal.
			if (const ABuggyPawn* Car = Game.Car()) for (int32 i = 0; i < 12; ++i)
				Game.DropXp(Put(Game, Flat(Car->GetActorLocation()) + Way(i * 30.f) * 2500.f, (float)Car->GetActorLocation().Z + 200.f), Most / 12.f);
		}
		Age = Taken = Over = 0.f; Left = Num(TEXT("GullSeconds")); State = EState::Steals; bHeld = bTold = false;
		Birds.Reset();
		for (int32 i = 0; i < FMath::Clamp(FMath::RoundToInt(Num(TEXT("GullCount"))), 1, 40); ++i)
		{
			FBird& B = Birds.AddDefaulted_GetRef();
			B.Seat = i * 137.5f;
			B.At = Nest + Raise(Way(B.Seat) * 7000.f, 4500.f + 60.f * i);
			B.Wait = i * 0.18f;
		}
		Game.Noise2D("GullsCome");
		return true;
	}

	virtual bool KeepActive(ARoundGame& Game, FMapKeep& K) override
	{
		int32 Phase = int32(State);
		K(TEXT("phase"), Phase, 0, int32(EState::Keeps)); K(TEXT("nest"), Nest); K(TEXT("lean"), Lean);
		K(TEXT("taken"), Taken, 0.f, 1e5f); K(TEXT("left"), Left); K(TEXT("over"), Over); K(TEXT("age"), Age);
		K(TEXT("held"), bHeld); K(TEXT("told"), bTold);
		bool bSolid = Solid.IsValid();
		K(TEXT("solid"), bSolid);
		K.List(TEXT("birds"), Birds, [](FMapKeep& One, FBird& B)
		{
			int32 Flight = int32(B.State);
			One(TEXT("flight"), Flight, 0, int32(EBird::Gone));
			One(TEXT("at"), B.At); One(TEXT("from"), B.From); One(TEXT("to"), B.To);
			One(TEXT("gone"), B.Gone, 0.f, 1.f); One(TEXT("long"), B.Long, 0.f, 600.f);
			One(TEXT("wait"), B.Wait); One(TEXT("load"), B.Load, 0.f, 1e5f); One(TEXT("yaw"), B.Yaw); One(TEXT("seat"), B.Seat);
			if (One.Reads()) { B.State = EBird(Flight); if (B.State == EBird::Hauls) B.Long = FMath::Max(B.Long, .01f); }
		}, 40);
		if (K.Reads()) { State = EState(Phase); if (bSolid && !Solid.IsValid()) MakeSolid(Game); }
		return true;
	}

	virtual bool Step(ARoundGame& Game, float Dt) override
	{
		Age += Dt; Over += Dt;
		if (State == EState::Steals && Age > 0.7f && !Solid.IsValid()) MakeSolid(Game);
		bool bBusy = false;
		for (FBird& B : Birds) { MoveBird(Game, B, Dt); bBusy |= B.State != EBird::Circles && B.State != EBird::Gone; }

		if (State == EState::Steals)
		{
			// The clock starts with the first loot in the nest. The way there doesn't count.
			if (bHeld)
			{
				if (!bTold) { bTold = true; Shout(Game, TEXT("THE GULLS TOOK YOUR STARS!"), TEXT("Jump into their nest, and get double back")); }
				Left -= Dt;
			}
			const ABuggyPawn* Car = Game.Car();
			if (Car && Taken > 0.f)
			{
				const FVector To = Car->GetActorLocation() - Nest;
				if (To.Size2D() < 420. && To.Z > -100. && To.Z < 420.) Win(Game);
			}
			if (State == EState::Steals && (Left <= 0.f || (Taken <= 0.f && !bBusy && Age > 8.f))) Give(EState::Keeps);
		}
		// Frame 5: from here on there is nothing left to drive on.
		if (State == EState::Bursts && Over >= CoastFacts::At(5)) DropSolid();
		if (State == EState::Keeps && Over > 0.6f) DropSolid();
		// What they kept comes back when the wave is over, so until then this isn't.
		// While they steal, only the lines above end it: the first gull needs longer to its star than three seconds.
		return State == EState::Bursts ? Over < 2.6f : State == EState::Steals || Taken > 0.f || Over < 3.f;
	}

	virtual void Draw(ARoundGame& Game, FPropArt& Art, FWildArt&) override
	{
		const float Size = State == EState::Keeps ? Smooth(1.f - Over / 0.6f) : Smooth(Age / 0.7f);
		if (Size > 0.01f && (State != EState::Bursts || Over < 2.5f))
			Art.Put("Nest", FTransform(Lean, Nest, FVector(Size)), State == EState::Bursts ? "Nest_Burst" : "Nest_Sway", State == EState::Bursts ? Over : Age, &Memo);
		for (FBird& B : Birds)
		{
			if (B.State == EBird::Gone || B.Wait > 0.f) continue;
			const FTransform At(FPropArt::Facing(B.Yaw), B.At, FVector(1.5));
			const float Time = Age + B.Seat * 0.013f;
			Art.Put("Gull", At, "Gull_Fly", Time, &B.Memo);
			if (B.Load > 0.f) Art.Put("Gull_XP", At, "Gull_Fly", Time, &B.StarMemo);
		}
	}

	virtual void Stop(ARoundGame& Game) override
	{
		DropSolid();
		Birds.Reset();
		const ABuggyPawn* Car = Game.Car();
		if (Car && Taken > 0.f && State != EState::Bursts && !Game.IsOver() && !bRoundGone)
		{
			const float Back = Taken * (1.f - FMath::Clamp(Num(TEXT("GullKeep")), 0.f, 1.f));
			Pay(Game, Car->GetActorLocation() - FVector(0, 0, 80), Back, 300.f);
			Shout(Game, TEXT("The gulls brought it back"), FString::Printf(TEXT("%d XP. They kept the rest"), FMath::RoundToInt(Back)));
		}
		Taken = 0.f;
	}

	virtual bool Points(FVector& At) const override { At = Nest + FVector(0, 0, 250); return State == EState::Steals && bHeld; }
	virtual bool Lookout(FVector2f& At, FVector2f& Look) const override { At = ToGame(126.f, 0.f); Look = FVector2f(0.f, -1.f); return true; }

private:
	enum class EState : uint8 { Steals, Bursts, Keeps };
	enum class EBird : uint8 { Seeks, Hauls, Circles, Leaves, Gone };
	struct FBird
	{
		EBird State = EBird::Seeks;
		FVector At = FVector::ZeroVector, From = FVector::ZeroVector, To = FVector::ZeroVector;
		/** How far it is on its way, from 0 to 1, and how long that takes. A Long of 0 has no way yet. */
		float Gone = 0.f, Long = 0.f, Wait = 0.f, Load = 0.f, Yaw = 0.f, Seat = 0.f;
		FPropMemo Memo, StarMemo;
	};

	void Give(EState Next) { State = Next; Over = 0.f; for (FBird& B : Birds) { B.State = EBird::Leaves; B.Long = B.Load = 0.f; } }

	void Go(FBird& B, const FVector& To, float Speed) const
	{
		B.From = B.At; B.To = To; B.Gone = 0.f;
		B.Long = FMath::Max((float)FVector::Dist(B.From, To) / (Speed * 100.f), 0.3f);
	}

	/** In one bow to where it wants to go. True once it's there. */
	bool Fly(const ARoundGame& Game, FBird& B, float Dt) const
	{
		const FVector Was = B.At;
		B.Gone = FMath::Min(B.Gone + Dt / B.Long, 1.f);
		const float T = Smooth(B.Gone);
		FVector P = FMath::Lerp(B.From, B.To, (double)T);
		P.Z += (300. + FVector::Dist2D(B.From, B.To) * 0.08) * 4. * T * (1.f - T);
		// Over whatever hill is in between.
		if (B.Gone > 0.1f && B.Gone < 0.9f) P.Z = FMath::Max(P.Z, (double)Game.Crowd()->Ground(Flat(P), (float)P.Z + 2000.f) + 250.);
		B.At = P;
		if (const FVector D = P - Was; D.SizeSquared2D() > 1.) B.Yaw = (float)D.Rotation().Yaw;
		return B.Gone >= 1.f;
	}

	void MoveBird(ARoundGame& Game, FBird& B, float Dt)
	{
		if (B.State == EBird::Gone || (B.Wait -= Dt) > 0.f) return;
		const float Speed = Num(TEXT("GullSpeed"));
		switch (B.State)
		{
		case EBird::Seeks:
		{
			if (B.Long <= 0.f)
			{
				// The one closest to it that no other gull has seen yet.
				const FXpDrop* Best = nullptr;
				double Near = 1e18;
				float Coming = Taken;
				for (const FBird& O : Birds) if (O.State == EBird::Seeks && O.Long > 0.f) Coming += Share();
				if (Coming < Num(TEXT("GullXp")) - 0.5f)
					for (const FXpDrop& D : Game.Stars())
					{
						const double Far = FVector::DistSquared2D(D.At, B.At);
						if (D.Fly >= 0.f || Far >= Near || Birds.ContainsByPredicate([&](const FBird& O) { return &O != &B && O.State == EBird::Seeks && O.Long > 0.f && FVector::DistSquared2D(O.To, D.At) < 100. * 100.; })) continue;
						Near = Far; Best = &D;
					}
				if (!Best) { B.State = EBird::Circles; return; }
				Go(B, Best->At + FVector(0, 0, 60), Speed);
			}
			if (!Fly(Game, B, Dt)) return;
			B.Load = Game.TakeXp(B.At, 300.f, Share());
			B.Long = 0.f;
			if (B.Load <= 0.f) return; // the car was quicker, so it looks for another one
			Taken += B.Load;
			Game.Noise("GullTakes", B.At);
			B.State = EBird::Hauls;
			Go(B, Nest + Raise(Way(B.Seat) * 150.f, 330.f), Speed);
			return;
		}
		case EBird::Hauls:
			if (!Fly(Game, B, Dt)) return;
			B.Load = 0.f; B.Long = 0.f; bHeld = true;
			B.State = EBird::Seeks; // maybe there is more
			return;
		case EBird::Circles:
		{
			// Around the nest, and very pleased about it.
			B.Seat += Dt * 70.f;
			const FVector Want = Nest + Raise(Way(B.Seat) * (750.f + FMath::Fmod(B.Seat, 90.f)), 750.f);
			const FVector D = (Want - B.At).GetClampedToMaxSize(Speed * 100.f * Dt);
			B.At += D;
			if (D.SizeSquared2D() > 1.) B.Yaw = (float)D.Rotation().Yaw;
			return;
		}
		case EBird::Leaves:
			if (B.Long <= 0.f) Go(B, B.At + Raise(Way(B.Seat) * 9000.f, 5000.f), Speed * 1.3f);
			if (Fly(Game, B, Dt)) B.State = EBird::Gone;
			return;
		default: return;
		}
	}

	float Share() const { return FMath::Max(Num(TEXT("GullXp")) / FMath::Max(Birds.Num(), 1), 1.f); }

	void Win(ARoundGame& Game)
	{
		const float Back = Taken * Num(TEXT("GullBack"));
		Pay(Game, Nest, Back, 600.f);
		Shout(Game, TEXT("NEST RAIDED!"), FString::Printf(TEXT("+%d XP"), FMath::RoundToInt(Back)));
		Give(EState::Bursts);
		Game.Noise("NestBursts", Nest);
		Game.Fx()->Burst(Nest + FVector(0, 0, 150), 40, 1.5f, CoastFacts::Straw, CoastFacts::Sand);
	}

	/** In stars of about five. They are counted in whole numbers when the car picks them up. */
	static void Pay(ARoundGame& Game, const FVector& Around, float Worth, float Radius)
	{
		int32 Rest = FMath::RoundToInt(Worth);
		const int32 Many = FMath::DivideAndRoundUp(Rest, 5);
		for (int32 i = 0; i < Many; ++i)
		{
			const int32 One = FMath::Min(Rest, 5);
			Rest -= One;
			Game.DropXp(Put(Game, Flat(Around) + Way(i * 360.f / Many) * Radius, (float)Around.Z + 200.f), (float)One);
		}
	}

	void MakeSolid(ARoundGame& Game)
	{
		// The shape comes with the art import. Without it the car drives through the straw, and everything else still works.
		ASurprises* Host = ASurprises::Of(&Game);
		const TCHAR* Path = TEXT("/Game/Art/Finds/Nest_Col");
		if (!Host || !FPackageName::DoesPackageExist(Path)) return;
		UStaticMesh* Shape = Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Game/Art/Finds/Nest_Col.Nest_Col")).TryLoad());
		if (!Shape) return;
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(Host);
		C->SetStaticMesh(Shape);
		if (FPhoneCpu::Physics())
		{
			C->SetMobility(EComponentMobility::Static);
			C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); C->SetUsingAbsoluteScale(true);
		}
		else C->SetupAttachment(Host->GetRootComponent());
		C->SetWorldLocationAndRotation(Nest, Lean);
		C->SetCollisionProfileName("BlockAll");
		C->SetGenerateOverlapEvents(false);
		C->SetCanEverAffectNavigation(false);
		C->SetHiddenInGame(true);
		C->RegisterComponent();
		Solid = C;
	}
	void DropSolid() { if (Solid.IsValid()) Solid->DestroyComponent(); Solid = nullptr; }

	TArray<FBird> Birds;
	EState State = EState::Steals;
	FVector Nest = FVector::ZeroVector;
	FQuat Lean = FQuat::Identity;
	/** XP they took so far, seconds left to jump in, and seconds since it was decided. */
	float Taken = 0.f, Left = 0.f, Over = 0.f, Age = 0.f;
	bool bHeld = false, bTold = false;
	TWeakObjectPtr<UStaticMeshComponent> Solid;
	FPropMemo Memo;
};

TUniquePtr<FSmallSurprise> MakeLunchBreak() { return MakeUnique<FLunchBreak>(); }
TUniquePtr<FSmallSurprise> MakeGullHeist() { return MakeUnique<FGullHeist>(); }
