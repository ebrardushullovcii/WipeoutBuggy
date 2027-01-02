// -MenuTest=f1: the F1 menu in groups. Clicks through every group and page with the mouse, types into the search with real keys, and takes pictures of the old list and the new menu.
#include "MenuTest.h"
#include "LootField.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Framework/Application/SlateApplication.h"
#include "MenuScreens.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TunePanel.h"
#include "TuneView.h"

void AMenuTest::FillTune()
{
	UTunePanel* F1 = GetGameInstance()->GetSubsystem<UTunePanel>();
	const auto PageOf = [F1](const TCHAR* Its) { return F1->Pages.IndexOfByPredicate([Its](const FTunePage& P) { return P.Name == Its; }); };
	const auto Show = [F1, PageOf](const TCHAR* Its, bool bInGroups) { return TFunction<void()>([F1, PageOf, Its, bInGroups] { UTunePanel::bGroups = bInGroups; if (!F1->IsOpen()) F1->Open(true); F1->StopSearch(); F1->Page = PageOf(Its); F1->Picked = 0; F1->Panel->Home(); }); };
	const auto Count = [F1](ETunePart Part) { int32 N = 0; for (const FTuneSpot& S : F1->Panel->Spots) N += S.Part == Part ? 1 : 0; return N; };
	// How far down the names reach, from the top of the panel. A third of it is 340.
	const auto Names = [F1] { float Low = 0.f; for (const FTuneSpot& S : F1->Panel->Spots) if (S.Part == ETunePart::Tab || S.Part == ETunePart::Group || S.Part == ETunePart::Search) Low = FMath::Max(Low, S.At.Y + S.Size.Y - 30.f); return Low; };
	const auto Click = [F1](ETunePart Part, int32 Index) { FVector2D At; if (!F1->Panel->Middle(Part, Index, At)) return false; const bool bMine = F1->MouseDown(At, EKeys::LeftMouseButton); F1->MouseUp(EKeys::LeftMouseButton); return bMine; };
	const auto Tap = [](const FKey& K, uint32 Letter = 0, bool bControl = false)
	{
		const FModifierKeysState Held(false, false, bControl, false, false, false, false, false, false);
		const FKeyEvent E(K, Held, 0, false, Letter, 0);
		const bool bTaken = FSlateApplication::Get().ProcessKeyDownEvent(E);
		FSlateApplication::Get().ProcessKeyUpEvent(E);
		return bTaken;
	};
	// Exercise the Slate input processor, including repeats and the release of the button that closed F1.
	if (FParse::Param(FCommandLine::Get(), TEXT("TunePad")))
	{
		const auto Key = [](FKey Button, EInputEvent Event)
		{
			const FModifierKeysState Mods(false, false, false, false, false, false, false, false, false);
			const FKeyEvent E(Button, Mods, 0, Event == IE_Repeat, 0, 0);
			if (Event == IE_Released) return FSlateApplication::Get().ProcessKeyUpEvent(E);
			return FSlateApplication::Get().ProcessKeyDownEvent(E);
		};
		const auto Find = [F1](FName Id) { return F1->Pages[F1->Page].Lines.IndexOfByPredicate([Id](const FTuneLine& L) { return L.Key == Id; }); };
		const auto On = [F1, Find](FName Id) { F1->Picked = Find(Id); };
		const auto Results = MakeShared<TArray<bool>>();
		const auto All = [Results] { return !Results->IsEmpty() && !Results->Contains(false); };
		Stops = {
			{ TEXT("keys_off"), .4f, [F1, Results]
			{
				const TGuardValue<bool> Off(UTunePanel::KeysOn(), false);
				Results->Add(F1->Key(EKeys::F1) && !F1->IsOpen() && !F1->Key(EKeys::Gamepad_RightShoulder));
			}, All, false },
			{ TEXT("camera"), .9f, [F1, Tap, Show] { Show(TEXT("Driving"), true)(); Tap(EKeys::Gamepad_RightShoulder); },
				[this, F1] { return F1->Pages[F1->Page].Name == TEXT("Camera") && Menu->Current()==EMenu::Title; } },
			{ TEXT("change"), .7f, [F1, Results, On, Key]
			{
				On("CamHeight");
				if (F1->Picked==INDEX_NONE) { Results->Add(false); return; }
				FTuneLine& L = F1->Pages[F1->Page].Lines[F1->Picked];
				L.Set(3.);
				const double From = L.Get();
				Results->Add(Key(EKeys::Gamepad_DPad_Right, IE_Pressed));
				const double Single = L.Get()-From;
				F1->Panel->PadSince -= 2.;
				const double Before = L.Get();
				Results->Add(Key(EKeys::Gamepad_DPad_Right, IE_Repeat));
				Results->Add(Single > 0. && L.Get()-Before > Single*2.);
				Results->Add(Key(EKeys::Gamepad_DPad_Right, IE_Released));
			}, All },
			{ TEXT("toggle"), .5f, [F1, Results, On, Tap]
			{
				On("ShowParkedJets");
				if (F1->Picked==INDEX_NONE) { Results->Add(false); return; }
				FTuneLine& L = F1->Pages[F1->Page].Lines[F1->Picked];
				const double Was = L.Get();
				Tap(EKeys::Gamepad_FaceButton_Bottom);
				Results->Add(Was != L.Get());
				Tap(EKeys::Gamepad_DPad_Down); Tap(EKeys::Gamepad_DPad_Up);
			}, [this, All, F1, Find] { return All() && F1->Picked == Find("ShowParkedJets") && Menu->Current() == EMenu::Title && !Menu->bGoing; } },
			{ TEXT("search"), .6f, [F1, Tap] { F1->StartSearch(TEXT("height")); Tap(EKeys::Gamepad_DPad_Down); },
				[F1] { return F1->IsSearching() && F1->PickedFound == 1; } },
			{ TEXT("closed"), .5f, [Results, Key]
			{
				Results->Add(Key(EKeys::Gamepad_FaceButton_Right, IE_Pressed));
				Results->Add(Key(EKeys::Gamepad_FaceButton_Right, IE_Repeat));
				Results->Add(Key(EKeys::Gamepad_FaceButton_Right, IE_Released));
			}, [this, F1, All] { return All() && !F1->IsOpen() && !Menu->bAsking; } },
			{ TEXT("chest"), 2.5f, [this] { Menu->StartRound(); Then([this] { Round->StartWave(); Round->Loot()->Open(); }); }, [this] { return Round->IsPicking(); } },
			{ TEXT("over_chest"), 1.f, [Show, Tap] { Show(TEXT("Camera"), true)(); Tap(EKeys::Gamepad_LeftShoulder); Tap(EKeys::Gamepad_FaceButton_Bottom); },
				[this, F1] { return F1->IsOpen() && Round->IsPicking(); } },
			{ TEXT("still_picking"), 1.5f, [Tap] { Tap(EKeys::Gamepad_FaceButton_Right); },
				[this, F1] { return !F1->IsOpen() && Round->IsPicking() && !Menu->IsOpen(); } }
		};
		return;
	}
	const auto Write = [Tap](const TCHAR* Text) { for (const TCHAR* C = Text; *C; ++C) { const TCHAR Up = FChar::ToUpper(*C); Tap(Up == TEXT(' ') ? EKeys::SpaceBar : FKey(*FString::Chr(Up)), (uint32)Up); } };
	const auto Say = [Names, Count](const TCHAR* What) { UE_LOG(LogTemp, Display, TEXT("MENU: F1, %s: the names take %.0f of 1020, %d lines fit below, %d pages stand there"), What, Names(), Count(ETunePart::Row), Count(ETunePart::Tab)); };
	/** What the walk through all pages found wrong, and which it reached. */
	struct FWalk { TSet<int32> Seen; TArray<FString> Bad; float Lowest = 0.f; };
	const TSharedRef<FWalk> Walk = MakeShared<FWalk>();
	const TSharedRef<TArray<ETuneGroup>> Were = MakeShared<TArray<ETuneGroup>>();
	// Clicks every page of the open group, and scrolls when its tab is out of sight.
	const auto WalkGroup = [this, F1, Click, Names, Walk](ETuneGroup Group)
	{
		for (const int32 i : F1->Walk())
		{
			if (F1->Pages[i].Group != Group) continue;
			for (int32 Try = 0; Try < 8; ++Try) Then([F1, Click, i, Try]
			{
				if (F1->Page == i) return;
				if (!Click(ETunePart::Tab, i)) { if (Try == 0) F1->Panel->ScrollTabs(-100); else F1->Panel->ScrollTabs(5); }
			});
			Then([F1, Walk, Names, i] { if (F1->Page == i) Walk->Seen.Add(i); else Walk->Bad.Add(F1->Pages[i].Name); Walk->Lowest = FMath::Max(Walk->Lowest, Names()); });
		}
	};
	const auto WalkedAll = [F1, Walk](const TCHAR* What)
	{
		const TArray<int32> All = F1->ShownPages();
		int32 Lines = 0;
		for (const int32 i : Walk->Seen) Lines += F1->Pages[i].Lines.Num();
		UE_LOG(LogTemp, Display, TEXT("MENU: F1, %s: the mouse reached %d of %d pages with %d lines, the names never took more than %.0f of 1020%s%s"), What, Walk->Seen.Num(), All.Num(), Lines, Walk->Lowest, Walk->Bad.Num() ? TEXT(", not reached: ") : TEXT(""), *FString::Join(Walk->Bad, TEXT(", ")));
		return Walk->Bad.IsEmpty() && Walk->Seen.Num() == All.Num() && Walk->Lowest <= 340.f;
	};
	Stops = {
		{ TEXT("start"), 1.5f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("old_list"), 1.f, Show(TEXT("Driving"), false), [Say, Count, Names] { Say(TEXT("old list, Driving")); return Count(ETunePart::Row) > 5 && Names() <= 560.f && !Count(ETunePart::Group) && !Count(ETunePart::Search); } },
		// The names scroll with the wheel, and the page that opens is always among those in view.
		{ TEXT("old_list_end"), .6f, [F1] { const TArray<int32> All = F1->ShownPages(); F1->Page = All.Last(); }, [F1, Say, Count]
		{
			Say(TEXT("old list, last page"));
			FVector2D At;
			return F1->Panel->Middle(ETunePart::Tab, F1->Page, At) && Count(ETunePart::Row) > 0;
		} },
		{ TEXT("groups"), 1.f, Show(TEXT("Driving"), true), [Say, Count, Names] { Say(TEXT("groups, Driving")); return Count(ETunePart::Row) > 12 && Count(ETunePart::Group) >= 8 && Names() <= 340.f; } },
		{ TEXT("weapons"), .6f, [F1, Click] { Click(ETunePart::Group, (int32)ETuneGroup::Weapons); }, [F1, Say] { Say(TEXT("Weapons")); return F1->Pages[F1->Page].Group == ETuneGroup::Weapons; } },
		{ TEXT("maps"), .6f, [F1, Click] { Click(ETunePart::Group, (int32)ETuneGroup::Maps); }, [F1, Say] { Say(TEXT("Maps & races")); return F1->Pages[F1->Page].Group == ETuneGroup::Maps; } },
		{ TEXT("picture"), .6f, [F1, Click] { Click(ETunePart::Group, (int32)ETuneGroup::Picture); }, [F1, Say] { Say(TEXT("Picture, sound & speed")); return F1->Pages[F1->Page].Group == ETuneGroup::Picture; } },
		{ TEXT("every_page"), .3f, [this, F1, Click, WalkGroup, Walk]
		{
			*Walk = FWalk();
			for (uint8 G = 0; G <= (uint8)ETuneGroup::More; ++G)
			{
				if (!F1->ShownPages().ContainsByPredicate([F1, G](int32 i) { return F1->Pages[i].Group == (ETuneGroup)G; })) continue;
				Then([F1, Click, Walk, G] { if (!Click(ETunePart::Group, G)) Walk->Bad.Add(FTuneGroups::NameOf((ETuneGroup)G)); });
				WalkGroup((ETuneGroup)G);
			}
		}, [WalkedAll] { return WalkedAll(TEXT("groups")); }, false },
		// Every line of every page once, a screen at a time: no name and no value is wider than the room it has.
		{ TEXT("every_line"), .3f, [this, F1]
		{
			for (const int32 i : F1->ShownPages()) for (int32 Line = 0; Line < F1->Pages[i].Lines.Num(); Line += 12)
				Then([F1, i, Line] { if (F1->Page != i) { F1->Page = i; F1->Picked = 0; F1->Panel->Home(); } F1->Panel->ScrollBy(Line ? 12.f : 0.f); });
		}, [] { for (const FString& S : STuneView::TooLong) UE_LOG(LogTemp, Display, TEXT("MENU: F1, wider than its room: %s"), *S); return STuneView::TooLong.IsEmpty(); }, false },
		// The mouse on the lines themselves, on a page of numbers and one of switches.
		{ TEXT("lines"), .6f, Show(TEXT("Camera"), true), [F1] { FString Said; const bool bGood = F1->CheckMouse(Said); UE_LOG(LogTemp, Display, TEXT("MENU: F1, %s"), *Said); return bGood; }, false },
		// What if one group had every page? Its names still leave two thirds to the lines, and every page can be reached.
		{ TEXT("crowded"), .3f, [F1, Were, Walk, WalkGroup] { *Walk = FWalk(); for (FTunePage& P : F1->Pages) { Were->Add(P.Group); P.Group = ETuneGroup::Maps; } WalkGroup(ETuneGroup::Maps); }, [WalkedAll] { return WalkedAll(TEXT("all in one group")); } },
		{ TEXT("search_empty"), .8f, [this, F1, Were, Tap] { for (int32 i = 0; i < Were->Num(); ++i) F1->Pages[i].Group = (*Were)[i]; Then([Tap] { Tap(EKeys::F, 'F', true); }); }, [F1, Count] { return F1->IsSearching() && F1->Found.Num() && Count(ETunePart::Found) > 0; } },
		{ TEXT("search_height"), .8f, [Write] { Write(TEXT("height")); }, [F1, Count] { return F1->Typed == TEXT("height") && F1->Found.Num() > 1 && Count(ETunePart::Found) > 1 && !Count(ETunePart::Tab); } },
		// B builds, H honks, Enter starts the wave and Esc pauses, but not from in here.
		{ TEXT("search_quiet"), .8f, [F1, Write, Tap] { F1->StartSearch(FString()); Write(TEXT("b hq")); Tap(EKeys::Enter, 13); }, [this, F1] { return F1->Typed == TEXT("b hq") && F1->IsSearching() && !Round->IsBuilding() && Round->GetPhase() == ERoundPhase::Ready && !Player->IsInputKeyDown(EKeys::B); }, false },
		{ TEXT("search_elsewhere"), .8f, [F1, Write] { F1->StartSearch(FString()); Write(TEXT("belts")); }, [F1] { return F1->Elsewhere.Num() > 0; } },
		{ TEXT("search_esc"), .6f, [Tap] { Tap(EKeys::Escape, 27); }, [this, F1] { return !F1->IsSearching() && F1->IsOpen() && !Menu->IsOpen(); }, false },
		{ TEXT("search_enter"), .8f, [F1, Write, Tap] { F1->StartSearch(FString()); Write(TEXT("camera height")); Tap(EKeys::Enter, 13); }, [F1] { return !F1->IsSearching() && F1->Pages[F1->Page].Name == TEXT("Camera") && F1->Pages[F1->Page].Lines[F1->Picked].Name == TEXT("Height"); } },
		{ TEXT("search_click"), .8f, [this, F1, Click] { Click(ETunePart::Search, 0); Then([Click] { Click(ETunePart::Found, 0); }); }, [F1] { return !F1->IsSearching() && F1->Pages[F1->Page].Name == TEXT("Camera"); }, false },
		// The menu's own keys as before: Tab goes on, F1 closes.
		{ TEXT("tab"), .5f, [F1, Tap, Show] { Show(TEXT("Driving"), true)(); Tap(EKeys::Tab, 9); }, [F1] { return F1->Pages[F1->Page].Name == TEXT("Camera"); }, false },
		{ TEXT("closed"), .5f, [Tap] { Tap(EKeys::F1); }, [F1] { return !F1->IsOpen(); }, false },
		// With the menu closed, B builds again. That shows that the quiet above came from the search.
		{ TEXT("game_keys"), 1.f, [this] { Press(EKeys::B); }, [this] { return Round->IsBuilding(); }, false } };
}
