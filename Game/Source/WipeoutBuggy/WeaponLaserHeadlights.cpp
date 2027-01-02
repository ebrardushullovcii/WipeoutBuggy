#include "BuggyPawn.h"
#include "FxField.h"
#include "DrivingEffects.h"
#include "TunePanel.h"
#include "RoundGame.h"
#include "WeaponTwinPart.h"

/**
 * Laser headlights. Two ants with a magnifying glass each stand on the headlights and burn everything ahead, right through whole crowds.
 * One beam between the two shines straight ahead. At the last level, each ant has a beam of its own and points it at the longest queue it can find.
 *
 * Mini evolution, Hall of Mirrors: the ants hold up mirrors instead, and the beam bends. It jumps from surfer to surfer in a zigzag, in a new color every time, even behind you.
 * It bounces off them because every surfer has a little mirror in the shorts, and has to take a look. Then the beam comes back.
 */
class FLaserAct : public FTwinPartAct
{
	/** One beam. Yaw is measured from where the car looks. */
	struct FRay { int32 Target = 0; float Yaw = 0; FVector From = FVector::ZeroVector, To = FVector::ZeroVector; FPropMemo Memo, Mark; };
	TArray<FRay> Rays;
	/** The shot the beams were set up with. */
	FShot Set;
	/** When the beams last had something to burn. */
	double Lit = -100;
	/** When each ant last got one, and whose turn it is to nod. */
	double Got[2] = { -100, -100 };
	int32 Turn = 0;
	FPropMemo Ants[2], Lamps[2];

	/** One stretch of a bent beam. Host is who it ends at, and the end stays on his mirror. */
	struct FStretch { int32 Host = 0; double Born = 0; FVector To = FVector::ZeroVector; FPropMemo Memo, Bend; };
	/** One beam that jumps. It starts at Born, a moment after the shot if the ants still have to turn their mirrors around. */
	struct FZigzag { FShot W; double Born = 0; int32 Ant = 0; bool bBegun = false, bEnds = false; TArray<FStretch> Path; TSet<int32> Done; };
	/** Somebody who looks into his mirror. At Turns, the beam comes back. */
	struct FVain { int32 Id = 0; double Turns = 0; FPropMemo Memo; };
	TArray<FZigzag> Zigzags;
	TArray<FVain> Vains;
	TArray<TPair<int32, FVector>> BurntScratch;
	TArray<FSurfer*> TargetAllScratch;
	/** When the ants last turned their mirrors to the front, when each one last sent off a beam, and which way it looks. */
	double Flipped = -100, Flashed[2] = { -100, -100 };
	float Looks[2] = {}, Turning[2] = {};
	int32 Next = 0;

	/** How far to the side a beam can aim, in degrees, how fast it turns, and how far apart the extra beams of the lower levels are. */
	static constexpr float MostAside = 55.f, TurnSpeed = 14.f, Fan = 9.f;
	/** The ants turn along with their beam, but their clamp only gives so much. */
	static constexpr float AntTurns = 20.f;
	/** The art's beam is this long. */
	static constexpr float BeamLong = 2400.f;
	/** The beam skims over the ground this high, and never points up or down more steeply than this. */
	static constexpr float Skims = 60.f, Steepest = 0.4f;
	/** So many burning spots at once for each time it burns. */
	static constexpr int32 SpotsSeen = 3;

