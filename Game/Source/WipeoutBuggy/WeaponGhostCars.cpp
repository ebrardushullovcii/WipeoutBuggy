#include "FxField.h"
#include "InstancePool.h"
#include "NewCars.h"
#include "PhonePace.h"
#include "TunePanel.h"
#include "WeaponCalm.h"
#include "WeaponCarPart.h"
#include "WeaponStage.h"

/**
 * Ghost cars. Replay the drive, weapon poses and impacts on the same delayed clock.
 * A car with no other weapon (the starting Dragster) still has its own boo.
 * The sheet is too short, so the car's wheels stick out below. They turn and steer as they did then.
 *
 * Mini evolution, Spare Sheets: whoever gets scared gets a sheet too. He can't see a thing, runs to the next group in his flip-flops and shouts boo for you.
 * Whoever he scares gets no sheet, so it ends. The sheet saves him from the hit, but only until it blows away.
 */
class FGhostAct : public FCarPartAct
{
	/** Where the car was, and what its wheels did. */
	struct FMoment { double When = 0; FTransform Body; float Up[4] = {}, Steer = 0; double Roll[4] = {}; bool bCut = false; };
	/** Seen goes to 0 while it stands inside the car or inside another ghost. It still scares people then. */
	struct FGhost
	{
		FMoment Here;
		double Born = 0, Left = -1, Boo = -100, Played = -1;
		int32 Budget = 0;
		float Behind = 0, Seen = 0, Puff = 0, Look = 1;
		bool bHere = false, bScared = true, bMirror = false;
		FShot W;
		FPropMemo Memo;
		FTransform Rim[4];
		uint64 RimSeen = 0;
	};
	/** A surfer under a sheet. T runs through the clip of what he does. */
	enum class EDo : uint8 { Caught, Runs, Shouts };
	struct FSpare
	{
		int32 Id = 0, Cloth = 0, Goal = 0;
		FShot W;
		EDo Do = EDo::Caught;
		double Born = 0, Think = 0, Rest = 0;
		FVector At = FVector::ZeroVector;
		float Yaw = 0, Size = 1, T = 0;
		bool bShouted = false;
		TArray<int32> Scared;
		FPropMemo Memo;
	};
	TArray<FSpare> Spares;
	FSouls Souls;
	TArray<FMoment> Trail; // oldest first
	TArray<FGhost> Ghosts;
	TMap<FString, FInstancePool> Rims;
	FInstancePool* RimPool[4] = {};
	FName Shape, Sheets[3], Exhaust;
	double Turned[4] = {};
	FPropMemo Folds[2], Pile[8];
	static constexpr int32 MostSeen = 6;
	static constexpr float Step = 0.05f, Strikes = 0.21f; // Ghost_Boo hits on frame 6, and so does Spare_Boo
	static constexpr ESurferClip CatchClip = WeaponClips::SpareCatch<ESurferClip>(), RunClip = WeaponClips::SpareRun<ESurferClip>(), BooClip = WeaponClips::SpareBoo<ESurferClip>();

public:
	/** The numbers of the mini evolution. A row in data/weapon_evolution_stats.csv wins, and the F1 page wins over that. */
	static inline FTrickNumber SheetSeconds = FTrickNumber(TEXT("SheetSeconds"), 5.6f); // so long he runs around
	static inline FTrickNumber SheetSpeed = FTrickNumber(TEXT("SheetSpeed"), 4.5f); // m/s
	static inline FTrickNumber SheetSight = FTrickNumber(TEXT("SheetSight"), 20.f); // m, how far he goes for somebody to scare
	static inline FTrickNumber SheetRadius = FTrickNumber(TEXT("SheetRadius"), 0.6f); // his boo, as a share of the ghost car's Radius
	static inline FTrickNumber SheetDamage = FTrickNumber(TEXT("SheetDamage"), 0.7f); // and of its Damage
	static inline FTrickNumber SheetsPerBoo = FTrickNumber(TEXT("SheetsPerBoo"), 2.f); // how many get one when a ghost car shouts
	static inline FTrickNumber SheetsAtOnce = FTrickNumber(TEXT("SheetsAtOnce"), 6.f); // as many as can go from the pile
	/** From the F1 menu: the nearest surfer gets a sheet, whether a ghost is there or not. */
	static inline bool bSheetNow = false;
	/** From the F1 menu: whose sheet the ghosts wear, whatever car you drive. None is the car's own. The wheels under it stay the car's. */
	static inline FName WearAs;
	static inline bool bDressAgain = false;

