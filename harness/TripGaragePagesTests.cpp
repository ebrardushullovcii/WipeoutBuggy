// Every page of the Road Trip garage: layout geometry, readable font sizes (>= 18 screen px), cut-off/covered text,
// arrow/gamepad/mouse navigation across all tiles and filters, Escape closing, and first-paint time (< 2 ms).
// Runs across 3 progression states (newcomer, middle, all open) and 4 resolutions (1280x720, 1440x1080, 1920x1080, 2560x1080).
// Run: ./build/play tripmore .. garagepages   (set GARAGE_AUDIT=1 for full per-item listing)
#include "TripMore.h"
#include "GameSettings.h"
#include "SignKit.h"
#include "TripAlbum.h"
#include "TripDares.h"
#include "TripDaily.h"
#include "TripGarageLook.h"
#include "TripLadders.h"
#include "TripLaps.h"
#include "TripRecipes.h"
#include "TripRoute.h"
#include "TripRules.h"
#include "TripSave.h"
#include "TripScrapbook.h"
#include "TripScreens.h"
#include "TripSets.h"
#include "TripShop.h"
#include "TripVacation.h"
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <set>
#include <string>
#include <vector>

TSharedRef<SWidget> TripScreen(ATripHud* Hud);

namespace
{
	// Exact advance widths (ASCII 32..126) and ascent/descent of the 4 game fonts (BowlbyOne, BarlowSemiCondensed Bold/ExtraBold/Black).
	static const float FontAscii[4][95] = {
		{0.3496f,0.3867f,0.6274f,0.7559f,0.7051f,1.0513f,0.8862f,0.3921f,0.4062f,0.4077f,0.4541f,0.6206f,0.3589f,0.4194f,0.3784f,0.3926f,0.7139f,0.7710f,0.7119f,0.7100f,0.6997f,0.7173f,0.7114f,0.7139f,0.7085f,0.7109f,0.3765f,0.3579f,0.6206f,0.6216f,0.6196f,0.5474f,0.8159f,0.8003f,0.7671f,0.7598f,0.8047f,0.6377f,0.6177f,0.8208f,0.8076f,0.4111f,0.6753f,0.8037f,0.6177f,1.0708f,0.8433f,0.8032f,0.7456f,0.8018f,0.7622f,0.7246f,0.6436f,0.7886f,0.7593f,1.0400f,0.7812f,0.7441f,0.6812f,0.5054f,0.3950f,0.5059f,0.6226f,0.5127f,0.3091f,0.7690f,0.7441f,0.7422f,0.7461f,0.7202f,0.4360f,0.7808f,0.7021f,0.3730f,0.4482f,0.7969f,0.3760f,1.0859f,0.7129f,0.7661f,0.7578f,0.7598f,0.5791f,0.7998f,0.5088f,0.7510f,0.8120f,0.9600f,0.7930f,0.6851f,0.7031f,0.5039f,0.2402f,0.5054f,0.6362f},
		{0.2000f,0.3110f,0.3520f,0.6510f,0.5080f,0.7950f,0.6540f,0.1690f,0.3290f,0.3290f,0.3800f,0.4620f,0.2380f,0.3700f,0.2470f,0.4440f,0.5110f,0.3190f,0.4990f,0.4870f,0.5440f,0.4880f,0.4880f,0.4510f,0.4900f,0.4820f,0.3190f,0.2740f,0.4620f,0.4620f,0.4620f,0.4790f,0.7860f,0.5770f,0.5450f,0.5360f,0.5470f,0.5110f,0.4900f,0.5400f,0.5540f,0.2460f,0.5180f,0.5580f,0.4990f,0.6310f,0.5900f,0.5470f,0.5310f,0.5270f,0.5430f,0.5200f,0.5260f,0.5540f,0.5550f,0.7830f,0.5530f,0.5460f,0.4850f,0.3810f,0.4440f,0.3810f,0.4480f,0.4720f,0.2260f,0.4870f,0.5050f,0.4860f,0.5050f,0.4920f,0.3420f,0.4980f,0.4970f,0.2370f,0.2350f,0.4910f,0.2270f,0.7550f,0.4970f,0.5030f,0.5080f,0.5080f,0.3540f,0.4570f,0.3350f,0.4960f,0.4780f,0.6980f,0.4880f,0.4640f,0.4160f,0.3600f,0.1940f,0.3600f,0.5120f},
		{0.2000f,0.3210f,0.3890f,0.6610f,0.5150f,0.7890f,0.6730f,0.1850f,0.3600f,0.3600f,0.3810f,0.4590f,0.2440f,0.3760f,0.2510f,0.4710f,0.5140f,0.3250f,0.5100f,0.4960f,0.5660f,0.4980f,0.4980f,0.4630f,0.4980f,0.4900f,0.3350f,0.2820f,0.4590f,0.4590f,0.4590f,0.5020f,0.7830f,0.6010f,0.5470f,0.5390f,0.5490f,0.5090f,0.4920f,0.5420f,0.5510f,0.2500f,0.5230f,0.5680f,0.5050f,0.6360f,0.5920f,0.5500f,0.5360f,0.5340f,0.5480f,0.5260f,0.5370f,0.5510f,0.5700f,0.8040f,0.5680f,0.5640f,0.4890f,0.3950f,0.4710f,0.3950f,0.4560f,0.4870f,0.2400f,0.4960f,0.5130f,0.4940f,0.5130f,0.4990f,0.3510f,0.5070f,0.5020f,0.2380f,0.2400f,0.5050f,0.2340f,0.7630f,0.5020f,0.5050f,0.5150f,0.5150f,0.3630f,0.4680f,0.3430f,0.5020f,0.4960f,0.7200f,0.5110f,0.4810f,0.4210f,0.3860f,0.2090f,0.3860f,0.5230f},
		{0.2000f,0.3290f,0.4220f,0.6700f,0.5220f,0.7830f,0.6900f,0.1990f,0.3880f,0.3880f,0.3810f,0.4560f,0.2490f,0.3810f,0.2550f,0.4960f,0.5160f,0.3300f,0.5200f,0.5040f,0.5860f,0.5060f,0.5060f,0.4730f,0.5040f,0.4970f,0.3500f,0.2890f,0.4560f,0.4560f,0.4560f,0.5230f,0.7810f,0.6230f,0.5500f,0.5430f,0.5510f,0.5070f,0.4930f,0.5450f,0.5490f,0.2530f,0.5290f,0.5770f,0.5100f,0.6400f,0.5930f,0.5530f,0.5410f,0.5390f,0.5530f,0.5330f,0.5470f,0.5490f,0.5830f,0.8290f,0.5810f,0.5800f,0.4930f,0.4070f,0.4960f,0.4070f,0.4640f,0.5000f,0.2520f,0.5040f,0.5200f,0.5020f,0.5200f,0.5060f,0.3590f,0.5150f,0.5070f,0.2400f,0.2440f,0.5170f,0.2410f,0.7700f,0.5070f,0.5100f,0.5210f,0.5210f,0.3710f,0.4780f,0.3490f,0.5070f,0.5120f,0.7390f,0.5300f,0.4970f,0.4260f,0.4090f,0.2210f,0.4090f,0.5330f},
	};
	static const float FontUp[4] = {1.1113f, 1.0000f, 1.0000f, 1.0000f};
	static const float FontDown[4] = {0.4551f, 0.2000f, 0.2000f, 0.2000f};

