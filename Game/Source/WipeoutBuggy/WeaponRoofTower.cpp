#include "FxField.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "TunePanel.h"
#include "WeaponCarPart.h"
#include "WeaponStage.h"

/**
 * Roof tower. A mini tower is of course a baby tower, in a child seat. When the pacifier pops out, somebody gets it.
 * The baby takes after your best tower: damage and size come from weapon_levels.csv, and what else the shot does from that tower's own first numbers.
 * At level 5 they are twins, and the second one takes after your second best kind.
 *
 * Mini evolution, Day Out: the babies get out. One at a time lets go of the car, lands on its nappy, stands there for 15 seconds and shoots, and toddles home.
 * Up to three are out, so you choose where they stand by driving there. A sign on the empty seat says BACK AFTER LUNCH.
 * There are only two seats, but the third one climbs out of an empty one anyway. Nobody counts.
 */
class FBabyAct : public FCarPartAct
{
	enum EBaby : int32 { Riptide, BrainFreeze, Gusto, Livewire, BigPhony, Kicker, Glare, Gurgle, Whistler, Max, Ouch, Sublet, Topps, Norbert, Clam, Most };
	struct FBaby { const TCHAR* Tower; const TCHAR* Text; FName Rig, Shot, Mouth, Sound, Day, DayMouth; };
	static const FBaby& Baby(int32 Kind)
	{
		static const FBaby All[Most] = {
			{ TEXT("WaterCannon"), TEXT("Water cannon"), "Baby_Riptide", "Shot_Riptide", "Shot_Spot_Riptide", "CannonSplash", "Day_Riptide", "Day_Shot_Riptide" },
			{ TEXT("Freezer"), TEXT("Freezer"), "Baby_BrainFreeze", "Shot_BrainFreeze", "Shot_Spot_BrainFreeze", "FreezeHit", "Day_BrainFreeze", "Day_Shot_BrainFreeze" },
			{ TEXT("GiantFan"), TEXT("Giant fan"), "Baby_Gusto", "Shot_Gusto", "Shot_Spot_Gusto", "FanGust", "Day_Gusto", "Day_Shot_Gusto" },
			{ TEXT("LightningTower"), TEXT("Lightning tower"), "Baby_Livewire", "Shot_Livewire", "Shot_Spot_Livewire", "Lightning", "Day_Livewire", "Day_Shot_Livewire" },
			{ TEXT("Decoy"), TEXT("Decoy"), "Baby_BigPhony", "Shot_BigPhony", "Shot_Spot_BigPhony", "decoy_tomato", "Day_BigPhony", "Day_Shot_BigPhony" },
			{ TEXT("RampTower"), TEXT("Ramp tower"), "Baby_Kicker", "Shot_Kicker", "Shot_Spot_Kicker", "ramp_coconut", "Day_Kicker", "Day_Shot_Kicker" },
			{ TEXT("Lighthouse"), TEXT("Lighthouse"), "Baby_Glare", "Shot_Glare", "Shot_Spot_Glare", "lighthouse_burn", "Day_Glare", "Day_Shot_Glare" },
			{ TEXT("Whirlpool"), TEXT("Whirlpool"), "Baby_Gurgle", "Shot_Gurgle", "Shot_Spot_Gurgle", "whirlpool_swallow", "Day_Gurgle", "Day_Shot_Gurgle" },
			// The two youngest have no model for the day out yet, so they go out as they sit. Max's baby throws nothing: his cheer is the hit.
			{ TEXT("LifeguardPost"), TEXT("Lifeguard post"), "Baby_Whistler", "Shot_Whistler", "Shot_Spot_Whistler", "lifeguard_ring", "Day_Whistler", "Day_Shot_Whistler" },
			{ TEXT("MaxVolume"), TEXT("Max Volume"), "Baby_Max", NAME_None, "Shot_Spot_Max", "max_baby", "Day_Max", "Day_Shot_Max" },
			// The five newest towers share a fallback seat model until their own babies are modelled.
			{ TEXT("UrchinNursery"), TEXT("Auntie Ouch"), "Baby_Ouch", "Shot_Ouch", "Shot_Spot_Ouch", "OuchStep", "Day_Ouch", "Day_Shot_Ouch" },
			{ TEXT("HermitCrab"), TEXT("Sublet"), "Baby_Sublet", "Shot_Sublet", "Shot_Spot_Sublet", "SubletSlam", "Day_Sublet", "Day_Shot_Sublet" },
			{ TEXT("ShirtCannon"), TEXT("Tank Topps"), "Baby_Topps", "Shot_Topps", "Shot_Spot_Topps", "ToppsFire", "Day_Topps", "Day_Shot_Topps" },
			{ TEXT("Signpost"), TEXT("Norbert"), "Baby_Norbert", "Shot_Norbert", "Shot_Spot_Norbert", "NorbertSign", "Day_Norbert", "Day_Shot_Norbert" },
			{ TEXT("Bank"), TEXT("Clamantha"), "Baby_Clam", "Shot_Clam", "Shot_Spot_Clam", "ClamSnap", "Day_Clam", "Day_Shot_Clam" } };
		return All[Kind];
	}

