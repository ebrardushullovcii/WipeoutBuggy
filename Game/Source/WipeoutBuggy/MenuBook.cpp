// "All upgrades": one page for everything that can be merged, leveled, built or bought, and for who comes, from the title and from the pause menu, and the F1 page about it.
// Every name, number and text comes from the data, so it's right as soon as the numbers change. The marks for "you have this" come from the round that is running.
#include "MenuScreens.h"

// Empty until docs/upgrade-book/hooks.patch is in.
#if defined(WB_UPGRADE_BOOK)

#include "Arsenal.h"
#include "Endless.h"
#include "Fingers.h"
#include "Engine/World.h"
#include "GameData.h"
#include "Loadout.h"
#include "LootScreen.h"
#include "MenuTest.h"
#include "MergedTowers.h"
#include "NewCars.h"
#include "Newcomers.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "TowerActor.h"
#include "TunePanel.h"

using namespace Sign;

namespace UpgradeBook
{
	enum EPart { WeaponMerges, TowerMerges, WeaponList, EffectList, TowerList, CarList, EnemyList, Parts };
	const TCHAR* const PartNames[Parts] = { TEXT("Weapon merges"), TEXT("Tower merges"), TEXT("Weapons"), TEXT("Effects"), TEXT("Towers"), TEXT("Cars"), TEXT("Enemies") };

	// What the F1 page changes
	static bool bUnfinished = false, bMarks = true, bStartedFirst = true, bBothBonuses = true;
	static int32 OpensOn = WeaponMerges;

	const FLinearColor Lilac = Hex(0xD3AEFF), Quiet = Hex(0xFBF0D0, .72f);
	constexpr float Wide = 1860.f, SignWide = 624.f, Gap = 14.f;
	/** Where a page begins. On a phone it moves along with the finger. */
	static float Top = 176.f;

	// The names of the towers' pictures, and what their two paths are about
	struct FPathLook { const TCHAR* What; uint32 Color; int32 Tier[6][3]; };
	struct FTowerLook { const TCHAR* Name; const TCHAR* Picture; const TCHAR* Number; const TCHAR* Role; const TCHAR* Meters[3]; int32 Base[3]; FPathLook Path[2]; };
	const FTowerLook TowerLooks[] = {
#include "TowerLooks.inl"
	};
	static const FTowerLook* LookOf(FName Type) { for (const FTowerLook& L : TowerLooks) if (Type == L.Name) return &L; return nullptr; }
	static FString TowerPicture(FName Type, int32 Path = 0, int32 Tier = 0)
	{
		if (const FTowerLook* L = LookOf(Type))
		{
			const FString Pic = Tier ? FString::Printf(TEXT("%s-%s%d"), L->Picture, Path ? TEXT("b") : TEXT("a"), Tier) : FString::Printf(TEXT("%s-0"), L->Picture);
			if (HasPicture(Pic)) return Pic;
		}
		const FString Icon = TEXT("tower-") + FLootScreen::Icon(Type);
		return HasPicture(Icon) ? Icon : FString();
	}
	static FString CarPicture(FName Car) { return Car == "Buggy" ? FString(TEXT("buggy")) : TEXT("car-") + FLootScreen::Icon(Car); }
	/** "StuntShow" reads as "Stunt show". */
	static FString Spaced(FName Name)
	{
		FString Out;
		for (const TCHAR C : FSpelled::Of(Name)) { if (Out.Len() && FChar::IsUpper(C)) { Out += TEXT(' '); Out += FChar::ToLower(C); } else Out += C; }
		return Out;
	}
	static FString Dot(const FString& S) { return S.IsEmpty() || S.EndsWith(TEXT(".")) || S.EndsWith(TEXT("!")) ? S : S + TEXT("."); }
	static FName SpotOf(FName Name) { return FName(*(TEXT("Book_") + Name.ToString())); }

	/** One line that gets smaller instead of longer. */
	static float Fitted(const FPainter& P, const FString& S, FVector2f At, float Room, EFont Face, float Px, const FLinearColor& C = Cream, EAlign Align = EAlign::Left)
	{
		const float K = FMath::Min(1.f, Room / FMath::Max(Measure(S, Font(Face, Px)).X, 1.f));
		return P.Text(S, At + FVector2f(0, Px * (1.f - K) * .7f), Face, Px * K, C, Align);
	}
	/** How many lines a text takes. */
	static int32 Lines(const FString& S, float Room, EFont Face, float Px)
	{
		TArray<FString> Words;
		S.ParseIntoArray(Words, TEXT(" "));
		int32 Many = 1;
		FString Line;
		for (const FString& One : Words)
		{
			const FString More = Line.IsEmpty() ? One : Line + TEXT(" ") + One;
			if (!Line.IsEmpty() && Measure(More, Font(Face, Px)).X > Room) { ++Many; Line = One; }
			else Line = More;
		}
		return Many;
	}
	/** Two lines at most, smaller if a word is longer than the room. At is the middle of its left side. */
	static void Name2(const FPainter& P, const FString& S, FVector2f At, float Room, float Px, const FLinearColor& C = Cream)
	{
		TArray<FString> Words;
		S.ParseIntoArray(Words, TEXT(" "));
		float Longest = 1.f;
		for (const FString& One : Words) Longest = FMath::Max(Longest, Measure(One, Font(EFont::Sign, Px)).X);
		// A hair smaller than it has to be, or rounding breaks a word that just fits.
		float Real = Longest > Room ? Px * Room / Longest * .98f : Px;
		while (Lines(S, Room, EFont::Sign, Real) > 2 && Real > Px * .6f) Real *= .94f;
		P.Wrapped(S, At - FVector2f(0, Real * (Lines(S, Room, EFont::Sign, Real) > 1 ? 1.23f : .73f)), Room, EFont::Sign, Real, C, 1.08f);
	}
	/** How far it is: a check, or "3/5". Nothing without it. */
	static void Badge(const FPainter& P, FVector2f Corner, int32 Has, int32 Need)
	{
		if (Has <= 0) return;
		if (Has >= Need) { P.Piece(TEXT("check"), Corner - FVector2f(28, 30), { 36, 36 }); return; }
		P.Outlined(Corner - FVector2f(38, 26), { 46, 29 }, NavyLight, 8, 3, Cream);
		P.Text(FString::Printf(TEXT("%d/%d"), Has, Need), Corner - FVector2f(15, 27), EFont::Black, 23, Cream, EAlign::Center);
	}
	static ARoundGame* RoundOf(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C ? C->GetRound() : nullptr;
	}
	static SMenuScreens* MenuOf(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C ? C->Menu() : nullptr;
	}
}
using namespace UpgradeBook;

struct FUpgradeBook
{
	explicit FUpgradeBook(SMenuScreens& InMenu) : Menu(InMenu) {}

