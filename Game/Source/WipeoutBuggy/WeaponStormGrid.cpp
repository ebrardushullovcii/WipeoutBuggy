#include "WeaponStormGrid.h"
#include "Crowd.h"
#include "FxField.h"
#include "MergedTowers.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "WeaponMerge.h"

/**
 * Storm grid: lightning link and laser headlights. Lightning wool ties the car and the towers together, and whoever comes near it gets a shock.
 * The cat on the car aims a laser pointer at the thickest crowd, and a thundercloud with the face of a cat, as big as a bus, hunts the red dot.
 * Round effect, everybody plugged in: towers with nobody around shoot out of a tower where the crowd is.
 */
class FStormGridAct : public FMergeAct
{
	/** One strand of wool. Its ends are towers by their index, or the car. */
	struct FWire { int32 A = INDEX_NONE, B = INDEX_NONE; double Born = 0; FVector From = FVector::ZeroVector, To = FVector::ZeroVector; TArray<FPropMemo> Wool; };
	struct FSpark { FVector From = FVector::ZeroVector, To = FVector::ZeroVector; double Until = 0; int32 Seed = 0; };
	struct FBall { FVector From = FVector::ZeroVector, To = FVector::ZeroVector; float T = 0; FPropMemo Memo; };
	enum class ECat : uint8 { Away, Come, Chase, Pounce, Go };
	/** At is the origin of her clips. While she pounces, that is the dot, and she starts behind it. Slip is how far she stood from that start. */
	struct FCat { ECat Does = ECat::Away; float T = 0, Yaw = 0; FVector At = FVector::ZeroVector, Slip = FVector::ZeroVector; bool bHit = false; FPropMemo Memo; };

	TArray<FWire> Wires;
	TArray<FSpark> Sparks;
	TArray<FBall> Lumps;
	TMap<int32, double> Picks;
	TMap<uint64, float> HealthCache;
	TArray<float> ZeroRange;
	TArray<FSurfer*> WireHits;
	struct FFireHit { FSurfer* S; FVector From; };
	TArray<FFireHit> FireHits;
	TSet<int32> FireSeen;
	TArray<ATowerActor*> TieClose;
	TArray<FWire> TieWant;
	FCat Cat;
	FVector Dot = FVector::ZeroVector;
	FPropMemo DotMemo, BeamMemo;
	int32 Prey = 0;
	double NextTie = 0, NextLook = 0, NextChat = 0, Busy = -100;

	static constexpr int32 MostWool = 40, MostLumps = 8, MostSparks = 10;
	/** A piece of wool is 8 m long. It ends at the towers' walls, this far from their middle and this high. */
	static constexpr float WoolLong = 800.f, Wall = 240.f, High = 700.f;
	/** Whoever stands on another floor than the ground below the wool isn't hit. */
	static constexpr float Floors = 600.f;
	/** From the art: she starts 13 m behind the dot, and her paws land on frame 27. One loop of the chase is about 9 m. */
	static constexpr float Leap = 1300.f, Lands = 26.f / 30.f, Stride = 900.f;
	/** How fast she runs, in cm a second, and how fast the dot jumps to somebody else. */
	static constexpr float Pace = 2600.f, DotPace = 7.f;
	/** She stays out this many seconds after the last enemy has left. */
	static constexpr double Patience = 2.0;

public:
	virtual TArray<FName> Pieces() const override { return { "StormCat", "Wool_A", "Wool_B", "Wool_C", "WoolBall", "RedDot", "Laser_Line" }; }
	virtual FPartClips Part() const override { return { Out() ? TEXT("LaserCat_Zap") : TEXT("LaserCat_Aim"), TEXT(""), 1.f }; }
	virtual void ForgetTower(int32 Index) override
	{
		// Retie against the new list before routing any more shots. Keep the cat and prey.
		Wires.Reset(); NextTie = 0;
		FPluggedIn::Unplug();
	}

	virtual void Clear() override
	{
		FMergeAct::Clear();
		Wires.Reset(); Sparks.Reset(); Lumps.Reset(); Picks.Reset(); HealthCache.Reset(); ZeroRange.Reset(); WireHits.Reset();
		Cat = FCat(); Prey = 0; NextTie = NextLook = NextChat = 0; Busy = -100;
		FPluggedIn::Unplug();
	}

