// Road Trip sound routing, boss signs, anti-fatigue rate limits, and mix priority in thick crowds.
#include "TripSound.h"
#include "RoadTrip.h"
#include "SoundBoard.h"
#include "SoundFile.h"
#include "TripTables.h"
#include "TunePanel.h"

namespace
{
	TArray<FTripSoundCue> Rows;
	TMap<FName, int32> ByEvent;
	bool bActive = false;
	float CrowdDuckLeft = 0.f;
	TMap<FName, double> LastAt;
	TMap<FName, TArray<double>> RecentAt;
	int32 AuditionIndex = 0;

	void EnsureLoaded()
	{
		if (!Rows.IsEmpty()) return;
		TripTables::Read(TEXT("trip_sound.csv"), [](const FDataRow& R)
		{
			FTripSoundCue C;
			C.Event = R.Name("Event");
			C.Sound = R.Name("Sound");
			if (C.Event.IsNone() || C.Sound.IsNone()) return;
			C.Volume = FMath::Max(R.Num("Volume"), 0.05f);
			C.Pitch = FMath::Max(R.Num("Pitch"), 0.25f);
			C.MinGap = FMath::Max(R.Num("MinGap"), 0.f);
			C.MaxPerMin = FMath::Max(FMath::RoundToInt(R.Num("MaxPerMin")), 0);
			C.Category = R.Name("Category");
			C.Duck = FMath::Max(R.Num("Duck"), 0.f);
			ByEvent.Add(C.Event, Rows.Num());
			Rows.Add(C);
		});
	}

	float DbToLin(float Db) { return FMath::Pow(10.f, Db / 20.f); }

	bool AllowPlay(const FTripSoundCue& Cue, double Now)
	{
		if (Cue.MinGap > 0.f)
		{
			if (const double* Was = LastAt.Find(Cue.Event); Was && Now - *Was < Cue.MinGap) return false;
		}
		if (Cue.MaxPerMin > 0 && TripSound::FatigueCapScale > 0.f)
		{
			const int32 Cap = FMath::Max(1, FMath::RoundToInt(Cue.MaxPerMin * TripSound::FatigueCapScale));
			TArray<double>& Stamps = RecentAt.FindOrAdd(Cue.Event);
			Stamps.RemoveAll([Now](double T) { return Now - T > 60.0 || T > Now + 1.0; });
			if (Stamps.Num() >= Cap) return false;
			Stamps.Add(Now);
		}
		LastAt.Add(Cue.Event, Now);
		return true;
	}

	FName BossPhaseSound(FName BossName)
	{
		static const TMap<FName, FName> Map = {
			{ "SurfVan", "van_horn" }, { "SharkRider", "shark_rider_bite" }, { "BoardGiant", "tiny_hurt" },
			{ "KiteCaptain", "kite_captain_up" }, { "LordThermidor", "thermidor_bell" }, { "BigBrenda", "brenda_crow" },
			{ "ExcessBaggage", "baggage_growl" }, { "CuckooKlaus", "klaus_midnight" }, { "PlanetGouda", "gouda_burp" },
			{ "SurferKing", "king_tantrum" }
		};
		const FName* Found = Map.Find(BossName);
		return Found ? *Found : FName("king_tantrum");
	}

	FName BossOpenSound(FName BossName)
	{
		static const TMap<FName, FName> Map = {
			{ "SurfVan", "van_hit_weak" }, { "SharkRider", "shark_rider_hurt" }, { "BoardGiant", "tiny_hurt" },
			{ "KiteCaptain", "kite_captain_hurt" }, { "LordThermidor", "thermidor_tip" }, { "BigBrenda", "brenda_wakes" },
			{ "ExcessBaggage", "baggage_timber" }, { "CuckooKlaus", "klaus_stopped" }, { "PlanetGouda", "gouda_sits" },
			{ "SurferKing", "king_hurt" }
		};
		const FName* Found = Map.Find(BossName);
		return Found ? *Found : FName("van_hit_weak");
	}

	FName BossDefeatSound(FName BossName)
	{
		static const TMap<FName, FName> Map = {
			{ "SurfVan", "van_breakdown" }, { "SharkRider", "shark_rider_beaten" }, { "BoardGiant", "tiny_wipeout" },
			{ "KiteCaptain", "kite_captain_beaten" }, { "LordThermidor", "thermidor_beaten" }, { "BigBrenda", "brenda_beaten" },
			{ "ExcessBaggage", "baggage_beaten" }, { "CuckooKlaus", "klaus_beaten" }, { "PlanetGouda", "gouda_beaten" },
			{ "SurferKing", "king_wipeout" }
		};
		const FName* Found = Map.Find(BossName);
		return Found ? *Found : FName("wave_clear");
	}

