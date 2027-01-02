// Plays the rounds of one job: opens the map once, then one child process per seed plays from there. Every child writes one file with everything about its round.
// This file is compiled without access control, because a harness has to reach what the game keeps to itself: the robot player's taste, the clock of a wave, a tower's numbers.
#include "FrameClock.h"
#include "Stage.h"
#include "Arsenal.h"
#include "BossWatch.h"
#include "BuildRules.h"
#include "BuggyPawn.h"
#include "ClamAct.h"
#include "Crowd.h"
#include "Challenges.h"
#include "TankHats.h"
#include "Dom/JsonObject.h"
#include "Endless.h"
#include "FirstHour.h"
#include "Tutorial.h"
#include "EngineUtils.h"
#include "GameData.h"
#include "Items.h"
#include "LootField.h"
#include "MapActors.h"
#include "MergedArt.h"
#include "MergedTowers.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Moments.h"
#include "PhonePace.h"
#include "PlayLog.h"
#include "Birds.h"
#include "Leaves.h"
#include "PuffField.h"
#include "Sea.h"
#include "SpecialWatch.h"
#include "SurpriseWatch.h"
#include "Checksum.h"
#include "Profile.h"
#include "RaceDirector.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundSave.h"
#include "RoundTest.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "Policies/CondensedJsonPrintPolicy.h"
#include "Surprises.h"
#include "TowerAct.h"
#include "TowerActor.h"
#include "TunePanel.h"
#include <array>
#include <chrono>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include "TowerSquares.h"
#include "StepCost.h"
#include "KickerAct.h"
#include "ThumbDriver.h"
#include "TowTower.h"
#include "TrickPlayer.h"
#include <map>
#include <sys/wait.h>
#include <unistd.h>

typedef TSharedPtr<FJsonObject> FJson;
typedef TArray<TSharedPtr<FJsonValue>> FList;

