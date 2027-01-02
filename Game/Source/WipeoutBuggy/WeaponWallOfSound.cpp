#include "RoundGame.h"
#include "WeaponStage.h"
#include "WeaponTrick.h"

/**
 * Wall of Sound, the mini evolution of the loud speakers. Towers of old speakers shoot out of the ground right in the middle of the crowds,
 * and on every beat everybody around them hops. On top sits a mole who proudly holds the plug. Nobody has plugged it in.
 */
class FWallOfSoundAct : public FTrickAct
{
	enum class EStep : uint8 { Rise, Beat, Duck, Low, Up, Sink, Gone };
	struct FGuest { int32 Id = 0; float T = 0; FVector From, To; };
	struct FStack
	{
		FShot W;
		FVector At;
		EStep Step = EStep::Rise;
		float T = 0, Age = 0, Yaw = 0, Clear = 0;
		bool bHorn = false;
		TArray<FGuest> Hopping;
		FPropMemo Memo;
	};
	TArray<FStack> Stacks;
	FShot Last;
	/** Counts beats. All towers share it, so that everything hits together. */
	double Song = 0.0;
	/** Seconds between two shots, for the damage of one beat. */
	float Gap = 3.3f;

	/** From the art: a clip has one beat a second. The towers are this wide, and nobody stands inside. */
	static constexpr float Inside = 290.f;
	static constexpr int32 MostGuests = 12;

public:
	static inline FTrickNumber Most = FTrickNumber(TEXT("Towers"), 4.f);
	static inline FTrickNumber StayFor = FTrickNumber(TEXT("StayFor"), 6.f);
	/** Beats a second. At 1.333 every hit falls on the second beat of the battle music. */
	static inline FTrickNumber Tempo = FTrickNumber(TEXT("Tempo"), 1.333f);
	static inline FTrickNumber HopWide = FTrickNumber(TEXT("HopWide"), 6.f);
	static inline FTrickNumber HopHigh = FTrickNumber(TEXT("HopHigh"), 1.35f);
	/** All beats between two shots together do this much of the damage of one old shockwave. */
	static inline FTrickNumber BeatHit = FTrickNumber(TEXT("BeatHit"), 1.6f);
	/** Metres beside the car's way in which a tower keeps its head down. */
	static inline FTrickNumber DuckWide = FTrickNumber(TEXT("DuckWide"), 4.f);
	static inline FTrickNumber Size = FTrickNumber(TEXT("Size"), 1.f);

	virtual TArray<FName> Pieces() const override { return { "SpeakerTower_A", "SpeakerTower_B" }; }
	virtual void Clear() override { Stacks.Reset(); Song = 0; }

	virtual bool Fire(const FShot& W) override
	{
		const TArray<FSurfer*> List = Near(CarFlat(), W.Reach, W);
		if (List.IsEmpty() && !Always()) return false;
		Last = W; Gap = ShotGap(W);
		const float Wide = Reach(W);
		int32 Up = 0;
		for (const FStack& B : Stacks) Up += B.Step != EStep::Sink;
		for (; Up < FMath::RoundToInt(Tuned(Most)); ++Up)
		{
			// Every tower takes its own crowd
			const FSurfer* S = Choose(List, 16, [this, Wide](const FSurfer& O)
			{
				float Taken = 0.f;
				for (const FStack& B : Stacks) if (FVector::DistSquared2D(B.At, O.Pos) < FMath::Square(Wide * 1.4f)) Taken = 1000.f;
				return (float)Around(O.Flat(), Wide) - Taken;
			});
			if (S) for (const FStack& B : Stacks) if (FVector::DistSquared2D(B.At, S->Pos) < FMath::Square(Wide * 1.4f)) return true; // no room for another one
			FStack B;
			B.W = W; B.bHorn = Up % 4 == 1 || Up % 4 == 2;
			B.At = S ? Lead(*S, 0.6f) : CarAt() + Toward(YawAlong(Ahead()) + 50.f - 100.f * (Up % 2)) * (900. + 500. * (Up / 2));
			// Not right in front of the bumper
			if (const FVector Off = B.At - CarAt(); Off.Size2D() < 600.) B.At = CarAt() + (Off.IsNearlyZero() ? Ahead() : Off.GetSafeNormal2D()) * 600.;
			B.At.Z = Floor(FVector2f(B.At.X, B.At.Y), S ? S->Pos.Z : CarAt().Z);
			B.Yaw = YawAlong(CarAt() - B.At) + Dice().FRandRange(-14.f, 14.f);
			// It comes up so that it's done right on a beat. The clip has two of them.
			const double Speed = double(FMath::Max(Tuned(Tempo), 0.1f)), Rise = double(Long(B, Rises)) * Speed;
			if (Stacks.IsEmpty()) Song = -Rise;
			B.T = float((Song + Rise - 2.0 * FMath::CeilToDouble((Song + Rise) * 0.5 - 0.01)) / Speed);
			B.T = FMath::Min(B.T, 0.f) - 0.0001f;
			Stacks.Add(MoveTemp(B));
			if (!S) break;
		}
		return true;
	}

