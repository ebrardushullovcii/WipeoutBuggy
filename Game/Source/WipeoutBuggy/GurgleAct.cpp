// Gurgle, the whirlpool. He pulls his own chain, whirlpools open on the road, and whoever goes down was delicious. Follows Whirlpool in sim/more-towers.mjs.
#include "GurgleAct.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "Nonstop.h"
#include "RoundGame.h"
#include "TowerAct.h"
#include "TowerActor.h"

namespace
{
	const FLinearColor Foam(0.86f, 0.96f, 1.f), Sea(0.03f, 0.42f, 0.52f), Gold(1.f, 0.62f, 0.09f);
	/** The pieces are made for these radiuses, in cm. From so far on the big one looks better. */
	constexpr float Small = 500.f, Giant = 1800.f, FromGiant = 1200.f;
	/** Seconds into his moves when it happens. */
	constexpr float Opens = 0.45f, Bites = 0.5f, Leaves = 1.f;
	/** He damages whoever is in a whirlpool this often. */
	constexpr float Beat = 0.1f;
	const FName Turning[] = { "GU_Water", "C3_Water_L", "C3_Water_R", "P3_Vortex" }, Spirals[] = { "C4_Spiral_L_L", "C4_Spiral_R_L", "C4_Spiral_L_R", "C4_Spiral_R_R" };
	const FName Eyes[] = { "GU_Eye_L", "GU_Eye_R", "C3_Eye_L_L", "C3_Eye_R_L", "C3_Eye_L_R", "C3_Eye_R_R" };
	FVector2f Flat(const FVector& P) { return FVector2f(P.X, P.Y); }
}

class FGurgleAct : public FTowerAct
{
public:
	using FTowerAct::FTowerAct;

	virtual void TiersChanged() override
	{
		Loop("Idle");
		T.SetBlock(360.f);
		WasHealth = T.Health;
	}

	virtual void KnockedOut(bool bOut) override
	{
		Next.Reset();
		if (!bOut) { Do("Revive", 9); WasHealth = T.MaxHealth; return; }
		Do("KnockedOut", 9);
		R.Noise2D("GurgleOut");
		OpenIn = 0.f; bRoyal = false;
		if (FSurfer* S = Find(Prey)) C->LetGo(*S, T.GetActorRightVector() * 500. + FVector(0, 0, 300));
		Prey = INDEX_NONE;
		for (FWhirl& W : Whirls) if (W.bOn && !W.bCloses) Close(W);
	}

	virtual void Think(float Dt, TArray<FSurfer*>& InRange) override
	{
		static const FName K_Interval("Interval"), K_MaelstromEvery("MaelstromEvery"), K_GulpEvery("GulpEvery"), K_RoyalEvery("RoyalEvery");
		static const FName K_Big("big"), K_Gulp("gulp"), K_Royal("royal"), K_Hmpf("hmpf");
		GroundScratch.Reset();
		for (FSurfer* S : InRange) if (!S->bDead && !C->InAir(*S)) GroundScratch.Add(S);
		const bool bNow = FGurgle::bNow && GroundScratch.Num();
		if (bNow) { FGurgle::bNow = false; T.Cooldown = 0.f; }
		bAim = GroundScratch.Num() > 0;
		if (const FSurfer* S = bAim ? T.First(GroundScratch) : nullptr) AimAt = S->Pos;

		// ---- a flush: the whirlpools open a moment after he pulls the chain
		if (T.Cooldown <= 0.f && GroundScratch.Num())
		{
			T.Cooldown = T.Stat(K_Interval, 5.f);
			OpenIn = Opens;
			Do("Flush", 1);
			R.Noise("GurgleFlush", Head());
		}
		if (OpenIn > 0.f && (OpenIn -= Dt) <= 0.f) OpenPools();
		if (T.Stat(K_MaelstromEvery) > 0.f && GroundScratch.Num() > 6 && (T.Every(K_Big, T.Stat(K_MaelstromEvery) / T.Rate) || bNow)) OpenMaelstrom();

		// ---- the ones he takes personally
		if (T.Stat(K_GulpEvery) > 0.f && Prey == INDEX_NONE)
		{
			FoodScratch.Reset();
			for (FSurfer* S : InRange) if (!S->bDead && !S->Info->bBoss) FoodScratch.Add(S);
			if (FoodScratch.Num() && (T.Every(K_Gulp, T.Stat(K_GulpEvery) / T.Rate) || bNow)) if (FSurfer* S = T.Strongest(FoodScratch)) StartGulp(*S);
		}
		if (T.Stat(K_RoyalEvery) > 0.f && !bRoyal)
		{
			// RoyalFlushRest in the rules table: a boss who went down the drain is safe from every whirlpool for that long.
			// Without it one Royal Flush keeps him from the tank for good, because it sends him further back than he walks until the next one.
			const double RightNow = C->Clock();
			const auto Rested = [RightNow](const FSurfer* S) { return !S->Info->bBoss || RightNow >= S->FlushRest; };
			FSurfer* Guest = nullptr;
			for (FSurfer* S : InRange) if (!S->bDead && S->Info->bBoss && Rested(S)) Guest = S;
			if (!Guest)
			{
				RestedScratch.Reset();
				for (FSurfer* S : InRange) if (Rested(S)) RestedScratch.Add(S);
				Guest = T.Strongest(RestedScratch);
			}
			if (Guest && (T.Every(K_Royal, T.Stat(K_RoyalEvery) / T.Rate) || bNow))
			{
				bRoyal = true; bGone = false; RoyalTime = 0.f; RoyalId = Guest->Id;
				Do("RoyalFlush", 3);
				R.Noise2D("GurgleRoyal");
			}
		}
		if (Prey != INDEX_NONE) MoveGulp(Dt);
		if (bRoyal) MoveRoyal(Dt);
		RunWhirls(Dt);
		RunDrains(Dt);

		// Nobody hits an antique without consequences.
		if (T.Health < WasHealth - 0.01f && T.Every(K_Hmpf, 6.f)) { Do("Offended", 0); R.Noise("GurgleOffended", Head()); }
		WasHealth = T.Health;
	}

protected:
	virtual bool KeepShapeWhenOffscreen() const override
	{
		if (Next.Num() > 0) return true;
		for (const FWhirl& W : Whirls) if (W.bOn) return true;
		for (const FGeyser& G : Geysers) if (G.bOn) return true;
		return false;
	}

