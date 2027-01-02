// The F3 key, and the F1 pages "Problems" and "Your rounds". See Problems.h and docs/play-log.md.
#include "Problems.h"
#include "FrameBlackBox.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "BuggyPawn.h"
#include "Dom/JsonObject.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformProcess.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "MapActors.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "RaceMoment.h"
#include "MenuScreens.h"
#include "Misc/App.h"
#include "Misc/CoreDelegates.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Moments.h"
#include "PlayLog.h"
#include "ProblemZip.h"
#include "RaceController.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SafeFile.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "Styling/CoreStyle.h"
#include "TunePanel.h"
#include "UnrealClient.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Text/STextBlock.h"

namespace ProblemKey
{
	static const TCHAR* const Kinds[4] = { TEXT("Problem"), TEXT("Annoying"), TEXT("Great"), TEXT("Idea") };
	/** The text that is being typed, and the report it belongs to. */
	static bool bTyping = false, bStoodStill = false;
	static int32 Kind = 0;
	static float ShowIn = 0.f;
	static FString Words, Place;
	static TSharedPtr<SWidget> Box;
	static TWeakObjectPtr<UWorld> BoxWorld;
	/** On the way to another map: this moment starts once the round there is ready. */
	static FString GoesTo;
	static float Ready = 0.f;
	static FString LastFolder;
	/** These still become zips. Each one waits a moment for its own picture, which comes with the next frame. */
	struct FWaits { FString Of; float For = 0.f; };
	static TArray<FWaits> Zips;
	static bool PictureThere(const FString& Of) { return FPaths::FileExists(Of / TEXT("picture.png")); }
	static bool MakeZip(UTunePanel* P, const FString& Of)
	{
		bool bElsewhere = false;
		const FString File = FProblemZip::ForFriend(Of, bElsewhere);
		if (P) P->Say(File.IsEmpty() ? FString(TEXT("Written down, but the zip couldn't be saved. Is the disk full?"))
			: bElsewhere ? TEXT("The desktop is locked, so the zip is in the folder that opens now:\n") + FPaths::GetCleanFilename(File)
			: FString(UPlayLog::ForStore() ? TEXT("It's on your desktop. You can send it to the address on the game's store page:\n") : TEXT("It's on your desktop. Send it to whoever gave you the game:\n")) + FPaths::GetCleanFilename(File), 8.f);
		if (bElsewhere && !File.IsEmpty() && !FSafeFile::IsTest()) FPlatformProcess::ExploreFolder(*FPaths::GetPath(File));
		return !File.IsEmpty();
	}

	static void ClearBox(UWorld* Closing)
	{
		if (Closing && BoxWorld.Get() != Closing) return;
		if (Box.IsValid())
		{
			if (UWorld* W = Closing ? Closing : BoxWorld.Get())
				if (UGameViewportClient* V = W->GetGameViewport()) V->RemoveViewportWidgetContent(Box.ToSharedRef());
			Box.Reset();
		}
		BoxWorld.Reset();
		bTyping = false;
		ShowIn = 0.f;
	}

	static ARoundController* Player(const UWorld* W) { return W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr; }
	static ARoundGame* Round(const UWorld* W) { const ARoundController* C = Player(W); return C ? C->GetRound() : nullptr; }

	static bool RaceHolds(const UWorld* W)
	{
		const ARaceController* C = W ? Cast<ARaceController>(W->GetFirstPlayerController()) : nullptr;
		return C && (C->IsStopped() || C->ResumeLeft() > 0.f);
	}

	static UTunePanel* Panel(const UWorld* W);
	static void ZipsNow(UWorld* W, float Real)
	{
		for (int32 i = 0; i < Zips.Num();)
		{
			if ((Zips[i].For += Real) <= 3.f && !PictureThere(Zips[i].Of)) { ++i; continue; }
			const FString Of = Zips[i].Of;
			Zips.RemoveAt(i);
			MakeZip(Panel(W), Of);
		}
	}

