#include "FxField.h"
#include "InstancePool.h"
#include "WeaponCarPart.h"

/**
 * Ghost cars. Your own drive from a few seconds ago comes along behind you under a bed sheet, and shouts boo at everybody it passes.
 * The sheet is too short, so the car's wheels stick out below. They turn and steer as they did then.
 */
class FGhostAct : public FCarPartAct
{
	/** Where the car was, and what its wheels did. */
	struct FMoment { double When = 0; FTransform Body; float Up[4] = {}, Steer = 0; double Roll[4] = {}; bool bCut = false; };
	/** Seen goes to 0 while it stands inside the car or inside another ghost. It still scares people then. */
	struct FGhost
	{
		FMoment Here;
		double Born = 0, Left = -1, Boo = -100;
		float Behind = 0, Seen = 0, Puff = 0, Look = 1;
		bool bHere = false, bScared = true, bMirror = false;
		FShot W;
		FPropMemo Memo;
		FTransform Rim[4];
		uint64 RimSeen = 0;
	};
	TArray<FMoment> Trail; // oldest first
	TArray<FGhost> Ghosts;
	TMap<FString, FInstancePool> Rims;
	FName Shape, Sheets[3], Exhaust;
	double Turned[4] = {};
	FPropMemo Folds[2];
	static constexpr int32 MostSeen = 6;
	static constexpr float Step = 0.05f, Strikes = 0.21f; // Ghost_Boo hits on frame 6

public:
	virtual TArray<FName> Pieces() const override { return { "Ghost_Buggy", "Ghost_Motorcycle", "Ghost_Monster", "Ghost_Puff", "Boo_Word", "Boo_Ring", "Fold_2", "Fold_3" }; }
	// He irons his own hem, and throws an arm up when one of the others scares somebody.
	virtual FPartClips Part() const override { return { TEXT("Ironing_Loop"), TEXT("Ironing_Boo"), 1.5f }; }
	virtual void Clear() override { Trail.Reset(); Ghosts.Reset(); }

