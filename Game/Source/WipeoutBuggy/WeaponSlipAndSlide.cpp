#include "BuggyPawn.h"
#include "FxField.h"
#include "WeaponSendBack.h"

/**
 * Slip and slide: sunscreen slick and frost exhaust. Sunscreen on the road, a sneeze on top, and there's a bobsleigh run behind the car. Nobody can stand on it.
 * Round effect, your own bobsleigh run: the ice doesn't melt any more. Whoever steps in races off in a coffin, towards the end that is farther from the tank.
 */
class FSlipAndSlideAct : public FSendBackAct
{
	/** One piece of the run. No counts up and never repeats. bFirst: the car had jumped, so nothing slides here from the piece before. Melts is below 0 while it lies there. */
	struct FTile { FShot W; FVector At = FVector::ZeroVector, Dir = FVector::ForwardVector; FQuat Turn; int32 No = 0; float Long = 0; double Born = 0, Melts = -1; bool bFirst = false; FPropMemo Memo; };
	enum class ERide : uint8 { Climb, Race, Jump, Crash, Gone };
	/** A coffin. Place is where on the run it is, counted in tiles. An empty one overtakes the car for the show, and jumps at the end. */
	struct FBob { int32 Riders[3] = {}; int32 Way = 1; float Place = 0, Goal = 0, T = 0, Side = 0, Yaw = 0, Speed = 0; ERide Step = ERide::Climb; bool bEmpty = false; FVector At = FVector::ZeroVector, Dir = FVector::ForwardVector; FPropMemo Memo; };
	/** All coffins are full, so this one goes on their feet. */
	struct FSkater { int32 Id = 0, Way = 1; float Place = 0, Goal = 0, Side = 0; };
	/** Whoever stands on the ice, found before anybody is hit. */
	struct FFound { int32 Id = 0, Tile = 0; float Away = 0; };

	TArray<FTile> Tiles;
	TArray<FBob> Bobs;
	TArray<FSkater> Skaters;
	TArray<FWayBack> Slipping;
	TArray<FFound> Found;
	TMap<int32, int32> FoundAt;
	/** Until when somebody can't be caught by the run again, and by a normal hit of the ice. */
	TMap<int32, double> Rested, Struck;
	FVector LastAt = FVector::ZeroVector;
	int32 Laid = 0;
	double Pumped = -100, NextLook = 0, NextShow = 0;
	bool bGap = true, bSneeze = false;

	/** A model tile is 2 m long and 10.04 m wide. Twice as long, 180 m of run are 45 pieces. */
	static constexpr float Every = 400.f, MadeLong = 200.f, MadeWide = 502.f, Overlap = 1.08f;
	static constexpr int32 MostTiles = 46, MostBobs = 4, MostEmpty = 2, Stretch = 10, GuestIn = 4;
	static constexpr float CoffinSize = 1.25f, RaceSpeed = 2500.f, Beside = 330.f;
	/** From the art: the coffin has flopped down after 14 frames, and its riders lie on the ground after 27. */
	static constexpr float Climbs = 14 / 30.f, ThrownOut = 27 / 30.f, NoseIn = 8 / 30.f, SneezeAt = 16 / 30.f, LongestRide = 6.f;
	/** Damage in the table is per second. */
	static constexpr double Portion = 0.5, LookEvery = 0.1;
	static constexpr float SlipSpeed = 12.f;

public:
	virtual TArray<FName> Pieces() const override { return { "IceRun", "IceRun_Guest", "IceRun_End", "CoffinBob" }; }
	virtual FPartClips Part() const override { return { TEXT("Judges_Score"), TEXT("Judges_Sneeze"), 1.f }; }
	virtual void Clear() override
	{
		FMergeAct::Clear();
		Tiles.Reset(); Bobs.Reset(); Skaters.Reset(); Slipping.Reset(); Found.Reset(); FoundAt.Reset(); Rested.Reset(); Struck.Reset();
		LastAt = FVector::ZeroVector; Laid = 0; Pumped = -100; NextLook = NextShow = 0; bGap = true; bSneeze = false;
	}

