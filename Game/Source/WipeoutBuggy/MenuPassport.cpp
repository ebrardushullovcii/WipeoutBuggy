// "Passport": the stamps from all four modes, and the gifts its full pages brought. From the title. What the gifts are is in PassportGifts.cpp, and what they do on the road in GiftShow.cpp.
#include "Passport.h"
#include "Barefoot.h"
#include "Fingers.h"
#include "GameSettings.h"
#include "MenuKit.h"
#include "MenuScreens.h"
#include "PassportGifts.h"
#include "Trophies.h"

using namespace Sign;

namespace PassportPage
{
	struct FKind { const TCHAR* Title; const TCHAR* None; const TCHAR* NoneWhat; };
	static const FKind Kinds[int32(EGift::Count)] = {
		{ TEXT("On the roof"), TEXT("Nothing"), TEXT("An empty roof. Better for the fuel, worse for the mood.") },
		{ TEXT("Horns"), TEXT("The usual horn"), TEXT("The one the car came with. It has always done its job.") },
		{ TEXT("After a win"), TEXT("No show"), TEXT("You win, you nod, you drive on.") },
		{ TEXT("On the title"), TEXT("Nobody"), TEXT("The driver waits alone. They say they don't mind.") },
	};
	static TArray<const FPassportGift*> Of(int32 Kind)
	{
		TArray<const FPassportGift*> Out;
		for (const FPassportGift& G : PassportGifts::All()) if (int32(G.Kind) == Kind) Out.Add(&G);
		// What somebody has comes first.
		Out.StableSort([](const FPassportGift& A, const FPassportGift& B) { return PassportGifts::Owns(A.Name) && !PassportGifts::Owns(B.Name); });
		return Out;
	}
	/** How much fits. */
	struct FRoom
	{
		bool bPhone = Fingers::Used();
		float Wide, X0, Left, Head, Foot;
		FRoom(float W, float H) : Wide(FMath::Min(W - 60.f, 1800.f)), X0((W - Wide) * .5f), Left(bPhone ? 430.f : Wide < 1600.f ? 470.f : 560.f), Head(bPhone ? 112.f : 130.f), Foot(H - (bPhone ? 20.f : 44.f)) {}
		FVector2f At() const { return { X0 + Left + 24.f, Head }; }
		FVector2f Size() const { return { Wide - Left - 24.f, Foot - Head }; }
		float Strip() const { return bPhone ? 92.f : 104.f; }
		FIntPoint Grid() const
		{
			const FVector2f S(Size().X, Size().Y - Strip() - 84.f);
			return { FMath::Clamp(FMath::FloorToInt32(S.X / 216.f), 3, 6), FMath::Clamp(FMath::FloorToInt32(S.Y / 218.f), 2, 4) };
		}
		int32 Parts(int32 Kind) const { const FIntPoint G = Grid(); return FMath::DivideAndRoundUp(Of(Kind).Num() + 1, G.X * G.Y); }
	};
	static FString Much(int32 N, const TCHAR* One, const TCHAR* More) { return FString::Printf(TEXT("%d %s"), N, N == 1 ? One : More); }
	static const FLinearColor Shadow(.07f, .11f, .16f, 1.f);
}
using namespace PassportPage;

void SMenuScreens::OpenPassport()
{
	Sound(TEXT("ui_click"), 3);
	Open(EMenu::Passport);
	ShowGifts(PassportGifts::Waiting() ? -1 : FMath::Max(GiftTab, 0));
}

void SMenuScreens::LeavePassport(FName Sits)
{
	Sound(TEXT("ui_back"), 2);
	Open(EMenu::Title);
	Spots.Focus(Sits);
}

void SMenuScreens::ShowGifts(int32 Tab, int32 Part)
{
	GiftTab = Tab; GiftPart = Part;
	if (Tab < 0) { const TArray<FName> Three = PassportGifts::Offers(); Spots.Focus(Three.Num() ? Three[0] : FName("Home")); return; }
	const FPassportGift* On_ = PassportGifts::Worn(EGift(Tab));
	Spots.Focus(On_ && !Part ? On_->Name : FName("GiftNone"));
}

void SMenuScreens::TurnGifts(int32 Way)
{
	Sound(TEXT("ui_click"), 3);
	const FRoom R(W, H);
	if (GiftTab >= 0) if (const int32 To = GiftPart + Way; To >= 0 && To < R.Parts(GiftTab)) { ShowGifts(GiftTab, To); return; }
	const int32 First = PassportGifts::Waiting() ? -1 : 0, Num = int32(EGift::Count) - First;
	const int32 Tab = (GiftTab - First + Way + Num) % Num + First;
	ShowGifts(Tab, Way < 0 && Tab >= 0 ? R.Parts(Tab) - 1 : 0);
}