namespace
{
	double Num(const FJson& O, const TCHAR* Field, double Without) { double V = Without; if (O) O->TryGetNumberField(Field, V); return V; }
	FString Text(const FJson& O, const TCHAR* Field) { FString V; if (O) O->TryGetStringField(Field, V); return V; }
	bool Yes(const FJson& O, const TCHAR* Field) { bool V = false; return O && O->TryGetBoolField(Field, V) && V; }
	FJson Part(const FJson& O, const TCHAR* Field) { const FJson* V = nullptr; return O && O->TryGetObjectField(Field, V) && V ? *V : nullptr; }
	FList Parts(const FJson& O, const TCHAR* Field) { const FList* V = nullptr; return O && O->TryGetArrayField(Field, V) && V ? *V : FList(); }
	double R1(double V) { return std::round(V * 10) / 10; }
	FString Written(const TSharedRef<FJsonObject>& O) { FString S; FJsonSerializer::Serialize(O, TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&S)); return S; }
	FJson Parsed(const FString& S) { FJson O; return FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S), O) ? O : nullptr; }
	double RealClock() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }

	/** Changed tables, by file name. They lie in front of the ones in data/. */
	void PutFiles(const std::string& Data, const FJson& Files) { if (Files) for (const auto& F : Files->Values) FHarnessFiles::Put(Data + "/" + ToUtf8(*FString(F.Key)), ToUtf8(*F.Value->AsString())); }

	/** One round, with everything the scenario wants to happen in it. */
	struct FRound
	{
		static inline FRound* Now = nullptr;
		static inline uint64 Gen = 0;
		/** Leaves out what only looks good and takes bigger steps. */ static inline bool bFast = false;
		FJson Job; std::string Data; int32 Seed = 1;
		ARoundGame* Game = nullptr; ABuggyPawn* Car = nullptr; ARoundTest* Player = nullptr;
		struct FDo { FJson What; bool bDone = false; }; std::vector<FDo> Plan;
		FList Notes, Frames, Moments, Checksums; double NextFrame = 0, Every = 0, NextFall = 0, NextSeen = 0; int32 Cleared = 0, ChecksumEvery = 0, StepNo = 0; bool bChecksumDetail = false;
		/** Who came close to the tank, by where they landed and by kind, for each wave. */
		std::map<int32, std::map<std::string, int32>> Reached; TSet<int32> Near; struct FWalker { int32 Road; float Left; int32 Seen; }; std::map<int32, FWalker> Walkers; std::map<int32, float> Longest; std::map<int32, std::array<int32, 10>> Fell; int32 Look = 0; float LeastCar = 1e9f, Careless = 0; int32 SiteWas = INDEX_NONE;
		/** What a player who plans wants by the end: this many towers finished and the others half, and this many weapons with their mini evolution. 0 weapons: no plan at all, the robot decides. */
		int32 GoalPaths = 0;
		bool bBuyBetween = false;
		int32 PlanFull = 0, PlanWeapons = 0, PlanSite = INDEX_NONE, PlanTowers = 0; float PlanPerWave = 0, NextBuy = 0; FName PlanType; std::map<int32, std::array<int32, 6>> Stood;
		/** How that player goes about it. The words are in docs/harness.md, "Who plays". */
		FString Place = TEXT("robot"), Next = TEXT("even"), Order = TEXT("half"), Cards = TEXT("plan"), HoldAt, HoldNear; /** Where each kind goes: start, middle, end, or behind the ones that have another place. */ TMap<FName, FString> Spots; /** At most so many of a kind. */ TMap<FName, int32> AtMost; /** Before this wave: only three towers, and all XP into finishing one of them. */ int32 Lean = 0; /** The second tower of the round, for example the one that invests. */ FName Second; TArray<FName> Wants; /** Kinds that don't fit anywhere right now. */ TSet<FName> NoRoom; /** Where they walked, in squares of 6 m, for whoever plans with it. */ TMap<FIntPoint, float> SeenAt; int32 SeenSum = 0;
		/** Who beat how many, by wave and road. Towers by their number from 0, -1 for the car's weapons, -2 for ramming, -3 for things thrown. */
		std::map<std::pair<int32, int32>, std::map<int32, int32>> Beat; TMap<FName, int32> CarBeat;
		/** Rolls for new cards and throws one out, as a player can. Off unless the job says so, so older counts can be repeated. */
		bool bRerolls = false; bool bNoLoot = false, bBare = false; bool UseItem[AItemThrower::Slots] = { false, false }; float ItemHold = 0.f;
		FThumbDriver Thumb;
		bool bFlipJumps = false;
		int32 WaterFalls = 0, OutOfMapCount = 0, StuckRecoveries = 0, SeenTroubles = 0;
		int32 TowerHits = 0, NonRampTowerHits = 0, RampTowerContacts = 0;
		TMap<const AActor*, double> LastTowerHit;
		int32 PrevRampSide = 0, RampJumpsAtStart = 0, RampAttempts = 0, RampMisses = 0;
		bool bInAirJump = false, bFlippedThisJump = false;
		float MaxAirThisJump = 0.f;
		int32 AirJumps = 0, BigAirJumps = 0, FlipsAttempted = 0;

		/** Uses the car's trick, as a player does and the game's robot doesn't. Off unless the job says so, so older counts can be repeated. */
		FTrickPlayer Tricks;

		TSet<FString> AssetWarnings;
		void Note(const FString& S) { Notes.Add(MakeShared<FJsonValueString>(FString::Printf(TEXT("wave %d, %.0f s: %s"), Game->Wave(), Game->News.RoundSeconds, *S))); }
		void AssetMiss(const FString& Key, const FString& Msg)
		{
			if (AssetWarnings.Contains(Key)) return;
			AssetWarnings.Add(Key);
			const FString Full = FString(TEXT("missing-asset: ")) + Msg;
			if (Game) Note(Full);
			else Notes.Add(MakeShared<FJsonValueString>(Full));
			std::fprintf(stderr, "HARNESS ERROR: %s\n", ToUtf8(*Full).c_str());
		}
		void CheckAssets()
		{
			if (!Game) return;
			if (Game->Surfers && Game->Surfers->Kinds.Num() <= 1) AssetMiss(TEXT("crowd.json"), TEXT("crowd.json not loaded (Kinds empty; boss moves, enemy widths/windups, and special enemies disabled)"));
			if (Game->Weapons && Game->Weapons->Props.Pieces.IsEmpty()) AssetMiss(TEXT("props.json"), TEXT("props.json not loaded (weapon clips/spots missing)"));
			if (Game->Items() && Game->Items()->Art.Pieces.IsEmpty()) AssetMiss(TEXT("items.json"), TEXT("items.json not loaded (springboard clips/spots missing)"));
			if (ASurprises* Surp = ASurprises::Of(Game); Surp && Surp->Small.bWildAsked && !Surp->Small.bWild) AssetMiss(TEXT("wildlife.json"), TEXT("wildlife.json not loaded (original small surprises skipped)"));
			for (const ATowerActor* TowerPtr : Game->Towers)
			{
				if (!TowerPtr || !TowerPtr->Info) continue;
				const FName TowerName = TowerPtr->Info->Name;
				if (TowerPtr->bIsMerged)
				{
					if (!FMergedArt::Has(TowerName)) AssetMiss(FString(TEXT("merged:")) + TowerName.ToString(), FString::Printf(TEXT("merged.json missing model '%s'"), *TowerName.ToString()));
				}
				else if (TowerPtr->Pieces.Num() > 0)
				{
					bool bAnyMesh = false;
					for (const ATowerActor::FPiece& PieceItem : TowerPtr->Pieces) if (PieceItem.Mesh != nullptr) { bAnyMesh = true; break; }
					if (!bAnyMesh) AssetMiss(FString(TEXT("tower-mesh:")) + TowerName.ToString(), FString::Printf(TEXT("tower '%s' has 0 loaded meshes (solids and Copy() disabled)"), *TowerName.ToString()));
				}
			}
		}
		double WaveSeconds() const { return Game->Crowd()->Clock() - Game->WaveClock; }

		// ---- things a scenario can do, before the round and at any moment in it
		ATowerActor* Tower(const FJson& A, const TCHAR* Field) const
		{
			const int32 i = int32(Num(A, Field, 0)) - 1; TArray<ATowerActor*> Own; for (ATowerActor* T : Game->Towers) if (T && !MergedTowers::IsMerged(*T)) Own.Add(T);
			return Own.IsValidIndex(i) ? Own[i] : nullptr;
		}
		void Raise(ATowerActor& T, int32 A, int32 B)
		{
			const int32 Want[2] = { A, B }, First = A <= B ? 0 : 1; TGuardValue<bool> Both(AEndless::bBothPaths, true); // the shorter path first, or the longer one would close it
			for (const int32 P : { First, 1 - First }) while (T.Tier[P] < Want[P] && T.CanUpgrade(P)) T.Upgrade(P);
			if (T.Tier[0] < A || T.Tier[1] < B) Note(FString::Printf(TEXT("%s only goes to %d/%d"), *T.Info->Name.ToString(), T.Tier[0], T.Tier[1]));
		}
		bool AddTower(const FJson& A)
		{
			const FName Kind(*Text(A, TEXT("kind"))); const FTowerInfo* I = FGameData::Get().Tower(Kind); if (!I) { Note(TEXT("there is no tower called ") + Kind.ToString()); return false; }
			const int32 Had = Game->Xp; Game->Xp = 1000000; ATowerActor* T = nullptr; FString Why = TEXT("no square is left where it fits");
			if (A->HasField(TEXT("square")))
			{
				const int32 Id = int32(Num(A, TEXT("square"), 0)), At = Game->Roads.Sites.IndexOfByPredicate([Id](const FTowerSite& S) { return S.Id == Id && !S.bAdded; });
				T = At == INDEX_NONE ? nullptr : Game->Build(At, Kind); Why = At == INDEX_NONE ? TEXT("the map has no such square") : TEXT("it doesn't fit on that square, or something stands there");
			}
			else if (A->HasField(TEXT("x")))
			{
				const FVector2f At(float(Num(A, TEXT("x"), 0) * 100), float(Num(A, TEXT("y"), 0) * -100)); const FBuildSpot Spot = FBuildRules::Check(*Game, At, Kind); Why = Spot.Why;
				if (Spot.bOk) T = Game->BuildAt(Spot, Kind);
				else
				{
					// On a marked square, or right beside one.
					const int32 S = Game->Roads.Sites.IndexOfByPredicate([&](const FTowerSite& X) { return FVector2D::Distance(FVector2D(X.Where.X, X.Where.Y), FVector2D(At.X, At.Y)) < 600.; }); if (S != INDEX_NONE) T = Game->Build(S, Kind);
				}
			}
			else
			{
				// Nobody said where, so it goes where the robot would put it.
				const int32 S = Player->PickSite(Kind); if (S != INDEX_NONE) T = Game->Build(S, Kind);
			}
			Game->Xp = Had; if (!T) { Note(Kind.ToString() + TEXT(" can't stand there: ") + Why); return false; }
			Raise(*T, int32(Num(A, TEXT("a"), 0)), int32(Num(A, TEXT("b"), 0))); Game->LinkTowers(); return true;
		}
		void Spawn(const FJson& A)
		{
			const FName Kind(*Text(A, TEXT("kind"))); if (!FGameData::Get().Table("enemies").Find(Kind)) { Note(TEXT("there is no enemy called ") + Kind.ToString()); return; }
			const FWaveInfo* W = Game->WaveInfo(); const FDifficultyInfo& D = Game->DifficultyInfo(); const bool bBoss = FGameData::Get().Enemy(Kind).bBoss;
			const float Health = float(Num(A, TEXT("health"), (W ? W->HealthMultiplier : 1.f) * (bBoss ? D.BossHealth : D.EnemyHealth))), Hits = float(Num(A, TEXT("hits"), (W ? W->DamageMultiplier : 1.f) * D.EnemyDamage));
			const int32 Count = int32(Num(A, TEXT("count"), 1)), Ways = Game->Roads.Roads.Num(), Road = int32(Num(A, TEXT("road"), 0)) - 1; const double Wide = Num(A, TEXT("spread"), 8);
			if (Game->Phase != ERoundPhase::Fighting) Note(TEXT("enemies outside of a wave: they walk, but the next wave doesn't wait for them"));
			for (int32 i = 0; i < Count; ++i)
			{
				const int32 r = Road >= 0 ? FMath::Min(Road, Ways - 1) : i % Ways; const float Long = Game->Roads.Roads[r].Length();
				const float Along = FMath::Clamp(float(Num(A, TEXT("along"), 0) + (Count > 1 ? Game->Dice.FRandRange(0.f, float(Wide)) : 0.f)), 0.f, Long - 1.f);
				FSurfer& S = Game->Surfers->Spawn(Kind, r, Along, Count > 1 ? Game->Dice.FRandRange(-450.f, 450.f) : 0.f, Health, Hits); ++Game->WaveSize;
				if (A->HasField(TEXT("x"))) { const FVector2f At(float(Num(A, TEXT("x"), 0) * 100 + Game->Dice.FRandRange(-1.f, 1.f) * Wide * 100), float(Num(A, TEXT("y"), 0) * -100 + Game->Dice.FRandRange(-1.f, 1.f) * Wide * 100)); S.Pos = S.Was = FVector(At.X, At.Y, Game->Surfers->Ground(At, 1500.f) + S.Lift); if (!S.Info->bBoss) Game->Surfers->WalkOn(S); }
			}
		}
		/** New numbers in the middle of a round. Everybody holds on to the tables they started with, so the new numbers go into those. */
		void NewNumbers(const FJson& Files)
		{
			PutFiles(Data, Files); FGameData Fresh; if (!Fresh.Load(FGameData::Folder())) { Note(TEXT("the changed tables can't be read")); return; }
			FGameData& Now = const_cast<FGameData&>(FGameData::Get()); const auto Into = [](auto& Old, const auto& New) { for (const auto& X : New) { if (auto* Is = Old.Find(X.Key)) *Is = X.Value; else Old.Add(X.Key, X.Value); } };
			Into(Now.Enemies, Fresh.Enemies); Into(Now.Towers, Fresh.Towers); Into(Now.Difficulties, Fresh.Difficulties); Into(Now.WeaponLevels, Fresh.WeaponLevels);
			for (auto& T : Now.Files) if (const FDataTableFile* N = Fresh.Files.Find(T.Key)) for (int32 i = 0; i < FMath::Min(T.Value.Rows.Num(), N->Rows.Num()); ++i) T.Value.Rows[i].Cells = N->Rows[i].Cells;
			for (ATowerActor* T : Game->Towers) if (T && !MergedTowers::IsMerged(*T)) T->Stats = Now.TowerStats(T->Info->Name, T->Tier[0], T->Tier[1]);
			const TArray<FWaveInfo> Waves = Now.Waves(ARoundGame::WaveList(Game->MapName()), Game->MapName()); for (int32 i = Game->WaveNow; i < FMath::Min(Waves.Num(), Game->Waves.Num()); ++i) Game->Waves[i] = Waves[i];
			Game->Weapons->Load.AddUp(); Game->Weapons->Refresh(); Game->LinkTowers(); Game->TakeCar();
		}
		bool Turn(const FString& Name, const FString& To)
		{
			// Any line of the F1 menu, as "page / line" or only the line.
			UTunePanel* F1 = Game->GetGameInstance()->GetSubsystem<UTunePanel>(); FString Page, Line; if (!Name.Split(TEXT("/"), &Page, &Line)) Line = Name; Page = Page.TrimStartAndEnd(); Line = Line.TrimStartAndEnd();
			for (FTunePage& P : F1->Pages) if (Page.IsEmpty() || P.Name.Equals(Page, ESearchCase::IgnoreCase)) for (FTuneLine& L : P.Lines) if (L.Name.Equals(Line, ESearchCase::IgnoreCase))
			{
				if (To.IsEmpty() && L.Press) { L.Press(); return true; } if (!L.Set) break;
				L.Set(To == TEXT("on") || To == TEXT("yes") ? 1 : To == TEXT("off") || To == TEXT("no") ? 0 : FCString::Atod(*To)); return true;
			}
			return false;
		}
		void Do(const FJson& A)
		{
			const FString What = Text(A, TEXT("do")); FLoadout& Load = Game->Weapons->Load;
			if (What == TEXT("tower")) AddTower(A);
			else if (What == TEXT("upgrade")) { if (ATowerActor* T = Tower(A, TEXT("tower"))) { Raise(*T, int32(Num(A, TEXT("a"), T->Tier[0])), int32(Num(A, TEXT("b"), T->Tier[1]))); Game->LinkTowers(); } else Note(TEXT("no such tower to upgrade")); }
			else if (What == TEXT("knock")) { if (ATowerActor* T = Tower(A, TEXT("tower"))) T->HurtTower(T->MaxHealth * 2.f); else Note(TEXT("no such tower to knock out")); }
			else if (What == TEXT("merge")) { ATowerActor* T = Tower(A, TEXT("tower")), * U = Tower(A, TEXT("with")); if (!T || !U) Note(TEXT("no such towers to merge")); else if (!MergedTowers::Merge(*Game, *T, *U)) Note(TEXT("these two can't merge: ") + T->Info->Name.ToString() + TEXT(" and ") + U->Info->Name.ToString()); }
			else if (What == TEXT("weapon") || What == TEXT("effect")) { const FName N(*Text(A, TEXT("name"))); Load.Give(N, int32(Num(A, TEXT("level"), 1))); Game->Weapons->Refresh(); if (!(What == TEXT("weapon") ? Load.WeaponLevel(N) : Load.EffectLevel(N))) Note(TEXT("the car can't carry ") + N.ToString()); }
			else if (What == TEXT("drop")) { bBare |= Yes(A, TEXT("bare")); const FName N(*Text(A, TEXT("name"))); Load.Weapons.RemoveAll([N](const FCarried& C) { return C.Name == N; }); Load.Effects.RemoveAll([N](const FCarried& C) { return C.Name == N; }); Load.AddUp(); Game->Weapons->Refresh(); }
			else if (What == TEXT("item")) { const FName N(*Text(A, TEXT("name"))); if (N == "Grandpa") UseItem[0] = true; else if (N == "Goat") UseItem[1] = true; else Note(TEXT("unknown thrown item ") + N.ToString()); }
			else if (What == TEXT("xp")) Game->Xp = int32(Yes(A, TEXT("add")) ? Game->Xp + Num(A, TEXT("to"), 0) : Num(A, TEXT("to"), 0));
			else if (What == TEXT("tank")) Game->TankHealth = FMath::Clamp(float((Yes(A, TEXT("add")) ? Game->TankShare() * 100 : 0) + Num(A, TEXT("to"), 100)), 0.1f, 100.f) * Game->TankMax / 100.f;
			else if (What == TEXT("health")) Game->Health = FMath::Clamp(float((Yes(A, TEXT("add")) ? Game->Health / Game->MaxHealth * 100 : 0) + Num(A, TEXT("to"), 100)), 0.1f, 100.f) * Game->MaxHealth / 100.f;
			else if (What == TEXT("spawn")) Spawn(A);
			else if (What == TEXT("clear")) { Game->Surfers->Clear(); Game->SkipQueue(); }
			else if (What == TEXT("numbers")) NewNumbers(Part(A, TEXT("files")));
			else if (What == TEXT("f1")) { if (!Turn(Text(A, TEXT("line")), Text(A, TEXT("to")))) Note(TEXT("the F1 menu has no line ") + Text(A, TEXT("line"))); }
			else if (What == TEXT("driver")) Game->SwapDriver(FName(*Text(A, TEXT("name"))));
			else if (What == TEXT("car")) { const FName N(*Text(A, TEXT("name"))); Car->DriveThis(N); if (Car->Model().Name != N) Note(N.ToString() + TEXT(" isn't in the game's code yet")); }
			else if (What == TEXT("place")) { const FVector2f At(float(Num(A, TEXT("x"), 0) * 100), float(Num(A, TEXT("y"), 0) * -100)); Car->PlaceAt(FVector(At.X, At.Y, Game->Surfers->Ground(At, 1500.f)), FRotator(0, -Num(A, TEXT("yaw"), 0), 0).Vector(), float(Num(A, TEXT("speed"), 0))); }
			else if (What == TEXT("player")) Become(A);
			else if (What == TEXT("wave")) Game->StartWave();
			else if (What == TEXT("photo")) Photo(Text(A, TEXT("name")));
			else Note(TEXT("the harness doesn't know how to do ") + What);
		}
		void Photo(const FString& What) { if (const FJson M = FMoments::Take(*Game, What)) Moments.Add(MakeShared<FJsonValueObject>(M)); }

		// ---- who plays
		void Become(const FJson& P)
		{
			if (!P) return; ARoundTest& T = *Player; T.Skill = float(Num(P, TEXT("skill"), T.Skill));
			Careless = float(Num(P, TEXT("careless"), Careless)); T.Style.Towers = int32(Num(P, TEXT("towers"), T.Style.Towers)); T.Style.PerWave = float(Num(P, TEXT("per_wave"), T.Style.PerWave)); T.Style.Xp = float(Num(P, TEXT("stars"), T.Style.Xp));
			T.Style.Fight = float(Num(P, TEXT("fight"), T.Style.Fight)); T.Style.KeepAway = float(Num(P, TEXT("keep_away"), T.Style.KeepAway)); T.Style.Crowd = float(Num(P, TEXT("to_crowd"), T.Style.Crowd)); T.Style.Chest = float(Num(P, TEXT("chests"), T.Style.Chest));
			const auto KindOf = [](FName N) { static const FName First[4] = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" }; for (int32 i = 0; i < 4; ++i) if (First[i] == N) return i; return FMath::Clamp(FGameData::Get().TowerOrder.Find(N), 0, 14); };
			GoalPaths = FMath::Clamp(int32(Num(P, TEXT("goal_paths"), GoalPaths)), 0, 2);
			Special = int32(Num(P, TEXT("special"), 0));
			if (P->HasField(TEXT("buy_between"))) bBuyBetween = Num(P, TEXT("buy_between"), 0) != 0;
			if (P->HasField(TEXT("goal_wallet"))) Game->bGoalsTakeXp = Num(P, TEXT("goal_wallet"), 0) != 0;
			PlanFull = int32(Num(P, TEXT("full"), PlanFull)); PlanWeapons = int32(Num(P, TEXT("weapons"), PlanWeapons)); PlanTowers = T.Style.Towers; PlanPerWave = T.Style.PerWave;
			for (const auto& X : { std::make_pair(TEXT("place"), &Place), std::make_pair(TEXT("next"), &Next), std::make_pair(TEXT("order"), &Order), std::make_pair(TEXT("cards"), &Cards), std::make_pair(TEXT("hold_at"), &HoldAt), std::make_pair(TEXT("hold_near"), &HoldNear) }) if (P->HasField(X.first)) *X.second = Text(P, X.first);
			if (P->HasField(TEXT("reroll"))) Reroll(Yes(P, TEXT("reroll")));
			if (P->HasField(TEXT("tricks"))) Tricks.bOn = Num(P, TEXT("tricks"), 0) != 0;
			Lean = int32(Num(P, TEXT("lean"), Lean));
			if (P->HasField(TEXT("pairs"))) bPairs = Yes(P, TEXT("pairs"));
			// A change in the middle of a round also carries "second" as its time in the wave, a number. Only a tower's name is the second tower.
			if (const FString Named = Text(P, TEXT("second")); !Named.IsEmpty() && FGameData::Get().Tower(FName(*Named))) Second = FName(*Named);
			if (const FJson L = Part(P, TEXT("at_most"))) { AtMost.Reset(); for (const auto& X : L->Values) AtMost.Add(FName(*FString(X.Key)), int32(X.Value->AsNumber())); }
			if (const FJson L = Part(P, TEXT("spots"))) { Spots.Reset(); for (const auto& X : L->Values) Spots.Add(FName(*FString(X.Key)), X.Value->AsString()); }
			if (P->HasField(TEXT("wants"))) { Wants.Reset(); for (const auto& X : Parts(P, TEXT("wants"))) Wants.Add(FName(*X->AsString())); }
			if (const FJson L = Part(P, TEXT("likes"))) for (const auto& X : L->Values) { const FName N(*FString(X.Key)); if (FGameData::Get().Tower(N)) T.Like[KindOf(N)] = float(X.Value->AsNumber()); else T.Taste.Add(N, float(X.Value->AsNumber())); }
			if (const FJson L = Part(P, TEXT("paths"))) for (const auto& X : L->Values) T.MainPath[KindOf(FName(*FString(X.Key)))] = X.Value->AsString() == TEXT("b");
			if (const FList B = Parts(P, TEXT("builds")); B.Num()) { T.Allowed.Reset(); for (const auto& X : B) T.Allowed.Add(FName(*X->AsString())); }
		}

		// ---- a player with a plan, for the end of a map as the owner wants it: many towers, half of them finished, and a car that finishes its weapons
		static bool Finished(const ATowerActor& T) { return FMath::Max(T.Tier[0], T.Tier[1]) >= 6 || MergedTowers::IsMerged(T); }
		static int32 Levels(const ATowerActor& T) { return T.Tier[0] + T.Tier[1]; }
		/** A tower nobody can pay. Towers hold on to their line of the table, and one more line can move the others. */
		void Dear(FName Name)
		{
			TArray<FName> Kinds; for (const ATowerActor* X : Game->Towers) Kinds.Add(X->Info->Name);
			FGameData& Now = const_cast<FGameData&>(FGameData::Get()); FTowerInfo New = *Now.Tower("WaterCannon"); New.BuildXp = 1000000000; Now.Towers.Add(Name, New);
			for (int32 i = 0; i < Kinds.Num(); ++i) if (const FTowerInfo* I = Now.Tower(Kinds[i])) Game->Towers[i]->Info = I;
		}
		/** Towers that stop or slow a crowd instead of beating it. */
		static bool Holds(FName Kind) { static const TSet<FName> Is = { "Freezer", "Whirlpool", "Decoy", "LifeguardPost", "Signpost" }; return Is.Contains(Kind); }
		/** Whoever gets here on a road has just come past a tower with a place of its own, for example one that slows. As long as there is none, everything counts. */
		bool Behind(const FTowerSite& S, int32 Open)
		{
			bool bAny = false; for (const ATowerActor* X : Game->AllTowers())
			{
				const FString* Spot = Spots.Find(X->Info->Name); if (Spot && *Spot == TEXT("behind")) continue; bAny = true;
				for (int32 r = 0; r < Open; ++r) { const FVector2f A = X->Site->Near[r], B = S.Near[r]; if (A.X < 25.f && B.X < 25.f && B.Y - A.Y >= 5.f && B.Y - A.Y <= 50.f) return true; }
			}
			return !bAny;
		}
		/** Builds for a merge on purpose: the second tower right beside one it can merge with, and both are finished before anything else. */
		bool bPairs = false;
		/** The two of the pair this player is after: towers that can merge once both are finished, on squares that belong together. The highest ones first. */
		TPair<const ATowerActor*, const ATowerActor*> Couple() const
		{
			TPair<const ATowerActor*, const ATowerActor*> Best(nullptr, nullptr); int32 Top = -1;
			if (bPairs && !MergedIn) for (const ATowerActor* A : Game->AllTowers()) for (const ATowerActor* B : Game->AllTowers())
				if (A->Index < B->Index && CanPair(A->Info->Name, *A->Site, *B) && Levels(*A) + Levels(*B) > Top) { Top = Levels(*A) + Levels(*B); Best = { A, B }; }
			return Best;
		}
		static bool CanPair(FName Kind, const FTowerSite& S, const ATowerActor& With)
		{
			const TOptional<FMergeInfo> M = MergedTowers::IsMerged(With) ? TOptional<FMergeInfo>() : MergedTowers::Of(Kind, With.Info->Name);
			return M && M->bReady && S.Group && S.Group == With.Site->Group && FVector::Dist2D(S.Where, With.Site->Where) <= 2236.;
		}
		/** The square this player takes for such a tower. random: any. robot: where it covers the most road, a bit better close to the tank. smart: where most of the coming enemies pass and the least stands so far. */
		int32 Special = 0; /** 1 takes the special squares first, -1 never. */
		int32 Square(FName Kind)
		{
			ARoundTest& T = *Player; const FRoadMap& M = Game->Map(); const bool bSmart = Place == TEXT("smart"), bHolds = Holds(Kind); const FString* Spot = Spots.Find(Kind); const FString At = Spot ? *Spot : bHolds ? HoldAt : FString(), Near = bHolds ? HoldNear : FString();
			TArray<int32> Free; for (int32 i = 0; i < Game->Roads.OwnSites; ++i) if (!Game->TowerAt(i) && Game->Fits(i, Kind)) Free.Add(i); if (Free.IsEmpty()) return INDEX_NONE;
			const auto Gives = [this](int32 i) { return TowerSquares::Of(Game->Roads.Sites[i]); };
			if (Special < 0) { Free.RemoveAll([&](int32 i) { return Gives(i) != TowerSquares::None; }); if (Free.IsEmpty()) return INDEX_NONE; }
			// Only where one of the open roads is close, and only what helps this kind of tower. Those closest to the tank first.
			if (Special > 0)
			{
				int32 To = INDEX_NONE; double Least = 1e12;
				for (const int32 i : Free)
				{
					const FTowerSite& S = M.Sites[i]; bool bOpen = false; for (int32 r = 0; r < FMath::Min(Game->RoadsOpen(), M.Roads.Num()); ++r) bOpen |= S.Near[r].X < 35.f;
					if (Gives(i) == TowerSquares::None || !bOpen || !TowerSquares::Helps(Gives(i), Kind)) continue;
					if (const double D = FVector2f::Distance(FVector2f(S.Where.X, S.Where.Y), M.Tank); D < Least) { Least = D; To = i; }
				}
				if (To != INDEX_NONE) return To;
			}
			if (Place == TEXT("random")) return Free[T.Dice.RandRange(0, Free.Num() - 1)];
			if (bPairs && !Couple().Key) { TArray<int32> Beside = Free.FilterByPredicate([&](int32 i) { return Game->AllTowers().ContainsByPredicate([&](const ATowerActor* X) { return CanPair(Kind, Game->Map().Sites[i], *X); }); }); if (Beside.Num()) Free = MoveTemp(Beside); }
			if (!bSmart && At.IsEmpty() && Near.IsEmpty() && !Special) return T.PickSite(Kind);
			if (!bSmart && At.IsEmpty() && Near.IsEmpty()) { const int32 Usual = T.PickSite(Kind); if (Usual == INDEX_NONE || Special > 0 || Gives(Usual) == TowerSquares::None) return Usual; }
			const float Range = FMath::Max(FGameData::Get().TowerStats(Kind, 0, 0).FindRef("Range"), 18.f); const int32 Ways = M.Roads.Num(); std::vector<float> Threat(Ways, bSmart ? 0.f : 1.f), Have(Ways, 0.f);
			for (const ATowerActor* X : Game->AllTowers()) for (int32 r = 0; r < Ways; ++r) Have[r] += (X->Site->Near[r].X < 25.f) * (bSmart ? 1 + 0.5f * Levels(*X) : 1.f);
			int32 Open = FMath::Min(Game->RoadsOpen(), Ways);
			if (bSmart) for (int32 w = Game->Wave(); w < FMath::Min(Game->Wave() + 3, Game->Waves.Num()); ++w)
			{
				const FWaveInfo& W = Game->Waves[w]; Open = FMath::Clamp(W.RoadsOpen, Open, Ways);
				for (const FWaveGroup& G : W.Groups) { const float All = G.Count * FMath::Sqrt(FMath::Max(FGameData::Get().Enemy(G.Enemy).Health, 1.f)); if (G.Road > 0 && G.Road <= Ways) Threat[G.Road - 1] += All; else for (int32 r = 0; r < FMath::Clamp(W.RoadsOpen, 1, Ways); ++r) Threat[r] += All / FMath::Clamp(W.RoadsOpen, 1, Ways); }
			}
			if (bSmart) { float All = 0; for (int32 r = 0; r < Open; ++r) All += Threat[r]; if (All > 0) for (int32 r = 0; r < Open; ++r) Threat[r] *= Open / All; }
			// Somebody who plans remembers where they all came by, most of all close to the tank, and what already reaches that far.
			std::vector<std::pair<FVector2f, float>> Cells; if (bSmart && SeenSum > 400) for (const auto& X : SeenAt)
			{
				const FVector2f At6(X.Key.X * 600.f, X.Key.Y * 600.f); float N = 0; for (const ATowerActor* X2 : Game->AllTowers()) if (FVector2D::Distance(FVector2D(X2->Site->Where.X, X2->Site->Where.Y), FVector2D(At6.X, At6.Y)) < X2->Range()) N += 1 + 0.25f * Levels(*X2); Cells.push_back({ At6, X.Value / (1 + N / 2) });
			}
			int32 Best = INDEX_NONE; float Top = -1.f;
			for (const int32 i : Free)
			{
				const FTowerSite& S = M.Sites[i]; float V = 0.f, Along = 0.f, Whole = 0.f;
				for (int32 r = 0; r < Open; ++r)
				{
					const FVector2f N = S.Near[r]; if (N.X >= Range) continue; const float Covers = FMath::Sqrt(Range * Range - N.X * N.X) / Range, P = N.Y / M.Roads[r].Length();
					V += Covers * (0.5f + P) * Threat[r] / (0.6f + Have[r]); Along += Covers * P; Whole += Covers;
				}
				if (!Cells.empty()) { V = 0.f; for (const auto& C : Cells) if (FVector2D::Distance(FVector2D(C.first.X, C.first.Y), FVector2D(S.Where.X, S.Where.Y)) < Range * 100) V += C.second; } const float P = Whole > 0 ? Along / Whole : 0.5f; V += 1e-4f;
				if (At == TEXT("start")) V *= P < 0.4f ? 1.f : 0.05f * (1.2f - P); else if (At == TEXT("end")) V *= P > 0.65f ? 1.f : 0.05f * (0.2f + P); else if (At == TEXT("middle")) V *= P >= 0.4f && P <= 0.65f ? 1.f : 0.05f;
				if (At == TEXT("behind") && !Behind(S, Open)) V *= 0.05f;
				int32 Mates = 0, Same = 0; for (const ATowerActor* X : Game->AllTowers()) if (FVector2D::Distance(FVector2D(X->Site->Where.X, X->Site->Where.Y), FVector2D(S.Where.X, S.Where.Y)) < 2500.) (Holds(X->Info->Name) == bHolds ? Same : Mates)++;
				if (Near == TEXT("close")) V *= Mates ? 1.f : 0.1f; else if (Near == TEXT("apart")) V *= Mates ? 0.1f : 1.f; else if (bSmart) V *= Mates ? 1.25f : 1.f;
				V *= bSmart ? 0.95f + 0.1f * T.Dice.FRand() : 0.85f + 0.3f * T.Dice.FRand(); if (V > Top) { Top = V; Best = i; }
			}
			return Best;
		}
		/** What to build next. random: anything. even: what it likes, and not too many of one. fits: what has beaten the most so far, and something against flyers before they come. */
		FName Kind()
		{
			ARoundTest& T = *Player; TArray<FName> Kinds = T.Allowed.Num() ? T.Allowed : Game->TowerKinds(); Kinds.RemoveAll([this](FName K) { return NoRoom.Contains(K); }); if (Kinds.IsEmpty()) return NAME_None; if (Next == TEXT("random")) return Kinds[T.Dice.RandRange(0, Kinds.Num() - 1)];
			const auto No = [](FName N) { static const FName First[4] = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" }; for (int32 i = 0; i < 4; ++i) if (First[i] == N) return i; return FMath::Clamp(FGameData::Get().TowerOrder.Find(N), 0, 14); };
			int32 Many[15] = {}; float Earned[15] = {}, Whole = 0; for (const ATowerActor* X : Game->AllTowers()) { if (MergedTowers::IsMerged(*X)) continue; ++Many[No(X->Info->Name)]; Earned[No(X->Info->Name)] += X->Earned; Whole += X->Earned; }
			float Fly = 0, All = 0; if (Next == TEXT("fits")) for (int32 w = Game->Wave(); w < FMath::Min(Game->Wave() + 3, Game->Waves.Num()); ++w) for (const FWaveGroup& G : Game->Waves[w].Groups) { const FEnemyInfo& E = FGameData::Get().Enemy(G.Enemy); All += G.Count * E.Health; Fly += E.bFlies ? G.Count * E.Health : 0; }
			if (!Second.IsNone() && Game->AllTowers().Num() && !NoRoom.Contains(Second) && !Game->AllTowers().ContainsByPredicate([&](const ATowerActor* X) { return X->Info->Name == Second; })) return Second;
			FName Best; float Top = -1; const int32 N = FMath::Max(Game->AllTowers().Num(), 1);
			for (const FName K : Kinds)
			{
				const int32 i = No(K); if (const int32* Most = AtMost.Find(K); Most && Many[i] >= *Most) continue;
				float V = T.Like[i] / (1 + Many[i]); if (Game->AllTowers().IsEmpty() && (K == "GiantFan" || Holds(K) || K == "MaxVolume" || K == "Bank")) V *= 0.2f;
				if (Next == TEXT("fits")) { if (Many[i] && Whole > 0) V *= FMath::Clamp(Earned[i] / Many[i] / (Whole / N), 0.4f, 2.5f); if (All > 0 && Fly / All > 0.08f && !Many[i] && (K == "GiantFan" || K == "LightningTower")) V *= 3.f; }
				if (V > Top) { Top = V; Best = K; }
			}
			return Best;
		}
		/** The first wave with two finished towers that could merge if the round allowed it, and the wave in which this player did it. 0 is never. */
		int32 PairFrom = 0, MergedIn = 0; FName MergedInto;
		/** A merge gives more for its XP than two more finished towers, so whoever plans takes it as soon as it's offered. True while they still save for it. */
		bool SavesForMerge()
		{
			for (ATowerActor* X : Game->AllTowers())
			{
				FMergeInfo Becomes; ATowerActor* Other = X ? MergedTowers::Partner(*Game, *X, &Becomes) : nullptr; if (!Other || !Becomes.bReady) continue;
				if (!PairFrom) PairFrom = Game->Wave();
				if (!MergedTowers::Offered(*Game, *X, Other, Becomes)) continue;
				if (FClam::Purse(*Game) < MergedTowers::Price(*Game)) return true;
				if (MergedTowers::Buy(*Game, *X)) { MergedIn = Game->Wave(); MergedInto = Becomes.Name; }
				return false; // the list of towers has just changed
			}
			return false;
		}
		/** Buys the next thing of the plan as long as there's XP for it, and saves up otherwise. The robot itself only repairs and takes what the towers' savings pay for: it saves for something nobody can pay. */
		void Shop()
		{
			ARoundTest& T = *Player; if (!PlanWeapons || !T.bPlaying || T.Now == TEXT("idle")) return;
			static const FName Never("SavingUp"); if (!FGameData::Get().Towers.Contains(Never)) Dear(Never);
			if (Game->Phase == ERoundPhase::Ready || (!bBuyBetween && T.Clock >= NextBuy))
			{
				NextBuy = T.Clock + 14.f - 6.f * T.Skill; if (Game->Phase == ERoundPhase::Ready) NoRoom.Reset();
				for (int32 k = 0; k < 60; ++k)
				{
					if (SavesForMerge()) break;
					const TArray<TObjectPtr<ATowerActor>>& All = Game->AllTowers();
					// Every plan is made for 15 waves. With more of them, each one counts less.
					const float Waves = (Game->Wave() + 1) * FMath::Min(1.f, 15.f / FMath::Max(Game->WaveCount(), 1)); const bool bLean = Waves < Lean; const int32 Goal = FMath::Min(PlanTowers, bLean ? 3 : int32(1 + Waves * PlanPerWave)); int32 Path = 0, Cost = 0; ATowerActor* Up = nullptr;
					const bool bRandom = Order == TEXT("random"); if (All.Num() < Goal && (!bRandom || All.IsEmpty() || T.Dice.FRand() < 0.5f))
					{
						if (PlanSite == INDEX_NONE || Game->TowerAt(PlanSite)) { PlanType = Kind(); PlanSite = PlanType.IsNone() ? INDEX_NONE : Square(PlanType); if (PlanSite == INDEX_NONE && !PlanType.IsNone()) { NoRoom.Add(PlanType); continue; } }
						if (PlanSite != INDEX_NONE) { const FTowerInfo* Planned = FGameData::Get().Tower(PlanType); if (!Planned) { PlanSite = INDEX_NONE; NoRoom.Add(PlanType); continue; } if (FClam::Purse(*Game) < Planned->BuildXp) break; ATowerActor* Built = Game->Build(PlanSite, PlanType);
							PlanSite = INDEX_NONE;
							if (!Built) NoRoom.Add(PlanType);
							else if (GoalPaths)
							{
								const int32 Main = T.NextPath(*Built, true);
								if (Main != INDEX_NONE)
								{
									Game->ToggleGoal(*Built, Main, 6);
									if (GoalPaths == 2) Game->ToggleGoal(*Built, 1 - Main, 2);
								}
							}
							continue;
						}
					}
					if (GoalPaths && (!bBuyBetween || Game->Phase != ERoundPhase::Ready)) break;
					int32 Started = 0; for (const ATowerActor* X : All) Started += Finished(*X) || FMath::Max(X->Tier[0], X->Tier[1]) > 3; float Top = 0; const auto Two = Couple();
					for (ATowerActor* X : All)
					{
						const bool bGoesOn = FMath::Max(X->Tier[0], X->Tier[1]) > 3; if (X->IsKnockedOut() || X->bFree || (!bRandom && T.Waits(*X)) || (!bRandom && !bGoesOn && Levels(*X) >= 4 && Started >= PlanFull)) continue;
						int32 P = T.NextPath(*X, false); if (bRandom) { const int32 Any = T.Dice.RandRange(0, 1); P = X->CanUpgrade(Any) ? Any : X->CanUpgrade(1 - Any) ? 1 - Any : INDEX_NONE; } if (P == INDEX_NONE) continue;
						if (bBuyBetween && X->Missing(P) > Game->Xp) continue; // best affordable step this break
						const float Price = X->Price(P), Good = (0.8f + X->Earned / 800.f) * (1.f + 0.5f * X->Tier[P]) / FMath::Sqrt(Price);
						// half: everybody halfway first, then the best ones on. one: one tower to the end, then the next. good: what the robot of the game thinks is worth the most.
						const float V = bRandom ? T.Dice.FRand() + (FClam::Purse(*Game) >= Price) : bLean || Order == TEXT("one") ? 100.f * Levels(*X) + X->Earned / 100.f + 1.f : Order == TEXT("good") ? Good : Good * (Levels(*X) < 4 ? 2.f : 1.f);
						const float First = (X == Two.Key || X == Two.Value) && X->Tier[P] >= X->Tier[1 - P] ? 1000.f + V : V;
						if (First > Top) { Top = First; Up = X; Path = P; Cost = X->Missing(P); }
					}
					if (!Up || FClam::Purse(*Game) < Cost || !Game->PayUpgrade(*Up, Path)) break;
				}
			}
			T.Style.Towers = 1000; T.Style.PerWave = 1000; T.SavedType = Never; T.SavedSite = INDEX_NONE; for (int32 i = 0; i < Game->Roads.OwnSites && T.SavedSite == INDEX_NONE; ++i) if (!Game->TowerAt(i)) T.SavedSite = i;
			if (T.SavedSite == INDEX_NONE) T.Style.Towers = 0;
		}
		/** Which card a planner takes: levels for the weapons there are, the effect that finishes one of them, and new weapons only until there are enough. */
		int32 Pick(const TArray<FOffer>& Offers)
		{
			if (Cards == TEXT("random")) return Player->Dice.RandRange(0, Offers.Num() - 1);
			if (!PlanWeapons || Cards == TEXT("robot")) return Player->PickLoot(Offers);
			const FLoadout& L = Game->Weapons->Load; const TMap<FName, float> Was = Player->Taste; int32 Own = 0; for (const FCarried& C : L.Weapons) { const FWeaponInfo* W = L.Weapon(C.Name); Own += W && W->bSuper ? 2 : 1; }
			for (const FOffer& O : Offers)
			{
				float& Like = Player->Taste.FindOrAdd(O.Name, 1.f); bool bKey = false; if (O.bEffect) for (const FCarried& C : L.Weapons) bKey |= !C.bEvolved && L.KeyFor(C.Name).IsNone() && L.KeysOf(C.Name).Contains(O.Name);
				if (O.bEffect) Like *= bKey ? 2.5f : O.From ? 0.6f : L.Effects.Num() < 3 ? 0.5f : 0.1f; else if (O.From) Like *= 1.5f + 0.25f * O.From; else Like *= Own < PlanWeapons ? 1.6f : 0.25f;
				// Somebody who knows what they want waits for it, and gets the effects for it early.
				if (Wants.Num()) { bool bFor = Wants.Contains(O.Name); if (O.bEffect) for (const FName W : Wants) bFor |= L.KeysOf(W).Contains(O.Name); Like *= bFor ? 2.5f : O.From ? 0.8f : 0.4f; }
			}
			const int32 Taken = Player->PickLoot(Offers); for (const FOffer& O : Offers) if (const float* W = Was.Find(O.Name)) Player->Taste.Add(O.Name, *W); else Player->Taste.Remove(O.Name);
			return Taken;
		}
		/** Would this player be happy with that card? A level for a weapon there is, the effect that finishes one, or something they planned for. */
		bool Likes(const FOffer& O) const
		{
			const FLoadout& L = Game->Weapons->Load; int32 Own = 0; for (const FCarried& C : L.Weapons) { const FWeaponInfo* W = L.Weapon(C.Name); Own += W && W->bSuper ? 2 : 1; }
			if (O.IsBig() || (!O.bEffect && O.From)) return true;
			if (O.bEffect) { for (const FCarried& C : L.Weapons) if (!C.bEvolved && L.KeyFor(C.Name).IsNone() && L.KeysOf(C.Name).Contains(O.Name)) return true; for (const FName W : Wants) if (W == O.Name || L.KeysOf(W).Contains(O.Name)) return true; return false; }
			return Own < (PlanWeapons ? PlanWeapons : 4) && (Wants.IsEmpty() || Wants.Contains(O.Name));
		}
		/** The two buttons on the chest's screen. Both are only pressed when none of the cards is any good, first the one that throws out, because it brings a new card too. */
		void Reroll(bool bOn)
		{
			bRerolls = bOn; ALootField& Loot = *Game->Loot(); if (!bOn) { Loot.DecideRoll = nullptr; Loot.DecideThrow = nullptr; return; }
			Loot.DecideRoll = [this](const TArray<FOffer>& Offers) { if (Cards == TEXT("random")) return Player->Dice.FRand() < 0.5f; return !Offers.ContainsByPredicate([this](const FOffer& O) { return Likes(O); }); };
			Loot.DecideThrow = [this](const TArray<FOffer>& Offers) -> int32
			{
				if (Cards == TEXT("random")) return Player->Dice.FRand() < 0.2f ? Player->Dice.RandRange(0, Offers.Num() - 1) : INDEX_NONE;
				if (Offers.ContainsByPredicate([this](const FOffer& O) { return Likes(O); })) return INDEX_NONE;
				// Something new that nobody here needs. What the car has keeps its chance to grow.
				return Offers.IndexOfByPredicate([](const FOffer& O) { return !O.From; });
			};
		}
		/** Towers, finished, half and low ones, evolved and merged weapons. */
		std::array<int32, 6> Count() const
		{
			std::array<int32, 6> N{}; for (const ATowerActor* T : Game->Towers) if (T) { ++N[0]; ++N[Finished(*T) ? 1 : Levels(*T) >= 3 ? 2 : 3]; }
			const FLoadout& L = Game->Weapons->Load; for (const FCarried& C : L.Weapons) { const FWeaponInfo* W = L.Weapon(C.Name); N[4] += C.bEvolved; N[5] += W && W->bSuper; } return N;
		}

		// ---- one step of a whole playthrough: the round starts from the player's save the way the menus start it, and is paid the way they pay it
		bool bJourney = false, bPaidOut = false, bClosed = false; FJson Trip;
		FChallenges Goals;
		/** What the save says, for the step's report. */
		static FJson Facts(const UProfile& Me)
		{
			const FJson O = MakeShared<FJsonObject>(), On = MakeShared<FJsonObject>(), Car = MakeShared<FJsonObject>(); FList Maps, Usable, Races, Towers, Picked;
			O->SetNumberField(TEXT("points"), Me.Points()); O->SetNumberField(TEXT("stars"), Me.Stars()); O->SetNumberField(TEXT("rounds"), Me.Rounds()); O->SetNumberField(TEXT("spots"), Me.TowerSpots()); O->SetNumberField(TEXT("stickers"), Me.Stickers());
			for (const FDataRow& R : FGameData::Get().Table("maps").Rows)
			{
				const FName M(*R.Cells[0]); On->SetNumberField(M.ToString(), Me.StarsOn(M));
				if (Me.Owns("Map", M)) Maps.Add(MakeShared<FJsonValueString>(M.ToString())); if (Me.CanUse("Map", M)) Usable.Add(MakeShared<FJsonValueString>(M.ToString()));
				if (Me.IsRaceOpen(M)) Races.Add(MakeShared<FJsonValueString>(M.ToString()));
			}
			for (const FName T : FGameData::Get().TowerOrder) if (Me.CanUse("Tower", T)) Towers.Add(MakeShared<FJsonValueString>(T.ToString()));
			for (const FName T : Me.Loadout().Towers) Picked.Add(MakeShared<FJsonValueString>(T.ToString()));
			for (const auto& X : Me.Levels(Me.Loadout().Car)) Car->SetNumberField(X.Key.ToString(), X.Value);
			FList Drivers, Hats;
			for (const FName N : FChallenges::Everyone()) if (Me.CanUse("Driver", N)) Drivers.Add(MakeShared<FJsonValueString>(N.ToString()));
			for (const auto& H : FTankHats::All()) if (FTankHats::Owns(H.Name)) Hats.Add(MakeShared<FJsonValueString>(H.Name.ToString()));
			O->SetArrayField(TEXT("drivers"), Drivers); O->SetArrayField(TEXT("hats"), Hats);
			FList Won; for (const FName R : Me.RacesWon) Won.Add(MakeShared<FJsonValueString>(R.ToString()));
			O->SetObjectField(TEXT("stars_on"), On); O->SetArrayField(TEXT("maps"), Maps); O->SetArrayField(TEXT("maps_usable"), Usable); O->SetArrayField(TEXT("races_open"), Races); O->SetArrayField(TEXT("races_won"), Won);
			O->SetArrayField(TEXT("towers"), Towers); O->SetArrayField(TEXT("picked"), Picked); O->SetObjectField(TEXT("garage"), Car); O->SetStringField(TEXT("difficulty"), Me.Loadout().Difficulty.ToString());
			FList Cars; for (const FDataRow& R : FGameData::Get().Table("cars").Rows) if (const FName C(*R.Cells[0]); Me.CanUse("Car", C)) Cars.Add(MakeShared<FJsonValueString>(C.ToString())); O->SetArrayField(TEXT("cars"), Cars); O->SetNumberField(TEXT("earned"), Me.Earned); O->SetNumberField(TEXT("seconds"), Me.Seconds);
			O->SetBoolField(TEXT("new_start"), Me.IsNewStart()); O->SetBoolField(TEXT("gentle"), Me.IsGentle()); O->SetBoolField(TEXT("round_waits"), FRoundSave::Get().Has(Me));
			return O;
		}
		/** SMenuScreens::StartRound and Continue, without the pages. The player spends the points in the garage first and brings every tower there is room for. */
		bool FromSave()
		{
			UProfile* Me = UProfile::Get(Game); Trip = MakeShared<FJsonObject>(); if (!Me) { Note(TEXT("there is no save here")); return false; }
			const FName Map = Game->MapName(); Trip->SetObjectField(TEXT("before"), Facts(*Me)); Trip->SetBoolField(TEXT("open"), Me->Owns("Map", Map));
			if (!Me->Owns("Map", Map)) { Note(Map.ToString() + TEXT(" isn't open in this save")); return false; }
			if (Yes(Job, TEXT("continue")))
			{
				FRoundSave& Saved = FRoundSave::Get(); const bool bHas = Saved.Has(*Me); Trip->SetBoolField(TEXT("waited"), bHas); if (!bHas) { Note(TEXT("no round is waiting")); return false; }
				Trip->SetStringField(TEXT("waited_on"), Saved.Word(TEXT("map")).ToString()); Game->Mood = 0; const bool bFits = Saved.Load(*Game, *Me); Trip->SetBoolField(TEXT("loaded"), bFits);
				if (!bFits) { Note(TEXT("the round that waited doesn't load")); return false; }
				Trip->SetNumberField(TEXT("went_on_at"), Game->Wave()); return true;
			}
			FList Bought; const FString Shop = Text(Job, TEXT("shop"));
			// Somebody who saves up for cars buys the cheapest one that's in the game as soon as the points are there, and nothing else.
			if (Shop == TEXT("cars")) for (int32 i = 0; i < 40; ++i)
			{
				FName Best; for (const FDataRow& R : FGameData::Get().Table("cars").Rows) if (const FName C(*R.Cells[0]); UProfile::InGame("Car", C) && !Me->Owns("Car", C) && UProfile::PriceOf(C) > 0 && (Best.IsNone() || UProfile::PriceOf(C) < UProfile::PriceOf(Best))) Best = C;
				if (Best.IsNone() || !Me->BuyCar(Best)) break; Bought.Add(MakeShared<FJsonValueString>(FString::Printf(TEXT("%s car for %d"), *Best.ToString(), UProfile::PriceOf(Best))));
			}
			if (Shop == TEXT("upgrades")) for (int32 i = 0; i < 200; ++i) { const FGarageOffer O = Me->Cheapest(Me->Loadout().Car); if (!O.Level || !Me->Buy(Me->Loadout().Car, O.Part)) break; Bought.Add(MakeShared<FJsonValueString>(FString::Printf(TEXT("%s %d for %d"), *O.Part.ToString(), O.Level, O.Cost))); }
			Trip->SetArrayField(TEXT("bought"), Bought);
			FMenuPick Pick = Me->Loadout(); Pick.Map = Map; if (const FString D = Text(Job, TEXT("difficulty")); !D.IsEmpty()) Pick.Difficulty = FName(*D);
			// "towers" in the job: the kinds this player chose. One the save doesn't have yet is replaced by the next one in the table's order. Without it, every tower there is room for, in the table's order.
			if (const FList Chosen = Parts(Job, TEXT("towers")); Chosen.Num()) { Pick.Towers.Reset(); for (const auto& X : Chosen) if (const FName T(*X->AsString()); Pick.Towers.Num() < Me->TowerSpots() && Me->CanUse("Tower", T)) Pick.Towers.AddUnique(T); for (const FName T : FGameData::Get().TowerOrder) if (Pick.Towers.Num() < FMath::Min(Chosen.Num(), Me->TowerSpots()) && Me->CanUse("Tower", T)) Pick.Towers.AddUnique(T); }
			else for (const FName T : FGameData::Get().TowerOrder) if (Pick.Towers.Num() < Me->TowerSpots() && Me->CanUse("Tower", T)) Pick.Towers.AddUnique(T);
			FRoundSave::Get().Forget(); Me->Choose(Pick); Pick = Me->Loadout();
			// Somebody new is asked once, and this player says yes. The tutorial brings its own difficulty, car and towers.
			const bool bShort = ARoundGame::Mode == "Normal" && Map == "Coast" && Me->OffersTutorial(); Trip->SetBoolField(TEXT("short"), bShort);
			if (bShort) { Me->AnswerOffer(); Pick = FTutorial::Pick(); }
			FRoundSetup S; S.Map = Pick.Map; S.Difficulty = Pick.Difficulty; S.Car = Pick.Car; S.Driver = Pick.Driver; S.Towers = Pick.Towers; S.Levels = Me->Levels(Pick.Car);
			Game->Mood = 0; Game->UseSetup(S);
			const TGuardValue<FName> List(ARoundGame::Mode, bShort ? FFirstHour::Waves() : ARoundGame::Mode);
			Game->Restart();
			Trip->SetNumberField(TEXT("waves"), Game->WaveCount()); FList Kinds; for (const FName K : Game->Kinds) Kinds.Add(MakeShared<FJsonValueString>(K.ToString())); Trip->SetArrayField(TEXT("round_towers"), Kinds);
			return true;
		}
		/** What the menus do every frame while a round is on: pay it once when it's over, and keep it in its file between the waves. */
		void Menus(float RealDt)
		{
			UProfile* Me = UProfile::Get(Game); if (!Me || bClosed) return;
			Goals.Watch(*Game, *Me, Game->IsPaused() || Game->bSettling ? 0.f : RealDt);
			if (Game->IsOver())
			{
				if (!bPaidOut)
				{
					bPaidOut = true; const FRoundResult Last = UProfile::Read(*Game, Game->MapName()); const bool bExtra = Game->IsEndless();
					const FPay Pay = bExtra ? Me->FinishEndless(Game->MapName(), Game->DifficultyName(), Game->ExtraCleared()) : Me->FinishRound(Last);
					const FJson P = MakeShared<FJsonObject>(); P->SetStringField(TEXT("for"), bExtra ? TEXT("endless") : TEXT("round")); P->SetBoolField(TEXT("won"), Last.bWon); P->SetNumberField(TEXT("cleared"), bExtra ? Game->ExtraCleared() : Last.Cleared); P->SetNumberField(TEXT("of"), Last.Waves); P->SetBoolField(TEXT("short"), Last.bShort);
					P->SetNumberField(TEXT("points"), Pay.Points); P->SetNumberField(TEXT("had"), Pay.Before); P->SetNumberField(TEXT("has"), Me->Points()); P->SetBoolField(TEXT("first_win"), Pay.bFirstWin); P->SetNumberField(TEXT("stars_before"), Pay.StarsBefore); P->SetNumberField(TEXT("stars"), Pay.Stars);
					FList Opened; for (const FName N : Pay.Opened) Opened.Add(MakeShared<FJsonValueString>(N.ToString())); P->SetArrayField(TEXT("opened"), Opened);
					FList Paid = Parts(Trip, TEXT("paid")); Paid.Add(MakeShared<FJsonValueObject>(P)); Trip->SetArrayField(TEXT("paid"), Paid);
				}
			}
			else bPaidOut = false;
			FRoundSave::Get().Watch(*Game, *Me, RealDt);
			// The game is closed between two waves: the round waits in its file, and nothing is paid.
			if (const int32 At = int32(Num(Job, TEXT("close_at"), 0)); At > 0 && !Game->IsOver() && Game->Phase == ERoundPhase::Ready && Game->Wave() >= At)
			{
				FRoundSave& Saved = FRoundSave::Get(); Me->Keep(); const bool bCan = Saved.CanWait(*Game, *Me); if (bCan && FRoundSave::CanKeep(*Game)) Saved.Keep(*Game, *Me); Saved.Finish();
				bClosed = true; Trip->SetBoolField(TEXT("closed"), bCan); Trip->SetNumberField(TEXT("closed_at"), Game->Wave()); if (Player->bPlaying) Player->EndRound(TEXT("closed"));
			}
		}

		/** SMenuScreens::LeaveRound: leaving counts as a lost round, and the waves that are done still pay. */
		void Leave()
		{
			UProfile* Me = UProfile::Get(Game); if (!Me) return; const bool bExtra = Game->IsEndless(); if (!bExtra && Game->Wave() <= 0) return;
			const FRoundResult Last = UProfile::Read(*Game, Game->MapName()); const FPay Pay = bExtra ? Me->FinishEndless(Game->MapName(), Game->DifficultyName(), Game->ExtraCleared()) : Me->FinishRound(Last); FRoundSave::Get().Forget();
			const FJson P = MakeShared<FJsonObject>(); P->SetStringField(TEXT("for"), bExtra ? TEXT("endless") : TEXT("round")); P->SetBoolField(TEXT("left"), true); P->SetBoolField(TEXT("won"), false); P->SetNumberField(TEXT("cleared"), bExtra ? Game->ExtraCleared() : Last.Cleared); P->SetNumberField(TEXT("of"), Last.Waves); P->SetBoolField(TEXT("short"), Last.bShort);
			P->SetNumberField(TEXT("points"), Pay.Points); P->SetNumberField(TEXT("had"), Pay.Before); P->SetNumberField(TEXT("has"), Me->Points()); P->SetBoolField(TEXT("first_win"), false); P->SetNumberField(TEXT("stars_before"), Pay.StarsBefore); P->SetNumberField(TEXT("stars"), Pay.Stars);
			FList Opened; for (const FName N : Pay.Opened) Opened.Add(MakeShared<FJsonValueString>(N.ToString())); P->SetArrayField(TEXT("opened"), Opened);
			FList Paid = Parts(Trip, TEXT("paid")); Paid.Add(MakeShared<FJsonValueObject>(P)); Trip->SetArrayField(TEXT("paid"), Paid);
		}

		bool Begin()
		{
			UWorld* W = FStage::World; const ARoundController* C = Cast<ARoundController>(W->GetFirstPlayerController()); Game = C ? C->GetRound() : nullptr; Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(W, 0)); if (!Game || !Car) return false;
			for (TActorIterator<ARoundTest> It(W); It; ++It) It->Destroy();
			SeedRandom(uint64(Seed) * 2654435761u + 1); Game->RoundSeed = Seed; const UProfile* Me = UProfile::Get(Game);
			if (const FJson Want = Part(Job, TEXT("state")))
			{
				// What the scenario doesn't say comes from a new round of the same difficulty.
				Game->Difficulty = FName(*Text(Want, TEXT("difficulty"))); Game->SetStage(int32(Num(Job, TEXT("garage"), 1))); Game->Restart(); const FJson From = FRoundSave::Snap(*Game, *Me);
				for (const auto& X : Want->Values) From->SetField(X.Key, X.Value); From->SetNumberField(TEXT("seed"), Seed); From->SetNumberField(TEXT("dice"), Seed); From->SetNumberField(TEXT("lootDice"), Seed * 13 + 5); if (!Want->HasField(TEXT("moment"))) From->RemoveField(TEXT("moment"));
				if (!Want->HasField(TEXT("carHealth"))) From->RemoveField(TEXT("carHealth"));
				if (FString Why; !FMoments::Start(*Game, From.ToSharedRef(), Why)) { Note(TEXT("can't start: ") + Why); return false; }
			}
			else if (bJourney) { if (!FromSave()) return false; }
			else Game->Restart();
			if (const FString Name = Text(Part(Job, TEXT("state")), TEXT("car")); !Name.IsEmpty() && Car->Model().Name != FName(*Name)) Note(Name + TEXT(" isn't in the game's code yet, so this was the ") + Car->Model().Name.ToString());
			Player = W->SpawnActor<ARoundTest>(); Player->Begin(Text(Job, TEXT("style")).IsEmpty() ? FString(TEXT("mixed")) : Text(Job, TEXT("style"))); Player->Round = Game; Player->Car = Car;
			Tricks.Start(Seed);
			Player->Index = 0; Player->StartRound(); Become(Part(Job, TEXT("player"))); Game->Loot()->Decide = [this](const TArray<FOffer>& Offers) { return Pick(Offers); };
			bFlipJumps = Yes(Job, TEXT("flip_jumps"));
			if (const FString ThumbMode = Text(Job, TEXT("thumbs")); !ThumbMode.IsEmpty() && ThumbMode != TEXT("off"))
			{
				FThumbProfile Prof = FThumbProfile::Preset(ThumbMode);
				if (const FJson Cfg = Part(Job, TEXT("thumb_cfg")))
				{
					Prof.ReactionSec = float(Num(Cfg, TEXT("reaction_sec"), Prof.ReactionSec));
					Prof.SteerNoisePx = float(Num(Cfg, TEXT("steer_noise_px"), Prof.SteerNoisePx));
					Prof.SteerAngleDeg = float(Num(Cfg, TEXT("steer_angle_deg"), Prof.SteerAngleDeg));
					Prof.SlideSpeedPx = float(Num(Cfg, TEXT("slide_speed_px"), Prof.SlideSpeedPx));
					Prof.LiftRate = float(Num(Cfg, TEXT("lift_rate"), Prof.LiftRate));
					Prof.LiftSec = float(Num(Cfg, TEXT("lift_sec"), Prof.LiftSec));
					Prof.SlideOffProb = float(Num(Cfg, TEXT("slide_off_prob"), Prof.SlideOffProb));
					Prof.RelandErrPx = float(Num(Cfg, TEXT("reland_err_px"), Prof.RelandErrPx));
					Prof.BtnSwitchSec = float(Num(Cfg, TEXT("btn_switch_sec"), Prof.BtnSwitchSec));
					Prof.BtnMissProb = float(Num(Cfg, TEXT("btn_miss_prob"), Prof.BtnMissProb));
					Prof.FlipReactExtraSec = float(Num(Cfg, TEXT("flip_react_extra_sec"), Prof.FlipReactExtraSec));
				}
				Thumb.Init(Seed, Prof, const_cast<ARoundController*>(C));
				Car->bAutoDrive = false;
			}
			if (Car && Car->Hull)
			{
				Car->Hull->OnComponentHit.L.push_back({ Car, Car, [this](UPrimitiveComponent*, AActor* Other, UPrimitiveComponent*, FVector, const FHitResult&)
				{
					if (const ATowerActor* HitTower = Cast<ATowerActor>(Other))
					{
						const double NowSec = Game ? Game->News.RoundSeconds : 0.0;
						double& Last = LastTowerHit.FindOrAdd(HitTower, -10.0);
						if (NowSec - Last >= 0.5)
						{
							Last = NowSec;
							++TowerHits;
							if (HitTower->Info && HitTower->Info->Name == "RampTower") ++RampTowerContacts;
							else ++NonRampTowerHits;
						}
					}
				} });
			}
			bNoLoot = Yes(Job, TEXT("no_loot"));
			if (bNoLoot) Game->Loot()->Clear();
			for (const auto& X : Parts(Job, TEXT("first"))) Do(X->AsObject());
			// No car is without a weapon in the game: a start file with an empty list gets the car's own at level 1 (RoundSave.cpp). So the same here,
			// or the real game does damage that this side doesn't have. A standing car that should do none carries FireTrail, which only burns while boosting.
			// "drop: SquirtGun, none instead" keeps a car bare, for scenes that measure something else and never go to the real game.
			if (FLoadout& Load = Game->Weapons->Load; Load.Weapons.IsEmpty() && !bBare)
			{
				Load.Give(Game->CarInfo.StartingWeapon, 1); Game->Weapons->Refresh();
				Note(TEXT("the car had no weapon, so it has its own again at level 1, as in the real game: ") + Game->CarInfo.StartingWeapon.ToString());
			}
			for (const auto& X : Parts(Job, TEXT("then"))) Plan.push_back({ X->AsObject() });
			Every = Num(Job, TEXT("film"), 0); Cleared = Game->Wave(); return true;
		}
		/** Throws Grandpa (slot 0) or Goat (slot 1) through the game's own AItemThrower once per wave when crowds are in range. */
		void ThrowItems(float Dt)
		{
			AItemThrower* T = Game->Items();
			if (!T || (!UseItem[0] && !UseItem[1])) return;
			static const FKey Keys[AItemThrower::Slots] = { EKeys::Q, EKeys::E };
			if (T->IsHeld())
			{
				const int32 Slot = T->HeldSlot();
				if (!UseItem[Slot] || Game->Phase != ERoundPhase::Fighting || !T->MayThrow()) { T->Cancel(); ItemHold = 0.f; return; }
				ItemHold += Dt;
				T->Aim(FVector2f::ZeroVector, Dt);
				if (!T->IsAiming()) return;
				if (Slot == 0)
				{
					const bool bCrowd = T->PeopleNear(T->Spot(), AItemThrower::RingOf(0)) >= AItemThrower::SleepsBelow;
					if (!bCrowd && ItemHold < 1.5f) return;
					if (!bCrowd)
					{
						bool bUrgent = false;
						for (const FSurfer& S : Game->Surfers->Surfers) if (!S.bDead && !S.bOurs && S.Left < 28.f) { bUrgent = true; break; }
						if (!bUrgent) { T->Cancel(); ItemHold = 0.f; return; }
					}
				}
				T->Release(Slot, Keys[Slot]);
				ItemHold = 0.f;
				return;
			}
			if (Game->Phase != ERoundPhase::Fighting || !T->MayThrow()) return;
			const FVector C = Car->GetActorLocation();
			const FVector2f CarFlat(C.X, C.Y);
			for (int32 Slot = 0; Slot < AItemThrower::Slots; ++Slot)
			{
				if (!UseItem[Slot] || T->Left(Slot) <= 0) continue;
				bool bWant = false;
				if (Slot == 0)
				{
					int32 NearCar = 0, Urgent = 0;
					for (const FSurfer& S : Game->Surfers->Surfers)
					{
						if (S.bDead || S.bOurs) continue;
						if (FVector2f::DistSquared(S.Flat(), CarFlat) < FMath::Square(2800.f)) ++NearCar;
						if (S.Left < 40.f) ++Urgent;
					}
					bWant = NearCar >= AItemThrower::SleepsBelow || (Urgent > 0 && Game->Surfers->Alive() >= AItemThrower::SleepsBelow);
				}
				else
				{
					int32 Ground = 0; float Closest = MAX_flt;
					for (const FSurfer& S : Game->Surfers->Surfers)
					{
						if (S.bDead || S.bOurs || S.bUnder || S.Info->bHuntsCar || S.Info->bFlies) continue;
						++Ground; Closest = FMath::Min(Closest, S.Left);
					}
					bWant = Ground >= 4 && Closest < 180.f;
				}
				if (bWant) { T->Press(Slot, Keys[Slot]); ItemHold = 0.f; break; }
			}
		}
		FBossWatch Bosses; FSpecialWatch Specials; FSurpriseWatch Surprised;
		double FightingSeconds = 0, BoostSeconds = 0;
		/** How thick the crowd stands and how much of it is where the player is, for each wave: samples, the sum and the most of the fullest 10 m square away from the tank,
		    the sum and the most within 40 m of the car, samples with more than 50 there, the sum of those in front of the car within 90 m, everybody, and how many squares held more than 80. */
		std::map<int32, std::array<double, 15>> Dense;
		double NextDense = 0, PileAt = 0, NextLadder = 0;
		FList Piles;
		void SeeCrowd()
		{
			if (Game->News.RoundSeconds < NextDense) return;
			NextDense = Game->News.RoundSeconds + 1.0;
			std::map<std::pair<int32, int32>, int32> Cells;
			const FVector2f C(Car->GetActorLocation().X, Car->GetActorLocation().Y), F(Car->GetActorForwardVector().X, Car->GetActorForwardVector().Y);
			int32 All = 0, Near = 0, Seen = 0, Top = 0, TopShore = 0, TopLand = 0;
			std::pair<int32, int32> Where{ 0, 0 };
			for (const FSurfer& S : Game->Surfers->Surfers)
			{
				if (S.bDead || S.bOurs) continue;
				++All;
				const FVector2f P = S.Flat(), To = P - C;
				const float Far = To.Size();
				Near += Far < 4000.f; Seen += Far < 9000.f && FVector2f::DotProduct(To, F) > .7f * Far;
				if (FVector2f::Distance(P, Game->Map().Tank) > 3000.f)
				{
					const std::pair<int32, int32> Cell{ FMath::FloorToInt(P.X / 1000.f), FMath::FloorToInt(P.Y / 1000.f) };
					if (const int32 N = ++Cells[Cell]; N > Top) { Top = N; Where = Cell; }
				}
			}
			// Right at a landing and everywhere else, by the middle of the square.
			for (const auto& [Cell, N] : Cells)
			{
				const FVector2f Mid(Cell.first * 1000.f + 500.f, Cell.second * 1000.f + 500.f);
				bool bShore = false;
				for (const FRoad& R : Game->Map().Roads) bShore |= FVector2f::Distance(R.At(0.f), Mid) < 2500.f;
				(bShore ? TopShore : TopLand) = FMath::Max(bShore ? TopShore : TopLand, N);
			}
			// A real pile says where it is and what holds it together.
			if (Top > 150 && Piles.Num() < 12 && Game->News.RoundSeconds > PileAt)
			{
				PileAt = Game->News.RoundSeconds + 20.0;
				std::map<std::string, int32> Why;
				double Left = 0, Along = 0, High = 0, Long = 0, Up = 0;
				for (const FSurfer& S : Game->Surfers->Surfers) if (!S.bDead && !S.bOurs && FMath::FloorToInt(S.Pos.X / 1000.f) == Where.first && FMath::FloorToInt(S.Pos.Y / 1000.f) == Where.second)
				{
					const double Now = Game->Surfers->Clock();
					Left += S.Left; Along += S.Along; High += (S.Pos.Z - Game->Surfers->Ground(S.Flat(), S.Pos.Z)) / 100.0; Long += S.MoodTime; Up += S.Vel.Z / 100.0;
					if (const ATowerActor* T = S.HeldBy != INDEX_NONE ? Game->Tower(S.HeldBy) : nullptr) ++Why["held by " + ToUtf8(*T->Info->Name.ToString())];
					++Why["mood " + std::to_string(int32(S.Mood))]; ++Why[ToUtf8(*S.Info->Name.ToString())];
					if (Now < S.StopUntil) ++Why["stopped"]; if (Now < S.SlowUntil) ++Why["slowed"]; if (S.Lure) ++Why["lured"]; if (S.Gate >= 0) ++Why["gate"];
				}
				const FJson O = MakeShared<FJsonObject>();
				O->SetNumberField(TEXT("wave"), Game->Wave()); O->SetNumberField(TEXT("n"), Top); O->SetNumberField(TEXT("x"), Where.first * 10); O->SetNumberField(TEXT("y"), -Where.second * 10); O->SetNumberField(TEXT("left"), R1(Left / Top)); O->SetNumberField(TEXT("along"), R1(Along / Top)); O->SetNumberField(TEXT("over ground"), R1(High / Top)); O->SetNumberField(TEXT("mood seconds"), R1(Long / Top)); O->SetNumberField(TEXT("up"), R1(Up / Top));
				for (const auto& X : Why) O->SetNumberField(FString(X.first.c_str()), X.second);
				// A pile high over the ground is what a Tsunami carries. The heights of three of them tell that from a mistake.
				if (High / Top > 3.0)
				{
					FList Heights; int32 Told = 0;
					for (const FSurfer& S : Game->Surfers->Surfers) if (Told < 3 && !S.bDead && !S.bOurs && FMath::FloorToInt(S.Pos.X / 1000.f) == Where.first && FMath::FloorToInt(S.Pos.Y / 1000.f) == Where.second)
					{
						++Told;
						FList L; for (const double V : { double(S.Mood), S.Pos.Z, double(Game->Surfers->Ground(S.Flat(), S.Pos.Z)), double(Game->Surfers->Ground(S.Flat(), S.Pos.Z + 50.f)), double(Game->Surfers->RoadGround(S.Road, S.Along, S.Off)), double(Game->Surfers->Grid.HeightAt(S.Flat())), double(Game->Surfers->Grid.CanWalk(S.Flat())), double(S.Along), double(S.Off) }) L.Add(MakeShared<FJsonValueNumber>(R1(V)));
						Heights.Add(MakeShared<FJsonValueArray>(L));
					}
					O->SetArrayField(TEXT("mood z ground ground+50 road grid walk along off"), Heights);
				}
				Piles.Add(MakeShared<FJsonValueObject>(O));
			}
			std::array<double, 15>& D = Dense.try_emplace(Game->Wave(), std::array<double, 15>{}).first->second;
			D[0] += 1; D[1] += Top; D[2] = FMath::Max(D[2], double(Top)); D[3] += Near; D[4] = FMath::Max(D[4], double(Near)); D[5] += Near > 50; D[6] += Seen; D[7] += All; D[8] += Top > 80; D[9] += TopShore; D[10] = FMath::Max(D[10], double(TopShore)); D[11] += TopShore > 120; D[12] = FMath::Max(D[12], double(TopLand)); D[13] += TopLand > 80; D[14] += Near > 15;
		}
		std::map<int32, int32> WeaponLevels;
		/** At the end of each wave: chests opened, weapons, their levels, merged ones, effects, their levels, what could still get better with the places open by then, and with all of them, and chests that found nothing. */
		std::map<int32, std::array<int32, 9>> Ladder;
		void Watch(float Dt)
		{
			if (bNoLoot) { Game->Loot()->Plan.Reset(); Game->Loot()->Boxes.Reset(); }
			if (bFlipJumps && Car && Car->GetState().GroundedWheels == 0 && Car->GetState().AirTime > 0.12f && Car->FlipTimeLeft() > 0.65f) Car->AutoInput.Throttle = 1.f;
			if (Thumb.bActive)
			{
				Car->bAutoDrive = false;
				ARoundController* Ctrl = Cast<ARoundController>(FStage::World ? FStage::World->GetFirstPlayerController() : nullptr);
				Thumb.Step(Dt, Game->News.RoundSeconds, Car->AutoInput, Ctrl, Game, Car, UseItem);
			}
			else { ThrowItems(Dt); Tricks.Step(*Game, *Car, *Player, Dt); }
			if (Car)
			{
				WaterFalls = FMath::Max(WaterFalls, Car->Dips);
				if (Car->Troubles.Num() < SeenTroubles) SeenTroubles = Car->Troubles.Num();
				for (; SeenTroubles < Car->Troubles.Num(); ++SeenTroubles)
				{
					const FString& Tr = Car->Troubles[SeenTroubles];
					if (Tr.StartsWith(TEXT("left the map"))) ++OutOfMapCount;
					else if (Tr.StartsWith(TEXT("stuck")) || Tr.StartsWith(TEXT("on its roof"))) ++StuckRecoveries;
				}
				const FBuggyState& Bs = Car->GetState();
				if (Bs.GroundedWheels == 0)
				{
					bInAirJump = true;
					MaxAirThisJump = FMath::Max(MaxAirThisJump, Bs.AirTime);
					if (Bs.AirTime > 0.12f && FMath::Abs(Car->Used.Throttle) >= 0.35f) bFlippedThisJump = true;
				}
				else if (bInAirJump)
				{
					if (MaxAirThisJump > 0.35f) ++AirJumps;
					if (MaxAirThisJump >= 1.2f) ++BigAirJumps;
					if (bFlippedThisJump && MaxAirThisJump >= 1.0f) ++FlipsAttempted;
					bInAirJump = false; bFlippedThisJump = false; MaxAirThisJump = 0.f;
				}
			}
			if (Player)
			{
				if (Player->RampSide != 0 && PrevRampSide == 0) { ++RampAttempts; RampJumpsAtStart = FKicker::Jumps; }
				else if (Player->RampSide == 0 && PrevRampSide != 0 && FKicker::Jumps == RampJumpsAtStart) ++RampMisses;
				PrevRampSide = Player->RampSide;
			}
			const bool bFights = Game->Phase == ERoundPhase::Fighting, bReady = Game->Phase == ERoundPhase::Ready; LeastCar = FMath::Min(LeastCar, Game->Health / FMath::Max(Game->MaxHealth, 1.f));
			Shop(); if (Game->Wave() > 0) Stood[Game->Wave()] = Count();
			if (bFights)
			{
				SeeCrowd();
				FightingSeconds += Dt;
				if (Car->GetState().bBoosting) BoostSeconds += Dt;
				int32 LevelsNow = 0;
				for (const FCarried& C : Game->Weapons->Load.Weapons) LevelsNow += C.Level;
				WeaponLevels[Game->Wave()] = LevelsNow;
				if (Game->News.RoundSeconds >= NextLadder)
				{
					NextLadder = Game->News.RoundSeconds + 0.5;
					const FLoadout& L = Game->Weapons->Load; int32 Supers = 0, Effects = 0;
					for (const FCarried& C : L.Weapons) { const FWeaponInfo* W = L.Weapon(C.Name); Supers += W && W->bSuper; }
					for (const FCarried& C : L.Effects) Effects += C.Level;
					Ladder[Game->Wave()] = { Game->Loot()->Opened, L.Weapons.Num(), LevelsNow, Supers, L.Effects.Num(), Effects, L.Possible(FLoadout::WeaponsBy(Game->Wave())).Num(), L.Possible(6).Num(), Game->Loot()->FullOnes };
				}
			}
			Bosses.See(Game, Game->Surfers, Dt); Specials.See(Game->Surfers, Car, Dt); Surprised.See(Game);
			if (!PlanWeapons && Player->SavedSite != SiteWas)
			{
				// A beginner puts some towers anywhere at all, far from every road.
				if (Player->SavedSite != INDEX_NONE && Player->Dice.FRand() < Careless) { TArray<int32> Free; for (int32 i = 0; i < Game->Roads.OwnSites; ++i) if (!Game->TowerAt(i) && Game->Fits(i, Player->SavedType)) Free.Add(i); if (Free.Num()) Player->SavedSite = Free[Player->Dice.RandRange(0, Free.Num() - 1)]; }
				SiteWas = Player->SavedSite;
			}
			for (FDo& D : Plan)
			{
				if (D.bDone) continue; const int32 Wave = int32(Num(D.What, TEXT("wave"), 0)); const double Sec = Num(D.What, TEXT("second"), 0);
				const bool bNow = !Wave ? Game->News.RoundSeconds >= Sec : Sec < 0 || Yes(D.What, TEXT("before")) ? bReady && Game->Wave() == Wave - 1 : (bFights && Game->Wave() == Wave && WaveSeconds() >= Sec) || Game->Wave() > Wave;
				if (bNow) { D.bDone = true; Do(D.What); }
			}
			if (Game->News.RoundSeconds >= NextFall) { NextFall = Game->News.RoundSeconds + 1.0 / 15.0; ++Look; SeeWhoFell(); }
			if (Place == TEXT("smart") && bFights && Game->News.RoundSeconds >= NextSeen) { NextSeen = Game->News.RoundSeconds + 2.0; for (const FSurfer& S : Game->Surfers->Surfers) if (!S.bDead && !S.bOurs && !S.Info->bFlies) { SeenAt.FindOrAdd(FIntPoint(FMath::RoundToInt(S.Pos.X / 600), FMath::RoundToInt(S.Pos.Y / 600))) += FMath::Pow(1.5f - FMath::Min(S.Left, 300.f) / 300.f, 4.f); ++SeenSum; } }
			if (bFights) for (const FSurfer& S : Game->Surfers->Surfers)
			{
				if (S.bDead || S.bOurs) continue;
				if (S.Info && S.Info->bBoss)
				{
					if (S.Kind == 0) AssetMiss(FString(TEXT("boss-kind:")) + S.Info->Name.ToString(), FString::Printf(TEXT("boss '%s' has Kind=0 (MoveBoss disabled; crowd.json missing entry)"), *S.Info->Name.ToString()));
					else if (Game->Surfers->ClipSeconds(S, ESurferClip::Attack) <= 0.f) AssetMiss(FString(TEXT("boss-clip:")) + S.Info->Name.ToString(), FString::Printf(TEXT("boss '%s' has Attack clip length 0 (MoveSmash cancelled)"), *S.Info->Name.ToString()));
				}
				if (S.Left < 18.f && !Near.Contains(S.Id)) { Near.Add(S.Id); ++Reached[Game->Wave()][ToUtf8(*FString::Printf(TEXT("road %d %s"), S.Road + 1, *S.Info->Name.ToString()))]; }
			}
			if (Every > 0 && Game->News.RoundSeconds >= NextFrame) { NextFrame = Game->News.RoundSeconds + Every; Film(); }
		}
		void Beaten(const FSurfer& S, const FDamageFrom& From) { const int32 Who = !From.Item.IsNone() ? -3 : From.IsCar() ? (From.Weapon == "Ram" ? -2 : -1) : From.Tower; ++Beat[{ Game->Wave(), S.Road }][Who]; if (Who == -1 || Who == -2) ++CarBeat.FindOrAdd(From.Weapon); }
		/** How far everybody got, in tenths of their road from the sea to the tank. */
		void SeeWhoFell()
		{
			for (const FSurfer& S : Game->Surfers->Surfers) if (!S.bDead && !S.bOurs) { Walkers[S.Id] = { S.Road, S.Left, Look }; float& Whole = Longest[S.Road]; Whole = FMath::Max(Whole, S.Left); }
			for (auto It = Walkers.begin(); It != Walkers.end();)
			{
				if (It->second.Seen == Look) { ++It; continue; }
				++Fell[Game->Wave()][FMath::Clamp(int32(10 * (1 - It->second.Left / FMath::Max(Longest[It->second.Road], 1.f))), 0, 9)];
				It = Walkers.erase(It);
			}
		}
		void Film()
		{
			const auto Row = [](std::initializer_list<double> V) { FList L; for (const double X : V) L.Add(MakeShared<FJsonValueNumber>(X)); return MakeShared<FJsonValueArray>(L); };
			const FJson F = MakeShared<FJsonObject>(); const FVector At = Car->GetActorLocation(); F->SetNumberField(TEXT("t"), R1(Game->News.RoundSeconds)); F->SetNumberField(TEXT("wave"), Game->Wave()); F->SetNumberField(TEXT("tank"), R1(Game->TankShare() * 100)); F->SetNumberField(TEXT("xp"), Game->Xp); F->SetNumberField(TEXT("kills"), Game->News.Kills);
			F->SetField(TEXT("car"), Row({ R1(At.X / 100), R1(-At.Y / 100), std::round(-Car->GetActorRotation().Yaw), R1(Car->GetState().Velocity.Size() / 100), std::round(Game->Health) }));
			FList Who, Stand; for (const FSurfer& S : Game->Surfers->Surfers) if (!S.bDead) { FList L; L.Add(MakeShared<FJsonValueString>(S.Info->Name.ToString())); L.Append({ MakeShared<FJsonValueNumber>(R1(S.Pos.X / 100)), MakeShared<FJsonValueNumber>(R1(-S.Pos.Y / 100)), MakeShared<FJsonValueNumber>(std::round(S.Health / S.MaxHealth * 100)) }); Who.Add(MakeShared<FJsonValueArray>(L)); }
			for (const ATowerActor* T : Game->Towers) { FList L; L.Add(MakeShared<FJsonValueString>(T->Info->Name.ToString())); const FVector P = T->GetActorLocation(); for (const double V : { R1(P.X / 100), R1(-P.Y / 100), double(T->Tier[0]), double(T->Tier[1]), T->IsKnockedOut() ? 0. : 1. }) L.Add(MakeShared<FJsonValueNumber>(V)); Stand.Add(MakeShared<FJsonValueArray>(L)); }
			F->SetArrayField(TEXT("surfers"), Who); F->SetArrayField(TEXT("towers"), Stand); Frames.Add(MakeShared<FJsonValueObject>(F));
		}
		/** Switches off what only the eye would miss: puffs, the shoreline's foam, birds and leaves. */
		void Blind()
		{
			for (TActorIterator<AActor> It(FStage::World); It; ++It)
			{
				if (ASea* Sea = Cast<ASea>(*It)) Sea->FloorMap = nullptr; if (It->IsA<ALeaves>() || It->IsA<ABirds>()) It->SetActorTickEnabled(false);
				TArray<UPuffField*> Puffs; It->GetComponents(Puffs); for (UPuffField* P : Puffs) P->SetComponentTickEnabled(false);
			}
		}
		/** Whether the scenario is over, and how. */
		FString Over() const
		{
			const int32 Last = int32(Num(Job, TEXT("last_wave"), 0)); const double Most = Num(Job, TEXT("seconds"), 0);
			if (Last > 0 && Game->Phase == ERoundPhase::Ready && Game->Wave() >= Last) return TEXT("won"); if (Most > 0 && Game->News.RoundSeconds >= Most) return TEXT("time is up"); return FString();
		}

		void SampleChecksum(int32 Step)
		{
			FStateHash Core, CarH, SurfH, TowH, LoadH, RngH, All;
			Core.Add(Game->News.RoundSeconds);
			Core.Add(int32(Game->Phase)); Core.Add(Game->Wave()); Core.Add(Game->Xp);
			Core.Add(Game->TankHealth); Core.Add(Game->Health); Core.Add(Game->MaxHealth);
			Core.Add(Game->News.Kills); Core.Add(Game->News.CarDamage); Core.Add(Game->News.TowerDamage);
			Core.Add(Game->News.TankLost); Core.Add(Game->News.CarLost);
			if (Car)
			{
				const FBuggyState& St = Car->GetState();
				CarH.Add(Car->GetActorLocation()); CarH.Add(Car->GetActorRotation());
				CarH.Add(St.Velocity); CarH.Add(St.Boost); CarH.Add(St.bDrifting); CarH.Add(St.GroundedWheels);
			}
			if (Game->Surfers)
			{
				SurfH.Add(Game->Surfers->Clock()); SurfH.Add(Game->Surfers->Surfers.Num());
				for (const FSurfer& S : Game->Surfers->Surfers)
				{
					if (S.bDead) continue;
					SurfH.Add(S.Id); SurfH.Add(S.Info ? S.Info->Name : NAME_None); SurfH.Add(S.Road);
					SurfH.Add(int32(S.Mood)); SurfH.Add(S.Pos); SurfH.Add(S.Health); SurfH.Add(S.Left);
				}
			}
			TowH.Add(Game->Towers.Num());
			for (const ATowerActor* T : Game->Towers)
			{
				if (!T) continue;
				TowH.Add(T->Info ? T->Info->Name : NAME_None); TowH.Add(T->Site ? T->Site->Id : -1);
				TowH.Add(T->Tier[0]); TowH.Add(T->Tier[1]); TowH.Add(T->Health);
				TowH.Add(T->Earned); TowH.Add(T->Bar); TowH.Add(T->Cooldown); TowH.Add(T->Rate); TowH.Add(T->Reach);
			}
			if (Game->Weapons)
			{
				const FLoadout& L = Game->Weapons->Load;
				LoadH.Add(L.Weapons.Num());
				for (const FCarried& C : L.Weapons) { LoadH.Add(C.Name); LoadH.Add(C.Level); LoadH.Add(C.bEvolved); }
				LoadH.Add(L.Effects.Num());
				for (const FCarried& C : L.Effects) { LoadH.Add(C.Name); LoadH.Add(C.Level); }
			}
			if (Game->Loot())
			{
				LoadH.Add(Game->Loot()->Boxes.Num());
				for (const FChest& B : Game->Loot()->Boxes) { LoadH.Add(B.At); LoadH.Add(B.Until); }
			}
			RngH.Add(Game->Dice.GetCurrentSeed());
			RngH.Add(Game->Chests ? Game->Chests->Dice.GetCurrentSeed() : 0);
			RngH.Add(Player ? Player->Dice.GetCurrentSeed() : 0);
			RngH.Add(RandomState_());
			All.Add(Core.H); All.Add(CarH.H); All.Add(SurfH.H); All.Add(TowH.H); All.Add(LoadH.H); All.Add(RngH.H);
			FList Row; Row.Add(MakeShared<FJsonValueNumber>(Step)); Row.Add(MakeShared<FJsonValueString>(All.Hex()));
			if (bChecksumDetail)
			{
				Row.Add(MakeShared<FJsonValueString>(Core.Hex())); Row.Add(MakeShared<FJsonValueString>(CarH.Hex()));
				Row.Add(MakeShared<FJsonValueString>(SurfH.Hex())); Row.Add(MakeShared<FJsonValueString>(TowH.Hex()));
				Row.Add(MakeShared<FJsonValueString>(LoadH.Hex())); Row.Add(MakeShared<FJsonValueString>(RngH.Hex()));
			}
			Checksums.Add(MakeShared<FJsonValueArray>(Row));
		}

		int Play(const std::string& Out)
		{
			++Gen;
			bJourney = Yes(Job, TEXT("journey"));
			const double Start = RealClock(); UWorld* W = FStage::World; const bool bBegan = Begin(); const FString Saved = FString(FHarnessFiles::Saved.c_str()); bool bEndless = Yes(Job, TEXT("endless")), bStopped = false; const double Limit = Num(Job, TEXT("real_seconds"), 300);
			if (bBegan && Yes(Job, TEXT("moments"))) Photo(TEXT("start"));
			const char* EnvCk = std::getenv("HARNESS_CHECKSUM");
			ChecksumEvery = std::max(0, int32(Num(Job, TEXT("checksum"), EnvCk ? std::atoi(EnvCk) : 0)));
			const char* EnvDet = std::getenv("HARNESS_CHECKSUM_DETAIL");
			bChecksumDetail = EnvDet && *EnvDet && std::string(EnvDet) != "0";
			StepNo = 0;
			if (bBegan && ChecksumEvery > 0) SampleChecksum(0);
			FString Broke; double Frozen = 0; bFast = Yes(Job, TEXT("fast")); const int32 Steps = FMath::Clamp(int32(Num(Job, TEXT("steps"), bFast ? 4 : 2)), 1, 6); if (bBegan && bFast) Blind();
			const char* EnvFps = std::getenv("HARNESS_FPS");
			const double Fps = Num(Job, TEXT("fps"), EnvFps ? std::atof(EnvFps) : 0.0);
			const double BaseDt = Fps > 0 ? 1.0 / Fps : Steps * 0.008333;
			const char* EnvFrames = std::getenv("HARNESS_FRAMES");
			const FString JobFrames = Text(Job, TEXT("frames"));
			const std::string FrameSpec = !JobFrames.IsEmpty() ? ToUtf8(*JobFrames) : (EnvFrames ? std::string(EnvFrames) : std::string());
			FStepCost Cost(Out);
			FFrameClock FrameClock;
			FrameClock.Setup(BaseDt, FrameSpec, uint64_t(Seed));
			if (FrameClock.bUnclamped && W->GetWorldSettings()) W->GetWorldSettings()->MaxUndilatedFrameTime = 1e6f;
			while (bBegan && !FStage::bQuit)
			{
				const float Dt = FrameClock.Next(W->TimeSeconds);
				const double Was = W->TimeSeconds;
				Cost.Begin();
				W->Step(Dt);
				if (FStage::bQuit) break;
				Cost.End(StepNo + 1, *Game, FPhonePace::IsBetween());
				if (!FPhonePace::IsBetween()) Watch(FPhonePace::IsPacing() ? FPhonePace::StepDt() : W->DeltaTimeSeconds);
				++StepNo;
				if (ChecksumEvery > 0 && StepNo % ChecksumEvery == 0) SampleChecksum(StepNo);
				if (bJourney) Menus(W->DeltaTimeSeconds);
				if (bEndless && Game->Phase == ERoundPhase::Won) { Game->KeepGoing(); }
				if (!bStopped) if (const FString Why = Over(); !Why.IsEmpty()) { bStopped = true; if (Player->bPlaying) Player->EndRound(*Why); }
				Frozen = W->TimeSeconds > Was ? 0 : Frozen + W->DeltaTimeSeconds; if (Frozen > 120) { Broke = TEXT("the world stands still for good"); break; } if (RealClock() - Start > Limit) { Broke = TEXT("took too long to work out"); break; }
			}
			if (bBegan && ChecksumEvery > 0 && (StepNo == 0 || StepNo % ChecksumEvery != 0)) SampleChecksum(StepNo);
			const TSharedRef<FJsonObject> All = MakeShared<FJsonObject>(); All->SetNumberField(TEXT("seed"), Seed); All->SetStringField(TEXT("variant"), Text(Job, TEXT("name")));
			if (!Broke.IsEmpty() && Player->bPlaying) Player->EndRound(*Broke);
			if (bBegan && Player->Report.Num()) for (const auto& X : Player->Report.Last()->AsObject()->Values) All->SetField(X.Key, X.Value);
			else All->SetStringField(TEXT("result"), TEXT("couldn't start"));
			if (bBegan)
			{
				All->SetNumberField(TEXT("enemy_drops"), Game->Loot()->EnemyDrops);
				All->SetNumberField(TEXT("marked_drops"), Game->Loot()->MarkedDrops);
				All->SetNumberField(TEXT("map_drops"), Game->Loot()->MapDrops);
				if (const ASurprises* Odd = ASurprises::Of(Game)) { FList L; for (const double V : { double(Odd->Little.Came), double(Odd->Little.Taken), double(Odd->Little.Stars), double(Odd->Little.Pulled) }) L.Add(MakeShared<FJsonValueNumber>(R1(V))); All->SetArrayField(TEXT("little"), L); }
				All->SetNumberField(TEXT("fight_seconds"), FightingSeconds);
				All->SetNumberField(TEXT("boost_seconds"), BoostSeconds);
				if (Tricks.bOn) { All->SetStringField(TEXT("trick"), Game->Trick.Kind.ToString()); All->SetNumberField(TEXT("tricks_used"), Tricks.Pressed); All->SetNumberField(TEXT("tricks_refused"), Tricks.Refused); All->SetNumberField(TEXT("trick_waits"), R1(Tricks.ReadySeconds)); All->SetNumberField(TEXT("trick_on"), R1(Tricks.OnSeconds)); }
				FJson LevelsByWave = MakeShared<FJsonObject>();
				for (const auto& X : WeaponLevels) LevelsByWave->SetNumberField(FString::FromInt(X.first), X.second);
				All->SetObjectField(TEXT("weapon_levels"), LevelsByWave);
				{ FList L; for (const auto& X : Ladder) { FList Row; Row.Add(MakeShared<FJsonValueNumber>(X.first)); for (const int32 V : X.second) Row.Add(MakeShared<FJsonValueNumber>(V)); L.Add(MakeShared<FJsonValueArray>(Row)); } All->SetArrayField(TEXT("ladder"), L); }
				{ FList L; for (const auto& X : Dense) { FList Row; Row.Add(MakeShared<FJsonValueNumber>(X.first)); for (const double V : X.second) Row.Add(MakeShared<FJsonValueNumber>(R1(V))); L.Add(MakeShared<FJsonValueArray>(Row)); } All->SetArrayField(TEXT("dense"), L); All->SetArrayField(TEXT("piles"), Piles); }
				FList Rows; for (const auto& X : Stood) { FList L; L.Add(MakeShared<FJsonValueNumber>(X.first)); for (const int32 V : X.second) L.Add(MakeShared<FJsonValueNumber>(V)); Rows.Add(MakeShared<FJsonValueArray>(L)); } All->SetArrayField(TEXT("stood"), Rows);
				Rows.Reset(); for (const auto& X : Beat) { const FJson O = MakeShared<FJsonObject>(), By = MakeShared<FJsonObject>(); O->SetNumberField(TEXT("wave"), X.first.first); O->SetNumberField(TEXT("road"), X.first.second + 1); for (const auto& Y : X.second) By->SetNumberField(Y.first == -1 ? FString(TEXT("car")) : Y.first == -2 ? FString(TEXT("ram")) : Y.first == -3 ? FString(TEXT("item")) : FString::FromInt(Y.first + 1), Y.second); O->SetObjectField(TEXT("by"), By); Rows.Add(MakeShared<FJsonValueObject>(O)); } All->SetArrayField(TEXT("sides"), Rows);
				{ const FJson By = MakeShared<FJsonObject>(); for (const auto& X : CarBeat) By->SetNumberField(X.Key.ToString(), X.Value); All->SetObjectField(TEXT("car_beat"), By); }
				{ FList L; for (const ATowerActor* X : Game->Towers) { const FJson O = MakeShared<FJsonObject>(); O->SetStringField(TEXT("kind"), X->Info->Name.ToString()); O->SetNumberField(TEXT("square"), X->Site->Id); O->SetNumberField(TEXT("earned"), R1(X->Earned)); L.Add(MakeShared<FJsonValueObject>(O)); } All->SetArrayField(TEXT("stands"), L); }
				All->SetNumberField(TEXT("pair_from"), PairFrom); All->SetNumberField(TEXT("merged_in"), MergedIn); if (MergedIn) All->SetStringField(TEXT("merged_into"), MergedInto.ToString());
				All->SetNumberField(TEXT("least_car"), R1(LeastCar * 100)); All->SetNumberField(TEXT("xp_left"), Game->Xp); All->SetNumberField(TEXT("xp_earned"), R1(Game->News.XpEarned)); All->SetNumberField(TEXT("extra_waves"), Game->ExtraCleared());
				if (Game->Items()) { All->SetNumberField(TEXT("items_thrown"), Game->Items()->Thrown); All->SetNumberField(TEXT("item_hits"), Game->News.ItemHits); }
				All->SetNumberField(TEXT("water_falls"), WaterFalls);
				All->SetNumberField(TEXT("out_of_map"), OutOfMapCount);
				All->SetNumberField(TEXT("stuck_recoveries"), StuckRecoveries);
				All->SetNumberField(TEXT("tower_hits"), TowerHits);
				All->SetNumberField(TEXT("non_ramp_tower_hits"), NonRampTowerHits);
				All->SetNumberField(TEXT("ramp_tower_contacts"), RampTowerContacts);
				All->SetNumberField(TEXT("ramp_attempts"), RampAttempts);
				All->SetNumberField(TEXT("ramp_misses"), RampMisses);
				All->SetNumberField(TEXT("air_jumps"), AirJumps);
				All->SetNumberField(TEXT("big_air_jumps"), BigAirJumps);
				All->SetNumberField(TEXT("flips_attempted"), FlipsAttempted);
				if (Thumb.bActive)
				{
					All->SetNumberField(TEXT("thumb_lifts"), Thumb.Lifts);
					All->SetNumberField(TEXT("thumb_slide_offs"), Thumb.SlideOffs);
					All->SetNumberField(TEXT("thumb_reland_misses"), Thumb.RelandMisses);
					All->SetNumberField(TEXT("thumb_btn_misses"), Thumb.BtnMisses);
					All->SetNumberField(TEXT("thumb_btn_switches"), Thumb.BtnSwitches);
					All->SetNumberField(TEXT("thumb_blocked_boost_drift_s"), R1(Thumb.BlockedBoostWhileDriftSec));
					All->SetNumberField(TEXT("thumb_blocked_drive_item_s"), R1(Thumb.BlockedDriveWhileItemSec));
				}
				// What the game's own log wrote about every wave, and what happened in it.
				if (UPlayLog* L = UPlayLog::Get(Game)) { if (L->bInWave) L->EndWave(); L->Flush(); FString S; FList Waves, Events; if (FFileHelper::LoadFileToString(S, *L->File)) { TArray<FString> Lines; S.ParseIntoArrayLines(Lines); for (const FString& X : Lines) if (const FJson O = Parsed(X)) { const FString Kind = Text(O, TEXT("line")); if (Kind == TEXT("event")) Events.Add(MakeShared<FJsonValueObject>(O)); if (Kind == TEXT("wave")) { FJson By = MakeShared<FJsonObject>(); for (const auto& R : Reached[int32(Num(O, TEXT("wave"), 0))]) By->SetNumberField(FString(R.first.c_str()), R.second); O->SetObjectField(TEXT("reached_tank"), By); FList At; for (const int32 N : Fell[int32(Num(O, TEXT("wave"), 0))]) At.Add(MakeShared<FJsonValueNumber>(N)); O->SetArrayField(TEXT("fell_at"), At); Waves.Add(MakeShared<FJsonValueObject>(O)); } } } All->SetArrayField(TEXT("waves"), Waves); All->SetArrayField(TEXT("events"), Events); }
				if (Yes(Job, TEXT("moments")) || Moments.Num()) { TArray<FString> Files; IFileManager::Get().FindFiles(Files, *(Saved / TEXT("RoundTests/shots/*.json")), true, false); Files.Sort(); for (const FString& F : Files) if (const FJson M = FMoments::Read(Saved / TEXT("RoundTests/shots") / F)) Moments.Add(MakeShared<FJsonValueObject>(M)); All->SetArrayField(TEXT("moments"), Moments); }
				if (Bosses.Seen.size()) All->SetArrayField(TEXT("bosses"), Bosses.Json());
				if (Specials.Kinds.size()) All->SetObjectField(TEXT("specials"), Specials.Json());
				if (Surprised.Any()) All->SetObjectField(TEXT("surprises"), Surprised.Json());
				if (Frames.Num()) All->SetArrayField(TEXT("film"), Frames);
				if (Checksums.Num()) All->SetArrayField(TEXT("checksums"), Checksums);
			}
			if (bJourney && Trip && bBegan && !bClosed && !Game->IsOver()) Leave();
			if (bJourney && Trip) { if (const UProfile* Me = Game ? UProfile::Get(Game) : nullptr) { FRoundSave::Get().Finish(); Trip->SetObjectField(TEXT("after"), Facts(*Me)); } All->SetObjectField(TEXT("journey"), Trip); }
			if (bBegan) CheckAssets();
			All->SetArrayField(TEXT("notes"), Notes); All->SetNumberField(TEXT("took"), R1(RealClock() - Start)); return FFileHelper::SaveStringToFile(Written(All), *FString(Out.c_str()), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM) ? 0 : 1;
		}
	};
}

