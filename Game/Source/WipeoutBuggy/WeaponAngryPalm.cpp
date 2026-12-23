#include "WeaponTrick.h"

/**
 * Angry Palm, the mini evolution of the coconut mortar. He was asleep in that coconut. Where it lands he shoots up out of the ground,
 * throws the coconuts out of his own hair at everybody, and after 8 seconds he sinks again, fist last.
 */
class FAngryPalmAct : public FTrickAct
{
	enum class EStep : uint8 { Grow, Grumble, Throw, Leave, Gone };
	struct FPalm
	{
		FShot W;
		FVector At;
		EStep Step = EStep::Grow;
		float T = 0, Age = 0, Yaw = 0;
		int32 Target = 0;
		bool bLeft = false, bThrown = false;
		FPropMemo Memo;
	};
	struct FNut { FShot W; FVector From, To, At; float T = 0, Flight = 0.6f; int32 Target = 0; FPropMemo Memo; };
	TArray<FPalm> Palms;
	TArray<FNut> Nuts;
	FPropMemo SproutMemo;
	double Muttered = 0;

	/** From the art, at 30 a second: the coconut leaves the hand on frame 12. */
	static constexpr float Lets = 11 / 30.f;
	static constexpr int32 MostNuts = 16;

public:
	static inline FTrickNumber Most = FTrickNumber(TEXT("Palms"), 4.f);
	static inline FTrickNumber StaySeconds = FTrickNumber(TEXT("StaySeconds"), 8.f);
	/** Metres he can throw, and metres around the coconut that get hit. */
	static inline FTrickNumber ThrowFar = FTrickNumber(TEXT("ThrowFar"), 14.f);
	static inline FTrickNumber NutWide = FTrickNumber(TEXT("NutWide"), 1.6f);
	static inline FTrickNumber Every = FTrickNumber(TEXT("Every"), 1.1f);
	/** Damage of a thrown coconut, as a share of one from the mortar. */
	static inline FTrickNumber NutHit = FTrickNumber(TEXT("NutHit"), 0.25f);
	static inline FTrickNumber Size = FTrickNumber(TEXT("Size"), 1.f);

	virtual TArray<FName> Pieces() const override { return { "AngryPalm", "MortarSprout", "Coconut_Bomb" }; }
	virtual bool KeepsWeapon() const override { return true; }
	virtual void Clear() override { Palms.Reset(); Nuts.Reset(); Muttered = 0; }
	/** The mortar fires as before. He grows where it hits. */
	virtual bool Fire(const FShot& W) override { return true; }

	virtual void LandedAt(const FVector& At, const FShot& W) override
	{
		// Not on top of each other
		for (const FPalm& P : Palms) if (P.Step != EStep::Leave && FVector::DistSquared2D(P.At, At) < FMath::Square(350.f)) return;
		int32 Up = 0;
		FPalm* Oldest = nullptr;
		for (FPalm& P : Palms) if (P.Step != EStep::Leave) { ++Up; if (!Oldest || P.Age > Oldest->Age) Oldest = &P; }
		if (Up >= FMath::RoundToInt(Tuned(Most)) && Oldest) Next(*Oldest, EStep::Leave);
		FPalm P;
		P.W = W; P.At = At; P.Yaw = YawAlong(Eye() - At);
		Palms.Add(MoveTemp(P));
		Say("palm_grow", At);
		Fx().Foam(At, 0.8f);
	}

