#include "PassportGifts.h"
#include "GameData.h"
#include "GameSettings.h"
#include "GiftShow.h"
#include "Kismet/GameplayStatics.h"
#include "Passport.h"
#include "SafeFile.h"
#include "Sound/SoundWave.h"
#include "SoundBoard.h"
#include "Trophies.h"
#include "TunePanel.h"

namespace GiftBox
{
	static const TCHAR* const Kinds[] = { TEXT("Roof"), TEXT("Horn"), TEXT("Show"), TEXT("Title") };
	static_assert(UE_ARRAY_COUNT(Kinds) == int32(EGift::Count));
	static FName KeyOf(FName Name) { return FName(*(TEXT("Gift_") + Name.ToString())); }

	static TArray<FPassportGift> Read()
	{
		TArray<FPassportGift> Out;
		for (const FDataRow& R : FGameData::Get().Table("passport_gifts").Rows)
		{
			FPassportGift G;
			for (int32 i = 0; i < int32(EGift::Count); ++i) if (R.Text("Kind") == Kinds[i]) G.Kind = EGift(i);
			G.Name = R.Name("Name"); G.Title = R.Text("DisplayName"); G.What = R.Text("What"); G.Icon = R.Text("Icon");
			G.Piece = R.Name("Piece"); G.Idle = R.Name("Idle"); G.Busy = R.Name("Busy");
			G.Tall = R.Num("Tall"); G.Loud = R.Num("Loud"); G.Versions = R.Int("Versions"); G.Says = R.Text("Says");
			Out.Add(G);
		}
		return Out;
	}

	struct FStore
	{
		FSafeFile File{ TEXT("Passport"), FSafeFile::IsTest() };
		FName Worn[int32(EGift::Count)];
		FStore()
		{
			FSafeFile::EFound Found;
			const TSharedRef<FJsonObject> O = File.Load(Found);
			for (int32 i = 0; i < int32(EGift::Count); ++i) if (FString S; O->TryGetStringField(Kinds[i], S) && !S.IsEmpty() && S.Len() < NAME_SIZE) Worn[i] = FName(*S);
		}
		void Save()
		{
			const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
			O->SetNumberField(TEXT("version"), 1);
			for (int32 i = 0; i < int32(EGift::Count); ++i) if (!Worn[i].IsNone()) O->SetStringField(Kinds[i], Worn[i].ToString());
			File.Save(O);
		}
	};
	static FStore& Get() { static FStore Box; return Box; }
}

const TArray<FPassportGift>& PassportGifts::All() { static const TArray<FPassportGift> Them = GiftBox::Read(); return Them; }
const FPassportGift* PassportGifts::Find(FName Name) { return Name.IsNone() ? nullptr : All().FindByPredicate([Name](const FPassportGift& G) { return G.Name == Name; }); }
bool PassportGifts::Owns(FName Name) { return FTrophies::Get().BestOf(GiftBox::KeyOf(Name)) > 0.; }

int32 PassportGifts::HowMany(EGift Kind)
{
	int32 N = 0;
	for (const FPassportGift& G : All()) N += (Kind == EGift::Count || G.Kind == Kind) && Owns(G.Name);
	return N;
}

int32 PassportGifts::Waiting()
{
	const int32 Has = HowMany();
	return FMath::Clamp(Passport::Count().Gifts() + Pretend - Has, 0, All().Num() - Has);
}

TArray<FName> PassportGifts::Offers()
{
	TArray<FName> Out;
	if (!Waiting()) return Out;
	// The dice only know how many there are already, so closing the game and coming back brings no other three.
	FRandomStream Dice(Passport::Stir(HowMany() + 1));
	TArray<const FPassportGift*> Left;
	for (const FPassportGift& G : All()) if (!Owns(G.Name)) Left.Add(&G);
	while (Out.Num() < 3 && Left.Num())
	{
		// Three different kinds, as long as there are any.
		TArray<const FPassportGift*> Other = Left.FilterByPredicate([&Out](const FPassportGift* G) { return !Out.ContainsByPredicate([G](FName N) { return Find(N)->Kind == G->Kind; }); });
		const TArray<const FPassportGift*>& From = Other.Num() ? Other : Left;
		const FPassportGift* Is = From[Dice.RandRange(0, From.Num() - 1)];
		Out.Add(Is->Name);
		Left.Remove(Is);
	}
	return Out;
}

bool PassportGifts::Take(FName Name)
{
	const FPassportGift* G = Find(Name);
	if (!G || !Offers().Contains(Name)) return false;
	FTrophies& Mine = FTrophies::Get();
	// A present isn't won in a round, so changed rules take nothing away here.
	const bool bWas = Mine.IsSpoiled();
	Mine.Spoil(false);
	Mine.Best(GiftBox::KeyOf(Name), 1.);
	Mine.Spoil(bWas);
	Mine.Keep();
	Wear(G->Kind, Name);
	return true;
}

const FPassportGift* PassportGifts::Worn(EGift Kind)
{
	if (const FPassportGift* G = Find(Try[int32(Kind)])) return G;
	const FName Name = GiftBox::Get().Worn[int32(Kind)];
	return Owns(Name) ? Find(Name) : nullptr;
}

