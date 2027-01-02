#include "MenuTest.h"
#include "MenuWay.h"
#if WITH_EDITOR
#include "ShaderCompiler.h"
#include "StaticMeshCompiler.h"
#include "TextureCompiler.h"
#endif
#include "GameModes.h"
#include "MapMusic.h"
#include "ModeMusic.h"
#include "RoundController.h"
#include "TideBoard.h"
#include "TideCrew.h"
#include "TideCareer.h"
#include "TideMaker.h"
#include "TideWorld.h"
#include "GameSettings.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundWave.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Components/AudioComponent.h"
#include "SoundBoard.h"
#include "UObject/StrongObjectPtr.h"

/** For films made on a computer without sound: -TideNotes writes down what would be heard and when, so that it can be mixed in afterwards. */
static bool Notes() { static const bool bOn = FParse::Param(FCommandLine::Get(), TEXT("TideNotes")); return bOn; }

/** What has been heard stays loaded while the board is there. Otherwise the game waits for the disk at every shot. */
static TMap<FString, TStrongObjectPtr<USoundWave>> Heard;

void FTideBoard::Play(SMenuScreens& M, const TCHAR* Name, int32 Versions, float Volume)
{
	// Until the import has brought them, a game ends with the main game's tunes.
	const FString End = (Name == FStringView(TEXT("music_tide_win")) ? FModeMusic::Tune(FModeMusic::ETune::TideWin) : Name == FStringView(TEXT("music_tide_lose")) ? FModeMusic::Tune(FModeMusic::ETune::TideLose) : FName()).ToString();
	if (FCString::Strncmp(Name, TEXT("music_tide"), 10) == 0) Name = *End;
	// Twenty towers would drown everything, so each sound has to wait a moment before it comes again.
	static TMap<FString, double> Last;
	double& Then = Last.FindOrAdd(Name, -1.);
	if (M.Now - Then < .09 && M.Now >= Then) return;
	Then = M.Now;
	// On the island the sound table decides how many of them there may be. The film notes need the name of every file, so they go the other way.
	if (FTideSound::Ears && !Notes()) { FTideSound::Ears->Play(Name, nullptr, Volume); return; }
	const FString File = Versions > 1 ? FString::Printf(TEXT("%s_%02d"), Name, FMath::RandRange(1, Versions)) : FString(Name);
	if (Notes()) UE_LOG(LogTemp, Display, TEXT("NOTE %.3f %s %.3f"), Sign::FilmTime, *File, Volume);
	TStrongObjectPtr<USoundWave>& Sound = Heard.FindOrAdd(File);
	if (!Sound) Sound.Reset(LoadObject<USoundWave>(nullptr, *FString::Printf(TEXT("/Game/Art/Sound/%s.%s"), *File, *File), nullptr, LOAD_NoWarn | LOAD_Quiet));
	if (Sound && M.Owner.IsValid()) UGameplayStatics::PlaySound2D(M.Owner.Get(), Sound.Get(), FGameSettings::Live.Effects * Volume);
}

void FTideSound::Hum(const TCHAR* Name, float Want, float Dt) { if (Ears) Ears->Hum(Name, Want, Dt); }
float FTideSound::Talk() { return FGameSettings::Live.bTalk ? FGameSettings::Live.Voice : 0.f; }

void Ribbon(const Sign::FPainter& P, const TArray<FVector2f>& Path, float Thick, const FLinearColor& Color)
{
	// One long pill for each piece. Slate's own lines go wrong when they are this thick: blocks stick out at the ends and ticks show in the bends.
	++P.Layer;
	for (int I = 1; I < Path.Num(); ++I)
	{
		const FVector2f A = Path[I-1], B = Path[I], Size(FVector2f::Distance(A,B)+Thick,Thick);
		P.Group((A+B)*.5f-Size*.5f,Size,1,FMath::RadiansToDegrees(FMath::Atan2(B.Y-A.Y,B.X-A.X)),{.5f,.5f}).FillSame({0,0},Size,Color,Thick*.5f);
	}
}

namespace
{
	/** Held here and not on the board, so that the browser version needs none of it. */
	TStrongObjectPtr<UAudioComponent> Band_[FTideBoard::Parts], Sea_;
	FName Around_;
	int32 Piece_ = -1;
	/** Where each song goes on, where this one began and when, and whether the band can be heard. */
	TMap<int32, float> Left_;
	float From_ = 0;
	double Since_ = 0;
	bool bRings_ = false;
	/** Each island sounds like the map it looks like. Turned ones start with the second songs, so no two sound the same. */
	struct FTune { FName Place; bool bTurned; };
	const FTune Tunes_[Tide::Maps] = { { "Coast", false }, { "Ship", false }, { "Corn", false }, { "Redwater", false }, { "Airport", false }, { "Coast", true }, { "Dam", true },
		{ "Ski", false }, { "Ship", true }, { "Dam", false }, { "Moon", false }, { "Redwater", true }, { "Airport", true },
		{ "Ship", false }, { "Coast", false }, { "Airport", false }, { "Dam", true }, { "Corn", false }, { "Dam", false }, { "Ski", true }, { "Redwater", false }, { "Ship", true }, { "Corn", false }, { "Coast", true }, { "Corn", true } };
	USoundWave* Tone(FName Name) { return LoadObject<USoundWave>(nullptr, *FString::Printf(TEXT("/Game/Art/Sound/%s.%s"), *Name.ToString(), *Name.ToString()), nullptr, LOAD_NoWarn | LOAD_Quiet); }
	void Silence() { bRings_ = false; for (auto& C : Band_) if (C) { C->Stop(); C.Reset(); } if (Sea_) { Sea_->Stop(); Sea_.Reset(); } }
}

FTideBoard::~FTideBoard()
{
	if (Live == this) Live = nullptr;
	Silence();
	Heard.Empty();
}

int32 FTideBoard::Song() const
{
	if (FMapMusic::OnlyPiece > 0) return FMapMusic::OnlyPiece - 1;
	const FTune& Tune = Tunes_[FMath::Clamp(Island, 0, Tide::Maps - 1)];
	bool bKing = false;
	for (const auto& Some : Game.Next().Coming) bKing |= Some.Type == Tide::King;
	return FModeMusic::TidePiece(Tune.Place, Game.Wave + int32(Game.State == Tide::Phase::Ready) + 2 * int32(Tune.bTurned), bKing);
}

void FTideBoard::Band()
{
	if (Notes()) { FString Line; for (float V : Mixed) Line += FString::Printf(TEXT(" %.2f"), V); UE_LOG(LogTemp, Display, TEXT("BAND %.3f%s"), Sign::FilmTime, *Line); }
	if (bSetup) { float Most = 0; for (float V : Mixed) Most = FMath::Max(Most,V); if (Most <= 0) { Silence(); return; } }
	UWorld* World = GEngine && GEngine->GameViewport ? GEngine->GameViewport->GetWorld() : nullptr;
	if (!World || !GEngine->UseSound()) return;
	// The sea never stops. Down in the car it is all around.
	const FTune& Tune = Tunes_[Island == Tide::Homemade ? Tide::DressOf(Tide::Installed().Look) : FMath::Clamp(Island, 0, Tide::Maps - 1)];
	if (const FName Around = FMapMusic::Surroundings(Tune.Place); Around != Around_ || !Sea_)
	{
		if (Sea_) { Sea_->Stop(); Sea_.Reset(); }
		Around_ = Around;
		USoundWave* S = Tone(Around); if (!S) S = Tone("beach_loop");
		if (S)
			if (UAudioComponent* C = UGameplayStatics::SpawnSound2D(World, S, .0001f, 1.f, 0.f, nullptr, true, false)) { C->bIsUISound = true; Sea_.Reset(C); }
	}
	if (Sea_) Sea_->SetVolumeMultiplier(FMath::Max((bSetup ? .2f : bWheel ? .55f : .35f) * Surf * FGameSettings::Live.Effects, .0001f));
	// Every wave may bring the other song of the place. It changes while nobody hears the band, between two waves.
	float Aloud = 0; for (int I = 1; I < Parts; ++I) Aloud = FMath::Max(Aloud, Mixed[I]);
	const bool bStarts = Aloud > 0.f && !bRings_;
	if (Aloud <= 0.f && bRings_ && Piece_ >= 0) Left_.Add(Piece_, FModeMusic::GoesOnAt(From_ + float(FPlatformTime::Seconds() - Since_)));
	bRings_ = Aloud > 0.f;
	if (Aloud <= 0.f || Piece_ < 0)
	{
		int32 Piece = Song();
		for (int32 Try = 0; !Tone(FMapMusic::Layer(Piece, 0)) && Try < 3; ++Try) Piece = FMapMusic::Instead(Tune.Place, Piece);
		if (Piece != Piece_)
		{
			for (int I = 1; I < Parts; ++I) if (Band_[I]) { Band_[I]->Stop(); Band_[I].Reset(); }
			Piece_ = Piece;
			UE_LOG(LogTemp, Display, TEXT("Battle music: %s, wave %d: %s"), UTF8_TO_TCHAR(Tide::Islands[Island].Name), Game.Wave + 1, *FMapMusic::Layer(Piece, 0).ToString());
		}
	}
	for (int I = 0; I < Parts; ++I)
	{
		// All start in the same moment and stay in step. One that isn't wanted is only too quiet to hear.
		if (!Band_[I])
			if (USoundWave* S = Tone(I ? FMapMusic::Layer(Piece_, I - 1) : FModeMusic::Tune(FModeMusic::ETune::TideBuild)))
				if (UAudioComponent* C = UGameplayStatics::SpawnSound2D(World, S, .0001f, 1.f, 0.f, nullptr, true, false)) { C->bIsUISound = true; Band_[I].Reset(C); }
		if (Band_[I]) Band_[I]->SetVolumeMultiplier(FMath::Max(Mixed[I] * Tunes * FTideSound::Song() * FGameSettings::Live.Music, .0001f));
	}
	if (!bStarts) return;
	// A wave is a new part of the song, from its first beat. Waves are shorter than songs, so without this nobody would hear how one goes on.
	From_ = FModeMusic::bGoesOn ? Left_.FindRef(Piece_) : 0.f; Since_ = FPlatformTime::Seconds();
	for (int I = 1; I < Parts; ++I) if (Band_[I]) Band_[I]->Play(From_);
}

void SMenuScreens::MouseUp()
{
	bDragging = bFinger = bFingerMoved = false; FingerSlider = NAME_None;
	if (Page == EMenu::Defense && Defense && !bAsking) Defense->LetGo(*this);
}

/** Where the mouse has to be for a place on the island or a button. In the real level the camera says where a place is. */
FVector2f AMenuTest::Aimed(float X, float Y) const
{
	const SMenuScreens& M = *Menu;
	if (M.Defense && !M.Defense->bSetup && FTideBoard::Eye && X < 1450 && Y > 113 && Y < 961) return FTideBoard::Eye->Spot({ X, Y });
	return FVector2f(X + (M.W - 1920) * .5f, Y);
}

