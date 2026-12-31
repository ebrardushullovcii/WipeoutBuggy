#include "WeaponLightningLink.h"
#include "FxField.h"
#include "DrivingEffects.h"
#include "GameSettings.h"
#include "MergedTowers.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "TunePanel.h"
#include "WeaponCarPart.h"

/**
 * Lightning link. A cat full of static electricity, wired to the nearest towers. Whoever walks into the wire gets a shock.
 * It has to be clear that this is the car's own weapon: the lightning starts at her with sparks, a flash runs from her to the tower with every shock,
 * and a bolt jumps to everybody who is hit. The balloon on her fur and the one at the paw on the tower have the same color, the lightning is always yellow.
 *
 * Mini evolution, Static Cling: she puffs up into a ball of fur, and the wire is a washing line. Whoever walks into it is bitten by a peg and hangs there
 * like a sock from the dryer. When the wire breaks, they all drop, one after the other. Bosses and flyers only get the shock.
 */
class FLinkAct : public FCarPartAct
{
	/** One wire. The color stays as long as the tower stays linked. Gone is when it let go, or below 0. */
	struct FLink { int32 Tower = 0, Color = 0; double Born = 0, Gone = -1; /** The place it holds on to: the tower, or the nearer half of a merged one. */ FVector Foot = FVector::ZeroVector; int32 Half = 0; FVector From = FVector::ZeroVector, To = FVector::ZeroVector; TArray<FPropMemo> Wire; FPropMemo Paw, Balloon, Sock, Mice[16]; };
	/** Somebody on the line. U is where, from 0 at the cat to 1 at the tower. Let is when the peg opens, or below 0. */
	struct FHang
	{
		int32 Id = 0, Tower = 0, Color = 0;
		float U = 0, Phase = 0, Yaw = 0, Fall = 0;
		double Born = 0, Let = -1;
		FShot W;
		FVector From = FVector::ZeroVector, Hook = FVector::ZeroVector;
		bool bHeavy = false, bLoose = false;
		FPropMemo Memo;
	};
	struct FTouch { FSurfer* S; int32 Tower; float U; };
	/** A bolt from the wire to somebody it hit. */
	struct FStrike { FVector From = FVector::ZeroVector, To = FVector::ZeroVector; double Until = 0; int32 Seed = 0; };
	/** Where the two towers stand in the model of a merged one, in cm. */
	struct FHalves { FName Merged; float Place[2] = { 0.f, 0.f }; };
	TArray<FStrike> Strikes;
	TArray<FHalves> Models;
	double LastShock = -100.0;
	TArray<FHang> Hangs;
	TArray<FLink> Links;
	FPropMemo Body, Balloons[4];
	double NextMeow = 0;
	/** The paw sits on the tower's wall, this far from its middle and this high. The wire ends a bit in front of it. */
	static constexpr float Wall = 240.f, High = 260.f, Wrist = 60.f;
	static constexpr float MouseSpeed = 1200.f, MouseGap = 800.f;
	/** The flash of a shock runs from the cat to the tower this fast. The strikes at surfers last this long, and never more of them at once. */
	static constexpr float FlashSpeed = 9000.f, FlashLong = 500.f, StrikeSeconds = 0.18f;
	static constexpr int32 MostStrikes = 10;
	/** The other half of a merged tower only takes over once it is this much nearer. */
	static constexpr float HalfNearer = 300.f;
	/** The washing line: the paw holds on higher up, or heads would scrape over the ground. Pegs hang this far apart, and bite this far below the line at size 1. */
	static constexpr float HighLine = 540.f, Sag = 30.f, HeavySag = 75.f, Gap = 130.f, Bite = 102.f, Bites = 0.25f, Opens = 0.083f;
	static constexpr int32 LongestLine = 7; // pieces. A long line has longer pieces, not more
	static constexpr ESurferClip ToeClip = WeaponClips::ClingToe<ESurferClip>(), ShortsClip = WeaponClips::ClingShorts<ESurferClip>(), PlopClip = WeaponClips::Plop<ESurferClip>();

public:
	/** The numbers of the mini evolution. A row in data/weapon_evolution_stats.csv wins, and the F1 page wins over that. */
	static inline FTrickNumber HangSeconds = FTrickNumber(TEXT("HangSeconds"), 5.8f); // so long they hang, the fall comes after
	static inline FTrickNumber HangDamage = FTrickNumber(TEXT("HangDamage"), 0.3f); // each shock while they hang, as a share of Damage. They can't get away from it
	static inline FTrickNumber DropDamage = FTrickNumber(TEXT("DropDamage"), 1.f); // when they hit the ground, as a share of Damage
	static inline FTrickNumber HangsPerLink = FTrickNumber(TEXT("HangsPerLink"), 6.f);
	static inline FTrickNumber HangsAtOnce = FTrickNumber(TEXT("HangsAtOnce"), 14.f); // with the lines and everything on them that makes about 60 pieces
	/** From the F1 menu. */
	static inline bool bDropNow = false;