	FName BossSignEvent(FName Act)
	{
		static const TMap<FName, FName> Map = {
			{ "Charge", "BossSignCharge" }, { "Slam", "BossSignSlam" }, { "Rain", "BossSignRain" },
			{ "Summon", "BossSignSummon" }, { "Drop", "BossSignDrop" }, { "Arena", "BossSignArena" },
			{ "Donuts", "BossSignDonuts" }, { "Fins", "BossSignFins" }, { "Rows", "BossSignRows" },
			{ "Swing", "BossSignSwing" }, { "Bombs", "BossSignBombs" }, { "Pincers", "BossSignPincers" },
			{ "Carousel", "BossSignCarousel" }, { "Clock", "BossSignClock" }, { "Ripples", "BossSignRipples" }
		};
		const FName* Found = Map.Find(Act);
		return Found ? *Found : FName("BossSignCharge");
	}

	FName BossActOverride(FName BossName, FName Act)
	{
		if (Act == "Charge")
		{
			if (BossName == "LordThermidor") return "thermidor_clack";
			if (BossName == "BigBrenda") return "brenda_flap";
			if (BossName == "ExcessBaggage") return "baggage_leans";
			if (BossName == "SurferKing") return "king_wave";
		}
		else if (Act == "Slam")
		{
			if (BossName == "LordThermidor") return "thermidor_bump";
			if (BossName == "CuckooKlaus") return "klaus_boot";
			if (BossName == "PlanetGouda") return "gouda_land";
			if (BossName == "SurferKing") return "king_drop";
		}
		else if (Act == "Drop" && BossName == "ExcessBaggage") return "baggage_unpack";
		else if (Act == "Summon")
		{
			if (BossName == "KiteCaptain") return "kite_captain_up";
			if (BossName == "BigBrenda") return "brenda_crow";
			if (BossName == "SurferKing") return "king_plug";
		}
		else if (Act == "Rain")
		{
			if (BossName == "LordThermidor") return "thermidor_pour";
			if (BossName == "BigBrenda") return "brenda_aims";
			if (BossName == "ExcessBaggage") return "baggage_socks";
			if (BossName == "PlanetGouda") return "gouda_swing";
		}
		return NAME_None;
	}

	// ---- F1 menu controls (Sound page, visible and live during play)
	FTunePageMaker TripSoundPage(TEXT("Sound"), 56, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Number(TEXT("Road Trip events loudness"), TEXT("%"), "TripSoundMix", 5, 0, 200, 0,
			[] { return TripSound::MixGain * 100.0; }, [](double V) { TripSound::MixGain = float(V / 100.0); }).Starts(100);
		P.Number(TEXT("Road Trip boss signs boost"), TEXT("dB"), "TripBossSignBoost", .5, -6, 9, 1,
			[] { return TripSound::BossSignBoostDb; }, [](double V) { TripSound::BossSignBoostDb = float(V); }).Starts(3.5);
		P.Number(TEXT("Road Trip driver voice boost in crowds"), TEXT("dB"), "TripVoiceBoost", .5, -6, 15, 1,
			[] { return TripSound::DriverVoiceBoostDb; }, [](double V) { TripSound::DriverVoiceBoostDb = float(V); }).Starts(11.5);
		P.Number(TEXT("Road Trip crowd loudness at full density"), TEXT("%"), "TripCrowdFloor", 5, 10, 100, 0,
			[] { return TripSound::CrowdEaseFloor * 100.0; }, [](double V) { TripSound::CrowdEaseFloor = float(V / 100.0); }).Starts(28);
		P.Number(TEXT("Road Trip crowd ducking under boss signs and voice"), TEXT("dB"), "TripCrowdDuck", .5, -14, 0, 1,
			[] { return TripSound::CrowdDuckDb; }, [](double V) { TripSound::CrowdDuckDb = float(V); }).Starts(-6);
		P.Number(TEXT("Road Trip coin and stunt rate cap"), TEXT("x"), "TripFatigueCap", .25, 0, 4, 2,
			[] { return TripSound::FatigueCapScale; }, [](double V) { TripSound::FatigueCapScale = float(V); }).Starts(1);
		P.Action(TEXT("Road Trip: audition next event sound"), [Me]
		{
			const TArray<FTripSoundCue>& List = TripSound::All();
			if (List.IsEmpty()) return;
			const FTripSoundCue& Cue = List[AuditionIndex % List.Num()];
			AuditionIndex = (AuditionIndex + 1) % List.Num();
			if (ARoadTrip* R = ARoadTrip::In(Me->World())) TripSound::Play2D(*R, Cue.Event);
			else Me->Say(FString::Printf(TEXT("%s -> %s"), *Cue.Event.ToString(), *Cue.Sound.ToString()));
		}, []
		{
			const TArray<FTripSoundCue>& List = TripSound::All();
			if (List.IsEmpty()) return FString(TEXT("None"));
			const FTripSoundCue& Cue = List[AuditionIndex % List.Num()];
			return FString::Printf(TEXT("%s (%s)"), *Cue.Event.ToString(), *Cue.Sound.ToString());
		}).Live();
	});
}