	/** One note of mirrors_beam per jump, so the stretches come in the same rhythm. */
	static constexpr float Beat = 0.055f;
	/** The whole zigzag stays this long after its last jump, and gets thin at the end. */
	static constexpr float Stays = 0.5f, Thins = 0.2f;
	/** The ants put their mirrors up this many times as fast as in the art, and begin to admire themselves again after so many seconds without a shot. */
	static constexpr float FlipRate = 1.8f, Bored = 1.6f;
	/** The ants with mirrors are this big next to the old ones, or the octopus loses its place. */
	static constexpr float MirrorAnt = 0.8f;
	/** One stretch of the art is this long. It burns whoever stands this close to it, as a share of the Radius. */
	static constexpr float StretchLong = 800.f, Narrow = 0.6f;
	/** Seconds of admiring before the beam comes back. */
	static constexpr float Admires = 0.35f;
	static constexpr ESurferClip AdmireClip = WeaponClips::Admire<ESurferClip>(), DazzleClip = WeaponClips::Dazzled<ESurferClip>();

public:
	/** The numbers of the mini evolution. A row in data/weapon_evolution_stats.csv wins, and the F1 page wins over that. */
	static inline FTrickNumber MirrorJumps = FTrickNumber(TEXT("MirrorJumps"), 5.f); // so many surfers one beam gets
	static inline FTrickNumber MirrorReach = FTrickNumber(TEXT("MirrorReach"), 14.f); // m, how far it jumps
	static inline FTrickNumber MirrorDamage = FTrickNumber(TEXT("MirrorDamage"), 1.f); // as a share of the beam's Damage
	static inline FTrickNumber MirrorDazzle = FTrickNumber(TEXT("MirrorDazzle"), 0.8f); // s, how long they stagger
	static inline FTrickNumber MirrorWide = FTrickNumber(TEXT("MirrorWide"), 0.55f); // how thick the beam looks
	static inline FTrickNumber MirrorFlash = FTrickNumber(TEXT("MirrorFlash"), 0.34f); // how big the flash on every bend is. From 0.5 on it hides the face

	virtual TArray<FName> Pieces() const override
	{
		return { "Ant_Left", "Ant_Right", "LaserBeam", "BurnSpot", "MirrorAnt_L", "MirrorAnt_R", "MirrorLight_L", "MirrorLight_R",
			"RainbowBeam_1", "RainbowBeam_2", "RainbowBeam_3", "RainbowBeam_4", "RainbowBeam_5", "RainbowBeam_6", "BounceFlash", "PocketMirror" };
	}
	virtual void Clear() override
	{
		Rays.Reset(); Lit = Got[0] = Got[1] = -100; Turn = 0;
		Zigzags.Reset(); Vains.Reset(); Flipped = Flashed[0] = Flashed[1] = -100; Next = 0;
	}

	/** One beam that jumps, from one ant after the other. The ants share the first shot. */
	virtual bool FireEvolved(const FShot& W) override
	{
		if (!Car() || (Near(CarAt(), W.Reach, W).IsEmpty() && !Always())) return false;
		const double T = Now();
		double Starts = T;
		if (T - FMath::Max(Flashed[0], Flashed[1]) > Bored)
		{
			// Enough admiring.
			Flipped = T;
			Starts += ClipSeconds("MirrorAnt_L", "MirrorAnt_L_Flip") / FlipRate;
			Say("mirrors_flip", CarAt() + Skyward(100));
		}
		for (int32 i = 0; i < FTricks::MirrorShots(W.Count); ++i)
		{
			FZigzag Z;
			Z.W = W; Z.Ant = Next; Z.Born = Starts + 0.12 * i;
			Flashed[Next] = Z.Born;
			Next = 1 - Next;
			Zigzags.Add(MoveTemp(Z));
		}
		return true;
	}

