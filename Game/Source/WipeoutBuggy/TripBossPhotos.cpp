// Photos of the bosses. The trip watches every fight, and when a boss falls the scrapbook gets what the fight was good for.
#include "TripBossPhotos.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "GameModes.h"
#include "GameSettings.h"
#include "MenuKit.h"
#include "RoadTrip.h"
#include "RoundScreens.h"
#include "TripBook.h"
#include "TripExtras.h"
#include "TripScrapbook.h"
#include "TripSigns.h"
#include "TripTables.h"
#include "TunePanel.h"

using namespace TripBossPhotos;

namespace
{
	TArray<FRow> KeptPhotos;
	TArray<FFight> FightLog;
	const int32 Pays[Shots] = { 400, 300, 300 };
	FTripBook& Book() { return FTripBook::Get(); }
	FName Key(FName Boss, int32 Shot) { return FName(*FString::Printf(TEXT("Photo.%s.%d"), *Boss.ToString(), Shot)); }
	FString Called(FName Boss) { const FEnemyInfo* Info = FGameData::Get().Enemies.Find(Boss); return Info ? Info->DisplayName : Boss.ToString(); }
	float TimeOf(const FRow& R) { return R.Seconds * Slower; }
}

const TArray<FRow>& TripBossPhotos::All()
{
	if (KeptPhotos.Num()) return KeptPhotos;
	TripTables::Read(TEXT("trip_boss_photos.csv"), [](const FDataRow& R)
	{
		FRow P;
		P.Boss = FName(*R.Cells[0]); P.Seconds = R.Num("Seconds"); P.Need = FMath::Max(R.Int("Need"), 1); P.bRam = R.Text("Way") == TEXT("Ram"); P.Ask = R.Text("Ask");
		P.Titles[0] = R.Text("Untouched"); P.Titles[1] = R.Text("Fast"); P.Titles[2] = R.Text("Own");
		KeptPhotos.Add(P);
	});
	return KeptPhotos;
}

bool TripBossPhotos::Has(FName Boss, EShot Shot) { return Book().Note(Key(Boss, int32(Shot))) > .5f; }
int32 TripBossPhotos::Taken() { int32 N = 0; for (const FRow& R : All()) for (int32 i = 0; i < Shots; ++i) N += Has(R.Boss, EShot(i)); return N; }
void TripBossPhotos::Reload() { KeptPhotos.Reset(); }
const TArray<FFight>& TripBossPhotos::Fights() { return FightLog; }

int32 TripBossPhotos::Worth(const FFight& Of)
{
	const FRow* R = All().FindByPredicate([&Of](const FRow& X) { return X.Boss == Of.Boss; });
	if (!R || Of.Level == "Easy") return 0;
	return (Of.Hurt <= .05f ? 1 : 0) | (Of.Seconds <= TimeOf(*R) ? 2 : 0) | ((R->bRam ? Of.Rams : Of.Tricks) >= R->Need ? 4 : 0);
}

struct FTripBossPhotos : FTripExtra
{
	struct FWatch { int32 Id = 0; FName Boss; float Began = 0.f, HurtWas = 0.f; int32 Tricks = 0, Rams = 0; };
	TArray<FWatch> Watches;
	/** What slides in at the side of the screen. */
	struct FPrint { FName Boss; int32 Shot = 0; float Age = 0.f; };
	TArray<FPrint> Prints;

	virtual FName Name() const override { return "BossPhotos"; }
	virtual void Start(ARoadTrip& Trip) override { Watches.Reset(); Prints.Reset(); FightLog.Reset(); }
	virtual void Leave() override { Watches.Reset(); Prints.Reset(); }

