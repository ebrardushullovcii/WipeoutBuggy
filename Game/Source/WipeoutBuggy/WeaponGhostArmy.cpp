#include "FxField.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "WeaponMerge.h"
#include "WeaponStage.h"

/**
 * Ghost army: ghost cars and roof tower. The ghosts of your buggy are baby buggies: six haunted prams follow the car, each with a giant baby of one of your towers. BOO! And then HOO.
 * Round effect, the Babysitter: the six climb on top of each other under one quilt and stand guard where the car isn't, and the car's weapons fire out of the sleeve as well.
 */
class FGhostArmyAct : public FMergeAct
{
	static constexpr int32 Six = 6;
	struct FPram { FVector At = FVector::ZeroVector; float Yaw = 0; double Boo = -100; FName Baby = "Baby_Riptide"; FPropMemo Memo, Kid; };
	/** One BOO on its way. */
	struct FBoo { FShot W; int32 Pram = 0; double When = 0; };
	/** A pacifier in the air. Only for show, the BOO does the damage. */
	struct FDummy { FVector From = FVector::ZeroVector, To = FVector::ZeroVector; float T = 0; FPropMemo Memo; };
	FPram Prams[Six];
	TArray<FBoo> Boos;
	TArray<FDummy> Dummies;
	FSouls Souls;
	/** Where the car drove, newest last, one point per half a metre. */
	TArray<FVector> Track;
	float Rolled = 0, Size = 0.55f;
	double Came = -1, Left = -100, NextWord = 0, NextNap = 0, NextLook = 0;

	/** The grown-up. Rose is below 0 while there is none. */
	struct FSitter { double Rose = -1, NextHit = 0; FVector At = FVector::ZeroVector; float Yaw = 0, Aim = 0; bool bFell = false, bBoo = false, bBurst = false; FPropMemo Memo, Word; };
	FSitter Big;
	double NextRise = -1;

	static constexpr float Point = 50.f, First = 750.f, Apart = 650.f;
	/** The pacifier leaves on frame 5 and BOO is on 6. The six start 3 frames apart. */
	static constexpr float BooAt = 5.f / 30.f, BooApart = 0.1f, Flies = 0.25f;
	/** The clips of the grown-up in seconds: stands up, cries with the BOO in it, and falls apart. */
	static constexpr float Rises = 1.2f, BigBoo = 0.4f, Cries = 1.8f, Bursts = 40.f / 30.f, FirstRise = 6.f;

public:
	virtual TArray<FName> Pieces() const override
	{
		return { "GhostPram_1", "GhostPram_2", "GhostPram_3", "GhostPram_4", "GhostPram_5", "GhostPram_6", "Pacifier", "BooHoo", "GrownUp",
			"Baby_Riptide", "Baby_BrainFreeze", "Baby_Gusto", "Baby_Livewire", "Baby_BigPhony", "Baby_Kicker", "Baby_Glare", "Baby_Gurgle" };
	}
	virtual FPartClips Part() const override { return { TEXT("NightShift_Rock"), TEXT("NightShift_Panic"), 1.f }; }
	virtual void Clear() override
	{
		FMergeAct::Clear();
		Boos.Reset(); Dummies.Reset(); Souls.List.Reset(); Track.Reset();
		Came = -1; Left = -100; NextWord = NextNap = NextLook = 0;
		Big = FSitter(); NextRise = -1;
		FSecondPlace::Now.Reset();
	}

