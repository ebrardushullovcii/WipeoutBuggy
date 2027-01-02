#pragma once
// The island in the browser: a picture of the real one, and on it everybody as pictures taken in Unreal from the same angle, from back to front.
// It has the same camera as the game (TideLens.h), so a place on the board is where it is there.
#include "TideBoard.h"
#include "TideLens.h"
#include "TideShape.h"
#include "TunePanel.h"
#include <emscripten.h>
#include <string>
#include <unordered_map>
#include <vector>

/** Where a picture lies around the feet of what it shows, in the menus' units in the middle of the island. */
EM_JS(int, js_pic, (const char* Name, float* To), { const S = Module.pic(UTF8ToString(Name)); if (!S) return 0; for (let I = 0; I < 4; ++I) HEAPF32[(To >> 2) + I] = S[I]; return 1; });

/** Whether there's a picture of this island. */
EM_JS(int, js_isle, (int Island), { return Module.isle('isle' + Island + '-play') ? 1 : 0; });

struct FTideScene : FTideEye
{
	Tide::Lens Lens = Tide::Lens::Frame(false);
	double Middle = Lens.Scale(Lens.Project(Lens.Under(0, 0)).Deep);
	float Wide = 1920;
	static inline bool bReal = true, bDesk = true;

	/** How high the island is, in cm, as in TideLand.cpp but without its small bumps: one value for every few units of the board. */
	struct FHills
	{
		static constexpr int Cell = 8, Wide = 241, Deep = 136;
		int Map = -1;
		Tide::Shape Form;
		std::vector<float> High;
		static float Smooth(float A, float B, float X) { X = std::clamp((X - A) / (B - A), 0.f, 1.f); return X * X * (3 - 2 * X); }
		float Work(Tide::Point P) const
		{
			constexpr float M = Tide::Shape::Metre, Half = 4.3f, Cut = .89f;
			float Road = 1e6f, Along = 0, Pool = 1e6f, In = Tide::Inland(Map, P) * M; int Way = 0;
			for (size_t W = 0; W < Form.Roads.size(); ++W)
			{
				const Tide::Trail& R = Form.Roads[W];
				for (size_t I = 1; I < R.Nodes.size(); ++I)
				{
					const Tide::Point A = R.Nodes[I - 1], D = R.Nodes[I] - A, E = P - A;
					const float L = std::max(D.X * D.X + D.Y * D.Y, .01f), T = std::clamp((D.X * E.X + D.Y * E.Y) / L, 0.f, 1.f), Far = std::hypot(E.X - D.X * T, E.Y - D.Y * T) * M;
					if (Far < Road) { Road = Far; Way = int(W); Along = (R.Lengths[I - 1] + std::sqrt(L) * T) * M; }
				}
				In = std::max(In, 13 - Tide::Distance(P, R.Nodes.back()) * M);
			}
			for (const Tide::Pool& W : Tide::Islands[Map].Pools) Pool = std::min(Pool, (Tide::Distance(P, W.At) - W.Radius) * M);
			const bool bOver = Road < 30 && Form.BridgeAt(Way, Along);
			if (bOver && Road < Half + 1) return (Form.ClimbAt(Way, Along) - Cut + .05f) * 100;
			float Up = In > -6 ? Form.Land(P) * Smooth(-4.2f, -.4f, In) : 0;
			if (Pool < 4) Up = Up * Smooth(-.4f, 2.6f, Pool) - 1.5f * Smooth(1.1f, -1.1f, Pool);
			if (Road < Half + 5 && !bOver) Up = FMath::Lerp(Form.Way(P), Up, Smooth(Half + 1.2f, Half + 5, Road)) - Cut * Smooth(Half + 1.5f, Half - .2f, Road);
			return Up * 100;
		}
		float At(Tide::Point P)
		{
			const int Is = FTideBoard::Live ? FTideBoard::Live->Game.Map : 0;
			if (Is != Map)
			{
				Map = Is; Form = {}; Form.Lay(Map); High.resize(Wide * Deep);
				for (int Y = 0; Y < Deep; ++Y) for (int X = 0; X < Wide; ++X) High[Y * Wide + X] = Work({ float(X * Cell), float(Y * Cell) });
			}
			const float X = std::clamp(P.X / Cell, 0.f, Wide - 1.01f), Y = std::clamp(P.Y / Cell, 0.f, Deep - 1.01f); const int I = int(X), J = int(Y); const float* H = &High[J * Wide + I];
			return FMath::Lerp(FMath::Lerp(H[0], H[1], X - I), FMath::Lerp(H[Wide], H[Wide + 1], X - I), Y - J);
		}
	};
	mutable FHills Hills;
	mutable float Drop = 0;