	virtual void Shape(float Dt) override
	{
		const double Now = C->Clock();
		const bool bOut = T.IsKnockedOut();
		// The move before this one stays below until the new one has fully taken over.
		if (!Was.IsNone() && (Playing(Body) > 0.15f || Playing(Body) < 0.f)) { StopMove(Was); Was = NAME_None; }
		if (Next.Num() && Playing(Body) < 0.f)
		{
			const FName Move = Next[0]; Next.RemoveAt(0);
			Do(Move, 0);
			static const TMap<FName, FName> Says = { { "Dab", "GurgleDab" }, { "Swallow", "GurgleSwallow" }, { "Burp", "GurgleBurp" }, { "Laugh", "GurgleLaugh" } };
			if (const FName* Sound = Says.Find(Move)) R.Noise(*Sound, Head());
		}
		Loop(Now < StirUntil && A >= 2 && !bOut ? "Stir" : "Idle");

		// What never stands still. Blender turns the other way about Z.
		if (!bOut)
		{
			Clock += Dt * (Now < StirUntil ? 1.7f : 1.f);
			const auto Round = [this](float Speed) { return FMath::DegreesToRadians(FMath::Fmod(Clock * Speed, 360.f)); };
			for (const FName N : Turning) Turn(N, FQuat(FVector::UpVector, Round(180.f)));
			for (const FName N : Spirals) Turn(N, FQuat(FVector::RightVector, -Round(200.f)));
			Turn("C6_Maelstrom", FQuat(FVector::UpVector, Round(40.f)));
			Turn("C4_Fish", FQuat(FVector::UpVector, Round(70.f)));
			Turn("C5_Valve", FQuat(FVector::RightVector, -Round(60.f)));
			for (const TCHAR* N : { TEXT("P5_FX_Fountains"), TEXT("P2_FX_Rain") }) if (const int32 I = Piece(N); I != INDEX_NONE) Pose[I].SetScale3D(FVector(1.f, 1.f, 1.f + 0.05f * FMath::Sin(Clock * 13.f)));
			// He keeps an eye on you when you are close, and otherwise on his next meal.
			const ABuggyPawn* Car = R.Car();
			const bool bCar = Car && FVector::Dist2D(Car->GetActorLocation(), T.GetActorLocation()) < 5000.;
			if (bCar || bAim) for (const FName N : Eyes)
			{
				float Yaw, Pitch;
				Look(N, bCar ? Car->GetActorLocation() : AimAt, Yaw, Pitch);
				if (FMath::Abs(Yaw) > 110.f) Yaw = 0.f;
				Turn(N, Gaze(FMath::Clamp(Yaw, -16.f, 16.f), 0.f));
			}
		}
		else for (const TCHAR* N : { TEXT("P5_FX_Fountains"), TEXT("P2_FX_Rain") }) Show(N, false);

		DrawWhirls(Dt);
		DrawGeysers(Dt);
	}

private:
	struct FWhirl
	{
		FVector At = FVector::ZeroVector, Up = FVector::UpVector;
		/** Grow: wider while you stir. */
		float Radius = Small, Dps = 0.f, Worn = 1.f, Lift = 0.f, Grow = 1.f, Time = 0.f, Spin = 0.f, Tick = 0.f;
		double Until = 0;
		/** Looks: only there to be seen, for the Royal Flush. */
		bool bOn = false, bCloses = false, bLooks = false, bStirred = false;
		UStaticMeshComponent* Parts[3] = {};
	};
	/** Somebody on the way down: beaten already, but still to be seen for a moment. */
	struct FDrain { int32 Id; FVector To; float Time, Size; };
	struct FGeyser { UStaticMeshComponent* Mesh = nullptr; FVector At = FVector::ZeroVector; float Time = 0.f; bool bOn = false; };