	/** Move() lays the run, so that it has no holes. This only tells the snowman when to sneeze: once for every new stretch. */
	virtual bool Fire(const FShot& W) override
	{
		if (!bSneeze) return false;
		bSneeze = false;
		Say(Dice().FRand() < 0.3f ? "slide_judge_sneeze" : "slide_freeze", CarAt());
		After(SneezeAt, [this]
		{
			if (Level() == 0 || !Car()) return;
			const FVector P = PartPoint("Sneeze_Spot", FVector(-24, 22, 69));
			for (int32 i = 0; i < 5; ++i) Fx().Puff(P, FMath::FRandRange(25.f, 55.f), Froth, 0.5f, 0.8f, 0.1f, Ahead() * -500. + Skyward(FMath::FRandRange(-60.f, 160.f)));
		});
		return true;
	}

	virtual void Move(float Dt) override
	{
		if (AskedFor()) LayAtOnce();
		Lay();
		Melt();
		for (int32 i = Slipping.Num() - 1; i >= 0; --i) if (!GoBack(Slipping[i], Dt)) Slipping.RemoveAtSwap(i);
		if (!RideOn(Dt) || !SkateOn(Dt)) return;
		if (Now() >= NextLook) { NextLook = Now() + LookEvery; LookAtRun(); }
	}

	virtual void Draw() override
	{
		DrawRun();
		for (FBob& B : Bobs)
		{
			const FName Clip = ClipOf(B);
			Put("CoffinBob", PlaceOf(B), Clip, B.T, &B.Memo);
		}
	}

private:
	// ---- the ice

	void Add(const FVector& At, const FVector& Dir, float Long, bool bFirst)
	{
		FTile P;
		P.W = Shot(); P.At = At; P.Dir = Dir; P.Turn = OnSlope(At, YawAlong(Dir)); P.Long = Long; P.Born = Now(); P.No = ++Laid; P.bFirst = bFirst;
		Tiles.Add(MoveTemp(P));
	}

	void Lay()
	{
		const ABuggyPawn* Buggy = Car();
		if (!Buggy || Level() == 0 || Round().IsOver()) { LastAt = FVector::ZeroVector; bGap = true; return; }
		const FVector C = CarAt(), Here(C.X, C.Y, Floor(CarFlat(), C.Z));
		const float Gone = FVector::Dist2D(Here, LastAt);
		if (Gone > 4.f * Every || Buggy->GetState().GroundedWheels == 0) { LastAt = Here; bGap = true; return; }
		if (Gone < Every) return;
		const FVector Dir = (Here - LastAt).GetSafeNormal2D();
		const int32 N = FMath::Clamp(FMath::RoundToInt(Gone / Every), 1, 4);
		for (int32 i = 0; i < N; ++i)
		{
			FVector P = FMath::Lerp(LastAt, Here, (i + 0.5f) / N) - Dir * 260.; // from under the rear wheels
			P.Z = Floor(FVector2f(P.X, P.Y), P.Z);
			if (bGap || Laid % Stretch == 0) bSneeze = true;
			Add(P, Dir, Gone / N, bGap);
			bGap = false;
		}
		LastAt = Here; Pumped = Now();
	}

	/** For the F1 button: a straight run behind the car, and everybody may be caught again. */
	void LayAtOnce()
	{
		Rested.Reset();
		if (!Car()) return;
		const FVector Dir = Ahead();
		const int32 N = FMath::Clamp(FMath::FloorToInt(Far(TEXT("SlideMetres")) / Every), 2, MostTiles - 2);
		for (int32 i = N; i > 0; --i)
		{
			const FVector P = CarAt() - Dir * (Every * i);
			Add(OnFloor(FVector2f(P.X, P.Y), CarAt().Z), Dir, Every, i == N);
		}
		bGap = true; bSneeze = true;
	}

