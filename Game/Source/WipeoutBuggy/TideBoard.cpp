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
	/** By name, so that islands can change places. */
	FString ScoreKey(int Map, int Difficulty, const TCHAR* What = TEXT("stars")) { return FString::Printf(TEXT("%s_%d_%s"), *FString(UTF8_TO_TCHAR(Tide::Islands[Map].Name)).Replace(TEXT(" "), TEXT("")), Difficulty, What); }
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
	Live = this;
	FSafeFile::EFound Found;
	const TSharedRef<FJsonObject> Data = Scores.Load(Found);
	for (int I = 0; I < Tide::Maps; ++I)
		for (int D = 0; D < Tide::Levels; ++D)
		{
			int32 Stars = 0;
			if (Data->TryGetNumberField(ScoreKey(I,D),Stars)) Best[I][D] = FMath::Clamp(Stars,0,3);
			int32 Wave = 0;
			if (Data->TryGetNumberField(ScoreKey(I,D,TEXT("wave")),Wave)) Farthest[I][D] = FMath::Max(Wave,0);
		}
}

void FTideBoard::Save()
{
	const bool bWon = Game.State == Tide::Phase::Won;
	const int Stars = !bWon ? 0 : Game.Life >= Game.Full ? 3 : Game.Life*2 >= Game.Full ? 2 : 1;
	if (Best[Island][Level] >= Stars && Farthest[Island][Level] >= Game.Wave && bSaved) return;
	const int Before = Wins();
	Best[Island][Level] = FMath::Max(Best[Island][Level],Stars);
	Farthest[Island][Level] = FMath::Max(Farthest[Island][Level],Game.Wave);
	bOpened = false;
	for (const Tide::Island& I : Tide::Islands) bOpened |= I.Opens > Before && I.Opens <= Wins();
	const TSharedRef<FJsonObject> Data = MakeShared<FJsonObject>();
	for (int I = 0; I < Tide::Maps; ++I)
		for (int D = 0; D < Tide::Levels; ++D)
		{
			if (Best[I][D]) Data->SetNumberField(ScoreKey(I,D),Best[I][D]);
			if (Farthest[I][D]) Data->SetNumberField(ScoreKey(I,D,TEXT("wave")),Farthest[I][D]);
		}
	bSaved = Scores.Save(Data);
}

int FTideBoard::Wins() const
{
	int N = 0;
	for (const auto& Row : Best) N += Row[0] || Row[1] || Row[2];
	return N;
}

bool FTideBoard::Unlocked(int Which) const { return bAll || Wins() >= Tide::Islands[Which].Opens; }

void FTideBoard::GoOn(SMenuScreens& M)
{
	Game.Endless = true; Game.State = Tide::Phase::Ready;
	Delay = 2.8f; M.Sound(TEXT("ui_click"),3);
	Tell(TEXT("Now it never ends"));
}

void FTideBoard::Listen(SMenuScreens& M, float Seconds)
{
	struct FClip { const TCHAR* Name; int32 Versions; float Volume; };
	static const FClip Shots[Tide::Kinds] = { { TEXT("cannon_shot"), 8, .3f }, { TEXT("freezer_breath"), 6, .3f }, { TEXT("fan_gust"), 6, .3f }, { TEXT("bolt_zap"), 8, .3f }, { TEXT("decoy_punch"), 5, .35f },
		{ TEXT("whirlpool_gulp"), 3, .35f }, { TEXT("ramp_kick"), 6, .35f }, { TEXT("lighthouse_burn"), 6, .3f }, { TEXT("lifeguard_whistle"), 6, .25f }, { TEXT("max_talks"), 1, 0 }, { TEXT("ouch_step"), 8, .25f },
		{ TEXT("sublet_pinch"), 5, .4f }, { TEXT("topps_hits"), 7, .35f }, { TEXT("norbert_points"), 5, .35f }, { TEXT("clam_pays"), 3, 0 } };
	static const FClip Pops[] = { { TEXT("surfer_wipeout"), 10, .3f }, { TEXT("small_wipeout"), 7, .3f }, { TEXT("breaker_wipeout"), 5, .4f }, { TEXT("kite_fall"), 5, .35f }, { TEXT("rubber_pop"), 4, .4f } };
	// Whatever began in this very picture still has nearly all of its life.
	for (const Tide::Effect& E : Game.Effects)
	{
		if (E.Total - E.Life >= Seconds - .001f) continue;
		const auto Say = [&M](const FClip& C) { if (C.Volume > 0) Play(M, C.Name, C.Versions, C.Volume * Loud); };
		if (E.What == Tide::Cue::Shot) Say(Shots[E.Type]);
		else if (E.What == Tide::Cue::Pop) Say(E.Type == Tide::Van ? FClip{ TEXT("van_breakdown"), 1, .8f } : E.Type == Tide::King ? FClip{ TEXT("king_wipeout"), 1, .8f } : E.Type == Tide::Captain ? FClip{ TEXT("kite_captain_beaten"), 1, .8f } : Pops[E.Type < 5 ? E.Type : 0]);
		else if (E.What == Tide::Cue::Leak) Say({ TEXT("tank_hit"), 6, .7f });
		else if (E.What == Tide::Cue::Merge && E.Total > .6f) Say({ TEXT("towers_merge"), 1, .8f });
		else if (E.What == Tide::Cue::Horn && E.Total == .7f) Say({ TEXT("tsunami_wave"), 8, .8f });
		else if (E.What == Tide::Cue::Horn && E.Type == Tide::Van) Say({ TEXT("van_horn"), 3, .5f });
		else if (E.What == Tide::Cue::Horn && E.Type == Tide::King) Say({ TEXT("king_burp"), 4, .6f });
	}
}