	virtual void Move(float Dt) override
	{
		for (FPalm& P : Palms)
		{
			P.T += Dt; P.Age += Dt;
			// He looks at the driver, and only a little to where he throws. That's where the fun is.
			const FSurfer* S = Who(P.Target);
			const float Face = YawAlong(Eye() - P.At), Off = S ? FMath::Clamp(FMath::FindDeltaAngleDegrees(Face, YawAlong(S->Pos - P.At)), -30.f, 30.f) : 0.f;
			P.Yaw += FMath::FindDeltaAngleDegrees(P.Yaw, Face + Off) * FMath::Min(Dt * 5.f, 1.f);
			const bool bBye = P.Age >= Tuned(StaySeconds) || Level() <= 0;
			switch (P.Step)
			{
			case EStep::Grow: if (P.T >= ClipSeconds("AngryPalm", "Palm_Grow")) Next(P, EStep::Grumble); break;
			case EStep::Grumble:
				if (bBye) { Next(P, EStep::Leave); Say("palm_leave", P.At); break; }
				if (P.T < Tuned(Every) - ClipSeconds("AngryPalm", "Palm_Throw_R")) break;
				if (const FSurfer* O = Pick(P))
				{
					P.Target = O->Id; P.bLeft = !P.bLeft; P.bThrown = false;
					Next(P, EStep::Throw);
					Say("palm_throw", P.At);
				}
				else if (Now() - Muttered > 4.) { Muttered = Now(); Say("palm_grumble", P.At); }
				break;
			case EStep::Throw:
				if (!P.bThrown && P.T >= Lets) { P.bThrown = true; Toss(P); }
				if (P.T >= ClipSeconds("AngryPalm", "Palm_Throw_R")) Next(P, EStep::Grumble);
				break;
			case EStep::Leave: if (P.T >= ClipSeconds("AngryPalm", "Palm_Leave")) P.Step = EStep::Gone; break;
			default: break;
			}
		}
		Palms.RemoveAll([](const FPalm& P) { return P.Step == EStep::Gone; });

		for (int32 k = 0; k < Nuts.Num(); ++k)
		{
			FNut& N = Nuts[k];
			N.T += Dt;
			const float A = FMath::Min(N.T / N.Flight, 1.f);
			if (const FSurfer* S = Who(N.Target); S && A < 0.7f) N.To = Lead(*S, N.Flight - N.T);
			N.At = FMath::Lerp(N.From, N.To, A) + Skyward(200.f * 4.f * A * (1.f - A));
			if (A < 1.f) continue;
			const FNut Hit = N;
			Nuts.RemoveAt(k--);
			if (!Bonk(Hit)) return;
		}
	}

	virtual void Draw() override
	{
		static const FName Clips[] = { "Palm_Grow", "Palm_Grumble", "Palm_Throw_R", "Palm_Leave" }, Left("Palm_Throw_L");
		for (FPalm& P : Palms)
		{
			const FName Clip = P.Step == EStep::Throw && P.bLeft ? Left : Clips[(int32)P.Step];
			Put("AngryPalm", Place(P), Clip, P.Step == EStep::Grumble ? FMath::Fmod(P.T, ClipSeconds("AngryPalm", Clip)) : P.T, &P.Memo);
		}
		for (FNut& N : Nuts) Put("Coconut_Bomb", FTransform(FQuat(FRotator(N.T * 520.f, YawAlong(N.To - N.From) + 90.f, N.T * 200.f)), N.At, FVector(1.32f * Big(N.W))), NAME_None, 0.f, &N.Memo);
	}

	/** The next one already looks out of the barrel, in the same mood. */
	virtual void DrawOn(const FTransform& Turned, float Since) override
	{
		const FTransform Barrel = Spot("MortarTop", "Mortar_Barrel", "Mortar_Fire", FMath::Min(Since * 1.2f, ClipSeconds("MortarTop", "Mortar_Fire"))) * Turned;
		const bool bDucks = Since < ClipSeconds("MortarSprout", "Sprout_Fire");
		const FName Clip = bDucks ? "Sprout_Fire" : "Sprout_Grumble";
		Put("MortarSprout", Barrel, Clip, bDucks ? Since : FMath::Fmod(Clock(), ClipSeconds("MortarSprout", Clip)), &SproutMemo);
	}

private:
	static void Next(FPalm& P, EStep Step) { P.Step = Step; P.T = 0.f; }
	FVector Eye() const { return Car() ? Car()->CameraPlace().GetLocation() : CarAt(); }
	float Big(const FShot& W) const { return FMath::Max(W.Look, 0.6f) * Tuned(Size); }
	/** Upright, also on a slope, with the roots a bit in the ground. */
	FTransform Place(const FPalm& P) const { return FTransform(FPropArt::Facing(P.Yaw), P.At - Skyward(8), FVector(Big(P.W))); }