void AMenuTest::FillTide()
{
	// -TideBlind draws only the buttons. A whole game takes minutes then and not hours on a computer without a graphics card, and every click still goes through the real camera.
	if (FParse::Param(FCommandLine::Get(), TEXT("TideBlind"))) SMenuScreens::bBlind = true;
	if (Name == TEXT("tidetrip")) { FillTideTrip(); return; }
	if (FillTideModes()) return;
	if (Name == TEXT("tideweek")) { FillTideWeek(); return; }
	if (Name == TEXT("tidemenus")) { FillTideMenus(); return; }
	if (Name == TEXT("tidepad"))
	{
		// Straight in the level, with nothing but a gamepad: a tower, a wave, the tower chosen and upgraded, and out again.
		const auto On = [this] { return Menu->Current() == EMenu::Defense && Menu->Defense ? Menu->Defense.Get() : nullptr; };
		const auto Keys = [this](FKey Key, int Times) { return TFunction<void()>([this, Key, Times] { for (int I = 0; I < Times; ++I) Press(Key); }); };
		Stops = {
			{ TEXT("islands"), 3.f, [] {}, [On] { return On() && On()->bSetup; } },
			{ TEXT("start"), 2.f, [this] { Point("StartTide"); Press(EKeys::Gamepad_FaceButton_Bottom); }, [On] { return On() && !On()->bSetup; } },
			{ TEXT("tool"), 1.f, Keys(EKeys::Gamepad_RightShoulder, 1), [On] { return On() && On()->Tool >= 0; } },
			{ TEXT("move"), 1.f, Keys(EKeys::Gamepad_DPad_Down, 8), [On] { return On() && On()->bStick && On()->Cursor.Y > 500; } },
			{ TEXT("built"), 2.f, Keys(EKeys::Gamepad_FaceButton_Bottom, 1), [On] { return On() && On()->Game.Built() == 1; } },
			{ TEXT("chosen"), 1.f, Keys(EKeys::Gamepad_FaceButton_Bottom, 1), [On] { return On() && On()->Selected == 0; } },
			{ TEXT("upgrade"), 1.f, [this, On] { if (On()) On()->Game.Coins += 500; Press(EKeys::Gamepad_LeftShoulder); }, [On] { return On() && On()->Game.Built() && On()->Game.Towers[0].A == 1; } },
			{ TEXT("goal"), 1.f, [On, Press_ = Keys(EKeys::Gamepad_FaceButton_Left, 2)] { if (On()) On()->Game.Coins = 0; Press_(); }, [On] { return On() && On()->Game.Built() && On()->Game.Towers[0].Goal[0] == 3; } },
			{ TEXT("no_goal"), .5f, Keys(EKeys::Gamepad_FaceButton_Left, 4), [On] { return On() && On()->Game.Built() && On()->Game.Towers[0].Goal[0] == 0; } },
			{ TEXT("wave"), 2.f, Keys(EKeys::Gamepad_Special_Right, 1), [On] { return On() && On()->Game.State == Tide::Phase::Running; } },
			{ TEXT("fast"), 1.f, Keys(EKeys::Gamepad_LeftThumbstick, 1), [On] { return On() && On()->Speed == 2; } },
			{ TEXT("nothing_chosen"), 1.f, Keys(EKeys::Gamepad_FaceButton_Right, 1), [On] { return On() && On()->Selected < 0; } },
			{ TEXT("ask"), 1.f, Keys(EKeys::Gamepad_FaceButton_Right, 1), [this] { return Menu->bAsking; } },
		};
		return;
	}
	if (Name == TEXT("tidefilm") || Name == TEXT("tideworld") || Name == TEXT("tideisles") || Name == TEXT("tidespeed")) { FillTideFilm(); return; }
	if (Name == TEXT("tidewin") || Name == TEXT("tidelose")) { FillTideGame(Name == TEXT("tidewin")); return; }
	const auto Open = [this] { return Menu->Current() == EMenu::Defense && Menu->Defense.IsValid(); };
	const auto Go = [this](FName Id) { return TFunction<void()>([this,Id] { Point(Id); Press(EKeys::Enter); }); };
	const auto Click = [this](float X, float Y)
	{
		return TFunction<void()>([this,X,Y]
		{
			Then([this,X,Y] { Menu->MouseMoved(Aimed(X, Y)*Player->ViewScale()*Menu->Fit); });
			Press(EKeys::LeftMouseButton);
		});
	};
	/** A button by its name, wherever the page has it. */
	const auto Tap = [this](FName Id)
	{
		return TFunction<void()>([this, Id]
		{
			const FVector2f At = Menu->Spots.MiddleOf(Id);
			Then([this, At] { Menu->MouseMoved(At * Player->ViewScale() * Menu->Fit); });
			Press(EKeys::LeftMouseButton);
		});
	};
	const auto Count = [this,Open](int N) { return TFunction<bool()>([this,Open,N] { return Open() && Menu->Defense->Game.Built() == N; }); };
	Stops = {
		{ TEXT("title"), 1.8f, [] {}, [this] { return Menu->Current() == EMenu::Title && Menu->Spots.MiddleOf("Modes").X>0; } },
		{ TEXT("modes"), 1.3f, Go("Modes"), [this] { return Menu->Current() == EMenu::Modes; } },
		{ TEXT("island"), 1.8f, Go("TowerDefense"), Open },
		{ TEXT("board"), 1.1f, Go("StartTide"), Count(0) },
		{ TEXT("wallet"), .1f, [this] { Menu->Defense->Game.Coins += 1500; }, Count(0), false },
		{ TEXT("pick"), .7f, Tap("TideKit0"), Open },
		{ TEXT("cannon"), 1.3f, Click(385,365), Count(1) },
		{ TEXT("wave"), 2.3f, Tap("Send"), [this,Open] { return Open() && Menu->Defense->Game.State == Tide::Phase::Running; } },
		{ TEXT("panel"), .8f, Click(385,365), [this,Open] { return Open() && Menu->Defense->Selected == 0; } },
		{ TEXT("shoot"), 2.3f, [this] { for (int I = 0; I < 3; ++I) Press(EKeys::Q); }, [this,Open] { return Open() && Menu->Defense->Game.Built() && Menu->Defense->Game.Towers[0].A == 3; } },
		{ TEXT("tray"), .7f, Tap("Clear"), Count(1) },
		{ TEXT("zap"), .7f, Tap("TideKit3"), Count(1) },
		{ TEXT("lightning"), 2.5f, Click(591,350), Count(2) },
		{ TEXT("second"), .7f, Click(591,350), [this,Open] { return Open() && Menu->Defense->Selected == 1; } },
		{ TEXT("power"), 5.8f, [this] { for (int I = 0; I < 3; ++I) Press(EKeys::E); Press(EKeys::Tab); }, [this,Open] { return Open() && Menu->Defense->Game.Built() == 2 && Menu->Defense->Game.Towers[1].B == 3; } },
		{ TEXT("merge"), 1.f, [this] { Press(EKeys::M); }, Count(2) },
		{ TEXT("eel"), 3.f, Click(385,365), [this,Open] { return Open() && Menu->Defense->Game.Built()==1 && Menu->Defense->Game.Towers[0].Merge==2; } },
		{ TEXT("speed"), 3.f, [this] { Press(EKeys::Tab); }, Count(1) },
		{ TEXT("shore"), 4.f, Tap("Clear"), Count(1) }
	};
	Stops.Append({
		{ TEXT("pause"), .6f, [this] { Press(EKeys::SpaceBar); }, Open },
		{ TEXT("back"), .5f, [this] { Press(EKeys::Escape); }, [this] { return Menu->bAsking; } },
		{ TEXT("leave"), .6f, [this] { if (Menu->bAsking) Menu->Answer(true); }, [this,Open] { return Open() && Menu->Defense->bSetup; } },
		{ TEXT("home"), .7f, [this] { Press(EKeys::Escape); Press(EKeys::Escape); }, [this] { return Menu->Current()==EMenu::Title && !Menu->Defense; } }
	});
	InTheLevel();
}

/** Straight in the level, every page around the fight once, with the live islands behind them. Somebody who has played a while. */
void AMenuTest::FillTideMenus()
{
	using EView = FTideBoard::EView;
	const auto Go = [this](FName Id) { return TFunction<void()>([this, Id] { Point(Id); Press(EKeys::Enter); }); };
	const auto At = [this](EView View) { return TFunction<bool()>([this, View] { return Menu->Current() == EMenu::Defense && Menu->Defense && Menu->Defense->bSetup && Menu->Defense->View == View; }); };
	const auto Leave = [this] { Press(EKeys::Escape); };
	Stops = {
		{ TEXT("new"), 6.f, [] {}, At(EView::Islands) },
		{ TEXT("islands"), 3.f, [this]
			{
				if (!Menu->Defense) return;
				FTideBoard& B = *Menu->Defense; B.bPretend = true;
				for (int I = 0; I < 7; ++I) { B.Best[I][0] = 3; B.Best[I][1] = I % 3 + 1; B.Farthest[I][1] = 20; }
				B.Best[0][2] = 2; B.Gifted = 30; B.JobsDone[1] = 5; B.Medals[0] = 22; B.Toll[0] = 400; B.Toll[1] = 90; B.Toll[3] = 20; B.Crew = Tide::Kinds; B.Level = 1;
				Menu->PageAt = Menu->Now;
			}, [this] { return Menu->Spots.MiddleOf("FreePlay").X > 0; } },
		{ TEXT("fourth"), 6.f, Go("Island3"), At(EView::Islands) },
		{ TEXT("rules"), 1.5f, Go("Rules"), [this] { return Menu->Defense && Menu->Defense->bRules; } },
		{ TEXT("workshop"), 1.5f, [Leave, Go] { Leave(); Go("Workshop")(); }, At(EView::Workshop) },
		{ TEXT("souvenirs"), 1.5f, [Leave, Go] { Leave(); Go("Souvenirs")(); }, At(EView::Souvenirs) },
		{ TEXT("book"), 1.5f, [Leave, Go] { Leave(); Go("Book")(); }, At(EView::Book) },
		{ TEXT("today"), 3.f, [Leave, Go] { Leave(); Go("Today")(); }, At(EView::Today) },
		{ TEXT("islands_again"), 3.f, Leave, At(EView::Islands) },
		// Steep from above, for an island whose postcard has no photo yet: -TidePhoto=12. The free part between the signs is the photo.
		{ TEXT("photo"), 5.f, [this] { int32 Which = 12; FParse::Value(FCommandLine::Get(), TEXT("TidePhoto="), Which); ATideWorld::Pitch = 66.f; if (Menu->Defense) { Menu->Defense->Island = Which; Menu->Defense->Level = 1; } }, At(EView::Islands) },
	};
	WaitForPictures();
}

/** Every stop waits until its pictures are there, however slow the machine is, and gives up after a minute and a half. */
void AMenuTest::WaitForPictures(int32 Count)
{
	const TSharedRef<int32> Calm = MakeShared<int32>(0);
	const TSharedRef<double> From = MakeShared<double>(0.);
	for (FStop& S : Stops)
	{
		if (--Count < 0) return;
		S.Do = [Do = MoveTemp(S.Do), Calm, From] { *Calm = 0; *From = FPlatformTime::Seconds(); if (Do) Do(); };
		S.When = [Calm, From, Least = S.Seconds]
		{
			bool bBusy = IsAsyncLoading();
#if WITH_EDITOR
			bBusy |= GShaderCompilingManager->IsCompiling() || FTextureCompilingManager::Get().GetNumRemainingTextures() || FStaticMeshCompilingManager::Get().GetNumRemainingMeshes();
#endif
			*Calm = bBusy ? 0 : *Calm + 1;
			return *Calm > 3 && FPlatformTime::Seconds() - *From > Least;
		};
		S.Seconds = FMath::Max(S.Seconds, 90.f);
	}
}