	virtual void Move(float Dt) override
	{
		if (Stacks.IsEmpty()) { Song = 0.0; return; }
		const double Was = Song;
		Song += double(Dt) * double(FMath::Max(Tuned(Tempo), 0.1f));
		const bool bHit = FMath::FloorToInt64(Song) != FMath::FloorToInt64(Was);
		if (bHit)
		{
			const FStack* Closest = nullptr;
			for (const FStack& B : Stacks) if (Plays(B) && (!Closest || FVector::DistSquared(B.At, CarAt()) < FVector::DistSquared(Closest->At, CarAt()))) Closest = &B;
			if (Closest) { Say("wall_beat", Closest->At); Shake(Closest->At, 0.1f); }
		}
		for (int32 k = 0; k < Stacks.Num(); ++k)
		{
			FStack& B = Stacks[k];
			B.T += Dt;
			if (B.Step != EStep::Rise) B.Age += Dt;
			const bool bInWay = InWay(B);
			B.Clear = bInWay ? 0.f : B.Clear + Dt;
			switch (B.Step)
			{
			case EStep::Rise:
				if (B.T >= 0.f && B.T - Dt < 0.f)
				{
					Say("wall_rises", B.At);
					Fx().Burst(B.At, 12, 1.1f, Dirt, Froth, 0.1f);
					Shake(B.At, 0.2f);
				}
				if (B.T >= Long(B, Rises)) Next(B, EStep::Beat); break;
			case EStep::Beat: if (bInWay) Next(B, EStep::Duck); break;
			case EStep::Duck: if (B.T >= Long(B, Ducks)) Next(B, EStep::Low); break;
			case EStep::Low: if (B.Clear > 1.f) Next(B, EStep::Up); break;
			case EStep::Up: if (B.T >= Long(B, Ups)) Next(B, EStep::Beat); break;
			case EStep::Sink: if (B.T >= Long(B, Sinks)) B.Step = EStep::Gone; break;
			default: break;
			}
			if (Plays(B) && (B.Age >= Tuned(StayFor) || Level() <= 0))
			{
				Say("wall_sinks", B.At);
				for (const FGuest& G : B.Hopping) if (FSurfer* S = Who(G.Id); S && S->Mood == ESurferMood::Held) { Release(*S, (S->Pos - B.At).GetSafeNormal2D() * 250. + Skyward(420)); S->AngryUntil = 0; }
				B.Hopping.Reset();
				Next(B, EStep::Sink);
			}
			if (bHit && Plays(B))
			{
				Doof(k);
				if (!Stacks.IsValidIndex(k)) return;
			}
			Hop(B, Dt);
		}
		Stacks.RemoveAll([](const FStack& B) { return B.Step == EStep::Gone; });
	}