	virtual bool Fire(const FShot& W) override
	{
		if (Came < 0.0 || Now() - Came < 0.6 || Track.IsEmpty()) return false; // not here yet, or all in one quilt
		Size = W.Look;
		bool bAnybody = Always();
		for (int32 i = 0; i < Six && !bAnybody; ++i) bAnybody = Near(Prams[i].At, W.Radius, W).Num() > 0;
		if (!bAnybody) return false;
		int32 Closest = 0;
		for (int32 i = 0; i < Six; ++i)
		{
			if (FVector::Dist(Prams[i].At, CarAt()) < FVector::Dist(Prams[Closest].At, CarAt())) Closest = i;
			// More babies than prams, from the Count effects: then some cry twice.
			const int32 Times = W.Count / Six + (i < W.Count % Six ? 1 : 0);
			for (int32 n = 0; n < Times; ++n) Boos.Add({ W, i, Now() + BooApart * i + BooAt + 0.05 * n });
			Prams[i].Boo = Now() + BooApart * i;
		}
		Say("army_boohoo", Prams[Closest].At);
		return true;
	}

	virtual void Move(float Dt) override
	{
		const double T = Now();
		const bool bHave = Level() > 0 && Car();
		if (bHave) { Follow(Dt); Size = Shot().Look; }
		if (T >= NextLook) { NextLook = T + 1.5; TakeAfter(); }

		const bool bWant = bHave && Big.Rose < 0.0;
		if (bWant && Came < 0.0) { Came = T; Say("army_start", CarAt()); }
		else if (!bWant && Came >= 0.0) { Came = -1.0; Left = T; if (Big.Rose < 0.0) Say("army_end", Prams[0].At); }
		if (Came >= 0.0) Hum("army_march_loop", Prams[0].At);
		if (bHave && T >= NextNap) { if (NextNap > 0.0) Say("army_nightshift", CarAt()); NextNap = T + Dice().FRandRange(18.f, 30.f); }

		for (FDummy& D : Dummies) D.T += Dt;
		Souls.Move(Dt);
		Dummies.RemoveAll([](const FDummy& D) { return D.T >= Flies; });
		for (int32 k = 0; k < Boos.Num(); ++k)
		{
			if (T < Boos[k].When) continue;
			// A copy, because a hit can end the round and clear the list.
			const FBoo B = Boos[k];
			Boos.RemoveAt(k--);
			if (!Cry(B)) return;
		}
		Sit(Dt);
	}

	virtual void Draw() override
	{
		const double T = Now();
		const bool bHere = Came >= 0.0;
		const float Gone = float(T - Left), Age = float(T - Came);
		static const FName Names[Six] = { "GhostPram_1", "GhostPram_2", "GhostPram_3", "GhostPram_4", "GhostPram_5", "GhostPram_6" };
		if (bHere || Gone < ClipSeconds(Names[0], "Ghost_Vanish"))
			for (int32 i = 0; i < Six; ++i)
			{
				FPram& P = Prams[i];
				FName Clip = "Ghost_March";
				float Time = Rolled / 480.f + 0.13f * i; // the wheels turn once per clip, that's about 4.8 m
				if (!bHere) { Clip = "Ghost_Vanish"; Time = Gone; }
				else if (Age < ClipSeconds(Names[i], "Ghost_Appear")) { Clip = "Ghost_Appear"; Time = Age; }
				else if (const float Ago = float(T - P.Boo); Ago >= 0.f && Ago < 0.6f) { Clip = "Ghost_BooHoo"; Time = Ago; }
				const FTransform At(OnSlope(P.At, P.Yaw), P.At, FVector(Size));
				Put(Names[i], At, Clip, Time, &P.Memo);
				if (!bHere && Gone > 4.f / 30.f) continue; // nobody home
				Put(P.Baby, FTransform(FQuat::Identity, FVector::ZeroVector, FVector(BabySize)) * Seat(Names[i], Clip, Time) * At, "Baby_Suck", FMath::Fmod(Clock() + 0.4f * i, FMath::Max(ClipSeconds(P.Baby, "Baby_Suck"), 0.1f)), &P.Kid);
			}
		for (FDummy& D : Dummies)
		{
			const float U = D.T / Flies;
			Put("Pacifier", FTransform(FRotator(U * 720.f, YawAlong(D.To - D.From), 0), FMath::Lerp(D.From, D.To, double(U)) + Skyward(120.f * U * (1.f - U)), FVector(Size * 1.4f)), NAME_None, 0.f, &D.Memo);
		}
		DrawSitter();
		Souls.Draw(Fx(), CarAt(), 1.7f, FLinearColor(0.2f, 0.85f, 1.f), FLinearColor(0.6f, 0.4f, 1.f));
	}

private:
	static constexpr float BabySize = 7.3f;
	/** Only the place of the seat, because the baby always sits upright. */
	FTransform Seat(FName Pram, FName Clip, float Time) const { return FTransform(Spot(Pram, "seat", Clip, Time).GetLocation()); }