	/** Without the round effect a tile melts after its seconds. With it, only what lies farther back than the run is long. */
	void Melt()
	{
		const double T = Now();
		const bool bStays = EffectOn();
		const float Most = Far(TEXT("RunMetres"));
		float Behind = 0;
		for (int32 i = Tiles.Num() - 1; i >= 0; --i)
		{
			FTile& P = Tiles[i];
			Behind += P.Long;
			if (P.Melts >= 0.0 || (bStays ? Behind <= Most : T < P.Born + P.W.Seconds)) continue;
			P.Melts = T;
			if (P.No % Stretch == 0) Say("slide_melt", P.At);
		}
		const double Lasts = ClipSeconds("IceRun", "IceRun_Melt");
		Tiles.RemoveAll([&](const FTile& P) { return P.Melts >= 0.0 && T >= P.Melts + Lasts; });
	}

	void DrawRun()
	{
		const double T = Now();
		const FVector C = CarAt();
		const auto Looks = [&](const FTile& P, FName Freezes, FName Thaws, FName& Clip, float& Time)
		{
			Clip = P.Melts >= 0.0 ? Thaws : Freezes;
			Time = float(T - (P.Melts >= 0.0 ? P.Melts : P.Born));
		};
		TArray<TPair<float, int32>> Order;
		for (int32 i = 0; i < Tiles.Num(); ++i) Order.Add({ float(FVector::DistSquared(Tiles[i].At, C)), i });
		if (Order.Num() > MostTiles) Order.Sort([](const auto& A, const auto& B) { return A.Key < B.Key; });
		for (int32 n = 0; n < FMath::Min(Order.Num(), MostTiles); ++n)
		{
			FTile& P = Tiles[Order[n].Value];
			FName Clip; float Time;
			Looks(P, "IceRun_Freeze", "IceRun_Melt", Clip, Time);
			Put(P.No % GuestIn == 0 ? "IceRun_Guest" : "IceRun", FTransform(P.Turn, P.At + Skyward(3), FVector(P.W.Radius / MadeWide, P.Long / MadeLong * Overlap, 1.f)), Clip, Time, &P.Memo);
		}
		// Rounded ends in front and behind. The one in front is always on the newest piece.
		int32 Last = INDEX_NONE, Oldest = INDEX_NONE;
		for (int32 i = 0; i < Tiles.Num(); ++i) if (Tiles[i].Melts < 0.0) { if (Oldest == INDEX_NONE) Oldest = i; Last = i; }
		if (Last == INDEX_NONE) return;
		for (int32 s = 0; s < 2; ++s)
		{
			const FTile& P = Tiles[s ? Last : Oldest];
			const FVector Out = P.Dir * (s ? 1. : -1.);
			const FVector At = P.At + Out * (P.Long * 0.5f);
			Put("IceRun_End", FTransform(OnSlope(At, YawAlong(Out)), At + Skyward(3), FVector(P.W.Radius / MadeWide, 1.f, 1.f)), "IceRun_End_Freeze", float(T - P.Born));
		}
	}

	// ---- who stands on it

	/** The piece with this number, or null once it's gone. */
	const FTile* Numbered(int32 No) const
	{
		const int32 i = Tiles.IsEmpty() ? INDEX_NONE : No - Tiles[0].No;
		return Tiles.IsValidIndex(i) ? &Tiles[i] : nullptr;
	}