	virtual bool Fire(const FShot& W) override
	{
		if (IsOn() && !W.bEvolved) return FireEvolved(FTricks::Stronger(W));
		if (!Car()) return false;
		const bool bWasLit = Shining();
		Set = W;
		Rays.SetNum(FMath::Max(W.Count, 1));
		if (Aims(W)) for (int32 i = 0; i < Rays.Num(); ++i) FindTarget(i, W);
		if (!bWasLit) Point(1000.f); // nobody has seen the beam yet, so it may start anywhere
		else Point(0.f);

		// Who stands in which beam. All of that first, because a hit can end the round.
		BurntScratch.Reset();
		for (const FRay& R : Rays)
			for (const FSurfer* S : Near((Flat(R.From) + Flat(R.To)) * 0.5f, FVector2f::Distance(Flat(R.From), Flat(R.To)) * 0.5f + W.Radius, W))
				if (InBeam(*S, R, W)) BurntScratch.Add({ S->Id, (R.To - R.From).GetSafeNormal2D() });
		if (BurntScratch.IsEmpty() && !Always()) return false;
		Lit = Now();
		int32 Shown = 0;
		for (int32 Bi = 0; Bi < BurntScratch.Num(); ++Bi)
		{
			const TPair<int32, FVector> B = BurntScratch[Bi];
			FSurfer* S = Who(B.Key);
			if (!S) continue;
			const FVector At = S->Pos;
			if (Shown < SpotsSeen && !Crowd().InAir(*S))
			{
				if (!Shown++) Say("laser_burn", At);
				const FVector Below(At.X, At.Y, Floor(Flat(At), At.Z));
				Show("BurnSpot", "Burn_Loop", FTransform(OnSlope(Below, Dice().FRandRange(0.f, 360.f)), Below + Skyward(4), FVector(W.Radius / 100.f * Thin(W))), 0.9f, 0.4f);
				Fx().Puff(At + Skyward(90), 30.f, Smoke, 0.6f, 0.5f, 0.f, Skyward(220));
			}
			S->HotUntil = Now() + 0.6; // they hop on
			FBlow Blow; Blow.End = ESurferClip::HotFeet; Blow.Kick = B.Value * 200. + Skyward(Dice().FRandRange(650.f, 950.f));
			Strike(*S, W.Damage, W, Blow);
		}
		return true;
	}

	virtual void Move(float Dt) override
	{
		if (WatchPart()) { Fx().Burst(CarAt() + Ahead() * 180. + Skyward(150), 10, 0.7f, Sun, Froth, 0.5f); Say("mirrors_flip", CarAt() + Skyward(100)); }
		if (Level() == 0 || IsOn()) Rays.Reset();
		if (!Bends(Dt)) return;
		if (!Car() || Rays.IsEmpty()) return;
		Point(Dt);
		if (Shining()) Hum("laser_loop", CarAt());
	}

	virtual void Beaten(const FSurfer& S, bool bMine) override
	{
		if (!bMine) return;
		Got[Turn] = Now();
		Turn = 1 - Turn;
	}

	virtual void Draw() override
	{
		if (Shining() && Car())
		{
			const float Wide = Set.Radius / 100.f * Thin(Set), Time = FMath::Fmod(Clock(), FMath::Max(ClipSeconds("LaserBeam", "Beam_On"), 0.05f));
			for (FRay& R : Rays)
			{
				const FVector D = R.To - R.From;
				Put("LaserBeam", FTransform(Along(D), R.From, FVector(Wide, D.Size() / BeamLong, Wide)), "Beam_On", Time, &R.Memo);
				const FVector End(R.To.X, R.To.Y, Floor(Flat(R.To), R.To.Z));
				Put("BurnSpot", FTransform(OnSlope(End, 0.f), End + Skyward(4), FVector(Wide)), "Burn_Loop", Clock(), &R.Mark);
			}
		}
		DrawBends();
		if (!PartShown()) return;
		for (int32 s = 0; s < 2; ++s)
		{
			if (IsOn()) { DrawMirror(s); continue; }
			FName Clip; float Time;
			AntClip(s, Clip, Time);
			Put(AntName(s), AntPlace(s), Clip, Time, &Ants[s]);
		}
	}

private:
	static inline const FLinearColor Smoke = FLinearColor(0.25f, 0.23f, 0.22f);
	static FVector2f Flat(const FVector& P) { return FVector2f(P.X, P.Y); }
	static bool Aims(const FShot& W) { return W.L->Level >= 5; }
	/** A thin beam at first. It burns the same width at every size, and that is about as wide as a surfer. */
	static float Thin(const FShot& W) { return FMath::Lerp(0.5f, 1.f, FMath::Min(W.Look, 1.f)) * FMath::Min(FWeaponShow::Part(0.45f), 1.f); }
	/** It stays on between two hits. */
	bool Shining() const { return !Rays.IsEmpty() && Set.L && Now() - Lit < Set.L->Interval * 1.2f; }