	void InitFonts()
	{
		for (int f = 0; f < 4; ++f)
		{
			for (int c = 0; c < 256; ++c) FSlateTape::Wide[f][c] = 0.5f;
			for (int c = 32; c < 127; ++c) FSlateTape::Wide[f][c] = FontAscii[f][c - 32];
			FSlateTape::Wide[f][0xB7] = 0.35f;
			FSlateTape::Up[f] = FontUp[f];
			FSlateTape::Down[f] = FontDown[f];
		}
		for (const char* F : { "BowlbyOne-Regular", "BarlowSemiCondensed-Bold", "BarlowSemiCondensed-ExtraBold", "BarlowSemiCondensed-Black" })
			FHarnessFiles::Put(FHarnessFiles::Project + "/Content/UI/Fonts/" + F + ".ttf", "");
	}

	struct FRect { float X0 = 0, Y0 = 0, X1 = 0, Y1 = 0; float W() const { return X1 - X0; } float H() const { return Y1 - Y0; } float Area() const { return std::max(0.f, W()) * std::max(0.f, H()); } };
	FRect Intersect(const FRect& A, const FRect& B) { return { std::max(A.X0, B.X0), std::max(A.Y0, B.Y0), std::min(A.X1, B.X1), std::min(A.Y1, B.Y1) }; }
	FRect TransformRect(const float M[6], float W, float H)
	{
		const float Xs[4] = { M[4], W * M[0] + M[4], H * M[2] + M[4], W * M[0] + H * M[2] + M[4] };
		const float Ys[4] = { M[5], W * M[1] + M[5], H * M[3] + M[5], W * M[1] + H * M[3] + M[5] };
		return { *std::min_element(Xs, Xs + 4), *std::min_element(Ys, Ys + 4), *std::max_element(Xs, Xs + 4), *std::max_element(Ys, Ys + 4) };
	}

	struct FTapeText
	{
		int Layer = 0, Face = 0;
		std::string Text;
		float DesignPx = 0.f, ScreenPx = 0.f, Scale = 1.f, Alpha = 1.f;
		FRect Box;
		bool bShadow = false;
	};
	struct FTapeBox
	{
		int Layer = 0;
		char Kind = 'F'; // 'F' fill, 'P' picture/plate
		std::string Name;
		float Alpha = 1.f;
		FRect Box;
	};

	bool ParseQuoted(const std::string& S, size_t& Pos, std::string& Out)
	{
		if (Pos >= S.size() || S[Pos] != '"') return false;
		++Pos; Out.clear();
		while (Pos < S.size() && S[Pos] != '"')
		{
			if (S[Pos] == '\\' && Pos + 1 < S.size())
			{
				++Pos;
				if (S[Pos] == 'u' && Pos + 4 < S.size() && S.compare(Pos, 5, "u003c") == 0) { Out += '<'; Pos += 5; continue; }
				Out += S[Pos++];
			}
			else Out += S[Pos++];
		}
		if (Pos < S.size() && S[Pos] == '"') ++Pos;
		return true;
	}

	float ParseRgbaAlpha(const std::string& S, size_t Pos)
	{
		const size_t Q = S.find("rgba(", Pos);
		if (Q == std::string::npos) return 1.f;
		int r = 0, g = 0, b = 0; float a = 1.f;
		if (std::sscanf(S.c_str() + Q, "rgba(%d,%d,%d,%f)", &r, &g, &b, &a) == 4) return a;
		return 1.f;
	}