/** From the title through the modes into the level of tower defense, a tower there with the mouse, and back home. Every level starts the test anew, so it remembers which leg it is on. */
void AMenuTest::FillTideTrip()
{
	static int32 Leg = 0;
	const auto Go = [this](FName Id) { return TFunction<void()>([this, Id] { Point(Id); Press(EKeys::Enter); }); };
	const auto In = [this] { return FTideBoard::Eye && Menu->Current() == EMenu::Defense && Menu->Defense; };
	const auto Click = [this](float X, float Y) { return TFunction<void()>([this, X, Y] { Then([this, X, Y] { Menu->MouseMoved(Aimed(X, Y) * Player->ViewScale() * Menu->Fit); }); Press(EKeys::LeftMouseButton); }); };
	if (Leg++ == 0) Stops = {
		{ TEXT("title"), 1.8f, [] {}, [this] { return Menu->Current() == EMenu::Title; } },
		{ TEXT("modes"), 1.3f, Go("Modes"), [this] { return Menu->Current() == EMenu::Modes; } },
		{ TEXT("on_the_way"), .8f, Go("TowerDefense"), [] { return FMenuWay::Leaving(); } },
		{ TEXT("never_left"), 600.f, [] {}, [] { return false; } }
	};
	if (Leg == 1) WaitForPictures(2);
	else if (Leg == 2) Stops = {
		{ TEXT("there"), 6.f, [] {}, [this, In] { return In() && Menu->Defense->bSetup; } },
		{ TEXT("start"), 3.f, Go("StartTide"), [this, In] { return In() && !Menu->Defense->bSetup; } },
		{ TEXT("pick"), 2.f, [this] { Press(EKeys::One); }, [this, In] { return In() && Menu->Defense->Tool >= 0; } },
		{ TEXT("built"), 4.f, Click(385, 365), [this, In] { return In() && Menu->Defense->Game.Built() == 1; } },
		{ TEXT("ask"), 1.f, [this] { Press(EKeys::Escape); }, [this] { return Menu->bAsking; } },
		{ TEXT("islands_again"), 3.f, [this] { if (Menu->bAsking) Menu->Answer(true); }, [this, In] { return In() && Menu->Defense->bSetup; } },
		{ TEXT("never_home"), 600.f, [this] { Press(EKeys::Escape); }, [] { return false; } }
	};
	else Stops = { { TEXT("home"), 3.f, [] {}, [this] { return !FTideBoard::Eye && Menu->Current() == EMenu::Modes; } } };
}

/** The title and the way home are in another level. So a test that starts on the island begins at its first page and ends there. */
void AMenuTest::InTheLevel()
{
	if (!Tide::InLevel(GetWorld())) return;
	Stops.RemoveAt(0, 2);
	Stops[0].Do = [this] { if (Name == TEXT("tidefilm")) FTideBoard::bAll = true; };
	if (Stops.Last().Name == TEXT("home")) Stops.Pop();
}

/** Plays the way somebody with a mouse does: every purchase is a click on the tray and one on the ground, every upgrade a click on a tower and a key. */
void AMenuTest::FillTideGame(bool bWin)
{
	struct FPlan { int Kind; float X, Y; };
	static FPlan Plan[] = { { Tide::Cannon, 590, 670 }, { Tide::Zap, 670, 350 }, { Tide::Ice, 766, 370 }, { Tide::Zap, 500, 360 }, { Tide::Light, 688, 654 },
		{ Tide::Crab, 492, 650 }, { Tide::Whirlpool, 990, 640 }, { Tide::Zap, 522, 746 }, { Tide::Crab, 395, 290 }, { Tide::Light, 655, 749 } };
	int32 Difficulty = 0;
	FParse::Value(FCommandLine::Get(), TEXT("TideLevel="), Difficulty);
	// -TideIsland=5 plays that one. The places are made for the first island, so on any other the next tower goes where it reaches the most road.
	int32 Isle = 0;
	FParse::Value(FCommandLine::Get(), TEXT("TideIsland="), Isle);
	// With -TideBlind and -TideEyes the game stands still and is drawn for its pictures, so a whole game can be looked at too.
	const bool bEyes = SMenuScreens::bBlind && FParse::Param(FCommandLine::Get(), TEXT("TideEyes"));
	// One win opens nothing yet but gives the first special rules, so that is what the tests look at.
	const auto Board = [this]() -> FTideBoard* { return Menu->Current() == EMenu::Defense ? Menu->Defense.Get() : nullptr; };
	const auto Go = [this](FName Id) { return TFunction<void()>([this, Id] { Point(Id); Press(EKeys::Enter); }); };
	const auto Click = [this](float X, float Y)
	{
		Then([this, X, Y] { Menu->MouseMoved(Aimed(X, Y) * Player->ViewScale() * Menu->Fit); });
		Press(EKeys::LeftMouseButton);
	};
	const TSharedRef<int32> Bought = MakeShared<int32>(0);
	const auto Play = [this, Board, Click, Bought, bWin, Isle]
	{
		FTideBoard* D = Board();
		if (!D || D->bSetup || D->Game.Finished() || Typing.Num()) return;
		const Tide::Match& G = D->Game;
		if (D->Asks() != FTideBoard::EAsk::Nothing) { if (D->Dealt > .6f) Press(G.Wave % 2 ? EKeys::Two : EKeys::Enter); return; } // with a digit, or the card that has the focus
		if (D->Speed < 3) { Press(EKeys::Tab); return; }
		if (D->bPaused) { Press(EKeys::SpaceBar); return; } // a second space stopped the clock
		const int Now = G.Built(), Want = !bWin ? 1 : G.Wave < 3 ? 3 : G.Wave < 6 ? 5 : G.Wave < 10 ? 7 : 10;
		if (Now < Want)
		{
			FPlan& Next = Plan[Now];
			static int Found = -1;
			if (Isle && Found != Now)
			{
				Found = Now;
				float Top = -1;
				for (float X = 140; X < 1340; X += 25) for (float Y = 200; Y < 860; Y += 25)
				{
					const Tide::Point P{ X, Y };
					if (G.Ground(P) != Tide::Site::Clear) continue;
					float Score = 0;
					for (const Tide::Trail& R : G.Roads) for (float Far = 0; Far < R.Length; Far += 30) Score += Tide::Distance(P, R.At(Far)) < 165;
					for (const auto& T : G.Towers) Score -= Tide::Distance(P, T.Pos) < 130 ? 4 : 0;
					if (Score > Top) { Top = Score; Next.X = X; Next.Y = Y; }
				}
			}
			if (G.Coins >= Tide::Kits[Next.Kind].Cost)
			{
				if (D->Selected >= 0) { Press(EKeys::Escape); return; }
				if (D->Tool != Next.Kind) { const FVector2f At = Menu->Spots.MiddleOf(*FString::Printf(TEXT("TideKit%d"), Next.Kind)); Then([this, At] { Menu->MouseMoved(At * Player->ViewScale() * Menu->Fit); }); Press(EKeys::LeftMouseButton); }
				else Click(Next.X, Next.Y);
				return;
			}
		}
		else if (bWin)
		{
			// Every tower has a side that goes all the way. The other gets its two when that is done.
			const int Which = *Bought % Now, Main = Plan[Which].Kind == Tide::Ice || Plan[Which].Kind == Tide::Light ? 1 : 0;
			const int Path = G.Towers[Which].Price(Main) ? Main : 1 - Main, Price = G.Towers[Which].Price(Path);
			if (!Price) { ++*Bought; return; }
			if (G.Coins >= Price)
			{
				if (D->Selected >= 0 && D->Selected != Which) { Press(EKeys::Escape); return; } // its card may lie over the other one
				static int Tried = 0, Last = -1;
				Tried = Last == Which ? Tried + 1 : 0; Last = Which;
				if (D->Selected != Which && Tried > 6)
				{
					FString Around;
					for (const auto& X : G.Parcels) Around += FString::Printf(TEXT(" crate %.0f %.0f"), X.Pos.X, X.Pos.Y);
					for (const auto& X : G.Towers) Around += FString::Printf(TEXT(" tower %.0f %.0f"), X.Pos.X, X.Pos.Y);
					UE_LOG(LogTemp, Display, TEXT("TIDE: can't choose tower %d, the click went to %.0f %.0f, %s:%s"), Which, D->Cursor.X, D->Cursor.Y, *Menu->Spots.Current.ToString(), *Around);
					Tried = 0; ++*Bought; return;
				}
				if (D->Selected != Which) { Click(G.Towers[Which].Pos.X, G.Towers[Which].Pos.Y); return; }
				Press(Path ? EKeys::E : EKeys::Q); ++*Bought;
				return;
			}
		}
		if (G.State == Tide::Phase::Ready) Press(EKeys::SpaceBar);
		else if (G.Charge >= G.SeaAt() && G.Pack.size() > 6) Press(EKeys::F);
	};
	const TSharedRef<int32> Looks = MakeShared<int32>(0);
	const auto During = [Board, Looks, bEyes](int Wave, float Seconds) { return TFunction<bool()>([Board, Wave, Seconds, Looks, bEyes]
	{
		FTideBoard* D = Board();
		if (!D || D->Game.State != Tide::Phase::Running || D->Game.Wave != Wave || D->Game.WaveAge <= Seconds) return false;
		if (!bEyes) return true;
		D->bPaused = true; SMenuScreens::bBlind = false;
		return ++*Looks > 12;
	}); };
	const auto Fresh = [Board] { const FTideBoard* D = Board(); return D && !D->bSetup && D->Game.State == Tide::Phase::Ready && D->Game.Wave == 0 && D->Game.Built() == 0 && D->Game.Life == D->Game.Full; };
	Stops = {
		{ TEXT("title"), 1.8f, [] {}, [this] { return Menu->Current() == EMenu::Title; }, false },
		{ TEXT("modes"), 1.f, Go("Modes"), [this] { return Menu->Current() == EMenu::Modes; }, false },
		{ TEXT("islands"), 1.f, Go("TowerDefense"), [Board] { return Board() && Board()->bSetup && !Board()->Bendable(0); } },
		{ TEXT("level"), .5f, Go(FName(*FString::Printf(TEXT("Level%d"), Difficulty))), [Board, Difficulty] { return Board() && Board()->Level == Difficulty; }, false },
		{ TEXT("start"), .6f, Go("StartTide"), Fresh }
	};
	if (Isle) Stops.Insert({ TEXT("island"), .5f, [Board, Isle] { FTideBoard::bAll = true; if (auto* D = Board()) { D->Island = Isle; } }, [Board, Isle] { return Board() && Board()->Island == Isle; } }, 3);
	// Straight in the level: the title is in another one. -TideRush=10 lets the clock run that much faster, for a computer without a graphics card.
	const bool bThere = Tide::InLevel(GetWorld());
	if (bThere) Stops.RemoveAt(0, 2);
	float Rush = 0;
	FParse::Value(FCommandLine::Get(), TEXT("TideRush="), Rush);
	const TFunction<void()> Turn = [this, Play, Board, Rush, Looks, bEyes]
	{
		if (bEyes && *Looks > 0) return; // sitting still for a picture
		Play();
		static double Told = 0;
		if (FTideBoard* D = Board(); D && FPlatformTime::Seconds() - Told > 5)
		{
			Told = FPlatformTime::Seconds();
			UE_LOG(LogTemp, Display, TEXT("TIDE: wave %d, state %d, %d towers, %d XP, %d lives, tool %d, chosen %d, page %d, cursor %.0f %.0f, card %d, asking %d, paused %d"), D->Game.Wave, int(D->Game.State), int(D->Game.Towers.size()), int(D->Game.Coins), int(D->Game.Life), D->Tool, D->Selected, D->Page, D->Cursor.X, D->Cursor.Y, D->Card, int(Menu->bAsking), int(D->bPaused));
		}
		// Through the board's own clock, so that it notices the end of a wave and of the game.
		if (FTideBoard* D = Board(); D && !D->bSetup && Rush > 0 && D->Speed >= 3) D->Speed = FMath::Max(1, FMath::RoundToInt32(3.f * Rush));
	};
	if (bWin)
	{
		for (const int Wave : { 3, 5, 10, 11, 15, 20 }) Stops.Add({ FString::Printf(TEXT("wave_%d"), Wave), 900.f, [this, Turn, Board, Looks, bEyes] { Always = Turn; if (bEyes) { *Looks = 0; SMenuScreens::bBlind = true; if (auto* D = Board()) D->bPaused = false; } }, During(Wave, 9.f), true, true });
		Stops.Add({ TEXT("won"), 900.f, [Board, Looks, bEyes] { if (bEyes) { *Looks = 0; SMenuScreens::bBlind = true; if (auto* D = Board()) D->bPaused = false; } }, [Board] { return Board() && Board()->Game.State == Tide::Phase::Won && Board()->Ended > 1.5f; }, false, true });
		Stops.Add({ TEXT("stars"), 12.f, [this] { Always = nullptr; }, [Board, Difficulty, Isle] { const FTideBoard* D = Board(); return D && D->bSaved && D->Best[Isle][Difficulty] > 0 && D->Bendable(0); } });
	}
	else
	{
		Stops.Add({ TEXT("lost"), 900.f, [this, Turn] { Always = Turn; }, [Board] { return Board() && Board()->Game.State == Tide::Phase::Lost && Board()->Ended > 1.5f; }, false, true });
		Stops.Add({ TEXT("result"), 12.f, [this] { Always = nullptr; }, [Board] { const FTideBoard* D = Board(); return D && D->Game.Life == 0 && !D->Bendable(0); } });
	}
	// A win leads on to the next island, with its page open.
	if (bWin) Stops.Add({ TEXT("onward"), 1.2f, Go("Onward"), [Board, Isle] { return Board() && Board()->bSetup && Board()->Island == Isle + 1; } });
	Stops.Append({
		{ bWin ? TEXT("next_island") : TEXT("again"), 1.5f, bWin ? Go("StartTide") : Go("Again"), Fresh },
		{ TEXT("islands_after"), .8f, [this] { Press(EKeys::Escape); }, [Board, bWin] { return Board() && Board()->bSetup && Board()->Bendable(0) == bWin; } },
		{ TEXT("home"), .7f, [this] { Press(EKeys::Escape); Press(EKeys::Escape); }, [this] { return Menu->Current() == EMenu::Title && !Menu->Defense; }, false }
	});
	if (bThere) Stops.Pop(); // the way home is another level, see tidetrip
}

