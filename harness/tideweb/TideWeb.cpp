// Tower defense in a browser: the game's own TideBoard, TidePaint and rules, as WebAssembly. Only the painter below is different:
// it writes down what to draw, and page.js draws it on a canvas. Nothing of the game knows about it.
#include "CoreMinimal.h"
#include "Dom/JsonObject.h"
#include "MenuScreens.h"
#include "MenuKit.h"
#include "TideBoard.h"
#include "TideMakerShow.h"
#include "TunePanel.h"
#include "GameModes.h"
#include "TideScene.h"
#include <emscripten.h>
#include <string>
#include <unordered_map>
#include <vector>
#define OUT extern "C" EMSCRIPTEN_KEEPALIVE

EM_JS(double, js_measure, (int Text, int Face, double Px, double Gap), { return Module.measure(Text, Face, Px, Gap); });
EM_JS(int, js_picture, (const char* Name, float* To), { const S = Module.picture(UTF8ToString(Name)); if (!S) return 0; HEAPF32[To >> 2] = S[0]; HEAPF32[(To >> 2) + 1] = S[1]; return 1; });
EM_JS(void, js_word, (int Id, const char* Text), { Module.word(Id, UTF8ToString(Text)); });
EM_JS(void, js_sound, (const char* Name, double Volume), { Module.sound(UTF8ToString(Name), Volume); });
EM_JS(void, js_band, (int Part, double Volume), { Module.band(Part, Volume); });
EM_JS(int, js_save, (const char* Name, const char* Text), { return Module.keep(UTF8ToString(Name), UTF8ToString(Text)) ? 1 : 0; });
EM_JS(char*, js_load, (const char* Name), { const S = Module.kept(UTF8ToString(Name)) || ''; const N = lengthBytesUTF8(S) + 1; const P = _malloc(N); stringToUTF8(S, P, N); return P; });

namespace
{
	std::vector<float> Ink_;
	std::unordered_map<std::string, int> Words;
	std::string Utf(const FString& S) { return std::string(reinterpret_cast<const char*>(TCHAR_TO_UTF8(*S))); }
	int Word(const FString& S)
	{
		const auto [It, bNew] = Words.try_emplace(Utf(S), int(Words.size()));
		if (bNew) js_word(It->second, It->first.c_str());
		return It->second;
	}
	void Put(std::initializer_list<float> V) { Ink_.insert(Ink_.end(), V); }
	void Put(const FLinearColor& C) { const FColor S = C.ToFColorSRGB(); Put({ float(S.R), float(S.G), float(S.B), FMath::Clamp(C.A, 0.f, 1.f) }); }
	void Place(const FWebGeo& G) { static FWebGeo Last; static size_t At = 0; if (Ink_.size() > At && !FMemory::Memcmp(&G, &Last, sizeof G)) { return; } Last = G; Put({ 0, G.A, G.B, G.C, G.D, G.X, G.Y }); At = Ink_.size() - 1; }
	SMenuScreens* Menu = nullptr;
	bool bPad = false;
}

// The browser keeps its clipboard to itself, so codes only go from one page to another here.
namespace TideClip
{
	static FString Ours;
	void Copy(const FString& Text) { Ours = Text; }
	FString Paste() { return Ours; }
	bool Shift() { return false; }
	bool Ctrl() { return false; }
}

// ---------------------------------------------------------------- the painter
namespace Sign
{
	FLinearColor Hex(uint32 Rgb, float Alpha) { FLinearColor C = FLinearColor::FromSRGBColor(FColor((Rgb >> 16) & 255, (Rgb >> 8) & 255, Rgb & 255)); C.A = Alpha; return C; }
	FSlateFontInfo Font(EFont Face, float Px, float OutlinePx) { FSlateFontInfo F; F.Size = Px; F.TypefaceFontName = FName(*FString::FromInt(int32(Face))); F.LetterSpacing = Face == EFont::Sign && OutlinePx > 9.f ? 35 : 0; F.OutlineSettings.OutlineSize = FMath::RoundToInt(OutlinePx); return F; }
	static FVector2f SizeOf(const FString& Text, int32 Face, float Px, float Gap)
	{
		static std::unordered_map<uint64, float> Known;
		const int Id = Word(Text); const uint64 Key = uint64(Id) << 24 | uint64(Face) << 20 | uint64(FMath::RoundToInt(Px * 4.f)) << 4 | (Gap > 0);
		if (const auto It = Known.find(Key); It != Known.end()) return { It->second, Px * 1.2f };
		const float Wide = float(js_measure(Id, Face, Px, Gap)); Known[Key] = Wide; return { Wide, Px * 1.2f };
	}
	FVector2f Measure(const FString& Text, const FSlateFontInfo& F) { return SizeOf(Text, FCString::Atoi(*F.TypefaceFontName.ToString()), F.Size, F.LetterSpacing); }
	FVector2f PictureStart(const FString&) { return FVector2f::ZeroVector; }
	FVector2f PictureSize(const FString& Name)
	{
		static TMap<FString, FVector2f> Sizes; if (const FVector2f* S = Sizes.Find(Name)) return *S;
		float V[2] = { 64, 64 }; js_picture(Utf(Name).c_str(), V); return Sizes.Add(Name, FVector2f(V[0], V[1]));
	}
	bool HasPicture(const FString& Name) { float V[2]; return js_picture(Utf(Name).c_str(), V) != 0; }
	FString Number(int32 N) { FString S = FString::FromInt(FMath::Abs(N)); for (int32 i = S.Len() - 3; i > 0; i -= 3) S.InsertAt(i, ','); return N < 0 ? TEXT("-") + S : S; }
	float EaseOut(float T) { T = FMath::Clamp(T, 0.f, 1.f); return 1.f - FMath::Pow(1.f - T, 3.f); }
	float Pop(float T) { T = FMath::Clamp(T, 0.f, 1.f); const float C = 1.9f, U = T - 1.f; return 1.f + (C + 1.f) * U * U * U + C * U * U; }

