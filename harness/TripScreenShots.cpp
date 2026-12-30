// Road Trip's own screens as web pages, to look at them without Unreal: play tripscreens <repo> <out folder>, or harness/trip_screens.py for pictures.
// The game's code for the screens is compiled a second time here, with a painter that writes HTML instead of drawing with Slate.
#include "SignKit.h"
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <map>
#include <sstream>

namespace Sign
{
	std::string Html; std::map<std::string, std::string> Files; std::map<std::string, FVector2f> Sizes; float Wide[4][256]; int Z = 0;
	const char* Fonts[] = { "Bowlby", "B700", "B800", "B900" };
	std::string Css(const FLinearColor& C, float Fade = 1.f) { const FColor K = C.ToFColor(true); char B[64]; std::snprintf(B, sizeof B, "rgba(%d,%d,%d,%.2f)", K.R, K.G, K.B, C.A * Fade); return B; }
	struct FHtmlFont { EFont Face; float Px; };
	FHtmlFont HtmlFont(EFont Face, float Px, float = 0.f) { return { Face, Px }; }
	FVector2f HtmlMeasure(const FString& S, const FHtmlFont& F) { float W = 0; for (const char C : ToUtf8(*S)) W += Wide[int(F.Face)][(unsigned char)C]; return { W * F.Px, F.Px * 1.2f }; }
	bool HtmlHas(const FString& Name) { return Files.count(ToUtf8(*Name)) > 0; }
	int32 HtmlLines(const FString& S, float Width, const FHtmlFont& F) { TArray<FString> Words; S.ParseIntoArray(Words, TEXT(" ")); FString Row; int32 N = 0; for (const FString& W : Words) { const FString Try = Row.IsEmpty() ? W : Row + TEXT(" ") + W; if (!Row.IsEmpty() && HtmlMeasure(Try, F).X > Width) { ++N; Row = W; } else Row = Try; } return N + !Row.IsEmpty(); }