	struct FSeat { int32 Kind = Riptide; float Yaw = 0; double Fired = -100; FVector Aim = FVector::ZeroVector; FPropMemo Memo[5]; };
	/** T is its own clock, and Day is the Id of a baby that is out, or 0 for the one in the seat: the baby holds its breath below 0, and the shot lands at 1. */
	struct FShotOut { FShot W; int32 Kind = 0, Seat = 0, Target = 0, Day = 0; FVector From = FVector::ZeroVector, To = FVector::ZeroVector, At = FVector::ZeroVector, Way = FVector::ForwardVector; float Wait = 0, T = 0, Flight = 0.4f, Arch = 100; bool bOut = false; FPropMemo Memo; };
	/** The last zaps of Livewire's baby, shown for a moment. */
	struct FZap { FVector From, To; float Left = 0; int32 Seed = 0; };
	/** A baby on its day out. Since is when it began what it does. */
	enum class EDo : uint8 { Climbs, Hops, Works, Walks, Up };
	struct FDay
	{
		int32 Id = 0, Kind = 0, Seat = 0;
		EDo Do = EDo::Climbs;
		double Since = 0, Fired = -100;
		FVector At = FVector::ZeroVector, From = FVector::ZeroVector, To = FVector::ZeroVector, Aim = FVector::ZeroVector;
		float Yaw = 0, Size = 1, Small = 1;
		FPropMemo Memo;
	};
	TArray<FDay> Days;
	double NextOut = 0;
	int32 NextDay = 1;
	bool bOtherSide = false;
	FPropMemo Lunch[2];
	FSeat Seats[2];
	TArray<FShotOut> Shots;
	TArray<FZap> Zaps;
	double NextLook = 0, NextBabble = 0;
	int32 Turn = 0;
	static constexpr float Breath = 0.21f, Apart = 23.5f; // Baby_Fire and Day_Fire shoot on frame 6. Twins sit this far from the middle
	static constexpr float Tall = 1.7f, Climbing = 0.5f, Flying = 0.6f; // outside they are bigger, or nobody would see them

public:
	/** The numbers of the mini evolution. A row in data/weapon_evolution_stats.csv wins, and the F1 page wins over that. */
	static inline FTrickNumber Count = FTrickNumber(TEXT("Count"), 3.f); // babies outside at once
	static inline FTrickNumber StaySeconds = FTrickNumber(TEXT("StaySeconds"), 15.f); // so long each one stands there and shoots
	static inline FTrickNumber NearShare = FTrickNumber(TEXT("NearShare"), 0.8f); // they only get out where somebody is within this share of Reach
	/** From the F1 menu: 0 takes after the best tower, 1 and up is one kind of the list. */
	static inline int32 Copies = 0;
	static inline bool bOutNow = false, bHomeNow = false, bMoreBabies = true, bYoungest = true;
	static TArray<FString> Choices() { TArray<FString> L = { TEXT("Your best tower") }; for (int32 i = 0; i < Most; ++i) L.Add(Baby(i).Text); return L; }