	void Drop(float T, float& Y, float& Angle)
	{
		T = FMath::Clamp(T, 0.f, 1.f);
		if (T < .6f) { const float A = T / .6f; Y = FMath::Lerp(-560.f, 18.f, A * A * (2.f - A)); Angle = FMath::Lerp(-2.f, 1.4f, A); }
		else if (T < .8f) { const float A = (T - .6f) / .2f; Y = FMath::Lerp(18.f, -7.f, A); Angle = FMath::Lerp(1.4f, -.8f, A); }
		else { const float A = (T - .8f) / .2f; Y = FMath::Lerp(-7.f, 0.f, A); Angle = FMath::Lerp(-.8f, 0.f, A); }
	}
	void FPainter::Rope(float X, float Bottom) const { Piece(TEXT("rope"), FVector2f(X, Bottom - 300.f), FVector2f(18, 300)); }

	FPainter FPainter::Group(FVector2f At, FVector2f Size, float Scale, float Degrees, FVector2f Pivot) const
	{
		FPainter P = *this; const float R = FMath::DegreesToRadians(Degrees), S = FMath::Sin(R) * Scale, C = FMath::Cos(R) * Scale; const FVector2f M = Size * Pivot;
		const FWebGeo& G = Geo; const float X = At.X + M.X - (C * M.X - S * M.Y), Y = At.Y + M.Y - (S * M.X + C * M.Y);
		P.Geo = { G.A * C + G.C * S, G.B * C + G.D * S, -G.A * S + G.C * C, -G.B * S + G.D * C, G.A * X + G.C * Y + G.X, G.B * X + G.D * Y + G.Y };
		return P;
	}
	void FPainter::Fill(FVector2f At, FVector2f Size, const FLinearColor& Color, float Round) const { ++Layer; FillSame(At, Size, Color, Round); }
	void FPainter::FillSame(FVector2f At, FVector2f Size, const FLinearColor& Color, float Round) const
	{
		if (Size.X <= 0.f || Size.Y <= 0.f) return;
		FLinearColor C = Color; C.A *= Fade; Place(Geo); Put({ 1, At.X, At.Y, Size.X, Size.Y, FMath::Min(Round, FMath::Min(Size.X, Size.Y) * .5f) }); Put(C);
	}
	void FPainter::Outlined(FVector2f At, FVector2f Size, const FLinearColor& Color, float Round, float L, const FLinearColor& LineColor) const { Fill(At - FVector2f(L, L), Size + FVector2f(L, L) * 2.f, LineColor, Round + L); Fill(At, Size, Color, Round); }
	void FPainter::Plate(EPlate Kind, FVector2f At, FVector2f Size) const
	{
		static const TCHAR* Names[] = { TEXT("plate-navy"), TEXT("plate-navy-rivets"), TEXT("plate-red"), TEXT("plate-teal"), TEXT("plate-mustard"), TEXT("plate-cream"), TEXT("plate-off"), TEXT("plate-focus") };
		Place(Geo); Put({ 6, float(Word(Names[int32(Kind)])), At.X, At.Y, Size.X, Size.Y, Fade }); ++Layer;
	}
	void FPainter::FocusRing(FVector2f At, FVector2f Size, float Round, const FLinearColor& Color) const
	{
		for (const auto& [Wide, C] : { TPair<float, FLinearColor>(16.f, Ink), TPair<float, FLinearColor>(12.f, Color), TPair<float, FLinearColor>(4.f, Ink) }) Fill(At - FVector2f(Wide, Wide), Size + FVector2f(Wide, Wide) * 2.f, C, Round + Wide);
	}
	void FPainter::Image(const FString& Name, FVector2f At, FVector2f Size, const FLinearColor& Tint, float Degrees) const
	{
		if (Name.IsEmpty()) return;
		Place(Geo); Put({ 2, float(Word(Name)), At.X, At.Y, Size.X, Size.Y, FMath::DegreesToRadians(Degrees), Tint.R, Tint.G, Tint.B, FMath::Clamp(Tint.A * Fade, 0.f, 1.f) }); ++Layer;
	}
	void FPainter::Piece(const FString& Name, FVector2f At, FVector2f Size, const FLinearColor& Tint, float Degrees) const
	{
		const FVector2f Whole = PictureSize(Name), Inside = Whole - FVector2f(104, 104);
		if (Inside.X <= 4.f || Inside.Y <= 4.f) { Image(Name, At, Size, Tint, Degrees); return; }
		const FVector2f K = Size / Inside; Image(Name, At - K * 52.f, Whole * K, Tint, Degrees);
	}
	void FPainter::Standing(const FString& Name, FVector2f At, FVector2f Box, const FLinearColor& Tint) const
	{
		const FVector2f S = PictureSize(Name); const float K = FMath::Min(Box.X / S.X, Box.Y / S.Y);
		Image(Name, FVector2f(At.X + (Box.X - S.X * K) * .5f, At.Y + Box.Y - S.Y * K), S * K, Tint);
	}
	float FPainter::Text(const FString& S, FVector2f At, EFont Face, float Px, const FLinearColor& Color, EAlign Align, float Outline, float ShadowDown) const { Layer += 2; return TextSame(S, At, Face, Px, Color, Align, Outline, ShadowDown); }
	float FPainter::TextSame(const FString& S, FVector2f At, EFont Face, float Px, const FLinearColor& Color, EAlign Align, float Outline, float ShadowDown) const
	{
		if (S.IsEmpty() || Px < 1.f) return 0.f;
		const float Gap = Face == EFont::Sign && Outline > 9.f ? 35.f : 0.f, Wide = SizeOf(S, int32(Face), Px, Gap).X;
		if (Align == EAlign::Center) At.X -= Wide * .5f; else if (Align == EAlign::Right) At.X -= Wide;
		FLinearColor C = Color; C.A *= Fade; FLinearColor Dark = Ink; Dark.A = C.A; Place(Geo);
		if (ShadowDown > 0.f) { Put({ 3, float(Word(S)), At.X, At.Y + ShadowDown, float(Face), Px, Outline, Gap }); Put(Dark); }
		Put({ 3, float(Word(S)), At.X, At.Y, float(Face), Px, Outline, Gap }); Put(C);
		return Wide;
	}
	int32 LineCount(const FString& Text, float Width, const FSlateFontInfo& F)
	{
		TArray<FString> List; Text.ParseIntoArray(List, TEXT(" ")); FString Row; int32 Many = 0;
		for (const FString& One : List) { const FString Try = Row.IsEmpty() ? One : Row + TEXT(" ") + One; if (!Row.IsEmpty() && Measure(Try, F).X > Width) { ++Many; Row = One; } else Row = Try; }
		return Many + !Row.IsEmpty();
	}
	float FPainter::Wrapped(const FString& S, FVector2f At, float Width, EFont Face, float Px, const FLinearColor& Color, float LineHeight, EAlign Align) const
	{
		TArray<FString> List; S.ParseIntoArray(List, TEXT(" ")); const FSlateFontInfo F = Font(Face, Px); FString Row; float Y = 0.f;
		const auto Show = [&] { Text(Row, FVector2f(At.X + (Align == EAlign::Center ? Width * .5f : Align == EAlign::Right ? Width : 0.f), At.Y + Y), Face, Px, Color, Align); Y += Px * LineHeight; };
		for (const FString& One : List) { const FString Try = Row.IsEmpty() ? One : Row + TEXT(" ") + One; if (!Row.IsEmpty() && Measure(Try, F).X > Width) { Show(); Row = One; } else Row = Try; }
		if (!Row.IsEmpty()) Show();
		return Y;
	}
	float FPainter::KeyWidth(FKeyName K, bool bOnPad, float Scale) { const FString S = bOnPad ? K.Pad : K.Key; return FMath::Max(Measure(S, Font(EFont::ExtraBold, 26.f)).X + (S.Len() > 1 ? 22.f : 0.f), 42.f) * Scale; }
	float FPainter::Key(FKeyName K, FVector2f At, float Scale) const
	{
		const FString S = bPad ? K.Pad : K.Key; const float Wide = KeyWidth(K, bPad, Scale), High = 42.f * Scale;
		Fill(At + FVector2f(-3, 2), FVector2f(Wide + 6, High + 6), Ink, 12.f); Fill(At - FVector2f(3, 3), FVector2f(Wide + 6, High + 6), Ink, 12.f); Fill(At, FVector2f(Wide, High), Cream, 9.f);
		Text(S, At + FVector2f(Wide * .5f, High * .5f - 16.f * Scale), EFont::ExtraBold, 26.f * Scale, Ink, EAlign::Center);
		return Wide;
	}
	void FPainter::Bar(FVector2f At, FVector2f Size, float Share, const FLinearColor& Color, float Round, bool bShine) const
	{
		Fill(At, Size, Ink, Round); const float Wide = Size.X * FMath::Clamp(Share, 0.f, 1.f); if (Wide < 2.f) return;
		Fill(At, FVector2f(Wide, Size.Y), Color, Round); if (bShine) Fill(At + FVector2f(3, 2), FVector2f(Wide - 6.f, FMath::Min(8.f, Size.Y * .3f)), FLinearColor(1, 1, 1, .25f), 3.f);
	}
	void FPainter::Line(TConstArrayView<FVector2f> Points, const FLinearColor& Color, float Thick) const { ++Layer; LineSame(Points, Color, Thick); }
	void FPainter::LineSame(TConstArrayView<FVector2f> Points, const FLinearColor& Color, float Thick) const
	{
		if (Points.Num() < 2) return;
		FLinearColor C = Color; C.A *= Fade; Place(Geo); Put({ 5, float(Points.Num()), Thick * Thin }); Put(C); for (const FVector2f& P : Points) Put({ P.X, P.Y });
	}
	void FPainter::Shape(TConstArrayView<FVector2f> Corners, const FLinearColor& Color) const
	{
		if (Corners.Num() < 3) return;
		FLinearColor C = Color; C.A *= Fade; ++Layer; Place(Geo); Put({ 4, float(Corners.Num()) }); Put(C); for (const FVector2f& P : Corners) Put({ P.X, P.Y });
	}
	void FPainter::Star(FVector2f Center, float Radius, const FLinearColor& Color, float Degrees) const
	{
		for (int32 Pass = 0; Pass < 2; ++Pass)
		{
			FLinearColor C = Pass ? Color : Ink; C.A *= Pass ? 1.f : Color.A; TArray<FVector2f> V;
			for (int32 k = 0; k < 10; ++k) { const float Angle = FMath::DegreesToRadians(Degrees - 90.f + k * 36.f), Far = Radius * (Pass ? 1.f : 1.24f) * (k % 2 ? .52f : 1.f); V.Add(Center + FVector2f(FMath::Cos(Angle), FMath::Sin(Angle)) * Far); }
			Shape(V, C);
		}
	}
	void FPainter::Fan(FVector2f Center, float Radius, int32 Wedges, float Degrees, const FLinearColor& Color, float Rim) const
	{
		const float Step = 2.f * PI / Wedges; FLinearColor C = Color; C.A *= (1.f + Rim) * .5f;
		for (int32 k = 0; k < Wedges; ++k) { const float From = FMath::DegreesToRadians(Degrees) + k * Step, To = From + Step * .5f; Shape({ Center, Center + FVector2f(FMath::Cos(From), FMath::Sin(From)) * Radius, Center + FVector2f(FMath::Cos(To), FMath::Sin(To)) * Radius }, C); }
	}
	void FPainter::Circle(FVector2f Center, float R, const FLinearColor& Color, float L, const FLinearColor& LineColor) const
	{
		if (L > 0.f) Fill(Center - FVector2f(R + L, R + L), FVector2f(R + L, R + L) * 2.f, LineColor, R + L);
		Fill(Center - FVector2f(R, R), FVector2f(R, R) * 2.f, Color, R);
	}
	void FPainter::Discs(TConstArrayView<FVector3f> Circles, const FLinearColor& Color, float L, const FLinearColor& LineColor, int32) const { for (const FVector3f& D : Circles) Circle({ D.X, D.Y }, D.Z, Color, L, LineColor); }