	virtual TArray<FName> Pieces() const override
	{
		return { "Cat_Body", "Cat_Balloon_1", "Cat_Balloon_2", "Cat_Balloon_3", "Cat_Balloon_4", "Bolt_1", "Bolt_2", "Bolt_3", "Bolt_4", "Link_Paw", "Paw_Balloon_1", "Paw_Balloon_2", "Paw_Balloon_3", "Paw_Balloon_4", "Spark_Mouse",
			"Fluff_Body", "Fluff_Balloon_1", "Fluff_Balloon_2", "Fluff_Balloon_3", "Fluff_Balloon_4", "ClingLine_1", "ClingLine_2", "ClingLine_3", "ClingLine_4", "ClingPeg_1", "ClingPeg_2", "ClingPeg_3", "ClingPeg_4", "OddSock" };
	}
	virtual void ForgetTower(int32 Index) override
	{
		Links.RemoveAll([Index](const FLink& K) { return K.Tower == Index; });
		for (FLink& K : Links) if (K.Tower > Index) --K.Tower;
		// MoveHangs releases a peg with no wire. Never transfer it to the next tower.
		for (FHang& H : Hangs)
		{
			if (H.Tower == Index) H.Tower = INDEX_NONE;
			else if (H.Tower > Index) --H.Tower;
		}
		FLinkLook::Feet.Reset();
		for (const FLink& K : Links) if (K.Gone < 0.0) FLinkLook::Feet.Add(K.Foot);
	}

	virtual void Clear() override { Links.Reset(); Hangs.Reset(); Strikes.Reset(); Models.Reset(); NextMeow = 0; LastShock = -100.0; FLinkLook::Feet.Reset(); }

	virtual bool Fire(const FShot& W) override
	{
		if (IsOn() && !W.bEvolved) return FireEvolved(FTricks::Stronger(W));
		const TArray<FTouch> Hit = Touching(W);
		if (Hit.IsEmpty()) return Always() && Links.Num() > 0;
		Shock(Hit, W);
		return true;
	}

	/** The shock as before, and who survives it sticks. Those who hang there already get a small one every time, because they can't get away. */
	virtual bool FireEvolved(const FShot& W) override
	{
		TArray<FTouch> Hit = Touching(W);
		Hit.RemoveAll([this](const FTouch& X) { return Hanging(X.S->Id); });
		TArray<int32> Up;
		for (const FHang& H : Hangs) if (H.Id && H.Let < 0.0) Up.Add(H.Id);
		if (Hit.IsEmpty() && Up.IsEmpty()) return Always() && Links.Num() > 0;
		if (Hit.Num())
		{
			Shock(Hit, W);
			for (const FTouch& X : Hit) if (!X.S->bDead) Hang(*X.S, X, W);
		}
		const float Damage = W.Damage * Tuned(HangDamage);
		for (const int32 Id : Up)
		{
			FSurfer* S = Who(Id);
			if (!S) continue;
			// They hang by a foot. If this one beats them, they fly off from where their body is.
			const FVector Foot = S->Pos;
			S->Pos.Z -= 170.;
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.bAlone = true;
			Blow.Kick = FVector(Dice().FRandRange(-300.f, 300.f), Dice().FRandRange(-300.f, 300.f), 450.);
			Wound(*S, Damage, W, Blow);
			if (!S->bDead) S->Pos = Foot;
		}
		return true;
	}

private:
	/** Everybody at a wire, once, even if two of them cross right there. */
	TArray<FTouch> Touching(const FShot& W) const
	{
		TArray<FTouch> Hit;
		const FVector P = CarAt();
		const FVector2f A(P.X, P.Y);
		for (const FLink& K : Links)
		{
			const ATowerActor* T = K.Gone < 0.0 ? Round().Tower(K.Tower) : nullptr;
			if (!T) continue;
			const FVector E = K.Foot;
			const FVector2f B(E.X, E.Y), Way = B - A;
			for (FSurfer* S : Near((A + B) * 0.5f, Way.Size() * 0.5f + W.Radius, W))
			{
				const float U = FMath::Clamp(((S->Flat() - A) | Way) / FMath::Max(Way.SizeSquared(), 1.f), 0.f, 1.f);
				if (FVector2f::Distance(S->Flat(), A + Way * U) > W.Radius) continue;
				if (!Crowd().InAir(*S) && FMath::Abs(S->Pos.Z - FMath::Lerp(P.Z, E.Z, (double)U)) > 600.) continue; // the wire passes over the gorge, not through it
				if (!Hit.ContainsByPredicate([S](const FTouch& X) { return X.S == S; })) Hit.Add({ S, K.Tower, U });
			}
		}
		return Hit;
	}

	void Shock(const TArray<FTouch>& Hit, const FShot& W)
	{
		LastShock = Now();
		if (!W.bEvolved) Say("link_zap", Hit[0].S->Pos); // with pegs on the line it is the peg that bites
		int32 Seen = 0;
		for (const FTouch& X : Hit)
		{
			FSurfer* S = X.S;
			const FVector At = S->Pos;
			if (++Seen <= 8) Fx().Burst(At + Skyward(110), 4, 0.7f, Sun, Froth, 2.5f, 500.f);
			if (const FLink* K = Find(X.Tower); K && Strikes.Num() < MostStrikes) Strikes.Add({ LineAt(*K, X.U), At + Skyward(110), Now() + StrikeSeconds, Dice().RandRange(0, 9999) });
			// Stiff as a board, straight up.
			FBlow Blow; Blow.End = ESurferClip::Blasted;
			Blow.Kick = FVector(Dice().FRandRange(-250.f, 250.f), Dice().FRandRange(-250.f, 250.f), Dice().FRandRange(800.f, 1150.f));
			Strike(*S, W.Damage, W, Blow);
		}
	}

public:

