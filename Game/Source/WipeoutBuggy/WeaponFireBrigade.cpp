#include "FxField.h"
#include "RoundGame.h"
#include "WeaponStage.h"
#include "WeaponSteady.h"

/**
 * Fire brigade, the merge of Squirt gun and Fire trail. The goldfish shoots water, his new colleague shoots fire, and both always aim at the same surfer.
 * They go through everybody on the way. Where they meet there's a cloud of steam, and that's hot.
 *
 * Its round effect, "Bucket chain": everybody they beat fills a bucket. A full one flies to the tank and fills it up a bit. If the tank is fine, the car gets it.
 */
class FFireBrigadeAct : public FSteadyAct
{
	/** One jet of water and one of fire, side by side. */
	struct FPair { int32 Target = 0; FVector Water = FVector::ZeroVector, Fire = FVector::ZeroVector, WaterEnd = FVector::ZeroVector, FireEnd = FVector::ZeroVector; float Long = 0; double NextSteam = 0; FPropMemo Memo[2]; };
	struct FWet { int32 Id = 0; double Until = 0; FVector At = FVector::ZeroVector; FPropMemo Memo; };
	struct FBucket { FVector From = FVector::ZeroVector; float T = 0, Flight = 2; bool bTank = true; FPropMemo Memo; };
	TArray<FPair> Pairs;
	TArray<FWet> Wet;
	TArray<FBucket> Buckets;
	FShot Set;
	FPropMemo Fish, Water, Flame;
	/** Surfers in the bucket that is being filled, and what the tank already got in this wave. */
	float Filled = 0, Given = 0;
	int32 OfWave = 0;

	/** From the art, in cm: the top of the engine, and the two nozzles and seats seen from there. +X is left. */
	static constexpr float Roof = 30.f, FullBowl = 23.f, BowlSize = 0.82f;
	static inline const FVector WaterNozzle = FVector(9.5, 41, 15), FireNozzle = FVector(-9.5, 41, 15), Bowl = FVector(17.2, -9, 21.5), Coals = FVector(-17.2, -9, 20.5);
	static constexpr float JetSpeed = 6500.f, MostTilt = 14.f;
	static constexpr int32 SplashesSeen = 8, BucketsSeen = 6;

public:
	virtual TArray<FName> Pieces() const override { return { "Brigade_Engine", "Brigade_Gun", "Brigade_Flame", "Drill_Fish", "Squirt_Water", "Water_Jet", "Fire_Jet", "Jet_Splash", "Steam_Burst", "Brigade_Bucket" }; }
	virtual void Clear() override { FMergeAct::Clear(); Forget(); Pairs.Reset(); Wet.Reset(); Buckets.Reset(); Set = FShot(); Filled = Given = 0; OfWave = 0; }

	virtual bool Fire(const FShot& W) override
	{
		if (!Car()) return false;
		const TArray<FSurfer*> List = Closest(W.Reach, W);
		const FVector MuzzleAt = (Muzzle(Roof, WaterNozzle) + Muzzle(Roof, FireNozzle)) * 0.5;
		int32 Budget = 24;
		const auto Pick = [&](const TSet<int32>* Skip) -> const FSurfer*
		{
			for (const FSurfer* O : List) if (!O->bDead && (!Skip || !Skip->Contains(O->Id)) && JetReaches(*O, MuzzleAt, W.Reach, &Budget)) return O;
			return nullptr;
		};
		const FSurfer* First = Pick(nullptr);
		if (!First && !Always()) return false;
		const bool bWas = Shining();
		const FVector C = CarAt();
		// They stay on somebody until somebody else is clearly closer, or they would flicker between two.
		if (const FSurfer* Old = Who(Target); First && Old && !Old->bDead && List.Contains(Old) && FVector::Dist(Old->Pos, C) < FVector::Dist(First->Pos, C) * 1.2 && JetReaches(*Old, MuzzleAt, W.Reach)) First = Old;
		Target = First ? First->Id : 0;
		Set = W; Fired = Now();

		TArray<TPair<int32, FVector>> Hit;
		TSet<int32> Done;
		TArray<FVector> Steam;
		int32 N = 0;
		for (int32 i = 0; i < FMath::Max(W.Count, 1); ++i)
		{
			const FSurfer* S = i ? Pick(&Done) : First;
			if (i && !S) break;
			if (!Pairs.IsValidIndex(i)) Pairs.AddDefaulted();
			FPair& P = Pairs[i];
			P.Target = S ? S->Id : 0;
			if (!bWas) P.Long = 0.f;
			Point(P);
			++N;
			const FVector From = (P.Water + P.Fire) * 0.5, To = (P.WaterEnd + P.FireEnd) * 0.5, Way = (To - From).GetSafeNormal2D();
			for (const FSurfer* O : List) if (!O->bDead && !Done.Contains(O->Id) && ((O == S && AtJetHeight(*O, From, To)) || InJet(*O, From, To, W.Radius))) { Done.Add(O->Id); Hit.Add({ O->Id, Way }); }
			if (S && Done.Contains(S->Id) && Now() >= P.NextSteam) { P.NextSteam = Now() + FMath::Max(Effect(TEXT("SteamEvery")), 0.2f); Steam.Add(Belly(*S)); }
		}
		Pairs.SetNum(N);

		for (const TPair<int32, FVector>& H : Hit)
		{
			FSurfer* S = Who(H.Key);
			if (!S) continue;
			Splash(*S);
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = H.Value * 320. + Skyward(Dice().FRandRange(400.f, 600.f));
			Strike(*S, W.Damage, W, Blow);
		}
		for (const FVector& At : Steam) Hiss(At, W);
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		TurnTop(Dt, MostTilt);
		const bool bOn = Shining() && Level() > 0;
		if (!bOn) Pairs.Reset();
		for (FPair& P : Pairs) { Point(P); P.Long += JetSpeed * Dt; }
		if (bOn && Car()) Hum("brigade_loop", CarAt());
		const double T = Now();
		Wet.RemoveAll([T](const FWet& P) { return T > P.Until || P.Until > T + 5.; });
		for (FWet& P : Wet) if (const FSurfer* S = Who(P.Id); S && !S->bDead) P.At = Belly(*S);
		MoveBuckets(Dt);
	}