	virtual TArray<FName> Pieces() const override
	{
		TArray<FName> L = { "BabySeat_Shell", "Baby_Mobile", "Baby_Milk", "Baby_Crown", "BabySeat_Empty", "Seat_Back" };
		for (int32 i = 0; i < Most; ++i) for (const FName Piece : { Baby(i).Rig, Baby(i).Shot, Baby(i).Day }) if (!Piece.IsNone() && (i < Whistler || (Arms && Arms->Art().Has(Piece)))) L.Add(Piece);
		return L;
	}
	virtual void Clear() override { Shots.Reset(); Zaps.Reset(); Days.Reset(); NextLook = NextBabble = NextOut = 0; Turn = 0; NextDay = 1; bOtherSide = false; bOutNow = bHomeNow = false; for (FSeat& S : Seats) S = FSeat(); }

	/** Whoever sits in the car shoots from there, and whoever is out shoots from the grass. */
	virtual bool FireEvolved(const FShot& W) override
	{
		TArray<int32> Taken;
		if (HomeSeats(W.Count)) SeatsFire(W, Taken);
		const bool bCar = Taken.Num() > 0;
		int32 Order = 0;
		TArray<FDay*> Working;
		for (FDay& D : Days) if (D.Do == EDo::Works) Working.Add(&D);
		const auto ShootFrom = [&](FDay& D)
		{
			const FSurfer* S = Target(FVector2f(D.At.X, D.At.Y), W, Taken);
			if (!S) return false;
			Taken.Add(S->Id);
			FShotOut B;
			B.W = W; B.Kind = D.Kind; B.Seat = D.Seat; B.Day = D.Id; B.Target = S->Id; B.To = S->Pos + Skyward(60);
			B.Wait = Breath + 0.1f * ++Order; // not all of them at once
			D.Fired = Now() + 0.1 * Order; D.Aim = B.To;
			Say("baby_fire", D.At, 0.8f, 1.1f);
			Shots.Add(MoveTemp(B));
			return true;
		};
		for (FDay* D : Working) ShootFrom(*D);
		if (bMoreBabies && Working.Num() > 0 && Taken.Num() < W.Count)
		{
			const int32 Need = W.Count - Taken.Num();
			for (int32 i = 0; i < Need; ++i) if (!ShootFrom(*Working[i % Working.Num()])) break;
		}
		if (bCar) Say("baby_fire", CarAt());
		return Taken.Num() > 0;
	}

	virtual bool Fire(const FShot& W) override
	{
		if (IsOn() && !W.bEvolved) return FireEvolved(FTricks::Stronger(W));
		TArray<int32> Taken;
		SeatsFire(W, Taken);
		if (Taken.IsEmpty()) return false;
		Say("baby_fire", CarAt());
		return true;
	}

private:
	/** The biggest crowd, and a different one for every shot. */
	const FSurfer* Target(const FVector2f& From, const FShot& W, const TArray<int32>& Taken) const
	{
		return Choose(Near(From, W.Reach, W), Taken.Num() ? 6 : 12, [&](const FSurfer& O)
		{
			float Heads = Around(O.Flat(), W.Radius);
			for (const int32 Id : Taken) if (const FSurfer* B = Who(Id); B && FVector2f::Distance(B->Flat(), O.Flat()) < W.Radius) Heads *= 0.2f;
			return Heads;
		});
	}

	void SeatsFire(const FShot& W, TArray<int32>& Taken)
	{
		for (int32 i = 0; i < W.Count; ++i)
		{
			int32 Place = W.Count > 1 ? Turn++ % 2 : 0;
			if (IsOut(Place))
			{
				if (!bMoreBabies || W.Count <= 1 || IsOut(1 - Place)) continue;
				Place = 1 - Place;
			}
			const FSurfer* S = Target(CarFlat(), W, Taken);
			if (!S) break;
			Taken.Add(S->Id);
			FSeat& Seat = Seats[Place];
			FShotOut B;
			B.W = W; B.Kind = Seat.Kind; B.Seat = Place; B.Target = S->Id; B.To = S->Pos + Skyward(60);
			B.Wait = Breath + 0.12f * i;
			Seat.Fired = Now() + 0.12 * i; Seat.Aim = B.To;
			Shots.Add(MoveTemp(B));
		}
	}

public:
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
		if (Car()) MoveDays(Dt);
		for (FZap& Z : Zaps) Z.Left -= Dt;
		Zaps.RemoveAll([](const FZap& Z) { return Z.Left <= 0.f; });

