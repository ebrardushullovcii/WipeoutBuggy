#include "WeaponTest.h"
#include "Arsenal.h"
#include "Endless.h"
#include "BuggyPawn.h"
#include "BuildRules.h"
#include "Engine/GameViewportClient.h"
#include "Kismet/GameplayStatics.h"
#include "LootField.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "MergedTowers.h"
#include "TowerActor.h"
#include "UnrealClient.h"
#include "WeaponAct.h"
#include "WeaponCalm.h"
#include "WeaponClear.h"
#include "WeaponStage.h"

AWeaponTest::AWeaponTest()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PrePhysics;
	PrimaryActorTick.bTickEvenWhenPaused = true;
}

AWeaponTest::FItem AWeaponTest::Parse(const FString& All)
{
	FItem I;
	TArray<FString> Several;
	All.ParseIntoArray(Several, TEXT("~"));
	const FString S = Several.Num() ? Several[0] : All;
	for (int32 k = 1; k < Several.Num(); ++k) I.With.Add(Parse(Several[k]));
	int32 Cut = S.Len();
	while (Cut > 0 && FChar::IsDigit(S[Cut - 1])) --Cut;
	I.Weapon = FName(*S.Left(Cut));
	if (Cut < S.Len()) I.Level = FCString::Atoi(*S.Mid(Cut));
	return I;
}

ARoundController* AWeaponTest::Player() const { return Cast<ARoundController>(GetWorld()->GetFirstPlayerController()); }

void AWeaponTest::Begin(const FString& What)
{
	const TCHAR* L = FCommandLine::Get();
	FParse::Value(L, TEXT("WeaponTag="), Tag); FParse::Value(L, TEXT("Surfers="), Surfers); FParse::Value(L, TEXT("Crowd="), Crowd); FParse::Value(L, TEXT("Tough="), Tough); FParse::Value(L, TEXT("Each="), Seconds); FParse::Value(L, TEXT("Shots="), Every);
	bCover = FParse::Param(L, TEXT("Cover"));
	if (bCover) { Every = 0.f; FWeaponShow::bMeter = true; }
	bReach = FParse::Param(L, TEXT("Reach"));
	if (bReach) { bCover = true; Every = 0.f; FWeaponShow::bMeter = FWeaponShow::bReach = true; }
	if (int32 View = 0; FParse::Value(L, TEXT("ViewMode="), View)) { FCalmView::bOn = View != 1; FCalmView::bGrows = View != 2; FDriversView::bFade = View != 3; }
	bQuick = FParse::Param(L, TEXT("Quick"));
	FParse::Value(L, TEXT("FilmFrom="), FilmFrom);
	FParse::Value(L, TEXT("TowerTornadoes="), TowerTornadoes);
	FParse::Value(L, TEXT("TowerJets="), FWeaponStage::Funnels.Mine);
	FParse::Value(L, TEXT("ViewLate="), FCalmView::Pretend);
	if (int32 Clear = 1; FParse::Value(L, TEXT("ClearFight="), Clear)) FClearFight::bOn = Clear != 0;
	FString Text, FFmpeg;
	TArray<FString> List;
	if (FParse::Value(L, TEXT("Effects="), Text)) { Text.ParseIntoArray(List, TEXT("+")); for (const FString& S : List) Effects.Add(Parse(S)); }
	Text = TEXT("PersonalWave+SharkPack+BeachBall+CoconutMortar+RubberDuckArmy+BoomerangSurfboard");
	FParse::Value(L, TEXT("Mix="), Text);
	Text.ParseIntoArray(List, TEXT("+")); for (const FString& S : List) Mix.Add(Parse(S));
	if (FParse::Value(L, TEXT("WeaponVideo="), Text) && FParse::Value(L, TEXT("FFmpeg="), FFmpeg)) Tape.Start(Text, FFmpeg);
	Dice.Initialize(11);
	Mode = What == TEXT("loot") || What == TEXT("chaos") || What == TEXT("parts") ? What : FString();
	if (Mode.Len()) return;
	if (What == TEXT("all"))
	{
		for (const TCHAR* W : { TEXT("PersonalWave"), TEXT("SharkPack"), TEXT("BeachBall"), TEXT("CoconutMortar"), TEXT("RubberDuckArmy"), TEXT("BoomerangSurfboard"), TEXT("TornadoDrift"), TEXT("MeteorLanding"), TEXT("FireTrail"), TEXT("BubbleBlower"), TEXT("LoudSpeakers"), TEXT("DiscoBall"), TEXT("HarpoonChain"), TEXT("GiantOctopus") })
			for (const int32 Level : { 1, 5 }) Items.Add({ W, Level });
		Items.Add({ "Tsunami", 1 }); Items.Add({ "Pinball", 1 });
		// Weapons in their own files, and merged ones among them, which only have one level
		// Names with a plus are only what an older weapon becomes, see TLateAct.
		for (const FWeaponActMaker* M : FWeaponActMaker::All()) if (!FString(M->Weapon).EndsWith(TEXT("+"))) for (const int32 Level : { 1, 5 }) if (Level <= FLoadout::MostWeaponLevel(M->Weapon)) Items.Add({ M->Weapon, Level });
		return;
	}
	// All mini evolutions, as one level more than the last, or all merges
	if (What == TEXT("tricks")) { for (const FDataRow& R : FGameData::Get().Table("weapon_evolutions").Rows) Items.Add({ FName(*R.Cells[0]), 6 }); return; }
	if (What == TEXT("merges")) { for (const FDataRow& R : FGameData::Get().Table("super_weapons").Rows) Items.Add({ FName(*R.Cells[0]), 1 }); return; }
	What.ParseIntoArray(List, TEXT("+"));
	for (const FString& S : List) Items.Add(Parse(S));
}