	virtual bool Fire(const FShot& W) override
	{
		// Everybody once, even where two strands cross.
		FireHits.Reset();
		FireSeen.Reset();
		const bool bNoFly = W.Info && W.Info->FlyerDamage <= 0.f;
		for (const FWire& K : Wires)
		{
			if (W.Radius < 0.f) continue;
			const FVector2f A(K.From.X, K.From.Y), Way = FVector2f(K.To.X, K.To.Y) - A;
			const float SegLen = Way.Size();
			if (SegLen < 1.f) Crowd().Gather(A, W.Radius, WireHits);
			else
			{
				const FVector2f Dir = Way / SegLen;
				const float Pad = W.Radius + 1.f;
				Crowd().Along(A - Dir * Pad, Dir, SegLen + 2.f * Pad, Pad, WireHits);
			}
			for (FSurfer* S : WireHits)
			{
				if (S->bOurs || (bNoFly && Crowd().InAir(*S))) continue;
				const float U = FMath::Clamp(((S->Flat() - A) | Way) / FMath::Max(Way.SizeSquared(), 1.f), 0.f, 1.f);
				if (FVector2f::Distance(S->Flat(), A + Way * U) > W.Radius) continue;
				const FVector P = FMath::Lerp(K.From, K.To, double(U));
				if (!Crowd().InAir(*S) && FMath::Abs(S->Pos.Z - (P.Z - Hangs(K, U))) > Floors) continue; // the wool passes over the gorge, not through it
				if (!FireSeen.Contains(S->Id)) { FireSeen.Add(S->Id); FireHits.Add({ S, P }); }
			}
		}
		WireHits.Reset();
		if (FireHits.IsEmpty()) return Always() && Wires.Num() > 0;
		const int32 Serial = Round().Serial;
		Say("storm_zap", FireHits[0].S->Pos);
		for (int32 Hi = 0; Hi < FireHits.Num(); ++Hi)
		{
			const FFireHit H = FireHits[Hi];
			const FVector At = H.S->Pos;
			// The wool is thinner than the area it guards, so lightning jumps over to everybody it gets.
			if (Sparks.Num() < MostSparks) Sparks.Add({ H.From, At + Skyward(110), Now() + 0.16, Dice().RandRange(0, 9999) });
			FBlow Blow; Blow.End = ESurferClip::Blasted;
			Blow.Kick = FVector(Dice().FRandRange(-300.f, 300.f), Dice().FRandRange(-300.f, 300.f), Dice().FRandRange(850.f, 1250.f));
			Strike(*H.S, W.Damage, W, Blow);
			if (Round().Serial != Serial || Round().IsOver()) return true;
		}
		return true;
	}

	virtual void Move(float Dt) override
	{
		const double T = Now();
		Sparks.RemoveAll([T](const FSpark& S) { return T >= S.Until; });
		Tie();
		Plug(Dt);
		if (Wires.Num() && Out()) Hum("storm_loop", CarAt());
		if (Out() && T >= NextChat) { if (NextChat > 0) Say("storm_chatter", CarAt()); NextChat = T + Dice().FRandRange(6.f, 11.f); }
		Hunt(Dt); // the last one, because her paws can end the round
	}