	SMenuScreens& Menu;
	/** Only the tables of weapons, effects and merges. Nothing is on this car. */
	FLoadout Tables;
	int32 Tab = 0;
	/** What the big sign is about, on each page. */
	FName Picked[Parts];
	FName CarShown = "Buggy";
	float X0 = 30, Bottom = 1050;
	/** On a phone the list and the big sign take turns, and both are a good third bigger: a tap on a tile brings its sign, and Back the list. On a PC both are there. */
	bool bPhone = false, bOnlySign = false;
	bool List() const { return !bPhone || !bOnlySign; }
	bool Sign() const { return !bPhone || bOnlySign; }
	void PhoneFrame(FPainter& P)
	{
		constexpr float ListWide = Wide - SignWide - 26.f;
		const float Shown = !bOnlySign ? ListWide : Tab == TowerList ? Wide - 3.f * (154.f + Gap) - 12.f : SignWide;
		X0 = bOnlySign ? (Menu.W + Shown) * .5f - Wide : (Menu.W - ListWide) * .5f;
		Menu.RowScroll = FMath::Clamp(Menu.RowScroll, 0.f, FMath::Max(1066.f - Menu.H, 0.f));
		Top = 176.f - Menu.RowScroll; Bottom = 1050.f - Menu.RowScroll;
	}
	/** The strip with the pages lies over whatever moves below it. */
	void PhoneTabs(FPainter& P)
	{
		const float Left = -SheetRim.Left, Full = Menu.W + SheetRim.Left + SheetRim.Right;
		P.Fill({ Left, -SheetRim.Top }, { Full, 112.f + SheetRim.Top }, Ink);
		if (const float Most = FMath::Max(1066.f - Menu.H, 0.f); Menu.RowScroll < Most - 20.f) Menu.PhoneMore(P, "MoreDown", { Menu.W * .5f - 110, Menu.H - 82 }, { 220, 74 }, 1, Menu.RowScroll, Most, { Left, Full });
		Menu.Add("Strip", { Left, -SheetRim.Top }, { Full, 112.f + SheetRim.Top }, [] {}, true);
		Menu.Button(P, "Home", EPlate::Cream, { 8, 10 }, { 150, 92 }, TEXT("Back"), 30, [this] { if (bOnlySign) { bOnlySign = false; Menu.RowScroll = 0.f; Menu.Sound(TEXT("ui_back"), 2); } else Menu.LeaveBook(); }, nullptr, true);
		int32 Many = 0; float Words = 0.f;
		for (int32 i = 0; i < Parts; ++i) if (HasPage(i)) { ++Many; Words += Measure(PartNames[i], Font(EFont::ExtraBold, 28)).X; }
		const float Edge = (Menu.W - 174.f - Many * 8.f - Words) / FMath::Max(Many, 1);
		float X = 170.f;
		for (int32 i = 0; i < Parts; ++i)
		{
			if (!HasPage(i)) continue;
			const float TabW = Measure(PartNames[i], Font(EFont::ExtraBold, 28)).X + Edge;
			P.Plate(i == Tab ? EPlate::Mustard : EPlate::Navy, { X, 10 }, { TabW, 92 });
			P.Text(PartNames[i], { X + TabW * .5f, 36 }, EFont::ExtraBold, 28, i == Tab ? Ink : Cream, EAlign::Center);
			Menu.Add(FName(*FString::Printf(TEXT("Page%d"), i)), { X, 10 }, { TabW, 92 }, [this, i] { Menu.Sound(TEXT("ui_click"), 3); Show(i); }, true);
			X += TabW + 8.f;
		}
	}

	// ---------------------------------------------------------------- what there is, and what the player has

	const FGameData& Data() const { return FGameData::Get(); }
	int32 MostWeapon() const { return FMath::RoundToInt(Data().Rule("WeaponMaxLevel")); }
	/** The round behind the pause menu. On the title there is none. */
	const ARoundGame* Run() const { return bMarks && Menu.Round && Menu.Round->HasSetup() && !Menu.CoversWorld() ? Menu.Round : nullptr; }
	const FLoadout* Mine() const { const ARoundGame* R = Run(); return R && R->Arms() ? &R->Arms()->Load : nullptr; }
	int32 HasWeapon(FName Name) const { const FLoadout* L = Mine(); return L ? L->WeaponLevel(Name) : 0; }
	int32 HasEffect(FName Name) const { const FLoadout* L = Mine(); return L ? L->EffectLevel(Name) : 0; }
	int32 HasKey(const FRecipe& R) const { const FLoadout* L = Mine(); return L ? L->KeyLevel(R) : 0; }
	int32 BestTier(FName Tower, int32 Path) const
	{
		int32 Best = 0;
		if (const ARoundGame* R = Run()) for (const ATowerActor* T : R->AllTowers()) if (T && T->Info && T->Info->Name == Tower) Best = FMath::Max(Best, T->Tier[Path]);
		return Best;
	}
	int32 Built(FName Tower) const
	{
		int32 N = 0;
		if (const ARoundGame* R = Run()) for (const ATowerActor* T : R->AllTowers()) N += T && T->Info && T->Info->Name == Tower;
		return N;
	}
	/** 0 nothing yet, more the closer it is. An effect alone is no start. */
	int32 Close(const FRecipe& R) const
	{
		if (HasWeapon(R.Name)) return 100;
		const int32 Levels = HasWeapon(R.Weapon1) + HasWeapon(R.Weapon2);
		return Levels ? Levels * 2 + (HasKey(R) >= R.EffectLevel) : 0;
	}
	bool AllThere(const FRecipe& R) const { return !HasWeapon(R.Name) && HasWeapon(R.Weapon1) >= MostWeapon() && HasWeapon(R.Weapon2) >= MostWeapon() && HasKey(R) >= R.EffectLevel; }

	TArray<const FRecipe*> Recipes(FName With = NAME_None) const
	{
		TArray<const FRecipe*> Out;
		for (const FRecipe& R : Tables.AllRecipes()) if ((R.bReady || bUnfinished) && (With.IsNone() || R.Has(With))) Out.Add(&R);
		if (bStartedFirst && Mine()) Out.StableSort([this](const FRecipe& A, const FRecipe& B) { return Close(A) > Close(B); });
		return Out;
	}
	TArray<FMergeInfo> Merged() const
	{
		TArray<FMergeInfo> Out;
		for (const FName N : MergedTowers::Names()) if (const TOptional<FMergeInfo> M = MergedTowers::Info(N); M && (M->bReady || bUnfinished || FMerged::bAnyRound)) Out.Add(*M);
		return Out;
	}
	/** Bosses that only other modes or the workshop know are nothing to meet here. */
	static bool IsOnAMap(FName Boss)
	{
		for (const FDataRow& M : FGameData::Get().Table("maps").Rows) if (M.Name("MidBoss") == Boss || M.Name("EndBoss") == Boss) return true;
		return false;
	}
	TArray<FName> Names(int32 Part) const
	{
		TArray<FName> Out;
		if (Part == WeaponMerges) for (const FRecipe* R : Recipes()) Out.Add(R->Name);
		if (Part == TowerMerges) for (const FMergeInfo& M : Merged()) Out.Add(M.Name);
		if (Part == WeaponList) for (const FName N : Tables.WeaponNames()) if (const FWeaponInfo* I = Tables.Weapon(N); !I->bSuper && (I->bReady || bUnfinished)) Out.Add(N);
		if (Part == EffectList) Out = Tables.EffectNames();
		if (Part == TowerList) for (const FName N : Data().TowerOrder) if (const FTowerInfo* I = Data().Tower(N); I && (I->bReady || bUnfinished) && !MergedTowers::Info(N)) Out.Add(N);
		if (Part == CarList)
		{
			for (const FDataRow& R : Data().Table("cars").Rows) if (const FName N(*R.Cells[0]); bUnfinished ? Data().Table("car_extras").Find(N) != nullptr : UProfile::InGame("Car", N) && !Menu.Me().IsSecret(N)) Out.Add(N);
			Out.Append(UProfile::Parts());
		}
		if (Part == EnemyList) for (const bool bBoss : { false, true }) for (const FDataRow& R : Data().Table("enemies").Rows) if (const FName N(*R.Cells[0]); Data().Enemy(N).bBoss == bBoss && (!bBoss || bUnfinished || IsOnAMap(N))) Out.Add(N);
		return Out;
	}
	bool HasPage(int32 Part) const { return Part != TowerMerges || Merged().Num() > 0; }

	// ---------------------------------------------------------------- opening and turning pages

	void Show(int32 Part)
	{
		Tab = Part;
		const TArray<FName> All = Names(Tab);
		if (!All.Contains(Picked[Tab])) Picked[Tab] = All.Num() ? All[0] : NAME_None;
		Menu.Spots.Focus(SpotOf(Picked[Tab]));
		Menu.PageAt = Menu.Now;
		bOnlySign = false; Menu.RowScroll = 0.f;
	}
	void Turn(int32 Way)
	{
		int32 To = Tab;
		do To = (To + Way + Parts) % Parts; while (!HasPage(To) && To != Tab);
		Menu.Sound(TEXT("ui_click"), 3);
		Show(To);
	}

	// ---------------------------------------------------------------- pieces