	virtual void Step(ARoadTrip& Trip, float Dt) override
	{
		for (const FTripBoss& B : Trip.Foes.BossesHere())
		{
			FWatch* W = Watches.FindByPredicate([&B](const FWatch& X) { return X.Id == B.Id; });
			if (!W)
			{
				const FSurfer* S = Trip.Crowd() ? Trip.Crowd()->Find(B.Id) : nullptr;
				if (!S) continue;
				W = &Watches.AddDefaulted_GetRef();
				W->Id = B.Id; W->Boss = S->Info->Name; W->Began = B.Began; W->HurtWas = Trip.Foes.Hurts.FindRef(W->Boss);
			}
			W->Tricks = B.SecondHalf.Answered; W->Rams = B.Rams;
		}
		for (FPrint& P : Prints) P.Age += Dt;
		Prints.RemoveAll([](const FPrint& P) { return P.Age > 6.f; });
	}

	virtual void BossDown(ARoadTrip& Trip, FName Who) override
	{
		// The oldest one of that name who isn't there anymore.
		const int32 At = Watches.IndexOfByPredicate([&](const FWatch& W) { const FSurfer* S = Trip.Crowd() ? Trip.Crowd()->Find(W.Id) : nullptr; return W.Boss == Who && (!S || S->bDead); });
		const FWatch W = Watches.IsValidIndex(At) ? Watches[At] : FWatch();
		if (!Watches.IsValidIndex(At)) return;
		Watches.RemoveAt(At);
		FFight F;
		F.Boss = Who; F.Level = Trip.Journey.Level.Name; F.Seconds = Trip.News.RoundSeconds - W.Began; F.Hurt = Trip.Foes.Hurts.FindRef(Who) - W.HurtWas; F.Tricks = W.Tricks; F.Rams = W.Rams;
		if (bPhotos) F.Got = Worth(F);
		FightLog.Add(F);
		int32 New = 0, Pay = 0;
		for (int32 i = 0; i < Shots; ++i)
		{
			if (!(F.Got & (1 << i)) || Has(Who, EShot(i))) continue;
			Book().SetNote(Key(Who, i), 1.f); ++New; Pay += Pays[i];
			TripBossPhotos::Show(Who, EShot(i));
		}
		if (!New) return;
		Trip.Upgrades().Count("Photos", float(New));
		Book().SetNote("Scrap.News", float(TripScrapbook::News() + New));
		Book().Pay(Pay);
		Trip.Noise2D("DecoyFlash");
	}

	/** Like a print that just came out of the camera: white at first. */
	virtual void Paint(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H) override
	{
		using namespace TripSigns;
		constexpr float Wide = 196.f, High = 236.f;
		for (int32 i = 0; i < Prints.Num(); ++i)
		{
			const FPrint& Of = Prints[i];
			const FRow* R = All().FindByPredicate([&Of](const FRow& X) { return X.Boss == Of.Boss; });
			if (!R) continue;
			const float T = Of.Age - i * .25f;
			if (T < 0.f) continue;
			const bool bCalm = FGameSettings::Live.bCalm;
			const float In = bCalm ? 1.f : FMath::InterpEaseOut(0.f, 1.f, FMath::Clamp(T / .35f, 0.f, 1.f), 3.f), Out = FMath::Clamp((6.f - Of.Age) / .4f, 0.f, 1.f);
			const FVector2f At(W - 132.f - Wide + (1.f - In * Out) * 380.f, H - 620.f + i * 62.f);
			Sign::FPainter Q = P.Group(At, { Wide, High }, 1.f, bCalm ? 0.f : (i % 2 ? 4.f : -5.f));
			Q.Fill({ 5, 7 }, { Wide, High }, Ink.CopyWithNewOpacity(.35f), 6);
			Q.Fill({ 0, 0 }, { Wide, High }, Cream, 6);
			Q.Fill({ 12, 12 }, { Wide - 24.f, 160 }, Teal, 3);
			Q.Image(SRoundScreens::EnemyIcon(Of.Boss), { Wide * .5f - 76.f, 16 }, { 152, 152 });
			if (const float White = FMath::Clamp(1.2f - T * 1.1f, 0.f, 1.f); White > 0.f) Q.Fill({ 12, 12 }, { Wide - 24.f, 160 }, FLinearColor(1, 1, 1, White), 3);
			MenuKit::Fitted(Q, R->Titles[Of.Shot], { Wide * .5f, 184 }, Wide - 22.f, EFont::ExtraBold, 24, Ink, EAlign::Center);
			P.Layer = FMath::Max(P.Layer, Q.Layer);
		}
	}
};