	/** Six prams on the car's old track, a pram's length apart. */
	void Follow(float Dt)
	{
		const FVector C = OnFloor(CarFlat(), CarAt().Z);
		const int32 Longest = FMath::CeilToInt((First + Apart * Six) / Point) + 4;
		// At the start, and when the car is put somewhere else, they line up behind it.
		if (Track.IsEmpty() || FVector::Dist2D(Track.Last(), C) > 1500.)
		{
			Track.Reset();
			const FVector Back = -Ahead();
			for (int32 i = Longest; i >= 0; --i) { const FVector P = C + Back * (Point * i); Track.Add(OnFloor(FVector2f(P.X, P.Y), C.Z)); }
		}
		const float Way = FVector::Dist2D(Track.Last(), C);
		if (Way >= Point)
		{
			const FVector From = Track.Last();
			const int32 N = FMath::FloorToInt(Way / Point);
			for (int32 i = 1; i <= N; ++i) Track.Add(FMath::Lerp(From, C, double(i * Point / Way)));
			if (Track.Num() > Longest) Track.RemoveAt(0, Track.Num() - Longest);
			Rolled = FMath::Fmod(Rolled + N * Point, 480000.f);
		}
		const float Rest = FVector::Dist2D(Track.Last(), C);
		for (int32 i = 0; i < Six; ++i)
		{
			const float Back = FMath::Max((First + Apart * i) * FMath::Lerp(0.75f, 1.f, FMath::Min(Size, 1.f)) - Rest, 0.f) / Point;
			const int32 At = FMath::Clamp(Track.Num() - 2 - FMath::FloorToInt(Back), 0, Track.Num() - 2);
			const FVector A = Track[At], B = Track[At + 1];
			Prams[i].At = FMath::Lerp(B, A, double(FMath::Frac(Back)));
			// Looks along a longer piece of the track, so it doesn't twitch.
			const FVector Trail = Track[FMath::Min(At + 4, Track.Num() - 1)] - Track[FMath::Max(At - 3, 0)];
			if (Trail.Size2D() > 10.) Prams[i].Yaw += FMath::FindDeltaAngleDegrees(Prams[i].Yaw, YawAlong(Trail)) * FMath::Min(Dt * 10.f, 1.f);
		}
	}

	/** The babies are those of the player's own towers, the best ones first. Without towers it is one of each. */
	void TakeAfter()
	{
		static const TPair<const TCHAR*, FName> Kinds[] = {
			{ TEXT("WaterCannon"), "Baby_Riptide" }, { TEXT("Freezer"), "Baby_BrainFreeze" }, { TEXT("GiantFan"), "Baby_Gusto" }, { TEXT("LightningTower"), "Baby_Livewire" },
			{ TEXT("Decoy"), "Baby_BigPhony" }, { TEXT("RampTower"), "Baby_Kicker" }, { TEXT("Lighthouse"), "Baby_Glare" }, { TEXT("Whirlpool"), "Baby_Gurgle" } };
		struct FMine { FName Baby; int32 Tier = 0; };
		TArray<FMine> Mine;
		for (const TObjectPtr<ATowerActor>& X : Round().AllTowers())
		{
			if (!X || !X->Info) continue;
			for (const TPair<const TCHAR*, FName>& K : Kinds)
			{
				if (X->Info->Name != K.Key) continue;
				const int32 Tier = X->Tier[0] + X->Tier[1];
				if (FMine* Has = Mine.FindByPredicate([&K](const FMine& M) { return M.Baby == K.Value; })) Has->Tier = FMath::Max(Has->Tier, Tier);
				else Mine.Add({ K.Value, Tier });
			}
		}
		Mine.StableSort([](const FMine& A, const FMine& B) { return A.Tier > B.Tier; });
		for (int32 i = 0; i < Six; ++i) Prams[i].Baby = Mine.Num() ? Mine[i % Mine.Num()].Baby : Kinds[i].Value;
	}