	void FSpots::End() { All = MoveTemp(Next); if (All.Num() && !Get()) Current = All[0].Id; }
	void FSpots::Step(FVector2f D)
	{
		const FSpot* From = Get(); if (!From) { if (All.Num()) Current = All[0].Id; return; }
		const FVector2f A = From->Middle(); float Best = TNumericLimits<float>::Max(); FName To = Current;
		for (const FSpot& S : All)
		{
			if (S.Id == Current) continue;
			const FVector2f V = S.Middle() - A; const float Along = V.X * D.X + V.Y * D.Y, Aside = FMath::Abs(V.X * D.Y) + FMath::Abs(V.Y * D.X);
			if (Along > 4.f && Along + Aside * 2.6f < Best) { Best = Along + Aside * 2.6f; To = S.Id; }
		}
		Current = To;
	}
	bool FSpots::Hover(FVector2f P)
	{
		for (int32 i = All.Num() - 1; i >= 0; --i) { const FSpot& S = All[i]; if (P.X < S.At.X || P.Y < S.At.Y || P.X > S.At.X + S.Size.X || P.Y > S.At.Y + S.Size.Y) continue; Current = S.Id; return true; }
		return false;
	}
	void FSpots::Act() { if (const FSpot* S = Get()) if (const TFunction<void()> Do = S->Act) Do(); }
}