	virtual void Move(float Dt) override
	{
		if (WatchPart()) Say("cling_poof", CarAt());
		const double T = Now();
		Links.RemoveAll([&](const FLink& K) { return (K.Gone >= 0.0 && T - K.Gone > ClipSeconds("Link_Paw", "Paw_Let_Go")) || !Round().Tower(K.Tower); });
		Strikes.RemoveAll([T](const FStrike& S) { return T >= S.Until; });
		FLinkLook::Feet.Reset();
		if (!Car()) return;

		TArray<ATowerActor*> Want;
		if (const int32 L = Level(); L > 0)
		{
			const FShot W = Shot();
			// Whoever has a wire may be a little farther away. Otherwise it would let go and grab again at every wobble.
			const auto Far = [&](const ATowerActor* X)
			{
				const FLink* K = Find(X->Index);
				int32 Half = K ? K->Half : INDEX_NONE;
				return float(FVector::Dist2D(Hold(*X, Half), CarAt())) * (K && K->Gone < 0.0 ? 0.92f : 1.f);
			};
			// The halves of a merged tower are still in the list, but nobody sees them any more. The merged one stands for both.
			TArray<const ATowerActor*, TInlineAllocator<8>> Inside;
			if (FLinkLook::bMergedOnce) for (const TObjectPtr<ATowerActor>& X : Round().AllTowers())
				if (X && MergedTowers::IsMerged(*X)) for (int32 i = 0; i < 2; ++i) Inside.Add(static_cast<const FMergedAct*>(X->Character())->Part(i));
			for (const TObjectPtr<ATowerActor>& X : Round().AllTowers()) if (X && !X->IsKnockedOut() && !Inside.Contains(X.Get()) && Far(X.Get()) <= W.Reach) Want.Add(X.Get());
			Want.Sort([&](const ATowerActor& X, const ATowerActor& Y) { return Far(&X) < Far(&Y); });
			if (Want.Num() > W.Count) Want.SetNum(W.Count);
		}

		int32 On = 0;
		for (FLink& K : Links)
		{
			const bool bKeep = Want.ContainsByPredicate([&](const ATowerActor* X) { return X->Index == K.Tower; });
			if (!bKeep && K.Gone < 0.0) K.Gone = T;
			if (bKeep && K.Gone >= 0.0) { K.Gone = -1.0; K.Born = T; }
			if (K.Gone < 0.0) ++On;
		}
		for (const ATowerActor* X : Want)
		{
			if (Find(X->Index)) continue;
			FLink K;
			K.Tower = X->Index; K.Born = T; K.Color = FreeColor(); K.Half = INDEX_NONE;
			Links.Add(MoveTemp(K)); ++On;
			// Mrrow. Not at every single tower on a fast lap.
			if (T >= NextMeow) { Say("link_cat", CarAt()); NextMeow = T + 5.0; }
		}
		if (On && T >= NextMeow + 9.0) { Say("link_cat", CarAt()); NextMeow = T + 5.0; }
		for (FLink& K : Links) { Stretch(K); if (K.Gone < 0.0) FLinkLook::Feet.Add(K.Foot); }
		MoveHangs(Dt);
		if (On) Hum("link_loop", CarAt(), FMath::Pow(10.f, FMath::Min(On - 1, 6) / 20.f)); // 1 dB more for every tower
	}

	virtual void Draw() override
	{
		if (!Car()) return;
		const bool bCling = IsOn();
		const float Thick = Shot().Radius / 140.f * FMath::Min(FWeaponShow::Part(0.4f), 1.f);
		bool bLinked = false, bBalloon[4] = {};
		for (FLink& K : Links)
		{
			const int32 c = K.Color % 4;
			if (K.Gone < 0.0) bLinked = bBalloon[c] = true;
			DrawLink(K, c, Thick, bCling);
		}
		if (FLinkLook::bStrikes) for (const FStrike& S : Strikes) Jag(S.From, S.To, 5, 40.f, S.Seed + Flicker(S.Seed) * 7, false);
		for (FHang& H : Hangs) DrawPeg(H);
		if (!PartShown()) return;
		FName Clip = CatClip(bLinked, bCling);
		float Time = CatTime(Clip, bCling);
		if (bCling && SinceEvolved() < ClipSeconds("Fluff_Body", "Fluff_Puff")) { Clip = "Fluff_Puff"; Time = SinceEvolved(); } // POOF
		const FTransform At = PartNow();
		Put(bCling ? FName("Fluff_Body") : FName("Cat_Body"), At, Clip, Time, &Body);
		static const FName Thin[4] = { "Cat_Balloon_1", "Cat_Balloon_2", "Cat_Balloon_3", "Cat_Balloon_4" }, Fluffy[4] = { "Fluff_Balloon_1", "Fluff_Balloon_2", "Fluff_Balloon_3", "Fluff_Balloon_4" };
		if (!bLinked) bBalloon[0] = true; // with nobody to talk to, she still has the first one to be annoyed about
		for (int32 c = 0; c < 4; ++c) if (bBalloon[c]) Put(bCling ? Fluffy[c] : Thin[c], At, Clip, Time, &Balloons[c]);
	}

private:
	FLink* Find(int32 Tower) { return Links.FindByPredicate([Tower](const FLink& K) { return K.Tower == Tower; }); }
	/** The first color nobody has. With more than four towers they are shared. */
	int32 FreeColor() const
	{
		for (int32 c = 0; ; ++c) if (!Links.ContainsByPredicate([c](const FLink& K) { return K.Color == c; })) return c;
	}
	/** Goes up whenever this wire's lightning takes another shape: 24 times a second, however many pictures there are, and no two wires together. Slowly for whoever asked for calm. */
	int32 Flicker(int32 Of) const { return FMath::FloorToInt((Clock() + 0.37f * (Of % 8)) * (FGameSettings::Live.bCalm ? 3.f : 24.f)); }