	/** One pram cries, and everybody around it has had enough. False if that ended the round. */
	bool Cry(const FBoo& B)
	{
		const FVector At = Prams[B.Pram].At;
		const AArsenal::FNearList Heard = Near(At, B.W.Radius, B.W);
		if (const FSurfer* S = Any(Heard); S && Dummies.Num() < 8) { FDummy D; D.From = At + Skyward(150.f * Size); D.To = S->Pos + Skyward(110); Dummies.Add(MoveTemp(D)); }
		if (Now() >= NextWord)
		{
			NextWord = Now() + 1.2;
			Word(At, B.W.Radius / 1600.f);
			Fx().Ring(At, B.W.Radius, Sea, 0.3f);
		}
		// The prams roll behind the camera. What flies to the car shows the driver how many of them cry.
		for (int32 k = 0; k < FMath::Min(Heard.Num(), 3); ++k) Souls.Add(Heard[k]->Pos + Skyward(110));
		const int32 Serial = Round().Serial;
		for (FSurfer* S : Heard)
		{
			FBlow Blow; Blow.End = ESurferClip::Loud;
			Blow.Kick = (S->Pos - At).GetSafeNormal2D() * Dice().FRandRange(400.f, 800.f) + Skyward(Dice().FRandRange(500.f, 850.f));
			Strike(*S, B.W.Damage, B.W, Blow);
			if (Round().Serial != Serial || Round().IsOver()) return false;
		}
		return true;
	}

	/** BOO-HOO in big letters, facing the camera. */
	void Word(const FVector& At, float Scale) const
	{
		const float Yaw = Car() ? YawAlong(Car()->CameraPlace().GetLocation() - At) : 0.f;
		Show("BooHoo", "BooHoo_Pop", FTransform(FPropArt::Facing(Yaw), At, FVector(Scale)), ClipSeconds("BooHoo", "BooHoo_Pop"), 0.1f);
	}

	// ---- the round effect: the Babysitter