	FSurfer* Find(int32 Id) const { return C->Find(Id); }
	FVector Head() const { return T.GetActorLocation() + FVector(0, 0, 900); }
	/** From tier 3 of the spin cycle on there are two of them. Uses static rest pose so prey S->Pos never depends on visual animation throttling. */
	FVector Mouth() const { return A >= 3 ? RestSpot(bRight ? "C3_Tongue_R" : "C3_Tongue_L") : B >= 3 ? RestSpot("P3_Grid") : RestSpot("GU_Tongue"); }

	/** Starts a move of his whole body, unless he is busy with something grander. */
	void Do(FName Move, int32 Rank)
	{
		if (Playing(Body) >= 0.f && Rank < BodyRank) return;
		if (Body != Move && Playing(Body) >= 0.f) { if (!Was.IsNone()) StopMove(Was); Was = Body; }
		if (Was == Move) Was = NAME_None;
		Body = Move; BodyRank = Rank;
		Play(Move);
	}

	/** Somebody went down. Chewing with his mouth closed is a matter of course. */
	void Meal()
	{
		++FGurgle::Flushed;
		if (Next.Contains("Swallow") || Body == "Chew" || Body == "Swallow") return;
		Next.Reset();
		Next.Add("Chew"); Next.Add("Swallow");
		if (T.Dice.FRand() * 100.f < FGurgle::Burps) Next.Add("Burp");
	}

	// ---------------------------------------------------------------- whirlpools

	void OpenPools()
	{
		const float Radius = T.Stat("PoolRadius", 5.f) * 100.f;
		TArray<FVector> Used;
		for (const FWhirl& W : Whirls) if (W.bOn && !W.bCloses) Used.Add(W.At);
		const int32 Count = FMath::Max(FMath::RoundToInt(T.Stat("PoolCount", 1.f) + FGurgle::More), 1);
		for (int32 i = 0; i < Count; ++i)
		{
			FVector At;
			// Under a maelstrom there is no free place. Better on top of it than not at all.
			if (!Cluster(Flat(T.GetActorLocation()), T.Range(), Radius, 6, At, Used) && (i || !Cluster(Flat(T.GetActorLocation()), T.Range(), Radius, 6, At))) break;
			Used.Add(At);
			Open(At, Radius, T.Stat("PoolDps"), T.Stat("PoolSeconds", 3.f), T.Stat("WornDamageTaken", 1.f));
		}
		if (Next.IsEmpty()) Next.Add("Dab");
	}

	void OpenMaelstrom()
	{
		const float Radius = T.Stat("MaelstromRadius", 18.f) * 100.f;
		FVector At;
		if (!Cluster(Flat(T.GetActorLocation()), T.Range(), Radius, 6, At)) return;
		Open(At, Radius, T.Stat("MaelstromDps"), T.Stat("MaelstromSeconds", 6.f), T.Stat("MaelstromDamageTaken", 1.f));
		R.Noise2D("GurgleMaelstrom");
		R.Fx()->Ring(At, Radius, Foam, 0.7f);
		if (!Next.Contains("Laugh")) { Next.Add("Laugh"); Next.Add("Laugh"); }
	}