	class FHtmlPainter
	{
	public:
		bool bPad = false; float Fade = 1.f; int32 Layer = 0;
		void Box(FVector2f At, FVector2f Size, const std::string& Style, const std::string& In = "") const { char B[200]; std::snprintf(B, sizeof B, "<div style='left:%.1fpx;top:%.1fpx;width:%.1fpx;height:%.1fpx;z-index:%d;", At.X, At.Y, Size.X, Size.Y, ++Z); Html += B + Style + "'>" + In + "</div>\n"; }
		void Fill(FVector2f At, FVector2f Size, const FLinearColor& C, float Round = 0.f) const { Box(At, Size, "border-radius:" + std::to_string(Round) + "px;background:" + Css(C, Fade)); }
		void Outlined(FVector2f At, FVector2f Size, const FLinearColor& C, float Round, float L = 4.f, const FLinearColor& O = Ink) const { Fill(At - FVector2f(L, L), Size + FVector2f(L, L) * 2.f, O, Round + L); Fill(At, Size, C, Round); }
		void Plate(EPlate K, FVector2f At, FVector2f Size) const { const FLinearColor C[] = { Navy, Navy, Red, Teal, Mustard, Cream, Empty, Mustard }; Outlined(At, Size, C[int(K)], 18.f, 5.f); }
		void FocusRing(FVector2f At, FVector2f Size, float Round = 18.f, const FLinearColor& C = Mustard) const { Box(At - FVector2f(12, 12), Size + FVector2f(24, 24), "box-sizing:border-box;border:9px solid " + Css(C) + ";border-radius:" + std::to_string(Round + 12) + "px"); }
		void Image(const FString& Name, FVector2f At, FVector2f Size, const FLinearColor& Tint = FLinearColor::White, float = 0.f) const { const auto It = Files.find(ToUtf8(*Name)); if (It == Files.end()) { Box(At, Size, "outline:2px dashed red;color:red", ToUtf8(*Name)); return; } Box(At, Size, "background:url(\"" + It->second + "\") center/100% 100%;" + (Tint.R < .5f ? "filter:brightness(.25)" : "")); }
		void Piece(const FString& Name, FVector2f At, FVector2f Size, const FLinearColor& Tint = FLinearColor::White, float = 0.f) const { if (HtmlHas(Name)) Image(Name, At, Size, Tint); else Box(At, Size, "border-radius:50%;background:" + Css(Green)); }
		void Standing(const FString& Name, FVector2f At, FVector2f B, const FLinearColor& Tint = FLinearColor::White) const { const auto It = Sizes.find(ToUtf8(*Name)); const FVector2f S = It == Sizes.end() ? FVector2f(100, 80) : It->second; const float K = FMath::Min(B.X / S.X, B.Y / S.Y); Image(Name, { At.X + (B.X - S.X * K) * .5f, At.Y + B.Y - S.Y * K }, S * K, Tint); }
		float Text(const FString& S, FVector2f At, EFont Face, float Px, const FLinearColor& C = Cream, EAlign Align = EAlign::Left, float Outline = 0.f, float Down = 0.f) const { const float W = HtmlMeasure(S, { Face, Px }).X; At.X -= Align == EAlign::Center ? W * .5f : Align == EAlign::Right ? W : 0.f; Box(At, { W + 9.f, Px * 1.2f }, "white-space:pre;font:" + std::to_string(Px) + "px " + Fonts[int(Face)] + ";color:" + Css(C, Fade) + (Outline > 0 ? ";-webkit-text-stroke:" + std::to_string(Outline * 2) + "px #0E1B28;paint-order:stroke fill" : ""), ToUtf8(*S.Replace(TEXT("<"), TEXT("&lt;")))); return W; }
		float Wrapped(const FString& S, FVector2f At, float Width, EFont Face, float Px, const FLinearColor& C = Cream, float High = 1.18f, EAlign Align = EAlign::Left) const { TArray<FString> Words; S.ParseIntoArray(Words, TEXT(" ")); FString Row; float Y = 0; const auto Put = [&] { Text(Row, { At.X + (Align == EAlign::Center ? Width * .5f : 0.f), At.Y + Y }, Face, Px, C, Align); Y += Px * High; }; for (const FString& W : Words) { const FString Try = Row.IsEmpty() ? W : Row + TEXT(" ") + W; if (!Row.IsEmpty() && HtmlMeasure(Try, { Face, Px }).X > Width) { Put(); Row = W; } else Row = Try; } if (!Row.IsEmpty()) Put(); return Y; }
		void Bar(FVector2f At, FVector2f Size, float Share, const FLinearColor& C, float Round = 6.f, bool = false) const { Outlined(At, Size, Empty, Round, 3.f); Fill(At, { Size.X * FMath::Clamp(Share, 0.f, 1.f), Size.Y }, C, Round); }
		void Circle(FVector2f M, float R, const FLinearColor& C, float L = 0.f, const FLinearColor& O = Cream) const { if (L > 0) Fill(M - FVector2f(R + L, R + L), FVector2f(R + L, R + L) * 2.f, O, R + L); Fill(M - FVector2f(R, R), FVector2f(R, R) * 2.f, C, R); }
		void Star(FVector2f M, float R, const FLinearColor& C, float = 0.f) const { Box(M - FVector2f(R, R), FVector2f(R, R) * 2.f, "clip-path:polygon(50% 0,61% 35%,98% 35%,68% 57%,79% 91%,50% 70%,21% 91%,32% 57%,2% 35%,39% 35%);background:" + Css(C)); }
	};
}
#define FPainter FHtmlPainter
#define Measure HtmlMeasure
#define Font HtmlFont
#define LineCount HtmlLines
#define HasPicture HtmlHas
#define FTripPages FHtmlPages
#include "TripScreens.cpp"
#include "Stage.h"
#include "TripBot.h"
#include <unistd.h>