	virtual TArray<FName> Pieces() const override
	{
		return { "Ghost_Buggy", "Ghost_Motorcycle", "Ghost_Monster", "Ghost_Puff", "Boo_Word", "Boo_Ring", "Fold_2", "Fold_3",
			"Spare_White", "Spare_Roses", "Spare_Picnic", "FlipFlops", "Stack_Rest", "Stack_4", "Stack_5", "Stack_6", "Stack_7", "Stack_8", "Stack_9", "Stack_Sign" };
	}
	// He irons his own hem, and throws an arm up when one of the others scares somebody.
	virtual FPartClips Part() const override { return { TEXT("Ironing_Loop"), TEXT("Ironing_Boo"), 1.5f }; }
	virtual void Clear() override
	{
		Trail.Reset(); Ghosts.Reset(); Spares.Reset(); Souls.List.Reset();
		Prewarm();
	}
	virtual void Prewarm() override
	{
		if (Arms && Car() && (Car()->Model().Name != Shape || bDressAgain)) EnsureDressed(Car()->Model());
	}
	/** The same boo. What is new happens to those who hear it, see Scare(). */
	virtual bool FireEvolved(const FShot& W) override { return Fire(W); }

	virtual bool Fire(const FShot& W) override
	{
		if (IsOn() && !W.bEvolved) return FireEvolved(FTricks::Stronger(W));
		bool bAny = false;
		for (int32 i = 0; i < Ghosts.Num(); ++i)
		{
			if (!Ghosts[i].bHere || Ghosts[i].Left >= 0.0) continue;
			// One non-stacking charge per original reload, shared by every recorded weapon.
			const int32 Nearby = Close(Ghosts[i].Here.Body.GetLocation(), W).Num();
			Ghosts[i].Budget = 0;
			if (Arms->Replay.On())
			{
				Ghosts[i].W = W;
				Ghosts[i].bScared = true;
				// A distant hit gets one light shot instead of a nearby group, never both.
				Ghosts[i].Budget = FMath::Max(1, Nearby);
				bAny = true;
				continue;
			}
			if (!Always() && !Nearby) continue;
			bAny = true;
			if (!Ghosts[i].bScared) { Scare(i); if (!Ghosts.IsValidIndex(i)) return true; } // so quick that the last boo is still on its way
			Ghosts[i].W = W; Ghosts[i].Boo = Now(); Ghosts[i].bScared = false;
		}
		return bAny;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		if (!Car()) return;
		MoveSpares(Dt);
		Souls.Move(Dt);
		const FCarModel& C = Car()->Model();
		if (C.Name != Shape || bDressAgain) Dress(C);
		const FShot W = Shot();
		const int32 Want = Level() > 0 ? W.Count : 0;
		const double T = Now();
		Remember(Dt, W.Seconds * Want + 1.f);
		if (Ghosts.Num() < Want) Ghosts.SetNum(Want);

		FVector Closest = FVector::ZeroVector; bool bClosest = false;
		const float Room = C.Box.X * (1.f + W.L->Size * FCalmView::Small("GhostCars", Level(), IsEvolved())) * Car()->GetSize(); // not W.Look, or a ghost that only looks bigger would show up later and hit less
		for (int32 i = 0; i < Ghosts.Num(); ++i)
		{
			FGhost& G = Ghosts[i];
			if (i >= Want)
			{
				if (G.bHere && G.Left < 0.0) { G.Left = T; G.bScared = true; G.Budget = 0; }
				if (G.bHere && T - G.Left > ClipSeconds(Sheets[0], "Ghost_Vanish")) { G = FGhost(); }
				continue;
			}
			// A longer delay lets it fall back slowly, instead of jumping.
			G.Behind = G.bHere ? FMath::FInterpConstantTo(G.Behind, W.Seconds * (i + 1), Dt, 0.4f) : W.Seconds * (i + 1);
			FMoment M;
			if (!Recall(T - G.Behind, M)) continue;
			const bool bFresh = !G.bHere || G.Left >= 0.0 || FVector::Dist(M.Body.GetLocation(), G.Here.Body.GetLocation()) > 800.0;
			const FVector Way = bFresh || Dt <= 0.f ? FVector::ZeroVector : (M.Body.GetLocation() - G.Here.Body.GetLocation()) / Dt;
			G.Here = M; G.Look = W.Look;
			if (bFresh) { G.bHere = true; G.Left = -1.0; G.Born = T; G.Seen = 0.f; G.Memo = FPropMemo(); G.RimSeen = 0; }

			const FVector P = M.Body.GetLocation();
			if (G.Seen >= 1.f) { FNewCars::Slip(Round(), M.Body, Way, float(Way.Size2D()), true); if (!Ghosts.IsValidIndex(i)) return; }
			bool bFree = i < MostSeen && FVector::Dist(P, CarAt()) > Room;
			for (int32 k = 0; k < i && bFree; ++k) bFree = Ghosts[k].Seen < 0.5f || FVector::Dist(P, Ghosts[k].Here.Body.GetLocation()) > Room;
			if (bFree && G.Seen <= 0.f) { G.Born = T; Say("ghost_start", P); } // the sheet comes down on nothing, and drives off
			G.Seen = FMath::FInterpConstantTo(G.Seen, bFree ? 1.f : 0.f, Dt, 5.f);
			if (G.Seen >= 1.f)
			{
				if (!bClosest || FVector::DistSquared(P, CarAt()) < FVector::DistSquared(Closest, CarAt())) { Closest = P; bClosest = true; }
				Trailing(G, Dt);
			}
			if (Arms->Replay.On())
			{
				const double Then = T - G.Behind;
				const FGhostImpact* Hit = G.Budget ? Arms->Replay.Impacts.Read(Then) : nullptr;
				const bool bDue = G.Budget > 0 && Hit && Hit->When > G.Played && (G.Played >= 0. || Then - Hit->When < Dt);
				G.Played = Then;
				if (bDue) { Repeat(i, *Hit); if (!Ghosts.IsValidIndex(i)) return; }
			}
			else if (!G.bScared && T >= G.Boo + Strikes) { Scare(i); if (!Ghosts.IsValidIndex(i)) return; } // a hit can end the round and clear the list
		}
		if (bClosest) Hum("ghost_loop", Closest);
	}