void AWeaponTest::Shot(const FString& Name) { FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / FString::Printf(TEXT("WeaponTests/%s/%s.png"), *Tag, *Name), true, false); }

void AWeaponTest::KeepCrowd(int32 Count, float Near)
{
	// Whoever is beaten is replaced a bit up the road, so there is always a crowd around the car.
	const FRoad& R = Round->Map().Roads[Road];
	const float Me = R.Closest(FVector2f(Car->GetActorLocation().X, Car->GetActorLocation().Y));
	for (int32 i = Round->Crowd()->Alive(); i < Count; ++i)
		Round->Crowd()->Spawn("Surfer", Road, FMath::Clamp(Me + Dice.FRandRange(-Near, Near), 2.f, R.Length() - 20.f), Dice.FRandRange(-450.f, 450.f), Tough, 1.f);
}

void AWeaponTest::Next()
{
	if (At >= 0 && Items.IsValidIndex(At))
	{
		float Sum = 0.f; for (const TPair<FName, float>& D : Round->Arms()->Dealt) Sum += D.Value;
		Lines.Add(FString::Printf(TEXT("%s %d: %.0f damage, %d wiped out in %.0f s"), *Items[At].Weapon.ToString(), Items[At].Level, Sum, Round->News.Kills, Clock));
		if (bCover && OfPicture.Num())
		{
			const auto Told = [](TArray<float>& Of) { Of.Sort(); double All = 0.; for (const float V : Of) All += V; return FString::Printf(TEXT("%.2f%% on average, %.2f%% at its worst"), All / Of.Num() * 100., Of[FMath::Min(int32(Of.Num() * 0.95f), Of.Num() - 1)] * 100.f); };
			Lines.Last() += FString::Printf(TEXT(" | picture %s"), *Told(OfPicture));
			Lines.Last() += FString::Printf(TEXT(" | road %s | drove %.0f m"), *Told(OfRoad), Drove);
			Lines.Last() += FString::Printf(TEXT(" | white and ice hide %.0f%% of the surfers' colours, %.0f%% of them are pale"), 100. * Hidden / FMath::Max(Looked, 1.), 100. * Pale / FMath::Max(Looked, 1.));
		}
		if (bReach && Gaps.Num())
		{
			Gaps.Sort();
			double All = 0.; int32 Out = 0;
			for (const float G : Gaps) { All += G; Out += G > 40.f; }
			Lines.Last() += FString::Printf(TEXT(" | %d hits, %.0f%% of them unseen, %.2f m beyond what's seen on average, %.2f m for one in ten"), Gaps.Num(), 100. * Out / Gaps.Num(), All / Gaps.Num() / 100., Gaps[FMath::Min(Gaps.Num() * 9 / 10, Gaps.Num() - 1)] / 100.f);
		}
		UE_LOG(LogTemp, Display, TEXT("WeaponTest: %s"), *Lines.Last());
	}
	Gaps.Reset(); FWeaponShow::Sights.Reset(); FWeaponShow::Struck.Reset();
	if (++At >= Items.Num()) { Finish(); return; }
	Round->Restart();
	Round->bEndlessHealth = true;
	ALootField::StaySeconds = 0.1f; ALootField::ChestScale = 0.f; // a chest would stop the test
	if (Player()) Player()->Watch.Reset();
	FLoadout& Load = Round->Arms()->Load;
	Load.Weapons.Reset();
	Load.Give(Items[At].Weapon, Items[At].Level);
	for (const FItem& O : Items[At].With) Load.Give(O.Weapon, O.Level);
	for (const FItem& E : Effects) Load.Give(E.Weapon, E.Level);
	Round->Arms()->Refresh();
	const FRoad& R = Round->Map().Roads[Road];
	const float Along = R.Length() * 0.27f;
	const FVector2f P = R.At(Along), F = -R.Forward(Along);
	Car->PlaceAt(FVector(P.X, P.Y, Round->Arms()->Floor(P, 2600.f)), FVector(F.X, F.Y, 0), 6.f);
	if (Items[At].Weapon == "LightningLink" || Items[At].Weapon == "RoofTower" || Items[At].Weapon == "StormGrid" || Items[At].Weapon == "GhostArmy")
	{
		// These need towers: the four closest places to this stretch of road, a different kind on each.
		static const FName Kinds[4] = { "LightningTower", "Freezer", "GiantFan", "WaterCannon" };
		Round->Xp = 100000;
		TArray<int32> Order;
		for (int32 i = 0; i < Round->Map().Sites.Num(); ++i) Order.Add(i);
		Order.Sort([&](int32 A, int32 B) { const TArray<FTowerSite>& S = Round->Map().Sites; return FVector::DistSquared2D(S[A].Where, FVector(P.X, P.Y, 0)) < FVector::DistSquared2D(S[B].Where, FVector(P.X, P.Y, 0)); });
		for (int32 i = 0; i < FMath::Min(Order.Num(), 4); ++i) Round->Build(Order[i], Kinds[i]);
	}
	Car->bAutoDrive = true;
	OfPicture.Reset(); OfRoad.Reset(); Drove = 0.f; Hidden = Pale = Looked = 0.;
	Clock = 0.f; NextShot = 1.f; NextToss = 1.2f; bAbove = false; Taken = 0;
	Step = 0; // every drive starts the same way
	Placed = 0;
	KeepCrowd(Crowd, 38.f);
}

