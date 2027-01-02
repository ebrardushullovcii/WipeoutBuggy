#include "RaceSound.h"
#include "PhoneSleep.h"
#include "MapMusic.h"
#include "BuggyPawn.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Engine/Engine.h"
#include "GameSettings.h"
#include "Kismet/GameplayStatics.h"
#include "RaceDirector.h"
#include "RaceRival.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWave.h"

// Names for the import, which only takes what is written here:
// "race_countdown" "music_race" "music_title" "music_title_new" "music_title_own" "race_item_box" "race_balloon_throw" "race_balloon_burst" "race_banana_drop" "race_banana_slip" "race_wave_roll" "race_wave_hit"
// "race_gull_call" "race_gull_grab" "race_gull_laugh" "bridge_creak" "bridge_fall" "bridge_crash" "bridge_flat" "race_overtake" "race_overtaken" "race_final" "race_final_loop"
// "race_finish_win" "race_finish_lose" "race_crowd_loop" "race_crowd_cheer" "race_crowd_ooh" "dart_engine_loop" "float_engine_loop" "tug_engine_loop" "dart_pass" "float_pass" "tug_pass"
// "ram_dart_light" "ram_dart_hit" "ram_dart_off" "ram_float_light" "ram_float_hit" "ram_float_off" "ram_tug_light" "ram_tug_hit" "ram_tug_off" "car_hit" "car_wrecked" "beach_loop"
// "ui_hop" "ui_click" "ui_pause" "ui_resume"

namespace
{
	/** What a race borrows from the rounds. A name that is missing here stays silent in that race. Game/Tools/test_race_sounds.py compares this with the code. */
	const TMap<FName, TSet<FName>>& Borrowed()
	{
		static const TMap<FName, TSet<FName>> Map = {
			{ "FinalBoardingCall", { "topps_final_whistle" } },
			{ "PipeDream", {
				"drain_open", "whirlpool_geyser", "castle_flag", "walkabout_gulp", "surfer_voice_wipeout", "cannon_splash", "surfer_voice_cheer", // the bathtub
				"rubber_boing", "small_voice_hurt", "palm_leave", "tiny_step", // the sneaking forest
				"guard_snore", "bubble_pop", "boots_step", "lifeguard_whistle", "kraken_paper" } }, // the toll booth
		};
		return Map;
	}
}

bool URaceSound::Borrows(FName Track, FName Name)
{
	const TSet<FName>* Names = Borrowed().Find(Track);
	return Names && Names->Contains(Name);
}

void URaceSound::Say(FName Name, const FVector* At, float Volume, float Pitch)
{
	if (!All.IsEmpty() && !Find(Name) && !Missing.Contains(Name))
	{
		Missing.Add(Name);
		UE_LOG(LogTemp, Warning, TEXT("RaceSound: %s stays silent. It isn't imported, or RaceSound.cpp doesn't list it for this race"), *Name.ToString());
	}
	Start(Name, At, Volume, Pitch);
}

const TCHAR* URaceSound::Kind(FName Type) { return Type == "Board" ? TEXT("dart") : Type == "Boat" ? TEXT("tug") : TEXT("float"); }

void URaceSound::Begin(ARaceDirector* InRace)
{
	Race = InRace;
	Open(InRace, true);
	Near = NewObject<USoundAttenuation>(this);
	Near->Attenuation.AttenuationShapeExtents = FVector(500.f);
	Near->Attenuation.FalloffDistance = 4500.f;
	Near->Attenuation.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound;
	for (const FRacer& X : Race->GetRacers())
	{
		Passed.Add(-10.f);
		Motor.AddDefaulted();
		Motors.Add(nullptr);
		if (!X.Rival) continue;
		const FString Name = FString(Kind(X.Type.Name)) + TEXT("_engine_loop");
		FSound* S = Find(*Name);
		if (!S) continue;
		Motor.Last().File = Name;
		if (!GEngine || !GEngine->UseSound()) continue;
		USoundWave* Wave = LoadedFile(*S, 0);
		if (!Wave) continue;
		Wave->bLooping = true;
		Wave->VirtualizationMode = EVirtualizationMode::PlayWhenSilent; // motors must come back after muting effects
		Motors.Last() = UGameplayStatics::SpawnSoundAttached(Wave, X.Rival->GetRootComponent(), NAME_None, FVector::ZeroVector, EAttachLocation::KeepRelativeOffset, true, 0.01f * FGameSettings::Live.Effects, 1.f, FMath::FRandRange(0.f, 3.5f), Near);
	}
}

void URaceSound::Hush(FName Name, float Seconds)
{
	if (FSound* S = Find(Name)) for (const TWeakObjectPtr<UAudioComponent>& C : S->Now) if (C.IsValid() && C->IsPlaying()) C->FadeOut(Seconds, 0.f);
}