	virtual void Draw() override
	{
		for (TPair<FString, FInstancePool>& P : Rims) P.Value.Begin();
		if (Car()) for (int32 i = 0; i < Ghosts.Num(); ++i) if (Ghosts[i].bHere && Ghosts[i].Seen > 0.f) DrawGhost(Ghosts[i], Sheets[i % 3], i);
		if (Car() && Arms->Replay.On()) DrawShots();
		// A clean sheet in the basket for every ghost. The first one belongs to the ironing board.
		if (PartShown()) for (int32 i = 1; i < FMath::Min(Shot().Count, 3); ++i) Put(i == 1 ? FName("Fold_2") : FName("Fold_3"), PartNow(), NAME_None, 0.f, &Folds[i - 1]);
		for (TPair<FString, FInstancePool>& P : Rims) P.Value.End();
		for (FSpare& B : Spares) Put(Cloth(B.Cloth), FTransform(FPropArt::Facing(B.Yaw), B.At, FVector(B.Size)), Moves(B.Do), SpareTime(B), &B.Memo);
		if (PartShown() && IsOn()) DrawPile();
		Souls.Draw(Fx(), CarAt(), 1.f + 0.12f * Level(), FLinearColor(0.2f, 0.85f, 1.f), FLinearColor(0.6f, 0.4f, 1.f));
	}

private:
	// ---------------------------------------------------------------- the ghost cars
	/** Another car, another sheet. The good white one, grandma's roses, and the picnic cloth, if they are there. */
	void Dress(const FCarModel& C)
	{
		Trail.Reset(); Ghosts.Reset(); Spares.Reset();
		Arms->Replay.Clear();
		EnsureDressed(C);
	}