FTripExtra& TheTripBossPhotos() { static FTripBossPhotos Only; return Only; }
void TripBossPhotos::Show(FName Boss, EShot Shot) { static_cast<FTripBossPhotos&>(TheTripBossPhotos()).Prints.Add({ Boss, int32(Shot), 0.f }); }

TArray<FTripTile> TripScrapbook::PhotoTiles()
{
	TArray<FTripTile> Out;
	static const FLinearColor Colors[Shots] = { FLinearColor(.1f, .45f, .5f), FLinearColor(.9f, .5f, .08f), FLinearColor(.42f, .25f, .7f) };
	for (const FRow& R : TripBossPhotos::All()) for (int32 i = 0; i < Shots; ++i)
	{
		FTripTile T;
		const FString Who = Called(R.Boss);
		T.Name = Key(R.Boss, i); T.Icon = SRoundScreens::EnemyIcon(R.Boss); T.Color = Colors[i]; T.bDisc = true;
		T.bOpen = TripBossPhotos::Has(R.Boss, EShot(i));
		T.Title = T.bOpen ? R.Titles[i] : Who;
		T.Note = i == 0 ? FString(TEXT("No hit")) : i == 1 ? FString::Printf(TEXT("%d seconds"), FMath::RoundToInt(TimeOf(R))) : FString(TEXT("Own trick"));
		const FString Ask = i == 0 ? Who + TEXT(": win without being hit by a single move of this boss") : i == 1 ? FString::Printf(TEXT("%s: win in %d seconds"), *Who, FMath::RoundToInt(TimeOf(R))) : Who + TEXT(": ") + R.Ask;
		T.What = T.bOpen ? Ask + TEXT("\n\nDone, and here is the picture") : FString(TEXT("A photo for the scrapbook. Easy trips don't count"));
		T.How = Ask;
		Out.Add(T);
	}
	return Out;
}

namespace
{
	bool OnRoad(UWorld* World) { return ARoadTrip::In(World) != nullptr; }
	bool ShowPhotoPage(UWorld* World) { return FGameModes::InMenu("RoadTrip") || OnRoad(World); }

	FTunePageMaker PhotoTunePage(TEXT("Survival boss photos"), 53, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		P.Switch(TEXT("Photos of beaten bosses"), "TripPhotos", [] { return bPhotos; }, [](bool b) { bPhotos = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Time for a quick one"), TEXT("x"), "TripPhotoTime", .1, .3, 5, 1, [] { return Slower; }, [](double V) { Slower = float(V); }).Starts(1).EveryCar();
		P.Action(TEXT("Show the next photo"), [] { static int32 Next = 0; if (All().Num()) { Show(All()[Next / Shots % All().Num()].Boss, EShot(Next % Shots)); ++Next; } }).Live().When(OnRoad);
		P.Action(TEXT("The last fight"), [] {}, [] { return FightLog.IsEmpty() ? FString(TEXT("None yet")) : FString::Printf(TEXT("%s: %.0f seconds, hit for %.0f, own trick %d times, %d rams"), *Called(FightLog.Last().Boss), FightLog.Last().Seconds, FightLog.Last().Hurt, FightLog.Last().Tricks, FightLog.Last().Rams); }).Live().When(OnRoad);
		P.Action(TEXT("Get all photos"), [] { for (const FRow& R : All()) for (int32 i = 0; i < Shots; ++i) Book().SetNote(Key(R.Boss, i), 1.f); }, [] { return FString::Printf(TEXT("%d of %d"), Taken(), Most()); }).Live();
		P.Action(TEXT("Forget all photos"), [] { Book().Prune([](FName K) { return K.ToString().StartsWith(TEXT("Photo.")); }); }).Live();
	}, ShowPhotoPage);
}
