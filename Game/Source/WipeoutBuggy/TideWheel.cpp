// At the wheel in the tower defense mode: from above the island into the car, and back. Asks for the player's own buttons.
#include "TideBoard.h"
#include "GameSettings.h"
#include "MenuScreens.h"
#include "RoundController.h"
#include "SignKit.h"
#include "TideIslands.h"

bool SMenuScreens::AtWheel() const { return Page == EMenu::Defense && Defense && !Defense->bSetup && (Defense->bWheel || Defense->Game.Race.Driving()); }
void SMenuScreens::Hold(FKey Key, bool bDown) { if (Defense) Defense->Hold(Key,bDown); }

void SMenuScreens::HoldDefense() { if (Page == EMenu::Defense && Defense && !Defense->bSetup) Defense->Wait(); }

void FTideBoard::Wait()
{
	// The keys are let go somewhere else, so nobody would hear of it.
	Pressed.Reset(); Held = FHeld();
	if (!Game.Finished() && (Game.State == Tide::Phase::Running || Game.Race.Driving() || bAuto)) bPaused = true;
}

void FTideBoard::AtWheel(SMenuScreens& M, bool bOn)
{
	if (bWheel == bOn || (bOn && (!Eye || Game.Hired() < 0 || Game.Finished()))) return;
	bWheel = bOn; Pressed.Reset();
	Selected = Tool = -1; bMerge = false; bPaused = false; Card = -1;
	if (!bOn) { Game.Park(); return; }
	if (!bDrove) { bDrove = true; Write(); }
	FTideSound::Say(M,Game.Towers[Game.Hired()].Star,TEXT("start")); Spoke = 8;
}

bool FTideBoard::WheelKey(SMenuScreens& M, FKey Key)
{
	const FGameSettings& Set = FGameSettings::Get();
	// A chosen tower may use the same button on a gamepad, to merge.
	if (!Game.Race.Driving() && Set.Uses(EAct::Build,Key) && (bWheel || !Key.IsGamepadKey() || Selected < 0)) { AtWheel(M,!bWheel); return true; }
	const bool bRaces = Game.Race.Driving();
	if (!bWheel && !bRaces) return false;
	if (bPaused && (bRaces || Key != EKeys::LeftMouseButton)) { bPaused = false; return true; } // back from another window
	for (const EAct A : { EAct::Go, EAct::Brake, EAct::Left, EAct::Right, EAct::Boost, EAct::Drift }) if (Set.Uses(A,Key)) return true; // held, see Drive
	if (Key == EKeys::LeftMouseButton) return false;
	if (bRaces)
	{
		if (Key == EKeys::Escape || Set.Uses(EAct::Menu,Key)) Game.Quit();
		else if (Set.Uses(EAct::Reset,Key)) bPutBack = true;
		else if (Set.Uses(EAct::Wave,Key)) { if (!RealCar) AtWheel(M,false); Launch(M); }
		return true;
	}
	if (Key == EKeys::Escape || Set.Uses(EAct::Menu,Key)) AtWheel(M,false);
	else if (Set.Uses(EAct::Wave,Key)) { if (Game.State == Tide::Phase::Ready) Launch(M); }
	else if (Set.Uses(EAct::Item1,Key) || Set.Uses(EAct::Item2,Key)) { if (const int H = Game.Hired(); H >= 0) Unleash(M,H,Set.Uses(EAct::Item1,Key) ? 0 : 1); }
	else if (Set.Uses(EAct::Trick,Key)) Backwash();
	return true;
}

void FTideBoard::Drive(SMenuScreens& M, float Dt)
{
	const FGameSettings& Set = FGameSettings::Get();
	const auto Down = [this,&Set](EAct A) { for (int D = 0; D < FGameSettings::Devices; ++D) if (const FKey K = Set.KeyOf(A,D); K.IsValid() && Pressed.Contains(K)) return 1.f; return 0.f; };
	const auto Axis = [&M](FKey K) { return M.Owner.IsValid() ? M.Owner->GetInputAnalogKeyState(K) : 0.f; };
	float Gas = Down(EAct::Go)-Down(EAct::Brake), Turn = Down(EAct::Right)-Down(EAct::Left);
	if (const FKey K = Set.KeyOf(EAct::Go,FGameSettings::Pad); K == EKeys::Gamepad_RightTrigger && FMath::Abs(Gas) < .1f) Gas = Axis(EKeys::Gamepad_RightTriggerAxis)-Axis(EKeys::Gamepad_LeftTriggerAxis);
	const float Lean = Axis(Set.RightSteer() ? EKeys::Gamepad_RightX : EKeys::Gamepad_LeftX);
	if (FMath::Abs(Lean) > FGameSettings::Live.Dead) Turn = Lean;
	if (FGameSettings::Live.bAutoGas && FMath::Abs(Gas) < .1f) Gas = 1;
	Held = { Gas,Turn,Down(EAct::Boost) > 0,Down(EAct::Drift) > 0 };
	const Tide::Derby& R = Game.Race;
	if (const int H = Game.Hired(); bRobot && H >= 0 && R.Now == Tide::Derby::Stage::Racing)
	{
		const Tide::Structure& T = Game.Towers[H];
		Robot.Look(R.Track,R.Next,T.Pos,T.Heading,T.Pace,RealCar ? RealCar(T.Star) : Tide::OwnWheels(),Dt);
		Held = { Robot.Gas,Robot.Turn,Robot.bBoost,false };
		if (Robot.bLost) { bPutBack = true; Robot.Again(R.Track,R.Next); }
	}
	if (bPutBack && !R.bTowed) { bPutBack = false; Game.Back(); } // the real car does it by itself
	if (!R.bTowed) Game.Steer(Held.Gas,Held.Turn,Held.bBoost);
}