	virtual void Beaten(const FSurfer& S, bool bMine) override
	{
		if (!bMine || !EffectOn()) return;
		if (OfWave != Round().Wave()) { OfWave = Round().Wave(); Given = 0.f; }
		const float Holds = FMath::Max(Effect(TEXT("PerBucket")), 1.f);
		Filled = FMath::Min(Filled + 1.f, Holds);
		if (Filled >= Holds && Send(S.Pos)) Filled = 0.f;
	}

	virtual void Draw() override
	{
		const float Wide = 0.7f + 0.7f * FMath::Min(Set.Look, 1.f);
		for (FPair& P : Pairs)
		{
			DrawJet("Water_Jet", "Jet_Run", P.Water, P.WaterEnd, P.Long, Wide, P.Memo[0]);
			DrawJet("Fire_Jet", "Fire_Run", P.Fire, P.FireEnd, P.Long, Wide, P.Memo[1]);
			// Both glow, blue and orange, so you can follow them to whom they hit.
			const auto Glows = [&](const FVector& From, const FVector& To, const FLinearColor& Color) { FWeaponStage::Ray(Fx(), From, From + (To - From).GetClampedToMaxSize(P.Long), 75.f * Wide, Color, 0.2f); };
			Glows(P.Water, P.WaterEnd, FLinearColor(0.1f, 0.6f, 1.f));
			Glows(P.Fire, P.FireEnd, FLinearColor(1.f, 0.35f, 0.04f));
		}
		for (FWet& P : Wet) Put("Jet_Splash", FTransform(Along(CarAt() + Skyward(120) - P.At), P.At, FVector(0.6f * Grown(Set, 0.7f))), "Splash_Loop", Round01(Clock() + 0.07f * (P.Id % 7), ClipSeconds("Jet_Splash", "Splash_Loop")), &P.Memo);
		int32 Seen = 0;
		for (FBucket& B : Buckets)
		{
			if (++Seen > BucketsSeen) break;
			const FVector At = Place(B, B.T), Next = Place(B, B.T + 0.05f);
			Put("Brigade_Bucket", FTransform(FPropArt::Facing(YawAlong(Next - At)), At, FVector(2.2f * FMath::Min(1.f, 0.3f + B.T * 3.f))), "Bucket_Fly", Round01(B.T, ClipSeconds("Brigade_Bucket", "Bucket_Fly")), &B.Memo);
		}
		if (!PartShown()) return;

		const bool bOn = Shining();
		const FTransform Now1 = TopNow(Roof);
		const auto Plays = [this](FName Piece, FName Clip) { return Round01(Clock(), ClipSeconds(Piece, Clip)); };
		const FName Gun = bOn ? FName("Brigade_Fire") : FName("Brigade_Idle"), Chief = bOn ? FName("Chief_Fire") : FName("Chief_Idle"), Spark = bOn ? FName("Spark_Fire") : FName("Spark_Idle");
		Put("Brigade_Engine", PartNow(), NAME_None, 0.f, &Foot);
		Put("Brigade_Gun", Now1, Gun, Plays("Brigade_Gun", Gun), &Top);
		Put("Squirt_Water", FTransform(FQuat::Identity, Bowl, FVector(BowlSize)) * Now1, "Water_Level", 0.f, &Water);
		Put("Drill_Fish", FTransform(FQuat::Identity, Bowl + Skyward(FullBowl), FVector(BowlSize)) * Now1, Chief, Plays("Drill_Fish", Chief), &Fish);
		Put("Brigade_Flame", FTransform(Coals) * Now1, Spark, Plays("Brigade_Flame", Spark), &Flame);
	}

private:
	/** They stay on between two hits. */
	bool Shining() const { return !Pairs.IsEmpty() && Set.L && Now() - Fired < Set.L->Interval * 1.3f + 0.05f; }