	void LookAtRun()
	{
		if (Tiles.IsEmpty() || Level() == 0) return;
		const double T = Now();
		const bool bRun = EffectOn();
		const float Catches = Far(TEXT("CatchMetres"));
		Found.Reset();
		FoundAt.Reset();
		float MaxReach = 0.f;
		for (const FTile& P : Tiles) if (P.Melts < 0.0) MaxReach = FMath::Max(MaxReach, FMath::Max(P.W.Radius, bRun ? Catches : 0.f));
		if (MaxReach > 0.f)
		{
			for (const FTile& P : Tiles)
			{
				if (P.Melts >= 0.0) continue;
				Crowd().Near(FVector2f(P.At.X, P.At.Y), MaxReach + 1.f, [&](FSurfer& S)
				{
					if (S.Mood == ESurferMood::Held || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Ride) return;
					const float High = Crowd().InAir(S) ? 900.f : 300.f;
					if (FMath::Abs(P.At.Z - S.Pos.Z) > High) return;
					const float D = FVector::Dist2D(P.At, S.Pos);
					if (D > MaxReach) return;
					if (const int32* Slot = FoundAt.Find(S.Id))
					{
						if (D < Found[*Slot].Away) { Found[*Slot].Away = D; Found[*Slot].Tile = P.No; }
					}
					else
					{
						FoundAt.Add(S.Id, Found.Num());
						Found.Add({ S.Id, P.No, D });
					}
				});
			}
			int32 Write = 0;
			for (const FFound& F : Found)
				if (const FTile* P = F.Tile ? Numbered(F.Tile) : nullptr; P && F.Away <= FMath::Max(P->W.Radius, bRun ? Catches : 0.f)) Found[Write++] = F;
			Found.SetNum(Write, EAllowShrinking::No);
		}
		// First whoever goes for a ride. The hits below make them immune to being caught for a while.
		if (bRun) for (FFound& F : Found) if (F.Away <= Catches && StepsIn(F)) F.Id = 0;
		const int32 Serial = Round().Serial;
		for (const FFound& F : Found)
		{
			FSurfer* S = F.Id ? Who(F.Id) : nullptr;
			const FTile* P = Numbered(F.Tile);
			// The ice that stays only takes them for a ride. What hurts is as fresh as the weapon says.
			if (!S || !P || F.Away > P->W.Radius || T > P->Born + P->W.Seconds) continue;
			double& Next = Struck.FindOrAdd(F.Id);
			if (T < Next) continue;
			Next = T + Portion;
			const FShot W = P->W;
			const FVector Off = Toward(S->Yaw + (Dice().FRand() < 0.5f ? 90.f : -90.f));
			const bool bSlips = Crowd().CanStop(*S) && !S->Info->bBoss;
			FBlow Blow; Blow.End = ESurferClip::Dropped; Blow.Kick = Off * 300. + Skyward(Dice().FRandRange(500.f, 800.f));
			Strike(*S, W.Damage * float(Portion), W, Blow);
			if (Round().Serial != Serial || Round().IsOver()) return;
			if (FSurfer* V = bSlips ? Who(F.Id) : nullptr; V && T < V->StopUntil) { V->StopClip = Spinning(); Say("slide_spin", V->Pos); }
		}
		if (Struck.Num() > 300) for (auto It = Struck.CreateIterator(); It; ++It) if (It.Value() <= T) It.RemoveCurrent();
		if (Rested.Num() > 600) for (auto It = Rested.CreateIterator(); It; ++It) if (It.Value() < T) It.RemoveCurrent();
		Overtake();
	}

	static ESurferClip Spinning() { constexpr ESurferClip C = WeaponClips::CamelSpin<ESurferClip>(); return C == ESurferClip::Num ? ESurferClip::Loud : C; }
	static ESurferClip Riding() { constexpr ESurferClip C = WeaponClips::BobRide<ESurferClip>(); return C == ESurferClip::Num ? ESurferClip::StadiumWave : C; }

	// ---- the round effect: your own bobsleigh run

	/** Which way is farther from the tank, and how far they get. False if both ends are closer to it than they are now. */
	bool WayOut(int32 From, const FVector& Here, int32& Way, float& Goal) const
	{
		const FVector Tank = TankAt();
		const float Most = Far(TEXT("SlideMetres"));
		float Best = FVector::Dist2D(Here, Tank);
		bool bAny = false;
		for (const int32 Dir : { 1, -1 })
		{
			float Gone = 0;
			int32 No = From;
			while (Gone < Most)
			{
				const FTile* P = Numbered(No); const FTile* Next = Numbered(No + Dir);
				if (!P || !Next || Next->Melts >= 0.0 || (Dir > 0 ? Next : P)->bFirst) break;
				Gone += FVector::Dist2D(P->At, Next->At); No += Dir;
			}
			const FTile* End = Numbered(No);
			if (No == From || !End) continue;
			if (const float D = FVector::Dist2D(End->At, Tank); D > Best) { Best = D; Way = Dir; Goal = No; bAny = true; }
		}
		return bAny;
	}