	FWhirl& Open(const FVector& Where, float Radius, float Dps, float Seconds, float Worn, bool bLooks = false)
	{
		const int32 Free = Whirls.IndexOfByPredicate([](const FWhirl& W) { return !W.bOn; });
		FWhirl& W = Free == INDEX_NONE ? Whirls.AddDefaulted_GetRef() : Whirls[Free];
		UStaticMeshComponent* Had[3] = { W.Parts[0], W.Parts[1], W.Parts[2] };
		W = FWhirl();
		W.At = FVector(Where.X, Where.Y, C->Ground(Flat(Where), Where.Z + 100.f));
		W.Radius = Radius; W.Dps = Dps; W.Worn = Worn; W.bLooks = bLooks; W.bOn = true;
		W.Until = C->Clock() + Seconds;
		// It lies along the road, high enough for its rim to be free.
		FVector Rim[8];
		for (int32 i = 0; i < 8; ++i)
		{
			const FVector P = W.At + FVector(FMath::Cos(i * PI / 4.f), FMath::Sin(i * PI / 4.f), 0) * Radius * 0.9;
			Rim[i] = FVector(P.X, P.Y, C->Ground(Flat(P), W.At.Z + 150.f));
			if (FMath::Abs(Rim[i].Z - W.At.Z) > Radius * 0.5f) Rim[i].Z = W.At.Z; // the edge of a bridge
		}
		W.Up = ((Rim[0] - Rim[4]) ^ (Rim[2] - Rim[6])).GetSafeNormal();
		if (W.Up.Z < 0.85) W.Up = FVector::UpVector;
		for (const FVector& P : Rim) W.Lift = FMath::Max(W.Lift, FMath::Min(float((P - W.At) | W.Up), 120.f));

		static const FName Little[] = { "X_Whirl_Water", "X_Whirl_Rim", "X_Whirl_Hole" }, Big[] = { "X_Maelstrom_Water", "X_Maelstrom_Rim", "X_Maelstrom_Hole" };
		for (int32 i = 0; i < 3; ++i)
		{
			const FName Part = Radius >= FromGiant ? Big[i] : Little[i];
			W.Parts[i] = Had[i] ? Had[i] : Copy(Part);
			if (!W.Parts[i]) continue; // no art yet: it works all the same
			if (const int32 I = Piece(Part); I != INDEX_NONE && T.Pieces[I].Mesh) W.Parts[i]->SetStaticMesh(T.Pieces[I].Mesh.Get());
			W.Parts[i]->SetVisibility(false);
		}
		R.Fx()->Splash(W.At + FVector(0, 0, 40), FMath::Clamp(Radius / 700.f, 0.6f, 2.5f));
		++FGurgle::Pools;
		return W;
	}

	void Close(FWhirl& W)
	{
		W.bCloses = true; W.Time = 0.f;
		if (!W.bLooks) R.Noise("GurgleClose", W.At);
	}