void AWeaponTest::PlaceTornadoes(float Dt)
{
	// They walk down the road by themselves, nearly as fast as the car. Here they only creep, so it gets past all of them.
	for (FTornado& T : Round->Tornadoes) T.Along += 3.4f * Dt;
	if (Clock < 1.f || Placed >= TowerTornadoes) return;
	const FRoad& R = Round->Map().Roads[Road];
	const float Here = R.Closest(FVector2f(Car->GetActorLocation().X, Car->GetActorLocation().Y));
	for (; Placed < TowerTornadoes; ++Placed)
	{
		FTornado T;
		T.Road = Road; T.Along = FMath::Max(Here - 16.f - 15.f * Placed, 1.f); T.At = R.At(T.Along); T.Until = Round->Crowd()->Clock() + 60.;
		Round->Tornadoes.Add(T);
	}
}

void AWeaponTest::Drive(float Dt)
{
	const FName W = Items.IsValidIndex(At) ? Items[At].Weapon : NAME_None;
	const FRoad& R = Round->Map().Roads[Road];
	const FVector C = Car->GetActorLocation();
	const FVector2f Me(C.X, C.Y);
	// Up and down a stretch of road, right through them.
	const float Mid = R.Length() * 0.27f, Here = R.Closest(Me);
	if (Step == 0) Step = -1;
	if (Here < (TowerTornadoes > 0 ? 12.f : Mid - 28.f)) Step = 1; else if (Here > Mid + 28.f) Step = -1;
	const FVector2f To = R.At(FMath::Clamp(Here + Step * 14.f, 1.f, R.Length() - 1.f), TowerTornadoes > 0 ? 620.f * FMath::Sin(Clock * 0.9f + 1.f) : 220.f * FMath::Sin(Clock * 0.9f));
	const float Turn = FMath::FindDeltaAngleDegrees(Car->GetActorRotation().Yaw, FMath::RadiansToDegrees(FMath::Atan2(To.Y - Me.Y, To.X - Me.X)));
	FBuggyInput In;
	const float Speed = Car->GetState().Velocity.Size2D() / 100.f;
	In.Steer = FMath::Clamp(Turn / 22.f, -1.f, 1.f);
	In.Throttle = Speed < 9.f ? 0.8f : FMath::Abs(Turn) > 60.f ? 0.f : 0.15f;
	if (W == "FireTrail" || Mode == TEXT("chaos")) { In.bBoost = FMath::Fmod(Clock, 3.f) < 1.6f && FMath::Abs(Turn) < 40.f; if (In.bBoost) { In.Throttle = 1.f; Car->AddBoost(0.02f); } }
	if (W == "TornadoDrift")
	{
		// Slides in circles around one spot in the middle of the crowd.
		const FVector2f Spot = R.At(Mid) - Me;
		const float Back = FMath::FindDeltaAngleDegrees(Car->GetActorRotation().Yaw, FMath::RadiansToDegrees(FMath::Atan2(Spot.Y, Spot.X)));
		In.bDrift = Speed > 8.f; In.Throttle = Speed < 13.f ? 1.f : 0.3f;
		In.Steer = Spot.Size() < 700.f ? 1.f : FMath::Clamp(Back / 40.f, -1.f, 1.f);
	}
	if (W == "FireTrail" && Items[At].Level > 5)
	{
		// The frying pan needs a closed circle.
		const FVector2f Spot = R.At(Mid) - Me;
		In.bBoost = true; Car->AddBoost(0.02f); In.Throttle = 1.f;
		In.Steer = Spot.Size() < 1300.f ? 0.7f : FMath::Clamp(FMath::FindDeltaAngleDegrees(Car->GetActorRotation().Yaw, FMath::RadiansToDegrees(FMath::Atan2(Spot.Y, Spot.X))) / 40.f, -1.f, 1.f);
	}
	if (W == "MeteorLanding" && Clock > NextToss) { NextToss = Clock + 2.6f; const FVector V = Car->GetActorForwardVector().GetSafeNormal2D() * 900.; Car->Toss(V + FVector(0, 0, 900)); }
	Car->AutoInput = In;
}