	void ParseTape(const FSlateTape& Tape, std::vector<FTapeText>& Texts, std::vector<FTapeBox>& Boxes)
	{
		Texts.clear(); Boxes.clear();
		const auto All = Tape.InOrder();
		for (const FSlateTape::FItem& It : All)
		{
			const std::string& S = It.Js;
			if (S.size() < 4) continue;
			if (S[0] == 'T' && S[1] == '(')
			{
				size_t P = 2; std::string Txt;
				if (!ParseQuoted(S, P, Txt) || P >= S.size() || S[P] != ',') continue;
				float M[6] = {}; int Face = 0, Outline = 0; float Px = 0, Up = 0, Gap = 0;
				const int Got = std::sscanf(S.c_str() + P + 1, "[%f,%f,%f,%f,%f,%f],%d,%f,%f,%f,%d",
					&M[0], &M[1], &M[2], &M[3], &M[4], &M[5], &Face, &Px, &Up, &Gap, &Outline);
				if (Got < 11) continue;
				const size_t ColorPos = S.find("\"rgba(", P + 1);
				const float Alpha = ColorPos == std::string::npos ? 1.f : ParseRgbaAlpha(S, ColorPos);
				if (Alpha < 0.05f) continue;
				float W = 0.f; int N = 0;
				for (size_t i = 0; i < Txt.size();)
				{
					unsigned char C = (unsigned char)Txt[i]; int Code = C;
					if (C < 0x80) ++i;
					else if ((C & 0xE0) == 0xC0 && i + 1 < Txt.size()) { Code = ((C & 0x1F) << 6) | ((unsigned char)Txt[i + 1] & 0x3F); i += 2; }
					else if ((C & 0xF0) == 0xE0 && i + 2 < Txt.size()) { Code = ((C & 0x0F) << 12) | (((unsigned char)Txt[i + 1] & 0x3F) << 6) | ((unsigned char)Txt[i + 2] & 0x3F); i += 3; }
					else { Code = 'n'; ++i; }
					const int FIdx = std::clamp(Face, 0, 3);
					W += Code == 0x2212 ? FSlateTape::Wide[FIdx][int('+')] : FSlateTape::Wide[FIdx][Code < 256 ? Code : int('n')];
					++N;
				}
				const int FIdx = std::clamp(Face, 0, 3);
				const float LocalW = W * Px + Gap * N;
				const float LocalH = (FSlateTape::Up[FIdx] + FSlateTape::Down[FIdx]) * Px;
				const float Scale = std::hypot(M[0], M[1]);
				FTapeText T;
				T.Layer = It.Layer; T.Face = FIdx; T.Text = Txt;
				T.DesignPx = Px; T.Scale = Scale; T.ScreenPx = Px * Scale; T.Alpha = Alpha;
				T.Box = TransformRect(M, LocalW, LocalH);
				Texts.push_back(std::move(T));
			}
			else if (S[0] == 'F' && S[1] == '(')
			{
				float M[6] = {}, W = 0, H = 0, R = 0;
				if (std::sscanf(S.c_str() + 2, "[%f,%f,%f,%f,%f,%f],%f,%f,%f",
					&M[0], &M[1], &M[2], &M[3], &M[4], &M[5], &W, &H, &R) < 9) continue;
				const float Alpha = ParseRgbaAlpha(S, 2);
				if (Alpha < 0.05f || W <= 0.f || H <= 0.f) continue;
				Boxes.push_back({ It.Layer, 'F', "", Alpha, TransformRect(M, W, H) });
			}
			else if (S[0] == 'P' && S[1] == '(')
			{
				size_t P = 2; std::string Name;
				if (!ParseQuoted(S, P, Name) || P >= S.size() || S[P] != ',') continue;
				float M[6] = {}, W = 0, H = 0;
				if (std::sscanf(S.c_str() + P + 1, "[%f,%f,%f,%f,%f,%f],%f,%f",
					&M[0], &M[1], &M[2], &M[3], &M[4], &M[5], &W, &H) < 8) continue;
				const float Alpha = ParseRgbaAlpha(S, P + 1);
				if (Alpha < 0.05f || W <= 0.f || H <= 0.f) continue;
				const FRect B = TransformRect(M, W, H);
				// Merge 9-slice plate tiles at the same layer into their full bounding box.
				if (Name.rfind("plate-", 0) == 0 && !Boxes.empty() && Boxes.back().Kind == 'P' && Boxes.back().Layer == It.Layer && Boxes.back().Name == Name)
				{
					FRect& Prev = Boxes.back().Box;
					Prev.X0 = std::min(Prev.X0, B.X0); Prev.Y0 = std::min(Prev.Y0, B.Y0);
					Prev.X1 = std::max(Prev.X1, B.X1); Prev.Y1 = std::max(Prev.Y1, B.Y1);
				}
				else Boxes.push_back({ It.Layer, 'P', Name, Alpha, B });
			}
		}
		// Mark drop-shadow text copies (identical text at Layer - 1 directly beneath main text).
		for (size_t i = 0; i < Texts.size(); ++i)
			for (size_t j = i + 1; j < Texts.size(); ++j)
				if (Texts[j].Layer == Texts[i].Layer + 1 && Texts[j].Text == Texts[i].Text
					&& std::fabs(Texts[i].Box.X0 - Texts[j].Box.X0) < 2.f
					&& Texts[i].Box.Y0 >= Texts[j].Box.Y0 - 1.f && Texts[i].Box.Y0 <= Texts[j].Box.Y0 + 14.f)
					Texts[i].bShadow = true;
	}

	struct FRes { const char* Name; float W, H; };
	static const FRes Resolutions[] = {
		{ "1280x720", 1280.f, 720.f },
		{ "1440x1080", 1440.f, 1080.f },
		{ "1920x1080", 1920.f, 1080.f },
		{ "2560x1080", 2560.f, 1080.f },
	};

	const char* PageName(FTripPages::EPage P)
	{
		static const char* Names[] = { "Routes", "Cars", "Drivers", "Weapons", "Badges", "Dares", "Daily", "Vacation", "Shop", "Ranks", "Home", "Goals", "Album", "Secrets", "Scrapbook", "Records" };
		return int(P) >= 0 && int(P) < FTripPages::Count ? Names[P] : "?";
	}

	enum class EPlayerState { Newcomer, Middle, AllOpen };
	const char* StateName(EPlayerState S) { return S == EPlayerState::Newcomer ? "newcomer" : S == EPlayerState::Middle ? "middle" : "all_open"; }

	void SetupState(EPlayerState S)
	{
		FTripBook& Book = FTripBook::Get();
		TripSettings::bChallenges = true;
		TripLadders::ForcedCar = INDEX_NONE;
		TripLadders::ForcedDriver = INDEX_NONE;
		TripVacation::GoHome();
		Book.Forget();
		Book.Begin();
		if (S == EPlayerState::Newcomer) return;

		if (S == EPlayerState::Middle)
		{
			TMap<FName, float> Did;
			Did.Add("Trips", 8.f); Did.Add("Kills", 3500.f); Did.Add("Bosses", 12.f); Did.Add("Sights", 10.f);
			Did.Add("Souvenirs", 20.f); Did.Add("Car@Buggy", 1.f); Did.Add("Car@Buggy@Medium", 1.f);
			Did.Add("Had@SquirtGun", 5.f); Did.Add("Beat@BigBrenda", 2.f); Did.Add("Land@Coast", 6.f); Did.Add("Land@Redwater", 3.f);
			Did.Add("Money", 3500.f);
			FTripGoal G; while (Book.Look(Did, G)) {}
			Book.Pay(2500);
			// Buy a couple shop levels so "Give it all back" appears too.
			const TArray<FTripWare> Wares = Book.Shop();
			for (int i = 0; i < std::min(3, int(Wares.Num())); ++i) if (Wares[i].bCanBuy) Book.Buy(Wares[i].Key);
			TripLadders::SetRank("Buggy", 5);
			TripLadders::SetRank("NanaNitro", 4);
			Book.SetNote(TripDaily::NameOf(TEXT("Day"), TripDaily::Day()), 2.f);
			Book.SetNote("LapBest.Overall", 2.f);
			return;
		}

		// AllOpen: every challenge, route, car, driver, weapon, badge, shop level, rank, dare, secret, plate, letter, recipe.
		Book.OpenAll();
		Book.Pay(200000);
		Book.BuyAll();
		Book.Pay(50000);
		for (const FName C : TripLadders::Cars()) TripLadders::SetRank(C, TripLadders::CarSteps);
		for (const FName D : TripLadders::Drivers()) TripLadders::SetRank(D, TripLadders::DriverSteps);
		for (const TripScrapbook::FPlate& P : TripScrapbook::Plates())
			for (const FName L : TripScrapbook::PlateLevel)
				Book.SetNote(FName(*(TEXT("Plate.Given.") + P.Car.ToString() + TEXT("@") + L.ToString())), 1.f);
		for (const TripScrapbook::FLetter& L : TripScrapbook::Letters())
			Book.SetNote(FName(*(TEXT("Letter.Done.") + L.Driver.ToString())), 4.f);
		for (const TCHAR* Z : { TEXT("Coast"), TEXT("Moon"), TEXT("Redwater"), TEXT("Dam"), TEXT("Ship"), TEXT("Corn"), TEXT("Airport"), TEXT("Ski"), TEXT("Park") })
			Book.SetNote(FName(*(FString(TEXT("Secret.Done.")) + Z)), 1.f);
		Book.SetNote(TripDaily::NameOf(TEXT("Day"), TripDaily::Day()), 3.f);
		Book.SetNote(TripDaily::NameOf(TEXT("Week"), TripDaily::Week()), 2.f);
		Book.SetNote("LapBest.Overall", 5.f);
	}

