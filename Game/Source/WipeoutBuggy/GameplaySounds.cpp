// Small details share two moving voices, irrespective of the size of the wave.
#include "SoundBoard.h"
#include "PhoneUnseen.h"
#include "BuggyPawn.h"
#include "Components/AudioComponent.h"
#include "Crowd.h"
#include "GameSettings.h"
#include "Kismet/GameplayStatics.h"
#include "RoundGame.h"
#include "SoundFile.h"
#include "Sound/SoundWave.h"
#include "SpeedSwitches.h"
#include "TowerActor.h"

bool ARoundGame::Detail(FName Family, const FVector& At, float Gap, bool bVoice, float Pitch)
{
	return Sounds && Sounds->Detail(Family, &At, Gap, bVoice, Pitch);
}

bool ARoundGame::Detail2D(FName Family, float Gap)
{
	return Sounds && Sounds->Detail(Family, nullptr, Gap, false, 1.f);
}

bool USoundBoard::Detail(FName Family, const FVector* At, float Gap, bool bVoice, float Pitch)
{
	if (!bDetails || !Round || !Round->Crowd() || FSpeedLab::bNoSounds) return false;
	const double Now = Round->Crowd()->Clock();
	// Even simultaneous hits from many towers only make one request. The file's own gap still applies.
	if (Now < NextDetail.FindRef(Family) || (bVoice && Now < NextVoice)) return true;
	const double MaxDetailSq = FPhoneUnseen::SoundCull() ? (4500.0 * 4500.0) : (6000.0 * 6000.0);
	if (At && (!Round->Car() || FVector::DistSquared2D(*At, Round->Car()->GetActorLocation()) > MaxDetailSq)) return true;
	if (bVoice) NextVoice = Now + 4.;
	// Heavy waves can produce hundreds of gear hits and pecks together. Leave space for the alarms.
	if (At && (Family == "tough_hit" || Family == "flamingo_peck" || Family == "breaker_step" || Family == "bolt_jump"))
	{
		if (Now < NextImpact) return true;
		NextImpact = Now + .15;
	}
	if (Family == "flop_lands")
	{
		if (FSound* Fall = Find("flop_falls"))
			for (const auto& Sound : Fall->Now) if (Sound.IsValid()) Sound->FadeOut(.02f, 0.f);
		DuckTime = FMath::Max(DuckTime, .6f);
	}
	NextDetail.Add(Family, Now + Gap);
	if (At) Round->Noise(Family, *At, bVoice ? .52f : .65f, Pitch);
	else Round->Noise2D(Family, .78f);
	return IsThere(Family);
}

void FNearbySound::Offer(FName Name, const FVector& Where, double D2, float Radius, float Level, int32 Rank, float Tone)
{
	if (D2 >= Radius * Radius || Rank < Priority || (Rank == Priority && D2 >= Distance)) return;
	Family = Name; At = Where; Distance = D2; Priority = Rank;
	Volume = Level * (1.f - float(D2) / (Radius * Radius));
	Pitch = Tone; bOnCar = false;
}

void FNearbySound::Ride(FName Name, float Level)
{
	Family = Name; Volume = Level; Pitch = 1.f; Priority = 3; bOnCar = true;
}

FName FSpecialEnemies::NearbyLoop(const FSurfer& S, float& Tone) const
{
	const FJob* J = Find(S);
	if (!J || S.bSwinging) return NAME_None;
	switch (J->Is)
	{
	case ESpecialJob::Thief:
		if (J->Phase == 2) return "comber_flees_loop";
		Tone = .85f + .35f * FMath::Clamp(J->Sack / FMath::Max(Num("SackXp"), 1.f), 0.f, 1.f);
		if (!J->Phase) return "comber_loop";
		break;
	case ESpecialJob::Sneak: if (!J->bFound && !J->Phase) return "sneak_loop"; break;
	case ESpecialJob::Builder: if (J->Phase == 1 && J->Shown == "Build_Dig" && !IsRobbed(*J)) return "builder_loop"; break;
	case ESpecialJob::Balloon: if (Crowd->InAir(S) && !J->bPopsAll) return "balloon_loop"; break;
	case ESpecialJob::Hitcher: if (J->Phase == 2) return "hitch_ride_loop"; break;
	case ESpecialJob::Twin:
		if (J->bLeads && !J->bHangs)
			if (const FJob* Other = Jobs.Find(J->Partner); Other && !Other->bHangs) return "twins_loop";
		break;
	case ESpecialJob::Roller:
		if (!J->bNoTire && J->Phase <= 1)
		{
			Tone = FMath::Clamp(S.ClipRate, .8f, 1.35f);
			return "tire_loop";
		}
		break;
	default: break;
	}
	return NAME_None;
}