	virtual void Draw() override
	{
		static const FName Wools[3] = { "Wool_A", "Wool_B", "Wool_C" };
		float Sum = 0.f;
		for (const FWire& K : Wires) Sum += FVector::Dist(K.From, K.To);
		// Never more pieces than that. With towers far apart they are stretched instead.
		const float Long = FMath::Max(WoolLong, Sum / FMath::Max(MostWool - Wires.Num(), 1));
		const float Thick = FMath::Lerp(0.8f, 1.8f, FMath::Min(Shot().Look, 1.f)) * (ACrowd::bSmallWeapons ? .32f : 1.f);
		for (int32 w = 0; w < Wires.Num(); ++w)
		{
			FWire& K = Wires[w];
			const float Whole = FVector::Dist(K.From, K.To);
			if (Whole < 100.f) continue;
			const int32 Count = FMath::Max(FMath::RoundToInt(Whole / Long), 1), Shown = FMath::Clamp(FMath::CeilToInt(Count * float(Now() - K.Born) / 0.25f), 1, Count);
			const FVector Piece = (K.To - K.From) / Count;
			const FQuat Way = Along(Piece);
			K.Wool.SetNum(Count);
			for (int32 i = 0; i < Shown; ++i)
			{
				const FQuat Roll(FVector::RightVector, FMath::DegreesToRadians(float((i * 137 + w * 50) % 360)));
				// The three shapes take turns, two frames each, and in the clip each is only there while it's its turn.
				const int32 Frame = (FMath::FloorToInt(Clock() * 30.f) + 2 * ((i * 2 + w) % 3)) % 6;
				Put(Wools[Frame / 2], FTransform(Way * Roll, K.From + Piece * i, FVector(Thick, Whole / Count / WoolLong, Thick)), "Wool_Crackle", Frame / 30.f, &K.Wool[i]);
			}
		}
		for (const FSpark& S : Sparks) Fx().Bolt(S.From, S.To, 28.f, Sun, S.Seed + FMath::FloorToInt(Clock() * 30.f));
		for (FBall& L : Lumps)
		{
			const FVector P = Flying(L);
			Put("WoolBall", FTransform(FPropArt::Facing(YawAlong(L.To - L.From)), P, FVector(0.8)), "WoolBall_Roll", Clock() * 2.f, &L.Memo);
			Fx().Beam(L.From, P, 22.f, Sun, 2.5f);
		}
		DrawCat();
	}

private:
	bool Out() const { return Cat.Does != ECat::Away && Cat.Does != ECat::Go; }

	// ---- the wool

	/** Where a strand ends: at the cat on the car, or at the wall of a tower, on the side it comes from. */
	FVector End(int32 Id, const FVector& Other) const
	{
		if (Id == INDEX_NONE) return PartPlace().TransformPosition(FVector(0, 0, 105));
		const ATowerActor* X = Round().Tower(Id);
		const FVector Foot = X ? X->GetActorLocation() : Other;
		return Foot + (Other - Foot).GetSafeNormal2D() * Wall + Skyward(High);
	}
	FVector Middle(int32 Id) const { const ATowerActor* X = Id == INDEX_NONE ? nullptr : Round().Tower(Id); return X ? X->GetActorLocation() : CarAt(); }
	/** How far the wool hangs above the ground at both ends. */
	static float Hangs(const FWire& K, float U) { return FMath::Lerp(K.A == INDEX_NONE ? 250.f : High, K.B == INDEX_NONE ? 250.f : High, U); }

	/** From the car to the nearest two towers, and from every other one to the closest that is tied up already. */
	void Tie()
	{
		const double T = Now();
		if (Level() == 0 || !Car()) { Wires.Reset(); return; }
		if (T >= NextTie)
		{
			NextTie = T + 0.3;
			const FShot W = Shot();
			const FVector C = CarAt();
			TieClose.Reset();
			for (const TObjectPtr<ATowerActor>& X : Round().AllTowers()) if (X && !X->IsKnockedOut() && !MergedTowers::Whole(Round(), *X) && FVector::Dist2D(X->GetActorLocation(), C) <= W.Reach) TieClose.Add(X.Get());
			TieClose.Sort([&C](const ATowerActor& X, const ATowerActor& Y) { return FVector::DistSquared2D(X.GetActorLocation(), C) < FVector::DistSquared2D(Y.GetActorLocation(), C); });
			if (TieClose.Num() > W.Count) TieClose.SetNum(W.Count, EAllowShrinking::No);
			TieWant.Reset();
			for (int32 i = 0; i < TieClose.Num(); ++i)
			{
				FWire K;
				K.B = TieClose[i]->Index;
				if (i >= 2)
				{
					float Least = MAX_flt;
					for (int32 k = 0; k < i; ++k) if (const float D = FVector::DistSquared2D(TieClose[k]->GetActorLocation(), TieClose[i]->GetActorLocation()); D < Least) { Least = D; K.A = TieClose[k]->Index; }
				}
				K.Born = T;
				TieWant.Add(MoveTemp(K));
			}
			// Whoever was tied up before stays so, without shooting out again.
			for (FWire& K : TieWant) if (FWire* Old = Wires.FindByPredicate([&K](const FWire& O) { return O.A == K.A && O.B == K.B; })) { K.Born = Old->Born; K.Wool = MoveTemp(Old->Wool); }
			Swap(Wires, TieWant);
			TieWant.Reset();
		}
		for (FWire& K : Wires) { K.From = End(K.A, Middle(K.B)); K.To = End(K.B, Middle(K.A)); }
	}