void SMenuScreens::Passport(FPainter& P)
{
	const FRoom R(W, H);
	// The last gift was just taken, or the cloud brought one.
	const int32 Waits = PassportGifts::Waiting();
	if (GiftTab < 0 && !Waits) { const FPassportGift* New = PassportGifts::Find(GiftNew); ShowGifts(New ? int32(New->Kind) : 0); }
	Backdrop(P, TEXT("drive-jump"), true, .5f);
	const FKeyName BackKey = FGameSettings::Get().Hint(EAct::Back);
	Button(P, "Home", EPlate::Cream, { R.X0, R.bPhone ? 14.f : 30.f }, { R.bPhone ? 210.f : 176.f, R.bPhone ? 84.f : 66.f }, TEXT("Back"), R.bPhone ? 30 : 26, [this] { LeavePassport("Passport"); }, &BackKey, true, true);
	P.Text(TEXT("Passport"), { R.X0 + 236, R.bPhone ? 24.f : 30.f }, EFont::Sign, 54, Mustard, EAlign::Left, 6);
	PassportCard(P, { R.X0, R.Head }, { R.Left, R.Foot - R.Head });

	// The tabs.
	const FVector2f At = R.At(), Size = R.Size();
	const int32 First = Waits ? -1 : 0, Num = int32(EGift::Count) - First;
	const float Each = (Size.X + 10.f) / Num;
	for (int32 i = First; i < int32(EGift::Count); ++i)
	{
		const FString Name = i < 0 ? FString(Waits > 1 ? FString::Printf(TEXT("%d gifts!"), Waits) : FString(TEXT("A gift!"))) : FString(Kinds[i].Title);
		Button(P, FName(*FString::Printf(TEXT("GiftTab%d"), i + 1)), i == GiftTab ? EPlate::Mustard : i < 0 ? EPlate::Red : EPlate::Navy, { At.X + (i - First) * Each, At.Y }, { Each - 10.f, 66 }, Name, R.bPhone ? 24 : Num > 4 ? 22 : 25,
			[this, i] { Sound(TEXT("ui_click"), 3); ShowGifts(i); }, nullptr, true);
	}
	const FVector2f Below(At.X, At.Y + 84.f), Rest(Size.X, Size.Y - 84.f);
	if (GiftTab < 0) GiftChoice(P, Below, Rest); else GiftShelf(P, Below, Rest);
}