// ---------------------------------------------------------------- the menus around it
using namespace Sign;
// What MenuKitPhoto.cpp does with Slate: a part of a picture that fills a box, and everything so far made soft.
namespace MenuKit
{
	void Photo(const FPainter& P, const FString& Name, FVector2f At, FVector2f Size, float Zoom, FVector2f Look, const FLinearColor& Tint)
	{
		if (Size.X <= 1.f || Size.Y <= 1.f) return;
		if (!HasPicture(Name)) { P.Fill(At, Size, Hex(0x5D7387)); return; }
		const FVector2f Real = PictureSize(Name); const float K = FMath::Max(Size.X / Real.X, Size.Y / Real.Y) * FMath::Max(Zoom, 1.f);
		const FVector2f Part(FMath::Min(Size.X / (Real.X * K), 1.f), FMath::Min(Size.Y / (Real.Y * K), 1.f));
		Place(P.Geo); Put({ 7, float(Word(Name)), At.X, At.Y, Size.X, Size.Y, (1.f - Part.X) * Look.X, (1.f - Part.Y) * Look.Y, Part.X, Part.Y, Tint.R, Tint.A * P.Fade }); ++P.Layer;
	}
	void Blur(const FPainter& P, FVector2f Screen) { Put({ 8 }); ++P.Layer; }
}

