#include "FxField.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "TuneMenu.h"
#include "TunePanel.h"
#include "WeaponCarPart.h"

/**
 * Roof tower. A mini tower is of course a baby tower, in a child seat. When the pacifier pops out, somebody gets it.
 * The baby takes after your best tower: damage and size come from weapon_levels.csv, and what else the shot does from that tower's own first numbers.
 * At level 5 they are twins, and the second one takes after your second best kind.
 */
class FBabyAct : public FCarPartAct
{
	enum EBaby : int32 { Riptide, BrainFreeze, Gusto, Livewire, BigPhony, Kicker, Glare, Gurgle, Most };
	struct FBaby { const TCHAR* Tower; const TCHAR* Text; FName Rig, Shot, Mouth, Sound; };
	static const FBaby& Baby(int32 Kind)
	{
		static const FBaby All[Most] = {
			{ TEXT("WaterCannon"), TEXT("Water cannon"), "Baby_Riptide", "Shot_Riptide", "Shot_Spot_Riptide", "CannonSplash" },
			{ TEXT("Freezer"), TEXT("Freezer"), "Baby_BrainFreeze", "Shot_BrainFreeze", "Shot_Spot_BrainFreeze", "FreezeHit" },
			{ TEXT("GiantFan"), TEXT("Giant fan"), "Baby_Gusto", "Shot_Gusto", "Shot_Spot_Gusto", "FanGust" },
			{ TEXT("LightningTower"), TEXT("Lightning tower"), "Baby_Livewire", "Shot_Livewire", "Shot_Spot_Livewire", "Lightning" },
			{ TEXT("Decoy"), TEXT("Decoy"), "Baby_BigPhony", "Shot_BigPhony", "Shot_Spot_BigPhony", "decoy_tomato" },
			{ TEXT("RampTower"), TEXT("Ramp tower"), "Baby_Kicker", "Shot_Kicker", "Shot_Spot_Kicker", "ramp_coconut" },
			{ TEXT("Lighthouse"), TEXT("Lighthouse"), "Baby_Glare", "Shot_Glare", "Shot_Spot_Glare", "lighthouse_burn" },
			{ TEXT("Whirlpool"), TEXT("Whirlpool"), "Baby_Gurgle", "Shot_Gurgle", "Shot_Spot_Gurgle", "whirlpool_swallow" } };
		return All[Kind];
	}

	struct FSeat { int32 Kind = Riptide; float Yaw = 0; double Fired = -100; FVector Aim = FVector::ZeroVector; FPropMemo Memo[5]; };
	/** T is its own clock: the baby holds its breath below 0, and the shot lands at 1. */
	struct FShotOut { FShot W; int32 Kind = 0, Seat = 0, Target = 0; FVector From = FVector::ZeroVector, To = FVector::ZeroVector, At = FVector::ZeroVector, Way = FVector::ForwardVector; float Wait = 0, T = 0, Flight = 0.4f, Arch = 100; bool bOut = false; FPropMemo Memo; };
	/** The last zaps of Livewire's baby, shown for a moment. */
	struct FZap { FVector From, To; float Left = 0; int32 Seed = 0; };
	FSeat Seats[2];
	TArray<FShotOut> Shots;
	TArray<FZap> Zaps;
	double NextLook = 0, NextBabble = 0;
	int32 Turn = 0;
	static constexpr float Breath = 0.21f, Apart = 23.5f; // Baby_Fire shoots on frame 6. Twins sit this far from the middle

public:
	/** From the F1 menu: 0 takes after the best tower, 1 and up is one kind of the list. */
	static inline int32 Copies = 0;
	static TArray<FString> Choices() { TArray<FString> L = { TEXT("Your best tower") }; for (int32 i = 0; i < Most; ++i) L.Add(Baby(i).Text); return L; }

	virtual TArray<FName> Pieces() const override
	{
		TArray<FName> L = { "BabySeat_Shell", "Baby_Mobile", "Baby_Milk", "Baby_Crown" };
		for (int32 i = 0; i < Most; ++i) { L.Add(Baby(i).Rig); L.Add(Baby(i).Shot); }
		return L;
	}
	virtual void Clear() override { Shots.Reset(); Zaps.Reset(); NextLook = NextBabble = 0; for (FSeat& S : Seats) S = FSeat(); }