		for (int32 k = 0; k < Shots.Num(); ++k)
		{
			FShotOut& B = Shots[k];
			const FSurfer* S = Who(B.Target);
			if (S) B.To = S->Pos + Skyward(60);
			if (B.Wait > 0.f)
			{
				if (FDay* D = Outside(B.Day)) D->Aim = B.To; else Seats[B.Seat].Aim = B.To;
				B.Wait -= Dt;
				if (B.Wait > 0.f) continue;
				B.From = B.At = MouthOf(B); B.bOut = true;
				const float Far = FVector::Dist(B.From, B.To);
				B.Flight = 0.22f + Far / 5500.f; B.Arch = B.Kind == Livewire || B.Kind == Glare || B.Kind == Max ? 0.f : 40.f + Far * 0.14f; // light flies straight
				if (B.Kind == Max) { B.Flight = 0.12f; Fx().Ring(B.From, 60.f, Sun, 0.25f); } // a shout is there at once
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
		for (const FShotOut& B : Shots) if (B.bOut && B.Kind != Max) FWeaponStage::Tail(Fx(), B.At, B.Way, 260.f * Shown(B), 17.f * Shown(B), Tone(B.Kind), Tone(B.Kind));
		for (FShotOut& B : Shots) if (const FName Shot = ShotPiece(B.Kind); B.bOut && !Shot.IsNone()) Put(Shot, FTransform(Along(B.Way), B.At, FVector(Shown(B))), "Shot_Fly", FMath::Fmod(Clock(), FMath::Max(ClipSeconds(Shot, "Shot_Fly"), 0.1f)), &B.Memo);
		for (const FZap& Z : Zaps) Fx().Bolt(Z.From, Z.To, 14.f, Sun, Z.Seed + int32(Clock() * 20.f));
		for (FDay& D : Days) DrawDay(D);
		if (!PartShown()) return;
		const int32 L = Level();
		for (int32 i = 0; i < (Twins() ? 2 : 1); ++i)
		{
			FSeat& S = Seats[i];
			const FName Rig = RigPiece(S.Kind);
			FName Clip = "Baby_Suck"; float Time = Sucking(i);
			if (const float Ago = float(Now() - S.Fired); Ago >= 0.f && Ago < ClipSeconds(Rig, "Baby_Fire")) { Clip = "Baby_Fire"; Time = Ago; }
			const FTransform At = SeatNow(i);
			if (IsOut(i))
			{
				// The sign on the spring has another text now.
				Put("BabySeat_Empty", At, NAME_None, 0.f, &S.Memo[1]);
				Put("Seat_Back", FTransform(FVector(16, -28, 80)) * At, NAME_None, 0.f, &Lunch[i]);
			}
			else
			{
				Put(Rig, At, Clip, Time, &S.Memo[0]);
				Put("BabySeat_Shell", At, Clip, Time, &S.Memo[1]);
			}
			// The better the level, the more spoiled the baby.
			if (L >= 2) Put("Baby_Mobile", At, Clip, Time, &S.Memo[2]);
			if (L >= 3) Put("Baby_Milk", At, NAME_None, 0.f, &S.Memo[3]);
			if (L >= 4) Put("Baby_Crown", At, NAME_None, 0.f, &S.Memo[4]);
		}
	}

private:
	bool Twins() const { return Shot().Count > 1; }
	/** How big a shot looks. The ring where it lands shows how far it reaches. */
	float Shown(const FShotOut& B) const { return B.W.Radius / 250.f * FWeaponStage::Big("RoofTower", B.W.L->Level); }
	/** Twins do nothing at the same time. */
	float Sucking(int32 i) const { return FMath::Fmod(Clock() + 1.3f * i, FMath::Max(ClipSeconds(RigPiece(Seats[i].Kind), "Baby_Suck"), 0.1f)); }
	FTransform SeatNow(int32 i) const { return FTransform(FRotator(0, Seats[i].Yaw, 0), FVector(Twins() ? (i ? -Apart : Apart) : 0.f, 0, 0)) * PartNow(); }
	FVector Mouth(int32 i) const
	{
		if (!Car()) return CarAt() + Skyward(200);
		// Six of the eight have their spot at the origin in the art. All mouths are in the same place.
		const int32 Kind = Seats[i].Kind;
		const FVector P = Spot(RigPiece(Kind), HasRig(Kind) ? Baby(Kind).Mouth : FName("Shot_Spot_Riptide"), "Baby_Fire", Breath).GetLocation();
		return (Level() > 0 ? SeatNow(i) : PartPlace()).TransformPosition(P.IsNearlyZero() ? FVector(0, 21.5, 50.5) : P);
	}

	bool HasRig(int32 Kind) const { return Kind < Whistler || (Arms && Arms->Art().HasModel(Baby(Kind).Rig)); }
	FName RigPiece(int32 Kind) const { return HasRig(Kind) ? Baby(Kind).Rig : FName("Baby_Riptide"); }
	FName ShotPiece(int32 Kind) const { const FName P = Baby(Kind).Shot; return P.IsNone() || Kind < Whistler || (Arms && Arms->Art().HasModel(P)) ? P : FName("Shot_Riptide"); }
	/** F1: whether Whistler's and Max Volume's babies can sit on the roof. Newer towers always work with a fallback model until theirs are modelled. */
	bool Born(int32 Kind) const { return Kind < Whistler || Kind >= Ouch || (bYoungest && HasRig(Kind) && (Baby(Kind).Shot.IsNone() || (Arms && Arms->Art().HasModel(Baby(Kind).Shot)))); }
	int32 KindOf(FName Tower) const { for (int32 i = 0; i < Most; ++i) if (Tower == Baby(i).Tower && Born(i)) return i; return INDEX_NONE; }
	/** The model of a baby that is out, and what it plays there. The youngest two sit on the grass the way they sit in the seat. */
	bool HasDay(int32 Kind) const { return Kind < Whistler || (Arms && Arms->Art().HasModel(Baby(Kind).Day)); }
	FName DayPiece(int32 Kind) const { return HasDay(Kind) ? Baby(Kind).Day : RigPiece(Kind); }

	/** Whose babies are they? The tower with the most upgrades, and for the second twin the best one of another kind. */
	void TakeAfter()
	{
		int32 First = Riptide, Second = INDEX_NONE;
		if (Copies > 0 && Born(FMath::Min(Copies, (int32)Most) - 1)) First = FMath::Min(Copies, (int32)Most) - 1;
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
		case Livewire: case Max: case Clam: return Sun;
		case Glare: case BigPhony: case Topps: return Fiery;
		case Kicker: case Sublet: return Dirt;
		case Ouch: return FLinearColor(0.58f, 0.28f, 0.72f);
		case Norbert: return FLinearColor(0.2f, 0.68f, 0.36f);
		default: return Sea;
		}
	}