	virtual void Draw() override
	{
		for (FStack& B : Stacks)
		{
			if (B.T < 0.f) continue;
			const int32 i = B.Step == EStep::Rise ? Rises : B.Step == EStep::Beat ? Beats : B.Step == EStep::Duck ? Ducks : B.Step == EStep::Low ? Lows : B.Step == EStep::Up ? Ups : Sinks;
			const float Time = i == Beats || i == Lows ? float(FMath::Fmod(Song, double(Long(B, i)))) : B.T;
			// The bars stand where the beat ends, and get small together with a tower that lets you see the road.
			if (Plays(B)) FWeaponStage::Equalizer(Fx(), B.At, Reach(B.W), Song, B.Step == EStep::Beat || B.Step == EStep::Up ? 1.f : 0.3f, [this](const FVector2f& At, float Z) { return Floor(At, Z); });
			Put(B.bHorn ? "SpeakerTower_B" : "SpeakerTower_A", FTransform(OnSlope(B.At, B.Yaw), B.At, FVector(Big(B))), Clip(B, i), Time, &B.Memo);
		}
	}

private:
	enum { Rises, Beats, Ducks, Lows, Ups, Sinks };
	static void Next(FStack& B, EStep Step) { B.Step = Step; B.T = 0.f; }
	static bool Plays(const FStack& B) { return B.Step != EStep::Rise && B.Step != EStep::Sink && B.Step != EStep::Gone; }
	static FName Clip(const FStack& B, int32 i)
	{
		static const FName Names[2][6] = { { "Tower_A_Rise", "Tower_A_Beat", "Tower_A_Duck", "Tower_A_DuckBeat", "Tower_A_Up", "Tower_A_Sink" }, { "Tower_B_Rise", "Tower_B_Beat", "Tower_B_Duck", "Tower_B_DuckBeat", "Tower_B_Up", "Tower_B_Sink" } };
		return Names[B.bHorn][i];
	}
	float Long(const FStack& B, int32 i) const { return ClipSeconds(B.bHorn ? "SpeakerTower_B" : "SpeakerTower_A", Clip(B, i)); }
	float Big(const FStack& B) const { return FMath::Max(B.W.Look, 0.6f) * Tuned(Size); }
	float AreaScale(const FShot& W) const { return W.L && W.L->Reach > 0.f ? W.Reach / (W.L->Reach * 100.f) : 1.f + Arms->Power().Area; }
	float Reach(const FShot& W) const { return Tuned(HopWide) * 100.f * AreaScale(W); }
	float FireRate() const { return FMath::Max((1.f + Arms->Power().FireRate + Round().CarCharge()) * AArsenal::RateScale, 0.1f); }
	float ShotGap(const FShot& W) const { return W.L ? FMath::Max(W.L->Interval / FireRate(), 0.08f) : Gap; }

	/** Between the driver and the road ahead, or right in front of the camera. */
	bool InWay(const FStack& B) const
	{
		if (!Car()) return false;
		if (FVector::DistSquared2D(Car()->CameraPlace().GetLocation(), B.At) < FMath::Square(900.f)) return true;
		const FVector Off = B.At - CarAt(), Go = Ahead();
		const float Far = float(FVector::DotProduct(Off, Go));
		return Far > 0.f && Far < 3500.f && FMath::Abs(float(Off.X * Go.Y - Off.Y * Go.X)) < Tuned(DuckWide) * 100.f;
	}