	/** Water passes on one side of the target and fire on the other. */
	void Point(FPair& P) const
	{
		P.Water = Muzzle(Roof, WaterNozzle);
		P.Fire = Muzzle(Roof, FireNozzle);
		const FVector From = (P.Water + P.Fire) * 0.5;
		const FSurfer* S = Who(P.Target);
		const FVector Mid = S && !S->bDead ? Belly(*S) : P.WaterEnd.IsZero() ? From + Ahead() * 1000. : From + ((P.WaterEnd + P.FireEnd) * 0.5 - From) * 0.5;
		const FVector Way = (Mid - From).GetSafeNormal2D(), Side = FVector(Way.Y, -Way.X, 0.) * 30.;
		// Straight on from there, so they stay together behind the target as well.
		const FVector End = JetEnd(From, Mid, Set.Reach);
		P.WaterEnd = End + Side; P.FireEnd = End - Side;
	}

	void Splash(const FSurfer& S)
	{
		const double Until = Now() + 0.3;
		if (FWet* P = Wet.FindByPredicate([&S](const FWet& X) { return X.Id == S.Id; })) { P->Until = Until; return; }
		if (Wet.Num() >= SplashesSeen) return;
		FWet P; P.Id = S.Id; P.Until = Until; P.At = Belly(S);
		Wet.Add(MoveTemp(P));
	}

	void Hiss(const FVector& At, const FShot& W)
	{
		const float Wide = Far(TEXT("SteamRadius")), Hurts = W.Damage * Effect(TEXT("SteamShare"));
		if (Hurts <= 0.f) return;
		// Less than it hurts, and even less on the road ahead, so you still see where you're going.
		Show("Steam_Burst", "Steam_Puff", FTransform(FRotator(0, Dice().FRandRange(0.f, 360.f), 0), At - Skyward(60), FVector(Wide / 100.f * (OnTheRoad(At) ? 0.27f : 0.5f))), ClipSeconds("Steam_Burst", "Steam_Puff"), 0.1f);
		Say("brigade_steam", At, 1.f, Dice().FRandRange(0.92f, 1.1f));
		TArray<int32> Hit;
		for (const FSurfer* S : Near(At, Wide, W)) if (!S->bDead) Hit.Add(S->Id);
		for (const int32 Id : Hit)
		{
			FSurfer* S = Who(Id);
			if (!S) continue;
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.bAlone = true;
			Blow.Kick = (S->Pos - At).GetSafeNormal2D() * 260. + Skyward(Dice().FRandRange(500.f, 700.f));
			Strike(*S, Hurts, W, Blow);
		}
	}

	// ---- the round effect
	/** False if nobody needs it, or if this wave has had enough. Then the bucket stays full and waits. */
	bool Send(const FVector& From)
	{
		if (Buckets.Num() >= 12 || Round().IsOver()) return false;
		const bool bTank = Round().Tank() && Round().TankShare() < 0.999f && Effect(TEXT("TankHealth")) > 0.f && Given < Effect(TEXT("MostPerWave")); // at 0 in F1 they are all for the car
		if (!bTank && Round().CarHealth() >= Round().CarMax()) return false; // when the tank has had its share of this wave, the car gets the next one
		FBucket B;
		B.From = From + Skyward(60); B.bTank = bTank;
		B.Flight = FMath::Clamp(float(FVector::Dist(B.From, Goal(B))) / 3500.f, 1.f, 4.f);
		if (bTank) Given += Effect(TEXT("TankHealth"));
		Say("brigade_bucket", B.From);
		Buckets.Add(MoveTemp(B));
		return true;
	}
	FVector Goal(const FBucket& B) const { return B.bTank ? TankAt() + Skyward(500) : CarAt() + Skyward(130); }
	FVector Place(const FBucket& B, float T) const
	{
		const float U = Eased(T / B.Flight);
		const FVector To = Goal(B);
		return FMath::Lerp(B.From, To, (double)U) + Skyward(FMath::Clamp(float(FVector::Dist2D(B.From, To)) * 0.25f, 200.f, 1800.f) * FMath::Sin(U * PI));
	}
	void MoveBuckets(float Dt)
	{
		if (AskedFor()) { Given = 0.f; Filled = FMath::Max(Effect(TEXT("PerBucket")), 1.f); if (Car() && Send(CarAt() + Ahead() * 900.)) Filled = 0.f; }
		for (int32 i = Buckets.Num() - 1; i >= 0; --i)
		{
			FBucket& B = Buckets[i];
			B.T += Dt;
			if (B.T < B.Flight) continue;
			const FVector At = Goal(B);
			const bool bTank = B.bTank;
			Buckets.RemoveAtSwap(i);
			if (bTank) Round().FillTank(Effect(TEXT("TankHealth"))); else Round().HealCar(Effect(TEXT("CarHealth")));
			Fx().Splash(At, bTank ? 1.f : 0.5f);
			Say("brigade_fill", At);
		}
	}
};

static TWeaponAct<FFireBrigadeAct> FireBrigade(TEXT("FireBrigade"), TEXT("Pairs of jets"));
static FMergeEffect BucketChain(TEXT("FireBrigade"), TEXT("buckets of water fill the tank up again"));