	// ---------------------------------------------------------------- the day out
	bool IsOut(int32 Place) const { return Days.ContainsByPredicate([Place](const FDay& D) { return D.Seat == Place; }); }
	int32 HomeSeats(int32 Shooters) const { return (IsOut(0) ? 0 : 1) + (Shooters > 1 && !IsOut(1) ? 1 : 0); }
	FDay* Outside(int32 Id) { return Id ? Days.FindByPredicate([Id](const FDay& D) { return D.Id == Id; }) : nullptr; }
	static FTransform DayNow(const FDay& D) { return FTransform(FPropArt::Facing(D.Yaw), D.At, FVector(D.Size)); }
	FVector MouthOf(const FShotOut& B)
	{
		if (!B.Day) return Mouth(B.Seat);
		const FDay* D = Outside(B.Day);
		if (!D) return Mouth(B.Seat); // it went home with the pacifier still in the air
		const FVector P = HasDay(D->Kind) ? Spot(Baby(D->Kind).Day, Baby(D->Kind).DayMouth, "Day_Fire", Breath).GetLocation() : Spot(RigPiece(D->Kind), HasRig(D->Kind) ? Baby(D->Kind).Mouth : FName("Shot_Spot_Riptide"), "Baby_Fire", Breath).GetLocation();
		return DayNow(*D).TransformPosition(P.IsNearlyZero() ? FVector(0, 19.6, 58.4) : P);
	}
	static void Begin(FDay& D, EDo Do, double T) { D.Do = Do; D.Since = T; }