	/** Something to pick. Looking at it is enough. Only a car can be pressed too: then the garage below is about that one. */
	bool Tile(FPainter& P, FName Name, FVector2f At, FVector2f Size, EPlate Kind, TFunction<void()> Act = nullptr)
	{
		const FName Id = SpotOf(Name);
		if (Menu.On(Id)) Picked[Tab] = Name;
		const bool bHere = Picked[Tab] == Name;
		if (bHere) P.FocusRing(At, Size);
		P.Plate(Kind, At, Size);
		Menu.Add(Id, At, Size, [this, Act, Name] { Menu.Hop(); if (Act) Act(); if (bPhone) { Picked[Tab] = Name; bOnlySign = true; Menu.RowScroll = 0.f; } }, true);
		return bHere;
	}
	/** The effect that opens a merge. With two that work, both with "or" between them. */
	void Key(const FPainter& P, const FRecipe& R, FVector2f At, float Cell) const
	{
		if (!R.HasTwoKeys()) { P.Image(FLootScreen::Icon(R.Effect), At, { Cell, Cell }); return; }
		const float Small = Cell * .62f;
		P.Image(FLootScreen::Icon(R.Effect), At, { Small, Small });
		P.Image(FLootScreen::Icon(R.Effect2), At + FVector2f(Cell - Small, Cell - Small), { Small, Small });
		P.Text(TEXT("or"), At + FVector2f(Cell * .82f, -2), EFont::Black, 21, Cream, EAlign::Center, 3);
	}
	static void Between(const FPainter& P, const TCHAR* What, FVector2f Mid) { P.Text(What, Mid - FVector2f(0, 25), EFont::Black, 38, Mustard, EAlign::Center); }
	/** This plus this plus that becomes the big one. Returns how wide it is. */
	float Sum(const FPainter& P, const FRecipe& R, FVector2f At, float Cell) const
	{
		const float Step = Cell + 30.f, Big = Cell * 1.22f, Mid = At.Y + Cell * .5f;
		const bool bMade = HasWeapon(R.Name) > 0;
		P.Image(FLootScreen::Icon(R.Weapon1), At, { Cell, Cell });
		Between(P, TEXT("+"), { At.X + Cell + 15, Mid });
		P.Image(FLootScreen::Icon(R.Weapon2), At + FVector2f(Step, 0), { Cell, Cell });
		Between(P, TEXT("+"), { At.X + Step + Cell + 15, Mid });
		Key(P, R, At + FVector2f(Step * 2, 0), Cell);
		Between(P, TEXT("="), { At.X + Step * 2 + Cell + 17, Mid });
		P.Image(FLootScreen::Icon(R.Name), { At.X + Step * 3 + 4, Mid - Big * .5f }, { Big, Big });
		if (bMade) Badge(P, { At.X + Step * 3 + 4 + Big, Mid + Big * .5f }, 1, 1);
		else
		{
			Badge(P, At + FVector2f(Cell, Cell), HasWeapon(R.Weapon1), MostWeapon());
			Badge(P, At + FVector2f(Step + Cell, Cell), HasWeapon(R.Weapon2), MostWeapon());
			Badge(P, At + FVector2f(Step * 2 + Cell, Cell), HasKey(R), R.EffectLevel);
		}
		return Step * 3 + 4 + Big;
	}
	/** One thing a merge needs, on the big sign. */
	void Need(const FPainter& P, FVector2f At, float Width, const FString& Name, const FString& Under, int32 Has, int32 Of, TFunctionRef<void(FVector2f)> Picture) const
	{
		P.Fill(At, { Width, 88 }, NavyLight, 12);
		Picture(At + FVector2f(12, 7));
		const float Room = Width - 112.f - (Run() ? 70.f : 14.f);
		Fitted(P, Name, At + FVector2f(104, 12), Room, EFont::ExtraBold, 30);
		Fitted(P, Under, At + FVector2f(104, 47), Room, EFont::Bold, 25, Quiet);
		Badge(P, At + FVector2f(Width - 18, 62), Has, Of);
	}
	/** The first time pays a sticker, and the save remembers it. */
	float Sticker(const FPainter& P, FName Name, FVector2f At) const
	{
		if (!Menu.Me().HasSticker(Name)) return 0.f;
		const FString S = TEXT("You made this once");
		P.Star(At + FVector2f(16, 18), 14, Mustard);
		P.Text(S, At + FVector2f(40, 0), EFont::ExtraBold, 26, Mustard);
		return 40.f;
	}
	FVector2f SignAt() const { return { X0 + Wide - SignWide, Top }; }
	/** The big sign on the right. Returns where its content starts. */
	FVector2f BigSign(const FPainter& P, float Width = SignWide) const
	{
		const FVector2f At(X0 + Wide - Width, Top);
		P.Plate(EPlate::Rivets, At, { Width, Bottom - Top });
		return At + FVector2f(30, 26);
	}
	/** Picture, name and one line about it. Returns the next y. */
	float Header(const FPainter& P, FVector2f In, const FString& Picture, const FString& Name, const FString& What, float PictureSize = 124.f) const
	{
		const float Room = SignWide - 60.f;
		P.Image(Picture, In, { PictureSize, PictureSize });
		Name2(P, Name, In + FVector2f(PictureSize + 20, PictureSize * .5f), Room - PictureSize - 20.f, 42, Mustard);
		const float Y = In.Y + PictureSize + 14.f;
		return Y + P.Wrapped(Dot(What), { In.X, Y }, Room, EFont::Bold, 28, Cream, 1.17f) + 16.f;
	}
	static float Caption(const FPainter& P, FVector2f At, const FString& S) { P.Text(S, At, EFont::Sign, 27, Mustard); return At.Y + 44.f; }
	/** A numbered line. Done ones are filled, the next one glows in a round. */
	void Step(const FPainter& P, FVector2f At, float Width, int32 Number, const FString& What, const FString& Right, int32 Has) const
	{
		const bool bDone = Number <= Has;
		P.Circle(At + FVector2f(18, 19), 17, bDone ? Mustard : Ink, 3, bDone ? Ink : Quiet);
		P.Text(FString::FromInt(Number), At + FVector2f(18, 2), EFont::Black, 25, bDone ? Ink : Cream, EAlign::Center);
		const float RightWide = Right.IsEmpty() ? 0.f : P.Text(Right, At + FVector2f(Width, 1), EFont::Black, 28, Mustard, EAlign::Right) + 14.f;
		Fitted(P, What, At + FVector2f(50, 2), Width - 50.f - RightWide, EFont::Bold, 28, bDone || !Has ? Cream : Quiet);
	}

	// ---------------------------------------------------------------- merges

	/** Two columns of cards, the same height on every page with merges. */
	struct FCards { float Width, High, Step; int32 Rows; };
	FCards CardsFor(int32 N) const
	{
		FCards C;
		C.Rows = FMath::Max((N + 1) / 2, 5);
		C.Step = FMath::Min((Bottom - Top + Gap) / C.Rows, 150.f);
		C.High = C.Step - Gap;
		C.Width = (Wide - SignWide - 26.f - Gap) * .5f;
		return C;
	}

	void PaintWeaponMerges(FPainter& P)
	{
		const TArray<const FRecipe*> All = Recipes();
		const FCards C = CardsFor(All.Num());
		const float Cell = FMath::Min(C.High - 34.f, 80.f);
		if (List()) for (int32 i = 0; i < All.Num(); ++i)
		{
			const FRecipe& R = *All[i];
			const FVector2f At(X0 + i % 2 * (C.Width + Gap), Top + i / 2 * C.Step);
			Tile(P, R.Name, At, { C.Width, C.High }, HasWeapon(R.Name) || AllThere(R) ? EPlate::Teal : EPlate::Navy);
			const float End = 20.f + Sum(P, R, At + FVector2f(20, (C.High - Cell) * .5f), Cell) + 12.f;
			const FString& Title = Tables.Weapon(R.Name)->DisplayName;
			const float Room = C.Width - End - 16.f;
			Name2(P, Title, At + FVector2f(End, C.High * .5f), Room, 22);
		}
		const FRecipe* R = Tables.Recipe(Picked[Tab]);
		if (!R) return;
		const FWeaponInfo& Super = *Tables.Weapon(R->Name);
		const float Width = SignWide - 60.f;
		if (!Sign()) return;
		const FVector2f In = BigSign(P);
		float Y = Header(P, In, FLootScreen::Icon(R->Name), Super.DisplayName, Super.What, 176);
		Y += Sticker(P, R->Name, { In.X, Y - 6 });
		Y = Caption(P, { In.X, Y }, TEXT("You need"));
		const int32 Most = MostWeapon();
		for (const FName N : { R->Weapon1, R->Weapon2 })
		{
			Need(P, { In.X, Y }, Width, Tables.Weapon(N)->DisplayName, FString::Printf(TEXT("Weapon at level %d"), Most), HasWeapon(R->Name) ? Most : HasWeapon(N), Most, [&](FVector2f A) { P.Image(FLootScreen::Icon(N), A, { 74, 74 }); });
			Y += 98;
		}
		const FString One = Tables.Effect(R->Effect) ? Tables.Effect(R->Effect)->DisplayName : FSpelled::Of(R->Effect);
		const FEffectInfo* Other = R->HasTwoKeys() ? Tables.Effect(R->Effect2) : nullptr;
		Need(P, { In.X, Y }, Width, Other ? One + TEXT(" or ") + Other->DisplayName.ToLower() : One, R->EffectLevel > 1 ? FString::Printf(TEXT("Effect at level %d"), R->EffectLevel) : FString(TEXT("Effect, any level")), HasKey(*R), R->EffectLevel, [&](FVector2f A) { Key(P, *R, A, 74); });
		Y += 98;
		const FString Then = HasWeapon(R->Name) ? FString(TEXT("It's on your car.")) : AllThere(*R) ? FString(TEXT("You have it all! A chest will ask you soon.")) : FString::Printf(TEXT("Then drive on. After %d seconds, the next chest asks if you want to merge them."), FMath::RoundToInt(FLoadout::WaitForMerge()));
		P.Wrapped(Then, { In.X, Y + 6 }, Width, EFont::Bold, 27, AllThere(*R) ? Mustard : Cream, 1.17f);
	}