/**
 * A race of a whole playthrough (journey.py). The robot drives it, and for the game it is the player's own race: in the car from the garage, paid into the save, and the first win opens the next map.
 * That is what the game's -RaceTrip does. Its switch only comes after the level is open, because the trip itself starts on the coast and would hand this save a win there.
 */
bool RacePays(UWorld* W)
{
	ARaceDirector* Race = nullptr; for (TActorIterator<ARaceDirector> It(W); It; ++It) { Race = *It; break; } if (!Race) return false;
	FCommandLine::Set(FString(FCommandLine::Get()) + TEXT(" -RaceTrip")); Race->Restart(); return !Race->IsTest();
}
bool RacePaid(UWorld* W) { for (TActorIterator<ARaceDirector> It(W); It; ++It) return It->GetPhase() == ERacePhase::Done && It->GetDoneAge() > 3.f; return true; }

std::string HashRaceWorld(UWorld* W)
{
	if (!W) return std::string();
	ARaceDirector* Race = nullptr;
	for (TActorIterator<ARaceDirector> It(W); It; ++It) { Race = *It; break; }
	if (!Race) return std::string();
	FStateHash H;
	H.Add(Race->GetClock());
	H.Add(int32(Race->GetPhase()));
	const TArray<FRacer>& All = Race->GetRacers();
	H.Add(All.Num());
	for (const FRacer& X : All)
	{
		H.Add(X.Id); H.Add(X.Place); H.Add(X.Spot.S); H.Add(int32(X.Item));
		if (X.Car) { H.Add(X.Car->GetActorLocation()); H.Add(X.Car->GetActorRotation()); H.Add(X.State().Boost); }
		H.Add(X.Pos); H.Add(X.Vel); H.Add(X.Fall); H.Add(X.Down); H.Add(X.bFinished);
		H.Add(X.Brain.Dice.GetCurrentSeed());
	}
	H.Add(Race->Dice.GetCurrentSeed());
	H.Add(RandomState_());
	return ToUtf8(*H.Hex());
}