	/** One more gets out, on the left and on the right in turn. False if there is no good place for it here. */
	bool SendOut(const FShot& W, bool bAnyway)
	{
		if (Airborne() || (!bAnyway && !Always() && Near(CarFlat(), W.Reach * Tuned(NearShare), W).IsEmpty())) return false;
		const FVector P = CarAt(), Go = Ahead(), Left(Go.Y, -Go.X, 0);
		const float Ground = Floor(CarFlat(), P.Z);
		for (int32 Try = 0; Try < 2; ++Try)
		{
			bOtherSide = !bOtherSide;
			const FVector Out = Left * (bOtherSide ? 1. : -1.);
			FVector To = P + Out * (290.f * Car()->GetSize()) + Car()->GetState().Velocity * FVector(Climbing, Climbing, 0) * 0.6;
			To.Z = Floor(FVector2f(To.X, To.Y), P.Z);
			if (FMath::Abs(To.Z - Ground) > 200.f) continue; // not over the edge
			FDay D;
			D.Id = NextDay++;
			// From a seat that still has somebody in it, if there is one.
			D.Seat = !IsOut(0) ? 0 : !Twins() ? 0 : !IsOut(1) ? 1 : Days.Num() % 2;
			D.Kind = Seats[D.Seat].Kind;
			D.From = D.At = SeatNow(D.Seat).GetLocation(); D.To = To;
			D.Small = D.Size = SeatNow(D.Seat).GetScale3D().X;
			D.Yaw = YawAlong(Out * -1.); // it climbs down backwards, facing the car
			Begin(D, EDo::Climbs, Now());
			Days.Add(MoveTemp(D));
			Say("baby_babble", P, 1.f, 1.15f);
			return true;
		}
		return false;
	}

	void MoveDays(float Dt)
	{
		const double T = Now();
		if (!IsOn())
		{
			for (const FDay& D : Days) Fx().Puff(D.At + Skyward(60), 60.f, Froth, 0.4f, 0.6f, 0.5f, Skyward(100));
			Days.Reset(); bOutNow = bHomeNow = false;
			return;
		}
		const float Stay = FMath::Max(Tuned(StaySeconds), 1.f);
		const FShot NowShot = FTricks::Stronger(Shot());
		const int32 Extra = bMoreBabies && NowShot.L ? FMath::Max(NowShot.Count - NowShot.L->Count, 0) : 0;
		const int32 Many = FMath::Max(FMath::RoundToInt(Tuned(Count)), 1) + Extra;
		if (bOutNow || (T >= NextOut && Days.Num() < Many)) NextOut = T + (SendOut(NowShot, bOutNow) ? Stay / Many : 0.5f);
		if (bHomeNow) for (FDay& D : Days) if (D.Do == EDo::Works) Begin(D, EDo::Walks, T);
		bOutNow = bHomeNow = false;

		for (int32 k = 0; k < Days.Num(); ++k)
		{
			FDay& D = Days[k];
			const float Ago = float(T - D.Since);
			const FVector Home = SeatNow(D.Seat).GetLocation(), Way = (CarAt() - D.At) * FVector(1, 1, 0);
			float Want = D.Yaw, Quick = 5.f;
			switch (D.Do)
			{
			case EDo::Climbs:
			{
				const float U = FMath::Clamp(Ago / Climbing, 0.f, 1.f);
				D.At = FMath::Lerp(D.From, D.To, (double)Eased(U)) + Skyward(60.f * 4.f * U * (1.f - U));
				D.Size = FMath::Lerp(D.Small, Tall, U);
				if (U >= 1.f) { D.At = D.To; Begin(D, EDo::Hops, T); Say("dayout_lands", D.At); }
				break;
			}
			case EDo::Hops:
				if (Ago >= (HasDay(D.Kind) ? ClipSeconds(Baby(D.Kind).Day, "Day_Hop") : 0.4f)) Begin(D, EDo::Works, T);
				break;
			case EDo::Works:
				if (T - D.Fired < 1.2) { Want = YawAlong(D.Aim - D.At); Quick = 14.f; }
				if (Ago > Stay) Begin(D, EDo::Walks, T);
				break;
			case EDo::Walks:
			{
				Want = YawAlong(Way);
				Hum("dayout_walk_loop", D.At);
				const FVector Next = D.At + Toward(D.Yaw) * (40.f * D.Size * Dt / FMath::Max(HasDay(D.Kind) ? ClipSeconds(Baby(D.Kind).Day, "Day_Walk") : 0.5f, 0.1f)); // 0.40 m a loop
				if (const float Ground = Floor(FVector2f(Next.X, Next.Y), D.At.Z); FMath::Abs(Ground - D.At.Z) < 40.f) D.At = FVector(Next.X, Next.Y, Ground);
				// It never catches a car that drives. After a while it puts its arms up: carry me!
				if (Ago > 3.f || Way.Size() < 350.) { D.From = D.At; Begin(D, EDo::Up, T); Say("dayout_carry", D.At); }
				break;
			}
			case EDo::Up:
			{
				Want = YawAlong(Way);
				const float Wait = 0.7f, U = FMath::Clamp((Ago - Wait) / Flying, 0.f, 1.f);
				if (Way.Size() > 5000. && Ago > Wait) { Fx().Puff(D.At + Skyward(60), 60.f, Froth, 0.4f, 0.6f, 0.5f, Skyward(100)); Days.RemoveAt(k--); continue; } // too far to fly, it is simply back
				D.At = FMath::Lerp(D.From, Home, (double)(U * U)) + Skyward(250.f * 4.f * U * (1.f - U));
				D.Size = FMath::Lerp(Tall, D.Small, U);
				if (U >= 1.f) { Say("baby_babble", Home); Days.RemoveAt(k--); continue; }
				break;
			}
			}
			D.Yaw = FMath::UnwindDegrees(D.Yaw + FMath::FindDeltaAngleDegrees(D.Yaw, Want) * (1.f - FMath::Exp(-Quick * Dt)));
		}
	}