void URaceSound::Hold(bool bOn)
{
	for (const TPair<FName, FSound>& S : All) if (!S.Key.ToString().StartsWith(TEXT("ui_"))) for (const TWeakObjectPtr<UAudioComponent>& C : S.Value.Now) if (C.IsValid()) C->SetPaused(bOn);
	for (const auto& L : Loops) if (L.Value) L.Value->SetPaused(bOn);
	for (UAudioComponent* C : Motors) if (C) C->SetPaused(bOn);
}

void URaceSound::Rewind()
{
	EndRunAudio();
	for (const FName N : { FName("race_countdown"), FName("race_final"), FName("race_finish_win"), FName("race_finish_lose") }) Hush(N, 0.1f);
	for (const FName N : { FName("music_race"), FName("race_final_loop") }) { Loop(N, 0.f, 1.f, 100.f); }
	for (const FName& N : FMapMusic::Titles()) Loop(N, 0.f, 1.f, 100.f);
	Final = DoneFor = -1.f; FinalPitch = 1.f; LastClock = -10.f;
	LastPlace = 8; PlaceAt = -10.f; RaceFollowAccum = 0.f;
	bCounted = bMusic = false;
	for (float& P : Passed) P = -10.f; // the race clock starts again, so an old pass must not keep a rival silent
}

void URaceSound::Loop2(FName Name, float Want, float Pitch, float Dt, float Rate)
{
	Loop(Name, Want, Dt, Rate);
	LoopPitch.Add(Name, Pitch);
	if (const TObjectPtr<UAudioComponent>* C = Loops.Find(Name)) if (*C) (*C)->SetPitchMultiplier(Pitch);
}

void URaceSound::Finish(bool bWon)
{
	DoneFor = 0.f;
	Hush("race_final", 0.06f);
	Say(bWon ? "race_finish_win" : "race_finish_lose");
	const FVector End = Race->GetTrack()->At(Race->GetTrack()->Length);
	Say("race_crowd_cheer", &End, bWon ? 1.f : 0.6f);
}

