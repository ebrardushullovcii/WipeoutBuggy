// The first game teaches by playing: one short sentence at the moment it's useful, with a ring around what it is about.
#include "TideBoard.h"
#include "TideArt.h"
#include "TunePanel.h"

namespace TideSchoolLocal
{
	enum ELesson { Put, Arrivals, Tapped, Better, Car, Steering, Signs, Flood, Trick, Glue, Box, Saving, Rich, Lessons };
	struct FLesson { const TCHAR* Title; const TCHAR* Line; float For; };
	// For is how many seconds it stays at most. Doing it ends it sooner, and then it never comes back.
	const FLesson School[Lessons] = {
		{ TEXT("Put it where the ring is"), TEXT("The more road it reaches, the longer it can shoot"), 60 },
		{ TEXT("Stop them before the tank"), TEXT("Everyone who gets there drinks a life, big ones more"), 9 },
		{ TEXT("Make your tower better"), TEXT("Click the one with the ring, there's enough XP"), 40 },
		{ TEXT("Pick one of two paths"), TEXT("Yellow bars show what changes. One path goes to 6, the other to 2"), 40 },
		{ TEXT("Your driver can hit them too"), TEXT("Right-click the road, and the car goes straight through the crowd"), 14 },
		{ TEXT("Or take the wheel yourself"), TEXT("Press Drive, and again when you want to build"), 14 },
		{ TEXT("Coloured places help a tower"), TEXT("Each sign says what it gives: put the right tower on it"), 12 },
		{ TEXT("The Backwash is full"), TEXT("It washes everybody back towards the sea. Keep it for a bad moment"), 12 },
		{ TEXT("A tower has an ability now"), TEXT("Press its picture on the left when the road is full"), 14 },
		{ TEXT("Two towers can become one"), TEXT("Click one and press Merge. It shows what they become"), 16 },
		{ TEXT("Drive over the crate"), TEXT("Click it, or take the wheel. It doesn't stay for long"), 12 },
		{ TEXT("Let a tower save up by itself"), TEXT("Click a later number on its card, and it buys every step on the way"), 14 },
		{ TEXT("You have a lot of XP left"), TEXT("This one catches the most. Make it better, or build another"), 14 },
	};
	constexpr int All = (1 << Lessons) - 1;
}

/** Something more urgent has the place of the lessons. */
bool FTideBoard::Hushed() const
{
	if (Toast > 0 || Entering > 0 || Falling > 0) return true;
	for (const auto& U : Game.Pack) if (U.Boss() && U.Plan > 0 && U.Wind > 0) return true; // what a boss is up to matters more
	return false;
}