	void PaintTowerMerges(FPainter& P)
	{
		const TArray<FMergeInfo> All = Merged();
		const FCards C = CardsFor(All.Num());
		if (List()) for (int32 i = 0; i < All.Num(); ++i)
		{
			const FMergeInfo& M = All[i];
			const FVector2f At(X0 + i % 2 * (C.Width + Gap), Top + i / 2 * C.Step);
			Tile(P, M.Name, At, { C.Width, C.High }, Built(M.Name) ? EPlate::Teal : EPlate::Navy);
			const FVector2f Box(104, C.High - 18);
			for (int32 k = 0; k < 2; ++k)
			{
				const FVector2f Spot = At + FVector2f(16 + k * 136, 9);
				P.Standing(TowerPicture(M.From[k]), Spot, Box);
				Badge(P, Spot + Box, FMath::Max(BestTier(M.From[k], 0), BestTier(M.From[k], 1)), 6);
			}
			Between(P, TEXT("+"), At + FVector2f(136, C.High * .5f));
			Between(P, TEXT("="), At + FVector2f(274, C.High * .5f));
			P.Standing(TowerPicture(M.Name), At + FVector2f(292, 5), { 126, C.High - 10 });
			const float Room = C.Width - 428.f - 14.f;
			Name2(P, M.DisplayName, At + FVector2f(428, C.High * .5f), Room, 22);
		}
		const FMergeInfo* M = All.FindByPredicate([this](const FMergeInfo& X) { return X.Name == Picked[Tab]; });
		if (!M) return;
		const float Width = SignWide - 60.f;
		if (!Sign()) return;
		const FVector2f In = BigSign(P);
		float Y = Header(P, In, TowerPicture(M->Name), M->DisplayName, M->What, 196);
		Y += Sticker(P, M->Name, { In.X, Y - 6 });
		Y = Caption(P, { In.X, Y }, TEXT("You need"));
		for (const FName N : M->From)
		{
			const FTowerInfo* I = Data().Tower(N);
			Need(P, { In.X, Y }, Width, I ? I->DisplayName : FSpelled::Of(N), TEXT("One path upgraded to 6"), FMath::Max(BestTier(N, 0), BestTier(N, 1)), 6, [&](FVector2f A) { P.Standing(TowerPicture(N), A, { 80, 74 }); });
			Y += 98;
		}
		const FString InEndless = Number(FMath::RoundToInt(Data().Rule("MergeXp"))), InRounds = Number(MergedTowers::RoundPrice());
		const bool bRounds = FMerged::bAnyRound || MergedTowers::Chance() > 0.f;
		const FString Price = FMerged::bFree ? FString(TEXT("It's free.")) : bRounds && InEndless != InRounds ? FString::Printf(TEXT("It costs %s XP, and %s in a normal round."), *InEndless, *InRounds) : FString::Printf(TEXT("It costs %s XP."), *InEndless);
		P.Wrapped((FMerged::bAnyRound ? FString(TEXT("Build them side by side, then open one of them. ")) : MergedTowers::Chance() > 0.f ? FString(TEXT("Build them side by side. In endless mode, and now and then in a normal round, open one of them and merge. ")) : FString(TEXT("Build them side by side. In endless mode, open one of them and merge. "))) + Price, { In.X, Y + 6 }, Width, EFont::Bold, 27, Cream, 1.17f);
	}

	// ---------------------------------------------------------------- weapons and effects

	/** Round pictures with their names. */
	void Grid(FPainter& P, const TArray<FName>& All, bool bEffects)
	{
		constexpr int32 Across = 7;
		const int32 Rows = FMath::DivideAndRoundUp(All.Num(), Across);
		const float Width = (Wide - SignWide - 26.f - (Across - 1) * Gap) / Across, StepY = FMath::Min((Bottom - Top + Gap) / FMath::Max(Rows, 1), 216.f), High = StepY - Gap, Pic = FMath::Min(High - 78.f, 112.f);
		if (List()) for (int32 i = 0; i < All.Num(); ++i)
		{
			const FName N = All[i];
			const FVector2f At(X0 + i % Across * (Width + Gap), Top + i / Across * StepY);
			const int32 Has = bEffects ? HasEffect(N) : HasWeapon(N), Most = bEffects ? FMath::RoundToInt(Data().Rule("EffectMaxLevel")) : MostWeapon();
			Tile(P, N, At, { Width, High }, Has ? EPlate::Teal : EPlate::Navy);
			const FVector2f Spot = At + FVector2f((Width - Pic) * .5f, 12);
			P.Image(FLootScreen::Icon(N), Spot, { Pic, Pic });
			Badge(P, Spot + FVector2f(Pic + 6, Pic), Has, Most);
			const FString& Title = bEffects ? Tables.Effect(N)->DisplayName : Tables.Weapon(N)->DisplayName;
			const bool bTwo = Measure(Title, Font(EFont::ExtraBold, 25)).X > Width - 30.f;
			P.Wrapped(Title, At + FVector2f(15, Pic + (bTwo ? 15 : 27)), Width - 30.f, EFont::ExtraBold, 25, Cream, 1.02f, EAlign::Center);
		}
	}
	/** The merges something is part of, on the big sign. */
	float MergesOf(const FPainter& P, FVector2f At, FName Name) const
	{
		const TArray<const FRecipe*> All = Recipes(Name);
		if (!All.Num()) return At.Y;
		float Y = Caption(P, At, TEXT("Merges into"));
		for (const FRecipe* R : All)
		{
			const float End = Sum(P, *R, { At.X, Y + 8 }, 68) + 14.f;
			const float Room = SignWide - 60.f - End;
			const FString& Title = Tables.Weapon(R->Name)->DisplayName;
			Name2(P, Title, { At.X + End, Y + 42 }, Room, 24);
			Y += 94;
		}
		return Y;
	}

	void PaintWeapons(FPainter& P)
	{
		Grid(P, Names(Tab), false);
		const FName N = Picked[Tab];
		const FWeaponInfo* W = Tables.Weapon(N);
		if (!W) return;
		const float Width = SignWide - 60.f;
		if (!Sign()) return;
		const FVector2f In = BigSign(P);
		float Y = Header(P, In, FLootScreen::Icon(N), W->DisplayName, W->What);
		const int32 Most = MostWeapon();
		for (int32 L = 1; L <= Most; ++L, Y += 42) Step(P, { In.X, Y }, Width, L, Data().Weapon(N, L).New, FString(), HasWeapon(N));
		Y += 12;
		const FEvolution* E = FLoadout::Evolution(N);
		const TArray<FName> Keys = Tables.KeysOf(N);
		if (E && Keys.Num() && (E->bReady || bUnfinished))
		{
			// Its new trick is purple, like the ring around it on the car.
			P.Outlined({ In.X, Y }, { Width, 142 }, Ink, 12, 4, Purple);
			float X = In.X + 18;
			X += P.Text(FString::Printf(TEXT("Level %d and"), Most), { X, Y + 15 }, EFont::ExtraBold, 26, Lilac) + 10;
			for (int32 i = 0; i < Keys.Num(); ++i)
			{
				if (i) X += P.Text(TEXT("or"), { X, Y + 15 }, EFont::ExtraBold, 26, Lilac) + 8;
				P.Image(FLootScreen::Icon(Keys[i]), { X, Y + 8 }, { 48, 48 });
				Badge(P, { X + 50, Y + 56 }, HasEffect(Keys[i]) > 0, 1);
				X += 58;
			}
			if (Keys.Num() == 1) Fitted(P, Tables.Effect(Keys[0])->DisplayName.ToLower(), { X, Y + 15 }, In.X + Width - 18 - X, EFont::ExtraBold, 26, Lilac);
			Fitted(P, TEXT("New trick: ") + E->DisplayName, { In.X + 18, Y + 60 }, Width - 36, EFont::Sign, 27, Cream);
			Fitted(P, Dot(E->What), { In.X + 18, Y + 102 }, Width - 36, EFont::Bold, 27, Cream);
			Y += 154;
		}
		MergesOf(P, { In.X, Y }, N);
	}