/** The left half: the open page with its ten stamps, and where they all came from. */
void SMenuScreens::PassportCard(const FPainter& P, FVector2f At, FVector2f Size)
{
	const FPassportCount Has = ::Passport::Count();
	const bool bPhone = Fingers::Used(), bGolden = Has.Pages() >= Has.MostGifts;
	const FPainter Q = P.Group(At, Size);
	Q.Plate(EPlate::Rivets, { 0, 0 }, Size);
	const float Rim = 30.f, Room = Size.X - Rim * 2.f;
	float Y = bPhone ? 20.f : 30.f;
	MenuKit::Fitted(Q, FString::Printf(TEXT("%s %d"), bGolden ? TEXT("Golden page") : TEXT("Page"), Has.Pages() + 1), { Size.X * .5f, Y }, Room, EFont::Sign, 42, Mustard, EAlign::Center);
	Y += bPhone ? 58.f : 68.f;
	// Ten places for stamps, stuck on a little askew by somebody in a hurry.
	const int32 Across = 5, Down = FMath::DivideAndRoundUp(Has.PerPage, Across);
	const float Step = Room / Across, Rad = Step * .42f, StepY = Step * (bPhone ? .96f : 1.06f);
	static const FLinearColor Inks[] = { Mustard, Water, Orange, Green, Purple };
	for (int32 i = 0; i < Has.PerPage; ++i)
	{
		const FVector2f Mid(Rim + (i % Across + .5f) * Step, Y + (i / Across + .5f) * StepY);
		if (i < Has.OnPage())
		{
			const int32 Which = (i * 3 + Has.Pages()) % 5;
			Q.Circle(Mid, Rad, bGolden ? Mustard : Inks[Which], 5.f, Cream);
			Q.Circle(Mid, Rad * .74f, FLinearColor(0, 0, 0, 0), 2.5f, Cream);
			Q.Star(Mid, Rad * .52f, Cream, float((i * 37 + Has.Pages() * 11) % 50 - 25));
		}
		else
		{
			Q.Circle(Mid, Rad, Empty, 3.f, Hex(0xFBF0D0, .35f));
			Q.Text(FString::FromInt(i + 1), Mid - FVector2f(0, 21), EFont::Sign, 30, Hex(0xFBF0D0, .4f), EAlign::Center);
		}
	}
	Y += Down * StepY + 12.f;
	const int32 To = Has.PerPage - Has.OnPage();
	const FString Next = bGolden ? FString(TEXT("You have every gift there is. Golden pages are only for showing off.")) : Much(To, TEXT("stamp"), TEXT("stamps")) + TEXT(" to your next gift");
	Y += Q.Wrapped(Next, { Rim, Y }, Room, EFont::ExtraBold, 27, Cream, 1.15f, EAlign::Center) + (bPhone ? 12.f : 24.f);

	struct FLine { FString Says, Right; };
	const int32 Feet = Barefoot::Count();
	const FLine Lines[] = {
		{ TEXT("Every 10 minutes of play"), FString::FromInt(Has.Play) },
		{ TEXT("Achievements, 1 to 4 each"), FString::FromInt(Has.Trophies) },
		{ FString::Printf(TEXT("First of today's games, %d a day"), FMath::RoundToInt(::Passport::Number("TodayStamps"))), FString::FromInt(Has.Days) },
		{ TEXT("Footprints, for winning barefoot"), FString::FromInt(Feet) },
	};
	// With room to spare, what is on right now stands below.
	const float Left = Size.Y - Y - 70.f - UE_ARRAY_COUNT(Lines) * 50.f;
	const float Shelf = Left > 190.f ? FMath::Min(Left, 250.f) : 0.f;
	const float LineHigh = FMath::Clamp((Size.Y - Y - 70.f - Shelf) / UE_ARRAY_COUNT(Lines), 38.f, 74.f);
	Q.Fill({ Rim, Y - 4.f }, { Room, 3 }, Hex(0xFBF0D0, .25f));
	Y += 8.f;
	for (const FLine& L : Lines)
	{
		const float Num = Q.Text(L.Right, { Size.X - Rim, Y + LineHigh * .5f - 20 }, EFont::Sign, 30, Mustard, EAlign::Right);
		MenuKit::Fitted(Q, L.Says, { Rim, Y + LineHigh * .5f - 17 }, Room - Num - 16.f, EFont::Bold, 26, Cream);
		Y += LineHigh;
	}
	if (Shelf > 0.f)
	{
		const float Top = Size.Y - 64.f - Shelf + 20.f, Box = Room / int32(EGift::Count), High = FMath::Min(Shelf - 76.f, Box - 12.f);
		Q.Fill({ Rim, Top - 14.f }, { Room, 3 }, Hex(0xFBF0D0, .25f));
		MenuKit::Fitted(Q, TEXT("With you right now"), { Size.X * .5f, Top }, Room, EFont::ExtraBold, 27, Cream, EAlign::Center);
		for (int32 i = 0; i < int32(EGift::Count); ++i)
		{
			const FVector2f Spot(Rim + i * Box + 6.f, Top + 44.f);
			Q.Fill(Spot, { Box - 12.f, High }, Empty, 12);
			if (const FPassportGift* G = PassportGifts::Worn(EGift(i))) Q.Standing(G->Icon, Spot + FVector2f(7, 7), { Box - 26.f, High - 14.f });
			else Q.Text(TEXT("?"), Spot + FVector2f((Box - 12.f) * .5f, High * .5f - 31.f), EFont::Sign, 42, Hex(0xFBF0D0, .3f), EAlign::Center);
		}
	}
	MenuKit::Fitted(Q, TEXT("All four modes fill the same passport."), { Size.X * .5f, Size.Y - 50.f }, Room, EFont::Bold, 25, Foam, EAlign::Center);
	P.Layer = FMath::Max(P.Layer, Q.Layer);
}