/** A crew all along the road, each a different way up. */
void TideTeam(FTideBoard* D, int Most, int Star, int Wave, float Tough)
{
	if (!D) return;
	Tide::Match& G = D->Game;
	static const int Kinds[] = { Tide::Cannon, Tide::Zap, Tide::Ice, Tide::Light, Tide::Fan, Tide::Guard, Tide::Ramp, Tide::Shirt, Tide::Signpost, Tide::Decoy, Tide::Urchin, Tide::Crab, Tide::Whirlpool, Tide::Volume };
	G.Coins = 100000;
	int N = G.Built();
	for (int J = 0; J < 4000 && N < Most; ++J)
	{
		const Tide::Point P{ 130.f + float(J * 397 % 1220), 190.f + float(J * 211 % 720) };
		if (G.From(P) > 112 || G.Ground(P) != Tide::Site::Clear) continue;
		bool bRoom = true;
		for (const auto& T : G.Towers) bRoom &= Tide::Distance(T.Pos, P) > 118;
		if (!bRoom) continue;
		const int I = N == 6 ? (G.Wave ? G.Hired() : G.Hire(Star, P)) : G.Build(Kinds[N % UE_ARRAY_COUNT(Kinds)], P);
		if (I < 0) continue;
		if (G.Towers[I].Star >= 0) G.Towers[I].Level = 9;
		else (N % 2 ? G.Towers[I].B : G.Towers[I].A) = 4 + N % 3;
		++N;
	}
	D->Settings.Health = Tough; // so that the wave is a fight and not over at once
	G.Coins = 640; G.Skip(Wave); G.Effects.clear(); D->Selected = -1; D->Page = 0;
	D->Met = ~0u; D->Card = -1;
}

/** Nothing left to load for a few pictures in a row. */
bool TideStill(int32& Calm)
{
#if WITH_EDITOR
	const bool bBusy = GShaderCompilingManager->IsCompiling() || FTextureCompilingManager::Get().GetNumRemainingTextures() || FStaticMeshCompilingManager::Get().GetNumRemainingMeshes();
	Calm = bBusy ? 0 : Calm + 1;
	return Calm > 5;
#else
	return ++Calm > 60;
#endif
}

/** -TideLegends: the button that makes a legend, its card, a fight with five of them, and their chapter in the book. */
bool AMenuTest::FillTideLegends()
{
	const auto Board = [this]() -> FTideBoard* { return Menu->Current() == EMenu::Defense ? Menu->Defense.Get() : nullptr; };
	const auto Go = [this](FName Id) { return TFunction<void()>([this, Id] { Point(Id); Press(EKeys::Enter); }); };
	const auto Yes = [Board] { return Board() != nullptr; };
	const TSharedRef<int32> Calm = MakeShared<int32>(0);
	const auto Ready = [Calm] { return TideStill(*Calm); };
	FTideBoard::bAll = true;
	const auto Three = [Board]
	{
		FTideBoard* D = Board();
		if (!D) return;
		Tide::Match& G = D->Game;
		G.Coins = 1000000;
		const Tide::Point Spots[] = { { 560, 366 }, { 420, 350 }, { 760, 372 } };
		for (int I = 0; I < 3; ++I) if (const int T = G.Build(Tide::Zap, Spots[I]); T >= 0) { G.Towers[T].A = I ? 0 : 6; G.Towers[T].B = I ? 5 : 0; if (!I) D->Selected = T; }
		G.Skip(42); G.Coins = 5000; G.Effects.clear(); D->Met = ~0u; D->Card = -1;
	};
	const auto Five = [Board]
	{
		FTideBoard* D = Board();
		if (!D) return;
		Tide::Match& G = D->Game;
		G.Coins = 1000000;
		const Tide::Point Spots[] = { { 420, 350 }, { 760, 372 }, { 480, 660 }, { 380, 560 } };
		const int Kinds[] = { Tide::Cannon, Tide::Volume, Tide::Ramp, Tide::Light };
		for (int I = 0; I < 4; ++I) if (const int T = G.Build(Kinds[I], Spots[I]); T >= 0) { G.Towers[T].A = 6; G.Towers[T].bLegend = true; G.Legends |= 1u << Kinds[I]; }
		for (int& One : G.Three) One = -1; // no prizes now
		G.Support(); D->Settings.Health = 6; D->Settings.Invincible = true; D->Selected = -1;
	};
	const auto Tap = [this](FName Id) { Then([this, Id] { Menu->MouseMoved(Menu->Spots.MiddleOf(Id) * Player->ViewScale() * Menu->Fit); }); Press(EKeys::LeftMouseButton); };
	const auto Chosen = [Board] { const FTideBoard* D = Board(); return D && D->Game.Valid(D->Selected) ? &D->Game.Towers[D->Selected] : nullptr; };
	Stops = {
		{ TEXT("start"), 1.5f, Go("StartTide"), Yes, false },
		{ TEXT("three"), 1.5f, Three, Yes, false },
		{ TEXT("ready"), 600.f, [Calm] { *Calm = 0; }, Ready, false, true },
		{ TEXT("button"), 1.5f, [this] { Point("Ascend"); }, [Board] { return Board() && Board()->bGives && Board()->Game.CanLegend(Board()->Selected); } },
		{ TEXT("legend"), 1.5f, [this] { const FVector2f At = Menu->Spots.MiddleOf("Ascend"); Then([this, At] { Menu->MouseMoved(At * Player->ViewScale() * Menu->Fit); }); Press(EKeys::LeftMouseButton); }, [Chosen] { return Chosen() && Chosen()->bLegend; } },
		{ TEXT("undone"), 1.f, [this, Board] { if (auto* D = Board()) D->Undo(*Menu); }, [Board] { return Board() && Board()->Game.Towers.size() >= 3 && Board()->Game.LegendCount() == 0; } },
		{ TEXT("again"), 1.f, [this, Board] { if (auto* D = Board()) { for (int I = 0; I < int(D->Game.Towers.size()); ++I) if (D->Game.Towers[I].A == 6) D->Selected = I; D->Ascend(*Menu); } }, [Chosen] { return Chosen() && Chosen()->bLegend; }, false },
		{ TEXT("kept"), 1.f, [Board] { if (auto* D = Board()) { D->Keep(); D->Resume(); } }, [Board] { return Board() && Board()->Game.LegendCount() == 1 && Board()->Game.Towers.size() <= 2 && (Board()->Game.Towers[0].bLegend || Board()->Game.Towers.back().bLegend); } },
		{ TEXT("five"), 1.f, Five, Yes, false },
		{ TEXT("load"), 600.f, [Calm] { *Calm = 0; }, Ready, false, true },
		{ TEXT("island"), 1.5f, [this] { Point("Send"); }, Yes },
		{ TEXT("send"), 1.f, [this] { Press(EKeys::SpaceBar); }, Yes, false },
		{ TEXT("fight"), 400.f, [] {}, [Board] { return Board() && Board()->Game.WaveAge > 9.f; }, true, true },
		{ TEXT("trick"), 400.f, [] {}, [Board] { return Board() && Board()->Game.WaveAge > 11.f; }, true, true },
		{ TEXT("book"), 2.f, [Board] { if (auto* D = Board()) { D->bSetup = true; D->View = FTideBoard::EView::Book; D->Chapter = 3; D->Entry = Tide::Zap; } }, [Board] { return Board() && (Board()->Crowned >> Tide::Zap & 1) != 0; } },
		{ TEXT("drivers"), 90.f, [Board, Calm] { if (auto* D = Board()) { D->bSetup = true; D->View = FTideBoard::EView::Book; D->Chapter = 4; D->Entry = 5; } *Calm = 0; }, Ready, true, true },
		{ TEXT("learns"), 30.f, [Board] { if (auto* D = Board()) { D->bSetup = false; D->Begin(0, 0); D->Game.Hire(1, D->Game.Door()); D->Game.Towers[D->Game.Hired()].Level = 6; } }, [Board] { return Board() && Board()->Asks() == FTideBoard::EAsk::Talent && Board()->Dealt > 1; }, true, true },
		{ TEXT("learned"), 2.f, [this] { Press(EKeys::Two); }, [Board] { return Board() && Board()->Game.TalentChoice(0) == 1 && Board()->Game.TalentWaiting() == 1; } },
		{ TEXT("driver"), 2.f, [this, Board] { Press(EKeys::One); Then([Board] { if (auto* D = Board()) D->Selected = D->Game.Hired(); }); }, [Board] { return Board() && Board()->Asks() == FTideBoard::EAsk::Nothing && Board()->Selected >= 0; } },
		// The beach bag: open, a picnic out of it, and the same game again after a break.
		{ TEXT("bag"), 2.f, [this, Board] { if (auto* D = Board()) { D->Selected = -1; for (int& Has : D->Bag) Has = 2; } Press(EKeys::V); }, [Board] { return Board() && Board()->InBag() == 12 && Board()->bBag; } },
		{ TEXT("picnic"), 1.5f, [this] { Point("Helper0"); Press(EKeys::Enter); }, [Board] { return Board() && Board()->Bag[0] == 1 && Board()->Game.Helped == 1 && Board()->Game.Coins > 300; } },
		{ TEXT("sand"), 1.5f, [this, Board] { if (auto* D = Board()) { D->UseHelper(*Menu, 4); D->Keep(); D->Resume(); } }, [Board] { return Board() && Board()->Game.Helped == 2 && Board()->Game.Bags == Tide::Sandbags; } },
		// Merging with the mouse, the partner hidden behind the card: the page says what comes out, and its button does it.
		{ TEXT("glue"), 1.5f, [this, Board] { if (auto* D = Board()) { auto& G = D->Game; G.Coins = 9000; const int Kinds[] = { Tide::Ice, Tide::Zap, Tide::Cannon }; const Tide::Point Spots[] = { { 560, 366 }, { 660, 372 }, { 420, 350 } }; for (int N = 0; N < 3; ++N) if (const int I = G.Build(Kinds[N], Spots[N]); I >= 0) { for (int K = 0; K < 3; ++K) G.Upgrade(I, 0); D->Selected = I; } G.Coins = 400; } Press(EKeys::M); }, [Board] { return Board() && Board()->bMerge && Board()->Partners().Num() > 0; } },
		{ TEXT("glued"), 1.5f, [Tap] { Tap("Glue0"); }, [Chosen, Board] { return Chosen() && Chosen()->Merge >= 0 && !Board()->bMerge && Board()->Game.Coins < 400; } },
		// Free play: every tower is there, a boss comes, and his wave ends by hand.
		{ TEXT("free"), 2.f, [Board] { if (auto* D = Board()) { D->StartFree(); D->Crew = 1; D->Guinea = Tide::King; } }, [Board] { return Board() && Board()->bPlayful && Board()->Open(Tide::Bank) && Board()->Game.Coins == 99999; } },
		{ TEXT("king"), 4.f, [Tap] { Tap("FreeWave3"); Tap("FreeSend"); }, [Board] { return Board() && Board()->Game.Tries() && Board()->Game.Wave == 11; } },
		{ TEXT("stopped"), 1.5f, [Tap, Board] { Tap("FreeStop"); if (auto* D = Board()) D->Crew = Tide::Kinds; }, [Board] { return Board() && Board()->Game.State == Tide::Phase::Ready && Board()->Game.Wave == 10; } },
		{ TEXT("unknown"), 1.f, [Board] { FTideBoard::bAll = false; if (auto* D = Board()) { D->bSetup = true; D->View = FTideBoard::EView::Book; D->Chapter = 3; D->Entry = Tide::Bank; } }, Yes }
	};
	// -TideLate: only the drivers and their talents, without the legends.
	if (FParse::Param(FCommandLine::Get(), TEXT("TideLate"))) Stops.RemoveAt(2, 13);
	return true;
}