	/** True if the run took them. */
	bool StepsIn(const FFound& F)
	{
		FSurfer* S = Who(F.Id);
		const FTile* P = Numbered(F.Tile);
		if (!S || !P) return false;
		const double T = Now();
		if (const double* Until = Rested.Find(F.Id); Until && T < *Until) return false;
		if (S->Info->bBoss)
		{
			if (!CanSendBack(*S)) return false;
			Rested.Add(F.Id, T + Effect(TEXT("BossRest")));
			TurnAround(*S);
			FWayBack B; B.Id = F.Id; B.Left = Effect(TEXT("BossMetres")); B.Speed = SlipSpeed;
			Slipping.Add(B);
			Say("slide_spin", S->Pos);
			Fx().Foam(S->Pos + Skyward(20), 1.4f);
			Crowd().Hurt(*S, S->MaxHealth * Effect(TEXT("BossShare")), { INDEX_NONE, Weapon });
			return false;
		}
		if (Crowd().InAir(*S)) return false;
		int32 Way = 1; float Goal = 0;
		if (!WayOut(F.Tile, S->Pos, Way, Goal) || !Catch(*S, LongestRide, Riding())) return false;
		Rested.Add(F.Id, T + LongestRide + Effect(TEXT("RestSeconds")));
		// Up to three share a coffin, if it has only just come out of the snow.
		for (FBob& B : Bobs)
		{
			if (B.bEmpty || B.Way != Way || B.Step != ERide::Climb || FMath::Abs(B.Place - F.Tile) > 2.f) continue;
			for (int32& Seat : B.Riders) if (!Seat) { Seat = F.Id; return true; }
		}
		Say("bobrun_catches", S->Pos);
		if (Bobs.Num() < MostBobs)
		{
			FBob B;
			B.Riders[0] = F.Id; B.Way = Way; B.Place = F.Tile; B.Goal = Goal; B.Speed = RaceSpeed;
			B.Side = FMath::Clamp(float(FVector::DotProduct(S->Pos - P->At, Aside(P->Dir))), -Beside, Beside);
			B.At = P->At; B.Dir = P->Dir * Way; B.Yaw = YawAlong(B.Dir);
			Say("slide_bob_start", B.At);
			Bobs.Add(MoveTemp(B));
			return true;
		}
		S->HoldClip = Spinning();
		FSkater K; K.Id = F.Id; K.Way = Way; K.Place = F.Tile; K.Goal = Goal; K.Side = float(FVector::DotProduct(S->Pos - P->At, Aside(P->Dir)));
		Skaters.Add(K);
		return true;
	}

	static FVector Aside(const FVector& Dir) { return FVector(-Dir.Y, Dir.X, 0); }

	/** Goes on along the run. False at the end of the way, or where the ice has melted. */
	bool Glide(float& Place, int32 Way, float Goal, float Metres, FVector& At, FVector& Dir) const
	{
		const int32 No = Way > 0 ? FMath::FloorToInt(Place) : FMath::CeilToInt(Place);
		const FTile* P = Numbered(No); const FTile* Next = Numbered(No + Way);
		if (!P || !Next || (Goal - Place) * Way <= 0.f) return false;
		Place += Way * Metres / FMath::Max(float(FVector::Dist2D(P->At, Next->At)), 50.f);
		const float U = FMath::Clamp(FMath::Abs(Place - No), 0.f, 1.f);
		At = FMath::Lerp(P->At, Next->At, double(U)); Dir = FMath::Lerp(P->Dir, Next->Dir, double(U)).GetSafeNormal() * Way;
		return true;
	}