/** A page is full: three things, and one of them comes along. */
void SMenuScreens::GiftChoice(const FPainter& P, FVector2f At, FVector2f Size)
{
	const TArray<FName> Three = PassportGifts::Offers();
	P.Text(TEXT("Your page is full. Pick one!"), { At.X + Size.X * .5f, At.Y }, EFont::Sign, 42, Mustard, EAlign::Center, 5);
	const float Gap = 18.f, Width = (Size.X - Gap * (Three.Num() - 1)) / FMath::Max(Three.Num(), 1), Top = At.Y + 76.f, High = FMath::Min(Size.Y - 76.f - 52.f, 620.f);
	for (int32 i = 0; i < Three.Num(); ++i)
	{
		const FPassportGift* G = PassportGifts::Find(Three[i]);
		if (!G) continue;
		const FVector2f Here(At.X + i * (Width + Gap), Top), Card(Width, High);
		const bool bOn = On(G->Name);
		const FPainter Q = P.Group(Here, Card, bOn ? 1.02f : 1.f);
		if (bOn) Q.FocusRing({ 0, 0 }, Card);
		Q.Plate(bOn ? EPlate::Teal : EPlate::Navy, { 0, 0 }, Card);
		const float In = Width - 44.f;
		MenuKit::Fitted(Q, Kinds[int32(G->Kind)].Title, { Width * .5f, 20 }, In, EFont::ExtraBold, 26, Foam, EAlign::Center);
		const float Words = 46.f + LineCount(G->What, In, Font(EFont::Bold, 26)) * 31.f, Pic = High - 66.f - Words - 32.f;
		const float Hop = bOn && !FGameSettings::Live.bCalm ? FMath::Abs(FMath::Sin(float(Now) * 4.f)) * 10.f : 0.f;
		Q.Standing(G->Icon, { 22, 60 - Hop }, { In, Pic });
		MenuKit::Fitted(Q, G->Title, { Width * .5f, 66.f + Pic }, In, EFont::Sign, 34, Mustard, EAlign::Center);
		Q.Wrapped(G->What, { 22.f, 66.f + Pic + 46.f }, In, EFont::Bold, 26, Cream, 1.18f, EAlign::Center);
		P.Layer = FMath::Max(P.Layer, Q.Layer);
		Add(G->Name, Here, Card, [this, Name = G->Name, Kind = int32(G->Kind)]
		{
			if (!PassportGifts::Take(Name)) return;
			GiftNew = Name; GiftAt = Now;
			if (Kind == int32(EGift::Horn)) PassportGifts::Honk(World()); else Sound(TEXT("ui_buy"), 3);
			if (!PassportGifts::Waiting()) ShowGifts(Kind); else ShowGifts(-1);
			Spots.Focus(PassportGifts::Waiting() ? PassportGifts::Offers()[0] : Name);
		}, true);
	}
	MenuKit::Fitted(P, TEXT("The other two stay around and come back another time."), { At.X + Size.X * .5f, At.Y + Size.Y - 40.f }, Size.X, EFont::Bold, 26, Cream, EAlign::Center);
}