void URaceSound::FollowRace(float Dt)
{
	if (!Race || !Race->GetTrack() || All.IsEmpty()) return;
	const ERacePhase Phase = Race->GetPhase();
	const FRacer* Me = Race->GetPlayer();
	const float SoundStep = FPhoneSleep::SoundStep();
	const bool bNearFinalCue = (Phase == ERacePhase::Race && Final < 0.f && Me && !Me->bFinished && (Race->GetTrack()->Length - Me->Spot.S) < 310.f);
	if (SoundStep > 0.f && Phase != ERacePhase::Count && !bNearFinalCue)
	{
		RaceFollowAccum += Dt;
		if (RaceFollowAccum < SoundStep) return;
		Dt = RaceFollowAccum;
		RaceFollowAccum = 0.f;
	}
	else
	{
		RaceFollowAccum = 0.f;
	}
	const float Clock = Race->GetClock();

	// ---- The start. The music comes in on the same beat as GO, three seconds into the countdown.
	if (Phase == ERacePhase::Count && !bCounted && Clock >= -3.f) { bCounted = true; Say("race_countdown"); }
	if (Phase == ERacePhase::Race && !bMusic)
	{
		bMusic = true;
		if (Clock < 1.f) { const FVector Gate = Race->GetTrack()->At(0.f); Say("race_crowd_cheer", &Gate); }
	}

	// ---- The last 300 metres
	if (Phase == ERacePhase::Race && Me && !Me->bFinished)
	{
		const float Left = Race->GetTrack()->Length - Me->Spot.S;
		const float Bar = 4.f / 3.f;
		const bool bBar = Clock >= 0.f && (LastClock < 0.f || FMath::FloorToInt(Clock / Bar) > FMath::FloorToInt(LastClock / Bar));
		if (Final < 0.f && Left < 300.f && Left > 30.f && bBar) { Final = 0.f; Say("race_final"); }
	}
	if (Dt > 0.f) LastClock = Clock;
	if (Final >= 0.f && Phase == ERacePhase::Race) { Final += Dt; FinalPitch = FMath::Min(FinalPitch + Dt * 0.015f, 1.03f); }
	if (DoneFor >= 0.f) DoneFor += Dt;
	const bool bRace = Phase == ERacePhase::Race && bMusic;
	Loop2("music_race", bRace ? 1.f : 0.f, FinalPitch, Dt, bRace ? 100.f : 6.f);
	Loop2("race_final_loop", bRace && Final > 2.667f ? 1.f : 0.f, FinalPitch, Dt, 100.f);
	if (DoneFor > 4.f) Bring(FMapMusic::Title()); // F1 may have picked the other one since the race began
	for (const FName& N : FMapMusic::Titles()) Loop2(N, DoneFor > 4.f && N == FMapMusic::Title() ? 0.8f : 0.f, 1.f, Dt, 1.f);
	Surroundings(0.7f, Dt);
	if (!Me) return;

	// ---- The crowds at the start and the finish
	const float ToGate = FVector::Dist(Me->Pos, Race->GetTrack()->At(0.f)) * 0.01f, ToEnd = FVector::Dist(Me->Pos, Race->GetTrack()->At(Race->GetTrack()->Length)) * 0.01f;
	Loop2("race_crowd_loop", FMath::Square(FMath::Clamp((90.f - FMath::Min(ToGate, ToEnd)) / 65.f, 0.f, 1.f)), 1.f, Dt, 1.5f);

	// ---- Places won and lost
	// In a scramble places change back and forth several times a second. After a call it waits a little and then says how it ended, or nothing if it's the same place again.
	const bool bPlaces = bRace && Clock > 3.f && Me->Fall <= 0.f;
	if (bPlaces && Me->Place != LastPlace && Clock - PlaceAt >= PlacePause)
	{
		PlaceAt = Clock;
		Say(Me->Place < LastPlace ? "race_overtake" : "race_overtaken", nullptr, Me->Place == 1 ? 1.2f : 1.f);
		LastPlace = Me->Place;
	}
	else if (!bPlaces) LastPlace = Me->Place;

	// ---- Seven motors, louder when they come from behind, and a rush of air when somebody passes fast
	const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(Race, 0);
	const FVector Eye = Cam ? Cam->GetCameraLocation() : Me->Pos;
	const FRotationMatrix View(Cam ? Cam->GetCameraRotation() : FRotator::ZeroRotator);
	for (const FRacer& X : Race->GetRacers())
	{
		if (!X.Rival || !Motor.IsValidIndex(X.Id)) continue;
		FTone& T = Motor[X.Id];
		const FVector To = X.Pos - Eye;
		const float Dist = To.Size() * 0.01f, Speed = X.Vel.Size() * 0.01f;
		const bool bBehind = (To | View.GetUnitAxis(EAxis::X)) < 0.f;
		const float Rev = Phase == ERacePhase::Count ? 0.78f + 0.09f * FMath::Max(FMath::Sin(Clock * 4.f + X.Id * 1.7f), 0.f) : FMath::GetMappedRangeValueClamped(FVector2f(0, 20), FVector2f(0.75f, 1.f), Speed) + (X.State().bBoosting || X.Brain.Hunt.IsWarning() ? 0.2f : 0.f);
		T.Pitch = FMath::FInterpTo(T.Pitch, Rev * (0.91f + 0.03f * X.Id), Dt, 6.f);
		const float Loud = X.Down > 0.f || X.Fall > 0.f ? 0.f : (bBehind ? 1.55f : 1.f) * EffectVolume * FGameSettings::Live.Effects;
		T.Volume = Loud * FMath::Square(FMath::Clamp(1.f - (Dist - 5.f) / 45.f, 0.f, 1.f));
		T.Pan = To.GetSafeNormal() | View.GetUnitAxis(EAxis::Y);
		if (UAudioComponent* C = Motors[X.Id]) { C->SetVolumeMultiplier(Loud); C->SetPitchMultiplier(T.Pitch); }

		if (!bRace || X.Fall > 0.f || Me->Fall > 0.f) continue;
		const float Ds = X.Spot.S - Me->Spot.S, Dv = ((X.Vel | X.Spot.Dir) - (Me->Vel | Me->Spot.Dir)) * 0.01f;
		const float Meet = FMath::Abs(Dv) > 4.f ? -Ds / Dv : -1.f;
		if (Meet > 0.f && Meet < 0.75f && Clock - Passed[X.Id] > 2.5f && FMath::Abs(X.Spot.U - Me->Spot.U) < 12.f) { Passed[X.Id] = Clock; Say(*(FString(Kind(X.Type.Name)) + TEXT("_pass")), &X.Pos); }
	}
}

void URaceSound::Tones(TArray<FTone>& Out) const
{
	for (const TPair<FName, FSound>& L : All) if (L.Value.Level > 0.001f) Out.Add({ L.Key.ToString(), L.Value.Level, LoopPitch.FindRef(L.Key), 0.f });
	for (int32 i = 0; i < Motor.Num(); ++i) if (Motor[i].Volume > 0.004f) { FTone T = Motor[i]; T.File += FString::Printf(TEXT("#%d"), i); Out.Add(T); }
}