	static FName AntName(int32 s) { return s ? FName("Ant_Right") : FName("Ant_Left"); }
	void AntClip(int32 s, FName& Clip, float& Time) const
	{
		static const FName Got1[2] = { "Ant_L_Got_One", "Ant_R_Got_One" }, Aim[2] = { "Ant_L_Aim", "Ant_R_Aim" };
		Clip = Got1[s]; Time = float(Now() - Got[s]);
		if (Time < ClipSeconds(AntName(s), Clip)) return;
		Clip = Aim[s]; Time = FMath::Fmod(Clock(), FMath::Max(ClipSeconds(AntName(s), Clip), 0.1f));
	}
	FTransform Lamp(int32 s) const
	{
		FTransform At = PartPlace(s != 0);
		if (PartShown()) At.SetScale3D(At.GetScale3D() * PartScale());
		return At;
	}
	/** On its headlight, turned a little towards what it burns. */
	FTransform AntPlace(int32 s) const
	{
		const FTransform Side = Lamp(s);
		const float Yaw = Rays.Num() > 1 && Set.L && Aims(Set) && Shining() ? FMath::Clamp(Rays[s].Yaw, -AntTurns, AntTurns) : 0.f;
		return FTransform(FRotator(0, Yaw, 0)) * Side;
	}
	/** The middle of the glass. */
	FVector Glass(int32 s) const
	{
		FName Clip; float Time;
		AntClip(s, Clip, Time);
		return AntPlace(s).TransformPosition(Spot(AntName(s), s ? FName("Ant_R_Beam") : FName("Ant_L_Beam"), Clip, Time).GetLocation());
	}

	static bool InBeam(const FSurfer& S, const FRay& R, const FShot& W)
	{
		const FVector2f A = Flat(R.From), Way = Flat(R.To) - A;
		const float U = ((S.Flat() - A) | Way) / FMath::Max(Way.SizeSquared(), 1.f);
		if (U < 0.f || U > 1.f || FVector2f::Distance(S.Flat(), A + Way * U) > W.Radius) return false;
		// The beam goes up to a kite, but not to the bridge above or the gorge below.
		return FMath::Abs(S.Pos.Z - S.Lift - FMath::Lerp(R.From.Z, R.To.Z, (double)U)) < 450.;
	}

	/** Its taste: the longest queue. It looks for the surfer with the most others in the same line, and leaves alone what another beam already has. */
	void FindTarget(int32 i, const FShot& W)
	{
		const FVector2f C = CarFlat();
		const float Front = YawAlong(Ahead());
		const auto Aside = [&](const FSurfer& S) { return FMath::FindDeltaAngleDegrees(Front, YawAlong(FVector(S.Pos.X - C.X, S.Pos.Y - C.Y, 0))); };
		// It stays on its target as long as it can.
		if (const FSurfer* S = Who(Rays[i].Target); S && FMath::Abs(Aside(*S)) < MostAside && FVector2f::Distance(S->Flat(), C) < W.Reach) return;
		Rays[i].Target = 0;
		AArsenal::FNearList List = Near(CarAt(), W.Reach, W);
		List.Arr().RemoveAll([&](const FSurfer* S) { return FMath::Abs(Aside(*S)) > MostAside; });
		TargetAllScratch.Reset();
		TargetAllScratch.Append(List.Arr());
		List.Arr().RemoveAll([&](const FSurfer* S) { return Rays.ContainsByPredicate([S](const FRay& R) { return R.Target == S->Id; }); });
		const FSurfer* Best = Choose(List, 10, [&](const FSurfer& O)
		{
			const FVector2f Way = (O.Flat() - C).GetSafeNormal();
			int32 N = 0;
			for (const FSurfer* V : TargetAllScratch) { const FVector2f D = V->Flat() - C; N += (D | Way) > 0.f && FMath::Abs(D.X * Way.Y - D.Y * Way.X) < W.Radius; }
			return (float)N;
		});
		if (Best) Rays[i].Target = Best->Id;
	}

