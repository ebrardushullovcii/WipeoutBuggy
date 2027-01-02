#include "LicensePage.h"
#include "Async/Async.h"
#include "Fingers.h"
#include "GameData.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

using namespace Sign;

namespace
{
	constexpr float RowHigh = 94.f, TextPx = 24.f, LineHigh = 31.f, Side = 30.f, HandleWide = 84.f;

	FString PathOf(const TCHAR* Name) { return FPaths::ProjectContentDir() / TEXT("Data/Licenses") / Name; }

	/** Written by phone_licenses.py, so it is UTF-8 and nothing else. */
	FString Words(const uint8* B, int32 Many)
	{
		FString Out;
		Out.Reserve(Many);
		for (int32 i = 0; i < Many;)
		{
			const uint8 C = B[i];
			const int32 More = C < 0x80 ? 0 : C < 0xE0 ? 1 : C < 0xF0 ? 2 : 3;
			uint32 Code = More == 0 ? C : C & (0x3F >> More);
			for (int32 k = 1; k <= More && i + k < Many; ++k) Code = (Code << 6) | (B[i + k] & 0x3F);
			i += More + 1;
			if (Code < 0x10000) { Out.AppendChar(TCHAR(Code)); continue; }
			Out.AppendChar(TEXT('?')); // four of them in all, and no font here has them
		}
		return Out;
	}

	/** Cuts at spaces. Widths are the letters' own, measured beforehand, because only the game's thread may ask the fonts. */
	void Cut(const FString& Line, float Room, const TArray<float>& Wide, TArray<FString>& Out)
	{
		int32 From = 0, Space = INDEX_NONE;
		float X = 0.f, AfterSpace = 0.f;
		for (int32 i = 0; i < Line.Len(); ++i)
		{
			const TCHAR C = Line[i];
			const float Mine = Wide[C < 127 ? int32(C) : int32(TEXT('W'))];
			X += Mine; AfterSpace += Mine;
			if (C == TEXT(' ')) { Space = i; AfterSpace = 0.f; }
			if (X <= Room || i == From) continue;
			if (Space > From) { Out.Add(Line.Mid(From, Space - From)); From = Space + 1; X = AfterSpace; }
			else { Out.Add(Line.Mid(From, i - From)); From = i; X = Mine; }
			Space = INDEX_NONE;
		}
		Out.Add(Line.Mid(From));
	}
}

void FLicensePage::Open()
{
	if (Rows.IsEmpty())
	{
		TArray<uint8> Raw;
		if (FFileHelper::LoadFileToArray(Raw, *PathOf(TEXT("list.tsv"))))
		{
			TArray<FString> All;
			Words(Raw.GetData(), Raw.Num()).ParseIntoArray(All, TEXT("\n"));
			for (const FString& Line : All)
			{
				TArray<FString> Cells;
				Line.ParseIntoArray(Cells, TEXT("\t"), false);
				if (Cells.Num() == 5) Rows.Add({ FCString::Atoi(*Cells[0]), Cells[1], Cells[2], FCString::Atoi(*Cells[3]), FCString::Atoi(*Cells[4]) });
			}
		}
		if (Rows.IsEmpty()) UE_LOG(LogTemp, Warning, TEXT("The license texts aren't in this version. Game/Tools/phone_licenses.py brings them."));
	}
	Go(EWhere::First);
}

void FLicensePage::Close()
{
	Where = EWhere::Closed;
	Rows.Empty(); Listed.Empty(); Lines.Reset();
	Reading = TFuture<FLines>();
	bDown = false; Glide = 0.f;
}

void FLicensePage::Go(EWhere To)
{
	Where = To;
	Scroll = Glide = 0.f;
	bDown = false;
	Lines.Reset();
	Reading = TFuture<FLines>();
	if (To == EWhere::First || To == EWhere::Unreal)
	{
		Listed.Reset();
		for (int32 i = 0; i < Rows.Num(); ++i) if (Rows[i].Part == (To == EWhere::Unreal ? 1 : 0)) Listed.Add(i);
		Title = To == EWhere::Unreal ? TEXT("Parts of Unreal Engine") : TEXT("Licenses");
	}
	Spots.ForgetButtons();
	Spots.Focus(NAME_None);
}

void FLicensePage::Back()
{
	Say1(TEXT("ui_back"), 2);
	if (Where == EWhere::Text) { const float To = ScrollOfList; Go(From); Scroll = To; }
	else if (Where == EWhere::Unreal) Go(EWhere::First);
	else Close();
}