	// ---- the cat and the dot

	void Next(ECat Does) { Cat.Does = Does; Cat.T = 0.f; Cat.bHit = false; }

	void Hunt(float Dt)
	{
		if (!Car()) return;
		const double T = Now();
		const FShot W = Shot();
		Cat.T += Dt;
		if (Level() > 0 && T >= NextLook && Cat.Does != ECat::Pounce)
		{
			NextLook = T + 0.5;
			// The dot likes thick crowds, and those that the driver can see.
			const FSurfer* S = Choose(Near(CarFlat(), W.Reach, W), 16, [&](const FSurfer& O) { return Around(O.Flat(), W.Radius) / (1.f + FVector2f::Distance(O.Flat(), CarFlat()) / 3000.f); });
			Prey = S ? S->Id : 0;
			if (S) Busy = T;
		}
		const FSurfer* S = Who(Prey);
		const bool bStay = Level() > 0 && !Round().IsOver() && T - Busy < Patience;
		if (Cat.Does != ECat::Pounce)
		{
			// With nobody there it dances on the road in front of the car.
			const FVector Free = CarAt() + Ahead() * 1500. + Toward(Clock() * 140.f) * 300.;
			const FVector To = S ? S->Pos : OnFloor(FVector2f(Free.X, Free.Y), CarAt().Z);
			Dot = Cat.Does == ECat::Away ? To : FMath::VInterpTo(Dot, To, Dt, DotPace);
			Dot = OnFloor(FVector2f(Dot.X, Dot.Y), To.Z);
		}
		const FVector Way = (Dot - Cat.At) * FVector(1, 1, 0);
		switch (Cat.Does)
		{
		case ECat::Away:
			if (!bStay) break;
			Cat.At = CarAt() + Ahead() * 900. + Car()->GetActorRightVector() * 700.;
			Cat.At = OnFloor(FVector2f(Cat.At.X, Cat.At.Y), CarAt().Z);
			Cat.Yaw = YawAlong(Dot - Cat.At);
			Next(ECat::Come);
			Say("storm_start", Cat.At);
			break;
		case ECat::Come:
			Cat.Yaw += FMath::FindDeltaAngleDegrees(Cat.Yaw, YawAlong(Way)) * FMath::Min(Dt * 4.f, 1.f);
			if (Cat.T >= ClipSeconds("StormCat", "Storm_Appear")) Next(ECat::Chase);
			break;
		case ECat::Chase:
		{
			if (!bStay) { Next(ECat::Go); Say("storm_end", Cat.At); break; }
			Cat.Yaw += FMath::FindDeltaAngleDegrees(Cat.Yaw, YawAlong(Way)) * FMath::Min(Dt * 7.f, 1.f);
			if (S && Way.Size() <= Leap && Cat.T > 0.5f)
			{
				const FVector Mark = Lead(*S, Lands);
				Cat.Yaw = YawAlong(Mark - Cat.At);
				Dot = Mark;
				Cat.Slip = Cat.At - (Dot - Toward(Cat.Yaw) * Leap);
				Cat.Slip.Z = 0;
				Cat.At = Dot;
				Next(ECat::Pounce);
				Say("storm_pounce", Dot);
				break;
			}
			const FVector P = Cat.At + Way.GetSafeNormal() * FMath::Min(Pace * Dt, FMath::Max(float(Way.Size()) - Leap * 0.7f, 0.f));
			Cat.At = OnFloor(FVector2f(P.X, P.Y), Cat.At.Z);
			break;
		}
		case ECat::Pounce:
			if (!Cat.bHit && Cat.T >= Lands) { Cat.bHit = true; Thunder(W); return; }
			if (Cat.T >= ClipSeconds("StormCat", "Storm_Pounce")) { Cat.Slip = FVector::ZeroVector; Next(ECat::Chase); }
			break;
		case ECat::Go:
			if (Cat.T >= ClipSeconds("StormCat", "Storm_Vanish")) Next(ECat::Away);
			break;
		}
	}