	void Sit(float Dt)
	{
		const double T = Now();
		const bool bAsked = AskedFor();
		if (Big.Rose < 0.0)
		{
			FSecondPlace::Now.Reset();
			if (!EffectOn()) { NextRise = -1.0; return; }
			if (NextRise < 0.0) NextRise = T + FirstRise;
			if (!Car() || !Fighting() || (T < NextRise && !bAsked)) return;
			FVector Where;
			if (!Post(Where)) { NextRise = T + 1.0; return; }
			Big = FSitter();
			Big.Rose = T; Big.At = Where; Big.NextHit = T + Rises;
			Big.Yaw = YawAlong(Car()->CameraPlace().GetLocation() - Where);
			NextRise = T + FMath::Max(Effect(TEXT("Every")), Effect(TEXT("StandSeconds")) + Cries + Bursts + 1.f);
			Say("sitter_rises", Where);
			return;
		}
		if (Round().IsOver() || !EffectOn()) { Big = FSitter(); NextRise = -1.0; FSecondPlace::Now.Reset(); Track.Reset(); return; }
		const float A = float(T - Big.Rose), Stands = FMath::Max(Effect(TEXT("StandSeconds")), Rises), Falls = A - Stands;
		if (Falls >= Cries + Bursts)
		{
			// The prams line up behind the car again.
			Big.Rose = -1.0; Track.Reset();
			return;
		}
		if (Falls < 0.f)
		{
			Hum("sitter_loop", Big.At);
			// It turns its faces to the camera and shuffles towards the thickest crowd, with great dignity.
			if (Car()) Big.Yaw += FMath::FindDeltaAngleDegrees(Big.Yaw, YawAlong(Car()->CameraPlace().GetLocation() - Big.At)) * FMath::Min(Dt, 1.f);
			if (const FSurfer* S = Choose(Near(Big.At, Far(TEXT("BooRadius")), Shot()), 6, [&](const FSurfer& O) { return 10000.f - float(FVector::Dist2D(O.Pos, Big.At)); })) Big.Aim = YawAlong(S->Pos - Big.At);
			if (A >= Rises)
			{
				// All other weapons fire from here as well, see Elsewhere in the arsenal.
				const FVector Sleeve = Spot("GrownUp", "shot", "GrownUp_March", MarchTime(A)).GetLocation();
				FSecondPlace::Now = FTransform(FRotator(0, Big.Aim, 0), Big.At + Skyward(Sleeve.IsNearlyZero() ? 900.f : float(Sleeve.Z)));
				FSecondPlace::DamageShare = Effect(TEXT("WeaponShare"));
			}
			if (T >= Big.NextHit)
			{
				Big.NextHit = T + FMath::Max(Effect(TEXT("BabyEvery")), 0.1f);
				Hurt(Far(TEXT("BabyRadius")), Effect(TEXT("BabyDamage")));
			}
			return;
		}
		FSecondPlace::Now.Reset();
		if (!Big.bFell) { Big.bFell = true; Say("sitter_falls", Big.At); Shake(Big.At, 0.2f); }
		if (!Big.bBoo && Falls >= BigBoo)
		{
			Big.bBoo = true;
			const float Reach = Far(TEXT("BooRadius"));
			Fx().Ring(Big.At, Reach, Sea, 0.6f);
			Shake(Big.At, 0.5f);
			for (FSurfer* S : Near(Big.At, Reach, Shot()))
			{
				if (S->Info->bBoss || S->Info->bFlies) continue;
				// Back the way they came. The dizziness starts when they have stopped sliding.
				Crowd().Push(*S, Effect(TEXT("BooMetres")), FVector2f::ZeroVector);
				const int32 Id = S->Id;
				const float Sec = Effect(TEXT("BooSeconds"));
				After(SlideSeconds(Effect(TEXT("BooMetres")) * S->Info->PushTaken), [this, Id, Sec] { if (FSurfer* V = Who(Id)) Daze(*V, Sec); });
			}
		}
		if (!Big.bBurst && Falls >= Cries + 14.f / 30.f)
		{
			Big.bBurst = true;
			Fx().Confetti(Big.At + Skyward(900), 30);
			Fx().Burst(Big.At + Skyward(500), 18, 1.4f, Froth, Sea, 0.4f);
		}
	}

	/** ACrowd::Push brakes with 15 m/s², so this is how long somebody slides. */
	static float SlideSeconds(float Metres) { return FMath::Sqrt(2.f * FMath::Max(Metres, 0.f) / 15.f); }

	void Hurt(float Reach, float Damage)
	{
		const FShot W = Shot();
		const FVector At = Big.At;
		const int32 Serial = Round().Serial;
		for (FSurfer* S : Near(At, Reach, W))
		{
			FBlow Blow; Blow.End = ESurferClip::Loud;
			Blow.Kick = (S->Pos - At).GetSafeNormal2D() * 600. + Skyward(Dice().FRandRange(500.f, 900.f));
			Wound(*S, Damage, W, Blow);
			if (Round().Serial != Serial || Round().IsOver()) return;
		}
		Fx().Ring(At, Reach, Froth, 0.3f);
	}