	/** The pictures of the last minute that somebody really played, one second in each. "It stutters" can be looked up in it. */
	struct FSecond { int32 Pictures = 0, Long = 0; float Took = 0.f, Worst = 0.f; };
	static FSecond Minute[60];
	static int32 SecondNow = 0;
	static double LastPicture = 0.0;
	static TWeakObjectPtr<const UWorld> LastDrivingWorld;
	static bool Driving(const UWorld* W)
	{
		const APlayerController* C = W->GetFirstPlayerController();
		if (bTyping || W->IsPaused() || !C || !Cast<ABuggyPawn>(C->GetPawn())) return false;
		// The car is still there under the loading screen, the flight over the grid and the result.
		if (const ARoundGame* R = Round(W)) return !R->bSettling && !R->IsOver() && R->Mood == 0;
		if (const ARaceGameMode* M = W->GetAuthGameMode<ARaceGameMode>()) return M->GetDirector() && M->GetDirector()->GetPhase() == ERacePhase::Race;
		return true;
	}

	static void Count(const UWorld* W)
	{
		const double T = FPlatformTime::Seconds();
		const float Ms = float((T - LastPicture) * 1000.0);
		LastPicture = T;
		const bool bPlays = Driving(W);
		// The first picture after a pause or a loading screen took as long as that did.
		if (bPlays && LastDrivingWorld.Get() == W && Ms > 0.f)
		{
			if (Minute[SecondNow].Took >= 1000.f) { SecondNow = (SecondNow + 1) % UE_ARRAY_COUNT(Minute); Minute[SecondNow] = FSecond(); }
			FSecond& S = Minute[SecondNow];
			++S.Pictures; S.Long += Ms > 50.f; S.Took += Ms; S.Worst = FMath::Max(S.Worst, Ms);
		}
		LastDrivingWorld = bPlays ? W : nullptr;
	}

	static float SinceWhere = 1.f;
	/** Once a second, because after a crash nobody can ask the game any more. */
	static void Remember(const UWorld* W)
	{
		const ARoundGame* R = Round(W);
		FString Now = FString::Printf(TEXT("version %s, level %s, %.0f minutes after the start"), *UPlayLog::GameVersion(), *UGameplayStatics::GetCurrentLevelName(W), (FPlatformTime::Seconds() - GStartTime) / 60.0);
		if (R && R->Crowd()) Now += FString::Printf(TEXT(", map %s, %s, wave %d%s, %.0f s in the round, %d surfers, %d towers, driver %s, car %s"), *R->MapName().ToString(), *R->DifficultyName().ToString(), R->Wave(), R->GetPhase() == ERoundPhase::Fighting ? TEXT(" running") : TEXT(""),
			R->News.RoundSeconds, R->Crowd()->Alive(), R->AllTowers().Num(), *R->DriverName().ToString(), R->Car() ? *R->Car()->Model().Name.ToString() : TEXT("none"));
		FCString::Strncpy(FProblems::Where, *Now, UE_ARRAY_COUNT(FProblems::Where));
	}
	static UTunePanel* Panel(const UWorld* W) { return W && W->GetGameInstance() ? W->GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr; }
	static double R1(double V) { return FMath::RoundToDouble(V * 10.0) / 10.0; }

	static bool Save(const FString& File, const TSharedRef<FJsonObject>& O)
	{
		FString Text;
		FJsonSerializer::Serialize(O, TJsonWriterFactory<>::Create(&Text));
		return FFileHelper::SaveStringToFile(Text, *File, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
	}
	static TSharedPtr<FJsonObject> Load(const FString& File)
	{
		FString Text;
		TSharedPtr<FJsonObject> O;
		return FFileHelper::LoadFileToString(Text, *File) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), O) ? O : nullptr;
	}
}

// ---------------------------------------------------------------- writing one down