	void DrawDay(FDay& D)
	{
		const FName Piece = DayPiece(D.Kind);
		const float Ago = float(Now() - D.Since), Since = float(Now() - D.Fired);
		if (!HasDay(D.Kind))
		{
			const bool bFires = D.Do == EDo::Works && Since >= 0.f && Since < ClipSeconds(Piece, "Baby_Fire");
			Put(Piece, DayNow(D), bFires ? FName("Baby_Fire") : FName("Baby_Suck"), bFires ? Since : FMath::Fmod(Clock() + 1.1f * D.Id, FMath::Max(ClipSeconds(Piece, "Baby_Suck"), 0.1f)), &D.Memo);
			return;
		}
		FName Clip = "Day_Stand"; float Time = Clock() + 1.1f * D.Id;
		switch (D.Do)
		{
		case EDo::Climbs: Clip = "Day_Climb"; break;
		case EDo::Hops: Clip = "Day_Hop"; Time = Ago; break;
		case EDo::Walks: Clip = "Day_Walk"; break;
		case EDo::Up: Clip = "Day_Up"; break;
		default: if (Since >= 0.f && Since < ClipSeconds(Piece, "Day_Fire")) { Clip = "Day_Fire"; Time = Since; } break;
		}
		if (Clip != "Day_Hop" && Clip != "Day_Fire") Time = FMath::Fmod(Time, FMath::Max(ClipSeconds(Piece, Clip), 0.1f));
		Put(Piece, DayNow(D), Clip, Time, &D.Memo);
	}