const TArray<FTripSoundCue>& TripSound::All()
{
	EnsureLoaded();
	return Rows;
}

const FTripSoundCue* TripSound::Find(FName Event)
{
	EnsureLoaded();
	const int32* Index = ByEvent.Find(Event);
	return Index && Rows.IsValidIndex(*Index) ? &Rows[*Index] : nullptr;
}

void TripSound::Reload()
{
	Rows.Reset();
	ByEvent.Reset();
	EnsureLoaded();
}

bool TripSound::Active() { return bActive; }

void TripSound::Begin(ARoadTrip&)
{
	EnsureLoaded();
	bActive = true;
	CrowdDuckLeft = 0.f;
	LastAt.Reset();
	RecentAt.Reset();
}

void TripSound::End()
{
	bActive = false;
	CrowdDuckLeft = 0.f;
	LastAt.Reset();
	RecentAt.Reset();
}

void TripSound::Step(float Dt)
{
	if (CrowdDuckLeft > 0.f) CrowdDuckLeft = FMath::Max(0.f, CrowdDuckLeft - Dt);
}

bool TripSound::Play(ARoadTrip& Trip, FName Event, const FVector* At, float VolumeScale, float PitchScale)
{
	const FTripSoundCue* Cue = Find(Event);
	if (!Cue) return false;
	USoundBoard* Board = Trip.GetSounds();
	if (!Board) return false;
	const double Now = FSoundFile::Clock();
	if (!AllowPlay(*Cue, Now)) return false;
	float Vol = Cue->Volume * VolumeScale * MixGain;
	if (Cue->Category == "BossSign") Vol *= DbToLin(BossSignBoostDb);
	if (Cue->Duck > 0.f) CrowdDuckLeft = FMath::Max(CrowdDuckLeft, Cue->Duck);
	Board->Play(Cue->Sound, At, Vol, Cue->Pitch * PitchScale);
	return true;
}

bool TripSound::Play2D(ARoadTrip& Trip, FName Event, float VolumeScale, float PitchScale)
{
	return Play(Trip, Event, nullptr, VolumeScale, PitchScale);
}

bool TripSound::PlayAt(ARoadTrip& Trip, FName Event, const FVector& At, float VolumeScale, float PitchScale)
{
	return Play(Trip, Event, &At, VolumeScale, PitchScale);
}

void TripSound::BossArrive(ARoadTrip& Trip, FName BossName)
{
	const FName Event(*FString::Printf(TEXT("BossArrive_%s"), *BossName.ToString()));
	if (!Play2D(Trip, Event)) Play2D(Trip, "BossArrive_SurfVan");
}

void TripSound::BossPhase(ARoadTrip& Trip, FName BossName, const FVector& At)
{
	const FTripSoundCue* Cue = Find("BossPhase");
	USoundBoard* Board = Trip.GetSounds();
	if (!Cue || !Board) return;
	if (!AllowPlay(*Cue, FSoundFile::Clock())) return;
	CrowdDuckLeft = FMath::Max(CrowdDuckLeft, Cue->Duck);
	Board->Play(BossPhaseSound(BossName), nullptr, Cue->Volume * MixGain * DbToLin(BossSignBoostDb), Cue->Pitch);
}

void TripSound::BossSign(ARoadTrip& Trip, FName BossName, FName Act, const FVector& At)
{
	const FName Event = BossSignEvent(Act);
	const FTripSoundCue* Cue = Find(Event);
	USoundBoard* Board = Trip.GetSounds();
	if (!Cue || !Board) return;
	if (!AllowPlay(*Cue, FSoundFile::Clock())) return;
	const FName Override = BossActOverride(BossName, Act);
	const FName Sound = Override.IsNone() ? Cue->Sound : Override;
	if (Cue->Duck > 0.f) CrowdDuckLeft = FMath::Max(CrowdDuckLeft, Cue->Duck);
	// Play 2D for critical boss telegraphs so spatial falloff never buries a warning under the crowd.
	const FVector* Where = (Act == "Charge" || Act == "Slam" || Act == "Arena" || Act == "Donuts" || Act == "Fins" || Act == "Rows" || Act == "Swing" || Act == "Bombs" || Act == "Pincers" || Act == "Carousel" || Act == "Clock" || Act == "Ripples") ? nullptr : &At;
	Board->Play(Sound, Where, Cue->Volume * MixGain * DbToLin(BossSignBoostDb), Cue->Pitch);
}

