#include "DriverVoice.h"
#include "PhonePace.h"
#include "PhoneSleep.h"
#include "BuggyPawn.h"
#include "BuggyTuning.h"
#include "Components/AudioComponent.h"
#include "Engine/World.h"
#include "GameSettings.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/PackageName.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "RaceSound.h"
#include "RoundGame.h"
#include "Sound/SoundWave.h"
#include "SoundBoard.h"
#include "TowerTry.h"
#include "TunePanel.h"

namespace
{
	/** At this much health and below, every hit hurts out loud. The heartbeat starts there too. */
	constexpr float Weak = 30.f;
	/** How fast the car falls, in cm/s². */
	float Pull(const ABuggyPawn& Car) { return FMath::Max(Car.Tuning().Gravity * Car.MapGravity() * 100.f, 1.f); }
}

FName UDriverVoice::Line(FName Driver, EDriverLine What)
{
	static const TMap<FName, const TCHAR*> Files = {
		{ "NanaNitro", TEXT("nana_nitro") }, { "BigTuna", TEXT("big_tuna") }, { "DJCoconut", TEXT("dj_coconut") }, { "CaptainCrumbs", TEXT("captain_crumbs") }, { "Pinchy", TEXT("pinchy") },
		{ "ProfessorPuddle", TEXT("professor_puddle") }, { "TinaTorque", TEXT("tina_torque") }, { "LuckyLou", TEXT("lucky_lou") }, { "SirFloats", TEXT("sir_floats") }, { "Kevin", TEXT("kevin") },
		{ "Brrnard", TEXT("brrnard") }, { "ScaredyCrow", TEXT("scaredy_crow") }, { "BellaForte", TEXT("bella_forte") }, { "CaptainJetlag", TEXT("captain_jetlag") }, { "AuntieGravity", TEXT("auntie_gravity") } };
	static const TCHAR* Moments[] = { TEXT("start"), TEXT("boost"), TEXT("jump"), TEXT("ouch"), TEXT("win"), TEXT("lose") };
	const TCHAR* const* File = Files.Find(Driver);
	return File && What < EDriverLine::Num ? FName(*FString::Printf(TEXT("%s_%s"), *File, Moments[(int32)What])) : NAME_None;
}

bool UDriverVoice::Hello(UObject* World, FName Driver)
{
	static TWeakObjectPtr<UAudioComponent> Last;
	const FName Name = Line(Driver, EDriverLine::Start);
	if (!World || Name.IsNone() || !FGameSettings::Live.bTalk) return false;
	const FString File = FString::Printf(TEXT("%s_%02d"), *Name.ToString(), FMath::RandRange(1, 2));
	USoundWave* Wave = LoadObject<USoundWave>(nullptr, *FString::Printf(TEXT("/Game/Art/Sound/%s.%s"), *File, *File), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Wave) return false;
	if (Last.IsValid()) Last->FadeOut(0.05f, 0.f);
	Last = UGameplayStatics::SpawnSound2D(World, Wave, FGameSettings::Live.Voice * Loud);
	if (Last.IsValid()) Last->bIsUISound = true;
	return true;
}

bool UDriverVoice::Look(FSeen& S)
{
	const UWorld* World = GetWorld();
	const ARaceGameMode* Mode = World ? World->GetAuthGameMode<ARaceGameMode>() : nullptr;
	if (const ARaceDirector* Race = Mode ? Mode->GetDirector() : nullptr)
	{
		const FRacer* Me = Race->GetPlayer();
		if (!Me || !Me->Car || !Race->GetSound()) return false;
		S.Driver = Race->GetDriver(); S.Board = Race->GetSound(); S.Car = &Me->Car->GetState(); S.Gravity = Pull(*Me->Car); S.Health = Me->Health;
		S.bDriving = Race->GetPhase() == ERacePhase::Race && !Me->bFinished && Me->Fall <= 0.f && Me->Down <= 0.f;
		if (RunWas != Race->GetRuns()) { RunWas = Race->GetRuns(); bOverWas = false; ResetRun(S.Health); if (Race->GetPhase() == ERacePhase::Count) Soon(EDriverLine::Start, 0.1f, 2.f); }
		const bool bOver = Race->GetPhase() == ERacePhase::Done;
		// The crowd and the fanfare first. Only the winner has won, like the music sees it.
		if (bOver && !bOverWas) { const bool bWon = Me->bFinished && Me->Place == 1; Soon(bWon ? EDriverLine::Win : EDriverLine::Lose, 1.5f, 5.f); }
		bOverWas = bOver;
		return true;
	}
	const ARoundGame* Round = TowerTry::Round(World);
	if (!Round || !Round->Car() || !Round->GetSounds() || Round->Mood >= 2) return false;
	S.Driver = Round->DriverName(); S.Board = Round->GetSounds(); S.Car = &Round->Car()->GetState(); S.Gravity = Pull(*Round->Car()); S.Health = Round->CarHealth();
	S.bDriving = !Round->IsOver() && !Round->IsBuilding() && !Round->IsPaused();
	if (BeganWas != Round->News.Began) { BeganWas = Round->News.Began; bOverWas = Round->IsOver(); ResetRun(S.Health); Soon(EDriverLine::Start, 0.6f, 3.f); }
	// A bar of the winning tune, or music_lose, which itself starts 1.8 seconds late, and a moment more. The dam has an ending of its own.
	if (Round->IsOver() && !bOverWas && !USoundBoard::bOwnEnd) { if (Round->GetPhase() == ERoundPhase::Won) Soon(EDriverLine::Win, 1.5f, 5.f); else Soon(EDriverLine::Lose, 3.3f, 5.f); }
	bOverWas = Round->IsOver();
	return true;
}

