#include "TideBoard.h"
#include "Dom/JsonObject.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "RoundController.h"
#include "TunePanel.h"

#include "GameModes.h"
static FGameModes::FStarter TideStart("TowerDefense", [](UWorld* World) { return FTideBoard::Start(World); });

using namespace Sign;

namespace
{
	FString ScoreKey(int Map, int Difficulty) { return FString::Printf(TEXT("island%d_level%d"), Map, Difficulty); }
	const FKeyName BackKey{ TEXT("Esc"), TEXT("B") };
}

bool FTideBoard::Offered()
{
	return FGameModes::Shown().Num() > 0;
}

bool FTideBoard::Start(UWorld* World)
{
	const ARoundController* Controller = World ? Cast<ARoundController>(World->GetFirstPlayerController()) : nullptr;
	if (!Controller || !Controller->Menu() || Controller->Menu()->Current() != EMenu::Modes) return false;
	Controller->Menu()->Open(EMenu::Defense);
	return true;
}

void FTideBoard::Choices(SMenuScreens& M, FPainter& P)
{
	M.Backdrop(P, TEXT("title"), true, .35f);
	const float Mid = M.W * .5f;
	P.Text(TEXT("Other ways to play"), { Mid, 176 }, EFont::Sign, 70, Mustard, EAlign::Center, 6);
	float Y = 336;
	const auto Mode = [&](FName Name, const FString& Title, const FString& Line)
	{
		const FVector2f At(Mid-496, Y), Size(992, 166);
		if (M.On(Name)) P.FocusRing(At,Size);
		P.Plate(EPlate::Navy,At,Size);
		P.Standing(Name == "TowerDefense" ? TEXT("cannon-0") : TEXT("buggy"), At + FVector2f(24, 10), { 144, 138 });
		P.Text(Title, At + FVector2f(198, 16), EFont::Sign, 48, Mustard);
		P.Text(Line, At + FVector2f(198, 89), EFont::ExtraBold, 27, Cream);
		P.Text(TEXT(">"), At + FVector2f(917, 36), EFont::Sign, 56, Mustard);
		M.Add(Name,At,Size,[&M,Name]
		{
			M.Sound(TEXT("ui_click"),3);
			if (M.Owner.IsValid() && FGameModes::Start(M.Owner->GetWorld(), Name)) return;
			M.Shake(Name);
		},true);
		Y += 198;
	};
	for (const FModeInfo* Item : FGameModes::Shown()) if (Item) Mode(Item->Name,Item->Title,Item->Line);
	M.Button(P,"Back",EPlate::Cream,{ 30,30 },{ 276,70 },TEXT("Main menu"),29,[&M] { M.Open(EMenu::Title); M.Spots.Focus("Modes"); },&BackKey,true,true);
}

FTideBoard::FTideBoard()
{
	FSafeFile::EFound Found;
	const TSharedRef<FJsonObject> Data = Scores.Load(Found);
	for (int I = 0; I < Tide::Maps; ++I)
		for (int D = 0; D < Tide::Levels; ++D)
		{
			int32 Stars = 0;
			if (Data->TryGetNumberField(ScoreKey(I,D),Stars)) Best[I][D] = FMath::Clamp(Stars,0,3);
		}
}

void FTideBoard::Save()
{
	const int Stars = Game.Life == Tide::TankLife ? 3 : Game.Life >= 10 ? 2 : 1;
	if (Best[Island][Level] >= Stars && bSaved) return;
	Best[Island][Level] = FMath::Max(Best[Island][Level],Stars);
	const TSharedRef<FJsonObject> Data = MakeShared<FJsonObject>();
	for (int I = 0; I < Tide::Maps; ++I)
		for (int D = 0; D < Tide::Levels; ++D) Data->SetNumberField(ScoreKey(I,D),Best[I][D]);
	bSaved = Scores.Save(Data);
}

bool FTideBoard::Unlocked(int Which) const
{
	return Which == 0 || bAll || Best[Which-1][0] || Best[Which-1][1] || Best[Which-1][2];
}

void FTideBoard::Begin(int Which, int Difficulty)
{
	Island = Which; Level = Difficulty;
	Game.Tune = Settings;
	Game.Begin(Which,Difficulty);
	bSetup = bMerge = bPaused = false;
	Speed = 1; Tool = Selected = -1; Page = 0;
	Toast = Delay = 0;
	Cursor = { 544, 348 };
}