	/** Both paws on the dot. */
	void Thunder(const FShot& W)
	{
		const FVector Mid = Cat.At;
		for (int32 i = 0; i < 3; ++i) Sparks.Add({ Mid + Skyward(2600) + Toward(i * 120.f) * 500., Mid + Skyward(20), Now() + 0.3, Dice().RandRange(0, 9999) });
		Fx().Burst(Mid + Skyward(60), 14, 1.2f, Sun, Froth, 3.f);
		Fx().Ring(Mid, W.Radius, Sun, 0.35f);
		Shake(Mid, 0.45f);
		const int32 Serial = Round().Serial;
		for (FSurfer* S : Near(Mid, W.Radius, W))
		{
			FBlow Blow; Blow.End = ESurferClip::Blasted;
			Blow.Kick = (S->Pos - Mid).GetSafeNormal2D() * Dice().FRandRange(500.f, 900.f) + Skyward(Dice().FRandRange(800.f, 1200.f));
			Strike(*S, W.Damage, W, Blow);
			if (Round().Serial != Serial || Round().IsOver()) return;
		}
	}

	void DrawCat()
	{
		if (Cat.Does == ECat::Away) return;
		const float Size = FMath::Lerp(0.6f, 1.f, FMath::Min(Shot().Look, 1.f));
		FName Clip = "Storm_Chase"; float Time = Clock() * Pace / Stride * ClipSeconds("StormCat", "Storm_Chase");
		FVector P = Cat.At;
		if (Cat.Does == ECat::Come) { Clip = "Storm_Appear"; Time = Cat.T; }
		else if (Cat.Does == ECat::Go) { Clip = "Storm_Vanish"; Time = Cat.T; }
		else if (Cat.Does == ECat::Pounce)
		{
			Clip = "Storm_Pounce"; Time = Cat.T;
			// A smaller cat jumps less far inside her clip, so the rest of the way comes from here.
			const float Left = 1.f - Eased(Cat.T / Lands);
			P += (Cat.Slip - Toward(Cat.Yaw) * (Leap * (1.f - Size))) * Left;
			P.Z = FMath::Lerp(double(VisualFloor(FVector2f(P.X, P.Y), Cat.At.Z)), Cat.At.Z, double(1.f - Left));
		}
		Put("StormCat", FTransform(FPropArt::Facing(Cat.Yaw), P, FVector(Size)), Clip, Time, &Cat.Memo);
		if (!Out()) return;
		Put("RedDot", FTransform(OnSlope(Dot, 0.f), Dot + Skyward(8), FVector::OneVector), "Dot_Jitter", Clock(), &DotMemo);
		const FVector From = PartPlace().TransformPosition(FVector(0, 50, 60));
		const FVector Beam = Dot + Skyward(15) - From;
		if (Beam.Size() > 100.) Put("Laser_Line", FTransform(Along(Beam), From, FVector(1, Beam.Size() / 100., 1)), NAME_None, 0.f, &BeamMemo);
	}

	// ---- the round effect: everybody plugged in. The towers do the rest, see FPluggedIn.

	FVector Flying(const FBall& L) const { const float U = FMath::Clamp(L.T / FPluggedIn::Travel, 0.f, 1.f); return FMath::Lerp(L.From, L.To, double(U)) + Skyward(500.f * FMath::Sin(U * PI)); }