void SMenuScreens::Add(FName Id, FVector2f At, FVector2f Size, TFunction<void()> Act, bool bNoDuck, float Perch) { if (!bUnder) Spots.Add({ Id, At, Size, MoveTemp(Act), bNoDuck, {}, Perch }); }
void SMenuScreens::Button(FPainter& P, FName Id, EPlate Kind, FVector2f At, FVector2f Size, const FString& Text, float Px, TFunction<void()> Act, const FKeyName* Key, bool bNoDuck, bool bKeyFirst)
{
	const bool bOn = On(Id); const FPainter B = P.Group(At + FVector2f(ShakeOf(Id), 0), Size, bOn ? 1.04f : 1.f);
	if (bOn) B.FocusRing({ 0, 0 }, Size);
	B.Plate(Kind, { 0, 0 }, Size);
	const float KW = Key ? FPainter::KeyWidth(*Key, P.bPad) + 16.f : 0.f;
	Px = FMath::Min(Px, Px * (Size.X - 44.f - KW) / FMath::Max(Measure(Text, Font(EFont::Sign, Px)).X, 1.f));
	const float TW = Measure(Text, Font(EFont::Sign, Px)).X, X = (Size.X - TW - KW) * .5f;
	B.Text(Text, { X + (bKeyFirst ? KW : 0.f), Size.Y * .5f - Px * .70f }, EFont::Sign, Px, Kind == EPlate::Mustard || Kind == EPlate::Cream ? Ink : Cream);
	if (Key) B.Key(*Key, { bKeyFirst ? X : X + TW + 16.f, Size.Y * .5f - 21.f });
	Add(Id, At, Size, MoveTemp(Act), bNoDuck);
}
void SMenuScreens::Backdrop(FPainter& P, const TCHAR* Name, bool bBlurred, float Dim) const
{
	const FVector2f S = PictureSize(Name); const float K = FMath::Max(W / S.X, H / S.Y) * (bBlurred ? 1.05f : 1.f);
	P.Fill({ 0, 0 }, { W, H }, Navy); P.Image(FString(Name) + (bBlurred ? TEXT("~soft") : TEXT("")), { (W - S.X * K) * .5f, (H - S.Y * K) * .5f }, S * K);
	if (Dim > 0.f) P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, Dim));
}
void SMenuScreens::Question(FPainter& P)
{
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .62f)); const FAsk& Q = Asked;
	const float TextH = Q.Text.IsEmpty() ? 0.f : 16.f + LineCount(Q.Text, 760, Font(EFont::Bold, 32)) * 39.f; const FVector2f Size(920, 42 + 64 + TextH + 70 + 92 + 46), At((W - Size.X) * .5f, (H - Size.Y) * .5f);
	P.Plate(EPlate::Rivets, At, Size); float Y = At.Y + 42;
	P.Text(Q.Title, { At.X + 460, Y - 6 }, EFont::Sign, FMath::Min(60.f, 60.f * 816.f / FMath::Max(Measure(Q.Title, Font(EFont::Sign, 60)).X, 1.f)), Mustard, EAlign::Center); Y += 64;
	if (TextH > 0.f) { P.Wrapped(Q.Text, { At.X + 80, Y + 16 }, 760, EFont::Bold, 32, Cream, 1.22f, EAlign::Center); Y += TextH; }
	Y += 70; const float Wide = Q.Yes.IsEmpty() ? 816.f : 396.f;
	Button(P, "No", EPlate::Mustard, { At.X + 52, Y }, { Wide, 92 }, Q.No, 32, [this] { Answer(false); });
	if (!Q.Yes.IsEmpty()) Button(P, "Yes", Q.YesKind, { At.X + 472, Y }, { 396, 92 }, Q.Yes, 32, [this] { Answer(true); });
}
void SMenuScreens::Answer(bool bYes)
{
	if (!bAsking) return;
	bAsking = false; Spots.Focus(Before); const TFunction<void()> Do = bYes ? Asked.OnYes : Asked.OnNo;
	Sound(bYes ? TEXT("ui_click") : TEXT("ui_back"), bYes ? 3 : 2); if (Do) Do();
}
void SMenuScreens::Confetti(FVector2f At, int32 Count)
{
	const FLinearColor Colors[] = { Mustard, Cream, Orange, Teal, Red };
	for (int32 i = 0; i < Count; ++i) Paper.Add({ At, FVector2f(FMath::FRandRange(-620.f, 620.f), FMath::FRandRange(-900.f, -250.f)), FMath::FRand() * 360.f, FMath::FRandRange(12.f, 26.f), 0.f, Colors[FMath::RandRange(0, 4)] });
}
void SMenuScreens::Bits(const FPainter& P)
{
	for (const FBit& B : Paper) P.Faded(FMath::Clamp((1.1f - B.Age) * 3.f, 0.f, 1.f)).Group(B.At, { B.Size, B.Size * .6f }, 1.f, B.Turn).Fill({ 0, 0 }, { B.Size, B.Size * .6f }, B.Color, 3);
}
void SMenuScreens::Sound(const TCHAR* Name, int32 Versions, int32 Which) { js_sound(Utf(Versions > 1 ? FString::Printf(TEXT("%s_%02d"), Name, Which ? Which : FMath::RandRange(1, Versions)) : FString(Name)).c_str(), .5); }
FTideBoard::~FTideBoard() { if (Live == this) Live = nullptr; }
void Ribbon(const Sign::FPainter& P, const TArray<FVector2f>& Path, float Thick, const FLinearColor& Color)
{
	++P.Layer; P.LineSame(Path, Color, Thick);
	for (const FVector2f& End : { Path[0], Path.Last() }) P.FillSame(End - FVector2f(Thick, Thick) * .5f, { Thick, Thick }, Color, Thick * .5f);
}
void FTideBoard::Band() { for (int I = 0; I < Parts; ++I) js_band(I, Mixed[I] * Tunes * FTideSound::Song()); }
// The page knows no loops besides the music and the sea.
void FTideSound::Hum(const TCHAR*, float, float) {}
float FTideSound::Talk() { return 1; }
void FTideBoard::Play(SMenuScreens& M, const TCHAR* Name, int32 Versions, float Volume)
{
	static std::unordered_map<std::u16string, double> Last; double& Then = Last.try_emplace(Name, -1.).first->second; if (M.Now - Then < .09) return; Then = M.Now;
	js_sound(Utf(Versions > 1 ? FString::Printf(TEXT("%s_%02d"), Name, FMath::RandRange(1, Versions)) : FString(Name)).c_str(), Volume);
}
void SMenuScreens::Step(FVector2f D)
{
	if (Defense && !Defense->bSetup && !Defense->Game.Finished() && !bAsking) { Defense->Step(D); return; }
	const FName Was = Spots.Current; Spots.Step(D); if (Was != Spots.Current) Hop();
}
bool SMenuScreens::Press(const FKey& K)
{
	if (Defense && !bAsking && Defense->Makes(*this, K, false)) return true;
	if (K == EKeys::Left) { Step({ -1, 0 }); return true; } if (K == EKeys::Right) { Step({ 1, 0 }); return true; } if (K == EKeys::Up) { Step({ 0, -1 }); return true; } if (K == EKeys::Down) { Step({ 0, 1 }); return true; }
	if (bAsking) { if (K == EKeys::Escape) Answer(false); else if (K == EKeys::Enter || K == EKeys::SpaceBar) Spots.Act(); return true; }
	if (Defense->Press(*this, K)) return true;
	if (K == EKeys::Enter || K == EKeys::SpaceBar) Spots.Act();
	return true;
}

