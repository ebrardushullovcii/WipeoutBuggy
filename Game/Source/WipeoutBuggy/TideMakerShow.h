#pragma once

#include "TideBoard.h"
#include "TideMaker.h"
#include "TideRobot.h"

/** Needs the computer and not only the game. In MenuTideMaker.cpp, and the browser has its own. */
namespace TideClip
{
	void Copy(const FString& Text);
	FString Paste();
	bool Shift();
	bool Ctrl();
}

/**
 * Where players make islands: the page with all of theirs, the workbench, and what a friend's code holds.
 * On the workbench the real island stands there and everybody draws right on it. Let go of a line, and it becomes a road.
 */
struct FTideMaker
{
	explicit FTideMaker(FTideBoard& Of);
	enum class EPage : uint8 { Shelf, Bench, Friend, Share };
	enum class ETool : uint8 { Draw, Bend, Pond, Square, Rubber };
	enum class ETab : uint8 { Draw, Looks, Surfers, Towers, Rules };

	/** The part of the screen the camera leaves for the island, in design pixels from the left edge of the 1920. */
	TOptional<FBox2f> Room() const;
	/** From the island page. Somebody's first visit goes straight to work. */
	void Open(SMenuScreens& M);
	void Update(SMenuScreens& M, float Dt);
	void Paint(SMenuScreens& M, Sign::FPainter& P, float X);
	bool Press(SMenuScreens& M, FKey Key, bool bRepeat);
	/** One step of the stick, which is no key. */
	bool Step(SMenuScreens& M, FVector2f Way);
	void Moved(SMenuScreens& M);
	void LetGo(SMenuScreens& M);
	void Back(SMenuScreens& M);
	/** What the end of a game says and offers on such an island. */
	void Ending(SMenuScreens& M, Sign::FPainter& P, float Mid, float Y);
	/** Its picture on the postcard there. */
	void OnCard(const Sign::FPainter& P, FVector2f Size, float High);
	/** Somebody has won the island that is there. */
	void Won();
	void Play(SMenuScreens& M);
	static void Tuning(class FTunePage& P);
	static inline int Robots = 6;
	static inline bool bTries = true;

	// What the tests look at
	Tide::Draft D;
	TArray<Tide::Draft> Mine;
	/** Which of them is on the bench. */
	int Here = 0, Picked = 0;
	EPage Page = EPage::Shelf;
	ETab Tab = ETab::Draw;
	ETool Tool = ETool::Draw;
	Tide::Verdict Judges;
	/** Surfers who walk along the road that has just been drawn, and the tank at its end. Nobody shoots and nobody loses. Nothing until the ground is there. */
	/** The wave at which a game that was left waits for the island on the shelf, or 0. */
	int Waits() const;
	const Tide::Match* Walkers() const { return WalksOn == Tide::Grounds && WalksOn ? &Walk : nullptr; }
	/** With keys or a gamepad: the pen is on the island, and whether it draws. */
	bool bPen = false, bDown = false;
	Tide::Point Pen{ 740, 544 };
	/** The island of somebody else. */
	Tide::Draft Guest;
	TArray<Tide::Draft> Past;
	FString Said;
	const std::vector<Tide::Worry>& Troubles_() const { return Troubles; }

	void Recognise();

private:
	FTideBoard& Board;
	FSafeFile File{ TEXT("TideMine"), FSafeFile::IsTest() };
	static constexpr int MostMine = 30;
	/** The island and level that were picked before. */
	int WasIsland = 0, WasLevel = 0;
	int Lane = 0, Wet = 1, Sort = Tide::ForCrowds;
	/** The first card in the row, and the island the row has followed last. */
	int FirstCard = 0, Followed = -1;
	/** A wave made by hand that is open, or 0, and whose place in it gets somebody else. */
	int HandNo = 0, Choosing = -1;
	bool bCopied = false, bLooked = false;
	float KeepIn = 0, Since = 0, SaidFor = 0;
	Tide::Match Walk;
	int WalksOn = 0, NextWho = 0;
	/** How long the end page had been there when it was last drawn, or less than 0 while it isn't there. */
	float EndedBefore = -1;
	int StartPage = 0, LooksPage = 0, LooksFor = -1;
	float Rest = 0;
	EPage CameFrom = EPage::Bench;
	/** What is being typed: nothing, the name, or who made it. */
	int Typing = 0;
	FString Typed;
	unsigned Luck = 1;
	FString Letters;
	/** A corner in the hand. */
	int HeldRoad = -1, HeldCorner = -1;
	std::vector<Tide::Point> Stroke;
	/** As it was before the hand came down. */
	Tide::Draft Was, Grip; // before the hand came down, and with the corner it holds
	bool bMouse = false, bChanged = false;
	// What is worked out once for every change
	std::vector<Tide::Trail> Laid;
	std::vector<Tide::Worry> Troubles;
	struct FTiny { std::vector<Tide::Trail> Roads; std::vector<Tide::Strip> Land; };
	TMap<FString, FTiny> Tiny;
	/** What the thing under the mouse does. */
	FString Hint;