void FTideBoard::Begin(int Which, int Difficulty)
{
	Island = Which; Level = Difficulty;
	Game.Tune = Settings;
	Game.Begin(Which,Difficulty);
	Plants.Reset();
	for (int J = 0; J < 900 && Plants.Num() < 13; ++J)
	{
		const FVector2f C(90 + J*379%1300, 165 + J*211%790);
		const float In = Tide::Inland(Which,{C.X,C.Y});
		bool bFree = In > 14 && In < 44 && Game.From({C.X,C.Y}) > 92 && Tide::Distance({C.X,C.Y},Game.Road.Nodes.back()) > 130;
		for (const Tide::Pool& W : Tide::Islands[Which].Pools) bFree &= Tide::Distance({C.X,C.Y},W.At) > W.Radius+40;
		for (const FVector2f& O : Plants) bFree &= FVector2f::Distance(O,C) > 95;
		if (bFree) Plants.Add(C);
	}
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
	Game.Advance(double(Dt)*Speed);
	Listen(M,Dt*Speed);
	if (Game.State == Tide::Phase::Won)
	{
		Save(); M.Sound(TEXT("unlock_new")); M.Spots.Focus("Again");
	}
	else if (Game.State == Tide::Phase::Lost) { Save(); Play(M,TEXT("tank_burst"),1,.8f); M.Spots.Focus("Again"); }
	else if (Was == Tide::Phase::Running && Game.State == Tide::Phase::Ready)
	{
		Delay = 2.8f;
		Tell(FString::Printf(TEXT("Wave %d clear!    +%d XP"),Game.Wave,Game.Saved));
		Play(M,TEXT("wave_clear"),1,.5f);
	}
	else if (bAuto && Game.State == Tide::Phase::Ready && Game.Wave > 0 && (Delay -= Dt) <= 0) Launch(M);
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
		Tool = -1; Play(M,TEXT("tower_build"),3,.7f);
	}
	else Selected = -1;
}

void FTideBoard::Buy(SMenuScreens& M, int Path)
{
	if (Game.Upgrade(Selected,Path)) Play(M,TEXT("tower_upgrade"),3,.6f);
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

void FTideBoard::Launch(SMenuScreens& M)
{
	if (Game.State == Tide::Phase::Running) bPaused = !bPaused;
	else if (Game.Send()) { bPaused = false; Delay = 0; Toast = 0; Play(M,Game.Next().Boss >= 0 ? TEXT("van_entrance") : TEXT("wave_start"),1,.6f); }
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
	if (Key == EKeys::SpaceBar || Key == EKeys::Gamepad_Special_Right) Launch(M);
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

void FTideBoard::Tuning(FTunePage& P, UTunePanel&)
{
	P.Group = ETuneGroup::Rounds;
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
	P.Number(TEXT("Wave to try"),TEXT(""),NAME_None,1,1,60,0,[] { return double(Jump); },[](double V) { Jump = int(V); }).Starts(1);
	Percent(TEXT("Loudness of towers and surfers"),"TideLoud",Loud);
	P.Action(TEXT("Go to that wave on the board"),[] { if (auto* B = Live; B && !B->bSetup) { B->Game.Skip(Jump); B->bPaused = false; } });
	P.Action(TEXT("Add 500 XP to this defense"),[] { if (auto* B = Live) B->Game.Coins += 500; });
	P.Action(TEXT("Fill the backwash meter"),[] { if (auto* B = Live) B->Game.Charge = 30; });
}
static FTunePageMaker TidePage(TEXT("Tower Defense"), 72, FTideBoard::Tuning);