	virtual FVector2f Spot(Tide::Point At, float Up = 0) const override { const auto S = Lens.Project(At, Up + Hills.At(At)); return FVector2f(float(S.X) + Wide * .5f, float(S.Y) + 540 + Drop); }
	virtual Tide::Point Under(FVector2f At) const override
	{
		// Down from above the highest hill until the ground is there, then halves of that step.
		const double X = At.X - Wide * .5f, Y = At.Y - 540 - Drop; double Above = 4000, Below = -400;
		const auto In = [&](double Z) { return Hills.At(Lens.Under(X, Y, Z)) >= Z; };
		for (double Z = Above; Z > -400; Z -= 200) { if (In(Z)) { Below = Z; break; } Above = Z; }
		for (int I = 0; I < 8; ++I) { const double Z = (Above + Below) * .5; (In(Z) ? Below : Above) = Z; }
		return Lens.Under(X, Y, Below);
	}
	/** A place on a level sheet this high, so that circles stay round beside a cliff. */
	FVector2f Flat(Tide::Point At, float Up) const { const auto S = Lens.Project(At, Up); return FVector2f(float(S.X) + Wide * .5f, float(S.Y) + 540 + Drop); }
	/** How big things are there. */
	float Big(Tide::Point At) const { return float(Lens.Scale(Lens.Project(At, Hills.At(At)).Deep) / Middle); }

	struct FPic { bool bHas = false; float At[4] = {}; };
	const FPic& Pic(const std::string& Name) const
	{
		static std::unordered_map<std::string, FPic> Known;
		const auto [It, bNew] = Known.try_emplace(Name);
		if (bNew) It->second.bHas = js_pic(Name.c_str(), It->second.At) != 0;
		return It->second;
	}
	/** Puts a picture with its feet on this place. Tall stretches it upwards. */
	bool Stand(const Sign::FPainter& P, const std::string& Name, Tide::Point At, const FLinearColor& Tint = FLinearColor::White, float Size = 1, float Tall = 1, float Turn = 0, float Up = 0) const
	{
		const FPic& X = Pic(Name);
		if (!X.bHas) return false;
		const float K = Big(At) * Size;
		const FVector2f C = Spot(At, Up);
		P.Image(FString(UTF8_TO_TCHAR(Name.c_str())), C + FVector2f(X.At[0], X.At[1] * Tall) * K, FVector2f(X.At[2], X.At[3] * Tall) * K, Tint, Turn);
		return true;
	}
	/** A circle on the ground. */
	TArray<FVector2f> Round(Tide::Point C, float R, float From = 0, float Until = 2 * PI, float Up = 0) const
	{
		TArray<FVector2f> Rim;
		for (int I = 0; I <= 40; ++I) { const float A = From + (Until - From) * I / 40; Rim.Add(Flat({ C.X + FMath::Cos(A) * R, C.Y + FMath::Sin(A) * R }, Hills.At(C) + Up)); }
		return Rim;
	}
	void Disc(const Sign::FPainter& P, Tide::Point C, float R, const FLinearColor& Color, float Alpha) const
	{
		const TArray<FVector2f> Rim = Round(C, R);
		P.Shape(Rim, Color.CopyWithNewOpacity(Alpha)); P.Line(Rim, Color.CopyWithNewOpacity(FMath::Min(Alpha * 3, .9f)), 3);
	}
	std::string Of(const Tide::Structure& T) const { return T.Star >= 0 ? "h" + std::to_string(T.Star) : T.Merge >= 0 && Pic("m" + std::to_string(T.Merge)).bHas ? "m" + std::to_string(T.Merge) : Of(T.Type, T.A, T.B); }
	/** The upgrades there are pictures of are 0, 3 and 6. */
	static std::string Of(int Type, int A, int B)
	{
		const int Top = FMath::Max(A, B), Has = Top < 2 ? 0 : Top < 5 ? 3 : 6;
		return "t" + std::to_string(Type) + "-" + (A >= B ? std::to_string(Has) + "0" : "0" + std::to_string(Has));
	}