	/** DOOF. Everybody around it gets their share, and whoever isn't too heavy starts to hop. */
	void Doof(int32 k)
	{
		FStack& B = Stacks[k];
		const FShot W = B.W; const FVector At = B.At;
		const float Wide = Reach(W);
		const float Bite = W.Damage * Tuned(BeatHit) / FMath::Max(ShotGap(W) * Tuned(Tempo), 0.1f), Left = Tuned(StayFor) - B.Age;
		Fx().Ring(At, Wide, Pinky, 0.3f);
		for (FSurfer* S : Near(At, Wide, W))
		{
			if (S->bDead) continue;
			FBlow Blow; Blow.Kick = (S->Pos - At).GetSafeNormal2D() * 500. + Skyward(900);
			const FVector From = S->Pos;
			if (Left > 0.8f && B.Hopping.Num() < MostGuests && Grab(*S, Left + 0.1f, ESurferClip::Loud))
			{
				FGuest G; G.Id = S->Id; G.From = From;
				FVector Out = (From - At).GetSafeNormal2D();
				if (Out.IsNearlyZero()) Out = Toward(Dice().FRandRange(0.f, 360.f));
				G.To = At + Out * FMath::Max(float(FVector::Dist2D(From, At)), Inside * Big(B));
				G.To.Z = Floor(FVector2f(G.To.X, G.To.Y), From.Z);
				B.Hopping.Add(G);
				if (B.Hopping.Num() % 4 == 1) Say("wall_hop", From);
			}
			Wound(*S, Bite, W, Blow);
			if (!Stacks.IsValidIndex(k)) return;
		}
	}

	/** In time with the song: off the ground right after the hit, and down again before the next one. Nobody is held longer than the evolutions may. */
	void Hop(FStack& B, float Dt) const
	{
		const float Phase = FMath::Clamp((FMath::Frac(Song) - 0.08f) / 0.84f, 0.f, 1.f);
		for (FGuest& G : B.Hopping)
		{
			G.T += Dt;
			FSurfer* S = Who(G.Id);
			if (!S || S->Mood != ESurferMood::Held) { G.Id = 0; continue; }
			if (G.T > LongestHold - 0.2f) { Release(*S, Skyward(300)); S->AngryUntil = 0; G.Id = 0; continue; }
			S->Pos = FMath::Lerp(G.From, G.To, Eased(G.T / 0.3f)) + Skyward(Tuned(HopHigh) * 100.f * 4.f * Phase * (1.f - Phase));
			S->Yaw = YawAlong(B.At - S->Pos);
		}
		B.Hopping.RemoveAll([](const FGuest& G) { return !G.Id; });
	}
};

static TWeaponAct<TLateAct<FWallOfSoundAct>> WallOfSound(TEXT("LoudSpeakers+"), TEXT("Speaker towers"));

static FTunePageMaker WallOfSoundLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Loud speakers, Wall of Sound: towers at once"), TEXT(""), TEXT("LoudSpeakers"), FWallOfSoundAct::Most, 1, 1, 8, 0);
	FTricks::Line(P, TEXT("Loud speakers, Wall of Sound: they stay for"), TEXT("s"), TEXT("LoudSpeakers"), FWallOfSoundAct::StayFor, 0.5, 2, 15, 1);
	FTricks::Line(P, TEXT("Loud speakers, Wall of Sound: beats a second"), TEXT(""), TEXT("LoudSpeakers"), FWallOfSoundAct::Tempo, 0.1, 0.5, 3, 2);
	FTricks::Line(P, TEXT("Loud speakers, Wall of Sound: how far around it people hop"), TEXT("m"), TEXT("LoudSpeakers"), FWallOfSoundAct::HopWide, 0.5, 3, 12, 1);
	FTricks::Line(P, TEXT("Loud speakers, Wall of Sound: how high they hop"), TEXT("m"), TEXT("LoudSpeakers"), FWallOfSoundAct::HopHigh, 0.1, 0, 4, 2);
	FTricks::Line(P, TEXT("Loud speakers, Wall of Sound: ducks this far beside your way"), TEXT("m"), TEXT("LoudSpeakers"), FWallOfSoundAct::DuckWide, 0.5, 0, 12, 1);
	FTricks::Line(P, TEXT("Loud speakers, Wall of Sound: size of the towers"), TEXT("times"), TEXT("LoudSpeakers"), FWallOfSoundAct::Size, 0.05, 0.4, 1.5, 2);
}, FTricks::Shown);