	void PaintEffects(FPainter& P)
	{
		Grid(P, Names(Tab), true);
		const FName N = Picked[Tab];
		const FEffectInfo* E = Tables.Effect(N);
		if (!E) return;
		const float Width = SignWide - 60.f;
		if (!Sign()) return;
		const FVector2f In = BigSign(P);
		float Y = Header(P, In, FLootScreen::Icon(N), E->DisplayName, E->What);
		for (int32 L = 1; L <= 3; ++L, Y += 44)
		{
			// The same words as on the signs of a chest, counted from nothing.
			FOffer O; O.Name = N; O.bEffect = true; O.To = L;
			FString What, By;
			FLootScreen::Change(Tables, O, What, By);
			const FString Other = bBothBonuses ? E->OtherBonus(L) : FString();
			if (Other.IsEmpty()) Step(P, { In.X, Y }, Width, L, What, By, HasEffect(N));
			else Step(P, { In.X, Y }, Width, L, What + TEXT(" ") + By, Other, HasEffect(N));
		}
		const float Was = Y + 16;
		Y = MergesOf(P, { In.X, Was }, N);
		// A weapon learns its trick with the same effect that opens its merge.
		TArray<FName> Learn;
		for (const FName Of : Tables.WeaponNames()) if (const FEvolution* Trick = FLoadout::Evolution(Of); Trick && (Trick->bReady || bUnfinished) && Tables.KeysOf(Of).Contains(N)) Learn.Add(Of);
		if (Y <= Was || Learn.IsEmpty()) return;
		Fitted(P, Learn.Num() == 1 ? TEXT("It also teaches this weapon a new trick:") : TEXT("It also teaches these weapons a new trick:"), { In.X, Y + 10 }, Width, EFont::Bold, 27, Lilac);
		// As big as the sign has room for, all in one row
		const float Cell = FMath::Clamp(FMath::Min(Bottom - 24.f - (Y + 52.f), (Width - (Learn.Num() - 1) * 14.f) / Learn.Num()), 30.f, 84.f);
		for (int32 i = 0; i < Learn.Num(); ++i) P.Image(FLootScreen::Icon(Learn[i]), { In.X + i * (Cell + 14.f), Y + 52.f }, { Cell, Cell });
	}

	// ---------------------------------------------------------------- towers

	void PaintTowers(FPainter& P)
	{
		const TArray<FName> All = Names(Tab);
		constexpr int32 Across = 3;
		const int32 Rows = FMath::DivideAndRoundUp(All.Num(), Across);
		const float TileW = 154.f, StepY = FMath::Min((Bottom - Top + Gap) / FMath::Max(Rows, 1), 210.f), High = StepY - Gap;
		const TArray<FName>& Brought = Menu.Me().Loadout().Towers;
		if (List()) for (int32 i = 0; i < All.Num(); ++i)
		{
			const FName N = All[i];
			const FVector2f At(X0 + i % Across * (TileW + Gap), Top + i / Across * StepY);
			Tile(P, N, At, { TileW, High }, Run() && Brought.Contains(N) ? EPlate::Teal : EPlate::Navy);
			P.Standing(TowerPicture(N), At + FVector2f(14, 14), { TileW - 28, High - 62 });
			if (!Menu.Me().Owns("Tower", N)) Menu.Lock(P, At + FVector2f(TileW - 28, 30), 34);
			if (const int32 Many = Built(N)) { P.Outlined(At + FVector2f(TileW - 54, High - 78), { 44, 30 }, Mustard, 8, 3); P.Text(FString::Printf(TEXT("%d\u00D7"), Many), At + FVector2f(TileW - 32, High - 80), EFont::Black, 25, Ink, EAlign::Center); }
			Fitted(P, Data().Tower(N)->DisplayName, At + FVector2f(TileW * .5f, High - 44), TileW - 46, EFont::ExtraBold, 25, Cream, EAlign::Center);
		}
		const FTowerInfo* T = Data().Tower(Picked[Tab]);
		if (!T) return;
		const float SignW = Wide - Across * (TileW + Gap) - 12.f, ColW = (SignW - 60.f - 26.f) * .5f;
		if (!Sign()) return;
		const FVector2f In = BigSign(P, SignW);
		P.Standing(TowerPicture(T->Name), In + FVector2f(0, -8), { 140, 146 });
		const float NameW = Fitted(P, T->DisplayName, In + FVector2f(160, 0), 460, EFont::Sign, 42, Mustard);
		const int32 Stars = UProfile::StarsForTower(T->Name);
		const bool bMine = Menu.Me().Owns("Tower", T->Name);
		const FString Price = FString::Printf(TEXT("%d XP to build"), T->BuildXp) + (bMine || !Stars ? FString() : FString::Printf(TEXT(". Opens with %d %s"), Stars, Stars == 1 ? TEXT("star") : TEXT("stars")));

		// Who it merges with, at the far right
		float Room = SignW - 60.f - 160.f;
		TArray<FName> Mates;
		for (const FMergeInfo& M : Merged()) if (M.From[0] == T->Name || M.From[1] == T->Name) Mates.Add(M.From[0] == T->Name ? M.From[1] : M.From[0]);
		if (Mates.Num())
		{
			const float MatesW = Mates.Num() * 92.f, X = In.X + SignW - 60.f - FMath::Max(MatesW, 170.f);
			P.Text(TEXT("Merges with"), { X, In.Y - 2 }, EFont::Sign, 24, Mustard);
			for (int32 i = 0; i < Mates.Num(); ++i) P.Standing(TowerPicture(Mates[i]), { X + i * 92, In.Y + 36 }, { 84, 94 });
			Room -= FMath::Max(MatesW, 170.f) + 24.f;
		}
		P.Text(Price, In + FVector2f(160 + NameW + 22, 14), EFont::ExtraBold, 26, bMine ? Quiet : Mustard);
		P.Wrapped(Dot(T->What), In + FVector2f(160, 58), Room, EFont::Bold, 28, Cream, 1.17f);

		const FTowerLook* Look = LookOf(T->Name);
		const float Y0 = In.Y + 152.f, RowH = (Bottom - 18.f - Y0 - 54.f) / 6.f;
		for (int32 Path = 0; Path < 2; ++Path)
		{
			const FVector2f At(In.X + Path * (ColW + 26), Y0);
			const int32 Has = BestTier(T->Name, Path);
			P.Fill(At, { ColW, 46 }, Look ? Hex(Look->Path[Path].Color) : NavyLight, 10);
			const float HeadW = P.Text(Spaced(T->Paths[Path]), At + FVector2f(16, 5), EFont::Sign, 25, Cream);
			if (Look) Fitted(P, Look->Path[Path].What, At + FVector2f(HeadW + 36, 6), ColW - HeadW - 100, EFont::ExtraBold, 26, Cream);
			P.Text(TEXT("XP"), At + FVector2f(ColW - 14, 6), EFont::Black, 26, Cream, EAlign::Right);
			for (int32 i = 0; i < 6; ++i)
			{
				const FUpgradeInfo& U = T->Upgrades[Path][i];
				const FVector2f A = At + FVector2f(0, 54 + i * RowH), Size(ColW, RowH - 8);
				P.Fill(A, Size, i == 5 ? Hex(0x3A5A7A) : NavyLight, 12);
				const FString Full = TowerPicture(T->Name, Path, i + 1);
				P.Standing(Full, A + FVector2f(6, 3), { 112, Size.Y - 6 });
				if (i < Has) Badge(P, A + FVector2f(118, Size.Y), 1, 1);
				const float Px = Measure(Dot(U.What), Font(EFont::Bold, 25)).X > ColW - 226.f ? 23.f : 25.f;
				const bool bTwo = Measure(Dot(U.What), Font(EFont::Bold, Px)).X > ColW - 226.f;
				const float TextY = Size.Y * .5f - (bTwo ? 45.f : 32.f);
				Fitted(P, FString::Printf(TEXT("%d  %s"), i + 1, *U.DisplayName), A + FVector2f(128, TextY), ColW - 226.f, EFont::ExtraBold, 27, i == 5 ? Mustard : Cream);
				P.Wrapped(Dot(U.What), A + FVector2f(128, TextY + 32), ColW - 226.f, EFont::Bold, Px, Cream, 1.05f);
				P.Text(Number(U.XpCost), A + FVector2f(ColW - 14, Size.Y * .5f - 19), EFont::Black, 28, Mustard, EAlign::Right);
			}
		}
	}