void FTideBoard::Update(SMenuScreens& M, float Dt)
{
	if (bSetup) return;
	if (M.Owner.IsValid())
		if (const UTunePanel* F1 = M.Owner->GetGameInstance()->GetSubsystem<UTunePanel>(); F1 && F1->IsOpen()) return;
	Game.Tune = Settings;
	Toast -= Dt;
	Stick = M.Owner.IsValid() ? FVector2f(M.Owner->GetInputAnalogKeyState(EKeys::Gamepad_LeftX), -M.Owner->GetInputAnalogKeyState(EKeys::Gamepad_LeftY)) : FVector2f::ZeroVector;
	if (Stick.Size() > .2f && !Game.Finished()) Shift(Stick * Stick.Size() * 900.f * Dt);
	if (Game.Finished() || bPaused) return;
	const Tide::Phase Was = Game.State;
	const int Lives = Game.Life;
	Game.Advance(double(Dt)*Speed);
	if (Lives != Game.Life) M.Sound(TEXT("ui_back"),2);
	if (Game.State == Tide::Phase::Won)
	{
		Save(); M.Sound(TEXT("unlock_new")); M.Spots.Focus("Again");
	}
	else if (Game.State == Tide::Phase::Lost) { M.Sound(TEXT("ui_back"),2); M.Spots.Focus("Again"); }
	else if (Was == Tide::Phase::Running && Game.State == Tide::Phase::Ready)
	{
		Delay = 2.8f;
		Tell(FString::Printf(TEXT("Wave %d clear!    +%d XP"),Game.Wave,Game.Saved));
		M.Sound(TEXT("ui_click"),3);
	}
	else if (bAuto && Game.State == Tide::Phase::Ready && Game.Wave > 0 && (Delay -= Dt) <= 0) Game.Send();
}

void FTideBoard::PointAt(SMenuScreens& M)
{
	bStick = false;
	Cursor = { M.MouseAt.X - (M.W-1920)*.5f, M.MouseAt.Y };
}

void FTideBoard::Step(FVector2f D)
{
	// The menus turn the stick into single steps. Here it glides instead, in Update, and only arrow keys and the D-pad step.
	if (Stick.Size() < .45f) Shift(D * 32);
}

void FTideBoard::Shift(FVector2f By)
{
	bStick = true;
	Cursor.X = FMath::Clamp(Cursor.X+By.X,112.f,1376.f);
	Cursor.Y = FMath::Clamp(Cursor.Y+By.Y,165.f,928.f);
}

void FTideBoard::Pick(int Type)
{
	if (Game.Coins < Tide::Kits[Type].Cost) { Tell(TEXT("Need more XP")); return; }
	Tool = Tool == Type ? -1 : Type;
	bMerge = false; Selected = -1;
}

void FTideBoard::Place(SMenuScreens& M)
{
	const int Here = Game.Find(Cursor);
	if (bMerge)
	{
		const int I = Game.Fuse(Selected,Here);
		if (I < 0) { Tell(Game.Coins < 60 ? TEXT("Merging costs 60 XP") : TEXT("Pick a glowing partner")); return; }
		Selected = I; bMerge = false;
		Tell(UTF8_TO_TCHAR(Tide::Recipes[Game.Towers[I].Merge].Name)); M.Sound(TEXT("unlock_new"));
	}
	else if (Here >= 0) { Selected = Here; Tool = -1; M.Sound(TEXT("ui_click"),3); }
	else if (Tool >= 0)
	{
		const int I = Game.Build(Tool,Cursor);
		if (I < 0) { Tell(Game.Coins < Tide::Kits[Tool].Cost ? TEXT("Need more XP") : TEXT("Pick open ground beside the path")); return; }
		Selected = I; Tool = -1; M.Sound(TEXT("ui_click"),3);
	}
	else Selected = -1;
}

void FTideBoard::Buy(SMenuScreens& M, int Path)
{
	if (Game.Upgrade(Selected,Path)) M.Sound(TEXT("ui_click"),3);
	else Tell(Game.Valid(Selected) && !Game.Towers[Selected].Price(Path) ? TEXT("Fully upgraded") : TEXT("Need more XP"));
}

void FTideBoard::Merge()
{
	if (bMerge) { bMerge = false; return; }
	if (!Game.Valid(Selected)) return;
	for (int I = 0; I < int(Game.Towers.size()); ++I) if (Game.RecipeFor(Selected,I) >= 0)
	{
		bMerge = true; Tell(TEXT("Pick a glowing partner")); return;
	}
	Tell(TEXT("Upgrade two matching neighbours once each"));
}

void FTideBoard::Sell()
{
	if (Game.Sell(Selected)) { Selected = -1; bMerge = false; }
}

void FTideBoard::Launch()
{
	if (Game.State == Tide::Phase::Running) bPaused = !bPaused;
	else if (Game.Send()) { bPaused = false; Delay = 0; Toast = 0; }
}