void FTideBoard::WheelButton(SMenuScreens& M, Sign::FPainter& P, FVector2f At, FVector2f Size)
{
	const Sign::FKeyName Key = FGameSettings::Get().Hint(EAct::Build);
	M.Button(P,"Wheel",bWheel ? Sign::EPlate::Teal : Sign::EPlate::Mustard,At,Size,bWheel ? TEXT("Build") : TEXT("Drive"),27,[this,&M] { AtWheel(M,!bWheel); },bTouch ? nullptr : &Key,true);
}

void FTideBoard::WheelHud(SMenuScreens& M, Sign::FPainter& P)
{
	using namespace Sign;
	const int H = Game.Hired();
	if (H < 0) return;
	const Tide::Structure& T = Game.Towers[H];
	const FGameSettings& Set = FGameSettings::Get();
	// How far the wave is, small, because the road matters more here.
	if (Game.State == Tide::Phase::Running)
	{
		const FString Words = Game.Endless || Game.Wave > Game.Last() ? FString::Printf(TEXT("Wave %d"),Game.Wave) : FString::Printf(TEXT("Wave %d of %d"),Game.Wave,Game.Last());
		P.Plate(EPlate::Navy,{M.W-330,19},{310,78});
		P.Text(Words,{M.W-175,37},EFont::Sign,32,Mustard,EAlign::Center);
	}
	// How much boost there is.
	const float Mid = M.W*.5f, Low = 1080-46;
	P.Plate(EPlate::Navy,{Mid-300,Low-50},{600,76});
	P.Text(TEXT("Boost"),{Mid-276,Low-33},EFont::Sign,30,Mustard);
	P.Bar({Mid-150,Low-27},{424,28},T.Fuel,T.bBoost && T.Fuel > 0 ? Mustard : WaterLight,10);
	// Everybody he has just run over in one go.
	if (const int Hired = Game.Hired(); bWheel && Hired >= 0 && Game.Towers[Hired].Row > 2 && Game.Tune.Skittles > 0) P.Text(FString::Printf(TEXT("+%d%% harder"),FMath::RoundToInt(Game.Tune.Skittles*100*FMath::Clamp(Game.Towers[Hired].Row-2,0,4))),{Mid,212},EFont::ExtraBold,30,Cream,EAlign::Center,5);
	if (Bowled > 1) P.Text(FString::Printf(TEXT("x%d"),Bowled),{Mid,250},EFont::Black,FMath::Min(70.f+Bowled*5,130.f),Mustard,EAlign::Center,8);
	// The island from above: the way, the towers, who comes and where he is.
	const FVector2f At(24,1080-250), Size(372,226);
	P.Plate(EPlate::Navy,At,Size);
	const auto Spot = [&At](Tide::Point C) { return At+FVector2f(14+(C.X-40)*.243f,10+(C.Y-105)*.233f); };
	for (const Tide::Trail& R : Game.Roads)
	{
		TArray<FVector2f> Way;
		for (float S = 0; S <= R.Length; S += 24) Way.Add(Spot(R.At(S)));
		P.Line(Way,Sign::Hex(0xC79A5B),9);
	}
	for (const Tide::Structure& S : Game.Towers) if (S.Star < 0) P.Circle(Spot(S.Pos),6,Teal,2,Ink);
	for (int I = 0; I < Game.Tanks(); ++I) P.Circle(Spot(Game.Roads[I].Nodes.back()),11,WaterLight,3,Cream);
	for (const Tide::Unit& U : Game.Pack) if (U.Health > 0) P.Circle(Spot(U.Pos),U.Boss() ? 9 : 4,U.Along > .75f*Game.Roads[U.Way].Length ? Sign::Red : FLinearColor(1.f,.55f,.2f));
	for (const Tide::Parcel& X : Game.Parcels) P.Star(Spot(X.Pos),14+2*FMath::Sin(Game.Time*6),Mustard);
	const FVector2f Car = Spot(T.Pos), Nose(FMath::Cos(T.Heading),FMath::Sin(T.Heading)), Side(-Nose.Y,Nose.X);
	P.Shape({ Car+Nose*15, Car-Nose*9+Side*9, Car-Nose*9-Side*9 },Mustard);
	// What the buttons do.
	if (bTouch) return;
	const auto Name = [&Set,&P](EAct A) { const FKeyName K = Set.Hint(A); return FString(P.bPad ? K.Pad : K.Key); };
	const FString Help = Game.State == Tide::Phase::Ready ? FString::Printf(TEXT("%s  Next wave     %s  Build"),*Name(EAct::Wave),*Name(EAct::Build)) : FString::Printf(TEXT("%s  Boost     %s %s  Tricks     %s  Build"),*Name(EAct::Boost),*Name(EAct::Item1),*Name(EAct::Item2),*Name(EAct::Build));
	P.Text(Help,{Mid,Low-86},EFont::ExtraBold,24,Cream,EAlign::Center,4);
}