	// ---------------------------------------------------------------- cars and the garage

	void PaintCars(FPainter& P)
	{
		const TArray<FName> All = Names(Tab);
		const TArray<FName>& Four = UProfile::Parts();
		const int32 Cars = All.Num() - Four.Num();
		// Two rows leave room for the garage below them.
		const int32 Across = FMath::Clamp(FMath::DivideAndRoundUp(Cars, 2), 5, 7), Rows = FMath::DivideAndRoundUp(Cars, Across);
		const float Left = Wide - SignWide - 26.f, TileW = (Left - (Across - 1) * Gap) / Across;
		const float StepY = FMath::Min((Bottom - Top - 360.f) / FMath::Max(Rows, 1), 214.f), High = StepY - Gap;
		const auto Title = [this](FName Car) { return Data().Table("cars").Get(Car).Text("DisplayName"); };
		if (List()) for (int32 i = 0; i < Cars; ++i)
		{
			const FName N = All[i];
			const FVector2f At(X0 + i % Across * (TileW + Gap), Top + i / Across * StepY);
			// Looking doesn't choose, or the way down to the parts would lead through other cars and end at one of theirs.
			Tile(P, N, At, { TileW, High }, CarShown == N ? EPlate::Teal : EPlate::Navy, [this, N] { CarShown = N; });
			P.Standing(CarPicture(N), At + FVector2f(20, 10), { TileW - 40, High - 64 });
			if (!Menu.Me().Owns("Car", N)) Menu.Lock(P, At + FVector2f(TileW - 30, 32), 36);
			Fitted(P, Title(N), At + FVector2f(TileW * .5f, High - 44), TileW - 46, EFont::ExtraBold, 27, Cream, EAlign::Center);
		}
		if (List())
		{
		const float PartsY = Top + Rows * StepY + 10;
		const float HeadW = P.Text(FString::Printf(TEXT("Garage: %s"), *Title(CarShown)), { X0 + 4, PartsY }, EFont::Sign, 32, Mustard, EAlign::Left, 5);
		if (Picked[Tab] != CarShown && !Four.Contains(Picked[Tab]))
		{
			const FKeyName PickKey = FGameSettings::Get().Hint(EAct::Accept);
			const float KX = X0 + 4 + HeadW + 34.f, KW = P.Key(PickKey, { KX, PartsY });
			const FString Other = FString::Printf(TEXT("Show the %s"), *Title(Picked[Tab]).ToLower());
			P.Text(Other, { KX + KW + 14.f, PartsY + 3 }, EFont::ExtraBold, FMath::Min(28.f, 28.f * (X0 + Left - KX - KW - 14.f) / FMath::Max(Measure(Other, Font(EFont::ExtraBold, 28, 4)).X, 1.f)), Cream, EAlign::Left, 4);
		}
		const float PartW = (Left - Gap) * .5f;
		for (int32 i = 0; i < Four.Num(); ++i)
		{
			const FName N = Four[i];
			const FVector2f At(X0 + i % 2 * (PartW + Gap), PartsY + 56 + i / 2 * 154), Size(PartW, 140);
			Tile(P, N, At, Size, EPlate::Navy);
			const int32 Level = Menu.Me().Level(CarShown, N);
			P.Image(TEXT("part-") + FLootScreen::Icon(N), At + FVector2f(20, 16), { 108, 108 });
			P.Text(FSpelled::Of(N), At + FVector2f(148, 26), EFont::Sign, 30);
			P.Text(FString::Printf(TEXT("%d/%d"), Level, UProfile::MostLevels), At + FVector2f(PartW - 24, 24), EFont::Black, 32, Cream, EAlign::Right);
			const float Bit = (PartW - 172.f) / UProfile::MostLevels;
			for (int32 k = 0; k < UProfile::MostLevels; ++k) P.Fill(At + FVector2f(148 + k * Bit, 82), { Bit - 5, 24 }, k < Level ? Mustard : Ink, 4);
		}

		}
		const float Width = SignWide - 60.f;
		if (Four.Contains(Picked[Tab]))
		{
			const FName Part = Picked[Tab];
			if (!Sign()) return;
			const FVector2f In = BigSign(P);
			P.Image(TEXT("part-") + FLootScreen::Icon(Part), In - FVector2f(0, 6), { 92, 92 });
			P.Text(FSpelled::Of(Part), In + FVector2f(112, 14), EFont::Sign, 42, Mustard);
			Menu.Bolt(P, In + FVector2f(Width - 42, 22), 42);
			const int32 Has = Menu.Me().Level(CarShown, Part);
			const float RowH = (Bottom - 34.f - In.Y - 104.f) / UProfile::MostLevels;
			for (int32 L = 1; L <= UProfile::MostLevels; ++L)
				if (const FDataRow* Row = Data().Table("garage_upgrades").Find(FName(*FString::Printf(TEXT("%s_%s_%d"), *CarShown.ToString(), *Part.ToString(), L))))
				{
					const FVector2f A(In.X, In.Y + 104 + (L - 1) * RowH);
					const FString& What = Row->Text("What");
					const bool bDone = L <= Has;
					P.Circle(A + FVector2f(20, RowH * .5f), 19, bDone ? Mustard : Ink, 3, bDone ? Ink : Quiet);
					P.Text(FString::FromInt(L), A + FVector2f(20, RowH * .5f - 18), EFont::Black, 26, bDone ? Ink : Cream, EAlign::Center);
					float Px = 27.f;
					while (Lines(What, Width - 140.f, EFont::Bold, Px) > 2 && Px > 18.f) Px -= 1.f;
					P.Wrapped(What, A + FVector2f(56, RowH * .5f - Px * (Lines(What, Width - 140.f, EFont::Bold, Px) > 1 ? 1.12f : .67f)), Width - 140.f, EFont::Bold, Px, Cream, 1.06f);
					if (bDone) P.Piece(TEXT("check"), A + FVector2f(Width - 38, RowH * .5f - 17), { 34, 34 });
					else P.Text(Number(Row->Int("Cost")), A + FVector2f(Width - 2, RowH * .5f - 20), EFont::Black, 29, L == Has + 1 ? Mustard : Quiet, EAlign::Right);
				}
			return;
		}
		const FDataRow* Row = Data().Table("cars").Find(Picked[Tab]);
		const FDataRow* More = Data().Table("car_extras").Find(Picked[Tab]);
		if (!Row || !More) return;
		if (!Sign()) return;
		const FVector2f In = BigSign(P);
		P.Standing(CarPicture(Picked[Tab]), In, { Width, 210 });
		Fitted(P, Row->Text("DisplayName"), In + FVector2f(Width * .5f, 220), Width, EFont::Sign, 46, Mustard, EAlign::Center);
		float Y = In.Y + 296;
		const auto Line = [&](const FString& Picture, const FString& Head, const FString& What)
		{
			P.Image(Picture, { In.X, Y }, { 78, 78 });
			P.Text(Head, { In.X + 96, Y - 2 }, EFont::ExtraBold, 29, Mustard);
			Y += FMath::Max(34.f + P.Wrapped(Dot(What), { In.X + 96, Y + 34 }, Width - 96, EFont::Bold, 27, Cream, 1.12f), 78.f) + 20.f;
		};
		const FName First = Row->Name("StartingWeapon");
		if (const FWeaponInfo* W = Tables.Weapon(First)) Line(FLootScreen::Icon(First), TEXT("Starts with: ") + W->DisplayName, W->What);
		Line(TEXT("air-time"), TEXT("Its trick: ") + Spaced(More->Name("Trick")).ToLower(), More->Text("TrickWhat"));
		if (const FString Terrain = FNewCars::GroundText(Picked[Tab]); !Terrain.IsEmpty())
			Line(TEXT("big-tank"), TEXT("Loves ") + More->Text("FavoriteGround").ToLower(), Terrain);
		Line(TEXT("tower-lighthouse"), TEXT("Helps your towers"), More->Text("TowerWhat"));
		if (!Menu.Me().Owns("Car", Picked[Tab]))
		{
			Menu.Bolt(P, { In.X + 16, Y + 2 }, 44);
			P.Text(FString::Printf(TEXT("%s garage points"), *Number(UProfile::PriceOf(Picked[Tab]))), { In.X + 96, Y + 4 }, EFont::ExtraBold, 30, Mustard);
		}
	}