	/** The picture of a surfer without the step: who, in which clothes, and running where. */
	static std::string Look(const Tide::Match& G, const Tide::Unit& U)
	{
		const Tide::Trail& Road = G.Roads[U.Way];
		const Tide::Point To = Road.At(FMath::Min(U.Along + 14.f, Road.Length)), Was = Road.At(FMath::Max(U.Along - 14.f, 0.f));
		const int Way = (FMath::RoundToInt(FMath::Atan2(To.Y - Was.Y, To.X - Was.X) / (PI / 4)) + 8) % 8;
		static const char* Clothes[] = { "r", "s", "u" };
		const bool bCrowd = U.Type == Tide::Surfer || U.Type == Tide::Kid;
		return std::string(bCrowd ? Clothes[(U.Id * 2654435761u >> 16) % 3] : "r") + std::to_string(U.Type) + "-" + std::to_string(Way);
	}
	/** Where the top of a surfer is, for the bar above. */
	FVector2f Top(const Tide::Match& G, const Tide::Unit& U) const
	{
		const std::string Name = Look(G, U);
		const FPic& X = Pic(Name).bHas ? Pic(Name) : Pic(Name + "-0");
		return X.bHas ? Spot(U.Pos) + FVector2f(0, FMath::Min(X.At[1] * Big(U.Pos) - 2, -50.f)) : Spot(U.Pos, 620);
	}

	void Rider(const Sign::FPainter& Sheet, const Tide::Match& G, const Tide::Unit& U) const
	{
		using namespace Sign;
		const float T = G.Time, K = Big(U.Pos), Half = Tide::Width(U.Type) * .5f;
		if (U.Under > 0)
		{
			const FVector2f At = Spot(U.Pos);
			Sheet.Line(Round(U.Pos, 26 + 3 * FMath::Sin(T * 6)), Foam, 5);
			Sheet.Shape({ At + FVector2f(-24, 8), At + FVector2f(10, -44), At + FVector2f(24, 8) }, Ink); Sheet.Shape({ At + FVector2f(-15, 4), At + FVector2f(8, -32), At + FVector2f(17, 4) }, Hex(0x6E8CA6));
			return;
		}
		const FPainter P = Sheet.Faded(U.Unseen() ? .45f : U.Down > 0 ? .75f : 1.f);
		if (U.Side > 0) P.Line(Round(U.Pos, Half * .8f), Hex(0x8BE36B), 6);
		else if (U.Hot > 0 || U.Wet > 0 || U.Slow > 0) P.Line(Round(U.Pos, Half * .7f), U.Hot > 0 ? Red : U.Slow > 0 ? Foam : WaterLight, 4);
		if (U.Soft > 0) P.Line(Round(U.Pos, Half + 4 * FMath::Sin(T * 16)), Mustard, 6);
		const std::string Name = Look(G, U);
		// Four pictures for two steps. Bosses have two.
		const float Step = U.Along / (U.Boss() ? 90.f : 52.f) + U.Id * .37f;
		const bool bStill = U.Held > 0 || U.Down > 0;
		const int Many = Pic(Name).bHas ? 1 : Pic(Name + "-2").bHas ? 4 : 2, Nr = bStill ? 0 : int(FMath::Frac(Step) * Many) % Many;
		const FLinearColor Tint = U.Flash > 0 ? FLinearColor(2, 1.5f, 1.3f) : U.Hot > 0 ? FLinearColor(1, .72f, .62f) : U.Held > 0 && U.Iced ? FLinearColor(.65f, .85f, 1) : FLinearColor::White;
		Stand(P, Many > 1 ? Name + "-" + std::to_string(Nr) : Name, U.Pos, Tint, 1 + FMath::Max(U.Flash, 0.f) * .25f, 1, U.Down > 0 ? 80.f : 0.f);
		if (U.Floats)
		{
			// The near half of the swim ring.
			const float R = Half * .36f;
			P.Line(Round(U.Pos, R, 0, PI, 260), Ink, 10 * K); P.Line(Round(U.Pos, R, 0, PI, 260), Cream, 7 * K);
			for (int I = 0; I < 3; ++I) P.Line(Round(U.Pos, R, PI * (I * .36f + .06f), PI * (I * .36f + .2f), 260), Red, 7 * K);
		}
		const FVector2f Head = Spot(U.Pos, U.Boss() ? 1100 : 620);
		if (U.Unseen()) { P.Fill(Head + FVector2f(-20, 4), { 40, 32 }, Ink, 5); P.Fill(Head + FVector2f(-16, 8), { 32, 24 }, Hex(0xC98F4E), 3); }
		if (U.Held > 0) for (int J = 0; J < 3; ++J) { const float A = T * 5 + J * 2.094f; P.Star(Head + FVector2f(FMath::Cos(A) * 20, 8 + FMath::Sin(A) * 7), 7, Mustard, A * 50); }
	}