	/** Rather two who stand together than one alone, and not the one the others are throwing at. */
	const FSurfer* Pick(const FPalm& P) const
	{
		return Choose(Near(FVector2f(P.At.X, P.At.Y), Tuned(ThrowFar) * 100.f, P.W), 10, [&](const FSurfer& O)
		{
			bool bTaken = false;
			for (const FNut& N : Nuts) bTaken |= N.Target == O.Id;
			return (float)Around(O.Flat(), Tuned(NutWide) * 100.f) - (bTaken ? 3.f : 0.f) - float(FVector::Dist2D(O.Pos, P.At)) / 1500.f;
		});
	}

	void Toss(const FPalm& P)
	{
		const FSurfer* S = Who(P.Target);
		if (!S || Nuts.Num() >= MostNuts) return;
		FNut N;
		N.W = P.W; N.Target = S->Id;
		N.From = N.At = Place(P).TransformPosition(FVector(P.bLeft ? 105 : -105, 250, 350));
		N.Flight = FMath::Clamp(0.35f + float(FVector::Dist2D(N.From, S->Pos)) / 2800.f, 0.4f, 0.9f);
		N.To = Lead(*S, N.Flight);
		Nuts.Add(MoveTemp(N));
	}

	/** False if that ended the round. */
	bool Bonk(const FNut& N)
	{
		Fx().Burst(N.To, 6, 0.5f, Dirt, FLinearColor::White, 0.2f);
		Say("mortar_land", N.To, 0.5f, 1.25f);
		const int32 Before = Palms.Num();
		for (FSurfer* S : Near(N.To, Tuned(NutWide) * 100.f, N.W))
		{
			if (S->bDead) continue;
			const int32 Id = S->Id;
			const bool bFalls = Id == N.Target && !TooHeavy(*S) && S->Mood != ESurferMood::Held && Crowd().CanStop(*S);
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = (N.To - N.From).GetSafeNormal2D() * 450. + Skyward(Dice().FRandRange(500.f, 750.f));
			Strike(*S, N.W.Damage * Tuned(NutHit), N.W, Blow);
			if (Palms.Num() != Before) return false;
			if (FSurfer* V = bFalls ? Who(Id) : nullptr) Crowd().KnockDown(*V, Blow.Kick * 0.6);
		}
		return true;
	}
};

static TWeaponAct<TLateAct<FAngryPalmAct>> AngryPalm(TEXT("CoconutMortar+"), TEXT("Coconuts"));

static FTunePageMaker AngryPalmLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Coconut mortar, Angry Palm: palms at once"), TEXT(""), TEXT("CoconutMortar"), FAngryPalmAct::Most, 1, 1, 8, 0);
	FTricks::Line(P, TEXT("Coconut mortar, Angry Palm: he stays for"), TEXT("s"), TEXT("CoconutMortar"), FAngryPalmAct::StaySeconds, 1, 2, 20, 0);
	FTricks::Line(P, TEXT("Coconut mortar, Angry Palm: he throws every"), TEXT("s"), TEXT("CoconutMortar"), FAngryPalmAct::Every, 0.1, 0.8, 4, 1);
	FTricks::Line(P, TEXT("Coconut mortar, Angry Palm: how far he throws"), TEXT("m"), TEXT("CoconutMortar"), FAngryPalmAct::ThrowFar, 1, 4, 30, 0);
	FTricks::Line(P, TEXT("Coconut mortar, Angry Palm: damage of his coconuts"), TEXT("times the mortar's"), TEXT("CoconutMortar"), FAngryPalmAct::NutHit, 0.05, 0, 2, 2);
	FTricks::Line(P, TEXT("Coconut mortar, Angry Palm: size"), TEXT("times"), TEXT("CoconutMortar"), FAngryPalmAct::Size, 0.05, 0.4, 2, 2);
}, FTricks::Shown);