	/** Turns the beams and finds both of their ends. */
	void Point(float Dt)
	{
		const FVector C = CarAt();
		const float Front = YawAlong(Ahead());
		for (int32 i = 0; i < Rays.Num(); ++i)
		{
			FRay& R = Rays[i];
			// Straight ahead, and more beams spread like a hand of cards.
			float Want = Fan * (i - (Rays.Num() - 1) * 0.5f);
			if (Set.L && Aims(Set)) if (const FSurfer* S = Who(R.Target)) Want = FMath::Clamp(FMath::FindDeltaAngleDegrees(Front, YawAlong(S->Pos - C)), -MostAside, MostAside);
			R.Yaw = FMath::Lerp(R.Yaw, Want, 1.f - FMath::Exp(-TurnSpeed * Dt));
			R.From = Rays.Num() == 1 ? (Glass(0) + Glass(1)) * 0.5f : Glass(i % 2);
			const FVector Way = Toward(Front + R.Yaw);
			// It follows the ground, so a hill doesn't swallow it.
			float Rise = -Steepest;
			for (int32 k = 1; k <= 6; ++k)
			{
				const float Far = Set.Reach * k / 6.f;
				const FVector P = R.From + Way * Far;
				Rise = FMath::Max(Rise, (Floor(Flat(P), R.From.Z) + Skims - float(R.From.Z)) / Far);
			}
			R.To = R.From + (Way + Skyward(FMath::Min(Rise, Steepest))) * Set.Reach;
		}
	}

	// ---- the mini evolution
	static FName MirrorName(int32 s) { return s ? FName("MirrorAnt_R") : FName("MirrorAnt_L"); }
	/** They admire themselves until there is something to do, put the mirror up, and send off one beam after the other. */
	void MirrorClip(int32 s, FName& Clip, float& Time) const
	{
		static const FName Flash[2] = { "MirrorAnt_L_Flash", "MirrorAnt_R_Flash" }, Flip[2] = { "MirrorAnt_L_Flip", "MirrorAnt_R_Flip" }, Aim[2] = { "MirrorAnt_L_Aim", "MirrorAnt_R_Aim" }, Preen[2] = { "MirrorAnt_L_Preen", "MirrorAnt_R_Preen" };
		const double T = Now();
		const float Long = ClipSeconds(MirrorName(s), Flip[s]);
		Clip = Flip[s]; Time = float(T - Flipped) * FlipRate;
		if (Time >= 0.f && Time < Long) return;
		Clip = Flash[s]; Time = float(T - Flashed[s]);
		if (Time >= 0.f && Time < ClipSeconds(MirrorName(s), Clip)) return;
		const float Idle = float(T - FMath::Max(Flashed[0], Flashed[1])) - Bored;
		// Back to the mirror. That's the same clip the other way around.
		if (Idle > 0.f && Idle < Long) { Clip = Flip[s]; Time = Long - Idle; return; }
		Clip = Idle > 0.f ? Preen[s] : Aim[s];
		Time = FMath::Fmod(Clock() + 0.7f * s, FMath::Max(ClipSeconds(MirrorName(s), Clip), 0.1f));
	}
	FTransform MirrorPlace(int32 s) const
	{
		const FTransform Side = Lamp(s);
		return FTransform(FRotator(0, Looks[s], 0), FVector::ZeroVector, FVector(MirrorAnt * FMath::Max(Eased(SinceEvolved() / 0.3f), 0.05f))) * Side;
	}
	/** The middle of an ant's mirror, where a beam starts. */
	FVector MirrorMiddle(int32 s) const
	{
		FName Clip; float Time;
		MirrorClip(s, Clip, Time);
		return MirrorPlace(s).TransformPosition(Spot(MirrorName(s), s ? FName("MirrorAnt_R_Beam") : FName("MirrorAnt_L_Beam"), Clip, Time).GetLocation());
	}
	void DrawMirror(int32 s)
	{
		FName Clip; float Time;
		MirrorClip(s, Clip, Time);
		const FTransform At = MirrorPlace(s);
		Put(MirrorName(s), At, Clip, Time, &Ants[s]);
		// The light from the lamp up to the mirror.
		if (Now() >= Flashed[s] && Now() < Flashed[s] + ClipSeconds(MirrorName(s), Clip)) Put(s ? "MirrorLight_R" : "MirrorLight_L", At, Clip, Time, &Lamps[s]);
	}