/** Everything of one kind: what somebody has to put on, and the rest as shadows. */
void SMenuScreens::GiftShelf(FPainter& P, FVector2f At, FVector2f Size)
{
	const FRoom R(W, H);
	const TArray<const FPassportGift*> All = Of(GiftTab);
	const FIntPoint Cells = R.Grid();
	const int32 Fits = Cells.X * Cells.Y, Parts = R.Parts(GiftTab);
	GiftPart = FMath::Clamp(GiftPart, 0, Parts - 1);
	const float Gap = 14.f, Strip = R.Strip(), Width = (Size.X + Gap) / Cells.X - Gap, High = FMath::Min((Size.Y - Strip + Gap) / Cells.Y - Gap - 6.f, 270.f);
	const FPassportGift* Worn = PassportGifts::Worn(EGift(GiftTab));
	FString Says;
	for (int32 i = 0; i < Fits; ++i)
	{
		const int32 Which = GiftPart * Fits + i - 1;
		if (Which >= All.Num()) break;
		const FPassportGift* G = Which < 0 ? nullptr : All[Which];
		const FName Id = G ? G->Name : FName("GiftNone");
		const bool bHas = !G || PassportGifts::Owns(Id), bWorn = G == Worn, bOn = On(Id);
		const FVector2f Here(At.X + (i % Cells.X) * (Width + Gap), At.Y + (i / Cells.X) * (High + Gap)), Card(Width, High);
		const FPainter Q = P.Group(Here, Card, bOn ? 1.03f : 1.f);
		if (bOn) Q.FocusRing({ 0, 0 }, Card);
		Q.Plate(bWorn ? EPlate::Teal : EPlate::Navy, { 0, 0 }, Card);
		const float Foot = 44.f;
		if (G) Q.Standing(G->Icon, { 20, 18 }, { Width - 40.f, High - Foot - 26.f }, bHas ? FLinearColor::White : Shadow);
		else
		{
			const FVector2f Mid(Width * .5f, (High - Foot + 10.f) * .5f);
			const float Rad = FMath::Min(Width, High) * .24f;
			Q.Circle(Mid, Rad, FLinearColor(0, 0, 0, 0), 9.f, Hex(0xFBF0D0, .6f));
			const FVector2f Slash[] = { Mid + FVector2f(-Rad * .68f, Rad * .68f), Mid + FVector2f(Rad * .68f, -Rad * .68f) };
			Q.Line(Slash, Hex(0xFBF0D0, .6f), 9.f);
		}
		MenuKit::Fitted(Q, G ? G->Title : FString(Kinds[GiftTab].None), { Width * .5f, High - Foot }, Width - 24.f, EFont::ExtraBold, 25, bHas ? Cream : Hex(0xFBF0D0, .6f), EAlign::Center);
		if (bWorn) Q.Piece(TEXT("check"), { Width - 48.f, 10 }, { 36, 36 });
		P.Layer = FMath::Max(P.Layer, Q.Layer);
		if (bOn) Says = !G ? FString(Kinds[GiftTab].NoneWhat) : bHas ? G->What : G->What + TEXT(" A full page may bring it.");
		Add(Id, Here, Card, [this, G, bHas]
		{
			// Horns can be listened to before somebody has them.
			if (GiftTab == int32(EGift::Horn)) PassportGifts::Honk(World(), bHas ? nullptr : G);
			if (!bHas) { if (GiftTab != int32(EGift::Horn)) Sound(TEXT("ui_denied"), 2); return; }
			PassportGifts::Wear(EGift(GiftTab), G ? G->Name : NAME_None);
			if (GiftTab == int32(EGift::Horn)) PassportGifts::Honk(World()); else Sound(TEXT("ui_click"), 3);
		}, true);
	}
	const float Y = At.Y + Size.Y - Strip;
	P.Fill({ At.X, Y }, { Size.X, Strip }, Hex(0x0B1C2C, .82f), 14);
	float Right = At.X + Size.X - 16.f;
	if (Parts > 1)
	{
		Button(P, "GiftNext", EPlate::Cream, { Right - 190.f, Y + (Strip - 70.f) * .5f }, { 190, 70 }, FString::Printf(TEXT("More %d/%d"), GiftPart + 1, Parts), 25, [this, Parts] { Sound(TEXT("ui_click"), 3); ShowGifts(GiftTab, (GiftPart + 1) % Parts); Spots.Focus("GiftNext"); }, nullptr, true);
		Right -= 206.f;
	}
	const FString Count = FString::Printf(TEXT("%d/%d"), PassportGifts::HowMany(EGift(GiftTab)), All.Num());
	const float Num = P.Text(Count, { At.X + 20, Y + Strip * .5f - 24 }, EFont::Sign, 36, Mustard) + 40.f;
	if (Says.IsEmpty()) Says = TEXT("Every full page brings one more, and you choose which.");
	const float Room = Right - At.X - Num;
	const int32 Rows = FMath::Min(LineCount(Says, Room, Font(EFont::Bold, 26)), 3);
	P.Wrapped(Says, { At.X + Num, Y + (Strip - Rows * 30.f) * .5f - 3.f }, Room, EFont::Bold, 26, Cream, 1.15f);
}

void SMenuScreens::TitleGuest(FPainter& P, FVector2f Pic, float Z)
{
	const FPassportGift* G = PassportGifts::Worn(EGift::Title);
	if (!G) return;
	// Beside the car, a little in front of it. Looks around now and then, and jumps when somebody honks.
	const float T = Now - HonkAt, Hop = T < .7f && !FGameSettings::Live.bCalm ? FMath::Abs(FMath::Sin(T * 2.f * PI / .7f)) * 46.f * (1.f - T / .7f) : 0.f;
	const float Breath = FGameSettings::Live.bCalm ? 0.f : FMath::Sin(float(Now) * 2.1f) * .012f;
	const FVector2f Feet = Pic + FVector2f(1010, 1004) * Z;
	const float High = G->Tall * Z * (1.f + Breath), Wide = High * 1.6f;
	// A flat shadow, softer towards its rim.
	for (int32 Ring = 0; Ring < 5; ++Ring)
	{
		TArray<FVector2f> Oval;
		const float Far = High * (.2f + Ring * .045f);
		for (int32 i = 0; i < 24; ++i) Oval.Add(Feet + FVector2f(FMath::Cos(i * PI / 12.f) * Far, FMath::Sin(i * PI / 12.f) * Far * .2f));
		P.Shape(Oval, FLinearColor(0, 0, 0, .13f));
	}
	P.Standing(G->Icon, Feet - FVector2f(Wide * .5f, High + Hop * Z), { Wide, High });
}