	/** Everybody in the splash gets the damage, and then what the big tower would do to them. */
	void Land(const FShotOut& B)
	{
		const FVector P = B.To;
		const FVector2f At(P.X, P.Y);
		const TMap<FName, float> Big = B.Kind == Max ? TMap<FName, float>() : FGameData::Get().TowerStats(Baby(B.Kind).Tower, 0, 0);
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
			FBlow Blow; Blow.End = B.Kind == Glare ? ESurferClip::HotFeet : B.Kind == Gurgle ? ESurferClip::Spun : B.Kind == Max ? ESurferClip::Loud : ESurferClip::Blasted;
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
			case Whistler: Crowd().Stop(*S, FMath::Max(Stat(TEXT("RingSeconds")), 0.4f), false); break; // the ring drops over them and holds them for a moment
			case Max:
				if (Crowd().CanStop(*S))
				{
					Crowd().Stop(*S, 0.5f, false);
					if (!S->Info->bBoss && T < S->StopUntil && S->StopClip == ESurferClip::Hit && Crowd().Has(*S, ESurferClip::Loud)) S->StopClip = ESurferClip::Loud;
				}
				break;
			case Ouch:
			{
				const float Hop = FMath::Max(Stat(TEXT("HopSeconds")), 0.6f);
				Crowd().Stop(*S, Hop, false);
				if (!S->Info->bBoss && T < S->StopUntil && S->StopClip == ESurferClip::Hit && Crowd().Has(*S, ESurferClip::Hop)) S->StopClip = ESurferClip::Hop;
				break;
			}
			case Sublet: Crowd().Push(*S, 1.5f, Away); break;
			case Topps: Crowd().Wear(*S, 1.2f, FMath::Max(Stat(TEXT("TeamSeconds")) * 0.4f, 3.f), false); break;
			case Norbert: Crowd().Chill(*S, 0.3f, 2.5f); Crowd().Push(*S, 0.8f, Away); break;
			case Clam: Crowd().Stop(*S, 0.5f, false); Crowd().Push(*S, 0.8f, Away); break;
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
		case Kicker: case Sublet: Fx().Burst(P, 9, Power, Dirt, Froth, 0.1f); break;
		case Glare: Fx().Splash(P, Power, EFxLook::Heat); break;
		case Max: Fx().Ring(Foot + Skyward(40), B.W.Radius * 0.6f, Sun, 0.25f); Fx().Burst(P, 6, Power, Sun, Froth, 0.2f); break; // sound, not water
		case Ouch: case Topps: case Norbert: case Clam: Fx().Burst(P, 9, Power, Tone(B.Kind), Froth, 0.15f); break;
		default: Fx().Splash(P, Power); break;
		}
		// A small shot at the first levels, but the ring shows how far it reaches.
		Fx().Ring(Foot + Skyward(12), B.W.Radius, Tone(B.Kind), 0.35f);
		Say(Baby(B.Kind).Sound, P, 0.5f, 1.4f); // the father's own sound, in small
	}
};

static TWeaponAct<FBabyAct> RoofTower(TEXT("RoofTower"), TEXT("Babies"));

/** More lines on a page that is there already, to see every baby without building its tower. */
static FTunePageMaker RoofTowerLines(TEXT("Weapon habits"), 44, [](FTunePage& P, UTunePanel&)
{
	P.Switch(TEXT("Roof tower: Whistler's and Max Volume's babies"), "RoofTowerYoungest", [] { return FBabyAct::bYoungest; }, [](bool b) { FBabyAct::bYoungest = b; }).Starts(1);
	P.Choice(TEXT("The baby on the roof takes after"), "RoofTowerCopies", [] { return FBabyAct::Choices(); }, [] { return FBabyAct::Copies; }, [](int32 I) { FBabyAct::Copies = I; }).Starts(0);
}, FTricks::Shown);

static FTunePageMaker DayOutLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Roof tower, Day Out: babies outside at once"), TEXT(""), TEXT("RoofTower"), FBabyAct::Count, 1, 1, 8, 0);
	FTricks::Line(P, TEXT("Roof tower, Day Out: how long each one stays"), TEXT("s"), TEXT("RoofTower"), FBabyAct::StaySeconds, 1, 3, 60, 0);
	P.Switch(TEXT("Roof tower, Day Out: More at once adds outdoor babies and keeps shots"), "DayOutMoreAtOnce", [] { return FBabyAct::bMoreBabies; }, [](bool b) { FBabyAct::bMoreBabies = b; }).Starts(1);
	P.Action(TEXT("Roof tower, Day Out: one more baby gets out"), [] { FBabyAct::bOutNow = true; });
	P.Action(TEXT("Roof tower, Day Out: everybody home"), [] { FBabyAct::bHomeNow = true; });
}, FTricks::Shown);