	/** Where a wire holds on to this tower. On a merged one that's a half, the one it has or the nearer one if Half is none. */
	FVector Hold(const ATowerActor& X, int32& Half)
	{
		const FVector Foot = X.GetActorLocation();
		if (!FLinkLook::bMergedOnce || !MergedTowers::IsMerged(X)) { Half = 0; return Foot; }
		const FHalves* M = Models.FindByPredicate([&X](const FHalves& H) { return H.Merged == X.Info->Name; });
		if (!M)
		{
			FHalves New;
			New.Merged = X.Info->Name;
			if (const TOptional<FMergeInfo> Info = MergedTowers::Info(New.Merged)) for (int32 i = 0; i < 2; ++i) New.Place[i] = Info->Place[i];
			M = &Models.Add_GetRef(New);
		}
		const FTransform Here(X.GetActorRotation(), Foot);
		const FVector At[2] = { Here.TransformPosition(FVector(M->Place[0], 0, 0)), Here.TransformPosition(FVector(M->Place[1], 0, 0)) };
		const float Far[2] = { float(FVector::Dist2D(At[0], CarAt())), float(FVector::Dist2D(At[1], CarAt())) };
		if (Half < 0 || Half > 1) Half = Far[1] < Far[0] ? 1 : 0;
		else if (Far[1 - Half] + HalfNearer < Far[Half]) Half = 1 - Half;
		return At[Half];
	}

	static FName CatClip(bool bLinked, bool bCling) { return bCling ? (bLinked ? FName("Fluff_Zap") : FName("Fluff_Grumble")) : bLinked ? FName("Cat_Zap") : FName("Cat_Sulk"); }
	float CatTime(FName Clip, bool bCling) const { return FMath::Fmod(Clock(), FMath::Max(ClipSeconds(bCling ? FName("Fluff_Body") : FName("Cat_Body"), Clip), 0.1f)); }

	/** Both ends of the wire. The paw slides around the tower to stay on the car's side. */
	void Stretch(FLink& K)
	{
		const ATowerActor* X = Round().Tower(K.Tower);
		if (!X) return;
		static const FName Knots[4] = { "Link_Spot_1", "Link_Spot_2", "Link_Spot_3", "Link_Spot_4" }, Clings[4] = { "Cling_Spot_1", "Cling_Spot_2", "Cling_Spot_3", "Cling_Spot_4" };
		const bool bCling = IsOn();
		const FName Clip = CatClip(true, bCling);
		const FVector Knot = Spot(bCling ? FName("Fluff_Body") : FName("Cat_Body"), bCling ? Clings[K.Color % 4] : Knots[K.Color % 4], Clip, CatTime(Clip, bCling)).GetLocation();
		K.From = (Level() > 0 ? PartNow() : PartPlace()).TransformPosition(Knot.IsNearlyZero() ? FVector(0, 0, 60) : Knot);
		// Whoever hangs on the line would be swung across the road, so it stays at its half until they are gone.
		int32 Half = K.Half;
		FVector Foot = Hold(*X, Half);
		if (K.Half != INDEX_NONE && Half != K.Half)
		{
			if (Hangs.ContainsByPredicate([&K](const FHang& H) { return H.Tower == K.Tower; })) Foot = K.Foot;
			else { K.Half = Half; K.Born = Now(); } // lets go and shoots out again
		}
		else K.Half = Half;
		K.Foot = Foot;
		K.To = Foot + (K.From - Foot).GetSafeNormal2D() * Wall + Skyward(bCling ? HighLine : High);
	}

	void DrawLink(FLink& K, int32 c, float Thick, bool bCling)
	{
		static const FName Bolts[4] = { "Bolt_1", "Bolt_2", "Bolt_3", "Bolt_4" }, Ends[4] = { "Paw_Balloon_1", "Paw_Balloon_2", "Paw_Balloon_3", "Paw_Balloon_4" };
		const double T = Now();
		const float Age = float(T - K.Born);
		FName Clip = "Paw_Knead"; float Time = FMath::Fmod(Clock(), FMath::Max(ClipSeconds("Link_Paw", Clip), 0.1f));
		if (K.Gone >= 0.0) { Clip = "Paw_Let_Go"; Time = float(T - K.Gone); }
		else if (Age < ClipSeconds("Link_Paw", "Paw_Grab")) { Clip = "Paw_Grab"; Time = Age; }
		const FTransform Hand(FPropArt::Facing(YawAlong(K.From - K.To)), K.To, FVector(1.5));
		Put("Link_Paw", Hand, Clip, Time, &K.Paw);
		Put(Ends[c], Hand, Clip, Time, &K.Balloon);
		if (K.Gone >= 0.0) return;

		if (FLinkLook::bElectric) Spit(K);
		if (bCling)
		{
			DrawLine(K, c, Age);
			// The washing line is live, so a thin bolt winds around it.
			if (FLinkLook::bElectric && Age > 0.2f) Jag(K.From, K.To - (K.To - K.From).GetSafeNormal() * Wrist, 13, 60.f, Flicker(c) * 31 + c * 977, true, FlashAt(LineLong(K)));
			return;
		}
		// Pieces of two metres, end to end, stretched a little so that a whole number fits. The first moment it shoots out from the cat.
		const FVector Dir = (K.To - K.From).GetSafeNormal(), End = K.To - Dir * Wrist;
		const float Long = FVector::Dist(K.From, End);
		if (Long < 50.f) return;
		const int32 Count = FMath::Max(FMath::RoundToInt(Long / 200.f), 1), Shown = FMath::Clamp(FMath::CeilToInt(Count * Age / 0.15f), 1, Count);
		const FQuat Way = Along(Dir);
		const FVector Piece = (End - K.From) / Count;
		const float Whole = FMath::Max(ClipSeconds(Bolts[c], "Bolt_Crackle"), 0.05f);
		if (FLinkLook::bElectric) Crackle(K, K.From + Piece * Shown, Thick, c);
		else K.Wire.SetNum(Count);
		for (int32 i = 0; i < Shown && !FLinkLook::bElectric; ++i)
		{
			// A piece starts at its origin. Neighbours crackle at different times and lie differently, or one sees the pattern.
			const FQuat Roll(FVector::RightVector, FMath::DegreesToRadians(float((i * 137 + c * 50) % 360)));
			Put(Bolts[c], FTransform(Way * Roll, K.From + Piece * i, FVector(Thick, Long / Count / 200.f, Thick)), "Bolt_Crackle", FMath::Fmod(Clock() + 0.067f * ((i * 2 + c) % 3), Whole), &K.Wire[i]);
		}
		// To a cat every spark that runs along a wire is a mouse.
		const float Run = FMath::Fmod(Clock() * MouseSpeed, MouseGap * 16.f), Trot = FMath::Fmod(Clock(), FMath::Max(ClipSeconds("Spark_Mouse", "Mouse_Run"), 0.05f));
		for (int32 m = 0; m < 16; ++m)
		{
			const float D = FMath::Fmod(Run + m * MouseGap, MouseGap * 16.f);
			if (FWeaponShow::Extras() && D < Long && Age > 0.15f) Put("Spark_Mouse", FTransform(Way, K.From + Dir * D + Skyward(16.f * Thick), FVector(1.5)), "Mouse_Run", Trot, &K.Mice[m]);
		}
	}

