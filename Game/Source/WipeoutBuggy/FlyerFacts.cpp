// Which towers hit flyers: the facts from data/tower_flyers.csv, the kite symbol, the tip before the first flyers, and the F1 page.
#include "FlyerFacts.h"
#include "Crowd.h"
#include "GameData.h"
#include "RoundGame.h"
#include "SignKit.h"
#include "TowerActor.h"
#include "TunePanel.h"

using namespace Sign;

FFlyerFacts::FFact FFlyerFacts::Of(FName Tower)
{
	FFact Out;
	const FGameData& D = FGameData::Get();
	const FDataRow* R = D.Table("tower_flyers").Find(Tower);
	if (!R) return Out;
	const FName Says = R->Name("HitsFlyers");
	if (Says == "Always") { Out.Hits = EHits::Always; return Out; }
	if (Says != "Path") return Out;
	const FTowerInfo* I = D.Tower(Tower);
	const FName Wanted = R->Name("Path");
	for (int32 i = 0; I && i < 2; ++i) if (I->Paths[i] == Wanted) { Out.Hits = EHits::Path; Out.Path = i; Out.FromTier = FMath::Clamp(R->Int("FromTier"), 1, 6); }
	return Out;
}

bool FFlyerFacts::HitsNow(FName Tower, int32 TierA, int32 TierB)
{
	const FFact F = Of(Tower);
	return F.Hits == EHits::Always || (F.Hits == EHits::Path && (F.Path == 0 ? TierA : TierB) >= F.FromTier);
}

int32 FFlyerFacts::TierOnPath(FName Tower, int32 Path)
{
	const FFact F = Of(Tower);
	return F.Hits == EHits::Path && F.Path == Path ? F.FromTier : 0;
}

void FFlyerFacts::Kite(const FPainter& P, FVector2f Center, float Size)
{
	const float Half = Size * .5f, Up = Size * .62f, Down = Size * .78f, Line = FMath::Max(Size * .09f, 2.f);
	const FVector2f Top = Center + FVector2f(0, -Up), Right = Center + FVector2f(Half, -Size * .12f), Bottom = Center + FVector2f(0, Down * .62f), Left = Center + FVector2f(-Half, -Size * .12f);
	// A dark edge first, so it reads on a light picture and on a dark plate.
	const FVector2f Mid = (Top + Bottom) * .5f;
	const auto Out = [&](FVector2f Corner) { return Mid + (Corner - Mid) * 1.28f; };
	P.Shape({ Out(Top), Out(Right), Out(Bottom), Out(Left) }, Ink);
	P.Shape({ Top, Right, Bottom, Left }, Mustard);
	P.Shape({ Top, Right, Center + FVector2f(0, -Size * .12f) }, Cream);
	P.Line({ Top, Bottom }, Ink, Line * .6f);
	P.Line({ Left, Right }, Ink, Line * .6f);
	// The tail, with two bows.
	const FVector2f T1 = Bottom + FVector2f(Size * .16f, Size * .2f), T2 = Bottom + FVector2f(-Size * .06f, Size * .4f), T3 = Bottom + FVector2f(Size * .14f, Size * .58f);
	P.Line({ Bottom, T1, T2, T3 }, Ink, Line + 2.f);
	P.Line({ Bottom, T1, T2, T3 }, Cream, Line * .7f);
	P.Circle(T1, Size * .09f, Red, 2.f, Ink);
	P.Circle(T2, Size * .09f, Red, 2.f, Ink);
}

namespace
{
	bool Flies(const FWaveInfo& W) { return W.Groups.ContainsByPredicate([](const FWaveGroup& G) { return G.Count > 0 && FGameData::Get().Enemy(G.Enemy).bFlies; }); }
}

bool FFlyerFacts::WantsTip(const ARoundGame& Round)
{
	if (!bTip || Round.GetPhase() != ERoundPhase::Ready || Round.IsOver() || Round.IsEndless()) return false;
	const FWaveInfo* Next = Round.WaveInfo();
	if (!Next || !Flies(*Next)) return false;
	// Only before the first of them. After that the player has seen what they do.
	for (const FWaveInfo& Old : Round.AllWaves()) if (Old.Number < Next->Number && Flies(Old)) return false;
	for (const ATowerActor* T : Round.AllTowers()) if (T && T->Info && !T->IsBroken() && HitsNow(T->Info->Name, T->Tier[0], T->Tier[1])) return false;
	return true;
}

