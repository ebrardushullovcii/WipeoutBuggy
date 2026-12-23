#include "BuggyPawn.h"
#include "FxField.h"
#include "WeaponTwinPart.h"

/**
 * Laser headlights. Two ants with a magnifying glass each stand on the headlights and burn everything ahead, right through whole crowds.
 * One beam between the two shines straight ahead. At the last level, each ant has a beam of its own and points it at the longest queue it can find.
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
	FPropMemo Ants[2];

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

public:
	virtual TArray<FName> Pieces() const override { return { "Ant_Left", "Ant_Right", "LaserBeam", "BurnSpot" }; }
	virtual void Clear() override { Rays.Reset(); Lit = Got[0] = Got[1] = -100; Turn = 0; }

	virtual bool Fire(const FShot& W) override
	{
		if (!Car()) return false;
		const bool bWasLit = Shining();
		Set = W;
		Rays.SetNum(FMath::Max(W.Count, 1));
		if (Aims(W)) for (int32 i = 0; i < Rays.Num(); ++i) FindTarget(i, W);
		if (!bWasLit) Point(1000.f); // nobody has seen the beam yet, so it may start anywhere
		else Point(0.f);

		// Who stands in which beam. All of that first, because a hit can end the round.
		TArray<TPair<int32, FVector>> Burnt;
		for (const FRay& R : Rays)
			for (const FSurfer* S : Near((Flat(R.From) + Flat(R.To)) * 0.5f, FVector2f::Distance(Flat(R.From), Flat(R.To)) * 0.5f + W.Radius, W))
				if (InBeam(*S, R, W)) Burnt.Add({ S->Id, (R.To - R.From).GetSafeNormal2D() });
		if (Burnt.IsEmpty() && !Always()) return false;
		Lit = Now();
		int32 Shown = 0;
		for (const TPair<int32, FVector>& B : Burnt)
		{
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
		WatchPart();
		if (Level() == 0) Rays.Reset();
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
		if (!PartShown()) return;
		for (int32 s = 0; s < 2; ++s)
		{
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
	static float Thin(const FShot& W) { return FMath::Lerp(0.5f, 1.f, FMath::Min(W.Look, 1.f)); }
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
	/** On its headlight, turned a little towards what it burns. */
	FTransform AntPlace(int32 s) const
	{
		const FTransform Left = PartShown() ? PartNow() : PartPlace(), Side = s ? OtherSide(Left) : Left;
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
		TArray<FSurfer*> List = Near(CarAt(), W.Reach, W);
		List.RemoveAll([&](const FSurfer* S) { return FMath::Abs(Aside(*S)) > MostAside; });
		const TArray<FSurfer*> All = List;
		List.RemoveAll([&](const FSurfer* S) { return Rays.ContainsByPredicate([S](const FRay& R) { return R.Target == S->Id; }); });
		const FSurfer* Best = Choose(List, 10, [&](const FSurfer& O)
		{
			const FVector2f Way = (O.Flat() - C).GetSafeNormal();
			int32 N = 0;
			for (const FSurfer* V : All) { const FVector2f D = V->Flat() - C; N += (D | Way) > 0.f && FMath::Abs(D.X * Way.Y - D.Y * Way.X) < W.Radius; }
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
			R.Yaw = FMath::Lerp(R.Yaw, Want, FMath::Min(Dt * TurnSpeed, 1.f));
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
};

static TWeaponAct<FLaserAct> LaserHeadlights(TEXT("LaserHeadlights"), TEXT("Beams"));