void AWeaponTest::MeasureReach(float Dt)
{
	// A ring may still open up after the hit, and it stays for a moment. Everything else has to be there when it hits.
	constexpr double Ring = 0.4, Touch = 0.12;
	constexpr float Body = 30.f;
	const double Now = FWeaponShow::Clock;
	const FName Mine = Items[At].Weapon;
	FWeaponShow::Struck.RemoveAll([&](const FWeaponShow::FStruck& H)
	{
		if (H.When > Now - Ring) return false;
		if (H.Of != Mine || Clock < 2.f) return true;
		float Gap = 3000.f;
		for (const FWeaponShow::FSeen& S : FWeaponShow::Sights) if (S.Of == Mine && FMath::Abs(S.When - H.When) <= (S.bRound ? Ring : Touch)) Gap = FMath::Min(Gap, FWeaponShow::Beyond(S, H.At) - Body);
		Gaps.Add(FMath::Max(Gap, 0.f));
		return true;
	});
	FWeaponShow::Sights.RemoveAll([&](const FWeaponShow::FSeen& S) { return S.When < Now - 2. * Ring - 0.1; });
	FWeaponShow::Clock += Dt;
}

void AWeaponTest::Tick(float Dt)
{
	Super::Tick(Dt);
	if (!Round) if (const ARoundController* C = Player()) Round = C->GetRound();
	if (!Car) Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!Round || !Car || !Round->Crowd() || !Round->Arms()) return;
	const float Real = FApp::GetDeltaTime();
	if (Rest > 0.f) { Rest -= Real; if (Rest > 0.f) return; }
	if (!bReady)
	{
		bReady = true;
		if (Player() && Player()->Screens()) Player()->Screens()->HideHelp(); // the list of keys would cover the crowd
		if (Mode.IsEmpty()) Next();
		else if (Mode == TEXT("chaos"))
		{
			Round->bEndlessHealth = true;
			Round->Xp = 100000;
			static const FName Types[4] = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
			for (int32 i = 0; i < Round->Map().Sites.Num() && Round->AllTowers().Num() < 9; i += 2) if (ATowerActor* T = Round->Build(i, Types[(i / 2) % 4])) for (int32 k = 0; k < 6; ++k) Round->PayUpgrade(*T, (i / 4) % 2);
			Round->Arms()->Load.Weapons.Reset();
			for (const FItem& M : Mix) Round->Arms()->Load.Give(M.Weapon, M.Level);
			for (const FItem& E : Effects) Round->Arms()->Load.Give(E.Weapon, E.Level);
			Round->Arms()->Refresh();
			Road = 0;
			const FRoad& R = Round->Map().Roads[Road];
			const FVector2f P = R.At(R.Length() * 0.27f), F = -R.Forward(R.Length() * 0.27f);
			Car->PlaceAt(FVector(P.X, P.Y, Round->Arms()->Floor(P, 2600.f)), FVector(F.X, F.Y, 0), 6.f);
			Car->bAutoDrive = true;
		}
	}
	Clock += Real;
	// -React=Popsicle: sets off this reaction of endless near the car every four seconds, so it gets into the pictures.
	static const FString React = [] { FString R; FParse::Value(FCommandLine::Get(), TEXT("React="), R); return R; }();
	static float NextReact = 2.f;
	if (!React.IsEmpty() && (Clock >= NextReact || Clock < NextReact - 4.f))
	{
		NextReact = Clock + 4.f;
		if (AEndless* E = AEndless::Of(Round)) for (int32 i = 0; i < AEndless::Reactions().Num(); ++i) if (AEndless::Reactions()[i].Name == FName(*React)) E->Try((EReaction)i);
	}
	// -Faces=2: every basic surfer wears one face. 1 as always, 2 frozen, 3 screaming, 4 dizzy.
	static const bool bFacesSet = [] { int32 F = 0; if (FParse::Value(FCommandLine::Get(), TEXT("Faces="), F)) ACrowd::FaceAll = FMath::Clamp(F, 0, 4); return true; }();
	(void)bFacesSet;
	// -GoldCrown=Freezer: builds this tower ahead of the car once, finishes as much of both paths as the round allows, and puts the gold crown on every tower.
	static const FString CrownOn = [] { FString R; FParse::Value(FCommandLine::Get(), TEXT("GoldCrown="), R); return R; }();
	static bool bCrownBuilt = false;
	if (!CrownOn.IsEmpty() && !bCrownBuilt && Clock > 1.f && Round->Car())
	{
		bCrownBuilt = true; AEndless::bCrownAll = true; Round->Xp = FMath::Max(Round->Xp, 100000);
		const FVector2f Beside(Round->Car()->GetActorLocation().X, Round->Car()->GetActorLocation().Y);
		ATowerActor* Built = nullptr;
		// Ahead of the car and a little to the side, so it drives towards it and the pictures have it.
		const FVector2f Ahead(Round->Car()->GetActorForwardVector().X, Round->Car()->GetActorForwardVector().Y), Side(-Ahead.Y, Ahead.X);
		for (float Far = 5000.f; Far < 14000.f && !Built; Far += 1000.f) for (const float Off : { 1200.f, -1200.f, 2200.f, -2200.f, 3400.f, -3400.f })
			if (const FBuildSpot S = FBuildRules::Check(*Round, Beside + Ahead * Far + Side * Off, FName(*CrownOn)); S.bOk && !Built) Built = Round->BuildAt(S, FName(*CrownOn));
		if (Built) for (int32 p = 0; p < 2; ++p) while (Built->Tier[p] < 6 && Built->CanUpgrade(p)) Built->Upgrade(p);
		UE_LOG(LogTemp, Display, TEXT("WeaponTest gold crown: %s, tiers %d and %d"), Built ? *CrownOn : TEXT("no room for a tower"), Built ? Built->Tier[0] : 0, Built ? Built->Tier[1] : 0);
	}
	static const FString MergeOf = [] { FString M; FParse::Value(FCommandLine::Get(), TEXT("MergedTower="), M); return M; }();
	static bool bMergeTried = false, bWaveTried = false;
	if (!MergeOf.IsEmpty() && !bMergeTried && Clock > 1.f && Round->Car())
	{
		bMergeTried = true; Round->Xp = FMath::Max(Round->Xp, 100000);
		const TOptional<FMergeInfo> M = MergedTowers::Info(FName(*MergeOf));
		const FVector2f Here(Round->Car()->GetActorLocation().X, Round->Car()->GetActorLocation().Y), To(Round->Car()->GetActorForwardVector().X, Round->Car()->GetActorForwardVector().Y), Across(-To.Y, To.X);
		ATowerActor* Whole = nullptr;
		for (float Far = 3000.f; M && Far < 12000.f && !Whole; Far += 1000.f) for (const float Off : { 1600.f, -1600.f, 2600.f, -2600.f, 3600.f, -3600.f })
		{
			const FVector2f Place = Here + To * Far + Across * Off;
			const FBuildSpot A = Whole ? FBuildSpot() : FBuildRules::Check(*Round, Place, M->From[0]);
			if (!A.bOk) continue;
			ATowerActor* One = Round->BuildAt(A, M->From[0]);
			for (int32 i = 0; i < 12 && One && !Whole; ++i)
				if (const FBuildSpot B = FBuildRules::Check(*Round, Place + FVector2f(FMath::Cos(i * PI / 6.f), FMath::Sin(i * PI / 6.f)) * 1900.f, M->From[1]); B.bOk)
					if (ATowerActor* Two = Round->BuildAt(B, M->From[1])) { Round->LinkTowers(); Whole = MergedTowers::Merge(*Round, *One, *Two); break; }
			if (Whole) break;
		}
		UE_LOG(LogTemp, Display, TEXT("WeaponTest merged tower: %s"), Whole ? *MergeOf : TEXT("no room for it"));
	}
	static const bool bFirstWave = FParse::Param(FCommandLine::Get(), TEXT("FirstWave"));
	if (bFirstWave && !bWaveTried && Clock > 2.f) { bWaveTried = true; Round->StartWave(); }
	if (Every <= 0.f && Real > 0.025f) UE_LOG(LogTemp, Display, TEXT("WeaponTest slow frame: %.0f ms, %.1f s into %s"), Real * 1000.f, Clock, Mode.IsEmpty() && Items.IsValidIndex(At) ? *Items[At].Weapon.ToString() : *Mode);
	if (Tape.IsOn()) Tape.Frame(GetWorld());
	if (Mode == TEXT("loot") || Mode == TEXT("parts")) { Loot(Dt); return; }
	if (Mode == TEXT("chaos"))
	{
		KeepCrowd(Surfers, 95.f);
		Drive(Dt);
		// Saving a picture stops the game for a moment, so the frames right after one don't count.
		if (Quiet > 0) --Quiet;
		else if (Clock > 4.f) Frames.Add(Real * 1000.f);
		if (Every > 0.f && Clock > NextShot + 4.f) { NextShot += Every; Quiet = 15; Shot(FString::Printf(TEXT("chaos_%02d"), Taken++)); }
		if (Clock < Seconds + 6.f) return;
		Frames.Sort();
		const auto Q = [&](float A) { return 1000.f / Frames[FMath::Clamp(FMath::FloorToInt(Frames.Num() * A), 0, Frames.Num() - 1)]; };
		Lines.Add(FString::Printf(TEXT("chaos: %d alive, %d towers, median %.1f fps, slowest 1%% %.1f fps, worst frame %.1f ms"), Round->Crowd()->Alive(), Round->AllTowers().Num(), Q(0.5f), Q(0.99f), Frames.Last()));
		UE_LOG(LogTemp, Display, TEXT("WeaponTest %s"), *Lines.Last());
		Finish();
		return;
	}
	if (!Items.IsValidIndex(At)) return;
	// What the car finds on its way opens the loot signs, and then the round would stand still for the rest of the drive.
	if (Round->IsPicking()) Round->Loot()->Close();
	KeepCrowd(Crowd, 38.f);
	if (TowerTornadoes > 0) PlaceTornadoes(Dt);
	Drive(Dt);
	if (bReach) MeasureReach(Dt);
	// The last third from above, about as high as a tower
	bAbove = !bCover && FilmFrom < 0.f && TowerTornadoes == 0 && Clock > Seconds * 0.66f;
	if (bCover && Dt > 0.f)
	{
		double Now = 0.; for (const TPair<FName, double>& M : FWeaponShow::Metered) Now += M.Value;
		// The first two seconds are the car coming down and the first shots.
		if (Clock > 2.f)
		{
			OfPicture.Add(float((Now - Counted) / Dt)); OfRoad.Add(FCalmView::Does);
			for (const FSurfer& S : Round->Crowd()->Surfers) if (!S.bDead)
			{
				// As M_Crowd mixes it, see crowd_material() in build_round.py.
				const double Own = (1. - 0.72 * Round->Crowd()->Icy(S)) * (1. - 0.75 * S.Flash);
				Hidden += 1. - Own; Pale += Own < 0.67; ++Looked;
			}
		}
		Drove += float(Car->GetState().Velocity.Size()) / 100.f * Dt;
		Counted = Now;
	}
	if (bAbove && Player()) Player()->Watch = FTransform(FRotator(-51, 45, 0), Car->GetActorLocation() + FVector(-1300, -1300, 2300));
	bool bNow = Every > 0.f && Clock >= NextShot;
	if (bQuick)
	{
		const float Dealt = Round->Arms()->Dealt.FindRef(Items[At].Weapon);
		if (Clock < Dt * 1.5f) LastDealt = 0.f;
		if (Taken % 2 && Dealt <= LastDealt && Clock < NextShot + 2.f) bNow = false;
		LastDealt = Dealt;
		if (UGameViewportClient* View = GetWorld()->GetGameViewport()) View->bDisableWorldRendering = !bNow;
	}
	if (FilmFrom >= 0.f)
	{
		bNow = Clock >= FilmFrom;
		if (UGameViewportClient* View = GetWorld()->GetGameViewport()) View->bDisableWorldRendering = !bNow;
	}
	if (bNow) { NextShot = FMath::Max(NextShot + Every, bQuick ? Clock + Every * 0.5f : 0.f); Shot(FString::Printf(TEXT("%s%d_%s_%03d"), *Items[At].Weapon.ToString(), Items[At].Level, bAbove ? TEXT("above") : TEXT("seat"), Taken++)); }
	if (Clock >= Seconds) Next();
}