	/** Everything that isn't written: the island, the rings on it, and everybody. */
	void Draw(SMenuScreens& M, const Sign::FPainter& P)
	{
		using namespace Sign;
		FTideBoard& B = *M.Defense;
		Wide = M.W;
		const Tide::Match& G = B.Game;
		// Without its picture an island is still the flat board.
		const bool bHere = bReal && js_isle(B.bSetup ? B.Island : G.Map);
		FTideBoard::Eye = bHere ? this : nullptr; FTideBoard::bThrough = bHere;
		struct FDesk { ~FDesk() { if (bDesk && !FTideBoard::bTouch) FTideBoard::bThrough = false; } } Desk; // with a mouse the page looks like the game itself: towers along the bottom
		if (!bHere) return;
		Drop = 0;
		if (!B.bSetup) for (const auto& Q : Tide::Islands[G.Map].Squares) Drop = FMath::Max(Drop, FMath::Min(64.f, float(148. - (Lens.Project(Q.At, Hills.At(Q.At)).Y + 540.))));
		P.Fill({ 0, 0 }, { M.W, 1080 }, Hex(0x2B66A8));
		P.Image(FString::Printf(TEXT("isle%d-%s"), B.bSetup ? B.Island : G.Map, B.bSetup ? TEXT("pick") : TEXT("play")), { Wide * .5f - 1170, Drop }, { 2340, 1080 });
		if (B.bSetup) return;
		const Tide::Point C = B.Aimed();
		const bool bPlaces = B.Tool >= 0 && !G.Finished() && C.X >= 64 && C.X < 1430 && C.Y > 116 && C.Y < 969, bYes = bPlaces && G.Ground(C) == Tide::Site::Clear;
		for (int I = 0; I < int(Tide::Islands[G.Map].Squares.size()); ++I) { const auto& Q = Tide::Islands[G.Map].Squares[I]; if (!G.More.Pads.empty() && std::none_of(G.More.Pads.begin(), G.More.Pads.end(), [&Q](Tide::Point A) { return Tide::Distance(A, Q.At) < 1; })) continue; Disc(P, Q.At, 44, FTideBoard::Tint(Q.Kind), G.Free(I) ? .55f : .3f); }
		// The places of a puzzle shine until a tower stands there.
		for (const Tide::Point A : G.More.Pads) { const bool bFree = G.Ground(A) == Tide::Site::Clear; Disc(P, A, 52 + (bFree ? 5 * FMath::Sin(G.Time * 3) : 0), FLinearColor(.02f, .9f, .8f), bFree ? .85f : .25f); if (bFree) Disc(P, A, 34, FLinearColor(1, .97f, .85f), .9f); }
		if (bPlaces)
		{
			const FLinearColor Color = bYes ? FLinearColor(.05f, .8f, .75f) : FLinearColor(1, .1f, .03f);
			Disc(P, C, B.Tool < Tide::Kinds ? Tide::Kits[B.Tool].Reach : Tide::Cast[B.Tool - Tide::Kinds].Reach, Color, .24f); Disc(P, C, 44, Color, .4f);
		}
		else if (G.Valid(B.Selected)) { Disc(P, G.Towers[B.Selected].Pos, G.Towers[B.Selected].Reach(), FLinearColor(1, .8f, .35f), .2f); Disc(P, G.Towers[B.Selected].Pos, 46, FLinearColor(1, .9f, .6f), .3f); }
		if (B.bStick && B.Tool < 0) Disc(P, C, 34, FLinearColor(1, .95f, .8f), .5f);
		const int Dry = G.Dry();
		if (Dry >= 0) for (int N = 0; N < int(G.Roads.size()); ++N) if (N != Dry)
		{
			// The sea stands on the roads that aren't used.
			TArray<FVector2f> Path; for (float S = 0; S < G.Roads[N].Length + 19; S += 20) Path.Add(Spot(G.Roads[N].At(FMath::Min(S, G.Roads[N].Length))));
			Ribbon(P, Path, 66, Hex(0x2FA9C4, .55f));
		}
		B.Things(P);
		// Shots and blasts under everybody, or a busy wave hides the towers they come from. A merged tower stands on a disc of its own colour.
		B.Flying(P, true, false);
		for (const auto& A : G.Towers) if (A.Merge >= 0) { Disc(P, A.Pos, 62, FTideBoard::Shade(A.Merge), .5f); }
		struct FOne { float Y; int Kind, Index; };
		std::vector<FOne> All;
		for (int I = 0; I < G.Tanks(); ++I) All.push_back({ G.Roads[I].Nodes.back().Y, 0, I });
		for (int I = 0; I < int(G.Towers.size()); ++I) All.push_back({ G.Towers[I].Pos.Y, 1, I });
		for (int I = 0; I < int(G.Pack.size()); ++I) All.push_back({ G.Pack[I].Pos.Y, 2, I });
		if (bPlaces) All.push_back({ C.Y, 3, 0 });
		std::stable_sort(All.begin(), All.end(), [](const FOne& A, const FOne& Z) { return A.Y < Z.Y; });
		for (const FOne& X : All) switch (X.Kind)
		{
		case 0: Stand(P, G.Filled(X.Index) * 3 > 2 ? "tank0" : G.Filled(X.Index) * 3 > 1 ? "tank1" : "tank2", G.Roads[X.Index].Nodes.back()); break;
		case 1:
		{
			const Tide::Structure& A = G.Towers[X.Index];
			if (A.Hurry > 0) P.Line(Round(A.Pos, 45 + 3 * FMath::Sin(G.Time * 14)), Mustard, 6);
			if (A.Loud > 0) P.Line(Round(A.Pos, 54 + 3 * FMath::Sin(G.Time * 11)), Purple, 5);
			const float Kick = FMath::Max(A.Kick, 0.f);
			if (!Stand(P, Of(A), A.Pos, A.Asleep > 0 ? FLinearColor(.4f, .44f, .6f) : FLinearColor::White, A.Merge >= 0 ? 1.18f : 1.f, 1 + Kick * .3f + .008f * FMath::Sin(G.Time * 3 + X.Index))) P.Circle(Spot(A.Pos), 30, Mustard, 4, Ink);
			break;
		}
		case 2: Rider(P, G, G.Pack[X.Index]); break;
		case 3: Stand(P, B.Tool < Tide::Kinds ? Of(B.Tool, 0, 0) : "h" + std::to_string(B.Tool - Tide::Kinds), C, bYes ? FLinearColor(1, 1, 1, .75f) : FLinearColor(1, .45f, .4f, .75f)); break;
		}
		B.Flying(P, false, true);
	}