FString FProblems::LastMinute()
{
	using namespace ProblemKey;
	FSecond All;
	float Slowest = 0.f; // the second with the fewest pictures
	for (const FSecond& S : Minute)
	{
		if (!S.Pictures) continue;
		All.Pictures += S.Pictures; All.Long += S.Long; All.Took += S.Took; All.Worst = FMath::Max(All.Worst, S.Worst);
		Slowest = FMath::Max(Slowest, S.Took / S.Pictures);
	}
	if (!All.Pictures) return TEXT("nothing played yet");
	return FString::Printf(TEXT("%.0f FPS on average over %.0f s, %.0f in the slowest second, %d pictures took longer than 50 ms, the longest %.0f ms"), 1000.f * All.Pictures / All.Took, All.Took / 1000.f, 1000.f / Slowest, All.Long, All.Worst);
}

FString FProblems::Report(UWorld* W, const FString& What, const FString& Said)
{
	using namespace ProblemKey;
	const APlayerController* C = W ? W->GetFirstPlayerController() : nullptr;
	const ABuggyPawn* Car = C ? Cast<ABuggyPawn>(C->GetPawn()) : nullptr;
	const ARoundGame* R = Round(W);
	const UPlayLog* Log = UPlayLog::Get(W);
	const FDateTime Time = FDateTime::Now();
	const FString Base = UPlayLog::Folder(TEXT("Problems")) / Time.ToString(TEXT("%Y-%m-%d_%H%M%S"));
	FString To = Base;
	for (int32 i = 2; IFileManager::Get().DirectoryExists(*To); ++i) To = FString::Printf(TEXT("%sb%06d"), *Base, i);

	const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
	O->SetNumberField(TEXT("format"), 1); O->SetStringField(TEXT("when"), Time.ToString(TEXT("%Y-%m-%d %H:%M:%S"))); O->SetStringField(TEXT("version"), UPlayLog::GameVersion());
	O->SetStringField(TEXT("kind"), What); O->SetStringField(TEXT("words"), Said); O->SetStringField(TEXT("fixed"), FString());
	O->SetStringField(TEXT("level"), W ? UGameplayStatics::GetCurrentLevelName(W) : FString());
	if (Car)
	{
		const FVector At = Car->GetActorLocation();
		O->SetNumberField(TEXT("x"), R1(At.X / 100)); O->SetNumberField(TEXT("y"), R1(-At.Y / 100)); O->SetNumberField(TEXT("z"), R1(At.Z / 100)); O->SetNumberField(TEXT("yaw"), R1(Car->GetActorRotation().Yaw));
		O->SetStringField(TEXT("car"), Car->Model().Name.ToString()); O->SetStringField(TEXT("touched"), Car->Touched);
	}
	O->SetStringField(TEXT("last_minute"), LastMinute());
	O->SetNumberField(TEXT("picture_ms"), R1(FApp::GetDeltaTime() * 1000.0));
	if (R && R->Crowd())
	{
		O->SetStringField(TEXT("map"), R->MapName().ToString()); O->SetStringField(TEXT("difficulty"), R->DifficultyName().ToString()); O->SetStringField(TEXT("driver"), R->DriverName().ToString());
		O->SetNumberField(TEXT("wave"), R->Wave()); O->SetBoolField(TEXT("fights"), R->GetPhase() == ERoundPhase::Fighting); O->SetNumberField(TEXT("seconds"), R1(R->News.RoundSeconds));
		O->SetNumberField(TEXT("tank"), R1(R->TankShare() * 100)); O->SetNumberField(TEXT("car_health"), R1(R->CarHealth())); O->SetNumberField(TEXT("xp"), R->Xp); O->SetNumberField(TEXT("surfers"), R->Crowd()->Alive());
		UPlayLog::Standing(*R, *O);
		if (const TSharedPtr<FJsonObject> All = FMoments::Take(*R, What); All && (R->HasSetup() || FSafeFile::IsTest()) && FMoments::Write(To / TEXT("moment.json"), All.ToSharedRef())) O->SetStringField(TEXT("moment"), TEXT("moment.json"));
	}
	else if (const ARaceGameMode* Mode = W ? W->GetAuthGameMode<ARaceGameMode>() : nullptr)
	{
		ARaceDirector* Race = Mode->GetDirector();
		if (const FRacer* Me = Race ? Race->GetPlayer() : nullptr)
		{
			O->SetStringField(TEXT("race"), Race->Course().Name.ToString());
			O->SetStringField(TEXT("driver"), Race->GetDriver().ToString());
			O->SetNumberField(TEXT("car_health"), Me->Health);
			O->SetNumberField(TEXT("car_max_health"), Me->MostHealth);
			O->SetNumberField(TEXT("seconds"), Race->GetClock());
			O->SetNumberField(TEXT("place"), Me->Place);
			O->SetNumberField(TEXT("metres"), Me->Spot.S);
			O->SetNumberField(TEXT("style_points"), Race->GetScore());
			if (const auto Shot = FRaceMoment::Take(*Race, What); Shot && FMoments::Write(To / TEXT("moment.json"), Shot.ToSharedRef()))
				O->SetStringField(TEXT("moment"), TEXT("moment.json"));
		}
	}
	if (Log)
	{
		O->SetArrayField(TEXT("last_seconds"), Log->LastSeconds());
		if (R && !Log->FileNow().IsEmpty()) O->SetStringField(TEXT("round"), FPaths::GetCleanFilename(Log->FileNow()));
	}
	TArray<TSharedPtr<FJsonValue>> F1;
	if (const UTunePanel* P = Panel(W)) for (const FTuneDifference& D : P->Differences()) F1.Add(MakeShared<FJsonValueString>(D.Page + TEXT(": ") + D.Name + TEXT(" = ") + D.Text));
	O->SetArrayField(TEXT("f1"), F1);
	// Never in the way of somebody else's picture.
	if (!FScreenshotRequest::IsScreenshotRequested()) { FScreenshotRequest::RequestScreenshot(To / TEXT("picture.png"), true, false); O->SetStringField(TEXT("picture"), TEXT("picture.png")); }
	if (!Save(To / TEXT("problem.json"), O)) UE_LOG(LogTemp, Warning, TEXT("The problem can't be written: %s"), *To);
	bOld = true;
	LastFolder = To;
	return To;
}