// The linker sends the game's own calls through here (--wrap in the Makefile), so the harness sees who beat whom without a change to the game.
extern "C" void __real__ZN10ARoundGame12SurferBeatenER7FSurferRK11FDamageFrom(ARoundGame*, FSurfer&, const FDamageFrom&);
extern "C" void __wrap__ZN10ARoundGame12SurferBeatenER7FSurferRK11FDamageFrom(ARoundGame* G, FSurfer& S, const FDamageFrom& From) { if (FRound::Now) FRound::Now->Beaten(S, From); __real__ZN10ARoundGame12SurferBeatenER7FSurferRK11FDamageFrom(G, S, From); }
// Report missing meshes, clips, or sockets when game code queries them instead of letting actions silently skip damage.
extern "C" UStaticMeshComponent* __real__ZN9FTowerAct4CopyE5FName(FTowerAct*, FName);
extern "C" UStaticMeshComponent* __wrap__ZN9FTowerAct4CopyE5FName(FTowerAct* Self, FName Part)
{
	UStaticMeshComponent* Out = __real__ZN9FTowerAct4CopyE5FName(Self, Part);
	if (!Out && !Part.IsNone() && FRound::Now && Self && Self->T.Info)
		FRound::Now->AssetMiss(FString::Printf(TEXT("copy:%s:%s"), *Self->T.Info->Name.ToString(), *Part.ToString()), FString::Printf(TEXT("FTowerAct::Copy('%s') returned null on %s"), *Part.ToString(), *Self->T.Info->Name.ToString()));
	return Out;
}
extern "C" FVector __real__ZNK9FTowerAct4SpotE5FName(const FTowerAct*, FName);
extern "C" FVector __wrap__ZNK9FTowerAct4SpotE5FName(const FTowerAct* Self, FName Name)
{
	if (!Name.IsNone() && FRound::Now && Self && Self->T.Info && Self->Piece(Name) == INDEX_NONE)
		FRound::Now->AssetMiss(FString::Printf(TEXT("spot:%s:%s"), *Self->T.Info->Name.ToString(), *Name.ToString()), FString::Printf(TEXT("FTowerAct::Spot('%s') missing piece on %s"), *Name.ToString(), *Self->T.Info->Name.ToString()));
	return __real__ZNK9FTowerAct4SpotE5FName(Self, Name);
}
extern "C" float __real__ZN10FMergedArt7SecondsE5FNameS0_(FName, FName);
extern "C" float __wrap__ZN10FMergedArt7SecondsE5FNameS0_(FName Model, FName Clip)
{
	const float Out = __real__ZN10FMergedArt7SecondsE5FNameS0_(Model, Clip);
	if (Out <= 0.f && !Model.IsNone() && !Clip.IsNone() && FRound::Now && !FMergedArt::Has(Model))
		FRound::Now->AssetMiss(FString::Printf(TEXT("mclip:%s:%s"), *Model.ToString(), *Clip.ToString()), FString::Printf(TEXT("FMergedArt::Seconds('%s','%s') returned 0 (model missing from merged.json)"), *Model.ToString(), *Clip.ToString()));
	return Out;
}
extern "C" bool __real__ZN10FMergedArt4SpotE5FNameS0_S0_fR10FTransformf(FName, FName, FName, float, FTransform&, float);
extern "C" bool __wrap__ZN10FMergedArt4SpotE5FNameS0_S0_fR10FTransformf(FName Model, FName Name, FName Clip, float Time, FTransform& Out, float Aim)
{
	const bool bOk = __real__ZN10FMergedArt4SpotE5FNameS0_S0_fR10FTransformf(Model, Name, Clip, Time, Out, Aim);
	if (!bOk && !Model.IsNone() && !Name.IsNone() && FRound::Now)
		FRound::Now->AssetMiss(FString::Printf(TEXT("mspot:%s:%s:%s"), *Model.ToString(), *Name.ToString(), *Clip.ToString()), FString::Printf(TEXT("FMergedArt::Spot('%s','%s','%s') missing socket"), *Model.ToString(), *Name.ToString(), *Clip.ToString()));
	return bOk;
}
extern "C" float __real__ZNK8FPropArt7SecondsE5FNameS0_(const FPropArt*, FName, FName);
extern "C" float __wrap__ZNK8FPropArt7SecondsE5FNameS0_(const FPropArt* Self, FName Piece, FName Clip)
{
	const float Out = __real__ZNK8FPropArt7SecondsE5FNameS0_(Self, Piece, Clip);
	if (Out <= 0.f && !Piece.IsNone() && !Clip.IsNone() && FRound::Now && Self && !Self->Has(Piece))
		FRound::Now->AssetMiss(FString::Printf(TEXT("pclip:%s:%s"), *Piece.ToString(), *Clip.ToString()), FString::Printf(TEXT("FPropArt::Seconds('%s','%s') returned 0 (piece missing)"), *Piece.ToString(), *Clip.ToString()));
	return Out;
}
extern "C" FTransform __real__ZNK8FPropArt4SpotE5FNameS0_S0_f(const FPropArt*, FName, FName, FName, float);
extern "C" FTransform __wrap__ZNK8FPropArt4SpotE5FNameS0_S0_f(const FPropArt* Self, FName Piece, FName Name, FName Clip, float Time)
{
	if (!Piece.IsNone() && !Name.IsNone() && FRound::Now && Self && !Self->Has(Piece))
		FRound::Now->AssetMiss(FString::Printf(TEXT("pspot:%s:%s"), *Piece.ToString(), *Name.ToString()), FString::Printf(TEXT("FPropArt::Spot('%s','%s') missing piece"), *Piece.ToString(), *Name.ToString()));
	return __real__ZNK8FPropArt4SpotE5FNameS0_S0_f(Self, Piece, Name, Clip, Time);
}
// Nobody looks at a fast round, so what only draws runs three times a second instead of in every step. It isn't left out, because the game also puts a few things in their place there.
#define SELDOM(Class, Name) \
	extern "C" void __real_##Name(Class*, float); \
	extern "C" void __wrap_##Name(Class* C, float Dt) { static float Waited = 0; static uint64 LastGen = 0; if (LastGen != FRound::Gen) { LastGen = FRound::Gen; Waited = 0; } Waited += Dt; if (FRound::bFast && Waited < 0.33f) return; const float All = Waited; Waited = 0; __real_##Name(C, All); }