void FTideBoard::Learn(float Dt)
{
	using namespace TideSchoolLocal;
	const auto Knows = [this](int L) { return (Learned >> L & 1) != 0; };
	const auto Done = [this](int L) { if (!(Learned >> L & 1)) { Learned |= 1 << L; if (Lesson == L) { Lesson = -1; Breath = 2.5f; } Write(); } };
	Breath -= Dt;
	if (bSetup || Game.Finished() || Asks() != EAsk::Nothing || Learned == All || bAll || Riddle >= 0) { Lesson = -1; return; }
	const bool bReady = Game.State == Tide::Phase::Ready, bRuns = Game.State == Tide::Phase::Running;
	// Whoever does something without being told knows it already.
	if (Game.Built() > 0) Done(Put);
	if (Game.Valid(Selected) && Game.Towers[Selected].Star < 0) Done(Tapped);
	if (Game.Book.Tallest > 0) { Done(Tapped); Done(Better); }
	if (bDrove) Done(Steering);
	if (Game.Book.Seas) Done(Flood);
	if (Game.Book.Merged) Done(Glue);
	if (Game.Book.Crates) Done(Box);
	if (bRuns && Game.Hired() >= 0 && Game.Book.Rammed > 2) Done(Car);
	bool bPlans = false, bPower = false, bSpecial = false;
	for (const auto& T : Game.Towers) { bPlans |= T.Goal[0] || T.Goal[1]; bSpecial |= T.Under != 0; }
	if (bPlans) Done(Saving);
	if (bSpecial) Done(Signs);
	if (Lesson == Rich && (Game.Valid(Selected) || Tool >= 0)) Done(Rich);

	// What could be said right now, the most useful first.
	Pupil = -1;
	int Now = -1;
	const auto Could = [&](int L, bool bWhen) { if (Now < 0 && bWhen && !Knows(L)) Now = L; };
	const bool bHands = !bWheel && Tool < 0;
	Could(Put, Tool >= 0 && Tool < Tide::Kinds && !Game.Built() && Eye);
	Could(Arrivals, bRuns && Game.WaveAge > 2 && Game.Pack.size() > 0);
	if (bReady && Game.Wave > 0 && bHands && Selected < 0)
		for (int I = 0; I < int(Game.Towers.size()) && Pupil < 0; ++I)
			if (const auto& T = Game.Towers[I]; T.Star < 0) for (int Side = 0; Side < 2; ++Side) if (!T.Next(Side).Locked && Game.Afford(T.Price(Side))) Pupil = I;
	Could(Tapped, Pupil >= 0);
	if (Game.Valid(Selected) && Game.Towers[Selected].Star < 0) Could(Better, bHands && (Game.Afford(Game.Towers[Selected].Price(0)) || Game.Afford(Game.Towers[Selected].Price(1))));
	Could(Box, !Game.Parcels.empty() && Game.Parcels[0].Landed() && Game.Hired() >= 0);
	for (int I = 0; I < int(Game.Towers.size()); ++I) if (const auto& T = Game.Towers[I]; T.Star < 0 && Game.Ability(I) && T.Ready <= 0) bPower = true;
	Could(Trick, bRuns && bPower && Game.Pack.size() > 6);
	Could(Flood, bRuns && !Game.Rule().Pure && Game.Charge >= Game.SeaAt());
	Could(Car, bRuns && bHands && Game.Hired() >= 0 && Game.Wave >= 2 && Game.Pack.size() > 3);
	Could(Steering, bRuns && bHands && Game.Hired() >= 0 && Game.Wave >= 3);
	Could(Signs, Tool >= 0 && Tool < Tide::Kinds && Game.Built() > 0 && !Tide::Islands[Island].Squares.empty());
	if (Now < 0 && !Knows(Glue) && bReady && bHands && Game.Coins >= Game.Glue())
		for (int I = 0; I < int(Game.Towers.size()) && Now < 0; ++I) for (int J = I + 1; J < int(Game.Towers.size()); ++J) if (Game.RecipeFor(I, J) >= 0) { Pupil = I; Now = Glue; break; }
	Could(Saving, bReady && bHands && Game.Wave >= 6 && Game.Valid(Selected) && Game.Towers[Selected].Star < 0);

	// Whoever stops buying early on loses late, with thousands of XP in the pocket. The ring goes to the tower that did the most.
	if (Now < 0 && !Knows(Rich) && bReady && bHands && Selected < 0 && Game.Wave >= 6 && Game.Coins >= 500)
		for (int I = Pupil = -1; ++I < int(Game.Towers.size());)
			if (const auto& T = Game.Towers[I]; T.Star < 0 && (Pupil < 0 || T.Dealt > Game.Towers[Pupil].Dealt))
				for (int Side = 0; Side < 2; ++Side) if (!T.Next(Side).Locked && Game.Afford(T.Price(Side))) { Pupil = I; Now = Rich; }

	if (Lesson >= 0 && Now != Lesson && !(Lesson == Arrivals && bRuns)) Lesson = -1;
	if (Lesson < 0 && Now >= 0 && Breath <= 0) { Lesson = Now; if (Lasts[Now] <= 0) Lasts[Now] = School[Now].For; }
	if (Lesson >= 0 && !Hushed() && (Lasts[Lesson] -= Dt) <= 0) Done(Lesson); // only while it can be read
	// A good first place: as much of the middle of the road as possible, worked out once for each tower in the hand.
	if (Lesson == Put && GoodFor != Island * 100 + Tool)
	{
		GoodFor = Island * 100 + Tool;
		float Top = -1;
		const float Reach = Tide::Kits[Tool].Reach;
		for (float Y = 80; Y < 1000; Y += 30) for (float X = 80; X < 1840; X += 30)
		{
			const Tide::Point At{ X, Y };
			if (Game.Ground(At) != Tide::Site::Clear) continue;
			float Worth = 0;
			for (const auto& Road : Game.Roads) for (float Share = .12f; Share < .85f; Share += .01f)
			{
				const Tide::Point On = Road.At(Road.Length * Share);
				if (FMath::Square(On.X - X) + FMath::Square(On.Y - Y) < Reach * Reach) Worth += Share > .3f && Share < .7f ? 1.3f : 1.f;
			}
			if (Worth <= Top) continue;
			if (Eye)
			{
				// On rocks and slopes the ring would be bent, and a tower there looks like a mistake.
				const FVector2f Here = Eye->Spot(At);
				float Bend = 0;
				for (int I = 0; I < 4; ++I) { const float A = I * UE_PI / 4; const Tide::Point Off{ FMath::Cos(A) * 60, FMath::Sin(A) * 60 }; Bend = FMath::Max(Bend, float((Eye->Spot({ X + Off.X, Y + Off.Y }) + Eye->Spot({ X - Off.X, Y - Off.Y }) - Here * 2.f).Size())); }
				if (Bend > 7) continue;
			}
			Top = Worth; Good = At;
		}
		// Without a mouse the tower in the hand starts right there.
		if (bStick && Top > 0) Cursor = Good;
	}
}