void FLicensePage::Read(int32 Row)
{
	if (!Rows.IsValidIndex(Row)) return;
	const FRow One = Rows[Row];
	From = Where; ScrollOfList = Scroll;
	Go(EWhere::Text);
	Title = One.Name;
	Say1(TEXT("ui_click"), 3);
	TArray<float> Letters;
	Letters.Init(0.f, 127);
	for (int32 C = 32; C < 127; ++C) Letters[C] = Measure(FString::Chr(TCHAR(C)), Font(EFont::Bold, TextPx)).X;
	Asked = FPlatformTime::Seconds();
	Reading = Async(EAsyncExecution::ThreadPool, [Path = PathOf(TEXT("texts.txt")), One, Wide = MoveTemp(Letters), Room = W - Side * 2.f - HandleWide]() -> FLines
	{
		FLines Out = MakeShared<TArray<FString>>();
		TArray<uint8> Raw;
		if (!FFileHelper::LoadFileToArray(Raw, *Path) || One.Begins < 0 || One.Bytes < 0 || One.Begins + One.Bytes > Raw.Num()) { Out->Add(TEXT("This text isn't in this version of the game.")); return Out; }
		TArray<FString> Whole;
		Words(Raw.GetData() + One.Begins, One.Bytes).ParseIntoArray(Whole, TEXT("\n"), false);
		for (const FString& Line : Whole) Cut(Line, Room, Wide, *Out);
		return Out;
	});
}

void FLicensePage::Paint(FPainter& P, float InW, float InH, float Dt)
{
	W = InW; H = InH;
	if (Reading.IsValid() && Reading.IsReady())
	{
		Lines = Reading.Get();
		Reading = TFuture<FLines>();
		LastRead = FPlatformTime::Seconds() - Asked;
		UE_LOG(LogTemp, Display, TEXT("Licenses: %s has %d lines, there after %.0f ms"), *Title, Lines.IsValid() ? Lines->Num() : 0, LastRead * 1000.);
	}
	const bool bText = Where == EWhere::Text;
	const int32 Parts = Rows.FilterByPredicate([](const FRow& R) { return R.Part == 1; }).Num(), Extra = Where == EWhere::First && Parts ? 1 : 0;
	Tall = bText ? (Lines.IsValid() ? Lines->Num() : 0) * LineHigh + 60.f : (Listed.Num() + Extra) * RowHigh + 20.f;
	if (!bDown && Glide != 0.f)
	{
		Scroll += Glide * Dt;
		Glide *= FMath::Exp(-2.8f * Dt);
		if (FMath::Abs(Glide) < 12.f || Scroll <= 0.f || Scroll >= Most()) Glide = 0.f;
	}
	Scroll = FMath::Clamp(Scroll, 0.f, Most());

	P.Fill({ -SheetRim.Left, -SheetRim.Top }, { W + SheetRim.Left + SheetRim.Right, H + SheetRim.Top + SheetRim.Bottom }, Hex(0x0E1B28));
	const float Right = W - Side - HandleWide;
	if (bText)
	{
		const int32 First = FMath::Max(FMath::FloorToInt((Scroll - 20.f) / LineHigh), 0);
		if (Lines.IsValid()) for (int32 i = First; i < Lines->Num(); ++i)
		{
			const float Y = Begin + 20.f + i * LineHigh - Scroll;
			if (Y > H + SheetRim.Bottom) break;
			if (!(*Lines)[i].IsEmpty()) P.Text((*Lines)[i], { Side, Y }, EFont::Bold, TextPx, Cream);
		}
		else P.Text(TEXT("One moment"), { W * .5f, H * .5f }, EFont::Bold, 34, Cream, EAlign::Center);
	}
	else if (Rows.IsEmpty()) P.Wrapped(TEXT("The license texts aren't in this version of the game."), { Side, Begin + 40.f }, W - 2.f * Side, EFont::Bold, 34, Cream);
	else for (int32 i = FMath::Max(FMath::FloorToInt(Scroll / RowHigh), 0); i < Listed.Num() + Extra; ++i)
	{
		const FVector2f A(Side, Begin + 10.f + i * RowHigh - Scroll), Box(Right - Side, RowHigh - 10.f);
		if (A.Y > H + SheetRim.Bottom) break;
		const bool bUnreal = i >= Listed.Num();
		const FString Name = bUnreal ? FString(TEXT("Parts of Unreal Engine")) : Rows[Listed[i]].Name, About = bUnreal ? Number(Parts - 1) + TEXT(" licenses") : Rows[Listed[i]].About;
		const FName Id(*FString::Printf(TEXT("License_%d"), i));
		P.Fill(A, Box, Navy, 14);
		if (Spots.Is(Id)) P.FocusRing(A, Box, 14);
		const float K = FMath::Min(1.f, (Box.X - 100.f) / FMath::Max(Measure(Name, Font(EFont::ExtraBold, 34)).X, 1.f));
		P.Text(Name, A + FVector2f(26.f, About.IsEmpty() ? 20.f : 6.f), EFont::ExtraBold, 34.f * K, Cream);
		if (!About.IsEmpty()) P.Text(About, A + FVector2f(26.f, 48.f), EFont::Bold, 24, Hex(0xC9D2D6));
		const FVector2f Tip(A.X + Box.X - 34.f, A.Y + Box.Y * .5f);
		P.Line(TArray<FVector2f>{ Tip + FVector2f(-12.f, -16.f), Tip, Tip + FVector2f(-12.f, 16.f) }, Mustard, 7);
		Spots.Add({ Id, A, Box, [this, bUnreal, Row = bUnreal ? 0 : Listed[i]] { if (!bUnreal) { Read(Row); return; } Say1(TEXT("ui_click"), 3); Go(EWhere::Unreal); }, true });
	}
	if (const float End = Most(); End > H)
	{
		// The handle: a thousand names are a long way for a thumb.
		const float Room = H - Begin - 20.f, High = FMath::Max(Room * (H - Begin) / Tall, 110.f), X = W - 54.f;
		P.Fill({ X + 12.f, Begin + 10.f }, { 12.f, Room }, NavyLight, 6);
		P.Outlined({ X, Begin + 10.f + (Room - High) * Scroll / End }, { 36.f, High }, bHandle ? Cream : Mustard, 14, 4);
	}
	// The strip lies over what scrolls, also for the finger.
	const FVector2f StripAt(-SheetRim.Left, -SheetRim.Top), Strip(W + SheetRim.Left + SheetRim.Right, Begin - 4.f + SheetRim.Top);
	P.Fill(StripAt, Strip, Ink);
	Spots.Add({ "LicenseStrip", StripAt, Strip, [] {}, true });
	const FVector2f A(14.f, 10.f), Box(220.f, 92.f);
	if (Spots.Is("LicenseBack")) P.FocusRing(A, Box);
	P.Plate(EPlate::Cream, A, Box);
	P.Text(TEXT("Back"), A + FVector2f(Box.X * .5f, 22.f), EFont::Sign, 34, Ink, EAlign::Center);
	Spots.Add({ "LicenseBack", A, Box, [this] { Back(); }, true });
	const float Px = FMath::Min(46.f, 46.f * (W - 300.f) / FMath::Max(Measure(Title, Font(EFont::Sign, 46)).X, 1.f));
	P.Text(Title, { 264.f, 56.f - Px * .70f }, EFont::Sign, Px, Mustard);
}