	static FName ClipOf(const FBob& B) { return B.Step == ERide::Climb ? "Bob_Appear" : B.Step == ERide::Race ? "Bob_Ride" : B.Step == ERide::Jump ? "Bob_Jump" : "Bob_Crash"; }
	FTransform PlaceOf(const FBob& B) const { return FTransform(B.Step == ERide::Jump ? FPropArt::Facing(B.Yaw) : OnSlope(B.At, B.Yaw), B.At + Skyward(5), FVector(CoffinSize)); }

	/** False if a hit ended the round. */
	bool RideOn(float Dt)
	{
		for (int32 k = 0; k < Bobs.Num(); ++k)
		{
			FBob& B = Bobs[k];
			B.T += Dt;
			if (B.Step == ERide::Climb && B.T >= Climbs) { B.Step = ERide::Race; B.T = 0.f; }
			else if (B.Step == ERide::Race)
			{
				FVector At = B.At, Dir = B.Dir;
				// Whoever overtakes the car has to be faster than it.
				if (B.bEmpty) { B.Speed = FMath::Max(RaceSpeed, (Car() ? float(Car()->GetState().Velocity.Size2D()) : 0.f) + 900.f); B.Goal = Tiles.IsEmpty() ? 0 : Tiles.Last().No; }
				if (Glide(B.Place, B.Way, B.Goal, B.Speed * Dt, At, Dir))
				{
					B.Dir = Dir;
					B.At = At + Aside(Dir) * (B.Side * B.Way);
				}
				else { B.Step = B.bEmpty ? ERide::Jump : ERide::Crash; B.T = 0.f; Say(B.bEmpty ? "slide_bob_jump" : "slide_bob_crash", B.At); }
			}
			else if (B.Step == ERide::Jump)
			{
				B.At += B.Dir * (B.Speed * Dt);
				B.At = OnFloor(FVector2f(B.At.X, B.At.Y), B.At.Z);
				if (B.T >= ClipSeconds("CoffinBob", "Bob_Jump")) { B.Step = ERide::Crash; B.T = 0.f; Say("slide_bob_crash", B.At); }
			}
			else if (B.Step == ERide::Crash)
			{
				if (B.T < NoseIn) B.At += B.Dir * (B.Speed * 0.4f * Dt);
				else if (B.T - Dt < NoseIn) { Fx().Foam(B.At + B.Dir * 200. + Skyward(30), 1.8f); if (Dice().FRand() < 0.4f) Say("slide_score", CarAt()); }
				if (B.T >= ClipSeconds("CoffinBob", "Bob_Crash")) B.Step = ERide::Gone;
			}
			if (B.Step == ERide::Race || B.Step == ERide::Climb) Hum("slide_bob_loop", B.At); // in Draw() nobody would hear it
			B.Yaw += FMath::FindDeltaAngleDegrees(B.Yaw, YawAlong(B.Dir)) * FMath::Min(Dt * 10.f, 1.f);
			if (!B.bEmpty && !Seated(k, Dt)) return false;
		}
		Bobs.RemoveAll([](const FBob& B) { return B.Step == ERide::Gone; });
		return true;
	}

	/** Puts the riders of a coffin onto their seats, also while the seats throw them out. False if a hit ended the round. */
	bool Seated(int32 k, float Dt)
	{
		static const FName Seats[] = { "seat_1", "seat_2", "seat_3" };
		FBob& B = Bobs[k];
		const bool bLand = B.Step == ERide::Crash && B.T >= ThrownOut;
		const FTransform At = PlaceOf(B);
		TArray<int32> Down;
		for (int32 i = 0; i < 3; ++i)
		{
			FSurfer* S = B.Riders[i] ? Who(B.Riders[i]) : nullptr;
			if (!S || S->Mood != ESurferMood::Held) { B.Riders[i] = 0; continue; }
			const FVector Seat = At.TransformPosition(Spot("CoffinBob", Seats[i], ClipOf(B), B.T).GetLocation());
			S->Pos = B.Step == ERide::Climb ? FMath::VInterpTo(S->Pos, Seat, Dt, 12.f) : Seat;
			S->Yaw = B.Yaw;
			if (B.Step == ERide::Crash && B.T > NoseIn) { S->HoldClip = ESurferClip::Dropped; S->Yaw += B.T * 500.f; }
			if (bLand) { Down.Add(S->Id); B.Riders[i] = 0; }
		}
		const FVector Dir = B.Dir;
		for (const int32 Id : Down) if (!Arrives(Id, Dir * 250. + Skyward(180))) return false;
		return true;
	}