	virtual bool Fire(const FShot& W) override
	{
		TArray<int32> Taken;
		for (int32 i = 0; i < W.Count; ++i)
		{
			// The biggest crowd, and a different one for every shot.
			const FSurfer* S = Choose(Near(CarFlat(), W.Reach, W), i ? 6 : 12, [&](const FSurfer& O)
			{
				float Heads = Around(O.Flat(), W.Radius);
				for (const int32 Id : Taken) if (const FSurfer* B = Who(Id); B && FVector2f::Distance(B->Flat(), O.Flat()) < W.Radius) Heads *= 0.2f;
				return Heads;
			});
			if (!S) break;
			Taken.Add(S->Id);
			FSeat& Seat = Seats[W.Count > 1 ? Turn++ % 2 : 0];
			FShotOut B;
			B.W = W; B.Kind = Seat.Kind; B.Seat = int32(&Seat - Seats); B.Target = S->Id; B.To = S->Pos + Skyward(60);
			B.Wait = Breath + 0.12f * i;
			Seat.Fired = Now() + 0.12 * i; Seat.Aim = B.To;
			Shots.Add(MoveTemp(B));
		}
		if (Taken.IsEmpty()) return false;
		Say("baby_fire", CarAt());
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		const double T = Now();
		if (T >= NextLook) { NextLook = T + 1.5; TakeAfter(); }
		if (Car() && Level() > 0)
		{
			if (NextBabble <= 0.0) NextBabble = T + 4.0;
			else if (T >= NextBabble) { NextBabble = T + Dice().FRandRange(6.5f, 9.5f); Say("baby_babble", CarAt()); }
			for (FSeat& S : Seats)
			{
				// The whole seat turns to whoever gets it next, and back to you afterwards.
				float Want = 0.f;
				if (T - S.Fired < 1.2) { const FVector D = PartPlace().InverseTransformPosition(S.Aim); Want = FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)) - 90.f; }
				S.Yaw = FMath::UnwindDegrees(S.Yaw + FMath::FindDeltaAngleDegrees(S.Yaw, Want) * (1.f - FMath::Exp(-Dt * (T - S.Fired < 1.2 ? 16.f : 4.f))));
			}
		}
		for (FZap& Z : Zaps) Z.Left -= Dt;
		Zaps.RemoveAll([](const FZap& Z) { return Z.Left <= 0.f; });

		for (int32 k = 0; k < Shots.Num(); ++k)
		{
			FShotOut& B = Shots[k];
			const FSurfer* S = Who(B.Target);
			if (S) B.To = S->Pos + Skyward(60);
			if (B.Wait > 0.f)
			{
				Seats[B.Seat].Aim = B.To;
				B.Wait -= Dt;
				if (B.Wait > 0.f) continue;
				B.From = B.At = Mouth(B.Seat); B.bOut = true;
				const float Far = FVector::Dist(B.From, B.To);
				B.Flight = 0.22f + Far / 5500.f; B.Arch = B.Kind == Livewire || B.Kind == Glare ? 0.f : 40.f + Far * 0.14f; // light flies straight
				Fx().Puff(B.From, 26.f, Tone(B.Kind), 0.3f, 0.5f, 0.3f, (B.To - B.From).GetSafeNormal() * 250.);
				continue;
			}
			B.T += Dt / B.Flight;
			const FVector Was = B.At;
			B.At = FMath::Lerp(B.From, B.To, (double)FMath::Min(B.T, 1.f)) + Skyward(B.Arch * 4.f * B.T * (1.f - FMath::Min(B.T, 1.f)));
			if (!(B.At - Was).IsNearlyZero()) B.Way = (B.At - Was).GetSafeNormal();
			if (B.T < 1.f) continue;
			const FShotOut Done = B; // a copy, because a hit can end the round and clear the list
			Shots.RemoveAt(k--);
			Land(Done);
		}
	}

	virtual void Draw() override
	{
		for (FShotOut& B : Shots) if (B.bOut) Put(Baby(B.Kind).Shot, FTransform(Along(B.Way), B.At, FVector(B.W.Radius / 250.f)), "Shot_Fly", FMath::Fmod(Clock(), FMath::Max(ClipSeconds(Baby(B.Kind).Shot, "Shot_Fly"), 0.1f)), &B.Memo);
		for (const FZap& Z : Zaps) Fx().Bolt(Z.From, Z.To, 14.f, Sun, Z.Seed + int32(Clock() * 20.f));
		if (!PartShown()) return;
		const int32 L = Level();
		for (int32 i = 0; i < (Twins() ? 2 : 1); ++i)
		{
			FSeat& S = Seats[i];
			const FName Rig = Baby(S.Kind).Rig;
			FName Clip = "Baby_Suck"; float Time = Sucking(i);
			if (const float Ago = float(Now() - S.Fired); Ago >= 0.f && Ago < ClipSeconds(Rig, "Baby_Fire")) { Clip = "Baby_Fire"; Time = Ago; }
			const FTransform At = SeatNow(i);
			Put(Rig, At, Clip, Time, &S.Memo[0]);
			Put("BabySeat_Shell", At, Clip, Time, &S.Memo[1]);
			// The better the level, the more spoiled the baby.
			if (L >= 2) Put("Baby_Mobile", At, Clip, Time, &S.Memo[2]);
			if (L >= 3) Put("Baby_Milk", At, NAME_None, 0.f, &S.Memo[3]);
			if (L >= 4) Put("Baby_Crown", At, NAME_None, 0.f, &S.Memo[4]);
		}
	}