void FProblems::Press(UWorld* W)
{
	using namespace ProblemKey;
	if (bTyping || ShowIn > 0.f || !W) return;
	if (UPlayLog* Log = UPlayLog::Get(W)) Log->WriteNow();
	Place = Report(W, Kinds[0], FString());
	Kind = 0; Words.Reset();
	if (FProblemZip::On()) Zips.Add({ Place });
	if (bAsks) ShowIn = 0.25f; // after the picture, so the question isn't in it
	else if (UTunePanel* P = Panel(W)) P->Say(TEXT("Written down"));
}

void FProblems::Show(UWorld* W)
{
	using namespace ProblemKey;
	static const FDelegateHandle OnTearDown = FWorldDelegates::OnWorldBeginTearDown.AddLambda([](UWorld* Closing) { ClearBox(Closing); });
	static const FDelegateHandle OnExit = FCoreDelegates::OnPreExit.AddLambda([] { ClearBox(nullptr); });
	UGameViewportClient* View = W->GetGameViewport();
	if (!View) return;
	bTyping = true;
	// 3, 2, 1 stands still as well, but it ends by itself while somebody types.
	const ARoundGame* Now = Round(W);
	// The race can start or end its own pause while the question is up. Check it again when the player answers.
	bStoodStill = W->IsPaused() && !RaceHolds(W) && !(Now && Now->CountDown() > 0.f);
	Box = SNew(SBox).HAlign(HAlign_Center).VAlign(VAlign_Center).Visibility(EVisibility::HitTestInvisible)
	[
		SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush")).BorderBackgroundColor(FLinearColor(0.012f, 0.03f, 0.055f, 0.94f)).Padding(FMargin(36, 24))
		[
			SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold", 20)).ColorAndOpacity(FLinearColor(1.f, 0.72f, 0.1f)).WrapTextAt(900.f).Text_Lambda([]
			{
				return FText::FromString(FString(Kinds[Kind]) + TEXT(", written down with a picture. A few words?\n\n") + Words + TEXT("_\n\nEnter: done     Tab: problem, annoying, great or idea     Escape: no words") + (Zips.IsEmpty() ? TEXT("") : TEXT("\n\nThen there's a zip on your desktop that you can send. The game itself sends nothing.")));
			})
		]
	];
	BoxWorld = W;
	View->AddViewportWidgetContent(Box.ToSharedRef(), 102);
	UGameplayStatics::SetGamePaused(W, true);
	if (const APlayerController* C = W->GetFirstPlayerController()) if (ABuggyPawn* Car = Cast<ABuggyPawn>(C->GetPawn())) Car->ForgetKeys();
}

