#include "Passport.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameData.h"
#include "Misc/DateTime.h"
#include "RaceDirector.h"
#include "RoadTrip.h"
#include "RoundGame.h"
#include "TideBoard.h"
#include "Trophies.h"
#include "TunePanel.h"

namespace
{
	FName Mode_, ModeBefore;
	double LastLook = -1.;
	float TuneWaits = 0.f, ShownSince = 0.f;

	/** Which mode is being played in this world, and how far it is. None in the menus, in a moment for a picture and in everything that plays by itself. */
	FName Now(UWorld* World, double& Progress)
	{
		if (FTideBoard* B = FTideBoard::Live)
		{
			if (B->bSetup || B->bPaused || B->Game.State != Tide::Phase::Running) return NAME_None;
			Progress = B->Game.Popped + B->Game.Wave * 1000.;
			return "TowerDefense";
		}
		if (TActorIterator<ARaceDirector> It(World); It)
		{
			const FRacer* Me = It->GetPlayer();
			if (!Me || It->IsTest() || It->GetPhase() != ERacePhase::Race) return NAME_None;
			Progress = It->GetRuns() * 100000. + FMath::FloorToDouble(Me->Spot.S / 5000.); // every fifty metres
			return "Races";
		}
		if (TActorIterator<ARoundGame> It(World); It)
		{
			if (!It->HasSetup() || It->bQuiet || It->FromMoment() || It->IsOver() || It->IsPaused()) return NAME_None;
			Progress = It->News.Kills + It->Wave() * 100000.;
			return It->IsA<ARoadTrip>() ? FName("Survival") : FName("Wipeout");
		}
		return NAME_None;
	}
}

float Passport::Number(FName Name)
{
	const FDataRow* R = FGameData::Get().Table("passport").Find(Name);
	return R ? R->Num("Value") : 0.f;
}

int32 Passport::StampsFor(int32 Points)
{
	return FMath::RoundToInt(Number(Points <= 5 ? FName("TierSmall") : Points <= 10 ? FName("TierPlain") : Points <= 20 ? FName("TierBig") : FName("TierHuge")));
}

FPassportCount Passport::Count()
{
	const FTrophies& Mine = FTrophies::Get();
	FPassportCount C;
	C.PerPage = FMath::Max(FMath::RoundToInt(Number("StampsForPage")), 1);
	C.MostGifts = FMath::Max(FMath::RoundToInt(Number("Gifts")), 0);
	C.Play = FMath::FloorToInt32(Mine.Counted("PlaySeconds") / FMath::Max(Number("MinutesForStamp") * 60., 1.) + 1.e-6);
	C.Days = FMath::RoundToInt(Mine.Counted("PassportDays") * Number("TodayStamps"));
	for (const FTrophy& T : FTrophies::All()) if (Mine.Has(T.Name)) C.Trophies += StampsFor(T.Points);
	return C;
}

void Passport::Play(FName Mode, double Progress, float Seconds)
{
	// Something else began, or the same once more: what was waiting belonged to the old one and never came to anything.
	if (Mode != ModeBefore || Progress < LastLook) { ModeBefore = Mode; LastLook = Progress; TuneWaits = 0.f; return; }
	TuneWaits = FMath::Min(TuneWaits + Seconds, Number("MostPause") * 60.f);
	if (Progress == LastLook) return;
	LastLook = Progress;
	FTrophies& All = FTrophies::Get();
	All.Add("PlaySeconds", TuneWaits);
	All.Add(FName(*(TEXT("PlaySeconds_") + Mode.ToString())), TuneWaits);
	int32 Modes = 0;
	for (const TCHAR* M : { TEXT("Wipeout"), TEXT("Survival"), TEXT("TowerDefense"), TEXT("Races") }) Modes += All.Counted(FName(*(FString(TEXT("PlaySeconds_")) + M))) > 0.;
	All.Best("ModesPlayed", Modes);
	TuneWaits = 0.f;
}

void Passport::Watch(UWorld* World, float Dt)
{
	// Once a second is enough. After a hitch or a laptop's sleep, what is missing wasn't played.
	if ((ShownSince += FMath::Min(Dt, .5f)) < 1.f) return;
	const float Seconds = ShownSince;
	ShownSince = 0.f;
	double Progress = 0.;
	Mode_ = World ? Now(World, Progress) : NAME_None;
	// A pause keeps what is waiting: the wave goes on afterwards.
	if (!Mode_.IsNone()) Play(Mode_, Progress, Seconds);
}

static double ThisDay() { return double(FDateTime::Now().ToUnixTimestamp() / 86400); }
bool Passport::DidToday() { return FTrophies::Get().BestOf("PassportDay") >= ThisDay(); }

void Passport::DayDone(FName Mode)
{
	FTrophies& Mine = FTrophies::Get();
	const double Today = ThisDay();
	if (Mine.IsSpoiled() || Mine.BestOf("PassportDay") >= Today) return;
	Mine.Best("PassportDay", Today);
	Mine.Add("PassportDays", 1.);
	Mine.Keep();
}

FName Passport::Running() { return Mode_; }
void Passport::PretendDay() { FTrophies::Get().Add("PassportDays", 1.); }
void Passport::PretendPlay(float Minutes) { FTrophies::Get().Add("PlaySeconds", Minutes * 60.); }

static FTunePageMaker PassportTune(TEXT("Passport"), 51, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	P.Group = ETuneGroup::Rounds;
	P.Action(TEXT("Stamps"), [] {}, [] { const FPassportCount C = Passport::Count(); return FString::Printf(TEXT("%d: %d for playing, %d for achievements, %d for games of the day"), C.Stamps(), C.Play, C.Trophies, C.Days); }).Looks();
	P.Action(TEXT("Full pages"), [] {}, [] { const FPassportCount C = Passport::Count(); return FString::Printf(TEXT("%d, and %d of %d on the next"), C.Pages(), C.OnPage(), C.PerPage); }).Looks();
	P.Action(TEXT("Counting right now"), [] {}, []
	{
		if (Passport::Running().IsNone()) return FString(TEXT("nothing, no game is running"));
		return FTrophies::Get().IsSpoiled() ? FString(TEXT("nothing, F1 has changed this game's rules")) : Passport::Running().ToString();
	}).Looks();
	P.Action(TEXT("Played so far"), [] {}, []
	{
		const auto Min = [](const TCHAR* Mode) { return FMath::FloorToInt32(FTrophies::Get().Counted(FName(*(FString(TEXT("PlaySeconds_")) + Mode))) / 60.); };
		return FString::Printf(TEXT("Wipeout %d, Survival %d, Tower Defense %d, Races %d min"), Min(TEXT("Wipeout")), Min(TEXT("Survival")), Min(TEXT("TowerDefense")), Min(TEXT("Races")));
	}).Looks();
	P.Action(TEXT("Add an hour of play"), [Me] { Passport::PretendPlay(60.f); Me->Say(TEXT("Six stamps more. \"Forget all achievements\" takes them back")); }).Careful();
	P.Action(TEXT("Finish a game of the day"), [Me] { Passport::PretendDay(); Me->Say(TEXT("Two stamps more")); }).Careful();
});