	/** Everybody with a normal surfer's shorts has a mirror in them. */
	static bool HasMirror(const FSurfer& S) { return AdmireClip != ESurferClip::Num && S.Kind == 0 && !TooHeavy(S); }
	/** Where the beam bounces off somebody: the hand mirror beside the face, or else the chest. */
	static FVector BounceOff(const FSurfer& S)
	{
		return HasMirror(S) ? FTransform(FPropArt::Facing(S.Yaw), S.Pos, FVector(S.Size)).TransformPosition(FVector(-30, 45, 181)) : S.Pos + Skyward((S.Info->bBoss ? 260.f : 110.f) * S.Size);
	}

	/** The next one it jumps to. The first time that's a big group anywhere around the car, and then always the nearest one it hasn't been to. */
	FSurfer* NextBounce(const FZigzag& Z) const
	{
		const float Far = Tuned(MirrorReach) * 100.f;
		if (Z.Path.IsEmpty())
		{
			const FVector C = CarAt();
			return Choose(Near(C, Z.W.Reach, Z.W), 10, [&](const FSurfer& O) { return 10.f * FMath::Min(Around(O.Flat(), Far), 8) - float(FVector::Dist2D(O.Pos, C)) / 100.f; });
		}
		const FVector P = Z.Path.Last().To;
		FSurfer* Best = nullptr;
		double Nearest = 0;
		for (FSurfer* S : Near(P, Far, Z.W))
		{
			const double D = FVector::DistSquared(S->Pos, P);
			if (Z.Done.Contains(S->Id) || (Best && D >= Nearest)) continue;
			Best = S; Nearest = D;
		}
		return Best;
	}

	/** One more jump. It hits whoever it jumps to, and everybody it passes. False if that ended the round. */
	bool Jump(int32 k)
	{
		FZigzag& Z = Zigzags[k];
		const bool bFirst = Z.Path.IsEmpty();
		FSurfer* S = NextBounce(Z);
		if (!S && !(bFirst && Always())) { Z.bEnds = true; return true; }
		FRay R;
		R.From = bFirst ? MirrorMiddle(Z.Ant) : Z.Path.Last().To;
		R.To = S ? BounceOff(*S) : R.From + Ahead() * StretchLong;
		if (bFirst) Turning[Z.Ant] = FMath::Clamp(FMath::FindDeltaAngleDegrees(YawAlong(Ahead()), YawAlong(R.To - R.From)), -AntTurns, AntTurns);
		FStretch P;
		P.Host = S ? S->Id : 0; P.Born = Now(); P.To = R.To;
		Z.Path.Add(MoveTemp(P));
		if (!S) { Z.bEnds = true; return true; }
		Z.bEnds = Z.Path.Num() >= FMath::RoundToInt(Tuned(MirrorJumps));

		// Who gets it. All of that first, because a hit can end the round.
		FShot W = Z.W;
		W.Radius *= Narrow;
		TArray<int32> Burnt;
		Burnt.Add(S->Id);
		for (const FSurfer* O : Near((Flat(R.From) + Flat(R.To)) * 0.5f, FVector2f::Distance(Flat(R.From), Flat(R.To)) * 0.5f + W.Radius, W))
			if (O->Id != S->Id && !Z.Done.Contains(O->Id) && InBeam(*O, R, W)) Burnt.Add(O->Id);
		for (const int32 Id : Burnt) Z.Done.Add(Id);
		Admire(*S, R.From);
		Fx().Burst(R.To, 3, 0.5f, Rainbow[(Z.Path.Num() - 1) % 6], Froth, 0.35f);
		const FVector Way = (R.To - R.From).GetSafeNormal2D();
		for (const int32 Id : Burnt)
		{
			FSurfer* O = Who(Id);
			if (!O) continue;
			if (Now() >= O->StopUntil) O->HotUntil = Now() + 0.6; // they hop on
			FBlow Blow; Blow.End = ESurferClip::HotFeet; Blow.Kick = Way * 250. + Skyward(Dice().FRandRange(650.f, 950.f));
			Strike(*O, W.Damage * Tuned(MirrorDamage), W, Blow);
			if (!Zigzags.IsValidIndex(k)) return false;
		}
		return true;
	}