bool FTideBoard::Teach(SMenuScreens& M, Sign::FPainter& P, FVector2f At)
{
	using namespace Sign;
	using namespace TideArt;
	using namespace TideSchoolLocal;
	if (Lesson < 0 || Hushed()) return false;
	const FLesson& L = School[Lesson];
	const float Beat = 5 * float(FMath::Sin(M.Now * 5));
	const auto Around = [&](FVector2f Pos, FVector2f Size) { P.FocusRing(Pos - FVector2f(Beat, Beat), Size + FVector2f(2 * Beat, 2 * Beat)); };
	const auto OnGround = [&](Tide::Point Where, float R)
	{
		if (!Eye) return;
		// A ring that lies on the ground, drawn from a few points of it.
		TArray<FVector2f> Dots;
		for (int I = 0; I <= 28; ++I) { const float A = I / 28.f * UE_TWO_PI; Dots.Add(Eye->Spot({ Where.X + FMath::Cos(A) * (R + Beat), Where.Y + FMath::Sin(A) * (R + Beat) })); }
		P.Line(Dots, Ink, 13); P.Line(Dots, Mustard, 7);
		const FVector2f Tip = Eye->Spot(Where, 420) + FVector2f(0, Beat * 2);
		P.Line({ Tip + FVector2f(0, -70), Tip, Tip + FVector2f(-26, -26), Tip, Tip + FVector2f(26, -26) }, Ink, 22);
		P.Line({ Tip + FVector2f(0, -70), Tip, Tip + FVector2f(-26, -26), Tip, Tip + FVector2f(26, -26) }, Mustard, 12);
	};
	switch (Lesson)
	{
	case Put: OnGround(Good, 44); break;
	case Tapped: case Glue: case Rich: if (Game.Valid(Pupil)) OnGround(Game.Towers[Pupil].Pos, 52); break;
	case Box: if (!Game.Parcels.empty()) OnGround(Game.Parcels[0].Pos, 46); break;
	case Flood: if (Below()) Around({ M.W - 320, Rim - 86 }, { 300, 72 }); break;
	case Steering: if (Below()) Around({ M.W - 320, Rim - 170 }, { 300, 72 }); break;
	case Trick: if (Below()) Around({ 20, Rim - 108 }, { 96, 92 }); break;
	default: break;
	}
	P.Plate(EPlate::Teal, At, { 1018, 88 });
	const int Who = Game.Hired();
	const int Face = Who >= 0 ? Game.Towers[Who].Star : Driver;
	P.Standing(UTF8_TO_TCHAR(Tide::Cast[Face].Art), At + FVector2f(14, 6), { 84, 76 });
	Fitted(P, L.Title, At + FVector2f(114, 6), 830, EFont::Sign, 31, Mustard, EAlign::Left);
	const TCHAR* Line = Lesson != Car || (!bTouch && !P.bPad) ? L.Line : bTouch ? TEXT("Tap the driver, then the road, and the car goes straight through the crowd") : TEXT("Point at the road and press X, and the car goes through the crowd");
	Fitted(P, Line, At + FVector2f(114, 43), 830, EFont::ExtraBold, 27, Cream, EAlign::Left);
	M.Button(P, "GotIt", EPlate::Cream, At + FVector2f(950, 18), { 52, 52 }, TEXT("X"), 26, [this] { if (Lesson >= 0) { Learned |= 1 << Lesson; Lesson = -1; Breath = 1.5f; Write(); } }, nullptr, true);
	return true;
}

void FTideBoard::SchoolTuning(FTunePage& P)
{
	P.Action(TEXT("Explain everything again"), [] { if (auto* B = Live) { B->Learned = 0; for (float& H : B->Lasts) H = 0; B->Write(); } });
	P.Action(TEXT("I know all of it"), [] { if (auto* B = Live) { B->Learned = TideSchoolLocal::All; B->Write(); } });
}
