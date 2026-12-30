#pragma once

#include "MenuScreens.h"
#include "TideDefense.h"
#include "SafeFile.h"

/** Lives only while the player is in Tower Defense. No world actors or driving inputs. */
struct FTideBoard
{
	Tide::Match Game;
	FSafeFile Scores{ TEXT("Tide"), FSafeFile::IsTest() };
	int Best[Tide::Maps][Tide::Levels] = {};
	int Island = 0, Level = 0, Tool = -1, Selected = -1, Page = 0, Speed = 1;
	Tide::Point Cursor{ 530, 367 };
	bool bSetup = true, bPaused = false, bMerge = false, bAuto = false, bStick = false, bSaved = true;
	float Delay = 0, Toast = 0;
	FVector2f Stick = FVector2f::ZeroVector;
	FString Message;
	static inline bool bAll = false;
	static inline Tide::Rules Settings;
	static inline int Jump = 1;
	/** The one that is open, for F1. */
	static inline FTideBoard* Live = nullptr;
	FTideBoard();
	~FTideBoard() { if (Live == this) Live = nullptr; }
	static bool Offered();
	static bool Start(UWorld* World);
	static void Choices(SMenuScreens& M, Sign::FPainter& P);
	static void Tuning(class FTunePage& P, class UTunePanel& Panel);
	void Begin(int Which, int Difficulty);
	void Update(SMenuScreens& M, float Dt);
	void Paint(SMenuScreens& M, Sign::FPainter& P);
	void Board(const Sign::FPainter& P) const;
	void Panel(SMenuScreens& M, Sign::FPainter& P, float X);
	void Choose(SMenuScreens& M, Sign::FPainter& P, float X);
	void PointAt(SMenuScreens& M);
	void Pick(int Type);
	void Place(SMenuScreens& M);
	void Buy(SMenuScreens& M, int Path);
	void Merge();
	void Sell();
	void Launch();
	void Back(SMenuScreens& M);
	bool Press(SMenuScreens& M, FKey Key);
	void Step(FVector2f D);
	void Shift(FVector2f By);
	void Tell(const FString& Words) { Message = Words; Toast = 2.2f; }
	bool Unlocked(int Which) const;
	void Save();
};