FString FFlyerFacts::TipText(const ARoundGame& Round, bool bShort)
{
	// The ones that always do come first, then the ones that need a path.
	TArray<FString> Names;
	for (const bool bSure : { true, false })
		for (const FName Kind : Round.TowerKinds())
		{
			const FTowerInfo* I = FGameData::Get().Tower(Kind);
			const FFact F = Of(Kind);
			if (!I || Names.Num() >= 2 || F.Hits == EHits::Never || (F.Hits == EHits::Always) != bSure) continue;
			Names.Add(bSure || bShort ? I->DisplayName : FString::Printf(TEXT("%s (%s, tier %d)"), *I->DisplayName, *I->Upgrades[F.Path][F.FromTier - 1].DisplayName, F.FromTier));
		}
	if (bShort) return Names.Num() == 2 ? FString::Printf(TEXT("%s and %s reach them"), *Names[0], *Names[1]) : Names.Num() ? FString::Printf(TEXT("%s reaches them"), *Names[0]) : FString(TEXT("Only your car's weapons reach them"));
	if (Names.Num() == 2) return FString::Printf(TEXT("Flyers are coming, and no tower of yours reaches them. %s and %s do."), *Names[0], *Names[1]);
	if (Names.Num() == 1) return FString::Printf(TEXT("Flyers are coming, and no tower of yours reaches them. %s does."), *Names[0]);
	return TEXT("Flyers are coming, and none of your towers reaches them. Your car's weapons do.");
}

float FFlyerFacts::PaintTip(const FPainter& P, const ARoundGame& Round, FVector2f LowerLeft, double Now)
{
	if (bShowNow) { bShowNow = false; ShowUntil = Now + 8.; }
	if (Now >= ShowUntil && !WantsTip(Round)) return 0.f;
	const FString S = TipText(Round);
	const float Wide = 560.f, TextWide = Wide - 96.f - 22.f;
	// Measured by painting it once without ink: the height depends on the names.
	const float High = FMath::Max(P.Faded(0.f).Wrapped(S, { 0, 0 }, TextWide, EFont::Bold, 25) + 30.f, 84.f);
	const FVector2f At = LowerLeft - FVector2f(0, High);
	P.Plate(EPlate::Navy, At, { Wide, High });
	Kite(P, At + FVector2f(50, High * .5f - 4.f), 40.f);
	P.Wrapped(S, At + FVector2f(96, 15), TextWide, EFont::Bold, 25);
	return High;
}

namespace FlyerPage
{
	static FTunePageMaker Page(TEXT("Flyers"), 46, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Switch(TEXT("A kite on towers that hit flyers"), "FlyerSymbol", [] { return FFlyerFacts::bSymbol; }, [](bool b) { FFlyerFacts::bSymbol = b; }).Starts(1).EveryCar();
		P.Switch(TEXT("A tip before the first flyers, when no tower reaches them"), "FlyerTip", [] { return FFlyerFacts::bTip; }, [](bool b) { FFlyerFacts::bTip = b; }).Starts(1).EveryCar();
		P.Action(TEXT("Show that tip now (Enter)"), [Me] { FFlyerFacts::bShowNow = true; Me->Say(TEXT("It's on the left for eight seconds, while you drive"), 3.f); });
		// The table, one tower at a time, so nobody has to open the file to see why a tower has no kite.
		static int32 Shown = 0;
		P.Action(TEXT("What the table says, next tower (Enter)"), [] { ++Shown; }, []
		{
			const FDataTableFile& T = FGameData::Get().Table("tower_flyers");
			if (!T.Rows.Num()) return FString(TEXT("data/tower_flyers.csv is empty"));
			const FDataRow& R = T.Rows[Shown % T.Rows.Num()];
			const FName Tower(*R.Cells[0]);
			const FTowerInfo* I = FGameData::Get().Tower(Tower);
			const FFlyerFacts::FFact F = FFlyerFacts::Of(Tower);
			const FString Says = F.Hits == FFlyerFacts::EHits::Always ? FString(TEXT("always")) : F.Hits == FFlyerFacts::EHits::Never || !I ? FString(TEXT("never")) : FString::Printf(TEXT("from %s, tier %d"), *I->Upgrades[F.Path][F.FromTier - 1].DisplayName, F.FromTier);
			return FString::Printf(TEXT("%s: %s. %s"), I ? *I->DisplayName : *FSpelled::Of(Tower), *Says, *R.Text("How"));
		});
	});
}
