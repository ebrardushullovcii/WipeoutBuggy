// Real waves with every kind of tower, and in between somebody who builds, buys, merges, sells and undoes at random, sets goals, and saves and continues.
// Included by Saves.cpp. One seed is one round, always the same one. HARNESS_BUILDING_SEEDS=40 plays that many more on every map that is here, and HARNESS_BUILDING_FROM=106 starts at that one.

	/** Everything a player has paid for, in an order that doesn't depend on the towers' numbers. */
	static std::string WhatStands(const ARoundGame& R)
	{
		const AEndless* Ledger = AEndless::Of(&R);
		std::vector<std::string> Lines;
		for (const ATowerActor* T : R.Towers)
		{
			char B[400];
			std::snprintf(B, sizeof B, "%s at %.0f, %.0f: tiers %d/%d, goals %d/%d, saved %.2f, free %d, health %.2f, out %d, paid %d, bank %.2f, earned %.1f, merged %d",
				ToUtf8(*T->Info->Name.ToString()).c_str(), T->Site->Where.X, T->Site->Where.Y, T->Tier[0], T->Tier[1], T->Goals[0], T->Goals[1], T->Bar, T->bFree, T->Health, T->IsBroken(),
				Ledger->PaidFor(*T), T->Character() ? T->Character()->Savings() : -1.f, T->Earned, MergedTowers::Whole(R, *T) != nullptr);
			Lines.push_back(B);
		}
		std::sort(Lines.begin(), Lines.end());
		std::string Out = "XP " + std::to_string(R.Xp);
		for (const std::string& L : Lines) Out += "\n" + L;
		return Out;
	}

	/** What each tower, each handbag and the map say in a saved round, a line for each field. */
	static std::vector<std::string> LinesInFile()
	{
		std::vector<std::string> Out;
		const TSharedPtr<FJsonObject> Round = FRoundSave::Get().Held;
		if (!Round) return Out;
		for (const auto& [List, Name] : { std::pair<const TCHAR*, const TCHAR*>{ TEXT("towers"), TEXT("kind") }, { TEXT("handbags"), TEXT("size") } })
		{
			const TArray<TSharedPtr<FJsonValue>>* All = nullptr;
			if (!Round->TryGetArrayField(List, All)) continue;
			for (int32 i = 0; i < All->Num(); ++i)
			{
				const TSharedPtr<FJsonObject>* One = nullptr;
				FString Who;
				if (!(*All)[i]->TryGetObject(One) || !(*One)->TryGetStringField(Name, Who)) continue;
				for (const auto& F : (*One)->Values)
				{
					if (FString(F.Key) == TEXT("arch")) continue; // a very high throw flies on a bit lower, and lands on the same spot
					const TSharedRef<FJsonObject> Alone = MakeShared<FJsonObject>();
					Alone->SetField(FString(F.Key), F.Value);
					std::string Text = ToJsonStr(Alone);
					Text.erase(std::remove_if(Text.begin(), Text.end(), [](char C) { return C == '\n' || C == '\r' || C == '\t'; }), Text.end());
					Out.push_back(ToUtf8(List) + " " + std::to_string(i) + " " + ToUtf8(*Who) + " " + Text);
				}
			}
		}
		if (const TSharedPtr<FJsonObject>* Tide = nullptr; Round->TryGetObjectField(TEXT("tide"), Tide))
			Out.push_back("tide " + ToJsonStr(Tide->ToSharedRef()));
		// What the map itself keeps, field by field
		if (const TSharedPtr<FJsonObject>* Keeps = nullptr; Round->TryGetObjectField(TEXT("mapKeeps"), Keeps))
			for (const auto& F : (*Keeps)->Values)
			{
				if (FString(F.Key) == TEXT("rigRaised")) continue; // how high Corn's harvester still hangs over a tower once its event is over
				const TSharedRef<FJsonObject> Alone = MakeShared<FJsonObject>();
				Alone->SetField(FString(F.Key), F.Value);
				std::string Text = ToJsonStr(Alone);
				Text.erase(std::remove_if(Text.begin(), Text.end(), [](char C) { return C == '\n' || C == '\r' || C == '\t'; }), Text.end());
				Out.push_back("map " + Text);
			}
		std::sort(Out.begin(), Out.end());
		return Out;
	}

	static void PlayRandomBuilding(const char* Map, int32 Seed)
	{
		if (std::string(Map) != "Coast" && !FStage::LoadMap(MapsFolder, FString(Map))) { Expect(false, "the map loads"); return; }
		const std::string Name = std::string(Map) + ", seed " + std::to_string(Seed) + ": ";
		const bool bEndless = Seed % 3 == 0;
		FRandomStream D(Seed * 7919);
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(TempDir("building" + std::to_string(Seed)), P, "NanaNitro", "Medium", Map);
		if (!R || !P) { Expect(false, Name + "a round"); return; }
		UWorld* W = R->GetWorld();
		const int32 StartXp = R->Xp;
		ARoundGame::bGoalsTakeXp = Seed % 4 >= 2;
		FMerged::bAnyRound = Seed % 2 != 0;
		R->bEndlessHealth = true;
		R->Kinds.Reset();
		for (const FDataRow& Row : FGameData::Get().Table("towers").Rows) if (const FTowerInfo* I = FGameData::Get().Tower(FName(*Row.Cells[0])); I && I->bReady) R->Kinds.Add(I->Name);
		// Two weapons that remember towers by their number
		for (const FName N : { FName("StormGrid"), FName("LightningLink"), FName("SharkPack") }) R->Weapons->Load.Give(N, 4);
		R->Weapons->Refresh();
		if (bEndless) { R->SkipTo(30); R->WaveNow = 30; R->bEndless = true; R->AddExtraWave(); }
		else R->WaveNow = 11 + Seed % 12;

		FBuildUndo Undo;
		std::vector<std::string> Before; // what stood before each step that can be undone
		int32 Undone = 0, Sold = 0, Continued = 0;
		const auto Any = [&]() -> ATowerActor* { return R->Towers.Num() ? R->Towers[D.RandRange(0, R->Towers.Num() - 1)].Get() : nullptr; };
		const auto Kind = [&] { return R->Kinds[D.RandRange(0, R->Kinds.Num() - 1)]; };
		const auto Drive = [&](int32 Steps) { for (int32 i = 0; i < Steps; ++i) W->Step(1.f / 30.f); if (R->IsPicking()) R->Chests->Close(); };
		const auto Forget = [&] { Undo.Clear(); Before.clear(); };
		const auto Step = [&]
		{
			const float What = D.FRand();
			ATowerActor* T = Any();
			if (T && MergedTowers::IsMerged(*T)) T = static_cast<const FMergedAct*>(T->Character())->Part(0);
			const bool bMerged = T && MergedTowers::Whole(*R, *T);
			if (!T || What < .3f)
			{
				const std::string Was = WhatStands(*R);
				ATowerActor* New = nullptr;
				if (What < .14f)
				{
					// Anywhere, half of the time right beside another tower, so some can merge
					const FName Type = Kind();
					for (int32 Try = 0; Try < 60 && !New; ++Try)
					{
						const bool bBeside = T && Try < 30;
						const float Far = bBeside ? 2200.f : 12000.f;
						const FVector2f Middle = bBeside ? FVector2f(T->Site->Where.X, T->Site->Where.Y) : R->Map().Tank;
						if (const FBuildSpot Spot = FBuildRules::Check(*R, Middle + FVector2f(D.FRandRange(-Far, Far), D.FRandRange(-Far, Far)), Type); Spot.bOk) New = R->BuildAt(Spot, Type);
					}
				}
				else if (const int32 Site = D.RandRange(0, R->Map().OwnSites - 1); !R->TowerAt(Site)) New = R->Build(Site, Kind());
				if (New) { Undo.Placed(*R, *New); Before.push_back(Was); }
			}
			else if (What < .62f && !bMerged)
			{
				const int32 Path = D.RandRange(0, 1);
				if (D.FRand() < .25f) { T->bFree = true; Forget(); }
				const std::string Was = WhatStands(*R);
				auto Prior = Undo.Before(*R, FBuildUndo::EAction::Upgrade, *T);
				if (T->CanUpgrade(Path) && (T->bFree ? R->FreeUpgrade(*T, Path) : R->PayUpgrade(*T, Path))) { Undo.Done(Prior); Before.push_back(Was); }
			}
			else if (What < .7f && !bMerged)
			{
				ATowerActor* Mate = nullptr;
				for (ATowerActor* Other : R->Towers) if (!Mate && MergedTowers::GrowingPair(*R, *T, *Other, true)) Mate = Other;
				if (!Mate) return;
				Forget();
				for (ATowerActor* Half : { T, Mate }) { while (Half->Tier[1] < 2 && Half->CanUpgrade(1)) Half->Upgrade(1); while (Half->Tier[0] < 6 && Half->CanUpgrade(0)) Half->Upgrade(0); }
				const std::string Was = WhatStands(*R);
				auto Prior = Undo.Before(*R, FBuildUndo::EAction::Merge, *T, MergedTowers::Partner(*R, *T));
				if (MergedTowers::Buy(*R, *T)) { Undo.Done(Prior); Before.push_back(Was); }
			}
			else if (What < .83f && !bEndless)
			{
				const std::string Was = WhatStands(*R);
				const FTowerSale Sale = FTowerSale::Quote(*R, *T);
				auto Prior = Undo.Before(*R, FBuildUndo::EAction::Sell, *T);
				if (Sale.First && AEndless::Of(R)->SellInBuild(*T, Sale.Refund)) { Undo.Done(Prior); Before.push_back(Was); ++Sold; }
			}
			else if (Undo.Available())
			{
				const std::string Was = Before.back();
				Before.pop_back();
				ATowerActor* Back = nullptr;
				Expect(Undo.Restore(*R, Back), Name + "undo works");
				const std::string Is = WhatStands(*R);
				Expect(Is == Was, Name + "undo brings back exactly what stood there. Before:\n" + Was + "\nAfter:\n" + Is);
				++Undone;
			}
			for (int32 i = 0; i < R->Towers.Num(); ++i) Expect(R->Towers[i]->Index == i, Name + "every tower knows its number");
		};

		for (int32 Visit = 0; Visit < 14 && Failures.empty() && !R->IsOver(); ++Visit)
		{
			if (R->CanStartWave()) R->StartWave();
			Drive(D.RandRange(60, 260));
			if (R->IsOver()) break;
			R->SetBuilding(true);
			Forget();
			R->Xp = 30000;
			for (int32 i = 0; i < 16 && Failures.empty(); ++i) Step();
			if (ATowerActor* T = Any(); T && D.FRand() < .5f) T->HurtTower(T->MaxHealth * D.FRandRange(.3f, 2.f));
			for (int32 i = 0; i < 6; ++i) if (ATowerActor* T = Any()) R->ToggleGoal(*T, D.RandRange(0, 1), D.RandRange(1, 6));
			const int32 Wallet = R->Xp;
			R->SetBuilding(false);
			Drive(90);
			Expect(ARoundGame::bGoalsTakeXp || R->Xp >= Wallet, Name + "goals leave the player's XP alone while their switch is off");
			if (Visit % 4 != 3 || R->IsOver()) continue;
			R->SkipQueue();
			RoundClock::SendHome(*R->Surfers);
			for (int32 i = 0; i < 90 && R->GetPhase() == ERoundPhase::Fighting; ++i) W->Step(1.f / 30.f);
			if (R->IsPicking()) R->Chests->Close();
			if (!FRoundSave::CanKeep(*R)) continue;
			// Big Phony turns to whoever he throws at, so the way he looks may differ. What he is and has is compared like everything else.
			// A standing tower never comes back with less than 1 health.
			for (ATowerActor* T : R->Towers) if (!T->IsBroken()) T->Health = FMath::Max(T->Health, 1.f);
			KeepNow(*R, *P);
			const std::vector<std::string> Was = LinesInFile();
			const FString Off = FRoundSave::Get().Compare(*R, *P);
			std::string Which;
			if (!Off.IsEmpty())
			{
				const std::vector<std::string> Is = LinesInFile();
				std::vector<std::string> Gone, New;
				std::set_difference(Was.begin(), Was.end(), Is.begin(), Is.end(), std::back_inserter(Gone));
				std::set_difference(Is.begin(), Is.end(), Was.begin(), Was.end(), std::back_inserter(New));
				for (const std::string& L : Gone) Which += "\n  was " + L;
				for (const std::string& L : New) Which += "\n  is  " + L;
			}
			FString Rest = Off;
			for (const TCHAR* Looks : { TEXT("the tower Decoy"), TEXT("handbags"), TEXT("mapKeeps"), TEXT(", ") }) Rest = Rest.Replace(Looks, TEXT(""));
			const bool bOnlyLooks = Which.empty() && Rest.IsEmpty();
			Expect(Off.IsEmpty() || bOnlyLooks, Name + "continuing changes " + ToUtf8(*Off) + Which);
			R->bEndlessHealth = true;
			++Continued;
		}
		Expect(Continued > 0 && Undone > 0 && (bEndless || Sold > 0), Name + "it undid, sold and continued");

		// Nothing of all that goes into the next round.
		if (ATowerActor* T = Any()) T->bFree = true;
		R->Chests->Always = EFullPrize::Points;
		FFindsKept Wheel;
		Wheel.Wheel = 2; Wheel.CurseEnds = R->WaveNow + 5; Wheel.bDuck = true;
		for (const FWheelField& F : AFinds::Fields()) if (F.bCurse) Wheel.Curse = F.Name;
		if (AFinds* Finds = AFinds::Of(R)) Finds->PutBack(Wheel);
		R->Restart();
		W->Step(1.f / 30.f);
		const AFinds* Finds = AFinds::Of(R);
		const FFindsKept Now = Finds ? Finds->Kept() : FFindsKept();
		Expect(!R->bEndless && R->Wave() == 0 && R->Towers.IsEmpty() && R->Xp == StartXp, Name + "a new round starts at the beginning");
		Expect(Now.Curse.IsNone() && Now.Blessing.IsNone() && !Now.bDuck && Now.Due.IsEmpty() && (!Finds || !Finds->CurseLeft()), Name + "no curse, blessing or gift stays");
		Expect(R->Chests->Always == EFullPrize::None && !R->Chests->Points && R->Tornadoes.IsEmpty() && R->Waters.IsEmpty(), Name + "no chest answer, storm or wave stays");
	}