private:
	bool Twins() const { return Shot().Count > 1; }
	/** Twins do nothing at the same time. */
	float Sucking(int32 i) const { return FMath::Fmod(Clock() + 1.3f * i, FMath::Max(ClipSeconds(Baby(Seats[i].Kind).Rig, "Baby_Suck"), 0.1f)); }
	FTransform SeatNow(int32 i) const { return FTransform(FRotator(0, Seats[i].Yaw, 0), FVector(Twins() ? (i ? -Apart : Apart) : 0.f, 0, 0)) * PartNow(); }
	FVector Mouth(int32 i) const
	{
		if (!Car()) return CarAt() + Skyward(200);
		// Six of the eight have their spot at the origin in the art. All mouths are in the same place.
		const FVector P = Spot(Baby(Seats[i].Kind).Rig, Baby(Seats[i].Kind).Mouth, "Baby_Fire", Breath).GetLocation();
		return (Level() > 0 ? SeatNow(i) : PartPlace()).TransformPosition(P.IsNearlyZero() ? FVector(0, 21.5, 50.5) : P);
	}

	static int32 KindOf(FName Tower) { for (int32 i = 0; i < Most; ++i) if (Tower == Baby(i).Tower) return i; return INDEX_NONE; }

	/** Whose babies are they? The tower with the most upgrades, and for the second twin the best one of another kind. */
	void TakeAfter()
	{
		int32 First = Riptide, Second = INDEX_NONE;
		if (Copies > 0) First = FMath::Min(Copies, (int32)Most) - 1;
		else
		{
			int32 Best[Most]; for (int32& B : Best) B = -1;
			for (const TObjectPtr<ATowerActor>& X : Round().AllTowers())
				if (X && X->Info && !X->IsKnockedOut()) if (const int32 K = KindOf(X->Info->Name); K != INDEX_NONE) Best[K] = FMath::Max(Best[K], X->Tier[0] + X->Tier[1]);
			int32 Top = -1;
			for (int32 K = 0; K < Most; ++K) if (Best[K] > Top) { Top = Best[K]; First = K; }
			Top = -1;
			for (int32 K = 0; K < Most; ++K) if (K != First && Best[K] > Top) { Top = Best[K]; Second = K; }
		}
		Seats[0].Kind = First; Seats[1].Kind = Second == INDEX_NONE ? First : Second;
	}

	static FLinearColor Tone(int32 Kind)
	{
		switch (Kind)
		{
		case BrainFreeze: case Gusto: return Froth;
		case Livewire: return Sun;
		case Glare: case BigPhony: return Fiery;
		case Kicker: return Dirt;
		default: return Sea;
		}
	}

	/** Everybody in the splash gets the damage, and then what the big tower would do to them. */
	void Land(const FShotOut& B)
	{
		const FVector P = B.To;
		const FVector2f At(P.X, P.Y);
		const TMap<FName, float> Big = FGameData::Get().TowerStats(Baby(B.Kind).Tower, 0, 0);
		const auto Stat = [&Big](const TCHAR* Name) { const float* V = Big.Find(Name); return V ? *V : 0.f; };
		const double T = Crowd().Clock();
		// The lighthouse's baby hits softer and leaves the rest to the fire. It comes to the same.
		const float Damage = B.Kind == Glare ? B.W.Damage * 0.5f : B.W.Damage;

		Effect(B, P);
		TArray<int32> Hit;
		for (FSurfer* S : Near(At, B.W.Radius, B.W))
		{
			const int32 Id = S->Id;
			Hit.Add(Id);
			const FVector2f Off = S->Flat() - At;
			FBlow Blow; Blow.End = B.Kind == Glare ? ESurferClip::HotFeet : B.Kind == Gurgle ? ESurferClip::Spun : ESurferClip::Blasted;
			Blow.Kick = FVector(Off.X, Off.Y, 0).GetSafeNormal() * (B.Kind == Gurgle ? -300. : 550.) + Skyward(Dice().FRandRange(550.f, 900.f));
			Strike(*S, Damage * (B.Kind == Livewire && T < S->WetUntil ? FMath::Max(Stat(TEXT("WetDamage")), 1.f) : 1.f), B.W, Blow);
			if (S->bDead) continue;
			const FVector2f Away = S->Flat() - CarFlat();
			switch (B.Kind)
			{
			case Riptide: S->WetUntil = T + Stat(TEXT("WetSeconds")); Crowd().Push(*S, Stat(TEXT("Push")), Away); break;
			case BrainFreeze: Crowd().Chill(*S, Stat(TEXT("Slow")), Stat(TEXT("SlowSeconds"))); Crowd().Stop(*S, Stat(TEXT("FreezeSeconds")), true); break;
			case Gusto: Crowd().Ground(*S, Stat(TEXT("GroundSeconds"))); Crowd().Push(*S, Stat(TEXT("Push")), Away); break;
			case BigPhony: Crowd().Stop(*S, 0.6f, false); break; // a tomato in the face takes a moment
			case Kicker: Crowd().Push(*S, 1.f, Away); break;
			case Glare: Burn(Id, B.W, B.W.Damage * 0.5f, Stat(TEXT("BurnSeconds"))); S->HotUntil = T + Stat(TEXT("BurnSeconds")); break;
			case Gurgle: if (Off.Size() > 60.f) Crowd().Push(*S, Off.Size() * 0.008f, Off * -1.f); break; // everybody into the middle
			default: break;
			}
		}
		if (B.Kind == Livewire) Hop(B, P, Hit, FMath::RoundToInt(Stat(TEXT("Jumps"))), Stat(TEXT("JumpRange")) * 100.f);
	}

	/** The spark jumps on to whoever stands close, for half the damage. */
	void Hop(const FShotOut& B, FVector From, TArray<int32>& Hit, int32 Jumps, float Range)
	{
		for (int32 i = 0; i < Jumps; ++i)
		{
			FSurfer* Next = nullptr; float Best = MAX_flt;
			for (FSurfer* S : Near(FVector2f(From.X, From.Y), Range, B.W))
				if (const float D = FVector::Dist(S->Pos, From); !S->bDead && !Hit.Contains(S->Id) && D < Best) { Best = D; Next = S; }
			if (!Next) return;
			const FVector To = Next->Pos + Skyward(100);
			Zaps.Add({ From, To, 0.18f, Dice().RandRange(0, 999) });
			Hit.Add(Next->Id); From = To;
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = Skyward(Dice().FRandRange(700.f, 950.f));
			Strike(*Next, B.W.Damage * 0.5f, B.W, Blow);
		}
	}

	/** Bit by bit, twice a second, unless they are gone by then. */
	void Burn(int32 Id, const FShot& W, float Damage, float Seconds) const
	{
		const int32 Times = FMath::Max(FMath::RoundToInt(Seconds * 2.f), 1);
		for (int32 i = 1; i <= Times; ++i) After(0.5f * i, [this, Id, W, D = Damage / Times]
		{
			FSurfer* S = Who(Id);
			if (!S || S->bDead) return;
			FBlow Blow; Blow.End = ESurferClip::HotFeet; Blow.bAlone = true;
			Wound(*S, D, W, Blow);
		});
	}

	void Effect(const FShotOut& B, const FVector& P) const
	{
		const float Power = FMath::Clamp(B.W.Radius / 350.f, 0.5f, 1.6f) * FMath::Lerp(0.6f, 1.f, FMath::Min(B.W.Look, 1.f));
		const FVector Foot(P.X, P.Y, Floor(FVector2f(P.X, P.Y), P.Z));
		switch (B.Kind)
		{
		case BrainFreeze: Fx().Splash(P, Power, EFxLook::Ice); break;
		case Gusto: Fx().Splash(P, Power, EFxLook::Snow); break; // a cloud of white puffs
		case Livewire: Fx().Burst(P, 8, Power, Sun, Froth, 3.f, 300.f); break;
		case BigPhony: Fx().Burst(P, 12, Power, FLinearColor(0.75f, 0.05f, 0.02f), Fiery, 0.2f); break;
		case Kicker: Fx().Burst(P, 9, Power, Dirt, Froth, 0.1f); break;
		case Glare: Fx().Splash(P, Power, EFxLook::Heat); break;
		default: Fx().Splash(P, Power); break;
		}
		// A small shot at the first levels, but the ring shows how far it reaches.
		Fx().Ring(Foot + Skyward(12), B.W.Radius, Tone(B.Kind), 0.35f);
		Say(Baby(B.Kind).Sound, P, 0.5f, 1.4f); // the father's own sound, in small
	}
};

static TWeaponAct<FBabyAct> RoofTower(TEXT("RoofTower"), TEXT("Babies"));

/** One more line on a page that is there already, to see every baby without building its tower. */
static FTunePageMaker RoofTowerLines(TEXT("Weapon habits"), 44, [](FTunePage& P, UTunePanel&)
{
	P.Choice(TEXT("The baby on the roof takes after"), "RoofTowerCopies", [] { return FBabyAct::Choices(); }, [] { return FBabyAct::Copies; }, [](int32 I) { FBabyAct::Copies = I; }).Starts(0);
}, [](UWorld* W)
{
	const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
	return C && C->GetRound() && C->GetRound()->Arms();
});