extern "C" void __real__ZN10UPuffField3AddERK5FPuff(UPuffField*, const FPuff&); extern "C" void __real__ZN10UPuffField7AdvanceEf(UPuffField*, float);
extern "C" void __wrap__ZN10UPuffField3AddERK5FPuff(UPuffField* C, const FPuff& P) { if (!FRound::bFast) __real__ZN10UPuffField3AddERK5FPuff(C, P); }
extern "C" void __wrap__ZN10UPuffField7AdvanceEf(UPuffField* C, float Dt) { if (!FRound::bFast) __real__ZN10UPuffField7AdvanceEf(C, Dt); }
SELDOM(ACrowd, _ZN6ACrowd4DrawEf)
SELDOM(AArsenal, _ZN8AArsenal4DrawEf)
extern "C" int __llvm_profile_write_file(void) __attribute__((weak));

/** rounds <repo> <maps folder> <job file> <out folder>: the job says map, switches, changed files, seeds and what happens. Prints one line per finished round. */
int PlayJob(const std::string& Repo, const std::string& Maps, const std::string& JobFile, const std::string& Out)
{
	std::string S; if (!FHarnessFiles::Read(JobFile, S)) { std::fprintf(stderr, "no such job: %s\n", JobFile.c_str()); return 2; } const FJson Job = Parsed(FString(FromUtf8(S.data(), S.size()))); if (!Job) { std::fprintf(stderr, "the job isn't valid JSON\n"); return 2; }
	const std::string Work = Out + "/work-" + std::to_string(getpid()) + "/"; FHarnessFiles::Saved = Work + "open/"; std::filesystem::create_directories(FHarnessFiles::Saved); FStage::Wake(Repo); const std::string Data = Repo + "/data"; PutFiles(Data, Part(Job, TEXT("files")));
	if (!FStage::LoadMap(Maps, Text(Job, TEXT("map")))) { std::fprintf(stderr, "the solid ground of %s isn't in %s\n", ToUtf8(*Text(Job, TEXT("map"))).c_str(), Maps.c_str()); return 2; }
	FStage::Open(TEXT(" -RoundTest=mixed -PlayLog -RoundTag=round ") + Text(Job, TEXT("switches")) + (Yes(Job, TEXT("moments")) ? TEXT(" -RoundMoments") : TEXT("")), 1); std::fflush(stdout); std::fflush(stderr);
	std::vector<int32> Seeds; for (const auto& X : Parts(Job, TEXT("seeds"))) Seeds.push_back(int32(X->AsNumber())); const size_t Many = std::max(1, int32(Num(Job, TEXT("workers"), 1)));
	const char* EnvNoFork = std::getenv("HARNESS_NO_FORK");
	const bool bNoFork = EnvNoFork && *EnvNoFork && std::string(EnvNoFork) != "0";
	if (bNoFork)
	{
		int Bad = 0;
		for (const int32 Seed : Seeds)
		{
			FStage::bQuit = false; FStage::QuitCode = 0;
			FHarnessFiles::Saved = Work + std::to_string(Seed) + "/"; std::filesystem::create_directories(FHarnessFiles::Saved);
			const FJson RunJob = Parsed(Written(Job.ToSharedRef()));
			if (const FJson Own = Part(Part(RunJob, TEXT("each")), *FString::FromInt(Seed))) { if (const FJson P = Part(Own, TEXT("player"))) RunJob->SetObjectField(TEXT("player"), P); if (const FString Style = Text(Own, TEXT("style")); !Style.IsEmpty()) RunJob->SetStringField(TEXT("style"), Style); if (const FJson St = Part(RunJob, TEXT("state"))) if (const FJson More = Part(Own, TEXT("state"))) for (const auto& X : More->Values) St->SetField(X.Key, X.Value); }
			FRound R; R.Job = RunJob; R.Data = Data; R.Seed = Seed; FRound::Now = &R;
			const int Code = R.Play(Out + "/" + std::to_string(Seed) + ".json");
			FRound::Now = nullptr;
			std::error_code E; std::filesystem::remove_all(Work + std::to_string(Seed), E);
			const bool bFine = Code == 0; Bad += !bFine;
			std::printf("%d %s\n", Seed, bFine ? "ok" : "crashed"); std::fflush(stdout);
		}
		std::error_code E; std::filesystem::remove_all(Work, E); return Bad ? 1 : 0;
	}
	std::map<pid_t, int32> Runs; size_t Next = 0; int Bad = 0;
	while (Next < Seeds.size() || !Runs.empty())
	{
		while (Next < Seeds.size() && Runs.size() < Many)
		{
			const int32 Seed = Seeds[Next++]; const pid_t P = fork(); if (P < 0) { std::perror("fork"); return 3; }
			if (!P) { FHarnessFiles::Saved = Work + std::to_string(Seed) + "/"; std::filesystem::create_directories(FHarnessFiles::Saved); FRound R; R.Job = Job; R.Data = Data; R.Seed = Seed; FRound::Now = &R;
				// Every seed can have a player and towers of its own, so hundreds of different mixes need the map only once.
				if (const FJson Own = Part(Part(Job, TEXT("each")), *FString::FromInt(Seed))) { if (const FJson P = Part(Own, TEXT("player"))) Job->SetObjectField(TEXT("player"), P); if (const FString Style = Text(Own, TEXT("style")); !Style.IsEmpty()) Job->SetStringField(TEXT("style"), Style); if (const FJson St = Part(Job, TEXT("state"))) if (const FJson More = Part(Own, TEXT("state"))) for (const auto& X : More->Values) St->SetField(X.Key, X.Value); } const int Code = R.Play(Out + "/" + std::to_string(Seed) + ".json"); std::fflush(stdout); std::fflush(stderr); if (__llvm_profile_write_file) __llvm_profile_write_file(); _exit(Code); } Runs[P] = Seed;
		}
		int Status = 0; const pid_t P = wait(&Status); if (P <= 0) break; const int32 Seed = Runs[P]; Runs.erase(P); std::error_code E; std::filesystem::remove_all(Work + std::to_string(Seed), E); const bool bFine = WIFEXITED(Status) && WEXITSTATUS(Status) == 0; Bad += !bFine;
		if (!bFine) { std::ofstream F(Out + "/" + std::to_string(Seed) + ".json"); F << "{\"seed\":" << Seed << ",\"result\":\"crashed\",\"notes\":[\"the round ended with " << (WIFSIGNALED(Status) ? "signal " : "code ") << (WIFSIGNALED(Status) ? WTERMSIG(Status) : WEXITSTATUS(Status)) << "\"]}"; }
		std::printf("%d %s\n", Seed, bFine ? "ok" : "crashed"); std::fflush(stdout);
	}
	std::error_code E; std::filesystem::remove_all(Work, E); return Bad ? 1 : 0;
}