bool UDriverVoice::Say(const FSeen& S, EDriverLine What)
{
	const FName Name = Line(S.Driver, What);
	if (Name.IsNone() || !FGameSettings::Live.bTalk || !S.Board->IsReady(Name)) return false;
	S.Board->Play(Name, nullptr, FGameSettings::Live.Voice * Loud);
	return true;
}

bool UDriverVoice::Now(EDriverLine What)
{
	FSeen S;
	if (!Look(S)) return false;
	const FName Name = Line(S.Driver, What);
	return !Name.IsNone() && S.Board->PreviewDriver(Name, FGameSettings::Live.Voice * Loud);
}

void UDriverVoice::Tick(float Dt)
{
	Super::Tick(Dt);
	if (FPhoneSleep::IsWorldQuiet(GetWorld())) return;
	if (FPhonePace::SkipBetweenWorld()) return;
	if (FPhonePace::IsPacing()) Dt = FPhonePace::StepDt();
	if (FPhoneSleep::SleepIdle())
	{
		SleepAccum += Dt;
		if (SleepAccum < 0.1f) return; // 10 Hz driver voice checks on phone
		Dt = FMath::Min(SleepAccum, 0.25f);
		SleepAccum = 0.f;
	}
	FSeen S;
	if (!Look(S)) return;
	if (Asked != S.Board || AskedFor != S.Driver)
	{
		// Only whoever sits in the car: all of them would be 24 MB for one that talks.
		Asked = S.Board; AskedFor = S.Driver;
		for (int32 i = 0; i < (int32)EDriverLine::Num; ++i) if (const FName Name = Line(S.Driver, (EDriverLine)i); !Name.IsNone()) S.Board->Fetch(Name);
	}
	SinceOuch += Dt; SinceStart += Dt;
	if (Next != EDriverLine::Num)
	{
		if ((Wait -= Dt) <= 0.f && (Say(S, Next) || (Left -= Dt) <= 0.f)) Next = EDriverLine::Num;
	}
	Drive(S, Dt);
}

void UDriverVoice::Drive(const FSeen& S, float Dt)
{
	const float Lost = HealthWas - S.Health;
	HealthWas = S.Health;
	const bool bBoost = S.Car->bBoosting && SinceBoost > 1.f; // letting go for a blink is still the same boost
	SinceBoost = S.Car->bBoosting ? 0.f : SinceBoost + Dt;
	const bool bAir = S.Car->GroundedWheels == 0;
	if (!bAir) bJumpSeen = false;
	if (!S.bDriving) return;

	// More than a scratch, and not the last one: that has its own noise.
	if (Lost > 1.f && S.Health > 0.f && SinceOuch >= OuchPause && (S.Health <= Weak || Dice.FRand() < OuchShare) && Say(S, EDriverLine::Ouch)) SinceOuch = 0.f;

	if (bBoost && Dice.FRand() < BoostShare) Say(S, EDriverLine::Boost);

	// The car starts a little above the ground.
	if (bAir && !bJumpSeen && SinceStart > 2.f && S.Car->AirTime > 0.08f)
	{
		// As far as it goes up, it comes down again. Off a cliff it only shows after a while.
		const float Up = (float)S.Car->Velocity.Z;
		const float Whole = Up > 0.f ? 2.f * (Up / S.Gravity + S.Car->AirTime) : S.Car->AirTime;
		if (Whole >= JumpSeconds) { bJumpSeen = true; Say(S, EDriverLine::Jump); }
	}
}
