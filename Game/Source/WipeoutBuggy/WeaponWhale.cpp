#include "WeaponBellyFlop.h"
#include "WeaponBouncyWhale.h"

/**
 * Whale drop, and the example for a weapon in its own file. WeaponAct.h explains how to write a new one.
 * A whale jumps out of a whirlpool, lands on the heaviest group and dives into the next one. All of that is in WeaponBellyFlop.h, because the mini evolution does it too.
 * What stands here is how she came before, for comparing in F1: she falls out of the sky, presses everybody under her flat, takes a bow and leaves.
 */
class FWhaleAct : public FBellyFlopAct
{
	/** One whale. T is her own clock: she waits below 0, falls from 0 to 1, and is gone at 5.2. */
	struct FWhale { FShot W; FVector To; int32 Target = 0; float T = -0.4f, Yaw = 0; bool bCalf = false, bSeen = true, bLanded = false, bFalling = false, bLeft = false; FPropMemo Memo; };
	TArray<FWhale> Whales;
	static constexpr int32 MostSeen = 3;

public:
	virtual TArray<FName> Pieces() const override { return { "Whale", "Squashed", "Splash", "Warning_Ring", "Whale_Shadow", "Whale_Puddle", "Whale_Pool" }; }
	virtual FPartClips Part() const override { return { TEXT("Signal_Rest"), TEXT("Signal_Call"), 1.f }; }
	virtual void Clear() override { Whales.Reset(); Leaps.Reset(); bJumpNow = false; }

	virtual bool Fire(const FShot& W) override
	{
		if (Jumps())
		{
			bool bJumped = false;
			for (int32 i = 0; i < W.Count; ++i)
				if (Jump(OneOf(W, i), i > 0, 0.45f * i, i ? 6 : 16)) bJumped = true; else if (!i) break; // the calves only come with her
			return bJumped;
		}
		int32 Out = 0;
		for (const FWhale& B : Whales) Out += B.bSeen;
		bool bAny = false;
		for (int32 i = 0; i < W.Count; ++i)
		{
			const FShot One = OneOf(W, i);
			const FSurfer* S = Heaviest(One, i ? 5 : 14);
			if (!S) break;
			bAny = true;
			FWhale B;
			B.W = One; B.bCalf = i > 0; B.Target = S->Id; B.To = Lead(*S, 1.4f); B.T = -0.4f - 0.7f * i;
			B.Yaw = YawAlong(CarAt() - B.To); // she looks at you
			B.bSeen = Out++ < MostSeen; // more than three still do their damage, but nobody could make them out
			Whales.Add(MoveTemp(B));
		}
		return bAny;
	}

	virtual void Move(float Dt) override
	{
		MoveLeaps(Dt, Level() > 0 && !IsEvolved() && !FTricks::bTry);
		for (int32 k = 0; k < Whales.Num(); ++k)
		{
			FWhale& B = Whales[k];
			B.T += Dt;
			// She follows her target until halfway down. After that you can count on the shadow.
			if (const FSurfer* S = Who(B.Target); S && B.T < 0.45f) B.To = FMath::VInterpTo(B.To, Lead(*S, 1.f - B.T), Dt, 5.f);
			B.To.Z = Floor(FVector2f(B.To.X, B.To.Y), B.To.Z);
			if (B.T >= 0.f && !B.bFalling) { B.bFalling = true; Say("WhaleFall", B.To); }
			if (B.T >= 2.97f && !B.bLeft) { B.bLeft = true; if (B.bSeen) Say("WhaleExit", B.To); }
			if (B.T < 1.f || B.bLanded) continue;
			B.bLanded = true;
			Flop(B.W, B.To, B.Yaw, B.bSeen, B.bCalf);
		}
		Whales.RemoveAll([](const FWhale& B) { return B.T > 5.2f; });
	}

	virtual void Draw() override
	{
		DrawLeaps();
		for (FWhale& B : Whales)
		{
			if (!B.bSeen) continue;
			Marks(B.W, B.To, B.Yaw, B.T);
			if (B.T >= 0.f) Put("Whale", FTransform(FPropArt::Facing(B.Yaw), B.To, FVector(BodySize(B.W))), "Whale_Drop", B.T, &B.Memo);
		}
	}
};

static TWeaponAct<TEvolvingAct<FWhaleAct, FBouncyWhaleAct>> WhaleDrop(TEXT("WhaleDrop"), TEXT("Whales"));

static FTunePageMaker WhaleLines(TEXT("Weapon strength"), 45, [](FTunePage& P, UTunePanel&)
{
	P.Choice(TEXT("Whale drop"), "WhaleMove", [] { return TArray<FString>{ TEXT("Jumps from whirlpool to whirlpool"), TEXT("Falls and takes a bow, smaller"), TEXT("As it was on 23 December") }; }, [] { return AArsenal::WhaleVersion; }, [](int32 I) { AArsenal::WhaleVersion = I; }).Starts(0);
	P.Action(TEXT("Whale drop: one jumps beside the road right now"), [] { FBellyFlopAct::bJumpNow = true; });
	P.Number(TEXT("New whale: how far she pushes people away"), TEXT("m"), "WhalePush", 1, 0, 30, 0, [] { return FBellyFlopAct::PushMetres.Mine >= 0.f ? FBellyFlopAct::PushMetres.Mine : FBellyFlopAct::PushMetres.Usual(); }, [](double V) { FBellyFlopAct::PushMetres.Mine = FMath::IsNearlyEqual(float(V), FBellyFlopAct::PushMetres.Usual(), 0.01f) ? -1.f : float(V); }).Starts(FBellyFlopAct::PushMetres.Usual());
	// These show the new whale's numbers even while the one from 23 December falls, or the old ones would be saved for her.
	const auto Line = [&P](const TCHAR* Text, const TCHAR* Unit, FName Key, FWhaleNumber& N, double Least, double Most)
	{
		FWhaleNumber* It = &N;
		P.Number(Text, Unit, Key, 5, Least, Most, 0, [It] { return (It->Mine >= 0.f ? It->Mine : It->Usual()) * 100.0; }, [It](double V) { It->Mine = FMath::IsNearlyEqual(float(V / 100.0), It->Usual(), 0.001f) ? -1.f : float(V / 100.0); }).Starts(FMath::RoundToDouble(N.Usual() * 100.0));
	};
	Line(TEXT("New whale: how much of the ring is under her belly"), TEXT("%"), "WhaleBelly", FBellyFlopAct::Belly, 20, 100);
	Line(TEXT("New whale: damage of the splash around her"), TEXT("%"), "WhaleEdge", FBellyFlopAct::Edge, 0, 100);
	Line(TEXT("New whale: size of the calves, all whales after the first"), TEXT("%"), "WhaleCalfSize", FBellyFlopAct::CalfSize, 30, 100);
	Line(TEXT("New whale: damage of the calves"), TEXT("%"), "WhaleCalfDamage", FBellyFlopAct::CalfDamage, 0, 100);
}, FTricks::Shown);