	void EnsureDressed(const FCarModel& C)
	{
		Shape = C.Name; bDressAgain = false;
		// For films and tests: -GhostSheet=TowTruck does what the F1 line does.
		if (FString Of; WearAs.IsNone() && FParse::Value(FCommandLine::Get(), TEXT("GhostSheet="), Of)) WearAs = FName(*Of);
		const FString Kind = !WearAs.IsNone() && Arms->Art().Has(FName(*(TEXT("Ghost_") + WearAs.ToString()))) ? *WearAs.ToString() : C.bBike ? TEXT("Motorcycle") : C.Name == "MonsterTruck" ? TEXT("Monster") : Arms->Art().Has(FName(*(TEXT("Ghost_") + C.Name.ToString()))) ? *C.Name.ToString() : TEXT("Buggy");
		const TCHAR* More[3] = { TEXT(""), TEXT("_Roses"), TEXT("_Picnic") };
		for (int32 i = 0; i < 3; ++i)
		{
			Sheets[i] = FName(*(TEXT("Ghost_") + Kind + More[i]));
			if (!Arms->Art().Has(Sheets[i])) Sheets[i] = Sheets[0];
			Arms->Art().Need(Sheets[i]);
		}
		Exhaust = FName(*(TEXT("Puff_Spot_") + Kind));
		// The car's own wheels. They are loaded already, because the car stands on them.
		for (const TCHAR* Wheel : C.WheelMesh)
		{
			const FString Path = Wheel ? FString::Printf(TEXT("%s%s.%s"), C.Folder, Wheel, Wheel) : FString();
			if (Path.IsEmpty() || Rims.Contains(Path)) continue;
			FInstancePool& P = Rims.Add(Path);
			if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet)) P.Mesh = FInstancePool::Make(Arms, M, 0, true, true, 8);
		}
		for (int32 k = 0; k < 4; ++k)
		{
			RimPool[k] = C.WheelMesh[k] ? Rims.Find(FString::Printf(TEXT("%s%s.%s"), C.Folder, C.WheelMesh[k], C.WheelMesh[k])) : nullptr;
		}
	}

	void Remember(float Dt, float Keep)
	{
		const FBuggyState& S = Car()->GetState();
		for (int32 i = 0; i < 4; ++i) Turned[i] += S.Wheels[i].SpinSpeed * Dt;
		const double T = Now();
		if (Trail.Num() && T < Trail.Last().When) Trail.Reset();
		if (Trail.Num() && T - Trail.Last().When < Step) return;
		FMoment M;
		M.When = T; M.Body = BodyNow(); M.Steer = S.SteerAngle;
		WheelsUp(M.Up);
		for (int32 i = 0; i < 4; ++i) M.Roll[i] = Turned[i];
		// Back on the road after a fall, or off a cannon: the ghost jumps there too, it doesn't slide through the island.
		M.bCut = Trail.Num() && FVector::Dist(M.Body.GetLocation(), Trail.Last().Body.GetLocation()) > FMath::Max(1000.0, S.Velocity.Size() * (T - Trail.Last().When) * 3.0);
		Trail.Add(M);
		int32 Old = 0;
		while (Old + 2 < Trail.Num() && Trail[Old + 1].When < T - Keep) ++Old;
		if (Old > 40) Trail.RemoveAt(0, Old);
	}

	/** The car at some moment in the past. False if that was before the first one. */
	bool Recall(double When, FMoment& Out) const
	{
		if (Trail.IsEmpty() || When < Trail[0].When) return false;
		int32 Low = 0, High = Trail.Num() - 1;
		while (Low < High) { const int32 Mid = (Low + High + 1) / 2; if (Trail[Mid].When <= When) Low = Mid; else High = Mid - 1; }
		Out = Trail[Low];
		if (Low + 1 >= Trail.Num() || Trail[Low + 1].bCut) return true;
		const FMoment& B = Trail[Low + 1];
		const float U = float((When - Out.When) / FMath::Max(B.When - Out.When, 0.001));
		const FTransform A = Out.Body;
		Out.Body.Blend(A, B.Body, U);
		Out.Steer = FMath::Lerp(Out.Steer, B.Steer, U);
		for (int32 i = 0; i < 4; ++i) { Out.Up[i] = FMath::Lerp(Out.Up[i], B.Up[i], U); Out.Roll[i] = FMath::Lerp(Out.Roll[i], B.Roll[i], (double)U); }
		return true;
	}

	/** Everybody near enough to hear it. Whoever walks below the bridge doesn't. */
	AArsenal::FNearList Close(const FVector& P, const FShot& W) const
	{
		const FVector2f At(P.X, P.Y);
		const float Ground = Floor(At, P.Z);
		AArsenal::FNearList Out = Near(At, W.Radius, W);
		Out.Arr().RemoveAll([&](const FSurfer* S) { return (!Crowd().InAir(*S) && FMath::Abs(S->Pos.Z - Ground) > 450.f) || Under(S->Id); }); // ghosts aren't afraid of ghosts
		return Out;
	}

	// Recorded geometry is already in world space, including the original aim, spin and arc.
	// Never call Fire on the live weapon: a second homing search would change all three.
	void DrawShots()
	{
		int32 Left = FGhostReplay::Visible;
		for (const FGhost& G : Ghosts)
		{
			if (Left <= 0) return;
			if (!G.bHere || G.Left >= 0. || G.Seen <= .1f) continue;
			const double Then = Now() - G.Behind;
			const FGhostFrame* Next = nullptr;
			const FGhostFrame* Frame = Arms->Replay.Frames.Read(Then, &Next);
			if (!Frame || Then - Frame->When > .12) continue;
			for (int32 k = 0; k < Frame->Count; ++k)
			{
				const FGhostFrame::FImage I = Frame->Pose(k, Then, Next);
				const FVector P = I.At.GetLocation();
				if (FVector::DistSquared(P, FWeaponShow::Eye) < 400. * 400.) continue;
				if (I.Piece == "GhostWave")
					Fx().Wave({ P, float(I.At.Rotator().Yaw), float(I.At.GetScale3D().X) * .7f, I.Time * .35f * G.Seen });
				else Put(I.Piece, I.At, I.Clip, I.Time, nullptr, I.Fade * G.Seen * .55f, .25f);
				if (--Left <= 0) return;
			}
		}
	}

	void Repeat(int32 i, const FGhostImpact& Hit)
	{
		FGhost& G = Ghosts[i];
		// A shot hits where it landed, even if its old target has moved or died.
		FShot W = G.W;
		const FVector P = Hit.At;
		const bool bDistant = FVector::DistSquared2D(P, G.Here.Body.GetLocation()) > FMath::Square(W.Radius);
		if (bDistant)
		{
			W.Damage = FMath::Min(Hit.Damage, W.Damage * FGhostReplay::DistantShare);
			if (W.Damage <= 0.f) return;
			W.bEvolved = false; // spare sheets are a close-range reward
		}
		AArsenal::FNearList Heard = Near(P, FMath::Min(W.Radius, FMath::Max(Hit.Radius, 145.f)), W);
		Heard.Arr().RemoveAll([&](const FSurfer* S) { return Under(S->Id); });
		if (Heard.IsEmpty()) return;
		const int32 Limit = bDistant ? 1 : G.Budget;
		if (Heard.Num() > Limit)
		{
			Heard.Arr().Sort([&P](const FSurfer& A, const FSurfer& B) { return FVector::DistSquared(A.Pos, P) < FVector::DistSquared(B.Pos, P); });
			Heard.Arr().SetNum(Limit, EAllowShrinking::No);
		}
		G.Budget = 0;
		G.Boo = Now();
		Fx().Puff(P + Skyward(90), 55.f, FLinearColor(.25f, .85f, 1.f), .22f);
		Say("ghost_boo", P, .45f);
		HitGroup(i, W, P, Heard.Arr(), bDistant);
	}

	void Scare(int32 i)
	{
		FGhost& G = Ghosts[i];
		G.bScared = true;
		// Copies, because a hit can end the round and clear the list.
		const FShot W = G.W;
		const FVector P = G.Here.Body.GetLocation();
		const float Yaw = YawAlong(G.Here.Body.GetUnitAxis(EAxis::Y));
		if (i < MostSeen)
		{
			// A small ghost, but the ring shows how far the boo goes.
			const FVector At(P.X, P.Y, Floor(FVector2f(P.X, P.Y), P.Z));
			Show("Boo_Ring", "Boo_Pop", FTransform(OnSlope(At, Yaw), At + Skyward(14), FVector(W.Radius / 400.f)), 0.7f, 0.2f);
			const float Size = FMath::Lerp(0.5f, 0.8f, FMath::Min(W.Look, 1.f));
			const FVector Word = P + Skyward(110.f + 230.f * W.Look);
			Show("Boo_Word", "Boo_Pop", FTransform(FPropArt::Facing(YawAlong(Car()->CameraPlace().GetLocation() - Word)), Word, FVector(Size)), 0.7f, 0.15f);
		}
		Say("ghost_boo", P);
		AArsenal::FNearList Heard = Close(P, W);
		HitGroup(i, W, P, Heard.Arr());
	}

	void HitGroup(int32 i, const FShot& W, const FVector& P, TArray<FSurfer*>& Heard, bool bDistant = false)
	{
		if (W.bEvolved)
		{
			Heard.Sort([&P](const FSurfer& A, const FSurfer& B) { return FVector::DistSquared(A.Pos, P) < FVector::DistSquared(B.Pos, P); });
			const int32 PerBoo = FMath::RoundToInt(Tuned(SheetsPerBoo));
			int32 Given = 0;
			Heard.RemoveAll([&](FSurfer* S) { return Given < PerBoo && Cover(*S, W, i % 3) && ++Given; });
		}
		// The ghosts drive behind the camera, so the driver sees what they do from what comes flying to the car.
		for (int32 k = 0; k < FMath::Min(Heard.Num(), 5); ++k) Souls.Add(Heard[k]->Pos + Skyward(110));
		for (FSurfer* S : Heard)
		{
			// They run, trip and fly. Being scared is more of a jump than a hit.
			FBlow Blow; Blow.bAlone = bDistant; Blow.End = Dice().FRand() < 0.5f ? ESurferClip::Dropped : ESurferClip::Blasted;
			Blow.Kick = (S->Pos - P).GetSafeNormal2D() * Dice().FRandRange(350.f, 650.f) + Skyward(Dice().FRandRange(700.f, 1050.f));
			Strike(*S, W.Damage, W, Blow);
		}
	}

	FTransform Small(const FGhost& G) const { return FTransform(FQuat::Identity, FVector::ZeroVector, FVector(G.Look)) * G.Here.Body; }

	/** Baby ghosts out of the exhaust, left and right in turn. */
	void Trailing(FGhost& G, float Dt)
	{
		G.Puff -= Dt;
		if (G.Puff > 0.f) return;
		G.Puff = 0.5f; G.bMirror = !G.bMirror;
		FVector P = Spot(Sheets[0], Exhaust, "Ghost_Drift").GetLocation();
		if (P.IsNearlyZero()) return;
		if (G.bMirror) P.X = -P.X;
		Show("Ghost_Puff", "Puff_Rise", FTransform(FQuat::Identity, P) * Small(G), ClipSeconds("Ghost_Puff", "Puff_Rise"), 0.2f);
	}

	void DrawGhost(FGhost& G, FName Piece, int32 i)
	{
		const double T = Now();
		const float Age = float(T - G.Born), Boo = float(T - G.Boo);
		FName Clip = "Ghost_Drift";
		float Time = FMath::Fmod(Clock() + 0.7f * i, FMath::Max(ClipSeconds(Piece, Clip), 0.1f));
		if (G.Left >= 0.0) { Clip = "Ghost_Vanish"; Time = float(T - G.Left); }
		else if (Age < ClipSeconds(Piece, "Ghost_Appear")) { Clip = "Ghost_Appear"; Time = Age; }
		else if (Boo < ClipSeconds(Piece, "Ghost_Boo")) { Clip = "Ghost_Boo"; Time = Boo; }
		const FTransform At = Small(G);
		Put(Piece, At, Clip, Time, &G.Memo, G.Seen);
		if (G.Left >= 0.0 || G.Seen < 0.6f) return;

		const FCarModel& C = Car()->Model();
		const bool bKnown = G.RimSeen + FPhonePace::FrameGap() >= GFrameCounter;
		for (int32 k = 0; k < 4; ++k)
		{
			FInstancePool* P = RimPool[k];
			if (!P) continue;
			// Ahead is +Y here, so a wheel rolls about -X.
			const FQuat Steer(FVector::UpVector, k < 2 ? FMath::DegreesToRadians(G.Here.Steer) : 0.f), Roll(FVector::BackwardVector, FMath::Fmod(G.Here.Roll[k], 2.0 * PI));
			const FTransform Rim = FTransform(Steer * Roll, WheelAt(C, k, G.Here.Up[k])) * At;
			P->Add(Rim, bKnown ? G.Rim[k] : Rim);
			G.Rim[k] = Rim;
		}
		G.RimSeen = GFrameCounter;
	}

	// ---------------------------------------------------------------- the spare sheets
	static FName Cloth(int32 i) { static const FName All[3] = { "Spare_White", "Spare_Roses", "Spare_Picnic" }; return All[i % 3]; }
	static FName Moves(EDo Do) { return Do == EDo::Caught ? FName("Spare_Catch") : Do == EDo::Runs ? FName("Spare_Run") : FName("Spare_Boo"); }
	bool Under(int32 Id) const { return Spares.ContainsByPredicate([Id](const FSpare& B) { return B.Id == Id; }); }
	/** Where the clip is. Only the run goes round. */
	float SpareTime(const FSpare& B) const { return B.Do == EDo::Runs ? FMath::Fmod(B.T, FMath::Max(ClipSeconds("Spare_White", "Spare_Run"), 0.1f)) : B.T; }

	/** A sheet drops on him. It fits the normal surfers, whatever they look like. */
	bool Cover(FSurfer& S, const FShot& W, int32 Pattern)
	{
		if (Spares.Num() >= FMath::RoundToInt(Tuned(SheetsAtOnce)) || S.bDead || S.Kind != 0 || S.Info->bBoss || S.Info->bFlies || S.Pos.Z - Floor(S.Flat(), S.Pos.Z) > 80.f || !Arms->Art().Has("Spare_White")) return false;
		if (!Grab(S, LongestHold, CatchClip != ESurferClip::Num ? CatchClip : ESurferClip::Hit)) return false;
		FSpare B;
		B.Id = S.Id; B.Cloth = Pattern; B.W = W; B.Born = B.Rest = Now(); B.At = S.Pos; B.Yaw = S.Yaw; B.Size = S.Size;
		Spares.Add(MoveTemp(B));
		Say("spare_catch", S.Pos);
		return true;
	}

	void MoveSpares(float Dt)
	{
		if (bSheetNow)
		{
			bSheetNow = false;
			const FShot W = FTricks::Stronger(Shot());
			FSurfer* First = nullptr; float Best = MAX_flt;
			if (Level() > 0) for (FSurfer* S : Near(CarFlat(), 6000.f, W)) if (const float D = FVector::Dist(S->Pos, CarAt()); D < Best && S->Kind == 0 && !Under(S->Id)) { Best = D; First = S; }
			if (First) Cover(*First, W, Dice().RandRange(0, 2));
		}
		const double T = Now();
		const float Last = FMath::Min(Tuned(SheetSeconds), 5.8f); // nobody is held for longer than 6
		FVector Closest = FVector::ZeroVector; float Nearest = MAX_flt;
		for (int32 k = 0; k < Spares.Num(); ++k)
		{
			FSpare& B = Spares[k];
			FSurfer* S = Who(B.Id);
			if (!S || S->Mood != ESurferMood::Held || T - B.Born > Last)
			{
				const FSpare Done = B; // a copy, because a hit can end the round and clear the list
				Spares.RemoveAt(k--);
				if (!S) Empty(Done); else Uncover(Done, *S);
				continue;
			}
			B.T += Dt * (B.Do == EDo::Runs ? Tuned(SheetSpeed) / 2.5f : 1.f); // the clip was made for 2.5 m/s
			if (B.Do == EDo::Caught && B.T >= ClipSeconds("Spare_White", "Spare_Catch")) { B.Do = EDo::Runs; B.T = 0.f; }
			else if (B.Do == EDo::Shouts && B.T >= ClipSeconds("Spare_White", "Spare_Boo")) { B.Do = EDo::Runs; B.T = 0.f; B.Goal = 0; B.Rest = T + 0.3; }
			if (B.Do == EDo::Runs) Run(B, Dt);
			if (const float D = FVector::Dist(B.At, CarAt()); B.Do == EDo::Runs && D < Nearest) { Nearest = D; Closest = B.At; }
			S->Pos = B.At; S->Yaw = B.Yaw; S->Vel = FVector::ZeroVector;
			// What he does under the sheet has to fit the sheet, or he looks out.
			S->HoldClip = B.Do == EDo::Caught ? (CatchClip != ESurferClip::Num ? CatchClip : ESurferClip::Hit) : B.Do == EDo::Runs ? (RunClip != ESurferClip::Num ? RunClip : ESurferClip::Run) : BooClip != ESurferClip::Num ? BooClip : ESurferClip::Cheer;
			if (S->Clip == S->HoldClip) S->ClipTime = SpareTime(B);
			if (B.Do == EDo::Shouts && !B.bShouted && B.T >= Strikes) { B.bShouted = true; Squeak(k); if (Spares.IsEmpty()) return; }
		}
		if (Nearest < MAX_flt) Hum("spare_run_loop", Closest);
	}

	/** Blind, but always towards the next group that he hasn't met yet. */
	void Run(FSpare& B, float Dt)
	{
		const float Radius = SmallBoo(B.W), Speed = Tuned(SheetSpeed) * 100.f;
		const FVector2f Here(B.At.X, B.At.Y);
		if (Now() >= B.Think)
		{
			B.Think = Now() + 0.5;
			const FSurfer* S = Choose(Near(Here, Tuned(SheetSight) * 100.f, B.W), 12, [&](const FSurfer& O)
			{
				if (Under(O.Id) || B.Scared.Contains(O.Id) || FMath::Abs(O.Pos.Z - B.At.Z) > 300.) return -1000.f;
				return Around(O.Flat(), Radius) - FVector2f::Distance(O.Flat(), Here) / 300.f;
			});
			B.Goal = S && !Under(S->Id) && !B.Scared.Contains(S->Id) ? S->Id : 0;
		}
		if (const FSurfer* S = Who(B.Goal))
		{
			const FVector2f To = S->Flat() - Here;
			if (To.Size() < Radius * 0.6f && Now() >= B.Rest) { B.Do = EDo::Shouts; B.T = 0.f; B.bShouted = false; Say("spare_boo", B.At); return; }
			B.Yaw += FMath::FindDeltaAngleDegrees(B.Yaw, FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X))) * (1.f - FMath::Exp(-6.f * Dt));
		}
		else B.Yaw += 70.f * FMath::Sin(Clock() * 2.f + B.Id) * Dt; // nobody there, so he zigzags
		const FVector Next = B.At + Toward(B.Yaw) * Speed * Dt;
		const float Ground = Floor(FVector2f(Next.X, Next.Y), B.At.Z);
		if (FMath::Abs(Ground - B.At.Z) > FMath::Max(2.5f * Speed * Dt, 40.f)) { B.Yaw += 200.f * Dt; return; } // a wall or an edge: he feels his way around
		B.At = FVector(Next.X, Next.Y, Ground);
	}

	float SmallBoo(const FShot& W) const { return W.Radius * Tuned(SheetRadius); }

	/** His boo is higher and smaller than the car's. */
	void Squeak(int32 k)
	{
		const FSpare B = Spares[k];
		const float Radius = SmallBoo(B.W);
		Show("Boo_Ring", "Boo_Pop", FTransform(OnSlope(B.At, B.Yaw), B.At + Skyward(14), FVector(Radius / 400.f)), 0.7f, 0.2f);
		const FVector Word = B.At + Skyward(270);
		Show("Boo_Word", "Boo_Pop", FTransform(FPropArt::Facing(YawAlong(Car()->CameraPlace().GetLocation() - Word)), Word, FVector(0.4)), 0.7f, 0.15f);
		AArsenal::FNearList List = Close(B.At, B.W);
		List.Arr().RemoveAll([&](const FSurfer* S) { return FVector::Dist2D(S->Pos, B.At) > Radius || B.Scared.Contains(S->Id); });
		for (const FSurfer* S : List) Spares[k].Scared.Add(S->Id); // before the first hit, which can clear the list
		const float Damage = B.W.Damage * Tuned(SheetDamage);
		for (FSurfer* S : List)
		{
			FBlow Blow; Blow.End = Dice().FRand() < 0.5f ? ESurferClip::Dropped : ESurferClip::Blasted;
			Blow.Kick = (S->Pos - B.At).GetSafeNormal2D() * Dice().FRandRange(300.f, 550.f) + Skyward(Dice().FRandRange(600.f, 900.f));
			Strike(*S, Damage, B.W, Blow);
		}
	}

	/** The sheet blows away behind him. Now he is a dizzy surfer again, and gets the hit that it saved him from. */
	void Uncover(const FSpare& B, FSurfer& S)
	{
		Show(Cloth(B.Cloth), "Spare_Vanish", FTransform(FPropArt::Facing(B.Yaw), B.At - Toward(B.Yaw) * 70., FVector(B.Size)), ClipSeconds("Spare_White", "Spare_Vanish") + 0.3f, 0.3f);
		Say("spare_vanish", B.At);
		if (S.Mood == ESurferMood::Held) Release(S, Toward(B.Yaw) * 150. + Skyward(250));
		FBlow Blow; Blow.End = ESurferClip::Dropped; Blow.Kick = Toward(B.Yaw) * 250. + Skyward(Dice().FRandRange(650.f, 900.f));
		Strike(S, B.W.Damage, B.W, Blow);
	}

	/** Beaten under his sheet: nobody home. Only the flip-flops are left. */
	void Empty(const FSpare& B)
	{
		const FTransform At(FPropArt::Facing(B.Yaw), B.At, FVector(B.Size));
		const float Falls = ClipSeconds("Spare_White", "Spare_Vanish");
		Show(Cloth(B.Cloth), "Spare_Vanish", At, Falls + 0.2f, 0.2f);
		Say("spare_vanish", B.At);
		Show("FlipFlops", NAME_None, At, Falls + 2.f, 0.4f);
		if (FSurfer* S = Crowd().Find(B.Id, true)) S->GoneAt = FMath::Min(S->GoneAt, Crowd().Clock());
	}

	/** TAKE ONE! For everybody under a sheet there is one less on the pile, and the sign sinks with it. It rocks along with the ironing board. */
	void DrawPile()
	{
		static const FName Sheet[6] = { "Stack_4", "Stack_5", "Stack_6", "Stack_7", "Stack_8", "Stack_9" };
		const float Rate = Part().Rate, Since = float(Now() - Arms->FiredAt(Weapon)) * Rate;
		const bool bBoo = Since < ClipSeconds("Stack_Rest", "Ironing_Boo");
		const FName Clip = bBoo ? FName("Ironing_Boo") : FName("Ironing_Loop");
		const float Time = bBoo ? Since : Clock();
		const FTransform At = PartNow();
		const int32 Out = FMath::Min(Spares.Num(), 6);
		Put("Stack_Rest", At, Clip, Time, &Pile[0]);
		for (int32 i = 0; i < 6 - Out; ++i) Put(Sheet[i], At, Clip, Time, &Pile[1 + i]);
		Put("Stack_Sign", FTransform(FVector(0, 0, -5.2f * Out)) * At, Clip, Time, &Pile[7]);
	}
};