	void RunWhirls(float Dt)
	{
		bool bAnyActive = false;
		for (const FWhirl& W : Whirls) if (W.bOn && !W.bCloses) { bAnyActive = true; break; }
		if (!bAnyActive) return;

		static const FName K_StirDamage("StirDamage"), K_StirReach("StirReach"), K_WornSeconds("WornSeconds"), K_WetSeconds("WetSeconds");
		static const FName K_DizzyDamage("DizzyDamage"), K_FlushBelow("FlushBelow"), K_BigSlow("BigSlow"), K_HoldsBig("HoldsBig");
		static const FName K_WashesArmor("WashesArmor"), K_StirRadius("StirRadius"), K_DizzySeconds("DizzySeconds");
		const double Now = C->Clock();
		const ABuggyPawn* Car = R.Car();
		const float Stir = T.Stat(K_StirDamage), Reach = T.Stat(K_StirReach, 20.f) * 100.f;
		const float Wear = T.Stat(K_WornSeconds), Wet = T.Stat(K_WetSeconds), Dizzy = T.Stat(K_DizzyDamage), Below = T.Stat(K_FlushBelow);
		const float Wade = T.Stat(K_BigSlow, 0.4f) * FGurgle::Wade / 100.f;
		const bool bBig = T.Stat(K_HoldsBig) > 0.f, bWash = T.Stat(K_WashesArmor) > 0.f;
		for (int32 w = 0; w < Whirls.Num(); ++w)
		{
			FWhirl& W = Whirls[w];
			if (!W.bOn || W.bCloses) continue;
			if (Now >= W.Until) { Close(W); continue; }
			if (W.bLooks) continue;
			W.bStirred = Stir > 0.f && Car && Car->GetState().bDrifting && FVector::Dist2D(Car->GetActorLocation(), W.At) < Reach;
			if (W.bStirred) { StirUntil = Now + 0.3; FGurgle::Stirred += Dt; }
			W.Grow = FMath::FInterpTo(W.Grow, W.bStirred ? T.Stat(K_StirRadius, 1.f) : 1.f, Dt, 7.f);
			W.Tick += Dt;
			const float Hit = W.Tick >= Beat ? W.Tick : 0.f;
			if (Hit > 0.f) W.Tick = 0.f;
			const float Radius = W.Radius * W.Grow, Damage = W.Dps * (W.bStirred ? 1.f + Stir : 1.f) * Hit, Left = W.Until - Now;
			for (FSurfer* S : C->Gather(Flat(W.At), Radius * 1.25f))
			{
				if (S->bDead || S->Lure || S->Mood == ESurferMood::Held || S->Mood == ESurferMood::Cheer || FMath::Abs(S->Pos.Z - W.At.Z) > Radius * 0.6f + 500.f) continue;
				if (S->Info->bFlies) C->Ground(*S, 1.5f);
				const bool bLoose = S->Mood != ESurferMood::Fly && S->Mood != ESurferMood::Ride;
				if (!Light(*S) && !(bBig && !S->Info->bBoss)) C->Chill(*S, Wade, 0.5f, T.Index);
				else if (Left > 0.3f && bLoose)
				{
					if (C->CanStop(*S))
					{
						C->Stop(*S, Left, false, T.Index);
						S->StopClip = ESurferClip::Spun;
						if (Dizzy > 0.f) C->MakeDizzy(*S, Left + T.Stat(K_DizzySeconds, 3.f), Dizzy, T.Index);
					}
					// Whoever just got out of one has to rest from being held, but still wades.
					else if (Now >= S->StopUntil) C->Chill(*S, Wade, 0.5f, T.Index);
					if (Now < S->StopUntil) Swirl(W, *S, Dt, Radius, Hit > 0.f);
				}
				if (Wear > 0.f) C->Wear(*S, W.Worn, Left + Wear, bWash);
				if (Wet > 0.f) S->WetUntil = FMath::Max(S->WetUntil, Now + Wet);
				if (Hit <= 0.f) continue;
				if (Below > 0.f && !S->Info->bBoss && S->Health < S->MaxHealth * Below) { Flush(W, *S); continue; }
				// Whoever is beaten in there gets thrown out the way it turns.
				const FVector2f D = (S->Flat() - Flat(W.At)).GetSafeNormal();
				S->Kick = FVector(-D.Y * 420.f + D.X * 180.f, D.X * 420.f + D.Y * 180.f, 620.f);
				C->Hurt(*S, Damage, Me());
				if (!S->bDead) S->Kick = FVector::ZeroVector;
			}
		}
	}