	/** He turns to the beam, looks into his mirror and fixes his hair. */
	void Admire(FSurfer& S, const FVector& From)
	{
		const float Dazzle = Tuned(MirrorDazzle);
		if (!HasMirror(S) || Dazzle <= 0.f || !Crowd().CanStop(S) || S.Mood == ESurferMood::Held || S.Mood == ESurferMood::Fly) return;
		Crowd().Stop(S, Admires + Dazzle, false);
		S.StopClip = AdmireClip;
		S.Yaw = YawAlong(From - S.Pos);
		FVain V;
		V.Id = S.Id; V.Turns = Now() + Admires;
		Vains.Add(MoveTemp(V));
	}

	/** Moves everything that has to do with the bent beams. False if a hit ended the round. */
	bool Bends(float Dt)
	{
		const double T = Now();
		for (int32 s = 0; s < 2; ++s) Looks[s] = FMath::Lerp(Looks[s], Turning[s], FMath::Min(Dt * TurnSpeed, 1.f));
		for (int32 k = 0; k < Zigzags.Num(); ++k)
		{
			if (T < Zigzags[k].Born) continue;
			if (!Zigzags[k].bBegun) { Zigzags[k].bBegun = true; Say("mirrors_beam", CarAt() + Skyward(100)); }
			while (!Zigzags[k].bEnds && T >= Zigzags[k].Born + Beat * Zigzags[k].Path.Num()) if (!Jump(k)) return false;
			// The bends stay on the mirrors.
			for (FStretch& P : Zigzags[k].Path) if (const FSurfer* S = Who(P.Host); S && !S->bDead) P.To = BounceOff(*S);
		}
		Zigzags.RemoveAll([T](const FZigzag& Z) { return Z.bEnds && (Z.Path.IsEmpty() || T > Z.Path.Last().Born + Stays); });
		if (Zigzags.ContainsByPredicate([](const FZigzag& Z) { return Z.bBegun; })) Hum("laser_loop", CarAt());

		for (int32 i = Vains.Num() - 1; i >= 0; --i)
		{
			FSurfer* S = Who(Vains[i].Id);
			const bool bLooks = S && !S->bDead && T < S->StopUntil && S->StopClip == AdmireClip;
			if (bLooks && T < Vains[i].Turns) continue;
			if (bLooks) { S->StopClip = DazzleClip; Say("mirrors_dazzled", S->Pos + Skyward(150)); }
			Vains.RemoveAtSwap(i);
		}
		return true;
	}