static TWeaponAct<FGhostAct> GhostCars(TEXT("GhostCars"), TEXT("Ghosts"));

static FTunePageMaker GhostCarsLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	P.Switch(TEXT("Ghosts repeat your shots"), "GhostRepeat", [] { return FGhostReplay::bEnabled; }, [](bool b) { FGhostReplay::bEnabled = b; }).Starts(1);
	P.Number(TEXT("Ghosts: distant hit limit"), TEXT("%"), "GhostDistant", 5, 0, 100, 0, [] { return FGhostReplay::DistantShare * 100.; }, [](double V) { FGhostReplay::DistantShare = V / 100.; }).Starts(25);
	P.Number(TEXT("Ghost weapon pieces on screen"), TEXT(""), "GhostPieces", 1, 0, 12, 0, [] { return FGhostReplay::Visible; }, [](double V) { FGhostReplay::Visible = FMath::RoundToInt(V); }).Starts(6);
	FTricks::Line(P, TEXT("Ghosts, Spare Sheets: seconds under the sheet"), TEXT("s"), TEXT("GhostCars"), FGhostAct::SheetSeconds, 0.2, 1, 5.8, 1);
	FTricks::Line(P, TEXT("Ghosts, Spare Sheets: how fast he runs"), TEXT("m/s"), TEXT("GhostCars"), FGhostAct::SheetSpeed, 0.5, 1, 12, 1);
	FTricks::Line(P, TEXT("Ghosts, Spare Sheets: how far a small boo reaches"), TEXT("of a big one"), TEXT("GhostCars"), FGhostAct::SheetRadius, 0.1, 0.2, 1.5, 1);
	FTricks::Line(P, TEXT("Ghosts, Spare Sheets: damage of a small boo"), TEXT("of a big one"), TEXT("GhostCars"), FGhostAct::SheetDamage, 0.1, 0, 3, 1);
	FTricks::Line(P, TEXT("Ghosts, Spare Sheets: new ones with every boo"), TEXT(""), TEXT("GhostCars"), FGhostAct::SheetsPerBoo, 1, 1, 6, 0);
	FTricks::Line(P, TEXT("Ghosts, Spare Sheets: small ghosts at once"), TEXT(""), TEXT("GhostCars"), FGhostAct::SheetsAtOnce, 1, 1, 12, 0);
	P.Action(TEXT("Ghosts, Spare Sheets: the nearest surfer gets a sheet"), [] { FGhostAct::bSheetNow = true; });
	static const FName Cars[12] = { NAME_None, "Buggy", "Motorcycle", "Monster", "TowTruck", "IceCreamTruck", "ShoppingCart", "Lawnmower", "BumperCar", "SwanBoat", "StretchLimo", "Dragster" };
	P.Choice(TEXT("Ghosts: whose sheet they wear"), "GhostSheetOf", [] { return TArray<FString>{ TEXT("The car's own"), TEXT("Buggy"), TEXT("Motorcycle"), TEXT("Monster truck"), TEXT("Tow truck"), TEXT("Ice cream truck"), TEXT("Shopping cart"), TEXT("Lawnmower"), TEXT("Bumper car"), TEXT("Swan boat"), TEXT("Stretch limo"), TEXT("Dragster") }; },
		[] { for (int32 i = 1; i < 12; ++i) if (FGhostAct::WearAs == Cars[i]) return i; return 0; }, [](int32 I) { FGhostAct::WearAs = Cars[FMath::Clamp(I, 0, 11)]; FGhostAct::bDressAgain = true; });
}, FTricks::Shown);