// ---------------------------------------------------------------- saves, modes and F1
TSharedRef<FJsonObject> FSafeFile::Load(EFound& Found)
{
	char* Raw = js_load(Utf(Name).c_str()); const FString Text = UTF8_TO_TCHAR(Raw); free(Raw); Found = EFound::Nothing;
	TSharedPtr<FJsonObject> Root; if (!Text.IsEmpty() && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) && Root) { Found = EFound::Good; return Root.ToSharedRef(); }
	return MakeShared<FJsonObject>();
}
bool FSafeFile::Save(const TSharedRef<FJsonObject>& Root) { FString Text; FJsonSerializer::Serialize(Root, TJsonWriterFactory<>::Create(&Text)); return js_save(Utf(Name).c_str(), Utf(Text).c_str()) != 0; }
FGameModes::FStarter::FStarter(FName, FStart) {}
TArray<const FModeInfo*> FGameModes::Shown() { return {}; }
bool FGameModes::Start(UWorld*, FName) { return false; }

// Nobody else can come in here, see TideWithFriend.cpp in the game.
int FTideBoard::Seat() const { return 0; }
bool FTideBoard::MayUndo() const { return Undone.Num() > 0; }
int FTideBoard::DoTogether(const Tide::Order&) { return -1; }
void FTideBoard::LeaveFriend() {}
void FTideBoard::Meanwhile(SMenuScreens&, float) {}
void FTideBoard::AdvanceTogether(double) {}
void FTideBoard::ShowFriend(SMenuScreens&, Sign::FPainter&) {}
void FTideBoard::FriendHud(SMenuScreens&, Sign::FPainter&) const {}
bool FTideBoard::FriendEnd(SMenuScreens&, Sign::FPainter&, FVector2f, FVector2f, float) { return false; }