	/** What's written over it, the same as ATideWorld does. */
	virtual void Over(const FTideBoard& B, const Sign::FPainter& P) const override
	{
		using namespace Sign;
		TGuardValue<bool> Through(FTideBoard::bThrough, true);
		const Tide::Match& G = B.Game;
		for (int I = 0; I < G.Tanks(); ++I) P.Bar(Spot(G.Roads[I].Nodes.back()) + FVector2f(-59, 30), { 118, 18 }, G.Filled(I), Green);
		B.Tags(P);
		// In a thick wave the bars would hide everybody, so only the toughest keep theirs, as in the real level.
		TArray<const Tide::Unit*> Hurt;
		for (const auto& U : G.Pack) if (!U.Boss() && U.Under <= 0 && U.Down <= 0 && U.Health < U.Max) Hurt.Add(&U);
		Hurt.StableSort([](const Tide::Unit& A, const Tide::Unit& B) { return A.Max > B.Max; });
		for (int I = 0; I < Hurt.Num() && I < 8; ++I)
		{
			const Tide::Unit& U = *Hurt[I];
			const FVector2f At = Top(G, U);
			const float Wide_ = FMath::Clamp(Tide::Width(U.Type) * .5f, 26.f, 60.f);
			P.Bar(At - FVector2f(Wide_ * .5f, 4), { Wide_, 6 }, U.Health / U.Max, U.Slow > 0 ? WaterLight : Green, 3, false);
		}
	}
};
static FTideScene Scene;
static FTunePageMaker TideScenePage(TEXT("Browser"), 60, [](FTunePage& P, UTunePanel&)
{
	P.Switch(TEXT("The real island and not the flat board"), "TideReal", [] { return FTideScene::bReal; }, [](bool b) { FTideScene::bReal = b; }).Starts(1);
	P.Switch(TEXT("Everything where the game itself has it"), "TideDesk", [] { return FTideScene::bDesk; }, [](bool b) { FTideScene::bDesk = b; }).Starts(1);
});