	// ---------------------------------------------------------------- who comes

	/** On every map you can play, the first wave of a normal round with this enemy. */
	TArray<TPair<FString, int32>> ComesOn(FName Enemy) const
	{
		TArray<TPair<FString, int32>> Out;
		for (const FDataRow& M : Data().Table("maps").Rows)
		{
			const FName Map(*M.Cells[0]);
			if (!Menu.Me().Owns("Map", Map)) continue;
			for (const FWaveInfo& W : Data().Waves(ARoundGame::WaveList(Map, "Normal"), Map))
				if (W.Groups.ContainsByPredicate([Enemy](const FWaveGroup& G) { return G.Enemy == Enemy && G.Count > 0; })) { Out.Add({ M.Text("DisplayName"), W.Number }); break; }
		}
		return Out;
	}
	FName ComesFor;
	int32 ComesAt = -1;
	TArray<TPair<FString, int32>> Comes;

	void PaintEnemies(FPainter& P)
	{
		const TArray<FName> All = Names(Tab);
		constexpr int32 Across = 7;
		const int32 Rows = FMath::DivideAndRoundUp(All.Num(), Across);
		const float Width = (Wide - SignWide - 26.f - (Across - 1) * Gap) / Across, StepY = FMath::Min((Bottom - Top + Gap) / FMath::Max(Rows, 1), 216.f), High = StepY - Gap, Pic = FMath::Min(High - 74.f, 112.f);
		if (List()) for (int32 i = 0; i < All.Num(); ++i)
		{
			const FVector2f At(X0 + i % Across * (Width + Gap), Top + i / Across * StepY);
			const FEnemyInfo& E = Data().Enemy(All[i]);
			Tile(P, All[i], At, { Width, High }, E.bBoss ? EPlate::Red : EPlate::Navy);
			P.Image(SRoundScreens::EnemyIcon(All[i]), At + FVector2f((Width - Pic) * .5f, 12), { Pic, Pic });
			const bool bTwo = Measure(E.DisplayName, Font(EFont::ExtraBold, 23)).X > Width - 26.f;
			P.Wrapped(E.DisplayName, At + FVector2f(13, Pic + (bTwo ? 13 : 25)), Width - 26.f, EFont::ExtraBold, 23, Cream, 1.f, EAlign::Center);
		}
		const FName N = Picked[Tab];
		if (N.IsNone()) return;
		const FEnemyInfo& E = Data().Enemy(N);
		if (!Sign()) return;
		const FVector2f In = BigSign(P);
		float Y = Header(P, In, SRoundScreens::EnemyIcon(N), E.DisplayName, FNewcomers::Tip(N), 196);
		if (ComesFor != N || ComesAt != Menu.Me().Changes) { ComesFor = N; ComesAt = Menu.Me().Changes; Comes = ComesOn(N); }
		if (Comes.IsEmpty()) return;
		Y = Caption(P, { In.X, Y + 6 }, E.bBoss ? TEXT("Where and when") : TEXT("Comes from this wave on"));
		for (const TPair<FString, int32>& One : Comes)
		{
			const float RightWide = P.Text(FString::Printf(TEXT("Wave %d"), One.Value), { In.X + SignWide - 60.f, Y }, EFont::Black, 28, Mustard, EAlign::Right) + 14.f;
			Fitted(P, One.Key, { In.X, Y + 1 }, SignWide - 60.f - RightWide, EFont::Bold, 28);
			Y += 44;
		}
	}

	// ---------------------------------------------------------------- the page

	void Paint(FPainter& P)
	{
		const FKeyName BackKey = FGameSettings::Get().Hint(EAct::Back);
		const FKeyName LeftKey = FGameSettings::Get().Hint(EAct::Previous);
		const FKeyName RightKey = FGameSettings::Get().Hint(EAct::Next);
		bPhone = Fingers::Used();
		if (bPhone) PhoneFrame(P); else { X0 = (Menu.W - Wide) * .5f; Bottom = Menu.H - 30.f; Top = 176.f; bOnlySign = false; }
		if (Menu.CoversWorld()) Menu.Backdrop(P, TEXT("drive-jump"), true, .45f);
		else P.Fill({ 0, 0 }, { Menu.W, Menu.H }, Hex(0x0E1B28, .72f));
		if (!HasPage(Tab)) Show(WeaponMerges);

		const TCHAR* const Hints[Parts] = {
			TEXT("Max both weapons and get the matching effect. A chest offers the merge."), FMerged::bAnyRound || MergedTowers::Chance() > 0.f ? TEXT("Merge two finished towers side by side.") : TEXT("In Endless, merge two finished towers side by side."),
			TEXT("A max-level weapon learns a trick with its matching effect. No merge needed."), TEXT("Effects come from chests and make all your weapons or your car better."),
			AEndless::SideTiers(Menu.CoversWorld() ? nullptr : Menu.Round, 2) == 6 ? TEXT("In Endless you can take both paths to 6.") : TEXT("Take one path to 6 and the other to 2."), TEXT("Garage upgrades stay forever. You buy them with garage points."), TEXT("Who comes for your tank, and what helps.") };
		if (List()) P.Text(Hints[Tab], { X0 + 4, Top - 54.f }, EFont::ExtraBold, 29, Cream, EAlign::Left, 4);

		switch (Tab)
		{
		case WeaponMerges: PaintWeaponMerges(P); break;
		case TowerMerges: PaintTowerMerges(P); break;
		case WeaponList: PaintWeapons(P); break;
		case EffectList: PaintEffects(P); break;
		case TowerList: PaintTowers(P); break;
		case CarList: PaintCars(P); break;
		default: PaintEnemies(P); break;
		}

		if (bPhone) { PhoneTabs(P); return; }
		// The same tabs as before a round
		Menu.Button(P, "Home", EPlate::Cream, { X0, 30 }, { 176, 66 }, TEXT("Back"), 26, [this] { Menu.LeaveBook(); }, &BackKey, true, true);
		float X = X0 + 194, Words = 0;
		if (P.bPad) X += P.Key(LeftKey, { X, 42 }) + 12;
		int32 Many = 0;
		for (int32 i = 0; i < Parts; ++i) if (HasPage(i)) { Words += Measure(PartNames[i], Font(EFont::Sign, 27)).X; ++Many; }
		const float Edge = FMath::Clamp((X0 + Wide - X - Many * 12 - (P.bPad ? 70 : 0) - Words) / (Many * 2), 9.f, 28.f);
		for (int32 i = 0; i < Parts; ++i)
		{
			if (!HasPage(i)) continue;
			const FName Id(*FString::Printf(TEXT("Page%d"), i));
			const float TabW = Measure(PartNames[i], Font(EFont::Sign, 27)).X + Edge * 2;
			if (Menu.On(Id)) P.FocusRing({ X, 26 }, { TabW, 74 });
			P.Plate(i == Tab ? EPlate::Mustard : EPlate::Navy, { X, 26 }, { TabW, 74 });
			P.Text(PartNames[i], { X + Edge, 44 }, EFont::Sign, 27, i == Tab ? Ink : Cream);
			if (i != Tab) Menu.Add(Id, { X, 26 }, { TabW, 74 }, [this, i] { Menu.Sound(TEXT("ui_click"), 3); Show(i); }, true);
			X += TabW + 12;
		}
		if (P.bPad) P.Key(RightKey, { X, 42 });
	}
};

// ---------------------------------------------------------------- hooked into the menus

void SMenuScreens::OpenBook(int32 Part)
{
	if (!UpgradeSigns) UpgradeSigns = MakeShared<FUpgradeBook>(*this);
	const EMenu Was = Page == EMenu::Book ? From : Page;
	Sound(TEXT("ui_click"), 3);
	Open(EMenu::Book);
	From = Was;
	UpgradeSigns->Tables.Reset("PersonalWave");
	UpgradeSigns->Tables.Clear();
	UpgradeSigns->CarShown = Pick.Car;
	// In a round it opens on the merge that is closest, not on the last one looked at.
	if (bStartedFirst && UpgradeSigns->Run()) UpgradeSigns->Picked[WeaponMerges] = UpgradeSigns->Picked[TowerMerges] = NAME_None;
	UpgradeSigns->Show(FMath::Clamp(Part < 0 ? OpensOn : Part, 0, Parts - 1));
}

void SMenuScreens::LeaveBook()
{
	Sound(TEXT("ui_back"), 2);
	Open(From);
	Spots.Focus("Book");
}