	bool SkateOn(float Dt)
	{
		for (int32 k = 0; k < Skaters.Num(); ++k)
		{
			FSkater& K = Skaters[k];
			FSurfer* S = Who(K.Id);
			if (!S || S->Mood != ESurferMood::Held) { Skaters.RemoveAtSwap(k--); continue; }
			FVector At = S->Pos, Dir = FVector::ForwardVector;
			if (Glide(K.Place, K.Way, K.Goal, RaceSpeed * 0.8f * Dt, At, Dir))
			{
				S->Pos = FMath::VInterpTo(S->Pos, At + Aside(Dir) * (K.Side * K.Way) + Skyward(5), Dt, 14.f);
				S->Yaw = YawAlong(Dir); // the clip does the spinning
				continue;
			}
			const int32 Id = K.Id;
			const FVector Out = Toward(S->Yaw) * 700. + Skyward(300);
			Skaters.RemoveAtSwap(k--);
			if (!Arrives(Id, Out)) return false;
		}
		return true;
	}

	/** At the end of the ride they are dizzy, and they have to walk all the way again from here. False if it ended the round. */
	bool Arrives(int32 Id, const FVector& Speed)
	{
		FSurfer* S = Who(Id);
		if (!S) return true;
		const int32 Serial = Round().Serial;
		S->Pos.Z = Floor(S->Flat(), S->Pos.Z) + 10.f;
		Release(*S, Speed);
		// They look for their road near the place they left it, and that is far away now.
		if (Round().Map().Roads.IsValidIndex(S->Road)) { S->Along = Round().Map().Roads[S->Road].Closest(S->Flat()); Crowd().MarkRoadDirty(); }
		S->AngryUntil = 0;
		Daze(*S, Effect(TEXT("DizzySeconds")));
		Rested.Add(Id, Now() + Effect(TEXT("RestSeconds")));
		Fx().Foam(S->Pos + Skyward(20), 0.7f);
		Crowd().Hurt(*S, S->MaxHealth * Effect(TEXT("Share")), { INDEX_NONE, Weapon });
		return Round().Serial == Serial && !Round().IsOver();
	}

	/** The run lies behind the car, where nobody looks. So now and then an empty coffin comes from there, overtakes the car, and jumps. */
	void Overtake()
	{
		const double T = Now();
		if (T < NextShow || Tiles.Num() < 2 * Stretch || !Car() || Now() - Pumped > 0.5 || Bobs.Num() >= MostEmpty) return;
		NextShow = T + Dice().FRandRange(3.f, 6.f);
		const FTile& P = Tiles[Tiles.Num() - 2 * Stretch];
		if (P.Melts >= 0.0) return;
		for (int32 i = Tiles.Num() - 2 * Stretch + 1; i < Tiles.Num(); ++i) if (Tiles[i].bFirst || Tiles[i].Melts >= 0.0) return;
		FBob B;
		B.bEmpty = true; B.Place = P.No; B.Goal = Tiles.Last().No; B.Speed = RaceSpeed; B.Side = Dice().FRand() < 0.5f ? Beside : -Beside;
		B.Dir = P.Dir; B.Yaw = YawAlong(P.Dir); B.At = P.At + Aside(P.Dir) * B.Side;
		Say("slide_bob_start", B.At);
		Bobs.Add(MoveTemp(B));
	}
};

static TWeaponAct<FSlipAndSlideAct> SlipAndSlide(TEXT("SlipAndSlide"), TEXT("Slides"));
static FMergeEffect BobRun(TEXT("SlipAndSlide"), TEXT("the ice stays, and whoever steps in races off in a coffin"));
