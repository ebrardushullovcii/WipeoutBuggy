#pragma once

#include "BossMoves.h"
#include "MapKeep.h"

// The same optional fields for a report and for the last few surfers between nonstop waves.
// Keep times relative to the crowd clock. The clock starts over when loading an older file.
namespace SurferKeep
{
	inline void Wipeout(FMapKeep& K, FSurfer& S, double Now)
	{
		double Left = S.GoneAt - Now;
		K(TEXT("left"), Left, -1., 60.);
		int32 Clip = int32(S.Clip);
		K(TEXT("clip"), Clip, 0, int32(ESurferClip::Num) - 1);
		if (K.Reads()) { S.GoneAt = Now + Left; S.Clip = ESurferClip(Clip); }
		K(TEXT("pos"), S.Pos); K(TEXT("vel"), S.Vel);
		K(TEXT("yaw"), S.Yaw); K(TEXT("spin"), S.Spin); K(TEXT("spinSpeed"), S.SpinSpeed);
		K(TEXT("time"), S.MoodTime); K(TEXT("clipTime"), S.ClipTime); K(TEXT("look"), S.Look, 0.f, 1.f);
		K(TEXT("size"), S.Size, .01f, 20.f); K(TEXT("lift"), S.Lift);
	}

	inline void Fighter(FMapKeep& K, FSurfer& S, double Now, int32 LastRoad, int32 LastTower, bool bBoss, bool bKite, const TArray<FString>* RestNames = nullptr)
	{
		auto Until = [&](const TCHAR* Key, double& End, bool bKeepExpired = false)
		{
			if (K.Reads() ? !K.Has(Key) : End <= (bKeepExpired ? 0. : Now)) return;
			double Left = FMath::Max(0., End - Now);
			K(Key, Left, 0., 10000.);
			if (K.Reads()) End = Now + Left;
		};
		auto Clip = [&](const TCHAR* Key, ESurferClip& Value)
		{
			int32 I = int32(Value);
			K(Key, I, 0, int32(ESurferClip::Num) - 1);
			if (K.Reads()) Value = ESurferClip(I);
		};
		int32 Mood = int32(S.Mood);
		K(TEXT("mood"), Mood, 0, int32(ESurferMood::Roam));
		// The map or weapon takes hold of its own after everyone is back. A ride needs its board.
		if (K.Reads() && ESurferMood(Mood) != ESurferMood::Held && ESurferMood(Mood) != ESurferMood::Gather &&
			(ESurferMood(Mood) != ESurferMood::Ride || S.bSurfsToCar)) S.Mood = ESurferMood(Mood);
		K(TEXT("moodTime"), S.MoodTime, 0.f);
		K(TEXT("wantOff"), S.WantOff, -5000.f, 5000.f); K(TEXT("left"), S.Left);
		K(TEXT("velocity"), S.Vel); K(TEXT("facing"), S.Yaw); K(TEXT("lift"), S.Lift);
		K(TEXT("look"), S.Look, 0.f, 1.f); K(TEXT("size"), S.Size, .01f, 20.f);
		K(TEXT("stuckAt"), S.StuckAt); K(TEXT("stuckTime"), S.StuckTime); K(TEXT("unreachable"), S.OutOfReach);
		K(TEXT("leash"), S.CarLeash); K(TEXT("rode"), S.bRodeToCar);
		K(TEXT("swing"), S.bSwinging); K(TEXT("swingTime"), S.SwingTime); K(TEXT("atCar"), S.bSwingAtCar);
		// A diving kite locks the impact time at takeoff. Do not infer it again from F1 or the ordinary attack clip.
		[&K, bKite](auto& Rider)
		{
			if constexpr (requires { Rider.KiteLands; })
				if (bKite && Rider.bSwinging) K(TEXT("kiteLands"), Rider.KiteLands, 0.f, 10.f);
		}(S);
		int32 Props = S.Props;
		K(TEXT("props"), Props, 0, 255);
		if (K.Reads()) S.Props = uint8(Props);
		int32 Swings = S.RiderSwings;
		K(TEXT("swings"), Swings, 0, 255);
		if (K.Reads()) { S.RiderSwings = uint8(Swings); S.WasYaw = S.Yaw; }
		K(TEXT("tankSlot"), S.TankSlot, INDEX_NONE, 100000);
		K(TEXT("target"), S.Tower, INDEX_NONE, LastTower); K(TEXT("checked"), S.CheckedTower, INDEX_NONE, LastTower);
		K(TEXT("washed"), S.bWashed); K(TEXT("whole"), S.bWhole);
		Clip(TEXT("clip"), S.Clip); K(TEXT("clipTime"), S.ClipTime); K(TEXT("rate"), S.ClipRate, 0.f, 100.f);
		Clip(TEXT("stopClip"), S.StopClip);
		// Spawn rolls a fresh attack delay. An expired delay must stay expired.
		double Attack = FMath::Max(0., S.NextAttack - Now);
		K(TEXT("attack"), Attack, 0., 10000.);
		if (K.Reads()) S.NextAttack = Now + Attack;
		int32 RestIndex = 0;
		if (K.Reads() || S.Tired.Num()) K.List(TEXT("rests"), S.Tired, [RestNames, &RestIndex](FMapKeep& One, TPair<FName, double>& Rest)
		{
			if (One.Reads()) Rest.Value = 0.;
			if (RestNames) One.PutText(TEXT("kind"), (*RestNames)[RestIndex++]);
			else One(TEXT("kind"), Rest.Key);
			One(TEXT("until"), Rest.Value);
		}, 100);
		// SendRiders distinguishes an expired cooldown from a surfer who was never called.
		Until(TEXT("carAgain"), S.CarAgain, true);
		Until(TEXT("rammed"), S.RammedUntil); Until(TEXT("escape"), S.EscapeUntil);
		Until(TEXT("squareUntil"), S.SquareSlowUntil); Until(TEXT("slowUntil"), S.SlowUntil);
		Until(TEXT("angry"), S.AngryUntil); Until(TEXT("stopped"), S.StopUntil); Until(TEXT("stopRest"), S.StopRest);
		Until(TEXT("wet"), S.WetUntil); Until(TEXT("pushRest"), S.PushRest); Until(TEXT("flushRest"), S.FlushRest);
		Until(TEXT("iceRest"), S.IceRest); Until(TEXT("frozen"), S.FrozenUntil); Until(TEXT("burnUntil"), S.BurnUntil);
		Until(TEXT("wrong"), S.WrongUntil); Until(TEXT("hot"), S.HotUntil); Until(TEXT("flat"), S.FlatUntil);
		Until(TEXT("weakUntil"), S.WeakUntil); Until(TEXT("wornUntil"), S.WornUntil); Until(TEXT("litUntil"), S.LitUntil);
		Until(TEXT("dizzy"), S.DizzyUntil); Until(TEXT("bonk"), S.NextBonk); Until(TEXT("down"), S.DownUntil);
		Until(TEXT("stagger"), S.StaggerUntil); Until(TEXT("staggerRest"), S.StaggerRest);
		K(TEXT("squareSlow"), S.SquareSlow, 0.f, 1.f); K(TEXT("slow"), S.Slow, 0.f, 1.f);
		K(TEXT("burn"), S.Burn, 0.f); K(TEXT("burnBy"), S.BurnBy, INDEX_NONE, LastTower);
		K(TEXT("frozenBy"), S.FrozenBy, INDEX_NONE, LastTower); K(TEXT("icedBy"), S.IcedBy, INDEX_NONE, LastTower);
		K(TEXT("brittle"), S.Brittle, 0.f); K(TEXT("smash"), S.Smash, 0.f);
		K(TEXT("shatter"), S.ShatterShare, 0.f); K(TEXT("radius"), S.ShatterRadius, 0.f, 10000.f);
		K(TEXT("back"), S.BackLeft); K(TEXT("weak"), S.Weak, 0.f); K(TEXT("worn"), S.Worn, 0.f);
		K(TEXT("lit"), S.LitTaken, 0.f); K(TEXT("downTaken"), S.DownTaken, 0.f);
		K(TEXT("dizzyDamage"), S.DizzyDamage, 0.f); K(TEXT("dizzyBy"), S.DizzyBy, INDEX_NONE, LastTower);
		if (!bBoss) return;

		FBossState& B = S.Boss;
		int32 Act = int32(B.Act);
		if (Act <= int32(EBossAct::Tantrum)) K(TEXT("act"), Act, 0, int32(EBossAct::Tantrum));
		if (K.Reads()) B.Act = EBossAct(Act);
		if (B.Act == EBossAct::Show)
		{
			if (K.Reads()) B.Shows = ESurferClip::Run;
			Clip(TEXT("show"), B.Shows);
		}
		K(TEXT("actTime"), B.Time, 0.f); K(TEXT("haste"), B.Haste, 0.f, 100.f);
		K(TEXT("wait0"), B.Wait[0]); K(TEXT("wait1"), B.Wait[1]); K(TEXT("wait2"), B.Wait[2]);
		K(TEXT("count"), B.Count, 0, 10000); K(TEXT("aim"), B.Aim);
		K(TEXT("from"), B.From); K(TEXT("to"), B.To); K(TEXT("long"), B.Long, 0.f);
		K(TEXT("toRoad"), B.Road, INDEX_NONE, LastRoad); K(TEXT("toAlong"), B.Along, 0.f);
		K(TEXT("toTower"), B.Tower, INDEX_NONE, LastTower);
		K(TEXT("falls"), B.bFalls); K(TEXT("under"), S.bUnder);
		Until(TEXT("until"), B.Until); Until(TEXT("rest"), B.Rest);
		// The captain samples 41 heights for a flight between roads.
		if (K.Reads()) B.Path.Reset();
		int32 N = B.Path.Num();
		K(TEXT("pathSize"), N, 0, 41);
		if (K.Reads()) B.Path.SetNumZeroed(N);
		for (int32 i = 0; i < N; ++i) K(*FString::Printf(TEXT("high%d"), i), B.Path[i]);
	}
}