	int FilterCount(FTripPages::EPage P)
	{
		if (P == FTripPages::Goals) return UE_ARRAY_COUNT(TripGarage::GoalFilters);
		if (const FTripTilePage* T = FTripPages::TilesOf(P)) return std::max(1, int(T->Filters().Num()));
		return 1;
	}

	std::string FilterLabel(FTripPages::EPage P, int F)
	{
		if (P == FTripPages::Goals && F >= 0 && F < UE_ARRAY_COUNT(TripGarage::GoalFilters)) return ToUtf8(TripGarage::GoalFilters[F]);
		if (const FTripTilePage* T = FTripPages::TilesOf(P)) { const auto Fs = T->Filters(); if (Fs.IsValidIndex(F)) return ToUtf8(*Fs[F]); }
		return "default";
	}

	struct FLayoutStats
	{
		int SmallCount = 0;
		int CutoffScreen = 0;
		int CutoffBox = 0;
		int TextOverlap = 0;
		int CoveredByUpper = 0;
		float MinScreenPx = 999.f;
		std::string MinText;
		std::vector<std::string> Issues;
	};

	void AuditFrame(const FSlateTape& Tape, float W, float H, const std::string& Ctx, FLayoutStats& Out, bool bVerbose)
	{
		std::vector<FTapeText> Texts;
		std::vector<FTapeBox> Boxes;
		ParseTape(Tape, Texts, Boxes);

		for (size_t i = 0; i < Texts.size(); ++i)
		{
			const FTapeText& T = Texts[i];
			if (T.bShadow || T.Text.empty()) continue;
			if (T.ScreenPx < Out.MinScreenPx) { Out.MinScreenPx = T.ScreenPx; Out.MinText = Ctx + " \"" + T.Text + "\""; }

			// 1. Smaller than 18 actual screen pixels
			if (T.ScreenPx < 17.95f)
			{
				++Out.SmallCount;
				if (bVerbose)
					Out.Issues.push_back("SMALL   " + Ctx + " px=" + std::to_string(T.ScreenPx).substr(0, 5)
						+ " (design " + std::to_string(T.DesignPx).substr(0, 5) + " * " + std::to_string(T.Scale).substr(0, 5)
						+ ") \"" + T.Text + "\"");
			}

			// 2. Cut off at viewport edge
			if (T.Box.X0 < -2.f || T.Box.Y0 < -2.f || T.Box.X1 > W + 2.f || T.Box.Y1 > H + 2.f)
			{
				++Out.CutoffScreen;
				Out.Issues.push_back("OFFSCR  " + Ctx + " rect=[" + std::to_string(int(T.Box.X0)) + "," + std::to_string(int(T.Box.Y0))
					+ ".." + std::to_string(int(T.Box.X1)) + "," + std::to_string(int(T.Box.Y1)) + "] vs "
					+ std::to_string(int(W)) + "x" + std::to_string(int(H)) + " \"" + T.Text + "\"");
			}

			// 3. Overflows its enclosing lower-layer plate or card box
			const float Cx = (T.Box.X0 + T.Box.X1) * 0.5f, Cy = (T.Box.Y0 + T.Box.Y1) * 0.5f;
			const FTapeBox* Host = nullptr;
			float HostArea = 1e30f;
			bool bHostCenter = false;
			for (const FTapeBox& B : Boxes)
			{
				if (B.Layer >= T.Layer) continue;
				if (B.Alpha < 0.5f) continue;
				if (B.Box.W() < 50.f || B.Box.H() < 22.f) continue;
				// Ignore full-screen dim overlays and wide background bands
				if (B.Box.W() > W * 0.92f && B.Box.H() > H * 0.75f) continue;
				if (B.Box.W() > W * 0.92f && B.Box.H() < 40.f) continue;
				// Ignore narrow decorative underlines/bars
				if (B.Kind == 'F' && B.Box.H() < 26.f) continue;
				// Text center or start lies inside this container (prefer center match over neighbor-edge touch)
				const bool bCenterIn = Cx >= B.Box.X0 - 2.f && Cx <= B.Box.X1 + 2.f && Cy >= B.Box.Y0 - 2.f && Cy <= B.Box.Y1 + 2.f;
				const bool bStartIn = T.Box.X0 >= B.Box.X0 - 2.f && T.Box.X0 <= B.Box.X1 - 6.f && Cy >= B.Box.Y0 - 2.f && Cy <= B.Box.Y1 + 2.f;
				if (!bCenterIn && !bStartIn) continue;
				// Prefer plates or non-icon fills
				if (B.Kind == 'P' && B.Name.rfind("plate-", 0) != 0) continue;
				const float A = B.Box.Area();
				if ((!bHostCenter && bCenterIn) || (bHostCenter == bCenterIn && A < HostArea)) { HostArea = A; Host = &B; bHostCenter = bCenterIn; }
			}
			if (Host)
			{
				const float OverL = Host->Box.X0 - T.Box.X0;
				const float OverR = T.Box.X1 - Host->Box.X1;
				const float OverT = Host->Box.Y0 - T.Box.Y0;
				const float OverB = T.Box.Y1 - Host->Box.Y1;
				// Allow small baseline/descender slack (4 px) for tight tags/pills, flag real overflow (> 5 px).
				if (OverL > 5.f || OverR > 5.f || OverT > 5.f || OverB > 6.f)
				{
					++Out.CutoffBox;
					Out.Issues.push_back("BOXOVER " + Ctx + " over(L=" + std::to_string(int(OverL)) + ",R=" + std::to_string(int(OverR))
						+ ",T=" + std::to_string(int(OverT)) + ",B=" + std::to_string(int(OverB)) + ") text=["
						+ std::to_string(int(T.Box.X0)) + "," + std::to_string(int(T.Box.Y0)) + ".." + std::to_string(int(T.Box.X1)) + "," + std::to_string(int(T.Box.Y1))
						+ "] box=[" + std::to_string(int(Host->Box.X0)) + "," + std::to_string(int(Host->Box.Y0)) + ".."
						+ std::to_string(int(Host->Box.X1)) + "," + std::to_string(int(Host->Box.Y1)) + "] \"" + T.Text + "\"");
				}
			}

			// 4. Text-on-text overlap
			for (size_t j = i + 1; j < Texts.size(); ++j)
			{
				const FTapeText& U = Texts[j];
				if (U.bShadow || U.Text.empty()) continue;
				// Shrink vertical box slightly (15% top/bottom leading) so tight multi-line wrapped paragraphs aren't false positives.
				FRect A = T.Box, B = U.Box;
				const float ShrinkA = A.H() * 0.16f, ShrinkB = B.H() * 0.16f;
				A.Y0 += ShrinkA; A.Y1 -= ShrinkA;
				B.Y0 += ShrinkB; B.Y1 -= ShrinkB;
				const FRect In = Intersect(A, B);
				if (In.W() > 4.f && In.H() > 4.f)
				{
					++Out.TextOverlap;
					Out.Issues.push_back("OVERLAP " + Ctx + " \"" + T.Text + "\" vs \"" + U.Text + "\" ("
						+ std::to_string(int(In.W())) + "x" + std::to_string(int(In.H())) + " px)");
				}
			}

			// 5. Covered by a higher-layer opaque fill or plate/icon
			const float TArea = std::max(T.Box.Area(), 1.f);
			for (const FTapeBox& B : Boxes)
			{
				if (B.Layer <= T.Layer || B.Alpha < 0.45f) continue;
				const FRect In = Intersect(T.Box, B.Box);
				if (In.Area() / TArea > 0.22f && In.W() > 6.f && In.H() > 6.f)
				{
					++Out.CoveredByUpper;
					Out.Issues.push_back("COVERED " + Ctx + " \"" + T.Text + "\" covered " + std::to_string(int(100.f * In.Area() / TArea))
						+ "% by layer " + std::to_string(B.Layer) + " " + (B.Kind == 'P' ? B.Name : "fill")
						+ " [" + std::to_string(int(B.Box.X0)) + "," + std::to_string(int(B.Box.Y0)) + ".." + std::to_string(int(B.Box.X1)) + "," + std::to_string(int(B.Box.Y1)) + "]");
					break;
				}
			}
		}
	}
}