void FProblems::Finish(UWorld* W, bool bWords)
{
	using namespace ProblemKey;
	bTyping = false;
	if (UGameViewportClient* View = W ? W->GetGameViewport() : nullptr; View && Box) View->RemoveViewportWidgetContent(Box.ToSharedRef());
	Box.Reset();
	BoxWorld.Reset();
	const FString File = Place / TEXT("problem.json");
	if (const TSharedPtr<FJsonObject> O = Load(File)) { O->SetStringField(TEXT("kind"), Kinds[Kind]); O->SetStringField(TEXT("words"), bWords ? Words.TrimStartAndEnd() : FString()); Save(File, O.ToSharedRef()); }
	bOld = true;
	// While the world still stands, so nobody drives through the moment it takes.
	const bool bZips = !Zips.IsEmpty();
	ZipsNow(W, 0.f);
	// The round may have its own reason to stand still.
	const ARoundGame* R = Round(W);
	if (W && !bStoodStill && !RaceHolds(W) && !(R && (R->IsPaused() || R->IsBuilding() || R->IsPicking() || R->CountDown() > 0.f))) UGameplayStatics::SetGamePaused(W, false);
	if (UTunePanel* P = Panel(W); P && !bZips) P->Say(TEXT("Written down"));
}

bool FProblems::Key(UWorld* W, const FKeyEvent& E)
{
	using namespace ProblemKey;
	const FKey K = E.GetKey();
	if (K == EKeys::F3) { if (!E.IsRepeat() && !bTyping) Press(W); return true; }
	if (!bTyping) return false;
	if (K == EKeys::Enter || K == EKeys::Escape) { if (!E.IsRepeat()) Finish(W, K == EKeys::Enter); return true; }
	if (K == EKeys::Tab) { Kind = (Kind + 1) % 4; return true; }
	if (K == EKeys::BackSpace) { Words = Words.LeftChop(1); return true; }
	if (K.IsGamepadKey()) return true;
	// The letter on the key, in whatever language the keyboard speaks. No focus moves, so the game can't lose its keys over it.
	const TCHAR Letter = (TCHAR)E.GetCharacter();
	if (Letter >= 32 && FChar::IsPrint(Letter) && Words.Len() < 400) Words.AppendChar(E.IsShiftDown() ? FChar::ToUpper(Letter) : FChar::ToLower(Letter));
	return true;
}

// ---------------------------------------------------------------- going back to one