	/** Round and round, a bit closer every time. Everybody has their own circle, or they would all stand in the middle. */
	void Swirl(const FWhirl& W, FSurfer& S, float Dt, float Radius, bool bPlace)
	{
		const FVector2f Middle = Flat(W.At), D = S.Flat() - Middle;
		const float Away = D.Size(), Heavy = Light(S) ? 1.f : 0.55f;
		const float Mine = Radius * (0.2f + 0.5f * FMath::Frac(S.Look * 7.3f));
		const float Now = Mine + (Away - Mine) * FMath::Exp(-1.6f * Heavy * FGurgle::Pull / 100.f * Dt);
		// Faster in the middle, like water. Clockwise from above.
		const float By = FMath::DegreesToRadians(190.f * (1.35f - 0.6f * FMath::Min(Away / Radius, 1.f)) * Heavy * (W.bStirred ? 1.7f : 1.f) * FGurgle::Turn / 100.f * Dt);
		const FVector2f U = Away > 1.f ? D / Away : FVector2f(1.f, 0.f), To = Middle + FVector2f(U.X * FMath::Cos(By) - U.Y * FMath::Sin(By), U.X * FMath::Sin(By) + U.Y * FMath::Cos(By)) * Now;
		S.Pos = FVector(To.X, To.Y, C->Ground(To, S.Pos.Z + 60.f) + 12.f);
		S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(Middle.Y - To.Y, Middle.X - To.X));
		// They walk on from here, not from where they were caught.
		if (!bPlace || S.Mood != ESurferMood::Walk || S.Info->bFlies) return;
		const FRoad& Road = R.Map().Roads[S.Road];
		S.Along = Road.Closest(To, S.Along, 15.f);
		C->MarkRoadDirty();
		if (Road.Side.Num()) S.Off = FVector2f::DotProduct(To - Road.At(S.Along), Road.Side[FMath::Clamp(FMath::RoundToInt(S.Along), 0, Road.Side.Num() - 1)]);
	}

	void Flush(const FWhirl& W, FSurfer& S)
	{
		const FVector At = S.Pos;
		S.EndClip = ESurferClip::Dropped;
		S.Kick = FVector(0, 0, 1); // straight down instead of away
		FDamageFrom DrainHit = Me();
		DrainHit.bPlughole = FGurgle::bFinishFlush;
		C->Hurt(S, S.Health + 1.f, DrainHit);
		if (!S.bDead && FGurgle::bFinishFlush) return; // a special enemy can still be saved
		Drains.Add({ S.Id, W.At, 0.f, S.Size });
		Meal();
		if (T.Stat("GeyserDamage") <= 0.f) return;
		const float Radius = T.Stat("GeyserRadius", 5.f) * 100.f;
		for (FSurfer* O : C->Gather(Flat(At), Radius))
		{
			const FVector2f Out = (O->Flat() - Flat(At)).GetSafeNormal();
			O->Kick = FVector(Out.X * 260.f, Out.Y * 260.f, 980.f);
			C->Hurt(*O, T.Stat("GeyserDamage"), Me());
			if (!O->bDead) O->Kick = FVector::ZeroVector;
		}
		Gush(At);
		R.Noise("GurgleGeyser", At);
	}

	void RunDrains(float Dt)
	{
		for (FDrain& D : Drains)
		{
			D.Time += Dt;
			FSurfer* S = C->Find(D.Id, true);
			if (!S || !S->bDead) { D.Time = 9.f; continue; }
			// Round the plughole and gone.
			const float Q = FMath::Min(D.Time / 0.6f, 1.f), Turned = D.Time * 9.f;
			const FVector2f Away = S->Flat() - Flat(D.To);
			const float L = FMath::Min(Away.Size(), 260.f) * FMath::Exp(-5.f * Dt), Way = FMath::Atan2(Away.Y, Away.X) + Dt * 9.f;
			S->Pos = FVector(D.To.X + FMath::Cos(Way) * L, D.To.Y + FMath::Sin(Way) * L, D.To.Z + 30.f - 130.f * Q * Q);
			S->Vel = FVector::ZeroVector; S->SpinSpeed = 0.f;
			S->Yaw = FMath::RadiansToDegrees(Turned);
			S->Size = D.Size * (1.f - 0.85f * Q * Q);
			if (Q >= 1.f) S->GoneAt = C->Clock();
		}
		Drains.RemoveAll([](const FDrain& D) { return D.Time >= 0.6f; });
	}

	// ---------------------------------------------------------------- big gulp

	void StartGulp(FSurfer& S)
	{
		Prey = S.Id; PreyFrom = S.Pos; PreyTime = 0.f; bRight = !bRight;
		// Whoever is busy with something else stays there and only gets the damage.
		bHeld = C->CanFool(S) && C->Hold(S, Bites + 0.4f, ESurferClip::Dragged, true);
		if (bHeld) C->Fool(S, Bites + 0.4f);
		Do("Gulp", 2);
		R.Noise("GurgleGulp", Head());
	}

	void MoveGulp(float Dt)
	{
		PreyTime += Dt;
		FSurfer* S = Find(Prey);
		if (!S) { Prey = INDEX_NONE; return; }
		const FVector To = Mouth();
		const float Q = FMath::Min(PreyTime / Bites, 1.f);
		if (bHeld)
		{
			S->Pos = FMath::Lerp(PreyFrom, To, Q * Q) + FVector(0, 0, FMath::Sin(Q * PI) * 420.f);
			S->Yaw = FMath::RadiansToDegrees(FMath::Atan2(To.Y - PreyFrom.Y, To.X - PreyFrom.X)) + 180.f;
			if (FMath::FRand() < Dt * 40.f) R.Fx()->Puff(S->Pos, 34.f, Foam, 0.4f, 0.7f);
		}
		else R.Fx()->Beam(To, S->Pos + FVector(0, 0, 90), 60.f * Q, Sea, 0.6f);
		if (Q < 1.f) return;
		Prey = INDEX_NONE;
		const float Size = S->Size;
		if (bHeld) { S->EndClip = ESurferClip::Dropped; S->Kick = FVector(0, 0, 1); }
		C->Hurt(*S, T.Stat("GulpDamage"), Me());
		if (S->bDead) { if (bHeld) Drains.Add({ S->Id, To, 0.25f, Size }); Meal(); return; }
		S->Kick = FVector::ZeroVector; S->EndClip = ESurferClip::Num;
		if (!bHeld) return;
		// Not to his taste.
		C->Fool(*S, 0.f);
		const FVector2f Back = (Flat(PreyFrom) - Flat(To)).GetSafeNormal();
		C->LetGo(*S, FVector(Back.X * 900.f, Back.Y * 900.f, 420.f));
	}

	// ---------------------------------------------------------------- royal flush

	void MoveRoyal(float Dt)
	{
		const float Before = RoyalTime;
		RoyalTime += Dt;
		FSurfer* S = Find(RoyalId);
		if (!S) { if (RoyalTime >= Leaves || bGone) bRoyal = false; return; }
		if (Before < Leaves && RoyalTime >= Leaves)
		{
			const FVector At = S->Pos;
			R.Fx()->Ring(At, 900.f, Gold, 0.6f);
			R.Fx()->Burst(At + FVector(0, 0, 80), 50, 1.5f, Gold, Foam, 0.8f);
			if (R.Car()) R.Car()->Shake(FMath::Clamp(1.f - FVector::Dist(R.Car()->GetActorLocation(), At) / 6000.f, 0.f, 0.6f));
			C->Hurt(*S, T.Stat("RoyalDamage"), Me());
			if (S->bDead) { Meal(); bRoyal = false; return; }
			if (S->Info->bFlies || S->Mood == ESurferMood::Held || S->Mood == ESurferMood::Fly) { bRoyal = false; return; }
			C->Stop(*S, 1.4f, false, T.Index, true);
			S->StopClip = ESurferClip::Spun;
			RoyalAt = S->Pos;
			Open(S->Pos, S->Info->bBoss ? 900.f : Small, 0.f, 0.8f, 1.f, true);
			return;
		}
		if (RoyalTime < Leaves) return;
		const float Since = RoyalTime - Leaves, Deep = S->Info->bBoss ? 620.f : 190.f;
		S->Yaw += Dt * 540.f;
		const bool bWasGone = bGone;
		if (!bGone)
		{
			// Down he goes, whoever he is.
			S->Pos = RoyalAt - FVector(0, 0, Deep * FMath::Square(FMath::Min(Since / 0.8f, 1.f)));
			if (Since < 0.8f) return;
			bGone = true;
			const float Back = T.Stat("RoyalBack", 90.f);
			const FVector2f To = C->BackFrom(*S, Back);
			C->SetBack(*S, Back);
			if (S->Info->bBoss) S->FlushRest = C->Clock() + FNonstop::Num("RoyalFlushRest");
			S->CheckedTower = INDEX_NONE; S->AngryUntil = 0; S->bSwinging = false;
			S->Mood = ESurferMood::GoHome; S->MoodTime = 0.f; // whoever had a place at the tank keeps it for the next visit
			RoyalAt = FVector(To.X, To.Y, C->GroundHere(To));
			Gush(RoyalAt);
			R.Noise("GurgleGeyser", RoyalAt);
		}
		const float Up = FMath::Min((Since - 0.8f) / 0.4f, 1.f);
		S->Pos = RoyalAt - FVector(0, 0, Deep * FMath::Square(1.f - Up));
		if (!bWasGone) S->Was = S->Pos; // or he blurs all the way across the map
		if (Up >= 1.f) bRoyal = false;
	}

	// ---------------------------------------------------------------- how it looks

	/** How big one of the pieces is so many seconds into its move. Full size as long as the import doesn't know about sizes. */
	FVector SizeOf(FName Move, FName Part, float Time) const
	{
		const FTowerMoves* All = AllMoves();
		const FTowerMove* M = All ? All->Find(Move) : nullptr;
		const FMoveTrack* K = M ? M->Parts.Find(Part) : nullptr;
		if (!K || K->Size.IsEmpty()) return FVector::OneVector;
		return K->Size[FMath::Clamp(FMath::RoundToInt(FMath::Min(Time, M->Seconds) * All->Fps), 0, K->Size.Num() - 1)];
	}

	void DrawWhirls(float Dt)
	{
		static const FName Same[] = { "X_Whirl_Water", "X_Whirl_Rim", "X_Whirl_Hole" };
		const ABuggyPawn* Car = R.Car();
		float Hum = 0.f;
		for (FWhirl& W : Whirls)
		{
			if (!W.bOn) continue;
			W.Time += Dt;
			W.Spin = FMath::Fmod(W.Spin + Dt * 180.f * (W.bStirred ? 1.8f : 1.f), 360.f);
			const bool bOver = W.bCloses && W.Time >= 1.f;
			const float K = W.Radius * W.Grow / (W.Radius >= FromGiant ? Giant : Small);
			const FQuat Lay = FQuat::FindBetweenNormals(FVector::UpVector, W.Up);
			for (int32 i = 0; i < 3; ++i) if (UStaticMeshComponent* M = W.Parts[i])
			{
				M->SetVisibility(!bOver);
				if (!bOver) M->SetWorldTransform(FTransform(i ? Lay : Lay * FQuat(FVector::UpVector, FMath::DegreesToRadians(W.Spin)), W.At + W.Up * (W.Lift + 3.), SizeOf(W.bCloses ? "WhirlClose" : "WhirlOpen", Same[i], W.Time) * FVector(K, K, FMath::Sqrt(K))));
			}
			if (bOver) { W.bOn = false; continue; }
			if (W.bCloses) continue;
			// Spray along the rim, more of it while you stir.
			const float Radius = W.Radius * W.Grow;
			if (FMath::FRand() < Dt * (W.bStirred ? 46.f : 16.f) * FMath::Max(K, 1.f))
			{
				const float Way = FMath::FRand() * 2.f * PI;
				const FVector D(FMath::Cos(Way), FMath::Sin(Way), 0);
				R.Fx()->Puff(W.At + D * Radius * 0.95 + FVector(0, 0, 45), FMath::FRandRange(24.f, 60.f), FMath::FRand() < 0.6f ? Foam : Sea, 0.6f, 0.75f, 0.1f, FVector(-D.Y * 380., D.X * 380., 160.));
			}
			if (Car && !W.bLooks) Hum = FMath::Max(Hum, 1.f - (float)FVector::Dist(Car->GetActorLocation(), W.At) / 6000.f);
		}
		if (AArsenal* Arms = R.Arms(); Arms && Whirls.Num()) { float& V = Arms->Loops.FindOrAdd("whirlpool_loop"); V = FMath::Max(V, Hum); }
	}

	void Gush(const FVector& At)
	{
		R.Fx()->Splash(At + FVector(0, 0, 60), 1.6f);
		R.Fx()->Ring(At, T.Stat("GeyserRadius", 5.f) * 100.f, Foam, 0.4f);
		const int32 Free = Geysers.IndexOfByPredicate([](const FGeyser& G) { return !G.bOn; });
		if (Free == INDEX_NONE && Geysers.Num() >= 8) return; // a whole crowd at once: the splashes do
		FGeyser& G = Free == INDEX_NONE ? Geysers.AddDefaulted_GetRef() : Geysers[Free];
		if (Free == INDEX_NONE) G.Mesh = Copy("X_Geyser");
		G.At = At; G.Time = 0.f; G.bOn = true;
	}

	void DrawGeysers(float Dt)
	{
		for (FGeyser& G : Geysers)
		{
			if (!G.bOn) continue;
			G.Time += Dt;
			G.bOn = G.Time < 0.95f;
			if (!G.Mesh) continue;
			G.Mesh->SetVisibility(G.bOn);
			// Shoots up, trembles, and falls back into the road.
			const float High = FMath::Min(G.Time / 0.14f, 1.f) * (1.f - FMath::Square(FMath::Clamp((G.Time - 0.5f) / 0.45f, 0.f, 1.f))) * (1.f + 0.06f * FMath::Sin(G.Time * 60.f));
			const float Wide = 0.55f + 0.45f * High;
			G.Mesh->SetWorldTransform(FTransform(FQuat(FVector::UpVector, G.Time * 5.f), G.At, FVector(Wide, Wide, FMath::Max(High, 0.02f))));
		}
	}

	TArray<FWhirl> Whirls;
	TArray<FDrain> Drains;
	TArray<FGeyser> Geysers;
	TArray<FSurfer*> GroundScratch, FoodScratch, RestedScratch;
	/** What his body does now, what it did just before, and what comes after. */
	FName Body, Was;
	TArray<FName> Next;
	int32 BodyRank = 0;
	FVector AimAt = FVector::ZeroVector, PreyFrom = FVector::ZeroVector, RoyalAt = FVector::ZeroVector;
	int32 Prey = INDEX_NONE, RoyalId = INDEX_NONE;
	float OpenIn = 0.f, PreyTime = 0.f, RoyalTime = 0.f, WasHealth = 0.f, Clock = 0.f;
	double StirUntil = 0;
	bool bAim = false, bHeld = false, bRight = false, bRoyal = false, bGone = false;
};

TSharedPtr<FTowerAct> MakeGurgle(ATowerActor& Tower) { return MakeShared<FGurgleAct>(Tower); }