/** The parts of -MenuTest=tideisles that are about one thing each. A function of its own, because Windows gives up on very big ones. */
bool AMenuTest::FillTideMoments()
{
	const auto Board = [this]() -> FTideBoard* { return Menu->Current() == EMenu::Defense ? Menu->Defense.Get() : nullptr; };
	const auto Go = [this](FName Id) { return TFunction<void()>([this, Id] { Point(Id); Press(EKeys::Enter); }); };
	const auto Yes = [Board] { return Board() != nullptr; };
	const auto Crew = [Board](int Most, int Star, int Wave, float Tough) { return TFunction<void()>([Board, Most, Star, Wave, Tough] { TideTeam(Board(), Most, Star, Wave, Tough); }); };
	const auto On = [Board](float Seconds) { return TFunction<void()>([Board, Seconds] { if (auto* D = Board()) for (float S = 0; S < Seconds; S += .1f) D->Game.Advance(.1); }); };
	const TSharedRef<int32> Calm = MakeShared<int32>(0);
	const auto Ready = [Calm] { return TideStill(*Calm); };
	if (FParse::Param(FCommandLine::Get(), TEXT("TideEnds")))
	{
		// The day over a whole game, and how it ends: fireworks, or all the water at once. Also with -UseFixedTimeStep -FPS=15.
		FTideBoard::bAll = true;
		const auto Seen = MakeShared<int32>(0);
		const auto Late = [Board, Seen](int32 Wave) { return [Board, Seen, Wave] { *Seen = 0; if (auto* D = Board()) { D->Game.State = Tide::Phase::Ready; D->Game.Life = D->Game.Full; D->Game.Wave = Wave; D->Ended = -4.2f; } }; };
		const auto Over = [Board](bool bWon) { return [Board, bWon] { if (auto* D = Board()) { D->Game.Life = bWon ? D->Game.Full : 0; D->Game.State = bWon ? Tide::Phase::Won : Tide::Phase::Lost; } }; };
		// A slow computer draws a picture every few seconds, so these wait for pictures and for the game's own time.
		const auto Pass = [Seen](int32 Many) { return [Seen, Many] { return ++*Seen > Many; }; };
		const auto At = [Board](float When) { return [Board, When] { return Board() && Board()->Game.Finished() && Board()->Ended >= When; }; };
		Stops = {
			{ TEXT("start"), 1.f, Go("StartTide"), Yes, false },
			{ TEXT("crew"), 1.f, Crew(8, 0, 1, 1.f), Yes, false },
			{ TEXT("noon"), 400.f, Late(1), Pass(14), true, true },
			{ TEXT("later"), 400.f, Late(12), Pass(22), true, true },
			{ TEXT("evening"), 400.f, Late(20), Pass(30), true, true },
			{ TEXT("won"), 200.f, Over(true), At(-2.8f), true, true }, { TEXT("rockets"), 200.f, [] {}, At(-1.9f), true, true }, { TEXT("more"), 200.f, [] {}, At(-1.f), true, true }, { TEXT("page"), 200.f, [] {}, At(1.6f), true, true },
			{ TEXT("again"), 200.f, Late(12), Pass(12), false, true },
			{ TEXT("prizes"), 200.f, [Board, Seen] { *Seen = 0; if (auto* D = Board()) { D->Tool = D->Selected = -1; D->Game.Deal(true); } }, Pass(20), true, true },
			{ TEXT("prize"), 200.f, [this, Seen] { *Seen = 0; Press(EKeys::Two); }, [Board, Seen] { return ++*Seen > 3 && Board() && Board()->Game.Prized() == 1 && !Board()->Game.Choosing(); }, true, true },
			{ TEXT("boss"), 300.f, [Board] { if (auto* D = Board()) { D->Tool = D->Selected = -1; D->Greeted = 0; D->Game.Only(Tide::Brenda, 1); } }, [Board] { return Board() && Board()->Guest == Tide::Brenda && Board()->Entering > 0 && Board()->Entering < 2.2f; }, true, true },
			{ TEXT("beaten"), 300.f, [Board] { if (auto* D = Board()) for (auto& U : D->Game.Pack) if (U.Boss()) { U.Health = 1; D->Settings.Damage = 9; } }, [Board] { return Board() && Board()->Fallen == Tide::Brenda && Board()->Falling > 0 && Board()->Falling < 1.9f; }, true, true },
			{ TEXT("lost"), 200.f, Over(false), At(-3.8f), true, true }, { TEXT("flood"), 200.f, [] {}, At(-3.f), true, true }, { TEXT("drained"), 200.f, [] {}, At(-1.4f), true, true }
		};
		if (FParse::Param(FCommandLine::Get(), TEXT("TideLost"))) Stops.RemoveAll([](const FStop& S) { return S.Name != TEXT("start") && S.Name != TEXT("lost") && S.Name != TEXT("flood") && S.Name != TEXT("drained"); });
		if (FParse::Param(FCommandLine::Get(), TEXT("TideBoss"))) Stops.RemoveAll([](const FStop& S) { return S.Name != TEXT("start") && S.Name != TEXT("crew") && S.Name != TEXT("boss") && S.Name != TEXT("beaten"); });
		return true;
	}
	if (FParse::Param(FCommandLine::Get(), TEXT("TideClub")))
	{
		// Between games: the islands with their jobs, the workshop and a job that gets done.
		FTideBoard::bAll = false;
		Stops = {
			{ TEXT("islands"), 2.f, [Board] { if (auto* D = Board()) { D->Gifted = 30; D->JobsDone[0] = 2; D->Best[0][0] = 3; D->Best[0][2] = 2; } }, Yes },
			{ TEXT("workshop"), 2.f, Go("Workshop"), [Board] { return Board() && Board()->View == FTideBoard::EView::Workshop; } },
			{ TEXT("bought"), 1.f, [this] { for (const TCHAR* B : { TEXT("Bench0"), TEXT("Bench0"), TEXT("Bench3"), TEXT("Bench16") }) { Point(B); Press(EKeys::Enter); } }, [Board] { return Board() && Tide::Bought(Board()->Shop, 0) == 2 && Tide::Bought(Board()->Shop, 16) == 1; } },
			{ TEXT("back"), 1.f, Go("Back"), [Board] { return Board() && Board()->View == FTideBoard::EView::Islands; } },
			{ TEXT("book"), 3.f, Go("Book"), [Board] { return Board() && Board()->View == FTideBoard::EView::Book; } },
			{ TEXT("steps"), 3.f, Go("Chapter1"), [Board] { return Board() && Board()->Chapter == 1; } },
			{ TEXT("glue"), 3.f, [this, Board, Go] { if (auto* D = Board()) { D->Glued = 0x2F; D->Entry = 2; } Go("Chapter2")(); }, [Board] { return Board() && Board()->Chapter == 2; } },
			{ TEXT("home"), 1.f, Go("Back"), [Board] { return Board() && Board()->View == FTideBoard::EView::Islands; } },
			{ TEXT("play"), 2.f, Go("StartTide"), [Board] { return Board() && !Board()->bSetup && Board()->Game.Full >= 33; } },
			{ TEXT("job"), 1.5f, [Board] { if (auto* D = Board()) { D->Game.Book.Rammed = 120; D->JobsDone[0] = 0; D->Game.State = Tide::Phase::Ready; D->Game.Endless = true; D->Game.Wave = 20; } }, [Board] { return Board() && Board()->JobsDone[0] & 2; } }
		};
		return true;
	}
	if (FParse::Param(FCommandLine::Get(), TEXT("TideSchool")))
	{
		// The first game of somebody who has never played this.
		FTideBoard::bAll = false;
		const auto Says = [Board](int L) { return [Board, L] { return Board() && Board()->Lesson == L; }; };
		Stops = {
			{ TEXT("new"), 2.f, [Board] { if (auto* D = Board()) { D->Learned = 0; D->Crew = 1; D->Level = 0; } }, Yes },
			{ TEXT("start"), 2.f, Go("StartTide"), [Board] { return Board() && !Board()->bSetup; } },
			{ TEXT("place"), 240.f, [Board] { if (auto* D = Board()) D->Pick(Tide::Cannon); }, Says(0), true, true },
			{ TEXT("arrivals"), 240.f, [this, Board] { if (auto* D = Board()) { D->Cursor = D->Good; D->Game.Build(Tide::Cannon, D->Good); D->Tool = -1; D->Launch(*Menu); } }, Says(1), true, true },
			{ TEXT("choose"), 240.f, [Board] { if (auto* D = Board()) { D->Game.Pack.clear(); D->Game.State = Tide::Phase::Ready; D->Game.Coins = 200; D->Learned |= 2; D->Lesson = -1; D->Breath = 0; D->Toast = 0; } }, Says(2), true, true },
			{ TEXT("better"), 240.f, [Board] { if (auto* D = Board()) D->Selected = 0; }, Says(3), true, true },
			{ TEXT("driver"), 240.f, [Board] { if (auto* D = Board()) { D->Selected = -1; D->Learned |= 12 | 1 << 10; /* a crate would be explained first */ D->Lesson = -1; D->Game.Hire(0, D->Game.Door()); D->Game.Skip(3); D->Game.Send(); D->Game.Advance(8); D->Breath = 0; D->Toast = 0; } },
				// A car that has already run over a few of them shows that the lesson is known.
				[Board] { return Board() && (Board()->Lesson == 4 || Board()->Learned >> 4 & 1); }, true, true }
		};
		return true;
	}
	if (FParse::Param(FCommandLine::Get(), TEXT("TideBusy")))
	{
		// What has to stay readable: wave 38 with merged towers close together, and every card of the tray and beside a tower.
		FTideBoard::bAll = true;
		const auto Pile = [Board]
		{
			FTideBoard* D = Board();
			if (!D) return;
			Tide::Match& G = D->Game;
			G.Coins = 1000000;
			struct FPair { int Kind; Tide::Point At; };
			static const FPair Pairs[] = { { Tide::Ice, { 300, 372 } }, { Tide::Zap, { 420, 350 } }, { Tide::Cannon, { 560, 366 } }, { Tide::Fan, { 660, 372 } }, { Tide::Whirlpool, { 480, 660 } }, { Tide::Ramp, { 590, 672 } }, { Tide::Light, { 380, 560 } }, { Tide::Crab, { 760, 372 } } };
			for (const FPair& X : Pairs) if (const int I = G.Build(X.Kind, X.At); I >= 0) for (int K = 0; K < 5; ++K) G.Upgrade(I, 0);
			for (int I = 0; I < int(G.Towers.size()); ++I) for (int J = 0; J < int(G.Towers.size()); ++J) if (G.Fuse(I, J) >= 0) { I = -1; break; }
			D->Settings.Health = 3; G.Coins = 640; G.Skip(38); G.Effects.clear(); D->Selected = -1; D->Met = ~0u; D->Card = -1;
			D->Settings.Invincible = true;
		};
		Stops = {
			{ TEXT("start"), 1.5f, Go("StartTide"), Yes, false },
			{ TEXT("pile"), 1.5f, Pile, Yes, false },
			{ TEXT("send"), 1.f, [this, Calm] { *Calm = 0; Press(EKeys::SpaceBar); }, Yes, false },
			{ TEXT("on"), .5f, On(13), Yes, false },
			{ TEXT("ready"), 600.f, [Calm, Board] { *Calm = 0; if (auto* D = Board()) D->bPaused = true; }, Ready, false, true },
			{ TEXT("wave"), 3.f, [Board] { if (auto* D = Board()) D->bPaused = false; }, Yes },
			{ TEXT("cardcomes"), 90.f, [Board, Calm] { *Calm = 0; if (auto* D = Board()) for (int I = 0; I < int(D->Game.Towers.size()); ++I) if (D->Game.Towers[I].Merge < 0 && D->Game.Towers[I].Star < 0) D->Selected = I; }, Ready, false, true },
			{ TEXT("card"), 1.f, [Board] { if (auto* D = Board()) { D->bPaused = true; for (int I = 0; I < int(D->Game.Towers.size()); ++I) if (D->Game.Towers[I].Merge < 0 && D->Game.Towers[I].Star < 0) D->Selected = I; } }, Yes },
			{ TEXT("merged"), 1.f, [Board] { if (auto* D = Board()) for (int I = 0; I < int(D->Game.Towers.size()); ++I) if (D->Game.Towers[I].Merge >= 0) D->Selected = I; }, Yes },
			{ TEXT("guest"), .2f, [Board] { if (auto* D = Board()) { float Low = 0; for (int I = 0; I < int(D->Game.Towers.size()); ++I) if (D->Game.Towers[I].Pos.Y > Low) { Low = D->Game.Towers[I].Pos.Y; D->Selected = I; } D->Guest = Tide::Van; D->Entering = 2.4f; } }, Yes }, // a boss's sign next to a low tower's card
			{ TEXT("goal"), 1.f, [Board] { if (auto* D = Board()) { D->bPaused = true; D->Game.Coins = 20; for (int I = 0; I < int(D->Game.Towers.size()); ++I) if (D->Game.Towers[I].Merge < 0 && D->Game.Towers[I].Star < 0) { D->Selected = I; D->Game.Plan(I, 1, 2); } } }, [Board] { return Board() && Board()->Game.Valid(Board()->Selected) && Board()->Game.Towers[Board()->Selected].Goal[1] == 2; } },
			{ TEXT("near"), 1.f, [this] { Point("TideKit0"); Press(EKeys::MouseScrollUp); Press(EKeys::MouseScrollUp); Press(EKeys::MouseScrollUp); }, Yes },
			{ TEXT("far"), 1.f, [this] { for (int I = 0; I < 6; ++I) Press(EKeys::MouseScrollDown); }, Yes },
			{ TEXT("tray"), 1.f, [this, Board] { if (auto* D = Board()) D->Selected = -1; Point("TideKit3"); }, Yes },
			// A new player: one tower, and another one after each wave. A purchase can be taken back.
			{ TEXT("first"), 1.f, [this, Board] { FTideBoard::bAll = false; if (auto* D = Board()) { D->Begin(0, 0); D->Crew = 1; } Point("Send"); }, [Board] { return Board() && !Board()->Open(Tide::Ice); } },
			{ TEXT("second"), 1.f, [Board] { if (auto* D = Board()) D->Meet(); }, [Board] { return Board() && Board()->Open(Tide::Ice) && !Board()->Open(Tide::Zap); } },
			{ TEXT("square"), 1.f, [Board] { if (auto* D = Board()) { D->FreshFor = 0; D->Pick(Tide::Cannon); D->Cursor = { 790, 635 }; } }, [Board] { return Board() && Board()->Aimed().X == 775; } },
			{ TEXT("placing"), 1.f, [Board] { if (auto* D = Board()) { D->FreshFor = 0; D->Tool = -1; D->Pick(Tide::Cannon); D->Cursor = { 760, 372 }; } }, [Board] { return Board() && Board()->Tool == 0; } },
			{ TEXT("undo"), 1.f, [this, Board] { if (auto* D = Board()) { D->Place(*Menu); if (D->Game.Built() != 1) D->Game.Coins = 0; else Press(EKeys::Z); } }, [Board] { return Board() && Board()->Game.Built() == 0 && Board()->Tool < 0 && Board()->Game.Coins >= 200; } }
		};
		return true;
	}
	if (FParse::Param(FCommandLine::Get(), TEXT("TideRules")))
	{
		// The islands with a rule of their own: as they lie there, with a tower in hand, and in a fight. -TideFrom and -TideTo take only some.
		int32 From = 0, To = Tide::Maps - 1;
		FParse::Value(FCommandLine::Get(), TEXT("TideFrom="), From);
		FParse::Value(FCommandLine::Get(), TEXT("TideTo="), To);
		FTideBoard::bAll = true;
		// Nobody is here to pick talents and prizes.
		Always = [this, Board] { if (auto* D = Board(); D && !D->bSetup) { for (int K = 0; K < 3; ++K) D->Game.PickTalent(K, 0); if (D->Game.Choosing()) D->TakePrize(*Menu, 0); } };
		for (int32 I = From; I <= To; ++I) if (Tide::CustomOf(I).What != Tide::Quirk::None)
		{
			const Tide::Custom& C = Tide::CustomOf(I);
			// Towers where the rule says something
			const auto Special = [Board, &C]
			{
				FTideBoard* D = Board(); if (!D) return;
				D->Game.Coins = 100000;
				if (C.What == Tide::Quirk::Turntable) for (const Tide::Point& P : { Tide::Point{ 90, 0 }, Tide::Point{ -70, 60 }, Tide::Point{ -20, -85 } }) D->Game.Build(Tide::Cannon, C.Where[0].At + P);
				if (C.What == Tide::Quirk::Floes) for (size_t K = 0; K < C.Where.size(); K += 2) D->Game.Build(Tide::Zap, C.Where[K].At);
				if (C.What == Tide::Quirk::Fork) D->Game.Odd.Tilt = 12;
				if (C.What == Tide::Quirk::Cord) for (const Tide::Point& P : { Tide::Point{ 700, 380 }, Tide::Point{ 690, 260 }, Tide::Point{ 700, 660 }, Tide::Point{ 1010, 500 }, Tide::Point{ 1020, 680 } }) D->Game.Build(Tide::Cannon, P);
			};
			const auto Hold_ = [Board, &C]
			{
				FTideBoard* D = Board(); if (!D) return;
				D->Game.Coins = 5000; D->Selected = -1; D->Pick(Tide::Cannon);
				float Best = 1e9f; const Tide::Point Mid = C.What == Tide::Quirk::Turntable ? C.Where[0].At + Tide::Point{ 60, 80 } : C.What == Tide::Quirk::Lookout ? Tide::Point{ 1000, 560 } : C.What == Tide::Quirk::Fork ? Tide::Point{ 1110, 540 } : Tide::Point{ 740, 480 };
				for (float X = 120; X < 1380; X += 10) for (float Y = 180; Y < 910; Y += 10) if (const Tide::Point P{ X, Y }; Tide::Distance(P, Mid) < Best && D->Game.Ground(P) == Tide::Site::Clear) { Best = Tide::Distance(P, Mid); D->Cursor = P; }
			};
			const auto Tidies = [Board, &C] { if (FTideBoard* D = Board(); D && C.What == Tide::Quirk::Junk) for (int K = 0; K < 12; ++K) if (D->Game.Go(C.Where[1].At + Tide::Point{ 84 * FMath::Cos(K * .5236f), 84 * FMath::Sin(K * .5236f) })) break; };
			Stops.Append({
				{ TEXT("pick"), 1.f, [Board, I] { if (auto* D = Board()) { D->bSetup = true; D->Island = I; D->Settings.Invincible = true; } }, Yes, false },
				{ TEXT("start"), 1.f, [Board, I] { if (auto* D = Board()) D->Begin(I, D->Level); }, Yes, false },
				{ TEXT("special"), .5f, Special, Yes, false },
				{ TEXT("crew"), 1.5f, Crew(9, I % Tide::Heroes, 12 + I, 2.f), Yes, false },
				{ TEXT("ready"), 600.f, [Calm] { *Calm = 0; }, Ready, false, true },
				{ FString::Printf(TEXT("rule_%d_lies"), I), 2.f, [] {}, Yes },
				{ FString::Printf(TEXT("rule_%d_builds"), I), 2.f, Hold_, Yes },
				{ TEXT("send"), 1.f, [this, Board, Tidies] { if (auto* D = Board()) D->Tool = -1; Press(EKeys::SpaceBar); Tidies(); }, Yes, false },
				{ TEXT("on"), .5f, On(12), Yes, false },
				{ FString::Printf(TEXT("rule_%d_fights"), I), 2.f, [] {}, Yes }
			});
		}
		return true;
	}
	if (FParse::Param(FCommandLine::Get(), TEXT("TideEvents")))
	{
		// What every island does by itself: the warning before the wave, then three moments of it. -TideFrom=3 -TideTo=6 takes only some.
		int32 From = 0, To = Tide::Maps - 1;
		FParse::Value(FCommandLine::Get(), TEXT("TideFrom="), From);
		FParse::Value(FCommandLine::Get(), TEXT("TideTo="), To);
		FTideBoard::bAll = true;
		for (int32 I = From; I <= To; ++I)
		{
			Stops.Append({
				{ TEXT("pick"), 1.f, [this, Board, I] { Menu->Spots.Focus("StartTide"); if (auto* D = Board()) { D->bSetup = true; D->Island = I; D->Settings.Invincible = true; D->Settings.Events = 2; } }, Yes, false },
				{ TEXT("start"), 1.f, Go("StartTide"), Yes, false },
				{ TEXT("crew"), 1.5f, Crew(6, I % Tide::Heroes, 12 + I, 2.f), Yes, false },
				{ TEXT("ready"), 600.f, [Calm] { *Calm = 0; }, Ready, false, true },
				{ FString::Printf(TEXT("event_%d_warn"), I), 2.f, [] {}, Yes },
				{ TEXT("send"), 1.f, [this] { Press(EKeys::SpaceBar); }, Yes, false },
				{ TEXT("on"), .5f, On(7), Yes, false },
				{ TEXT("stir"), .1f, [Board] { if (auto* D = Board()) D->Game.Stir(); }, Yes, false }
			});
			// A slow computer draws a picture every few seconds, so this goes by the event's own time.
			const float Long = FMath::Min(Tide::Events[I].Lasts, 14.f);
			for (int32 K = 1; K <= 3; ++K) Stops.Add({ FString::Printf(TEXT("event_%d_%d"), I, K), 300.f, [] {}, [Board, Long, K] { return !Board() || !Board()->Game.Act.On() || Board()->Game.Act.Age >= Long * (K - .4f) / 3.2f; }, true, true });
		}
		return true;
	}
	return false;
}