void FNearbySounds::Listen(const ARoundGame& Game, const FSurfer& S, const FVector& Car)
{
	const double D2 = FVector::DistSquared2D(S.Pos, Car);
	if (D2 > 9000. * 9000. || !ACrowd::IsFoe(S)) return;
	const ACrowd& C = *Game.Crowd();
	const bool bStopped = C.Clock() < S.StopUntil;
	const FName Kind = S.Info->Name;
	static const FName Van("SurfVan"), Giant("BoardGiant"), Leader("SurferLeader"), Kid("SmallSurfer"), Hunter("CarHunter"),
		Flyer("KiteSurfer"), Coat("CrowdCarrier"), Stomper("TowerBreaker"), Plain("Surfer");
	if (Kind == Plain) return;
	if (Kind == Giant && bStopped && C.Clock() >= S.FrozenUntil) Enemy.Offer("tiny_stunned_loop", S.Pos, D2, 9000, .6f, 4);
	if (S.Mood == ESurferMood::Held && Kind == "Hitchhiker" && Enemy.Priority < 4)
	{
		float Tone = 1.f;
		if (const FName Ride = C.Special.NearbyLoop(S, Tone); !Ride.IsNone()) Enemy.Ride(Ride, .4f);
	}
	if (bStopped || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Slide || S.Mood == ESurferMood::Held) return;
	const bool bRuns = S.Clip == ESurferClip::Run && S.ClipRate > 0.f;
	const auto Nearest = [&](const FSurfer*& Pick) { if (!Pick || D2 < FVector::DistSquared2D(Pick->Pos, Car)) Pick = &S; };
	if (Kind == Van)
	{
		const bool bRam = S.Boss.Act == EBossAct::Charge;
		if (bRam || (S.Boss.Act == EBossAct::None && bRuns)) Enemy.Offer("van_drive_loop", S.Pos, D2, 9000, .6f, 4, bRam ? 1.35f : .95f);
	}
	else if (Kind == Flyer && C.InAir(S))
	{
		Enemy.Offer("kite_fly_loop", S.Pos, D2, 4500, .38f);
		if (D2 < 3500. * 3500.) Nearest(Kite);
	}
	else if (Kind == Leader && S.Mood != ESurferMood::HitTank) Enemy.Offer("leader_loop", S.Pos, D2, 7000, .45f, 1);
	else if (Kind == Hunter && bRuns) Enemy.Offer("goose_run_loop", S.Pos, D2, 4500, .44f, 1);
	else if (Kind == Coat && bRuns) Enemy.Offer("carrier_walk_loop", S.Pos, D2, 3200, .32f);
	else if (Kind == Kid && bRuns && D2 < 3000. * 3000.) { ++LittleFeet; Nearest(Small); }
	else if (Kind == Stomper)
	{
		if (bRuns && D2 < 2300. * 2300.) Nearest(Steps);
		if (S.Mood == ESurferMood::HitTower && D2 < 4000. * 4000.)
			if (const ATowerActor* Target = Game.Tower(S.Tower); Target && FVector::DistSquared2D(Target->GetActorLocation(), S.Pos) < 4000. * 4000.) Nearest(Breaker);
	}
	else if (C.Special.HasJobs() && D2 < 5000. * 5000.)
	{
		float Tone = 1.f;
		const FName Sound = C.Special.NearbyLoop(S, Tone);
		if (!Sound.IsNone()) Enemy.Offer(Sound, S.Pos, D2, Sound == "sneak_loop" ? 3500 : 5000, .38f, Sound == "comber_flees_loop" ? 2 : 0, Tone);
	}
}