void AWeaponTest::Loot(float Dt)
{
	struct FStop { const TCHAR* Name; float Wait; TFunction<void()> Do; };
	SRoundScreens* S = Player() ? Player()->Screens() : nullptr;
	if (!S) return;
	const auto Press = [S](const FKey& K) { S->Press(K); };
	const auto Carry = [this](TConstArrayView<const TCHAR*> List)
	{
		FLoadout& L = Round->Arms()->Load;
		L.Weapons.Reset(); L.Effects.Reset();
		for (const TCHAR* W : List) { const FItem I = Parse(W); L.Give(I.Weapon, I.Level); }
		Round->Arms()->Refresh();
	};
	const TArray<FStop> LootStops = {
		{ TEXT("slots"), 1.f, [Carry] { Carry({ TEXT("PersonalWave2"), TEXT("SharkPack4"), TEXT("BiggerArea2"), TEXT("FasterFiring3") }); } },
		{ TEXT("chest_falling"), 0.5f, [this] { const FVector P = Car->GetActorLocation() + Car->GetActorForwardVector() * 1100.; Round->Loot()->Drop(FVector(P.X, P.Y, Round->Arms()->Floor(FVector2f(P.X, P.Y), P.Z)), false); } },
		{ TEXT("chest_waiting"), 1.6f, [] {} },
		{ TEXT("signs_opening"), 0.62f, [this] { Round->Loot()->Open(); } },
		{ TEXT("signs"), 0.8f, [] {} },
		{ TEXT("signs_step"), 0.4f, [S] { S->Step({ 1, 0 }); } },
		{ TEXT("chosen"), 0.45f, [Press] { Press(EKeys::One); } },
		{ TEXT("on_the_car"), 1.6f, [] {} },
		{ TEXT("nearly_super"), 1.7f, [this, Carry] { Carry({ TEXT("PersonalWave4"), TEXT("BeachBall5"), TEXT("BoomerangSurfboard5"), TEXT("SharkPack2"), TEXT("BiggerArea2") }); Round->Loot()->Open(); for (int32 i = 0; i < 400 && !Round->Loot()->Offers().ContainsByPredicate([](const FOffer& O) { return O.IsBig(); }); ++i) Round->Loot()->Open(); } },
		{ TEXT("evolving"), 1.9f, [this, Press] { const TArray<FOffer>& O = Round->Loot()->Offers(); const int32 i = O.IndexOfByPredicate([](const FOffer& X) { return X.IsBig(); }); Press(i == 1 ? EKeys::Two : i == 2 ? EKeys::Three : EKeys::One); } },
		{ TEXT("merge_question"), 1.7f, [this] { FLoadout::MergeWait = 0.f; Round->Loot()->Open(); } },
		{ TEXT("merge_flying"), 0.7f, [Press] { Press(EKeys::One); } },
		{ TEXT("merge"), 1.7f, [] {} },
		{ TEXT("signs_after_merge"), 1.7f, [Press] { Press(EKeys::Enter); } },
		{ TEXT("super_on_the_car"), 1.8f, [Press] { Press(EKeys::One); } },
	};
	const TArray<FStop> PartStops = {
		{ TEXT("first_six"), 1.5f, [Carry] { Carry({ TEXT("PersonalWave5"), TEXT("SharkPack5"), TEXT("BeachBall5"), TEXT("CoconutMortar5"), TEXT("RubberDuckArmy5"), TEXT("BoomerangSurfboard5") }); } },
		{ TEXT("second_six"), 1.5f, [Carry] { Carry({ TEXT("TornadoDrift5"), TEXT("BubbleBlower5"), TEXT("MeteorLanding5"), TEXT("FireTrail5"), TEXT("WhaleDrop5"), TEXT("LoudSpeakers5") }); } },
		{ TEXT("third_six"), 1.5f, [Carry] { Carry({ TEXT("DiscoBall5"), TEXT("HarpoonChain5"), TEXT("GiantOctopus5"), TEXT("LoudSpeakers5"), TEXT("BubbleBlower5"), TEXT("MeteorLanding5") }); } },
		{ TEXT("supers"), 1.5f, [Carry] { Carry({ TEXT("Pinball1"), TEXT("Tsunami1"), TEXT("SharkPack5"), TEXT("RubberDuckArmy5") }); } },
		{ TEXT("giant"), 2.5f, [Carry] { Carry({ TEXT("PersonalWave5"), TEXT("SharkPack5"), TEXT("GiantMode3") }); } },
	};
	const TArray<FStop>& Stops = Mode == TEXT("parts") ? PartStops : LootStops;
	Car->bAutoDrive = true; Car->AutoInput = FBuggyInput();
	// Before the first wave, so nobody is around. Parts are seen from behind and from the front.
	const int32 Views = Mode == TEXT("parts") ? 2 : 1;
	const int32 i = Step / (1 + Views), Beat = Step % (1 + Views);
	if (i >= Stops.Num()) { Finish(); return; }
	if (Mode == TEXT("parts"))
	{
		Round->bQuiet = true;
		const float Yaw = Car->GetActorRotation().Yaw + (Beat == 2 ? 35.f : 150.f);
		const FVector C = Car->GetActorLocation() + FVector(0, 0, 90);
		const FVector Eye = C + FRotator(0, Yaw, 0).Vector() * (620. * Car->GetSize()) + FVector(0, 0, 260);
		if (Player()) Player()->Watch = FTransform((C - Eye).Rotation(), Eye);
	}
	if (Beat == 0) { Stops[i].Do(); ++Step; Clock = 0.f; return; }
	if (Clock < (Beat == 1 ? Stops[i].Wait : 0.6f)) return;
	Shot(FString::Printf(TEXT("%s_%02d_%s%s"), *Mode, i, Stops[i].Name, Views == 1 ? TEXT("") : Beat == 1 ? TEXT("_back") : TEXT("_front")));
	++Step; Clock = 0.f;
}

void AWeaponTest::Finish()
{
	Tape.Stop();
	FFileHelper::SaveStringArrayToFile(Lines, *(FPaths::ProjectSavedDir() / TEXT("WeaponTests") / Tag / TEXT("numbers.txt")));
	UE_LOG(LogTemp, Display, TEXT("WeaponTest: done"));
	SetActorTickEnabled(false);
	FPlatformMisc::RequestExit(false);
}