	/** Deeper than the weapons' usual yellow, which turns to cream when it glows. */
	static inline const FLinearColor Volts = FLinearColor(1.f, 0.55f, 0.02f);

	/** Thinner close to the camera, so it never hides the car or somebody in front of it. Everywhere else it looks about equally thick. */
	float Thin(const FVector& At, const FVector& Eye) const { return FLinkLook::Wide * FMath::Clamp(float(FVector::Dist(At, Eye)) / 1800.f, 0.42f, 1.5f); }

	/**
	 * Real lightning from one place to another: a thin white core with many short jags of uneven length, a soft glow around it and small forks that come and go.
	 * Near the camera the jags are shorter, or one would see long straight sticks there. N is how many there are, also on a long way, so it always costs the same.
	 * Lit is the part where the flash is right now, from 0 to 1.
	 */
	void Jag(const FVector& From, const FVector& End, int32 N, float Swing, int32 Seed, bool bGlow, const FVector2f& Lit = FVector2f(-1.f, -1.f)) const
	{
		constexpr int32 MostJags = 20;
		N = FMath::Clamp(N, 2, MostJags);
		const FVector Way = End - From;
		const float Long = float(Way.Size());
		if (Long < 30.f || !Car()) return;
		const FTransform Camera = Car()->CameraPlace();
		const FVector Eye = Camera.GetLocation(), Look = Camera.GetRotation().GetForwardVector(), Side = FVector::CrossProduct(Way, FVector::UpVector).GetSafeNormal();
		FRandomStream Shape(Seed); // only looks, so never the round's own dice
		// How many jags belong where: many close to the camera, few far away, and hardly any behind it, where a wire to a tower at the car's back spends most of its way.
		constexpr int32 Steps = 32;
		float Crowded[Steps + 1], Upto[MostJags + 1];
		Crowded[0] = 0.f;
		for (int32 i = 0; i < Steps; ++i)
		{
			const FVector To = From + Way * ((i + 0.5) / Steps) - Eye;
			const float Far = float(To.Size());
			Crowded[i + 1] = Crowded[i] + ((To | Look) < Far * 0.35 ? 0.1f : 1.f) / (Far + 150.f);
		}
		float Sum = 0.f, Share[MostJags];
		for (int32 i = 0; i < N; ++i) Sum += Share[i] = Shape.FRandRange(0.35f, 1.9f);
		Upto[0] = 0.f;
		for (int32 i = 0, k = 0; i < N; ++i)
		{
			Share[i] = Share[i] / Sum + (i ? Share[i - 1] : 0.f); // from here on all shares up to this one
			const float Want = Share[i] * Crowded[Steps];
			while (k < Steps - 1 && Crowded[k + 1] < Want) ++k;
			Upto[i + 1] = FMath::Clamp((k + (Want - Crowded[k]) / (Crowded[k + 1] - Crowded[k])) / Steps, Upto[i], 1.f);
		}
		Upto[N] = 1.f;
		// The whole bolt leans one way and back, and the jags sit on top of that.
		const float Lean = Shape.FRandRange(-0.8f, 0.8f) * Swing, Light = FGameSettings::Live.bCalm ? 1.f : Shape.FRandRange(0.6f, 1.25f);
		FVector Was = From;
		for (int32 i = 1; i <= N; ++i)
		{
			const float U = Upto[i], Piece = (Upto[i] - Upto[i - 1]) * Long, Off = FMath::Min(Swing, Piece * 0.55f);
			const FVector At = i == N ? End : From + Way * double(U) + Side * (Shape.FRandRange(-1.f, 1.f) * Off + Lean * FMath::Sin(U * PI)) + Skyward(Shape.FRandRange(-0.6f, 0.8f) * Off);
			const float Slim = Thin((Was + At) * 0.5, Eye);
			const bool bFlash = U >= Lit.X && Upto[i - 1] <= Lit.Y;
			Fx().Beam(Was, At, (bFlash ? 12.f : 7.f) * Slim * Light, Froth, bFlash ? 14.f : 8.f);
			if (bGlow) Fx().LightBeam(Was, At, 34.f * Slim, Volts, 2.f * Light, 0.5f);
			// A small fork off some of the corners, gone again with the next shape.
			if (bGlow && i < N && i % 3 == 1 && Shape.FRand() < 0.7f)
				Fx().Beam(At, At + Way / Long * double(Piece * Shape.FRandRange(0.3f, 0.9f)) + Side * double(Shape.FRandRange(-0.8f, 0.8f) * Piece) + Skyward(Shape.FRandRange(-0.3f, 0.6f) * Piece), 4.f * Slim, Volts, 5.f);
			Was = At;
		}
	}