	void Plug(float Dt)
	{
		for (FBall& L : Lumps)
		{
			L.T += Dt;
			if (L.T >= FPluggedIn::Travel) Fx().Burst(L.To, 8, 1.f, Sun, Froth, 3.f);
		}
		Lumps.RemoveAll([](const FBall& L) { return L.T >= FPluggedIn::Travel; });
		if (!EffectOn()) { FPluggedIn::Unplug(); return; }

		for (const FPluggedIn::FLump& L : FPluggedIn::Sent)
		{
			const ATowerActor* A = Round().Tower(L.From); const ATowerActor* B = Round().Tower(L.To);
			if (!A || !B || Lumps.Num() >= MostLumps) continue;
			FBall N;
			N.From = End(L.From, B->GetActorLocation()); N.To = End(L.To, A->GetActorLocation());
			Say("storm_lump", N.From);
			Lumps.Add(MoveTemp(N));
		}
		FPluggedIn::Sent.Reset();

		FPluggedIn::DamageShare = Effect(TEXT("DamageShare"));
		if (AskedFor()) Picks.Reset();
		const TArray<TObjectPtr<ATowerActor>>& All = Round().AllTowers();
		const double T = Now(), Every = FMath::Max(Effect(TEXT("PickSeconds")), 0.1f);
		bool bCacheReady = false;
		const auto CachedHealth = [&](int32 Index, const ATowerActor& Y, float TowerRange)
		{
			if (!bCacheReady)
			{
				bCacheReady = true;
				HealthCache.Reset();
				ZeroRange.Reset();
				ZeroRange.Init(-1.f, All.Num());
			}
			if (TowerRange <= ZeroRange[Index]) return 0.f;
			uint32 RangeBits = 0;
			FMemory::Memcpy(&RangeBits, &TowerRange, sizeof(RangeBits));
			const uint64 Key = (uint64(uint32(Index)) << 32) | uint64(RangeBits);
			if (const float* Found = HealthCache.Find(Key)) return *Found;
			const float Sum = HealthAround(Y, TowerRange);
			HealthCache.Add(Key, Sum);
			if (Sum <= 0.f && TowerRange > ZeroRange[Index]) ZeroRange[Index] = TowerRange;
			return Sum;
		};
		for (int32 i = 0; i < All.Num(); ++i)
		{
			const ATowerActor* X = All[i].Get();
			if (!X || X->IsKnockedOut()) { FPluggedIn::Exits.Remove(i); continue; }
			const float TowerRange = X->Range();
			if (TowerRange <= 0.f) { FPluggedIn::Exits.Remove(i); continue; }
			// Not all in the same frame, because everyone looks at everyone.
			if (!Picks.Contains(i)) Picks.Add(i, T + Every * i / All.Num());
			if (T < Picks[i]) continue;
			Picks[i] = T + Every;
			int32 Best = INDEX_NONE;
			float Most = 0.f;
			if (Crowd().Alive() > 0 && !AnyHealthAround(*X, TowerRange))
			{
				if (bCacheReady && TowerRange > ZeroRange[i]) ZeroRange[i] = TowerRange;
				const ATowerActor* OwnWhole = MergedTowers::Whole(Round(), *X);
				for (int32 k = 0; k < All.Num(); ++k)
				{
					const ATowerActor* Y = All[k].Get();
					if (k == i || !Y || Y == OwnWhole || Y->IsKnockedOut() || MergedTowers::Whole(Round(), *Y)) continue;
					if (const float H = CachedHealth(k, *Y, TowerRange); H > Most) { Most = H; Best = k; }
				}
			}
			if (Best == INDEX_NONE) FPluggedIn::Exits.Remove(i); else FPluggedIn::Exits.Add(i, Best);
		}
	}

	bool AnyHealthAround(const ATowerActor& X, float TowerRange) const
	{
		const FVector P = X.GetActorLocation();
		return Crowd().AnyNear(FVector2f(P.X, P.Y), TowerRange, [](const FSurfer& S) { return S.Health > 0.f; });
	}

	float HealthAround(const ATowerActor& X, float TowerRange) const
	{
		float Sum = 0.f;
		const FVector P = X.GetActorLocation();
		Crowd().Near(FVector2f(P.X, P.Y), TowerRange, [&Sum](FSurfer& S) { Sum += S.Health; });
		return Sum;
	}
};

static TWeaponAct<FStormGridAct> StormGrid(TEXT("StormGrid"), TEXT("Links"));
static FMergeEffect PluggedIn(TEXT("StormGrid"), TEXT("idle towers shoot out of a tower where the crowd is"));