void TripSound::BossOpen(ARoadTrip& Trip, FName BossName, const FVector& At)
{
	const FTripSoundCue* Cue = Find("BossOpen");
	USoundBoard* Board = Trip.GetSounds();
	if (!Cue || !Board) return;
	if (!AllowPlay(*Cue, FSoundFile::Clock())) return;
	CrowdDuckLeft = FMath::Max(CrowdDuckLeft, Cue->Duck);
	Board->Play(BossOpenSound(BossName), nullptr, Cue->Volume * MixGain * DbToLin(BossSignBoostDb), Cue->Pitch);
}

void TripSound::BossDefeat(ARoadTrip& Trip, FName BossName)
{
	if (USoundBoard* Board = Trip.GetSounds()) Board->Play(BossDefeatSound(BossName), nullptr, 1.15f * MixGain, 1.f);
	Play2D(Trip, "BossDefeat");
}

void TripSound::Special(ARoadTrip& Trip, FName Driver, const FVector& At)
{
	const FName Event(*FString::Printf(TEXT("Special%s"), *Driver.ToString()));
	if (!PlayAt(Trip, Event, At)) Play2D(Trip, "SpecialKevin");
}

void TripSound::LandHazard(ARoadTrip& Trip, FName Hazard)
{
	const FName Event(*FString::Printf(TEXT("Hazard%s"), *Hazard.ToString()));
	if (!Play2D(Trip, Event)) Play2D(Trip, "HazardBigWaves");
}

float TripSound::CrowdLoopScale(float CrowdEase)
{
	if (!bActive) return 1.f;
	const float Floor = FMath::Clamp(CrowdEaseFloor, 0.1f, 1.f);
	float Scale = FMath::Lerp(0.55f, Floor, FMath::Clamp(CrowdEase, 0.f, 1.f));
	if (CrowdDuckLeft > 0.f) Scale *= DbToLin(CrowdDuckDb);
	return Scale;
}

float TripSound::CrowdShotScale(float CrowdEase)
{
	if (!bActive) return 1.f;
	const float Floor = FMath::Clamp(CrowdEaseFloor, 0.1f, 1.f);
	float Scale = FMath::Lerp(0.58f, Floor, FMath::Clamp(CrowdEase, 0.f, 1.f));
	if (CrowdDuckLeft > 0.f) Scale *= DbToLin(CrowdDuckDb);
	return Scale;
}

float TripSound::CrowdGapScale(float CrowdEase)
{
	if (!bActive) return 1.f;
	return 1.f + 3.2f * FMath::Clamp(CrowdEase, 0.f, 1.f);
}

float TripSound::DriverVoiceScale(float CrowdEase)
{
	if (!bActive) return 1.f;
	return DbToLin(DriverVoiceBoostDb * FMath::Lerp(0.75f, 1.f, FMath::Clamp(CrowdEase, 0.f, 1.f)));
}

float TripSound::HitScale(float CrowdEase)
{
	if (!bActive) return 1.f;
	return FMath::Lerp(1.1f, 1.25f, FMath::Clamp(CrowdEase, 0.f, 1.f));
}

bool TripSound::AllowBoardSound(FName Name, double Now)
{
	if (!bActive || FatigueCapScale <= 0.f) return true;
	// Calm the three most fatiguing rapid-fire sounds during an hour-long Road Trip (zero effect in normal rounds).
	float MinGap = 0.f;
	if (Name == "xp_small") MinGap = 0.18f / FatigueCapScale;
	else if (Name == "flop_slap" || Name == "flop_throw") MinGap = 0.16f / FatigueCapScale;
	else if (Name == "pinball_bumper" || Name == "pinball_bounce" || Name == "ball_bounce") MinGap = 0.14f / FatigueCapScale;
	else if (Name == "surfer_wipeout" || Name == "surfer_bonk" || Name == "surfer_slide") MinGap = 0.14f / FatigueCapScale;
	else return true;
	if (const double* Was = LastAt.Find(Name); Was && Now - *Was < MinGap) return false;
	LastAt.Add(Name, Now);
	return true;
}

void TripSound::NoteDriverVoice()
{
	if (bActive) CrowdDuckLeft = FMath::Max(CrowdDuckLeft, 1.2f);
}