	/** Where the flash of the last shock is on a wire this long, from 0 at the car to 1 at the tower. */
	FVector2f FlashAt(float Long) const
	{
		const float Head = float(Now() - LastShock) * FlashSpeed;
		return FLinkLook::bStrikes && Head > 0.f && Head - FlashLong < Long ? FVector2f(FMath::Max(Head - FlashLong, 0.f), Head) / Long : FVector2f(-1.f, -1.f);
	}

	/** The wire itself. It hits a wider strip on higher levels. That shows in how far it swings, not in how thick it is. */
	void Crackle(const FLink& K, const FVector& End, float Thick, int32 c) const { Jag(K.From, End, 17, 60.f * Thick, Flicker(c) * 31 + c * 977, true, FlashAt(LineLong(K))); }

	/** Sparks around the balloon on the car, so one sees where the lightning comes from. */
	void Spit(const FLink& K) const
	{
		FRandomStream Shape(Flicker(K.Color) * 13 + K.Color * 59);
		const float Slim = Car() ? Thin(K.From, Car()->CameraPlace().GetLocation()) : 1.f;
		for (int32 i = 0; i < 3; ++i) Fx().Beam(K.From, K.From + Shape.VRand() * Shape.FRandRange(35.f, 80.f), 5.f * Slim, i ? Volts : Froth, 4.f);
	}

	// ---------------------------------------------------------------- the washing line
	bool Hanging(int32 Id) const { return Hangs.ContainsByPredicate([Id](const FHang& H) { return H.Id == Id; }); }
	static float LineLong(const FLink& K) { return float(FVector::Dist(K.From, K.To)) - Wrist; }

	/** A point on the line. It sags a little in the middle, and a lot where a tower breaker hangs. */
	FVector LineAt(const FLink& K, float U) const
	{
		FVector P = FMath::Lerp(K.From, K.To - (K.To - K.From).GetSafeNormal() * Wrist, (double)U);
		float Down = Sag * 4.f * U * (1.f - U);
		for (const FHang& H : Hangs)
			if (H.bHeavy && !H.bLoose && H.Tower == K.Tower) Down += HeavySag * FMath::Clamp(float(Now() - H.Born) * 3.f, 0.f, 1.f) * FMath::Max(1.f - FMath::Abs(U - H.U) * LineLong(K) / 400.f, 0.f);
		P.Z -= Down;
		return P;
	}

	/** Only these have clips for it. They hang from the point where the peg bites. Everybody else floats below the peg, more or less. */
	static bool HasClip(const FSurfer& S) { return ToeClip != ESurferClip::Num && (S.Kind == 0 || S.Info->Name == "TowerBreaker"); }
	static float PegSize(bool bHeavy) { return bHeavy ? 2.f : 1.55f; }

	/** Finds a free place on the line, up to a few metres from where they touched it, and high enough for them. False if there is none. */
	bool Hang(FSurfer& S, const FTouch& X, const FShot& W)
	{
		const FLink* K = Find(X.Tower);
		if (!K || K->Gone >= 0.0 || Hangs.Num() >= FMath::RoundToInt(Tuned(HangsAtOnce)) || S.Info->bBoss || S.Info->bFlies) return false;
		int32 On = 0;
		for (const FHang& H : Hangs) On += H.Tower == X.Tower;
		if (On >= FMath::RoundToInt(Tuned(HangsPerLink))) return false;
		const bool bHeavy = S.Info->Name == "TowerBreaker";
		const float Whole = FMath::Max(LineLong(*K), 1.f);
		for (const float Aside : { 0.f, 1.f, -1.f, 2.f, -2.f, 3.f, 4.f, 5.f })
		{
			const float U = FMath::Clamp(X.U + Aside * Gap / Whole, 0.05f, 0.95f);
			if (Hangs.ContainsByPredicate([&](const FHang& H) { return H.Tower == X.Tower && FMath::Abs(H.U - U) * Whole < Gap - 1.f; })) continue;
			const FVector P = LineAt(*K, U);
			const float Room = float(P.Z) - Floor(FVector2f(P.X, P.Y), S.Pos.Z) - Bite * PegSize(bHeavy) - (bHeavy ? HeavySag : 0.f);
			// By a foot they need more than two metres, by the shorts only one. The breaker has just the one way, and so has everybody without a clip for it.
			const bool bOneWay = bHeavy || !HasClip(S), bToe = Room > 215.f && (bOneWay || Dice().FRand() < 0.6f);
			if (!bToe && (bOneWay || Room < 110.f)) continue;
			if (!Grab(S, LongestHold, HasClip(S) ? (bToe ? ToeClip : ShortsClip) : ESurferClip::Bubble)) return false;
			FHang H;
			H.Id = S.Id; H.Tower = X.Tower; H.Color = K->Color % 4; H.U = U; H.W = W; H.Born = Now(); H.From = S.Pos; H.Hook = P;
			H.bHeavy = bHeavy; H.Yaw = S.Yaw; H.Phase = Dice().FRandRange(0.f, 2.f);
			Hangs.Add(MoveTemp(H));
			Say("cling_peg", P);
			return true;
		}
		return false;
	}