	/** Where somebody has to look after things. */
	bool Post(FVector& Out) const
	{
		const FVector C = CarAt(), Tank = TankAt();
		const float Away = Far(TEXT("AwayMetres"));
		const FSurfer* To = nullptr;
		for (const FSurfer& S : Crowd().Surfers)
		{
			if (!ACrowd::IsFoe(S) || FVector::Dist2D(S.Pos, C) < Away) continue;
			// A boss first, and then whoever is closest to the tank.
			const bool bBoss = S.Info->bBoss, bHas = To && To->Info->bBoss;
			if (!To || (bBoss && !bHas) || (bBoss == bHas && FVector::Dist2D(S.Pos, Tank) < FVector::Dist2D(To->Pos, Tank))) To = &S;
		}
		if (To) return Flat(Lead(*To, Rises), 0.f, Out);
		return Flat(Tank + (Tank - C).GetSafeNormal2D() * FarSide, 0.f, Out);
	}
	/** 45 m from the tank if nobody is there, from docs/merge-effects.md. */
	static constexpr float FarSide = 4500.f;
	/** Half as wide as the hem, and how far from towers and the tank. */
	static constexpr float Hem = 700.f, Free = 1300.f;

	/** The next place around there where a hem of 15 m lies flat. */
	bool Flat(const FVector& Mid, float From, FVector& Out) const
	{
		float Least = MAX_flt;
		for (int32 Ring = 0; Ring < 4; ++Ring)
			for (int32 i = 0; i < (Ring ? 10 : 1); ++i)
			{
				const FVector P = Mid + Toward(From + i * 36.f + Ring * 13.f) * (Ring * 600.f);
				const FVector At = OnFloor(FVector2f(P.X, P.Y), Mid.Z);
				float Bad = FMath::Abs(float(At.Z - Mid.Z)) * 0.3f + Ring * 40.f;
				for (int32 k = 0; k < 6; ++k) { const FVector Q = At + Toward(k * 60.f) * Hem; Bad = FMath::Max(Bad, FMath::Abs(Floor(FVector2f(Q.X, Q.Y), At.Z) - float(At.Z))); }
				if (FVector::Dist2D(At, TankAt()) < Free + 400.f) Bad += 2000.f;
				for (const TObjectPtr<ATowerActor>& X : Round().AllTowers()) if (X && FVector::Dist2D(At, X->GetActorLocation()) < Free) Bad += 1000.f;
				if (Bad < Least) { Least = Bad; Out = At; }
				if (Bad < 120.f) return true;
			}
		return Least < 900.f;
	}

	static float MarchTime(float A) { return (A - Rises) * 0.8f; }

	void DrawSitter()
	{
		if (Big.Rose < 0.0) return;
		const float A = float(Now() - Big.Rose), Falls = A - FMath::Max(Effect(TEXT("StandSeconds")), Rises);
		const FTransform At(FPropArt::Facing(Big.Yaw), Big.At);
		if (Falls >= Cries) Put("GrownUp", At, "GrownUp_Burst", FMath::Min(Falls - Cries, Bursts), &Big.Memo, FMath::Clamp((Cries + Bursts - Falls) * 5.f, 0.f, 1.f));
		else if (Falls >= 0.f) Put("GrownUp", At, "GrownUp_BooHoo", Falls, &Big.Memo);
		else if (A < Rises) Put("GrownUp", At, "GrownUp_Appear", A, &Big.Memo);
		else Put("GrownUp", At, "GrownUp_March", MarchTime(A), &Big.Memo);
		if (Falls < 0.f || Falls >= Cries) return;
		// The words at 0.4 of their speed, so that they last as long as the crying.
		Put("BooHoo", FTransform(FPropArt::Facing(Big.Yaw), Big.At + Toward(Big.Yaw) * 900., FVector(1.35f)), "BooHoo_Pop", Falls * 0.4f, &Big.Word);
	}
};

static TWeaponAct<FGhostArmyAct> GhostArmy(TEXT("GhostArmy"), TEXT("Prams"));
static FMergeEffect Babysitter(TEXT("GhostArmy"), TEXT("a grown-up guards the other side"));