const TArray<TPair<FString, FString>>& FProblems::Moments()
{
	using namespace ProblemKey;
	static TArray<TPair<FString, FString>> List;
	if (!bOld) return List;
	bOld = false;
	List.Reset();
	const FString From = UPlayLog::Folder(TEXT("Problems"));
	TArray<FString> Names;
	IFileManager::Get().FindFiles(Names, *(From / TEXT("*")), false, true);
	Names.Sort([](const FString& A, const FString& B) { return B < A; });
	for (const FString& One : Names)
	{
		if (List.Num() >= 40) break;
		if (!FPaths::FileExists(From / One / TEXT("moment.json"))) continue;
		const TSharedPtr<FJsonObject> O = Load(From / One / TEXT("problem.json"));
		FString Said, Type;
		if (O) { O->TryGetStringField(TEXT("words"), Said); O->TryGetStringField(TEXT("kind"), Type); }
		List.Add({ From / One / TEXT("moment.json"), One.Mid(5, 11) + TEXT(" ") + (Said.IsEmpty() ? Type : Said.Left(40)) });
	}
	// Somebody can also put moments here for others to look at.
	const FString Given = UPlayLog::Folder(TEXT("Moments"));
	if (FPaths::DirectoryExists(Given)) for (const FString& One : FMoments::Find(Given)) List.Add({ One, FPaths::GetBaseFilename(One) });
	return List;
}

bool FProblems::GoTo(UWorld* W, const FString& File, FString& Why)
{
	using namespace ProblemKey;
	GoesTo.Reset();
	const TSharedPtr<FJsonObject> Is = FMoments::Read(File);
	if (!Is) { Why = TEXT("the file is missing or broken"); return false; }
	if (Is->HasField(TEXT("race"))) return FRaceMoment::Travel(W, Is.ToSharedRef(), Why);
	ARoundGame* R = Round(W);
	const FName Map = FMoments::MapOf(*Is);
	if (!R || R->MapName() != Map)
	{
		if (!ADriveMap::Travel(W, Map)) { Why = FString::Printf(TEXT("the map %s doesn't open"), *Map.ToString()); return false; }
		GoesTo = File; Ready = 0.f;
		return true;
	}
	SMenuScreens* Menu = Player(W)->Menu();
	const uint8 WasMood = R->Mood;
	R->Mood = 0;
	if (!FMoments::Start(*R, Is.ToSharedRef(), Why)) { R->Mood = WasMood; return false; }
	if (Menu) Menu->Open(EMenu::None);
	return true;
}

void FProblems::Tick(UWorld* W, float Real)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_FProblems_Tick);
	using namespace ProblemKey;
	if (!W) return;
	Count(W);
	if ((SinceWhere += Real) > 1.f) { SinceWhere = 0.f; Remember(W); }
	if (ShowIn > 0.f && (ShowIn -= Real) <= 0.f) Show(W);
	// Without the question, or when the map changed while it was open. After three seconds it goes without a picture.
	if (!bTyping && ShowIn <= 0.f) ZipsNow(W, Real);
	// The countdown after a pause must not start the world while somebody is typing.
	if (bTyping && !W->IsPaused()) UGameplayStatics::SetGamePaused(W, true);
	if (GoesTo.IsEmpty()) return;
	const ARoundGame* R = Round(W);
	Ready = R && R->Crowd() && R->Car() ? Ready + Real : 0.f;
	if (Ready < 1.f) return; // the new level gets a second to settle
	const FString File = GoesTo;
	FString Why;
	// Never travels twice for the same one.
	const TSharedPtr<FJsonObject> Is = FMoments::Read(File);
	GoesTo.Reset();
	if (Is && FMoments::MapOf(*Is) == R->MapName() && GoTo(W, File, Why)) return;
	if (UTunePanel* P = Panel(W)) P->Say(TEXT("Can't go there: ") + (Why.IsEmpty() ? FString(TEXT("the map didn't open")) : Why), 4.f);
}

// ---------------------------------------------------------------- the F1 menu

namespace ProblemKey
{
	static int32 Which = 0;
	static void Explore(UTunePanel& Me, const TCHAR* Part)
	{
		const FString Folder = FPaths::ConvertRelativePathToFull(UPlayLog::Folder(Part));
		if (!FPaths::DirectoryExists(Folder)) { Me.Say(TEXT("Nothing there yet")); return; }
		FPlatformProcess::ExploreFolder(*Folder);
	}