	/** What the peg does right now. */
	FName PegClip(const FHang& H, float& Time) const
	{
		static const FName Piece = "ClingPeg_1";
		const double T = Now();
		if (H.Let >= 0.0 && T >= H.Let) { Time = float(T - H.Let); return "Peg_Let_Go"; }
		if (const float Age = float(T - H.Born); Age < ClipSeconds(Piece, "Peg_Snap")) { Time = Age; return "Peg_Snap"; }
		Time = FMath::Fmod(Clock() + H.Phase, FMath::Max(ClipSeconds(Piece, "Peg_Hold"), 0.1f));
		return "Peg_Hold";
	}
	/** They are proud of what they caught, and show you their faces. */
	FTransform PegNow(const FHang& H) const { return FTransform(FPropArt::Facing(YawAlong(Car()->CameraPlace().GetLocation() - H.Hook)), H.Hook, FVector(PegSize(H.bHeavy))); }

	void MoveHangs(float Dt)
	{
		const double T = Now(), Crowds = Crowd().Clock();
		const float Most = FMath::Min(Tuned(HangSeconds), 5.8f);
		if (bDropNow) { for (FHang& H : Hangs) if (H.Let < 0.0) H.Let = T + H.U * 0.5; bDropNow = false; }
		for (int32 k = 0; k < Hangs.Num(); ++k)
		{
			FHang& H = Hangs[k];
			const FLink* K = Find(H.Tower);
			if (K && K->Gone < 0.0) H.Hook = LineAt(*K, H.U);
			FSurfer* S = H.Id ? Who(H.Id) : nullptr;
			if (S && S->Mood != ESurferMood::Held) S = nullptr;
			if (!S) { H.Id = 0; if (H.Let < 0.0) H.Let = T; } // beaten, or somebody else has them now
			// The wire broke, or it takes too long: one after the other, along the line.
			if (H.Let < 0.0 && (!K || K->Gone >= 0.0 || !IsOn())) H.Let = T + FMath::Min(0.05f * H.U * (K ? LineLong(*K) : 1000.f) / Gap, 0.8f);
			if (H.Let < 0.0 && T - H.Born > Most) H.Let = T;
			if (!S)
			{
				if (T - H.Let > ClipSeconds("ClingPeg_1", "Peg_Let_Go")) Hangs.RemoveAt(k--);
				continue;
			}
			S->Vel = FVector::ZeroVector;
			const bool bClip = HasClip(*S);
			if (H.Let < 0.0 || T < H.Let + Opens)
			{
				float Time = 0.f; const FName Clip = PegClip(H, Time);
				FVector Grip = Spot("ClingPeg_1", "Peg_Grip", Clip, Time).GetLocation();
				if (Grip.IsNearlyZero() || Grip.Z > 0.) Grip = FVector(0, 0, -Bite);
				Grip = PegNow(H).TransformPosition(Grip) - Skyward(bClip ? 0.f : 190.f * S->Size);
				// Snatched off the ground in a blink.
				S->Pos = FMath::Lerp(H.From, Grip, (double)Eased(float(T - H.Born) / Bites));
				S->Yaw = H.Yaw + 14.f * FMath::Sin(Clock() * 1.7f + H.Phase * 3.f);
				continue;
			}
			if (!H.bLoose)
			{
				H.bLoose = true; H.Fall = 0.f;
				if (bClip) S->Pos.Z -= 190. * S->Size; // from now on the feet count, not the bite
				S->HoldClip = ESurferClip::Dropped;
				S->HoldUntil = FMath::Max(S->HoldUntil, Crowds + 3.0); // the fall doesn't count, it's over in a second
			}
			H.Fall += 1800.f * Dt;
			const float Ground = Floor(S->Flat(), S->Pos.Z);
			S->Pos.Z = FMath::Max(S->Pos.Z - H.Fall * Dt, (double)Ground);
			if (S->Pos.Z > Ground + 1.f) continue;
			// Plop. He sits there dizzy until the clip is over, and then nobody can hold him again for a while.
			S->HoldUntil = Crowds + (PlopClip != ESurferClip::Num ? 1.5 : 0.0);
			S->StopRest = S->HoldUntil + Round().Rule("StunRestSeconds");
			if (PlopClip != ESurferClip::Num) S->HoldClip = PlopClip;
			const FShot W = H.W; // copies, because a hit can end the round and clear the list
			const FVector At = S->Pos;
			H.Id = 0;
			Say("cling_drop", At);
			Fx().Puff(At + Skyward(20), 45.f, Froth, 0.35f, 0.6f, 0.5f, Skyward(60));
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = Skyward(Dice().FRandRange(550.f, 800.f));
			Wound(*S, W.Damage * Tuned(DropDamage), W, Blow);
		}
	}

	void DrawPeg(FHang& H)
	{
		static const FName Pegs[4] = { "ClingPeg_1", "ClingPeg_2", "ClingPeg_3", "ClingPeg_4" };
		if (H.Let >= 0.0 && Now() - H.Let > ClipSeconds("ClingPeg_1", "Peg_Let_Go")) return;
		float Time = 0.f; const FName Clip = PegClip(H, Time);
		Put(Pegs[H.Color], PegNow(H), Clip, Time, &H.Memo);
	}