FTuneLine& FTunePage::Number(const TCHAR* InName, const TCHAR* Unit, FName Key, double Step, double Least, double Most, int32 Digits, TFunction<double()> Get, TFunction<void(double)> Set)
{
	FTuneLine L; L.Name = InName; L.Key = Key; L.Get = Get; L.Set = [Set, Least, Most](double V) { Set(FMath::Clamp(V, Least, Most)); };
	L.Text = [Get, Digits, U = FString(Unit)] { char B[48]; snprintf(B, sizeof B, "%.*f", Digits, Get()); return FString(B) + (U.IsEmpty() ? TEXT("") : TEXT(" ")) + U; };
	L.Change = [Get, Set, Step, Least, Most](int32 Way) { Set(FMath::Clamp(Get() + Way * Step, Least, Most)); }; return Lines.Add_GetRef(MoveTemp(L));
}
FTuneLine& FTunePage::Switch(const TCHAR* InName, FName Key, TFunction<bool()> Get, TFunction<void(bool)> Set)
{
	FTuneLine L; L.Name = InName; L.Key = Key; L.bSwitch = true; L.Get = [Get] { return Get() ? 1. : 0.; }; L.Set = [Set](double V) { Set(V > .5); };
	L.Text = [Get] { return FString(Get() ? TEXT("on") : TEXT("off")); }; L.Change = [Get, Set](int32) { Set(!Get()); }; return Lines.Add_GetRef(MoveTemp(L));
}
FTuneLine& FTunePage::Choice(const TCHAR* InName, FName Key, TFunction<TArray<FString>()> Options, TFunction<int32()> Get, TFunction<void(int32)> Set)
{
	FTuneLine L; L.Name = InName; L.Key = Key; L.Get = [Get] { return double(Get()); }; L.Set = [Set](double V) { Set(int32(V)); };
	L.Text = [Options, Get] { const TArray<FString> O = Options(); return O.IsValidIndex(Get()) ? O[Get()] : FString(); }; L.Change = [Options, Get, Set](int32 Way) { const int32 N = Options().Num(); if (N) Set((Get() + Way + N) % N); }; return Lines.Add_GetRef(MoveTemp(L));
}
FTuneLine& FTunePage::Action(const TCHAR* InName, TFunction<void()> Do, TFunction<FString()> Text) { FTuneLine L; L.Name = InName; L.Press = MoveTemp(Do); L.Text = MoveTemp(Text); return Lines.Add_GetRef(MoveTemp(L)); }

namespace { FTunePage Tune; UTunePanel Panel; std::string Said; }