	static FTunePageMaker Page(TEXT("Problems"), 2, [](FTunePage& P, UTunePanel& TheMenu)
	{
		UTunePanel* Me = &TheMenu;
		P.Action(TEXT("Something is wrong, annoying or great"), [Me] { FProblems::Press(Me->World()); }, [] { return FString(TEXT("F3")); });
		P.Switch(TEXT("F3 asks for a few words"), "ProblemAsks", [] { return FProblems::bAsks; }, [](bool b) { FProblems::bAsks = b; });
		P.Switch(TEXT("F3 also puts a zip on the desktop, to send"), "ProblemZip", [] { return FProblemZip::On(); }, [](bool b) { FProblemZip::On() = b; });
		P.Action(TEXT("Put the last one on the desktop as a zip"), [Me]
		{
			if (ProblemKey::LastFolder.IsEmpty()) { Me->Say(TEXT("None yet since the game started. F3 keeps one")); return; }
			ProblemKey::MakeZip(Me, ProblemKey::LastFolder);
		});
		P.Choice(TEXT("Go back to a kept moment (Enter)"), NAME_None, [] { TArray<FString> L; for (const TPair<FString, FString>& M : FProblems::Moments()) L.Add(M.Value); if (L.IsEmpty()) L.Add(TEXT("none yet")); return L; }, [] { return Which; }, [](int32 I) { Which = I; })
			.OnEnter([Me]
			{
				const TArray<TPair<FString, FString>>& All = FProblems::Moments();
				if (!All.IsValidIndex(Which)) { Me->Say(TEXT("None yet. F3 keeps one")); return; }
				const FString File = All[Which].Key;
				FString Why;
				if (!FProblems::GoTo(Me->World(), File, Why)) Me->Say(TEXT("Can't go there: ") + Why, 4.f);
			});
		P.Action(TEXT("Look for new moments in the folder"), [Me] { FProblems::LookAgain(); Which = 0; Me->Say(FString::Printf(TEXT("%d moments"), FProblems::Moments().Num())); }, [] { return FString::FromInt(FProblems::Moments().Num()); });
		P.Action(TEXT("Open the folder"), [Me] { Explore(*Me, TEXT("Problems")); });
	});

	static FTunePageMaker Rounds(TEXT("Your rounds"), 3, [](FTunePage& P, UTunePanel& TheMenu)
	{
		UTunePanel* Me = &TheMenu;
		P.Switch(TEXT("Write my rounds down, only on this PC"), "PlayLog", [] { return UPlayLog::bOn; }, [](bool b) { UPlayLog::bOn = b; });
		P.Switch(TEXT("Black box for slow moments (10 s memory)"), "BlackBox", [] { return FFrameBlackBox::bEnabled; }, [](bool b) { FFrameBlackBox::bEnabled = b; }).Starts(1).EveryCar();
		P.Number(TEXT("A picture is slow when it takes longer than"), TEXT("ms"), "SlowPicture", 1, 10, 100, 0, [] { return UPlayLog::SlowMs; }, [](double V) { UPlayLog::SlowMs = V; }).Starts(25);
		P.Number(TEXT("Adaptive spike ratio vs neighbors"), TEXT("x"), "SpikeRatio", 0.1, 1.3, 4.0, 1, [] { return double(FFrameBlackBox::SpikeMultiplier); }, [](double V) { FFrameBlackBox::SpikeMultiplier = float(V); }).Starts(1.85).EveryCar();
		P.Action(TEXT("Black box right now"), [] {}, [Me] { const UPlayLog* L = UPlayLog::Get(Me->World()); return L ? L->BlackBoxStatus() : FString(); }).OnlyShown();
		P.Action(TEXT("This round, or the last one"), [Me] { Explore(*Me, TEXT("Runs")); }, [Me] { const UPlayLog* L = UPlayLog::Get(Me->World()); return L ? L->Told() : FString(); });
	});
}
