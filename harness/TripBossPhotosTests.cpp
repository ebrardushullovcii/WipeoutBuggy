// Photos of the bosses for the scrapbook (TripBossPhotos.cpp): what a fight is worth, that each comes once, and that the real bosses are watched right.
#include "TripMore.h"
#include "BuggyPawn.h"
#include "TripBossPhotos.h"
#include "TripSave.h"
#include "TripScrapbook.h"
#include "TripTables.h"

static FTripMore BossPhotos("bossphotos", [](FTripCheck& Say)
{
	using namespace TripBossPhotos;
	FTripBook& Book = FTripBook::Get();
	const auto Str = [](const FString& S) { return std::string(TCHAR_TO_UTF8(*S)); };
	const FString Was = Book.Text();
	Book.Forget(); Book.OpenAll(); FTripSave::Forget(); Reload();

	int32 Bosses = 0, Rows = 0;
	TripTables::Read(TEXT("trip_bosses.csv"), [&](const FDataRow& R) { ++Bosses; const FName N(*R.Cells[0]); Rows += All().ContainsByPredicate([N](const FRow& X) { return X.Boss == N && X.Seconds > 10.f && !X.Ask.IsEmpty() && !X.Titles[0].IsEmpty() && !X.Titles[1].IsEmpty() && !X.Titles[2].IsEmpty(); }); });
	Say(Bosses && Rows == Bosses && All().Num() == Bosses, "every boss has three photos");
	int32 Ask = 0; TripTables::Read(TEXT("trip_goals.csv"), [&](const FDataRow& R) { if (FName(*R.Cells[0]) == "PhotoAll") Ask = R.Int("Amount"); });
	Say(Ask == Most(), "the last challenge wants all of them");
	FTripTilePage* Page = TripExtras::Page(ETripShelf::Scrapbook);
	Say(Page->Tiles(3).Num() == Most() && !Page->Tiles(3)[0].bOpen && !Page->Tiles(3)[0].How.IsEmpty(), "the scrapbook says what each wants");

	FFight F; F.Boss = "SurfVan"; F.Level = "Medium"; F.Seconds = 500.f; F.Hurt = 10.f;
	Say(Worth(F) == 0, "a slow fight with bruises is worth nothing");
	F.Hurt = 0.f; Say(Worth(F) == 1, "one without a hit is");
	F.Hurt = 5.f; F.Seconds = 20.f; Say(Worth(F) == 2, "a quick one is");
	F.Seconds = 500.f; F.Tricks = 2; Say(Worth(F) == 4, "and one with the boss's own trick");
	F.Level = "Easy"; Say(Worth(F) == 0, "easy doesn't count");

	// The real thing, with a boss who falls at once.
	const auto Fight = [&](const TCHAR* Who, const TCHAR* Level, float Long)
	{
		ARoadTrip* T = Say.Open(3); Say.Drive(T, 1.f); T->Journey.Level.Name = Level;
		T->CallBoss(Who); Say.Drive(T, Long); for (int32 i = 0; i < 80 && !T->BossCount; ++i) { if (FSurfer* B = T->Crowd()->Find(T->BossId)) B->Health = .5f; T->BeatBoss(); Say.Drive(T, .25f); }
		return T;
	};
	const int32 Money = Book.Money();
	ARoadTrip* T = Fight(TEXT("SurfVan"), TEXT("Medium"), 2.f);
	Say(Fights().Num() == 1 && Fights()[0].Boss == "SurfVan" && Fights()[0].Seconds > 1.5f && Fights()[0].Seconds < 8.f, "the trip times the fight");
	if (Fights().Num()) printf("  %s %.1f s, hurt %.1f, tricks %d, rams %d\n", Str(Fights()[0].Boss.ToString()).c_str(), Fights()[0].Seconds, Fights()[0].Hurt, Fights()[0].Tricks, Fights()[0].Rams);
	Say(Has("SurfVan", EShot::Fast) && Taken() >= 1 && Book.Money() >= Money + 300 && TripScrapbook::News() >= 1, "the quick one is in the scrapbook and pays");
	const int32 Had = Taken();
	T->Meta.End(*T); Say(Book.Total("Photos") == float(Had), "and counts for the challenges");
	T = Fight(TEXT("SurfVan"), TEXT("Medium"), 2.f); T->Meta.End(*T);
	Say(Book.Total("Photos") == float(Taken()) && Taken() <= Had + 1, "the same one never comes twice");
	Fight(TEXT("BigBrenda"), TEXT("Easy"), 1.f);
	Say(!Has("BigBrenda", EShot::Fast), "nothing for an easy trip");
	for (const FRow& R : All())
	{
		Fight(*R.Boss.ToString(), TEXT("Hard"), 1.f);
		if (!Has(R.Boss, EShot::Fast)) Say(false, Str(R.Boss.ToString()) + " is seen by the camera");
	}
	Say(Taken() >= Bosses, "all bosses can be on a photo");
	bPhotos = false; Book.Forget(); Book.OpenAll(); Fight(TEXT("SurfVan"), TEXT("Medium"), 1.f);
	Say(Taken() == 0 && Fights().Num() == 1, "the switch in F1 puts the camera away"); bPhotos = true;
	Book.Read(Was);
});