void FLicensePage::Finger(ETouchType::Type Type, FVector2f At, float Unit)
{
	const double T = FPlatformTime::Seconds();
	const auto Pull = [this](float Y) { const float Room = H - Begin - 20.f, High = FMath::Max(Room * (H - Begin) / FMath::Max(Tall, 1.f), 110.f); Scroll = FMath::Clamp((Y - Begin - 10.f - High * .5f) / FMath::Max(Room - High, 1.f), 0.f, 1.f) * Most(); };
	if (Type == ETouchType::Began)
	{
		bMoved = FMath::Abs(Glide) > 60.f && At.Y > Begin; // on the page it only stops what still glides. Back always works
		Glide = 0.f; bDown = true;
		Came = Was = At; WasAt = T;
		bHandle = At.X > W - HandleWide && At.Y > Begin && Most() > H;
		if (bHandle) { Fingers::Tick(); Pull(At.Y); return; }
		if (!bMoved) Spots.Hover(At);
		return;
	}
	if (!bDown) return;
	const bool bUp = Type == ETouchType::Ended;
	if (bHandle) { Pull(At.Y); if (bUp) bDown = bHandle = false; return; }
	if (!bMoved && FVector2f::Distance(At, Came) > 26.f * Unit) { bMoved = true; Spots.Focus(NAME_None); }
	if (bMoved)
	{
		const float By = At.Y - Was.Y;
		Scroll = FMath::Clamp(Scroll - By, 0.f, Most());
		// As fast as the finger was over the last moments. One that rests before it is lifted doesn't throw.
		if (const float Past = float(T - WasAt); By != 0.f && Past > .001f) { Glide = FMath::Lerp(Glide, -By / Past, FMath::Clamp(Past * 20.f, .2f, 1.f)); WasAt = T; }
		else if (Past > .08f) Glide = 0.f;
	}
	Was = At;
	if (!bUp) return;
	bDown = false;
	Glide = FMath::Clamp(Glide, -9000.f, 9000.f);
	if (bMoved) return;
	Glide = 0.f;
	if (Spots.Hover(At)) { Fingers::Tick(); Spots.Act(); }
}

void FLicensePage::Step(FVector2f D)
{
	Glide = 0.f;
	if (Where == EWhere::Text) { Scroll = FMath::Clamp(Scroll + D.Y * LineHigh * 4.f + D.X * (H - Begin) * .9f, 0.f, Most()); return; }
	int32 Here = Spots.Current.ToString().StartsWith(TEXT("License_")) ? FCString::Atoi(*Spots.Current.ToString().RightChop(8)) : D.Y > 0.f ? -1 : 0;
	const int32 Last = Listed.Num() - (Where == EWhere::Unreal ? 1 : 0);
	Here += D.X != 0.f ? (D.X > 0.f ? 10 : -10) : D.Y > 0.f ? 1 : -1;
	if (Here < 0) { Spots.Focus("LicenseBack"); Scroll = 0.f; Say1(TEXT("ui_hop"), 6); return; }
	Here = FMath::Min(Here, Last);
	Spots.Focus(FName(*FString::Printf(TEXT("License_%d"), Here)));
	Scroll = FMath::Clamp(Scroll, (Here + 1) * RowHigh + 20.f - (H - Begin), Here * RowHigh);
	Say1(TEXT("ui_hop"), 6);
}