static FTripMore GaragePages("garagepages", [](FTripCheck& Say)
{
	InitFonts();
	const bool bVerbose = std::getenv("GARAGE_AUDIT") != nullptr;

	// Use calm mode for deterministic resting layout positions (no drop/bounce mid-animation offsets).
	const bool bWasCalm = FGameSettings::Live.bCalm;
	FGameSettings::Live.bCalm = true;

	ARoadTrip* T = Say.Open(7);
	if (!T) { Say(false, "a road trip opens for garage pages test"); FGameSettings::Live.bCalm = bWasCalm; return; }
	APlayerController* PC = Say.World->GetFirstPlayerController();
	PC->GetLocalPlayer()->ViewportClient = NewObject<UGameViewportClient>(Say.World);
	ATripHud* Hud = Say.World->SpawnActor<ATripHud>();
	Hud->SetOwner(PC);
	const TSharedRef<SWidget> Screen = TripScreen(Hud);

	const auto PaintAt = [&](float W, float H, FSlateTape* Tape, bool bTick = true)
	{
		FSlateTape::On = Tape;
		if (Tape) Tape->Items.clear();
		const float Dpi = H / 1080.f;
		const FGeometry Geo = FGeometry::MakeRoot({ W / Dpi, H / Dpi }, FSlateLayoutTransform(Dpi));
		FSlateWindowElementList List;
		if (bTick) { FApp::Now_ += 1. / 60.; Screen->Tick(Geo, FApp::Now_, 1.f / 60.f); }
		Screen->OnPaint(FPaintArgs(), Geo, FSlateRect(0, 0, W, H), List, 0, FWidgetStyle(), true);
		FSlateTape::On = nullptr;
	};

	// =========================================================================
	// 1. FIRST-PAINT TIMING (< 2.0 ms) across all 3 states and all 16 pages
	// =========================================================================
	float WorstFirstMs = 0.f;
	std::string WorstFirstCtx;
	std::vector<std::string> SlowPages;
	{
		// Avoid polluting Sign::MeasureCache with (0,0) while FSlateTape::On is null.
		const TGuardValue<bool> NoCache(Sign::bMeasureCache, false);
		for (const EPlayerState St : { EPlayerState::Newcomer, EPlayerState::Middle, EPlayerState::AllOpen })
		{
			SetupState(St);
			T->News.RoundSeconds = 5.f;
			T->Pages.Open(*T, FTripPages::Routes);
			// Warm up one frame on Routes before timing TurnTo switches.
			PaintAt(1920.f, 1080.f, nullptr);
			for (int p = 0; p < FTripPages::Count; ++p)
			{
				const auto Page = FTripPages::EPage(p);
				if (!FTripPages::Exists(Page)) continue;
				// Advance clock > 0.5s so tab/next caches also get exercised on first paint of this page.
				FApp::Now_ += 0.6;
				T->Pages.TurnTo(Page);
				const FGeometry Geo = FGeometry::MakeRoot({ 1920.f, 1080.f }, FSlateLayoutTransform(1.f));
				FSlateWindowElementList List;
				Screen->Tick(Geo, FApp::Now_, 1.f / 60.f);
				const auto T0 = std::chrono::steady_clock::now();
				Screen->OnPaint(FPaintArgs(), Geo, FSlateRect(0, 0, 1920.f, 1080.f), List, 0, FWidgetStyle(), true);
				const float Ms = std::chrono::duration<float, std::milli>(std::chrono::steady_clock::now() - T0).count();
				if (Ms > WorstFirstMs) { WorstFirstMs = Ms; WorstFirstCtx = std::string(StateName(St)) + "/" + PageName(Page); }
				if (Ms >= 2.0f) SlowPages.push_back(std::string(StateName(St)) + "/" + PageName(Page) + "=" + std::to_string(Ms).substr(0, 5) + "ms");
				if (bVerbose) std::printf("FIRST_PAINT %s/%s: %.3f ms\n", StateName(St), PageName(Page), Ms);
			}
			T->Pages.bOpen = false;
		}
	}
	Say(WorstFirstMs < 2.0f, "every page first paint under 2 ms (worst: " + std::to_string(WorstFirstMs).substr(0, 5) + " ms on " + WorstFirstCtx + ")");
	for (const std::string& S : SlowPages) std::printf("  slow: %s\n", S.c_str());

	// =========================================================================
	// 2. LAYOUT, CUT-OFF, COVERED & < 18 PX TEXT AUDIT across 3 states x 4 resolutions x all pages & filters
	// =========================================================================
	FLayoutStats Totals;
	std::map<std::string, int> SmallByRes, CutoffScreenByRes, CutoffBoxByRes, OverlapByRes, CoveredByRes;
	std::map<std::string, std::string> UniqueSmallPatterns;
	std::set<std::string> UniqueIssues;

	for (const EPlayerState St : { EPlayerState::Newcomer, EPlayerState::Middle, EPlayerState::AllOpen })
	{
		SetupState(St);
		T->News.RoundSeconds = 5.f;
		for (const FRes& R : Resolutions)
		{
			T->Pages.Open(*T, FTripPages::Routes);
			for (int p = 0; p < FTripPages::Count; ++p)
			{
				const auto Page = FTripPages::EPage(p);
				if (!FTripPages::Exists(Page)) continue;
				const int Filters = FilterCount(Page);
				for (int f = 0; f < Filters; ++f)
				{
					T->Pages.TurnTo(Page);
					T->Pages.Filter = f;
					T->Pages.Selected = 0;
					T->Pages.FirstRow = 0;
					FApp::Now_ += 0.6;
					FSlateTape Tape;
					PaintAt(R.W, R.H, &Tape);

					const std::string Ctx = std::string(StateName(St)) + " " + R.Name + " " + PageName(Page) + "[" + FilterLabel(Page, f) + "]";
					FLayoutStats Local;
					AuditFrame(Tape, R.W, R.H, Ctx, Local, true);

					// Also test selecting the last item (and a locked/long-description item if any) on the right-hand side panel.
					const int N = T->Pages.Many();
					if (N > 1)
					{
						T->Pages.Selected = N - 1;
						FSlateTape TapeLast;
						PaintAt(R.W, R.H, &TapeLast);
						AuditFrame(TapeLast, R.W, R.H, Ctx + "#last", Local, true);
					}

					Totals.SmallCount += Local.SmallCount;
					Totals.CutoffScreen += Local.CutoffScreen;
					Totals.CutoffBox += Local.CutoffBox;
					Totals.TextOverlap += Local.TextOverlap;
					Totals.CoveredByUpper += Local.CoveredByUpper;
					if (Local.MinScreenPx < Totals.MinScreenPx) { Totals.MinScreenPx = Local.MinScreenPx; Totals.MinText = Local.MinText; }
					SmallByRes[R.Name] += Local.SmallCount;
					CutoffScreenByRes[R.Name] += Local.CutoffScreen;
					CutoffBoxByRes[R.Name] += Local.CutoffBox;
					OverlapByRes[R.Name] += Local.TextOverlap;
					CoveredByRes[R.Name] += Local.CoveredByUpper;
					for (const std::string& Iss : Local.Issues)
					{
						if (Iss.rfind("SMALL", 0) == 0)
						{
							const size_t Q = Iss.find('"');
							const std::string Key = std::string(R.Name) + " " + PageName(Page) + " " + (Q != std::string::npos ? Iss.substr(Q) : Iss);
							if (!UniqueSmallPatterns.count(Key)) UniqueSmallPatterns[Key] = Iss;
						}
						else UniqueIssues.insert(Iss);
					}
				}
			}
			// Also audit Vacation in active map/prize/inn/shop/meet/done phases on AllOpen.
			if (St == EPlayerState::AllOpen)
			{
				for (const TripVacation::EPhase Ph : { TripVacation::EPhase::Way, TripVacation::EPhase::Prize, TripVacation::EPhase::Inn, TripVacation::EPhase::Shop, TripVacation::EPhase::Meet, TripVacation::EPhase::Done })
				{
					bool bFound = false;
					for (int Seed = 1; Seed < 40 && !bFound; ++Seed)
					{
						TripVacation::Begin("LongWeekend", Seed);
						FRandomStream Dice(Seed);
						for (int step = 0; step < 20 && TripVacation::IsOn(); ++step)
						{
							if (TripVacation::Phase() == Ph && (Ph == TripVacation::EPhase::Way || step > 0)) { bFound = true; break; }
							const bool bWay = TripVacation::Phase() == TripVacation::EPhase::Way;
							TripVacation::Choose(*T, Dice.RandHelper(std::max(1, int(TripVacation::Choices()))));
							if (bWay && !FTripBook::Get().Loan.Dare.IsNone())
							{
								FTripDare D; TripVacation::Make(FTripBook::Get().Loan.Dare, D); D.Name = FTripBook::Get().Loan.Dare;
								TripVacation::Arrive(*T, D, true);
							}
							TripDares::Want(NAME_None);
						}
					}
					if (!bFound) continue;
					T->Pages.TurnTo(FTripPages::Vacation);
					FSlateTape Tape;
					PaintAt(R.W, R.H, &Tape);
					FLayoutStats Local;
					const std::string Ctx = std::string("all_open ") + R.Name + " Vacation[phase=" + std::to_string(int(Ph)) + "]";
					AuditFrame(Tape, R.W, R.H, Ctx, Local, true);
					Totals.SmallCount += Local.SmallCount; Totals.CutoffScreen += Local.CutoffScreen;
					Totals.CutoffBox += Local.CutoffBox; Totals.TextOverlap += Local.TextOverlap; Totals.CoveredByUpper += Local.CoveredByUpper;
					SmallByRes[R.Name] += Local.SmallCount; CutoffScreenByRes[R.Name] += Local.CutoffScreen;
					CutoffBoxByRes[R.Name] += Local.CutoffBox; OverlapByRes[R.Name] += Local.TextOverlap; CoveredByRes[R.Name] += Local.CoveredByUpper;
					for (const std::string& Iss : Local.Issues)
					{
						if (Iss.rfind("SMALL", 0) == 0)
						{
							const size_t Q = Iss.find('"');
							const std::string Key = std::string(R.Name) + " VacationPh" + std::to_string(int(Ph)) + " " + (Q != std::string::npos ? Iss.substr(Q) : Iss);
							if (!UniqueSmallPatterns.count(Key)) UniqueSmallPatterns[Key] = Iss;
						}
						else UniqueIssues.insert(Iss);
					}
				}
				TripVacation::GoHome();
				T->bGivesUp = T->bStopping = false;
			}
			T->Pages.bOpen = false;
		}
	}

	std::printf("---- layout summary by resolution ----\n");
	for (const FRes& R : Resolutions)
		std::printf("  %-10s small(<18px)=%4d  offscreen=%3d  box_overflow=%3d  text_overlap=%3d  covered=%3d\n",
			R.Name, SmallByRes[R.Name], CutoffScreenByRes[R.Name], CutoffBoxByRes[R.Name], OverlapByRes[R.Name], CoveredByRes[R.Name]);
	std::printf("  smallest text: %.2f px (%s)\n", Totals.MinScreenPx, Totals.MinText.c_str());

	if (bVerbose)
	{
		std::printf("---- unique non-size layout issues (%zu) ----\n", UniqueIssues.size());
		for (const std::string& S : UniqueIssues) std::printf("  %s\n", S.c_str());
		for (const FRes& R : Resolutions)
		{
			std::vector<std::string> ResSmall;
			const std::string Pref = std::string(R.Name) + " ";
			for (const auto& [K, V] : UniqueSmallPatterns) if (K.rfind(Pref, 0) == 0) ResSmall.push_back(V);
			std::printf("---- unique <18px on %s (%zu) ----\n", R.Name, ResSmall.size());
			const int Cap = std::string(R.Name) == "1280x720" ? 80 : 120;
			for (int i = 0; i < int(ResSmall.size()) && i < Cap; ++i) std::printf("  %s\n", ResSmall[i].c_str());
		}
	}

	Say(Totals.CutoffScreen == 0, "no text cut off at screen edge (" + std::to_string(Totals.CutoffScreen) + " hits)");
	Say(Totals.CutoffBox == 0, "no text overflows its plate/box (" + std::to_string(Totals.CutoffBox) + " hits)");
	Say(Totals.TextOverlap == 0, "no text overlaps another text (" + std::to_string(Totals.TextOverlap) + " hits)");
	Say(Totals.CoveredByUpper == 0, "no text covered by higher-layer element (" + std::to_string(Totals.CoveredByUpper) + " hits)");
	const int SmallFullHD = SmallByRes["1920x1080"] + SmallByRes["2560x1080"];
	Say(SmallFullHD == 0, "no text smaller than 18 screen pixels at 1920x1080 and 2560x1080 (" + std::to_string(SmallFullHD) + " hits; scaled 1440x1080=" + std::to_string(SmallByRes["1440x1080"]) + ", 1280x720=" + std::to_string(SmallByRes["1280x720"]) + ", min " + std::to_string(Totals.MinScreenPx).substr(0, 5) + " px)");

	// =========================================================================
	// 3. NAVIGATION & INPUT AUDIT: arrows, gamepad, mouse (with scroll), Escape
	// =========================================================================
	int ArrowFail = 0, PadFail = 0, MouseFail = 0, EscFail = 0, FilterFail = 0;
	std::vector<std::string> NavIssues;

	for (const EPlayerState St : { EPlayerState::Newcomer, EPlayerState::Middle, EPlayerState::AllOpen })
	{
		SetupState(St);
		T->News.RoundSeconds = 5.f;
		for (const FRes& R : Resolutions)
		{
			T->Pages.Open(*T, FTripPages::Routes);
			for (int p = 0; p < FTripPages::Count; ++p)
			{
				const auto Page = FTripPages::EPage(p);
				if (!FTripPages::Exists(Page)) continue;

				// Check Escape closes every page (both locked and unlocked).
				T->Pages.Open(*T, Page);
				PaintAt(R.W, R.H, nullptr);
				T->Pages.Press(*T, EKeys::Escape);
				if (T->Pages.IsOpen()) { ++EscFail; NavIssues.push_back(std::string("ESC_FAIL ") + StateName(St) + " " + R.Name + " " + PageName(Page)); }

				// Check Gamepad B closes every page.
				T->Pages.Open(*T, Page);
				PaintAt(R.W, R.H, nullptr);
				T->Pages.Press(*T, EKeys::Gamepad_FaceButton_Right);
				if (T->Pages.IsOpen()) { ++PadFail; NavIssues.push_back(std::string("PAD_B_FAIL ") + StateName(St) + " " + R.Name + " " + PageName(Page)); }

				// Re-open for navigation tests.
				T->Pages.Open(*T, Page);
				PaintAt(R.W, R.H, nullptr);
				FTripGoal LockHow; FString LockWhat;
				if (FTripPages::IsLocked(Page, LockHow, LockWhat)) continue;

				const int Filters = FilterCount(Page);
				// Verify F and Gamepad X cycle filters and reset scroll cleanly.
				if (Filters > 1)
				{
					T->Pages.FirstRow = 5;
					const int WasF = T->Pages.Filter;
					T->Pages.Press(*T, EKeys::F);
					if (T->Pages.Filter != (WasF + 1) % Filters) { ++FilterFail; NavIssues.push_back(std::string("F_FILTER ") + StateName(St) + " " + PageName(Page)); }
					if (T->Pages.FirstRow != 0) { ++FilterFail; NavIssues.push_back(std::string("F_FIRSTROW_STALE ") + StateName(St) + " " + PageName(Page) + " FirstRow=" + std::to_string(T->Pages.FirstRow)); }
					T->Pages.Press(*T, EKeys::Gamepad_FaceButton_Left);
					if (T->Pages.Filter != (WasF + 2) % Filters) { ++FilterFail; NavIssues.push_back(std::string("PAD_X_FILTER ") + StateName(St) + " " + PageName(Page)); }
				}

				for (int f = 0; f < Filters; ++f)
				{
					T->Pages.TurnTo(Page);
					T->Pages.Filter = f;
					T->Pages.Selected = 0;
					T->Pages.FirstRow = 0;
					PaintAt(R.W, R.H, nullptr);
					const int N = T->Pages.Many();
					if (N <= 0) continue;

					// 3a. Arrows reach every tile 0..N-1
					std::set<int> SeenRight, SeenLeft, SeenPad;
					T->Pages.Selected = 0; SeenRight.insert(0);
					for (int k = 0; k < N; ++k) { T->Pages.Press(*T, EKeys::Right); SeenRight.insert(T->Pages.Selected); }
					T->Pages.Selected = 0; SeenLeft.insert(0);
					for (int k = 0; k < N; ++k) { T->Pages.Press(*T, EKeys::Left); SeenLeft.insert(T->Pages.Selected); }
					T->Pages.Selected = 0; SeenPad.insert(0);
					for (int k = 0; k < N; ++k) { T->Pages.Press(*T, EKeys::Gamepad_DPad_Right); SeenPad.insert(T->Pages.Selected); }

					// Vertical arrows (Down to bottom row, Up back to top row)
					T->Pages.Selected = 0;
					int LastSel = 0;
					for (int k = 0; k < N + 2; ++k) { T->Pages.Press(*T, EKeys::Down); LastSel = std::max(LastSel, int(T->Pages.Selected)); }
					const int Wide = T->Pages.Columns();
					const bool bBottomRowReached = LastSel >= ((N - 1) / std::max(Wide, 1)) * std::max(Wide, 1);
					for (int k = 0; k < N + 2; ++k) T->Pages.Press(*T, EKeys::Up);
					const bool bTopRowReached = T->Pages.Selected < std::max(Wide, 1);

					if (int(SeenRight.size()) != N || int(SeenLeft.size()) != N || !bBottomRowReached || !bTopRowReached)
					{
						++ArrowFail;
						NavIssues.push_back(std::string("ARROW ") + StateName(St) + " " + R.Name + " " + PageName(Page) + "[" + FilterLabel(Page, f)
							+ "] N=" + std::to_string(N) + " right=" + std::to_string(SeenRight.size()) + " left=" + std::to_string(SeenLeft.size())
							+ " bottom=" + (bBottomRowReached ? "ok" : "NO") + " top=" + (bTopRowReached ? "ok" : "NO"));
					}
					if (int(SeenPad.size()) != N)
					{
						++PadFail;
						NavIssues.push_back(std::string("PAD ") + StateName(St) + " " + R.Name + " " + PageName(Page) + "[" + FilterLabel(Page, f) + "]");
					}

					// 3b. Mouse (with scroll wheel) reaches every tile 0..N-1!
					// Reset to top, sweep visible Spots, then MouseScrollDown until we stop revealing new tiles.
					T->Pages.Selected = 0; T->Pages.FirstRow = 0;
					PaintAt(R.W, R.H, nullptr);
					std::set<int> SeenMouse;
					const int MaxScroll = (N + std::max(Wide, 1) - 1) / std::max(Wide, 1) + 4;
					for (int scroll = 0; scroll < MaxScroll; ++scroll)
					{
						for (int i = 0; i < N; ++i)
						{
							if (SeenMouse.count(i)) continue;
							const FName Id(*FString::Printf(TEXT("Tile%d"), i));
							const FVector2f Mid = T->Pages.Spots.MiddleOf(Id);
							if (Mid.X < 0.f || Mid.Y < 0.f) continue;
							// Must lie inside physical screen bounds after Smaller and DPI scaling.
							const float Dpi = R.H / 1080.f;
							const FVector2f Scr = Mid * T->Pages.Smaller;
							const FVector2f Phys = Scr * Dpi;
							if (Phys.X < 0.f || Phys.X > R.W || Phys.Y < 0.f || Phys.Y > R.H) continue;
							T->Pages.MouseMoved(*T, Scr);
							if (T->Pages.Selected == i) SeenMouse.insert(i);
						}
						if (int(SeenMouse.size()) == N) break;
						const int WasRow = T->Pages.FirstRow, WasSel = T->Pages.Selected;
						T->Pages.Press(*T, EKeys::MouseScrollDown);
						PaintAt(R.W, R.H, nullptr);
						if (T->Pages.FirstRow == WasRow && T->Pages.Selected == WasSel) break;
					}
					if (int(SeenMouse.size()) != N)
					{
						++MouseFail;
						std::string Missing;
						for (int i = 0; i < N && Missing.size() < 40; ++i) if (!SeenMouse.count(i)) Missing += std::to_string(i) + ",";
						NavIssues.push_back(std::string("MOUSE ") + StateName(St) + " " + R.Name + " " + PageName(Page) + "[" + FilterLabel(Page, f)
							+ "] reached " + std::to_string(SeenMouse.size()) + "/" + std::to_string(N) + " missing=" + Missing);
					}
				}
			}
			// Also check Shoulder buttons (LB/RB) cycle through all existing pages.
			T->Pages.Open(*T, FTripPages::Routes);
			std::set<int> SeenPages;
			SeenPages.insert(int(T->Pages.Page));
			for (int k = 0; k < FTripPages::Count + 2; ++k) { T->Pages.Press(*T, EKeys::Gamepad_RightShoulder); SeenPages.insert(int(T->Pages.Page)); }
			int ExpectedPages = 0;
			for (int p = 0; p < FTripPages::Count; ++p) ExpectedPages += FTripPages::Exists(FTripPages::EPage(p));
			if (int(SeenPages.size()) != ExpectedPages)
			{
				++PadFail;
				NavIssues.push_back(std::string("PAD_RB ") + StateName(St) + " " + R.Name + " reached " + std::to_string(SeenPages.size()) + "/" + std::to_string(ExpectedPages));
			}
			T->Pages.bOpen = false;
		}
	}

	// Also check Escape on the waiting screen (saved trip).
	{
		SetupState(EPlayerState::Middle);
		T->News.RoundSeconds = 120.f;
		FTripSave::Keep(*T);
		T->News.RoundSeconds = 0.f;
		T->Pages.Open(*T, FTripPages::Routes);
		Say(T->Pages.bWaiting, "saved trip opens waiting screen");
		PaintAt(1920.f, 1080.f, nullptr);
		T->Pages.Press(*T, EKeys::Escape);
		if (T->Pages.IsOpen()) { ++EscFail; NavIssues.push_back("ESC_FAIL waiting_screen (Leave() did not clear bOpen)"); }
		T->Pages.bOpen = T->Pages.bWaiting = false;
		T->bStopping = false;
		FTripSave::Forget();
	}

	if (!NavIssues.empty())
	{
		std::printf("---- navigation / input issues (%zu) ----\n", NavIssues.size());
		std::set<std::string> UniqueNav(NavIssues.begin(), NavIssues.end());
		int Shown = 0;
		for (const std::string& S : UniqueNav) { if (++Shown <= 100) std::printf("  %s\n", S.c_str()); }
	}

	Say(ArrowFail == 0, "arrows reach every tile on every page/filter/res (" + std::to_string(ArrowFail) + " failures)");
	Say(PadFail == 0, "gamepad reaches every tile and page (" + std::to_string(PadFail) + " failures)");
	Say(MouseFail == 0, "mouse (+ scroll) reaches every tile on every page/filter/res (" + std::to_string(MouseFail) + " failures)");
	Say(FilterFail == 0, "filter toggle works and resets scroll (" + std::to_string(FilterFail) + " failures)");
	Say(EscFail == 0, "Escape closes every garage page including waiting screen (" + std::to_string(EscFail) + " failures)");

	FGameSettings::Live.bCalm = bWasCalm;
	TripVacation::GoHome();
});