	void Say(const FString& Words) { Said = Words; SaidFor = 4; }
	void Load();
	void Keep();
	void Enter(EPage To);
	void Stand(const Tide::Draft& What);
	void Edit(int Which);
	void Remember();
	void Remember(const Tide::Draft& What);
	void Lay();
	/** Everything that changes the island goes through here: it can be undone, and the real island follows. */
	void Change(TFunctionRef<void(Tide::Draft&)> Do);
	void Settle();
	/** A game that waited since the last start brings its island along. This looks up whose it is, so that its pages and buttons are about that one. */
	void Stroll(float Dt);
	void Undo(SMenuScreens& M);
	bool Stops() const;
	void Begin(SMenuScreens& M);
	void Go(SMenuScreens& M);
	void End(SMenuScreens& M);
	void Rub(SMenuScreens& M);
	void Paste(SMenuScreens& M);
	void ShowCode(SMenuScreens& M);
	void Write(SMenuScreens& M, int What);
	void Written(SMenuScreens& M, bool bKeep);
	bool OnIsland(const SMenuScreens& M) const;
	Tide::Point Below(const SMenuScreens& M) const;
	FVector2f Spot(const SMenuScreens& M, Tide::Point Place) const;
	void TurnDial(SMenuScreens& M, Tide::Dial Which, int Way);

	bool Chip(SMenuScreens& M, const Sign::FPainter& P, FName Id, FVector2f At, FVector2f Size, const FString& Text, bool bOn, TFunction<void()> Act, float Px = 23);
	/** Something that is on or off, with a tick. */
	bool Tick(SMenuScreens& M, const Sign::FPainter& P, FName Id, FVector2f At, const TCHAR* Text, bool bOn, TFunction<void()> Act);
	void RowOf(SMenuScreens& M, const Sign::FPainter& P, FName Id, FVector2f At, float Wide, const FString& Words, const FString& Value, TFunction<void(int)> Turned, bool bUsual = true);
	void DialRow(SMenuScreens& M, const Sign::FPainter& P, Tide::Dial Which, FVector2f At, float Wide);
	void Little(const Sign::FPainter& P, const Tide::Draft& What, FVector2f At, float Scale);
	void Over(SMenuScreens& M, Sign::FPainter& P, float X);
	void NamePlate(SMenuScreens& M, const Sign::FPainter& P, FName Id, int What, FVector2f At, FVector2f Size);
	void Head(SMenuScreens& M, Sign::FPainter& P, const TCHAR* Words);
	void Photo(const Sign::FPainter& P, const Tide::Draft& What, FVector2f Size, float High);
	void ShowShelf(SMenuScreens& M, Sign::FPainter& P);
	void ShowBench(SMenuScreens& M, Sign::FPainter& P, float X);
	void ShowFriend(SMenuScreens& M, Sign::FPainter& P, float X);
	void ShowShare(SMenuScreens& M, Sign::FPainter& P, float X);
	void TabDraw(SMenuScreens& M, Sign::FPainter& P, FVector2f At);
	void TabLooks(SMenuScreens& M, Sign::FPainter& P, FVector2f At);
	void TabSurfers(SMenuScreens& M, Sign::FPainter& P, FVector2f At);
	void TabWave(SMenuScreens& M, Sign::FPainter& P, FVector2f At);
	void TabTowers(SMenuScreens& M, Sign::FPainter& P, FVector2f At);
	void TabRules(SMenuScreens& M, Sign::FPainter& P, FVector2f At);
	static TArray<FString> Special(const Tide::Draft& What);
	static FString InShort(const Tide::Draft& What);
	/** Rows that left and right turn instead of leaving. */
	TMap<FName, TFunction<void(int)>> Rows;
};