void PassportGifts::Wear(EGift Kind, FName Name)
{
	Try[int32(Kind)] = NAME_None;
	if (!Name.IsNone() && !Owns(Name)) return;
	GiftBox::Get().Worn[int32(Kind)] = Name;
	GiftBox::Get().Save();
}

FString PassportGifts::Honk(const UObject* World, const FPassportGift* Other)
{
	static const TCHAR* const Words[] = { TEXT("HONK!"), TEXT("QUACK!"), TEXT("HONK HONK!") };
	// Listening to one that isn't yours is only listening.
	if (!Other) { FTrophies::Get().Add("Honks", 1.); FTrophies::Get().Look(); }
	const FPassportGift* G = Other ? Other : Worn(EGift::Horn);
	const int32 Which = FMath::RandRange(1, G ? FMath::Max(G->Versions, 1) : 3);
	const FString Base = G ? G->Piece.ToString().ToLower() : FString(TEXT("title_honk")); // a model's clip can have the same name with capitals
	const FString File = G && G->Versions < 2 ? Base : FString::Printf(TEXT("%s_%02d"), *Base, Which);
	const float Volume = FGameSettings::Live.Effects * HornLoud * (G ? G->Loud : 1.f);
#if defined(WB_HARNESS)
	if (USoundBoard::Heard) USoundBoard::Heard(File, nullptr, Volume, 1.f);
#endif
	if (World) if (USoundWave* S = LoadObject<USoundWave>(nullptr, *FString::Printf(TEXT("/Game/Art/Sound/%s.%s"), *File, *File), nullptr, LOAD_NoWarn | LOAD_Quiet)) UGameplayStatics::PlaySound2D(World, S, Volume);
	return G ? G->Says : FString(Words[Which - 1]);
}

static FTunePageMaker GiftTune(TEXT("Passport gifts"), 51, [](FTunePage& P, UTunePanel& Panel)
{
	using namespace PassportGifts;
	UTunePanel* Me = &Panel;
	P.Group = ETuneGroup::Rounds;
	P.Action(TEXT("Gifts you have"), [] {}, [] { return FString::Printf(TEXT("%d of %d, and %d to pick"), HowMany(), All().Num(), Waiting()); }).Looks();
	P.Action(TEXT("Another gift to pick (on the passport's page)"), [Me] { ++Pretend; Me->Say(TEXT("It waits on the title, under Passport")); }).Careful();
	const auto Line = [&P](const TCHAR* Label, FName Key, EGift Kind)
	{
		// The first is what is really on. All others can be tried out, whether they are there already or not.
		const auto Names = [Kind] { TArray<FName> Out{ NAME_None }; for (const FPassportGift& G : All()) if (G.Kind == Kind) Out.Add(G.Name); return Out; };
		P.Choice(Label, Key, [Names] { TArray<FString> Out; for (const FName N : Names()) { const FPassportGift* G = Find(N); Out.Add(G ? G->Title : FString(TEXT("What you have on"))); } return Out; },
			[Names, Kind] { return FMath::Max(Names().Find(Try[int32(Kind)]), 0); }, [Names, Kind](int32 I) { const TArray<FName> N = Names(); if (N.IsValidIndex(I)) Try[int32(Kind)] = N[I]; }).Starts(0).EveryCar().Looks();
	};
	Line(TEXT("Try on the roof"), NAME_None, EGift::Roof);
	Line(TEXT("Try a horn"), NAME_None, EGift::Horn);
	Line(TEXT("Try a show after a win"), NAME_None, EGift::Show);
	Line(TEXT("Try somebody beside the car on the title"), NAME_None, EGift::Title);
	P.Action(TEXT("Honk"), [Me] { AGiftShow::Honk(Me->GetWorld()); }).Looks();
	P.Action(TEXT("Start the show"), [Me] { if (AGiftShow* S = AGiftShow::Get(Me->GetWorld())) S->Celebrate(); else Me->Say(TEXT("Drive somewhere first")); }).Looks();
	P.Number(TEXT("Size of the figure on the roof"), TEXT("x"), "GiftRoofSize", .1, .3, 3, 1, [] { return AGiftShow::RoofSize; }, [](double V) { AGiftShow::RoofSize = float(V); }).Starts(1).EveryCar().Looks();
	P.Number(TEXT("How far above the roof"), TEXT("cm"), "GiftRoofUp", 2, -40, 150, 0, [] { return AGiftShow::RoofUp; }, [](double V) { AGiftShow::RoofUp = float(V); }).Starts(0).EveryCar().Looks();
	P.Number(TEXT("How long a show lasts"), TEXT("s"), "GiftShowSeconds", 1, 2, 30, 0, [] { return AGiftShow::ShowSeconds; }, [](double V) { AGiftShow::ShowSeconds = float(V); }).Starts(9).EveryCar().Looks();
	P.Number(TEXT("Loudness of the horn"), TEXT("x"), "GiftHornLoud", .1, 0, 2, 1, [] { return HornLoud; }, [](double V) { HornLoud = float(V); }).Starts(1).EveryCar().Looks();
});