	virtual bool Fire(const FShot& W) override
	{
		bool bAny = false;
		for (int32 i = 0; i < Ghosts.Num(); ++i)
		{
			if (!Ghosts[i].bHere || Ghosts[i].Left >= 0.0) continue;
			if (!Always() && Close(Ghosts[i].Here.Body.GetLocation(), W).IsEmpty()) continue;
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
		const FCarModel& C = Car()->Model();
		if (C.Name != Shape) Dress(C);
		const FShot W = Shot();
		const int32 Want = Level() > 0 ? W.Count : 0;
		const double T = Now();
		Remember(Dt, W.Seconds * Want + 1.f);
		if (Ghosts.Num() < Want) Ghosts.SetNum(Want);

		FVector Closest = FVector::ZeroVector; bool bClosest = false;
		const float Room = C.Box.X * (1.f + W.Look) * Car()->GetSize();
		for (int32 i = 0; i < Ghosts.Num(); ++i)
		{
			FGhost& G = Ghosts[i];
			if (i >= Want)
			{
				if (G.bHere && G.Left < 0.0) { G.Left = T; G.bScared = true; }
				if (G.bHere && T - G.Left > ClipSeconds(Sheets[0], "Ghost_Vanish")) { G = FGhost(); }
				continue;
			}
			// A longer delay lets it fall back slowly, instead of jumping.
			G.Behind = G.bHere ? FMath::FInterpConstantTo(G.Behind, W.Seconds * (i + 1), Dt, 0.4f) : W.Seconds * (i + 1);
			FMoment M;
			if (!Recall(T - G.Behind, M)) continue;
			const bool bFresh = !G.bHere || G.Left >= 0.0 || FVector::Dist(M.Body.GetLocation(), G.Here.Body.GetLocation()) > 800.0;
			G.Here = M; G.Look = W.Look;
			if (bFresh) { G.bHere = true; G.Left = -1.0; G.Born = T; G.Seen = 0.f; G.Memo = FPropMemo(); G.RimSeen = 0; }

			const FVector P = M.Body.GetLocation();
			bool bFree = i < MostSeen && FVector::Dist(P, CarAt()) > Room;
			for (int32 k = 0; k < i && bFree; ++k) bFree = Ghosts[k].Seen < 0.5f || FVector::Dist(P, Ghosts[k].Here.Body.GetLocation()) > Room;
			if (bFree && G.Seen <= 0.f) { G.Born = T; Say("ghost_start", P); } // the sheet comes down on nothing, and drives off
			G.Seen = FMath::FInterpConstantTo(G.Seen, bFree ? 1.f : 0.f, Dt, 5.f);
			if (G.Seen >= 1.f)
			{
				if (!bClosest || FVector::DistSquared(P, CarAt()) < FVector::DistSquared(Closest, CarAt())) { Closest = P; bClosest = true; }
				Trailing(G, Dt);
			}
			if (!G.bScared && T >= G.Boo + Strikes) { Scare(i); if (!Ghosts.IsValidIndex(i)) return; } // a hit can end the round and clear the list
		}
		if (bClosest) Hum("ghost_loop", Closest);
	}

	virtual void Draw() override
	{
		for (TPair<FString, FInstancePool>& P : Rims) P.Value.Begin();
		if (Car()) for (int32 i = 0; i < Ghosts.Num(); ++i) if (Ghosts[i].bHere && Ghosts[i].Seen > 0.f) DrawGhost(Ghosts[i], Sheets[i % 3], i);
		// A clean sheet in the basket for every ghost. The first one belongs to the ironing board.
		if (PartShown()) for (int32 i = 1; i < FMath::Min(Shot().Count, 3); ++i) Put(i == 1 ? FName("Fold_2") : FName("Fold_3"), PartNow(), NAME_None, 0.f, &Folds[i - 1]);
		for (TPair<FString, FInstancePool>& P : Rims) P.Value.End();
	}

private:
	/** Another car, another sheet. The good white one, grandma's roses, and the picnic cloth, if they are there. */
	void Dress(const FCarModel& C)
	{
		Shape = C.Name;
		Clear();
		const FString Kind = C.bBike ? TEXT("Motorcycle") : C.Name == "MonsterTruck" ? TEXT("Monster") : TEXT("Buggy");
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
			if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet)) P.Mesh = FInstancePool::Make(Arms, M, 0, true);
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
	TArray<FSurfer*> Close(const FVector& P, const FShot& W) const
	{
		const FVector2f At(P.X, P.Y);
		const float Ground = Floor(At, P.Z);
		TArray<FSurfer*> Out = Near(At, W.Radius, W);
		Out.RemoveAll([&](const FSurfer* S) { return !Crowd().InAir(*S) && FMath::Abs(S->Pos.Z - Ground) > 450.f; });
		return Out;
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
		for (FSurfer* S : Close(P, W))
		{
			// They run, trip and fly. Being scared is more of a jump than a hit.
			FBlow Blow; Blow.End = Dice().FRand() < 0.5f ? ESurferClip::Dropped : ESurferClip::Blasted;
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
		const bool bKnown = G.RimSeen + 1 >= GFrameCounter;
		for (int32 k = 0; k < 4; ++k)
		{
			if (!C.WheelMesh[k]) continue;
			FInstancePool* P = Rims.Find(FString::Printf(TEXT("%s%s.%s"), C.Folder, C.WheelMesh[k], C.WheelMesh[k]));
			if (!P) continue;
			// Ahead is +Y here, so a wheel rolls about -X.
			const FQuat Steer(FVector::UpVector, k < 2 ? FMath::DegreesToRadians(G.Here.Steer) : 0.f), Roll(FVector::BackwardVector, FMath::Fmod(G.Here.Roll[k], 2.0 * PI));
			const FTransform Rim = FTransform(Steer * Roll, WheelAt(C, k, G.Here.Up[k])) * At;
			P->Add(Rim, bKnown ? G.Rim[k] : Rim);
			G.Rim[k] = Rim;
		}
		G.RimSeen = GFrameCounter;
	}
};

static TWeaponAct<FGhostAct> GhostCars(TEXT("GhostCars"), TEXT("Ghosts"));