/** Where a place on the island is on the screen, for tests that click there. */
OUT void tide_place(float X, float Y, float* To) { const FVector2f S = FTideBoard::Eye ? FTideBoard::Eye->Spot({ X, Y }) : FVector2f(X + (Menu->W - 1920) * .5f, Y); To[0] = S.X; To[1] = S.Y; }
OUT void tide_open()
{
	Menu = new SMenuScreens; Menu->Defense = MakeShared<FTideBoard>();
	for (const FTunePageMaker* M : FTunePageMaker::All()) M->Fill(Tune, Panel);
}
OUT void tide_key(const char* Name) { Menu->Press(FKey(FName(FString(UTF8_TO_TCHAR(Name))))); }
OUT void tide_touch(int On) { FTideBoard::bTouch = On; }
/** The mouse or a finger, in design pixels. */
OUT void tide_move(float X, float Y) { Menu->MouseAt = { X, Y }; Menu->bPointing = true; if (!Menu->bAsking) Menu->Defense->PointAt(*Menu); const FName Was = Menu->Spots.Current; if (Menu->Spots.Hover(Menu->MouseAt) && Was != Menu->Spots.Current) Menu->Hop(); }
/** The button or the finger goes up: whoever draws a road on the workbench lets go of it. */
OUT void tide_up(float X, float Y) { Menu->MouseAt = { X, Y }; if (!Menu->bAsking) { Menu->Defense->PointAt(*Menu); Menu->Defense->LetGo(*Menu); } }
OUT void tide_click(float X, float Y) { Menu->MouseAt = { X, Y }; Menu->bPointing = true; if (!Menu->bAsking) Menu->Defense->PointAt(*Menu); if (Menu->Spots.Hover(Menu->MouseAt)) Menu->Spots.Act(); }
/** What is under this place, by its name. */
OUT const char* tide_under(float X, float Y) { const FName Was = Menu->Spots.Current; const bool bHit = Menu->Spots.Hover({ X, Y }); Said = bHit ? Utf(Menu->Spots.Current.ToString()) : ""; Menu->Spots.Focus(Was); return Said.c_str(); }
OUT void tide_spot(const char* Name, float* To) { const FVector2f M = Menu->Spots.MiddleOf(FName(FString(UTF8_TO_TCHAR(Name)))); To[0] = M.X; To[1] = M.Y; }
OUT const float* tide_frame(float Dt, float W, float H, int* N)
{
	SMenuScreens& M = *Menu; M.W = W; M.H = H; M.Dt = Dt; M.Now += Dt; Ink_.clear();
	if (!M.bAsking) M.Defense->Update(M, Dt);
	for (SMenuScreens::FBit& B : M.Paper) { B.Age += Dt; B.Speed.Y += 1500.f * Dt; B.At += B.Speed * Dt; B.Turn += B.Speed.X * Dt * .6f; }
	M.Paper.RemoveAll([](const SMenuScreens::FBit& B) { return B.Age > 1.1f; });
	static FSlateWindowElementList Out; FPainter P(Out, FWebGeo(), 0, bPad); Put({ 0, 1, 0, 0, 1, 0, 0 });
	Scene.Draw(M, P);
	M.Spots.Begin(); M.bUnder = M.bAsking; M.Defense->Paint(M, P); M.bUnder = false; M.Bits(P); if (M.bAsking) M.Question(P); M.Spots.End();
	*N = int(Ink_.size()); return Ink_.data();
}
/** How it stands, for tests. */
OUT const char* tide_state()
{
	const FTideBoard& B = *Menu->Defense; const Tide::Match& G = B.Game; char T[256];
	snprintf(T, sizeof T, "{\"setup\":%d,\"island\":%d,\"level\":%d,\"state\":%d,\"wave\":%d,\"life\":%d,\"coins\":%d,\"towers\":%d,\"pack\":%d,\"popped\":%d,\"selected\":%d,\"time\":%.2f}", B.bSetup, B.Island, B.Level, int(G.State), G.Wave, G.Life, G.Coins, int(G.Towers.size()), int(G.Pack.size()), G.Popped, B.Selected, G.Time);
	Said = T; return Said.c_str();
}
/** Everybody on the road, for finding out who is stuck. */
OUT const char* tide_pack()
{
	Said.clear(); char T[256];
	for (const Tide::Unit& U : Menu->Defense->Game.Pack) { snprintf(T, sizeof T, "%s hp %.1f/%.0f at %.0f way %d age %.0f held %.1f down %.1f under %.1f side %.1f slow %.1f linked %d stuck %.1f\n", Tide::Visitors[U.Type].Name, U.Health, U.Max, U.Along, U.Way, U.Age, U.Held, U.Down, U.Under, U.Side, U.Slow, U.Linked, U.Stuck); Said += T; }
	snprintf(T, sizeof T, "%spaused %d sent %d of %d", "", Menu->Defense->bPaused, Menu->Defense->Game.Sent, Menu->Defense->Game.Total()); Said += T; return Said.c_str();
}
OUT int tide_lines() { return Tune.Lines.Num(); }
/** Name, value, whether it's a switch or an action, and whether it differs from the start, split by tabs. */
OUT const char* tide_line(int i)
{
	const FTuneLine& L = Tune.Lines[i]; const bool bOff = L.Default.IsSet() && L.Get && FMath::Abs(L.Get() - L.Default.GetValue()) > L.Tiny;
	Said = Utf(L.Name) + "\t" + (L.Text ? Utf(L.Text()) : "") + "\t" + (L.Press && !L.Change ? "do" : L.bSwitch ? "switch" : "number") + "\t" + (bOff ? "1" : "") + "\t" + (L.Key.IsNone() ? "" : Utf(L.Key.ToString())) + "\t" + (L.Get ? std::to_string(L.Get()) : ""); return Said.c_str();
}
OUT void tide_change(int i, int Way) { FTuneLine& L = Tune.Lines[i]; if (Way == 0) { if (L.Press) L.Press(); else if (L.Default.IsSet() && L.Set) L.Set(L.Default.GetValue()); } else if (L.Change) L.Change(Way); }
OUT void tide_put(int i, double V) { if (Tune.Lines[i].Set) Tune.Lines[i].Set(V); }
OUT void tide_panel(int bOpen) { UTunePanel::bOpen = bOpen; }
/** What check() and ensure() of the small engine call. */
void HarnessFail(const char* What, const char* File, int Line) { printf("failed: %s, %s:%d\n", What, File, Line); abort(); }
void FillProps_(UClass*) {}
