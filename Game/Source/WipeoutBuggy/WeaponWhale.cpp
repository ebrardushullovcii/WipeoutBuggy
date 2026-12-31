#include "WeaponBellyFlop.h"
#include "WeaponBouncyWhale.h"

/**
 * Whale drop, and the example for a weapon in its own file. WeaponAct.h explains how to write a new one.
 * A whale jumps out of a whirlpool, lands on the heaviest group and dives into the next one. All of that is in WeaponBellyFlop.h, because the mini evolution does it too.
 */
class FWhaleAct : public FBellyFlopAct
{
public:
	virtual TArray<FName> Pieces() const override { return { "Whale", "Squashed", "Splash", "Warning_Ring", "Whale_Shadow", "Whale_Puddle", "Whale_Pool" }; }
	virtual FPartClips Part() const override { return { TEXT("Signal_Rest"), TEXT("Signal_Call"), 1.f }; }
	virtual void Clear() override { Leaps.Reset(); bJumpNow = false; }

	virtual bool Fire(const FShot& W) override
	{
		bool bJumped = false;
		for (int32 i = 0; i < W.Count; ++i)
			if (Jump(OneOf(W, i), i > 0, 0.45f * i, i ? 6 : 16)) bJumped = true; else if (!i) break; // the calves only come with her
		return bJumped;
	}

	virtual void Move(float Dt) override { MoveLeaps(Dt, Level() > 0 && !IsEvolved() && !FTricks::bTry); }
	virtual void Draw() override { DrawLeaps(); }
};

static TWeaponAct<TEvolvingAct<FWhaleAct, FBouncyWhaleAct>> WhaleDrop(TEXT("WhaleDrop"), TEXT("Whales"));

static FTunePageMaker WhaleLines(TEXT("Weapon strength"), 45, [](FTunePage& P, UTunePanel&)
{
	P.Action(TEXT("Whale drop: one jumps beside the road right now"), [] { FBellyFlopAct::bJumpNow = true; });
	P.Number(TEXT("Whale drop: how far she pushes people away"), TEXT("m"), "WhalePush", 1, 0, 30, 0, [] { return FBellyFlopAct::PushMetres.Mine >= 0.f ? FBellyFlopAct::PushMetres.Mine : FBellyFlopAct::PushMetres.Usual(); }, [](double V) { FBellyFlopAct::PushMetres.Mine = FMath::IsNearlyEqual(float(V), FBellyFlopAct::PushMetres.Usual(), 0.01f) ? -1.f : float(V); }).Starts(FBellyFlopAct::PushMetres.Usual());
	const auto Line = [&P](const TCHAR* Text, const TCHAR* Unit, FName Key, FWhaleNumber& N, double Least, double Most)
	{
		FWhaleNumber* It = &N;
		P.Number(Text, Unit, Key, 5, Least, Most, 0, [It] { return (It->Mine >= 0.f ? It->Mine : It->Usual()) * 100.0; }, [It](double V) { It->Mine = FMath::IsNearlyEqual(float(V / 100.0), It->Usual(), 0.001f) ? -1.f : float(V / 100.0); }).Starts(FMath::RoundToDouble(N.Usual() * 100.0));
	};
	Line(TEXT("Whale drop: how much of the ring is under her belly"), TEXT("%"), "WhaleBelly", FBellyFlopAct::Belly, 20, 100);
	Line(TEXT("Whale drop: damage of the splash around her"), TEXT("%"), "WhaleEdge", FBellyFlopAct::Edge, 0, 100);
	Line(TEXT("Whale drop: size of the calves, all whales after the first"), TEXT("%"), "WhaleCalfSize", FBellyFlopAct::CalfSize, 30, 100);
	Line(TEXT("Whale drop: damage of the calves"), TEXT("%"), "WhaleCalfDamage", FBellyFlopAct::CalfDamage, 0, 100);
}, FTricks::Shown);