void SMenuScreens::TurnBook(int32 Way) { if (UpgradeSigns) UpgradeSigns->Turn(Way); }
void SMenuScreens::Book(FPainter& P) { if (UpgradeSigns) UpgradeSigns->Paint(P); }

// ---------------------------------------------------------------- the F1 page

namespace UpgradeBook
{
	static FTunePageMaker Page(TEXT("All upgrades"), 48, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto Open = [Me](int32 Part) { SMenuScreens* M = MenuOf(Me->World()); const ARoundGame* R = RoundOf(Me->World()); if (M && R && !R->IsOver()) M->OpenBook(Part); else Me->Say(TEXT("Not now")); };
		P.Action(TEXT("Open the page"), [Open] { Open(-1); });
		P.Choice(TEXT("Opens on"), "BookOpensOn", [] { TArray<FString> Out; for (const TCHAR* N : PartNames) Out.Add(N); return Out; }, [] { return OpensOn; }, [](int32 i) { OpensOn = FMath::Clamp(i, 0, Parts - 1); });
		P.Switch(TEXT("Show both bonuses at each effect level"), "BookBothBonuses", [] { return bBothBonuses; }, [](bool b) { bBothBonuses = b; }).Starts(1);
		P.Switch(TEXT("Mark what you have in this round"), "BookMarks", [] { return bMarks; }, [](bool b) { bMarks = b; });
		P.Switch(TEXT("Merges you've started come first"), "BookStarted", [] { return bStartedFirst; }, [](bool b) { bStartedFirst = b; });
		P.Switch(TEXT("Also show what isn't in the game yet"), "BookUnfinished", [] { return bUnfinished; }, [](bool b) { bUnfinished = b; });
		P.Action(TEXT("Example: put a merge on the car that is nearly there"), [Me, Open]
		{
			ARoundGame* R = RoundOf(Me->World()); const SMenuScreens* M = MenuOf(Me->World());
			if (!R || !M || !R->HasSetup() || R->IsOver() || M->IsOpen() || !R->Arms()) { Me->Say(TEXT("Start a round first")); return; }
			FLoadout& L = R->Arms()->Load;
			const FRecipe* Best = L.AllRecipes().FindByPredicate([](const FRecipe& X) { return X.bReady; });
			if (!Best) return;
			L.Give(Best->Weapon1, FLoadout::MostWeaponLevel(Best->Weapon1)); L.Give(Best->Weapon2, 3); L.Give(Best->Effect, 1);
			for (const FName W : { Best->Weapon1, Best->Weapon2 }) R->Arms()->Welcome(W);
			R->Arms()->Refresh();
			Open(WeaponMerges);
		});
	}, [](UWorld* W) { return MenuOf(W) != nullptr; });
}

// ---------------------------------------------------------------- -MenuTest=book

void AMenuTest::FillBook()
{
	const auto Tab = [this] { return Menu->UpgradeSigns ? Menu->UpgradeSigns->Tab : -1; };
	const auto Here = [this, Tab](int32 Part) { return TFunction<bool()>([this, Tab, Part] { return Menu->Current() == EMenu::Book && Tab() == Part && !Menu->UpgradeSigns->Picked[Part].IsNone(); }); };
	const auto Pick = [this](int32 Part, const TCHAR* What) { return TFunction<void()>([this, Part, What] { Menu->UpgradeSigns->Show(Part); Point(SpotOf(What)); }); };
	Stops = {
		{ TEXT("title"), 2.5f, [] {}, [this] { return Menu->Current() == EMenu::Title && Menu->Spots.MiddleOf("Book").X > 0; } },
		{ TEXT("opened"), 1.2f, [this] { Point("Book"); Press(EKeys::Enter); }, Here(WeaponMerges) },
		{ TEXT("down"), .5f, [this] { Press(EKeys::Down); Press(EKeys::Right); }, [this] { const TArray<FName> All = Menu->UpgradeSigns->Names(WeaponMerges); return Menu->UpgradeSigns->Picked[WeaponMerges] == All[3]; } },
		{ TEXT("weapon"), 1.f, Pick(WeaponList, TEXT("TornadoDrift")), Here(WeaponList) },
		{ TEXT("effect"), 1.f, Pick(EffectList, TEXT("LongerLasting")), Here(EffectList) },
		{ TEXT("tower"), 1.f, Pick(TowerList, TEXT("WaterCannon")), Here(TowerList) },
		{ TEXT("tower_last"), 1.f, Pick(TowerList, TEXT("Bank")), Here(TowerList) },
		{ TEXT("car"), 1.f, Pick(CarList, TEXT("Buggy")), Here(CarList) },
		// On the way down to the parts another car gets looked at. The parts stay the Buggy's.
		{ TEXT("part"), 1.f, [this, Pick] { Menu->UpgradeSigns->CarShown = "Buggy"; Pick(CarList, TEXT("Motorcycle"))(); Then([this] { Point(SpotOf("Tires")); }); }, [this, Here] { return Here(CarList)() && Menu->UpgradeSigns->Picked[CarList] == "Tires" && Menu->UpgradeSigns->CarShown == "Buggy"; } },
		{ TEXT("enemy"), 1.f, Pick(EnemyList, TEXT("TowerBreaker")), Here(EnemyList) },
		{ TEXT("enemy_boss"), 1.f, Pick(EnemyList, TEXT("SurfVan")), Here(EnemyList) },
		{ TEXT("round_trip"), .6f, [this] { Press(EKeys::E); Press(EKeys::Q); Press(EKeys::Gamepad_RightShoulder); }, Here(WeaponMerges), false },
		{ TEXT("all_of_it"), 1.f, [this] { bUnfinished = true; Menu->UpgradeSigns->Show(TowerMerges); }, Here(TowerMerges) },
		{ TEXT("all_merges"), 1.f, [] {}, [this] { Menu->UpgradeSigns->Show(WeaponMerges); return Menu->UpgradeSigns->Names(WeaponMerges).Num() == FGameData::Get().Table("super_weapons").Rows.Num(); }, false },
		{ TEXT("all_cars"), 1.f, Pick(CarList, TEXT("StretchLimo")), Here(CarList) },
		{ TEXT("back"), .6f, [this] { bUnfinished = false; Press(EKeys::Escape); }, [this] { return Menu->Current() == EMenu::Title && Menu->Spots.Is("Book"); } },
		// In a round the marks show what is there and what is missing, and what has been started comes first.
		{ TEXT("drive"), 2.f, [this] { Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("pause"), .8f, [this]
		{
			Round->StartWave(); Round->DropSurfers(30);
			FLoadout& L = Round->Arms()->Load;
			L.Give("SharkPack", 5); L.Give("TornadoDrift", 3); L.Give("MoreAtOnce", 2); L.Give("DiscoBall", 5); L.Give("LoudSpeakers", 5); L.Give("BiggerArea", 1); Round->Arms()->Refresh();
			Press(EKeys::Escape);
		}, [this] { return Menu->Current() == EMenu::Pause && Menu->Spots.MiddleOf("Book").X > 0; } },
		{ TEXT("round_merges"), 1.f, [this] { Point("Book"); Press(EKeys::Enter); }, [this, Here] { const TArray<FName> All = Menu->UpgradeSigns->Names(WeaponMerges); return Here(WeaponMerges)() && All[0] == "DanceFloor" && All[1] == "Sharknado" && Menu->UpgradeSigns->Picked[WeaponMerges] == All[0]; } },
		{ TEXT("round_started"), .6f, Pick(WeaponMerges, TEXT("Sharknado")), Here(WeaponMerges) },
		{ TEXT("round_weapon"), .6f, Pick(WeaponList, TEXT("SharkPack")), Here(WeaponList) },
		{ TEXT("round_tower"), .6f, Pick(TowerList, TEXT("Freezer")), Here(TowerList) },
		{ TEXT("round_back"), .6f, [this] { Press(EKeys::Escape); }, [this] { return Menu->Current() == EMenu::Pause; } },
		{ TEXT("driving"), .6f, [this] { Press(EKeys::Escape); }, [this] { return !Menu->IsOpen(); }, false },
		// Opened from F1 while driving, it goes back to driving.
		{ TEXT("from_f1"), .6f, [this] { Menu->OpenBook(EffectList); }, [this, Here] { return Here(EffectList)() && GetWorld()->IsPaused(); }, false },
		{ TEXT("from_f1_back"), .6f, [this] { Press(EKeys::Escape); }, [this] { return !Menu->IsOpen(); }, false } };
}

#endif