void USoundBoard::Nearby(const FNearbySounds& Sounds, const FVector& Car)
{
	const ACrowd& C = *Round->Crowd();
	const double Now = C.Clock();
	FNearbySound& Enemy = WantedNear[0];
	Enemy = Sounds.Enemy;
	if (Sounds.LittleFeet >= 3)
	{
		const FVector At = Sounds.Small->Pos;
		Enemy.Offer("small_run_loop", At, FVector::DistSquared2D(At, Car), 3000, .32f * FMath::Min(1.f, Sounds.LittleFeet / 15.f));
	}
	if (Enemy.Priority < 4 && C.Newer.Chains.Holding()) Enemy.Ride("chain_cancan_loop", .38f);
	if (Sounds.Breaker) Round->Detail("breaker_growl", Sounds.Breaker->Pos, 5.f, true);
	if (Sounds.Kite) Round->Detail("kite_voice", Sounds.Kite->Pos, 6.f, true);
	if (Sounds.Steps) Round->Detail("breaker_step", Sounds.Steps->Pos, .33f);

	FNearbySound& Tower = WantedNear[1];
	Tower = FNearbySound();
	for (const ATowerActor* T : Round->AllTowers())
	{
		if (!T || T->bTowed || !T->Info) continue;
		const FVector P = T->GetActorLocation();
		const double D2 = FVector::DistSquared2D(P, Car);
		if (T->IsBroken()) Tower.Offer("tower_down_loop", P, D2, 6000, .45f, 2);
		else if (C.Special.Sleeps(*T))
		{
			if (C.Special.Snores(*T)) Tower.Offer("lullaby_snore_loop", P, D2, 6000, .5f, 2);
		}
		else if (T->bBeamOn) Tower.Offer("cannon_beam_loop", P, D2, 4500, .42f, 1, T->BeamTone());
		else if (T->Info->Name == "GiantFan") Tower.Offer("fan_blades_loop", P, D2, 2200, .25f, 0, T->Tier[0] >= 6 ? .75f : 1.f);
		else if (T->Info->Name == "LightningTower")
		{
			if (Now < T->RainUntil) Tower.Offer("bolt_cloud_loop", T->RainAt, FVector::DistSquared2D(T->RainAt, Car), 3500, .35f, 1);
			if (!T->bReleased && T->Charge > 0.f && T->Stat("BatteryPerSecond") > 0.f)
			{
				const float Full = FMath::Min(1.f, T->Charge / (60.f * T->Stat("BatteryPerSecond")));
				Tower.Offer("bolt_battery_loop", P, D2, 3000, .3f, 1, .7f + .7f * Full);
			}
			else Tower.Offer("bolt_idle_loop", P, D2, 1800, .22f);
		}
	}
	for (const FTornado& T : Round->Tornadoes)
		if (Now < T.Until)
		{
			const FVector P(T.At.X, T.At.Y, Car.Z);
			Tower.Offer("fan_tornado_loop", P, FVector::DistSquared2D(P, Car), 4500, .42f, 1);
		}
}

void USoundBoard::FollowNearby(float Dt, bool bFighting)
{
	if (bDetails && Round->Car())
	{
		const float Boost = Round->Car()->GetState().Boost;
		if (Boost <= .5f) bBoostUsed = true;
		if (Boost >= 1.f && bBoostUsed)
		{
			bBoostUsed = false;
			if (bFighting) Round->Detail2D("boost_full", 3.f);
		}
	}
	const bool bQuiet = Round->CarHealth() <= Round->CarMax() * .3f || Round->TankLook() == 2 || Round->Crowd()->Boss();
	for (int32 i = 0; i < 2; ++i)
	{
		if (!bDetails || !bFighting) WantedNear[i] = FNearbySound();
		FNearbySound Pick = WantedNear[i];
		if (i == 1 && bDetails && bFighting)
		{
			if (Round->Trick.Surfing()) Pick.Ride("crowdsurf_loop", .52f);
			else if (Round->FlyBonus() > 0.f) Pick.Ride("fan_circus_loop", .46f);
		}
		// Finish fading out before reusing a slot, even if the nearest source changes every check.
		FName& Playing = PlayingNear[i];
		if (!Playing.IsNone() && Playing != Pick.Family)
		{
			Loop(Playing, 0.f, Dt, 4.f);
			if (const FSound* S = Find(Playing); S && S->Level > 0.f) continue;
		}
		Playing = Pick.Family;
		if (!Playing.IsNone()) Loop(Playing, Pick.Volume * (bQuiet && Pick.Priority < 3 ? .35f : 1.f), Dt, 2.5f, Pick.bOnCar ? nullptr : &Pick.At, Pick.Pitch);
	}
}

// Preview a single version in 2D, also when F1 has paused play. No game cooldowns or permanent loops.
bool USoundBoard::Audition(FName Family)
{
	if (!IsThere(Family)) return false;
	if (Sample.IsValid()) Sample->Stop();
	Sample = nullptr;
	SampleName = Family;
	SampleUntil = FSoundFile::Clock() + 5.;
	AuditionTick();
	return true;
}

void USoundBoard::AuditionTick()
{
	if (SampleName.IsNone() && !Sample.IsValid()) return;
	if (FSoundFile::Clock() >= SampleUntil)
	{
		if (Sample.IsValid()) Sample->Stop();
		Sample = nullptr; SampleName = NAME_None;
		return;
	}
	if (SampleName.IsNone()) return;
	FSound* S = Find(SampleName);
	if (!S) return;
	if (USoundWave* Wave = FileIfHere(*S, 0))
	{
		Sample = UGameplayStatics::SpawnSound2D(Place, Wave, EffectVolume * FGameSettings::Live.Effects);
		SampleUntil = FSoundFile::Clock() + FMath::Max(S->Seconds, .1f);
		SampleName = NAME_None;
	}
}