int DrawTripScreens(const std::string& Repo, const std::string& Out)
{
	namespace fs = std::filesystem; fs::create_directories(Out);
	const auto Look = [](const fs::path& P, const std::string& Front) { if (!fs::exists(P)) return; for (const auto& F : fs::directory_iterator(P)) if (F.path().extension() == ".png") { std::ifstream In(F.path(), std::ios::binary); unsigned char H[24]; In.read((char*)H, 24); const std::string N = Front + F.path().stem().string(); Files[N] = fs::absolute(F.path()).string(); Sizes[N] = FVector2f(H[18] * 256 + H[19], H[22] * 256 + H[23]); } };
	Look(Repo + "/art/icons", ""); Look(Repo + "/art/icons", "driver-"); Look(Repo + "/art/screens/img/icons", ""); Look(Repo + "/art/screens/img/drivers", "driver-"); Look(Repo + "/art/screens/cars", "car-"); Look(Repo + "/art/screens/unreal", "");
	{ std::ifstream In(Out + "/widths.txt"); for (auto& F : Wide) for (float& W : F) In >> W; }
	FHarnessFiles::Saved = "/tmp/trips/" + std::to_string(getpid()) + "/"; FStage::Wake(Repo); FStage::LoadMap("", TEXT("Blank")); FTripBook::Get().Pick("Car", "Buggy");
	UWorld* W = FStage::Open(TEXT("-TripSeed=3"), 3); ARoadTrip* T = ARoadTrip::In(W); if (!T) return 1;
	const auto Save = [&](const char* Name) { std::ofstream F(Out + "/" + Name + ".html"); F << "<meta charset=utf-8><style>@font-face{font-family:Bowlby;src:url(" << fs::absolute(Repo).string() << "/art/screens/fonts/BowlbyOne-Regular.ttf)}"; const char* Cut[] = { "Bold", "ExtraBold", "Black" }; for (int i = 0; i < 3; ++i) F << "@font-face{font-family:B" << 700 + i * 100 << ";src:url(" << fs::absolute(Repo).string() << "/art/screens/fonts/BarlowSemiCondensed-" << Cut[i] << ".ttf)}"; F << "body{margin:0;background:#7fb3a6;width:1920px;height:1080px;overflow:hidden;position:relative}div{position:absolute}</style>" << Html; Html.clear(); Z = 0; };
	const FHtmlPainter P; FHtmlPainter Pad; Pad.bPad = true; const float X = 1920, Y = 1080;
	std::map<int, bool> Seen; int Levels = 0; FTripBot Bot;
	TFunction<int32(const TArray<FTripCard>&)> Pick = [&](const TArray<FTripCard>& Cards)
	{
		const int K = int(T->Meta.About()) * 10 + (T->Meta.TakesAll() ? Cards.Num() : 0);
		const bool bMerge = T->Meta.About() == ETripPick::Merge; if (T->Meta.About() == ETripPick::Level) ++Levels;
		if (!Seen[K] || Levels == 9) { if (Levels == 9) { ++Levels; T->Pocket = Cards[0].Name; } Seen[K] = true; T->SelectedCard = FMath::Min(1, Cards.Num() - 1); FHtmlPages::Carried(P, *T, X, Y, true); FHtmlPages::Cards(Levels == 10 ? Pad : P, *T, X, Y); Save(("cards-" + std::to_string(K) + (Levels == 10 ? "b" : "")).c_str()); T->Pocket = NAME_None; T->SelectedCard = 0; }
		if (bMerge) return 0; for (int32 i = 0; i < Cards.Num(); ++i) if (Cards[i].Kind == ETripCard::Stunt || Cards[i].bEvolves) return i; return 0;
	};
	T->Meta.Decide = Pick;
	while (T->News.RoundSeconds < 620 && !T->IsOver() && !T->bAtFinish) { T->Health = FMath::Max(T->Health, T->MaxHealth * .6f); Bot.Drive(*T, 1.f / 60.f); W->Step(1.f / 60.f); }
	FHtmlPages::Carried(P, *T, X, Y, false); Save("driving");
	T->SaveTrip(); T->bAtFinish = true; FHtmlPages::Carried(P, *T, X, Y, true); FHtmlPages::Stop(P, *T, X, Y); Save("end");
	TripSettings::bChallenges = true; const char* Names[] = { "cars", "drivers", "weapons", "shop", "goals", "records" };
	for (int i = 0; i < 6; ++i) { T->Pages.Page = FHtmlPages::EPage(i); T->Pages.Selected = i == 0 ? 8 : 3; T->Pages.Paint(i == 1 ? Pad : P, *T, X, Y); Save(Names[i]); }
	return 0;
}