	void DrawBends()
	{
		if (!Car() || (Zigzags.IsEmpty() && Vains.IsEmpty())) return;
		static const FName N_Rainbow1("RainbowBeam_1"), N_BeamRun("Beam_Run"), N_BounceFlash("BounceFlash"), N_FlashPop("Flash_Pop"), N_PocketMirror("PocketMirror"), N_SurferAdmire("Surfer_Admire");
		const double T = Now();
		const float Time = FMath::Fmod(Clock(), FMath::Max(ClipSeconds(N_Rainbow1, N_BeamRun), 0.05f)), Wide = Tuned(MirrorWide), Bright = Tuned(MirrorFlash), Pops = ClipSeconds(N_BounceFlash, N_FlashPop);
		const FVector Eye = Car()->CameraPlace().GetLocation();
		const FViewCull* View = !Zigzags.IsEmpty() && FDrivingEffects::bOn && FDrivingEffects::bWeaponBeams && !Round().IsBuilding()
			? &FViewCull::Current(Fx().GetWorld()) : nullptr;
		for (FZigzag& Z : Zigzags)
		{
			if (Z.Path.IsEmpty()) continue;
			const float Left = Z.bEnds ? float(Z.Path.Last().Born + Stays - T) : Stays, Slim = FMath::Clamp(Left / Thins, 0.05f, 1.f) * Wide;
			FVector From = MirrorMiddle(Z.Ant);
			for (int32 i = 0; i < Z.Path.Num(); ++i)
			{
				static const FName Colors[] = { "RainbowBeam_1", "RainbowBeam_2", "RainbowBeam_3", "RainbowBeam_4", "RainbowBeam_5", "RainbowBeam_6" };
				FStretch& P = Z.Path[i];
				// It shoots over to him within one note.
				const float Age = float(T - P.Born);
				const FVector D = (P.To - From) * FMath::Clamp((Age + 0.02f) / Beat, 0.1f, 1.f);
				// The glass around the core is 92 cm across. Preserve the original fade at the end of each bounce.
				const float RadiusScale = View ? Slim * FDrivingEffects::Beam(*View, From, From + D, 92.f * Wide) : Slim;
				Put(Colors[i % 6], FTransform(Along(D), From, FVector(RadiusScale, FMath::Max(D.Size() / StretchLong, 0.01), RadiusScale)), N_BeamRun, Time, &P.Memo);
				const FVector ToEye = (Eye - P.To).GetSafeNormal();
				if (P.Host && Age >= Beat && Age - Beat < Pops && Bright > 0.f) Put(N_BounceFlash, FTransform(Along(ToEye), P.To + ToEye * 40., FVector(Bright)), N_FlashPop, Age - Beat, &P.Bend);
				From = P.To;
			}
		}
		for (FVain& V : Vains)
			if (const FSurfer* S = Who(V.Id); S && !S->bDead && S->Clip == AdmireClip)
				Put(N_PocketMirror, FTransform(FPropArt::Facing(S->Yaw), S->Pos, FVector(S->Size)), N_SurferAdmire, FMath::Fmod(S->ClipTime, FMath::Max(ClipSeconds(N_PocketMirror, N_SurferAdmire), 0.1f)), &V.Memo);
	}
	static inline const FLinearColor Rainbow[6] = { FLinearColor(1.f, 0.08f, 0.05f), FLinearColor(1.f, 0.4f, 0.03f), FLinearColor(1.f, 0.85f, 0.05f), FLinearColor(0.1f, 0.9f, 0.15f), FLinearColor(0.1f, 0.35f, 1.f), FLinearColor(0.6f, 0.15f, 1.f) };
};

static TWeaponAct<FLaserAct> LaserHeadlights(TEXT("LaserHeadlights"), TEXT("Beams"));

static FTunePageMaker HallOfMirrorsLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Laser headlights, Hall of Mirrors: jumps"), TEXT(""), TEXT("LaserHeadlights"), FLaserAct::MirrorJumps, 1, 1, 12, 0);
	FTricks::Line(P, TEXT("Laser headlights, Hall of Mirrors: how far it jumps"), TEXT("m"), TEXT("LaserHeadlights"), FLaserAct::MirrorReach, 1, 2, 40, 0);
	FTricks::Line(P, TEXT("Laser headlights, Hall of Mirrors: damage, share of the beam"), TEXT(""), TEXT("LaserHeadlights"), FLaserAct::MirrorDamage, 0.1, 0, 3, 1);
	FTricks::Line(P, TEXT("Laser headlights, Hall of Mirrors: they stagger for"), TEXT("s"), TEXT("LaserHeadlights"), FLaserAct::MirrorDazzle, 0.1, 0, 4, 1);
	FTricks::Line(P, TEXT("Laser headlights, Hall of Mirrors: width of the beam"), TEXT(""), TEXT("LaserHeadlights"), FLaserAct::MirrorWide, 0.05, 0.1, 2, 2);
	FTricks::Line(P, TEXT("Laser headlights, Hall of Mirrors: size of the flash"), TEXT(""), TEXT("LaserHeadlights"), FLaserAct::MirrorFlash, 0.02, 0, 1.5, 2);
}, FTricks::Shown);