/** The film: the pages, a few towers by hand, then two late waves on two islands. What stands there then is given, not earned. */
void AMenuTest::FillTideFilm()
{
	const auto Board = [this]() -> FTideBoard* { return Menu->Current() == EMenu::Defense ? Menu->Defense.Get() : nullptr; };
	const auto Go = [this](FName Id) { return TFunction<void()>([this, Id] { Point(Id); Press(EKeys::Enter); }); };
	const auto Click = [this](float X, float Y)
	{
		return TFunction<void()>([this, X, Y]
		{
			Then([this, X, Y] { Menu->MouseMoved(Aimed(X, Y) * Player->ViewScale() * Menu->Fit); });
			Press(EKeys::LeftMouseButton);
		});
	};
	const auto Yes = [Board] { return Board() != nullptr; };
	const auto Crew = [Board](int Most, int Star, int Wave, float Tough) { return TFunction<void()>([Board, Most, Star, Wave, Tough] { TideTeam(Board(), Most, Star, Wave, Tough); }); };
	const auto Trick = [this, Board](int Which) { return TFunction<void()>([this, Board, Which]
	{
		// The abilities that are ready, one after the other.
		int N = 0;
		if (FTideBoard* D = Board()) for (int I = 0; I < int(D->Game.Towers.size()); ++I) if (D->Game.Ability(I) && D->Game.Towers[I].Ready <= 0 && N++ == Which % 2) { D->Unleash(*Menu, I); return; }
		if (FTideBoard* D = Board()) D->Unleash(*Menu);
	}); };
	if (Name == TEXT("tideworld") || Name == TEXT("tideisles") || Name == TEXT("tidespeed"))
	{
		const auto On = [Board](float Seconds) { return TFunction<void()>([Board, Seconds] { if (auto* D = Board()) for (float S = 0; S < Seconds; S += .1f) D->Game.Advance(.1); }); };
		const TSharedRef<int32> Calm = MakeShared<int32>(0);
		const auto Ready = [Calm] { return TideStill(*Calm); };
		if (Name == TEXT("tidespeed"))
		{
			// How fast it is at its fullest: twenty finished towers and a late, tough wave on three islands. Start it with r.VSync 0 and t.MaxFPS 0.
			const TSharedRef<TArray<float>> Took = MakeShared<TArray<float>>();
			FTideBoard::bAll = true;
			for (const int32 I : { 0, 5, 7 }) Stops.Append({
				{ TEXT("pick"), 1.f, [this, Board, I] { Menu->Spots.Focus("StartTide"); if (auto* D = Board()) { D->bSetup = true; D->Island = I; D->Settings.Invincible = true; } }, Yes, false },
				{ TEXT("start"), 1.f, Go("StartTide"), Yes, false },
				{ TEXT("crew"), 1.5f, Crew(20, I % Tide::Heroes, 38, 12.f), Yes, false },
				{ TEXT("send"), 1.f, [this, Calm] { *Calm = 0; Press(EKeys::SpaceBar); }, Yes, false },
				{ TEXT("on"), 1.f, On(9), Yes, false },
				{ TEXT("ready"), 600.f, [Calm] { *Calm = 0; }, Ready, false, true },
				{ TEXT("play"), 20.f, [this, Took] { Took->Reset(); Always = [Took] { Took->Add(FApp::GetDeltaTime() * 1000.f); }; }, Yes, false },
				{ FString::Printf(TEXT("speed_%d"), I), .5f, [this, Took, I, Board]
				{
					Always = nullptr;
					Took->Sort();
					float Sum = 0; for (float V : *Took) Sum += V;
					const int32 N = Took->Num();
					if (N) UE_LOG(LogTemp, Display, TEXT("MENU: TIDESPEED island %d: %.1f fps on average, slowest 1 in 100 %.1f ms, %d pictures, %d surfers, %d towers"), I, 1000.f * N / Sum, (*Took)[FMath::Min(N - 1, N * 99 / 100)], N, Board() ? int(Board()->Game.Pack.size()) : 0, Board() ? int(Board()->Game.Towers.size()) : 0);
				}, [Took] { return Took->Num() > 0; } }
			});
			return;
		}
		if (Name == TEXT("tideisles") && FParse::Param(FCommandLine::Get(), TEXT("TideFight")))
		{
			// How a fight looks and feels, picture by picture: a usual team in a usual wave, from above and from close up, then a boss, an ability and the Backwash.
			// Start it with -UseFixedTimeStep -FPS=15, or a slow computer skips everything that happens between two pictures.
			FTideBoard::bAll = true;
			int32 Wave = 9;
			FParse::Value(FCommandLine::Get(), TEXT("TideWave="), Wave);
			Stops = {
				{ TEXT("start"), 1.f, Go("StartTide"), Yes, false },
				{ TEXT("crew"), 1.f, Crew(8, 0, Wave, 1.f), Yes, false },
				{ TEXT("send"), .5f, [this, Calm] { *Calm = 0; Press(EKeys::SpaceBar); }, Yes, false },
				{ TEXT("on"), .2f, On(10), Yes, false },
				{ TEXT("ready"), 600.f, [Calm, Board] { *Calm = 0; if (auto* D = Board()) D->bPaused = true; }, Ready, false, true },
				{ TEXT("go"), 1.5f, [Board] { if (auto* D = Board()) D->bPaused = false; }, Yes }
			};
			for (int32 I = 0; I < 5; ++I) Stops.Add({ TEXT("wide"), .35f, [] {}, Yes });
			Stops.Add({ TEXT("near"), .6f, [this] { Menu->MouseMoved(Aimed(560, 300) * Player->ViewScale() * Menu->Fit); for (int32 I = 0; I < 5; ++I) Press(EKeys::MouseScrollUp); }, Yes });
			for (int32 I = 0; I < 5; ++I) Stops.Add({ TEXT("close"), .35f, [] {}, Yes });
			Stops.Add({ TEXT("trick"), .5f, Trick(0), Yes });
			for (int32 I = 0; I < 2; ++I) Stops.Add({ TEXT("trick"), .5f, [] {}, Yes });
			Stops.Add({ TEXT("boss"), 4.f, [this, Board] { for (int32 I = 0; I < 8; ++I) Press(EKeys::MouseScrollDown); if (auto* D = Board()) { D->Game.Skip(10); D->Game.Send(); } }, Yes });
			for (int32 I = 0; I < 3; ++I) Stops.Add({ TEXT("boss"), 3.f, [] {}, Yes });
			Stops.Add({ TEXT("wash"), .5f, [this, Board] { if (auto* D = Board()) D->Game.Charge = 30; Press(EKeys::F); }, Yes });
			for (int32 I = 0; I < 3; ++I) Stops.Add({ TEXT("wash"), .5f, [] {}, Yes });
			return;
		}
		if (Name == TEXT("tideisles") && FParse::Param(FCommandLine::Get(), TEXT("TideTour")))
		{
			// Every island in an early wave, a full late one and a boss fight, each from the usual height and close up. -TideFrom=3 -TideTo=6 takes only some.
			int32 From = 0, To = Tide::Maps - 1;
			FParse::Value(FCommandLine::Get(), TEXT("TideFrom="), From);
			FParse::Value(FCommandLine::Get(), TEXT("TideTo="), To);
			FTideBoard::bAll = true;
			struct FPart { const TCHAR* Word; int Most, Wave; float Tough, Time; FVector2f Near; };
			static const FPart Parts[] = { { TEXT("early"), 4, 3, 1.5f, 9, { 480, 400 } }, { TEXT("late"), 20, 33, 9.f, 16, { 800, 480 } }, { TEXT("boss"), 20, 39, 9.f, 12, { 400, 680 } } };
			FString Only; FParse::Value(FCommandLine::Get(), TEXT("TidePart="), Only); // -TidePart=late takes only those
			for (int32 I = From; I <= To; ++I) for (const FPart& P : Parts) if (Only.IsEmpty() || Only.Contains(P.Word)) Stops.Append({
				{ TEXT("pick"), 1.f, [this, Board, I] { Menu->Spots.Focus("StartTide"); if (auto* D = Board()) { D->bSetup = true; D->Island = I; D->Settings.Invincible = true; D->Settings.Events = 0; } }, Yes, false },
				{ TEXT("start"), 1.f, Go("StartTide"), Yes, false },
				{ TEXT("crew"), 1.f, Crew(P.Most, I % Tide::Heroes, P.Wave, P.Tough), Yes, false },
				{ TEXT("talent"), 1.2f, [this, Board] { if (auto* D = Board()) if (D->Asks() != FTideBoard::EAsk::Nothing) Press(EKeys::One); }, Yes, false },
				{ TEXT("talent"), 1.2f, [this, Board] { if (auto* D = Board()) if (D->Asks() != FTideBoard::EAsk::Nothing) Press(EKeys::One); }, Yes, false },
				{ TEXT("talent"), 1.2f, [this, Board] { if (auto* D = Board()) if (D->Asks() != FTideBoard::EAsk::Nothing) Press(EKeys::One); }, Yes, false },
				{ TEXT("send"), .5f, [this] { GEngine->Exec(nullptr, TEXT("r.ScreenPercentage 20")); Press(EKeys::SpaceBar); }, Yes, false }, // small while nobody looks
				{ TEXT("on"), .2f, On(P.Time), Yes, false },
				{ TEXT("ready"), 600.f, [Calm, Board] { GEngine->Exec(nullptr, TEXT("r.ScreenPercentage 100")); *Calm = 0; if (auto* D = Board()) D->bPaused = true; }, Ready, false, true },
				{ FString::Printf(TEXT("%02d_%s"), I, P.Word), 1.f, [Board] { if (auto* D = Board()) D->bPaused = false; }, Yes },
				{ FString::Printf(TEXT("%02d_%s_near"), I, P.Word), 1.f, [this, P] { Menu->MouseMoved(Aimed(P.Near.X, P.Near.Y) * Player->ViewScale() * Menu->Fit); for (int32 K = 0; K < 5; ++K) Press(EKeys::MouseScrollUp); }, Yes },
				{ TEXT("back"), .5f, [this] { for (int32 K = 0; K < 8; ++K) Press(EKeys::MouseScrollDown); }, Yes, false }
			});
			return;
		}
		if (Name == TEXT("tideisles") && FParse::Param(FCommandLine::Get(), TEXT("TideWheel")))
		{
			// At the wheel: from above into the car, after the crowd with the player's own keys, a jump off a terrace, and up again. Also with -UseFixedTimeStep -FPS=15.
			FTideBoard::bAll = true;
			int32 Wave = 9, Pictures = 24, Isle = 0, Rank = 0, Took = 0, First = 0; // -TideFirst=12 drives that many steps before the first picture, and -TideRank=9 -TideTook=1 for a driver with the second of every two talents
			FParse::Value(FCommandLine::Get(), TEXT("TideRank="), Rank);
			FParse::Value(FCommandLine::Get(), TEXT("TideTook="), Took);
			FParse::Value(FCommandLine::Get(), TEXT("TideFirst="), First);
			FParse::Value(FCommandLine::Get(), TEXT("TideIsland="), Isle);
			FParse::Value(FCommandLine::Get(), TEXT("TideWave="), Wave);
			FParse::Value(FCommandLine::Get(), TEXT("TidePictures="), Pictures);
			// A good crew can finish the wave meanwhile, and then the prizes wait for somebody to choose.
			Always = [this, Board, Rank, Took] { if (auto* D = Board()) { if (D->Game.Choosing()) D->TakePrize(*Menu, 0); if (const int H = D->Game.Hired(); H >= 0) D->Game.Towers[H].Level = FMath::Max(D->Game.Towers[H].Level, Rank); if (const int Tier = D->Game.TalentWaiting(); Tier >= 0) D->Game.PickTalent(Tier, Took); } };
			const auto Hunt = [Board]
			{
				FTideBoard* D = Board();
				const int H = D ? D->Game.Hired() : -1;
				if (H < 0) return;
				const Tide::Structure& T = D->Game.Towers[H];
				const Tide::Unit* Next = nullptr;
				float Best = 1.e9f;
				for (const Tide::Unit& U : D->Game.Pack) if (!U.Away() && !U.Aloft() && U.Hit <= 0) if (const float Far = Tide::Distance(U.Pos, T.Pos); Far < Best) { Best = Far; Next = &U; }
				const Tide::Point To = Next ? Next->Pos : Tide::Point{ 740, 545 };
				const float Off = FMath::FindDeltaAngleRadians(T.Heading, FMath::Atan2(To.Y - T.Pos.Y, To.X - T.Pos.X));
				D->Pressed.Reset();
				D->Pressed.Add(EKeys::W);
				if (FMath::Abs(Off) > .12f) D->Pressed.Add(Off > 0 ? EKeys::D : EKeys::A);
				if (FMath::Abs(Off) < .3f && Best > 150) D->Pressed.Add(EKeys::LeftShift);
			};
			const auto Drives = [Board] { return Board() && Board()->bWheel; };
			Stops = {
				{ TEXT("pick"), .5f, [this, Board, Isle] { Menu->Spots.Focus("StartTide"); if (auto* D = Board()) { D->Island = Isle; } }, Yes, false },
				{ TEXT("start"), 1.f, Go("StartTide"), Yes, false },
				{ TEXT("free"), .5f, [] {}, [Board] { return Board() && Board()->Game.Hired() >= 0 && Board()->Bare(); } },
				{ TEXT("crew"), 1.f, Crew(8, 0, Wave, 1.f), Yes, false },
				{ TEXT("send"), .5f, [this, Calm] { *Calm = 0; Press(EKeys::SpaceBar); }, Yes, false },
				{ TEXT("on"), .2f, On(9), Yes, false },
				{ TEXT("ready"), 600.f, [Calm, Board] { *Calm = 0; if (auto* D = Board()) D->bPaused = true; }, Ready, false, true },
				{ TEXT("jump"), .3f, [this, Board] { if (auto* D = Board()) D->bPaused = false; Press(EKeys::B); }, Drives },
				{ TEXT("down"), .3f, Hunt, Drives }
			};
			for (int32 I = 0; I < Pictures; ++I) Stops.Add({ TEXT("drive"), .27f, Hunt, Drives, I >= First, false, [Rank] { return Rank > 0 && ATideCrew::TalentsLanded > 0; } });
			Stops.Add({ TEXT("sign"), .1f, [Board] { if (auto* D = Board()) { D->Guest = Tide::Van; D->Entering = 2.4f; } }, Drives }); // what a boss is called, small and away from the car
			Stops.Add({ TEXT("up"), .3f, [this] { Press(EKeys::B); }, [Board] { return Board() && !Board()->bWheel; } });
			Stops.Add({ TEXT("above"), .8f, [] {}, Yes });
			// A crate falls, lies there, and the driver fetches it.
			Stops.Add({ TEXT("falls"), .45f, [Board] { if (auto* D = Board()) { D->Game.Parcels.clear(); D->Game.Drop(); } }, [Board] { return Board() && Board()->Game.Parcels.size() == 1; } });
			Stops.Add({ TEXT("lies"), 90.f, [] {}, [Board] { return Board() && !Board()->Game.Parcels.empty() && Board()->Game.Parcels[0].Age > 1.6f; }, true, true });
			Stops.Add({ TEXT("fetch"), .8f, [this, Board] { if (auto* D = Board(); D && !D->Game.Parcels.empty()) { D->Selected = D->Tool = -1; D->Cursor = D->Game.Parcels[0].Pos; D->Place(*Menu); } }, [Board] { return Board() && Board()->Game.Hired() >= 0 && Board()->Game.Towers[Board()->Game.Hired()].bDrives; } });
			Stops.Add({ TEXT("opens"), 200.f, [Calm] { *Calm = 0; }, [Board] { return Board() && Board()->bUnpacked; }, true, true });
			return;
		}
		if (Name == TEXT("tideisles") && FParse::Param(FCommandLine::Get(), TEXT("TideLegends")) && FillTideLegends()) return;
		if (Name == TEXT("tideisles") && FillTideMoments()) return;
		if (Name == TEXT("tideisles"))
		{
			// Every island in the middle of a wave, one picture each. -TideFrom=3 -TideTo=6 takes only some.
			int32 From = 0, To = Tide::Maps - 1;
			FParse::Value(FCommandLine::Get(), TEXT("TideFrom="), From);
			FParse::Value(FCommandLine::Get(), TEXT("TideTo="), To);
			FTideBoard::bAll = true;
			for (int32 I = From; I <= To; ++I) Stops.Append({
				{ TEXT("pick"), 1.f, [this, Board, I] { Menu->Spots.Focus("StartTide"); if (auto* D = Board()) { D->bSetup = true; D->Island = I; } }, Yes, false },
				{ TEXT("start"), 1.f, Go("StartTide"), Yes, false },
				{ TEXT("crew"), 1.5f, Crew(9, I % Tide::Heroes, 12 + I, 2.f), Yes, false },
				{ TEXT("send"), 1.f, [this, Calm] { *Calm = 0; Press(EKeys::SpaceBar); }, Yes, false },
				{ TEXT("on"), .5f, On(11), Yes, false },
				{ TEXT("talent"), 1.2f, [this, Board] { if (auto* D = Board()) if (D->Asks() != FTideBoard::EAsk::Nothing) Press(EKeys::One); }, Yes, false },
				{ TEXT("talent"), 1.2f, [this, Board] { if (auto* D = Board()) if (D->Asks() != FTideBoard::EAsk::Nothing) Press(EKeys::One); }, Yes, false },
				{ TEXT("talent"), 1.2f, [this, Board] { if (auto* D = Board()) if (D->Asks() != FTideBoard::EAsk::Nothing) Press(EKeys::One); }, Yes, false },
				{ TEXT("ready"), 600.f, [Calm, Board] { *Calm = 0; if (auto* D = Board()) D->bPaused = true; }, Ready, false, true },
				{ FString::Printf(TEXT("isle_%d"), I), 3.f, [Board] { if (auto* D = Board()) D->bPaused = false; }, Yes }
			});
			return;
		}
		// Straight in the level of tower defense. -TideIsland=5 takes another island than the first.
		int32 Which = 0;
		FParse::Value(FCommandLine::Get(), TEXT("TideIsland="), Which);
		Stops = {
			{ TEXT("islands"), 3.f, [this, Board, Which] { Menu->Spots.Focus("StartTide"); FTideBoard::bAll = true; if (auto* D = Board()) { D->Island = Which; } }, Yes },
			{ TEXT("start"), 1.5f, Go("StartTide"), Yes },
			{ TEXT("money"), .1f, [Board] { if (auto* D = Board()) D->Game.Coins += 1500; }, Yes, false },
			{ TEXT("crew"), 1.5f, Crew(12, 0, 14, 2.f), Yes, false },
			// The very first time, the materials and pictures of all this are still being made.
			{ TEXT("ready"), 900.f, [] {}, Ready, true, true },
			{ TEXT("wave"), 9.f, [this] { Press(EKeys::SpaceBar); }, Yes },
			// A picture takes seconds without a graphics card, so the clock runs ahead by itself.
			{ TEXT("later"), 12.f, On(9), Yes },
			{ TEXT("much_later"), 12.f, On(9), Yes },
			{ TEXT("placing"), 4.f, [Board, Click] { if (auto* D = Board()) { D->Game.Coins = 900; D->Selected = -1; D->Pick(Tide::Cannon); D->Cursor = { 700, 300 }; D->bPaused = true; } }, Yes },
			{ TEXT("chosen"), 4.f, [Board] { if (auto* D = Board()) { D->Tool = -1; D->Selected = 0; } }, Yes }
		};
		return;
	}
	Stops = {
		{ TEXT("title"), 1.5f, [] { FTideBoard::bAll = true; }, [this] { return Menu->Current() == EMenu::Title; } },
		{ TEXT("modes"), 1.1f, Go("Modes"), [this] { return Menu->Current() == EMenu::Modes; } },
		{ TEXT("islands"), 1.7f, Go("TowerDefense"), Yes },
		{ TEXT("more"), 1.7f, Go("ShelfNext"), Yes },
		{ TEXT("rules"), 1.9f, Go("Rules"), Yes },
		{ TEXT("rulesback"), .4f, [this] { Press(EKeys::Escape); }, Yes },
		{ TEXT("souvenirs"), 1.7f, Go("Souvenirs"), Yes },
		{ TEXT("souvenirsback"), .4f, [this] { Press(EKeys::Escape); }, Yes },
		{ TEXT("less"), .5f, Go("ShelfBack"), Yes },
		{ TEXT("pickisland"), .6f, Go("Island0"), Yes },
		{ TEXT("start"), .9f, Go("StartTide"), Yes },
		{ TEXT("money"), .1f, [Board] { if (auto* D = Board()) D->Game.Coins += 1500; }, Yes, false },
		{ TEXT("cannon"), .5f, Go("TideKit0"), Yes },
		{ TEXT("cannonhere"), .5f, Click(385, 365), Yes },
		{ TEXT("send"), .8f, [this] { Press(EKeys::SpaceBar); }, Yes },
		{ TEXT("cannonpanel"), .9f, Click(385, 365), Yes },
		{ TEXT("up1"), .7f, [this] { Press(EKeys::Q); }, Yes },
		{ TEXT("up2"), .7f, [this] { Press(EKeys::Q); }, Yes },
		{ TEXT("up3"), .9f, [this] { Press(EKeys::Q); }, Yes },
		{ TEXT("trayback"), .3f, Go("Clear"), Yes },
		{ TEXT("zap"), .4f, Go("TideKit3"), Yes },
		{ TEXT("zaphere"), .5f, Click(591, 350), Yes },
		{ TEXT("zappanel"), .6f, Click(591, 350), Yes },
		{ TEXT("zapups"), 1.f, [this] { for (int I = 0; I < 3; ++I) Press(EKeys::E); }, Yes },
		{ TEXT("merge"), .8f, [this] { Press(EKeys::M); }, Yes },
		{ TEXT("eel"), 4.f, Click(385, 365), Yes },
		{ TEXT("crew"), .8f, Crew(15, 0, 28, 2.6f), Yes },
		{ TEXT("wave28"), 9.f, [this] { Press(EKeys::SpaceBar); }, Yes },
		{ TEXT("trick1"), 2.5f, Trick(0), Yes },
		{ TEXT("trick2"), 2.5f, Trick(1), Yes },
		{ TEXT("trick3"), 2.5f, Trick(0), Yes },
		{ TEXT("backwash"), 3.5f, [this, Board] { if (auto* D = Board()) D->Game.Charge = 30; Press(EKeys::F); }, Yes },
		{ TEXT("leave"), .4f, [this] { Press(EKeys::Escape); }, Yes, false },
		{ TEXT("yes"), .5f, [this] { if (Menu->bAsking) Menu->Answer(true); }, Yes, false },
		{ TEXT("lowtide"), .8f, [Board] { if (auto* D = Board()) D->Island = 5; }, Yes },
		{ TEXT("medium"), .5f, Go("Level1"), Yes, false },
		{ TEXT("start2"), .6f, Go("StartTide"), Yes },
		{ TEXT("crew2"), .8f, Crew(18, 5, 30, 1.8f), Yes },
		{ TEXT("king"), 12.f, [this] { Press(EKeys::SpaceBar); }, Yes },
		{ TEXT("trick4"), 2.6f, Trick(1), Yes },
		{ TEXT("trick5"), 2.6f, Trick(0), Yes },
		{ TEXT("trick6"), 2.6f, Trick(1), Yes },
		{ TEXT("won"), 25.f, [] {}, Yes, true, false, [Board] { return Board() && Board()->Game.Finished(); } },
		{ TEXT("end"), 4.f, [] {}, Yes }
	};
	InTheLevel();
}