void FTideBoard::Back(SMenuScreens& M)
{
	if (bSetup) { M.Open(EMenu::Modes); M.Spots.Focus("TowerDefense"); return; }
	if (bMerge) { bMerge = false; return; }
	if (Selected >= 0 || Tool >= 0) { Selected = Tool = -1; return; }
	if (Game.Finished() || (!Game.Wave && Game.Towers.empty())) { bSetup = true; M.Spots.Focus("StartTide"); return; }
	SMenuScreens::FAsk Ask;
	Ask.Title = TEXT("Leave this island?");
	Ask.Text = TEXT("This defense will end. Your stars and unlocked islands stay.");
	Ask.Yes = TEXT("Leave"); Ask.No = TEXT("Keep playing");
	Ask.OnYes = [this,&M] { bSetup = true; M.Spots.Focus("StartTide"); };
	M.Ask(MoveTemp(Ask));
}

bool FTideBoard::Press(SMenuScreens& M, FKey Key)
{
	if (Key == EKeys::Escape || Key == EKeys::RightMouseButton || Key == EKeys::Gamepad_FaceButton_Right) { Back(M); return true; }
	if (bSetup || Game.Finished()) return false;
	if (Key == EKeys::SpaceBar || Key == EKeys::Gamepad_Special_Right) Launch();
	else if (Key == EKeys::Enter || Key == EKeys::Gamepad_FaceButton_Bottom) { bStick = true; Place(M); }
	else if (Key == EKeys::Q || Key == EKeys::Gamepad_LeftShoulder || Key == EKeys::E || Key == EKeys::Gamepad_RightShoulder)
	{
		const int Way = Key == EKeys::Q || Key == EKeys::Gamepad_LeftShoulder ? -1 : 1;
		int I = Tool < 0 ? (Way > 0 ? -1 : 0) : Tool;
		for (int J = 0; J < Tide::Kinds; ++J)
		{
			I = (I + Way + Tide::Kinds) % Tide::Kinds;
			if (Game.Coins >= Tide::Kits[I].Cost) { Tool = I; Page = I/8; bMerge = false; Selected = -1; bStick = true; break; }
		}
	}
	else if (Key == EKeys::One || Key == EKeys::Gamepad_FaceButton_Left) Buy(M,0);
	else if (Key == EKeys::Two || Key == EKeys::Gamepad_FaceButton_Top) Buy(M,1);
	else if (Key == EKeys::M || Key == EKeys::Gamepad_LeftTrigger) Merge();
	else if (Key == EKeys::Delete || Key == EKeys::Gamepad_RightThumbstick) Sell();
	else if (Key == EKeys::F || Key == EKeys::Gamepad_RightTrigger) Game.Ring();
	else if (Key == EKeys::Tab || Key == EKeys::Gamepad_LeftThumbstick) Speed = Speed%3+1;
	else if (Key == EKeys::R || Key == EKeys::Gamepad_Special_Left) bAuto = !bAuto;
	return true;
}

void FTideBoard::Tuning(FTunePage& P, UTunePanel& Panel)
{
	P.Group = ETuneGroup::Rounds;
	UTunePanel* Host = &Panel;
	auto Current = [Host]() -> FTideBoard*
	{
		const ARoundController* C = Host->World() ? Cast<ARoundController>(Host->World()->GetFirstPlayerController()) : nullptr;
		return C && C->Menu() ? C->Menu()->Defense.Get() : nullptr;
	};
	P.Switch(TEXT("Open every island"), "TideAll", [] { return bAll; }, [](bool V) { bAll = V; }).Starts(0);
	P.Switch(TEXT("Tank never loses life"), "TideSafe", [] { return Settings.Invincible; }, [](bool V) { Settings.Invincible = V; }).Starts(0);
	const auto Percent = [&P](const TCHAR* Title, FName Id, float& Number)
	{
		P.Number(Title,TEXT("%"),Id,5,25,300,0,[&Number] { return Number*100.; },[&Number](double V) { Number = float(V*.01); }).Starts(100);
	};
	Percent(TEXT("Surfer speed"),"TidePace",Settings.Speed);
	Percent(TEXT("New surfer health"),"TideHealth",Settings.Health);
	Percent(TEXT("Tower damage"),"TideDamage",Settings.Damage);
	Percent(TEXT("XP earned"),"TideIncome",Settings.Income);
	P.Number(TEXT("Wave to try"),TEXT(""),NAME_None,1,1,Tide::Waves,0,[] { return double(Jump); },[](double V) { Jump = int(V); }).Starts(1);
	P.Action(TEXT("Go to that wave on the board"),[Current] { if (auto* B = Current(); B && !B->bSetup) B->Game.Skip(Jump); });
	P.Action(TEXT("Add 500 XP to this defense"),[Current] { if (auto* B = Current()) B->Game.Coins += 500; });
	P.Action(TEXT("Fill the backwash meter"),[Current] { if (auto* B = Current()) B->Game.Charge = 30; });
}
static FTunePageMaker TidePage(TEXT("Tower Defense"), 72, FTideBoard::Tuning);