	void DrawLine(FLink& K, int32 c, float Age)
	{
		static const FName Lines[4] = { "ClingLine_1", "ClingLine_2", "ClingLine_3", "ClingLine_4" };
		const float Whole = LineLong(K);
		if (Whole < 50.f) return;
		const int32 Count = FMath::Clamp(FMath::RoundToInt(Whole / 200.f), 1, LongestLine), Shown = FMath::Clamp(FMath::CeilToInt(Count * Age / 0.15f), 1, Count);
		// The two strands turn, so the line seems to run. All pieces at the same moment, or the twist jumps at the joints.
		const float Twist = FMath::Fmod(Clock(), FMath::Max(ClipSeconds(Lines[c], "Line_Hum"), 0.05f)), Wide = 1.1f * Shot().Radius / 220.f;
		K.Wire.SetNum(Count);
		const FViewCull* View = FDrivingEffects::bOn && FDrivingEffects::bWeaponBeams && !Round().IsBuilding()
			? &FViewCull::Current(Fx().GetWorld()) : nullptr;
		FVector A = LineAt(K, 0.f);
		for (int32 i = 0; i < Shown; ++i)
		{
			const FVector B = LineAt(K, float(i + 1) / Count);
			// The two twisted strands span 35 cm at unit scale. Keep every joint in place.
			const float RadiusScale = View ? Wide * FDrivingEffects::Beam(*View, A, B, 35.f * Wide) : Wide;
			Put(Lines[c], FTransform(Along(B - A), A, FVector(RadiusScale, FVector::Dist(A, B) / 200., RadiusScale)), "Line_Hum", Twist, &K.Wire[i]);
			A = B;
		}
		if (Age < 0.2f) return;
		// There is always one odd sock. It never takes anybody's place.
		const float U = 0.25f + 0.5f * FMath::Frac(K.Tower * 0.618f);
		Put("OddSock", FTransform(FPropArt::Facing(YawAlong(K.To - K.From) + 90.f), LineAt(K, U) - Skyward(6), FVector(1.2)), "Sock_Flap", FMath::Fmod(Clock(), FMath::Max(ClipSeconds("OddSock", "Sock_Flap"), 0.1f)), &K.Sock);
		// One mouse on every line, running for its life between the socks.
		const float D = FMath::Fmod(Clock() * MouseSpeed + K.Tower * MouseGap, MouseGap * 8.f);
		if (D < Whole) Put("Spark_Mouse", FTransform(Along(K.To - K.From), LineAt(K, D / Whole) + Skyward(16), FVector(1.5)), "Mouse_Run", FMath::Fmod(Clock(), FMath::Max(ClipSeconds("Spark_Mouse", "Mouse_Run"), 0.05f)), &K.Mice[0]);
	}
};

static TWeaponAct<FLinkAct> LightningLink(TEXT("LightningLink"), TEXT("Links"));

static FTunePageMaker LightningLinkLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Link, Static Cling: seconds until they drop"), TEXT("s"), TEXT("LightningLink"), FLinkAct::HangSeconds, 0.2, 0.5, 5.8, 1);
	FTricks::Line(P, TEXT("Link, Static Cling: damage of a shock while they hang"), TEXT("of a normal one"), TEXT("LightningLink"), FLinkAct::HangDamage, 0.1, 0, 2, 1);
	FTricks::Line(P, TEXT("Link, Static Cling: damage of the fall"), TEXT("of a normal shock"), TEXT("LightningLink"), FLinkAct::DropDamage, 0.2, 0, 5, 1);
	FTricks::Line(P, TEXT("Link, Static Cling: surfers on one line"), TEXT(""), TEXT("LightningLink"), FLinkAct::HangsPerLink, 1, 1, 12, 0);
	FTricks::Line(P, TEXT("Link, Static Cling: surfers on all lines"), TEXT(""), TEXT("LightningLink"), FLinkAct::HangsAtOnce, 1, 1, 40, 0);
	P.Action(TEXT("Link, Static Cling: everybody drops"), [] { FLinkAct::bDropNow = true; });
}, FTricks::Shown);

static FTunePageMaker LightningLinkLook(TEXT("Weapon habits"), 44, [](FTunePage& P, UTunePanel&)
{
	P.Switch(TEXT("Lightning link: real lightning. Off, each tower has a wire of its own color"), "LinkElectric", [] { return FLinkLook::bElectric; }, [](bool b) { FLinkLook::bElectric = b; }).Starts(1).EveryCar();
	P.Number(TEXT("Lightning link: how thick that lightning is"), TEXT("%"), "LinkWide", 10, 30, 400, 0, [] { return FLinkLook::Wide * 100.f; }, [](double V) { FLinkLook::Wide = float(V) / 100.f; }).Starts(100).EveryCar();
	P.Switch(TEXT("Lightning link: bolts to whoever it hits, and a flash from the car to the tower"), "LinkStrikes", [] { return FLinkLook::bStrikes; }, [](bool b) { FLinkLook::bStrikes = b; }).Starts(1).EveryCar();
	P.Switch(TEXT("Lightning link: a merged tower takes one wire, at its nearer half"), "LinkMergedOnce", [] { return FLinkLook::bMergedOnce; }, [](bool b) { FLinkLook::bMergedOnce = b; }).Starts(1).EveryCar();
}, FTricks::Shown);
