// -MenuTest=tideshow in /Game/Maps/Tide: tower defense in motion, as somebody would play it. -TidePart=1 a small early wave, 2 a thick late one, 3 a boss. Pictures only: 4 every tower, step and merge side by side, 5 what every boss is up to, 6 a whole game wave by wave, 7 what legends and merged towers do in a crowd.
// With -MenuVideo, -FFmpeg and -TideNotes it is a film, and harness/tide/score.py mixes the sounds in. -TideWave=17 takes another wave, -TideShowSeconds=20 another length.
#include "MenuTest.h"
#include "MenuScreens.h"
#include "RoundController.h"
#include "SignKit.h"
#include "TideBoard.h"
#include "TideCrew.h"
#include "TideTalents.h"
#include "Engine/World.h"
#include "InputCoreTypes.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#if WITH_EDITOR
#include "ShaderCompiler.h"
#include "StaticMeshCompiler.h"
#include "TextureCompiler.h"
#endif

namespace MenuTideShowLocal
{
	using FBoardFn = TFunction<FTideBoard*()>;
	using FYesFn = TFunction<bool()>;
	using FPickFn = TFunction<bool(const FString&)>;
	using FClickFn = TFunction<TFunction<void()>(float, float)>;

	struct FStopSink
	{
		TFunctionRef<void(FString, float, TFunction<void()>, TFunction<bool()>, bool, bool)> Push;
		void operator()(FString Name, float Seconds, TFunction<void()> Do, TFunction<bool()> Check, bool bShot = true, bool bUntil = false) const
		{
			Push(MoveTemp(Name), Seconds, MoveTemp(Do), MoveTemp(Check), bShot, bUntil);
		}
	};

	static void FillPart4(FStopSink Add, const FBoardFn& Board, const FYesFn& Yes, const FPickFn& Picked, const TSharedRef<int32>& Calm, const FYesFn& Ready, const FString& Only)
	{
		// The line-up: every tower new, then in the middle of each path, at both ends, and every merged one, all from the usual camera. One picture each.
		// The merged ones are big, so they come seven at a time.
		const auto Row = [Board](int A, int B, bool bMerged, int First = 0) { return TFunction<void()>([Board, A, B, bMerged, First]
		{
			FTideBoard* D = Board();
			if (!D) return;
			Tide::Match& G = D->Game;
			G.Towers.clear(); G.Effects.clear(); G.Pack.clear(); D->Entering = 0; // the camera stays where it is
			for (int K = First; K < (bMerged ? FMath::Min(First + 7, int(Tide::Merges)) : Tide::Kinds); ++K)
			{
				Tide::Structure S;
				S.Id = 9000 + A * 1000 + B * 100 + K + (bMerged ? 50 : 0); S.Type = bMerged ? Tide::Recipes[K].A : K; S.A = A; S.B = B;
				S.Pos = { 250.f + K % 5 * 240.f, 345.f + K / 5 * 205.f }; S.Wait = 99;
				if (bMerged) { const int N = K - First; S.Pos = N < 4 ? Tide::Point{ 290.f + N * 310.f, 400.f } : Tide::Point{ 400.f + (N - 4) * 330.f, 690.f }; S.Merge = K; S.Mate.Type = Tide::Recipes[K].B; S.Mate.A = A; S.Mate.B = B; S.Mate.Wait = 99; S.Special = 99; }
				G.Towers.push_back(S);
			}
			D->Selected = D->Tool = -1; D->Card = -1;
		}); };
		const struct { const TCHAR* Name; int A, B; bool bMerged; int First = 0; } Shows[] = { { TEXT("new"), 0, 0, false }, { TEXT("left1"), 1, 0, false }, { TEXT("right1"), 0, 1, false }, { TEXT("left2"), 2, 0, false }, { TEXT("right2"), 0, 2, false }, { TEXT("left3"), 3, 0, false }, { TEXT("right3"), 0, 3, false }, { TEXT("left6"), 6, 2, false }, { TEXT("right6"), 2, 6, false }, { TEXT("merged3"), 3, 0, true }, { TEXT("merged3b"), 3, 0, true, 7 }, { TEXT("merged6"), 6, 2, true }, { TEXT("merged6b"), 6, 2, true, 7 } };
		for (const auto& X : Shows) if (Picked(X.Name)) { Add(TEXT("put"), 1.f, Row(X.A, X.B, X.bMerged, X.First), Yes, false); Add(TEXT("settle"), 900.f, [Calm] { *Calm = 0; }, Ready, false, true); Add(X.Name, 1.5f, nullptr, Yes); }
		// Every single step of both sides, for a look at whether each one shows.
		if (Only.Contains(TEXT("steps"))) for (int Side = 0; Side < 2; ++Side) for (int Step = 1; Step <= 6; ++Step)
		{
			Add(TEXT("put"), 1.f, Row(Side ? 0 : Step, Side ? Step : 0, false), Yes, false); Add(TEXT("settle"), 900.f, [Calm] { *Calm = 0; }, Ready, false, true);
			Add(FString::Printf(TEXT("%s%d"), Side ? TEXT("right") : TEXT("left"), Step), 1.5f, nullptr, Yes);
		}
		// -TidePick=parade -TideParade=Shark:Shark_Bite+Duck shows any models of props.json side by side.
		if (FString These; Only.Contains(TEXT("parade")) && FParse::Value(FCommandLine::Get(), TEXT("TideParade="), These))
		{
			Add(TEXT("put"), 1.f, [Board, These]
			{
				if (FTideBoard* D = Board()) { D->Game.Towers.clear(); D->Game.Effects.clear(); D->Game.Pack.clear(); D->Entering = 0; D->Selected = D->Tool = D->Card = -1; }
				TArray<FString> Names; These.ParseIntoArray(Names, TEXT("+"));
				for (const FString& One : Names) { FString Piece = One, Clip; One.Split(TEXT(":"), &Piece, &Clip); ATideCrew::Parade.Emplace(FName(*(Piece.StartsWith(TEXT("Show_")) || Piece.StartsWith(TEXT("Boss_")) ? FString::Printf(TEXT("/Game/Art/Props/%s.%s"), *Piece, *Piece) : Piece)), Clip.IsEmpty() ? NAME_None : FName(*Clip)); }
			}, Yes, false);
			Add(TEXT("settle"), 900.f, [Calm] { *Calm = 0; }, Ready, false, true);
			Add(TEXT("parade"), 1.5f, nullptr, Yes);
			Add(TEXT("parade2"), .4f, nullptr, Yes);
			Add(TEXT("gone"), .1f, [] { ATideCrew::Parade.Empty(); }, Yes, false);
		}
		// heroes, and heroes0 and heroes1 with the first or the second of every two talents.
		for (int Took = -1; Took < 2; ++Took) if (const FString Name = Took < 0 ? FString(TEXT("heroes")) : FString::Printf(TEXT("heroes%d"), Took); Picked(Name))
		{
			Add(TEXT("put"), 1.f, [Board, Row, Took]
			{
				Row(0, 0, false)();
				FTideBoard* D = Board();
				if (!D) return;
				auto& All = D->Game.Towers;
				All.resize(Tide::Heroes);
				for (int K = 0; K < Tide::Heroes; ++K) { All[K].Type = Tide::Kinds; All[K].Star = All[K].Role = K; All[K].Level = 9; All[K].Id = 9900 + K; for (int& One : All[K].Talent) One = Took; }
			}, Yes, false);
			Add(TEXT("settle"), 900.f, [Calm] { *Calm = 0; }, Ready, false, true);
			Add(Name, 1.5f, nullptr, Yes);
		}
		// The card of every tower, and the pages of the book about everybody who flies and who hits them. Only when asked for.
		if (Only.Contains(TEXT("cards"))) for (int K = 0; K < Tide::Kinds; ++K)
		{
			Add(TEXT("open"), 1.5f, [Board, Row, K] { Row(K % 2 ? 3 : 0, 0, false)(); if (FTideBoard* D = Board()) D->Selected = K; }, Yes, false); // its pictures load
			Add(FString::Printf(TEXT("card%d"), K), .5f, nullptr, Yes);
		}
		if (Only.Contains(TEXT("pages"))) for (const FIntPoint Leaf : { FIntPoint(0, 3), FIntPoint(1, Tide::Zap), FIntPoint(1, Tide::Light), FIntPoint(1, Tide::Bank) })
		{
			Add(TEXT("open"), 1.5f, [Board, Leaf] { if (FTideBoard* D = Board()) { D->bSetup = true; D->View = FTideBoard::EView::Book; D->Chapter = Leaf.X; D->Entry = Leaf.Y; } }, Yes, false);
			Add(FString::Printf(TEXT("page%d_%d"), Leaf.X, Leaf.Y), .5f, nullptr, Yes);
		}
	}

	static void FillPart5(FStopSink Add, const FBoardFn& Board, const FYesFn& Yes, const FPickFn& Picked, const FClickFn& Click)
	{
		// What bosses are up to: each in the middle of winding up, then a crowd with everything that can happen to somebody.
		const auto Boss = [Board](int Kind, int Did) { return TFunction<void()>([Board, Kind, Did]
		{
			FTideBoard* D = Board();
			if (!D) return;
			Tide::Match& G = D->Game;
			G.Pack.clear(); G.Things.clear(); G.Effects.clear();
			for (Tide::Structure& T : G.Towers) { T.Asleep = 0; T.bPacked = false; }
			G.Skip(29); G.Only(Kind, 1); G.Send();
			const auto Came = [&G] { for (const Tide::Unit& U : G.Pack) if (U.Boss()) return true; return false; };
			for (int I = 0; I < 200 && !Came(); ++I) G.Advance(.1);
			for (Tide::Unit& U : G.Pack) if (U.Boss()) { U.Along = U.Far = G.Road.Length * .58f; U.Ashore = true; U.Did = Did; U.Trick = .35f; U.Ring = Did % 2 ? 4 : U.Ring; U.Health = U.Max = 1.e7f; }
			D->Met = ~0u; D->Card = -1; D->Greeted = ~0u; D->Newcomer = ~0u; D->Entering = 0; // no entrance
			G.Advance(1.1); // some seconds of waiting are only a few pictures here
			// The hen only flaps when something holds somebody up.
			for (Tide::Unit& U : G.Pack) if (U.Type == Tide::Brenda && Did == 2) { U.Plan = Tide::Flap; U.Wind = U.WindFull = 1.9f; U.Mark = U.Pos; U.MarkWide = 250; U.Grit = U.GritFull = 1e9f; }
		}); };
		for (int K = Tide::Van; K <= Tide::King; ++K) for (int Did = 0; Did < (K == Tide::Van || K == Tide::Thermidor || K == Tide::Gouda ? 2 : 1); ++Did)
			if (const FString Which = FString::Printf(TEXT("boss%d_%d"), K - Tide::Van, Did); Picked(Which)) Add(Which, 1.5f, Boss(K, Did == 0 && K == Tide::Klaus ? 2 : Did), Yes);
		// -TidePick=moves (or moves9 for one): every move half wound up, right before it hits, and what comes after it. Then stopped in the middle, and worn down.
		const auto Winds = [Board](float Until) { return TFunction<void()>([Board, Until]
		{
			FTideBoard* D = Board();
			if (!D) return;
			for (int I = 0; I < 900; ++I)
			{
				const Tide::Unit* Its = nullptr;
				for (const Tide::Unit& U : D->Game.Pack) if (U.Boss()) Its = &U;
				if (!Its || (Until >= 0.f ? Its->Plan && Its->Wind <= Its->WindFull * Until : !Its->Plan)) break;
				D->Game.Advance(.01);
			}
		}); };
		for (int K = Tide::Van; K <= Tide::King; ++K) for (int Did = 0; Did < (K == Tide::Van || K == Tide::Thermidor || K == Tide::Gouda ? 2 : 1); ++Did)
		{
			const FString Each = FString::Printf(TEXT("moves%d"), K - Tide::Van), Which = FString::Printf(TEXT("%s_%d"), *Each, Did);
			if (!Picked(TEXT("moves")) && !Picked(Each)) continue;
			Add(Which + TEXT("go"), .2f, Boss(K, K == Tide::Klaus || K == Tide::Brenda ? 2 : Did), Yes, false);
			Add(Which + TEXT("half"), .2f, Winds(.5f), Yes);
			Add(Which + TEXT("hit"), .2f, Winds(.1f), Yes);
			Add(Which + TEXT("land"), .2f, Winds(-1.f), Yes, false);
			if (K == Tide::King) { Add(Which + TEXT("wave"), 2.f, nullptr, Yes); Add(Which + TEXT("roll"), 5.f, nullptr, Yes); }
			Add(Which + TEXT("after"), 5.f, nullptr, Yes);
		}
		for (int K = Tide::Van; K <= Tide::King; ++K)
		{
			if (!Picked(TEXT("worn")) && !Picked(FString::Printf(TEXT("worn%d"), K - Tide::Van))) continue;
			Add(TEXT("worngo"), .2f, Boss(K, 0), Yes, false);
			Add(FString::Printf(TEXT("worn%d"), K - Tide::Van), 6.f, [Board] { if (FTideBoard* D = Board()) for (Tide::Unit& U : D->Game.Pack) if (U.Boss()) { U.Plan = 0; U.Trick = 9.f; U.Stage = 2; U.Health = U.Max * .3f; } }, Yes);
			Add(FString::Printf(TEXT("worn%d_later"), K - Tide::Van), 12.f, nullptr, Yes);
			Add(FString::Printf(TEXT("worn%d_calls"), K - Tide::Van), 6.f, [Board] { if (FTideBoard* D = Board()) for (Tide::Unit& U : D->Game.Pack) if (U.Boss()) U.Health = U.Max * .2f; }, Yes);
		}
		// Gnorman: hidden in his corner, on his bucket, and with each kind of catch on the line.
		const auto Gnome = [Board](int Kind, float When) { return TFunction<void()>([Board, Kind, When]
		{
			FTideBoard* D = Board();
			if (!D) return;
			Tide::Match& G = D->Game;
			G.Pack.clear(); G.Things.clear(); G.Effects.clear(); G.Gnome = Tide::Angler(); G.Tune.Invincible = true;
			D->Met = ~0u; D->Card = -1; D->Greeted = ~0u; D->Newcomer = ~0u; D->Entering = 0; D->bGnorman = Kind >= 0;
			if (Kind < 0) { G.Gnome.Is = Tide::Angler::Hiding; G.Gnome.Pos = G.Nook(); return; }
			bool bSits = false;
			for (float X = G.Road.Length * .6f; X > 300 && !bSits; X -= 20) for (const float Off : { 90.f, -90.f }) if (!bSits) bSits = G.Seat(G.Road.At(X) + G.Road.Side(X) * Off);
			if (When < 0) return;
			G.Skip(29); G.Only(Kind, 1); G.Send();
			const auto Runs = [&G] { return G.Gnome.Time >= 0; };
			for (int I = 0; I < 4000 && !Runs(); ++I) { for (Tide::Unit& U : G.Pack) U.Health = U.Max = 1.e7f; G.Advance(.1); }
			while (Runs() && G.Gnome.Time < When) G.Advance(.05);
		}); };
		const struct { const TCHAR* Name; int Kind; float When; } Gnomes[] = { { TEXT("gnomehides"), -1, 0 }, { TEXT("gnomesits"), 0, -1 }, { TEXT("gnomecasts"), Tide::Thermidor, 2.8f }, { TEXT("gnomelifts"), Tide::Thermidor, 4.1f }, { TEXT("gnomevan"), Tide::Van, 6.5f }, { TEXT("gnomethrows"), Tide::Thermidor, 10.7f } };
		for (const auto& X : Gnomes) if (Picked(X.Name)) Add(X.Name, 1.f, Gnome(X.Kind, X.When), Yes);
		// As near as the mouse wheel goes: him, and the lighthouse's pool of light.
		if (Picked(TEXT("near"))) Add(TEXT("near"), 2.5f, [Board, Gnome] { Gnome(Tide::Thermidor, 6.f)(); if (FTideBoard* D = Board()) { D->Wheel = 7; D->WheelAt = { 540, 860 }; } }, Yes);
		if (Picked(TEXT("light"))) Add(TEXT("light"), 2.5f, [Board] { if (FTideBoard* D = Board()) { D->Game.Gnome = Tide::Angler(); D->Wheel = 7; D->WheelAt = { 1150, 860 }; D->Game.Pack.clear(); D->Game.Skip(29); D->Game.Only(Tide::Heavy, 30); D->Game.Send(); for (int I = 0; I < 220; ++I) { for (Tide::Unit& U : D->Game.Pack) U.Health = U.Max = 1.e6f; D->Game.Advance(.1); } } }, Yes);
		// The way a player gets him: click him, take him from the towers, put him down.
		if (Picked(TEXT("gnomefind")))
		{
			Add(TEXT("gnomehid"), 1.f, [Gnome, Board] { Gnome(-1, 0)(); if (FTideBoard* D = Board()) D->Wheel = -40; }, Yes);
			Add(TEXT("gnomefind"), 1.f, [Board, Click] { if (FTideBoard* D = Board()) Click(D->Game.Gnome.Pos.X, D->Game.Gnome.Pos.Y)(); }, [Board] { return Board() && Board()->bGnorman; });
			Add(TEXT("gnometake"), 1.f, Click(1736, 1010), [Board] { return Board() && Board()->Game.Gnome.Is == Tide::Angler::InHand; });
			Add(TEXT("gnomeput"), 1.f, [Board, Click] { if (FTideBoard* D = Board()) { const Tide::Match& G = D->Game;
				// A place with some room around it, since a click is never exact.
				const auto Clear = [&G](Tide::Point P) { for (const float X : { -12.f, 12.f }) for (const float Y : { -12.f, 12.f }) if (G.Ground({ P.X + X, P.Y + Y }) != Tide::Site::Clear) return false; return true; };
				for (float X = G.Road.Length * .6f; X > 300; X -= 20) for (const float Off : { 100.f, -100.f }) if (const Tide::Point To = G.Road.At(X) + G.Road.Side(X) * Off; Clear(To)) { Click(To.X, To.Y)(); return; } } }, [Board] { return Board() && Board()->Game.Gnome.Is == Tide::Angler::Sitting; });
		}
		if (Picked(TEXT("gnomebook"))) Add(TEXT("gnomebook"), 1.f, [Board] { if (FTideBoard* D = Board()) { D->bGnorman = true; D->bSetup = true; D->View = FTideBoard::EView::Book; D->Chapter = 1; D->Entry = Tide::Kinds; } }, Yes);
		Add(TEXT("states"), .7f, [Board]
		{
			FTideBoard* D = Board();
			if (!D) return;
			Tide::Match& G = D->Game;
			G.Pack.clear(); G.Things.clear(); G.Skip(29); G.Only(Tide::Surfer, 20); G.Send();
			for (int I = 0; I < 200 && G.Pack.size() < 14; ++I) G.Advance(.1);
			static const int Kinds[] = { Tide::Surfer, Tide::Kid, Tide::Heavy, Tide::Pans, Tide::Hunter, Tide::Hitcher, Tide::Mum };
			for (size_t I = 0; I < G.Pack.size(); ++I)
			{
				Tide::Unit& U = G.Pack[I];
				U.Type = Kinds[I % 7]; U.Along = U.Far = G.Road.Length * (.3f + .03f * I); U.Ashore = true; U.Health = U.Max = 1.e6f; U.Floats = false;
				switch (I % 7) { case 0: U.Held = 9; U.Iced = 1; break; case 1: U.Held = 9; break; case 2: U.Hot = 9; U.Burn = 1; break; case 3: U.Armour = 20; break; case 6: U.Floats = true; break; default: break; }
			}
		}, Yes);
	}

	static void FillPart7(FStopSink Add, const FBoardFn& Board, const FYesFn& Yes, const FPickFn& Picked, const TSharedRef<int32>& Calm, const FYesFn& Ready)
	{
		// The fight itself: one tower after the other in the same late crowd that nobody can beat, and three pictures of what its big trick does. legend0 to legend14, merge0 to merge13, and all legends side by side.
		const TSharedRef<std::vector<Tide::Unit>> Crowd = MakeShared<std::vector<Tide::Unit>>();
		const auto Alone = [Board, Crowd](int Kind, int Merge, bool bLegend) { return TFunction<void()>([Board, Crowd, Kind, Merge, bLegend]
		{
			FTideBoard* D = Board();
			if (!D) return;
			Tide::Match& G = D->Game;
			if (Crowd->empty())
			{
				G.Towers.clear(); G.Skip(37); G.Send();
				for (int I = 0; I < 600 && G.Pack.size() < 70; ++I) { G.Advance(.1); for (Tide::Unit& U : G.Pack) U.Along = FMath::Min(U.Along, U.Way < int(G.Roads.size()) ? G.Roads[U.Way].Length * .8f : U.Along); }
				// All along the road, the way a long wave looks.
				int N = 0;
				for (Tide::Unit& U : G.Pack) { U.Health = U.Max = 1.e7f; U.Ashore = true; U.Along = U.Far = G.Roads[U.Way].Length * (.15f + .7f * ++N / float(G.Pack.size())); }
				G.Advance(.02);
				*Crowd = G.Pack;
			}
			G.Pack = *Crowd; G.Towers.clear(); G.Things.clear(); G.Effects.clear();
			static int Next = 7000;
			Tide::Structure T;
			T.Id = ++Next; T.Type = Kind; T.A = 6; T.B = 2; T.Pos = { 640.f, 545.f }; T.bLegend = bLegend; T.Wait = 99; T.Special = 99;
			if (Merge >= 0) { T.Merge = Merge; T.Type = Tide::Recipes[Merge].A; T.Mate.Type = Tide::Recipes[Merge].B; T.Mate.A = 6; T.Mate.B = 2; T.Mate.Wait = 99; }
			if (bLegend) G.Legends |= 1u << Kind;
			G.Towers.push_back(T);
			G.Support();
			D->Settings.Invincible = true; D->Selected = D->Tool = D->Card = -1; D->Met = ~0u; D->Entering = 0;
		}); };
		const auto Now = [Board] { if (FTideBoard* D = Board()) { for (Tide::Structure& T : D->Game.Towers) T.Special = .02f; for (Tide::Unit& U : D->Game.Pack) U.Wet = 8; } }; // the eel only takes wet ones
		const auto Trick = [&](const FString& Name, TFunction<void()> Put)
		{
			Add(TEXT("put"), .5f, MoveTemp(Put), Yes, false);
			Add(TEXT("settle"), 900.f, [Calm] { *Calm = 0; }, Ready, false, true);
			Add(Name + TEXT("_a"), .35f, Now, Yes);
			Add(Name + TEXT("_b"), .3f, nullptr, Yes);
			Add(Name + TEXT("_c"), .45f, nullptr, Yes);
		};
		if (Picked(TEXT("legends"))) for (int Page = 0; Page < 2; ++Page)
		{
			Add(TEXT("put"), .5f, [Board, Page]
			{
				FTideBoard* D = Board();
				if (!D) return;
				Tide::Match& G = D->Game;
				G.Towers.clear(); G.Pack.clear(); G.Things.clear(); G.Effects.clear();
				for (int K = Page * 8; K < FMath::Min(Page * 8 + 8, int(Tide::Kinds)); ++K)
				{
					Tide::Structure T; T.Id = 6000 + K; T.Type = K; T.A = 6; T.B = 2; T.Pos = { 300.f + K % 4 * 310.f, 400.f + K / 4 % 2 * 290.f }; T.bLegend = true; T.Wait = T.Special = 99;
					G.Towers.push_back(T); G.Legends |= 1u << K;
				}
				D->Selected = D->Tool = D->Card = -1; D->Entering = 0;
			}, Yes, false);
			Add(TEXT("settle"), 900.f, [Calm] { *Calm = 0; }, Ready, false, true);
			Add(FString::Printf(TEXT("legends%d"), Page), 1.f, nullptr, Yes);
		}
		for (int K = 0; K < Tide::Kinds; ++K) if (const FString Name = FString::Printf(TEXT("legend%d"), K); Picked(Name)) Trick(Name, Alone(K, -1, true));
		for (int K = 0; K < Tide::Merges; ++K) if (const FString Name = FString::Printf(TEXT("merge%d"), K); Picked(Name)) Trick(Name, Alone(0, K, false));
		if (Picked(TEXT("heroshots")))
		{
			// All heroes with all their talents next to the road, in the same crowd.
			Add(TEXT("put"), .5f, [Board, Alone]
			{
				Alone(0, -1, false)();
				FTideBoard* D = Board();
				if (!D) return;
				auto& All = D->Game.Towers; All.assign(Tide::Heroes, All[0]);
				for (int K = 0; K < Tide::Heroes; ++K) { Tide::Structure& T = All[K]; T.Type = Tide::Kinds; T.Star = T.Role = K; T.Level = 9; T.Id = 9800 + K; T.A = T.B = 0; T.Wait = 0; T.Pos = { 330.f + K % 5 * 250.f, K < 5 ? 430.f : 640.f }; for (int& One : T.Talent) One = 0; }
			}, Yes, false);
			Add(TEXT("settle"), 900.f, [Calm] { *Calm = 0; }, Ready, false, true);
			for (int I = 0; I < 3; ++I) Add(FString::Printf(TEXT("heroshots_%c"), TCHAR('a' + I)), .4f, nullptr, Yes);
		}
		for (int Set = 0; Set < 6; ++Set) if (const FString Name = FString::Printf(TEXT("talent%d%c"), Tide::TalentLevels[Set / 2], TCHAR('a' + Set % 2)); Picked(Name))
		{
			// Every driver with one and the same of their six talents, at the moment it works: on the way, landed, and the big ones landed.
			Add(TEXT("put"), .5f, [Board, Alone, Set]
			{
				Alone(0, -1, false)();
				FTideBoard* D = Board();
				if (!D) return;
				auto& All = D->Game.Towers; All.assign(Tide::Heroes + 4, All[0]);
				for (int K = 0; K < int(All.size()); ++K)
				{
					Tide::Structure& T = All[K]; T.Id = 9700 + K; T.A = T.B = 0;
					if (K >= Tide::Heroes) { T.Type = K - Tide::Heroes; T.A = 2; T.Wait = 99; T.Pos = { 455.f + (K - Tide::Heroes) * 250.f, 535.f }; continue; }
					T.Type = Tide::Kinds; T.Star = T.Role = K; T.Level = 9; T.Wait = 0; T.Ready = T.Again = 0; T.Pos = { 330.f + K % 5 * 250.f, K < 5 ? 430.f : 640.f };
					T.Talent[Set / 2] = Set % 2;
				}
			}, Yes, false);
			Add(TEXT("settle"), 900.f, [Calm] { *Calm = 0; }, Ready, false, true);
			Add(Name + TEXT("_way"), .22f, [Board]
			{
				FTideBoard* D = Board();
				if (!D) return;
				++D->Game.Book.Crates;
				for (Tide::Structure& T : D->Game.Towers) if (T.Star >= 0)
				{
					T.Shots += 12; T.TalentClock = 3.f; T.Ready = T.Again = 40.f;
					D->Game.Effects.push_back({ Tide::Cue::Ram, T.Pos, T.Pos, 0, .42f, .4f, 1.f });
				}
			}, Yes);
			Add(Name + TEXT("_there"), .2f, nullptr, Yes); Add(Name + TEXT("_big"), .7f, nullptr, Yes);
		}
		if (Picked(TEXT("ranks")))
		{
			// From left to right at level 5, 6, 12, and again. Then the first ones get their sixth and twelfth while somebody looks.
			Add(TEXT("put"), .5f, [Board, Alone]
			{
				Alone(0, -1, false)();
				FTideBoard* D = Board();
				if (!D) return;
				auto& All = D->Game.Towers; All.assign(Tide::Heroes, All[0]);
				const int Ranks[] = { 5, 6, 12 };
				for (int K = 0; K < Tide::Heroes; ++K) { Tide::Structure& T = All[K]; T.Type = Tide::Kinds; T.Star = T.Role = K; T.Level = Ranks[K % 3]; T.Id = 9900 + K; T.A = T.B = 0; T.Wait = 99; T.Pos = { 330.f + K % 5 * 250.f, K < 5 ? 430.f : 640.f }; for (int Tier = 0; Tier < Tide::TalentTiers; ++Tier) T.Talent[Tier] = T.Level >= Tide::TalentLevels[Tier] ? 0 : -1; }
			}, Yes, false);
			Add(TEXT("settle"), 900.f, [Calm] { *Calm = 0; }, Ready, false, true);
			Add(TEXT("ranks_a"), .4f, nullptr, Yes);
			Add(TEXT("ranks_b"), .25f, [Board] { if (FTideBoard* D = Board()) for (Tide::Structure& T : D->Game.Towers) if (T.Star >= 0 && T.Level < 12) T.Level = T.Level == 5 ? 6 : 12; }, Yes);
		}
		if (Picked(TEXT("tank")))
		{
			// The tank with fewer and fewer lives, then a few, many, and many with nearly no lives on the last stretch.
			const auto Empty = [Board](float Share, int Many)
			{
				return TFunction<void()>([Board, Share, Many]
				{
					FTideBoard* D = Board();
					if (!D) return;
					Tide::Match& G = D->Game;
					G.Towers.clear(); G.Pack.clear(); G.Things.clear(); G.Effects.clear(); G.Parcels.clear(); G.Skip(9);
					G.Life = FMath::Max(1, FMath::RoundToInt(G.Full * Share));
					if (G.Tanks() > 1) G.Odd.Tilt = G.Life * .4f;
					D->Met = ~0u; D->Card = -1; D->Greeted = ~0u; D->Newcomer = ~0u; D->Entering = 0;
					FApp::SetFixedDeltaTime(Many ? 1. / 15. : .3); // the water takes two seconds to get there
					if (!Many) return;
					G.Only(Tide::Surfer, Many); G.Send();
					for (int I = 0; I < 1500 && int(G.Pack.size()) < Many; ++I) { G.Advance(.1); for (Tide::Unit& U : G.Pack) U.Along = FMath::Min(U.Along, G.Roads[U.Way].Length * .4f); }
					for (int K = 0; K < int(G.Pack.size()); ++K) { Tide::Unit& U = G.Pack[K]; U.Along = U.Far = G.Roads[U.Way].Length * (.9f - .25f * K / FMath::Max(Many, 8)); U.Ashore = true; U.Max = U.Health = 1.e7f; }
					G.Advance(.05);
				});
			};
			for (const int Left : { 100, 70, 45, 20, 5 }) Add(FString::Printf(TEXT("tank_%d"), Left), 12.f, Empty(Left * .01f, 0), Yes);
			Add(TEXT("tank_few"), 9.f, Empty(1.f, 4), Yes); Add(TEXT("tank_many"), 9.f, Empty(1.f, 30), Yes); Add(TEXT("tank_last"), 9.f, Empty(.15f, 20), Yes);
		}
		if (Picked(TEXT("after")))
		{
			// One surfer for each kind of tower, and a driver, all hit at the same moment. From the sea on: the first tower of the shelf first.
			Add(TEXT("put"), .5f, [Board]
			{
				FTideBoard* D = Board();
				if (!D) return;
				Tide::Match& G = D->Game;
				G.Towers.clear(); G.Pack.clear(); G.Things.clear(); G.Effects.clear(); G.Skip(9); G.Only(Tide::Surfer, Tide::Kinds + 1); G.Send();
				for (int I = 0; I < 900 && int(G.Pack.size()) <= Tide::Kinds; ++I) { G.Advance(.1); for (Tide::Unit& U : G.Pack) U.Along = FMath::Min(U.Along, G.Road.Length * .5f); }
				for (int K = 0; K < int(G.Pack.size()); ++K) { Tide::Unit& U = G.Pack[K]; U.Along = U.Far = G.Road.Length * (.86f - .05f * K); U.Ashore = true; U.Max = U.Health = 1.e7f; }
				D->Met = ~0u; D->Card = -1; D->Greeted = ~0u; D->Newcomer = ~0u; D->Entering = 0;
				G.Advance(.05);
			}, Yes, false);
			Add(TEXT("settle"), 900.f, [Calm] { *Calm = 0; }, Ready, false, true);
			const auto Hit = [Board] { if (FTideBoard* D = Board()) for (int K = 0; K < int(D->Game.Pack.size()); ++K) { const Tide::Point P = D->Game.Pack[K].Pos; D->Game.Effects.push_back({ Tide::Cue::Shot, { P.X, P.Y - 120.f }, P, FMath::Min(K, int(Tide::Kinds)), .42f, .4f, 0 }); } };
			Add(TEXT("after_a"), .35f, Hit, Yes); Add(TEXT("after_b"), .5f, Hit, Yes);
			// The same with a packed road, each of them hit by another tower.
			Add(TEXT("put"), .5f, [Board]
			{
				FTideBoard* D = Board();
				if (!D) return;
				Tide::Match& G = D->Game;
				G.Pack.clear(); G.Effects.clear(); G.Skip(9); G.Only(Tide::Surfer, 80); G.Send();
				for (int I = 0; I < 2000 && int(G.Pack.size()) < 80; ++I) { G.Advance(.1); for (Tide::Unit& U : G.Pack) U.Along = FMath::Min(U.Along, G.Road.Length * .5f); }
				for (int K = 0; K < int(G.Pack.size()); ++K) { Tide::Unit& U = G.Pack[K]; U.Along = U.Far = G.Road.Length * (.86f - .0085f * K); U.Ashore = true; U.Max = U.Health = 1.e7f; }
				G.Advance(.05);
			}, Yes, false);
			Add(TEXT("settle"), 900.f, [Calm] { *Calm = 0; }, Ready, false, true);
			Add(TEXT("after_crowd"), .4f, [Board] { if (FTideBoard* D = Board()) for (int K = 0; K < int(D->Game.Pack.size()); ++K) { const Tide::Point P = D->Game.Pack[K].Pos; D->Game.Effects.push_back({ Tide::Cue::Shot, { P.X, P.Y - 60.f }, P, K * 7 % (Tide::Kinds + 1), .42f, .4f, 0 }); } }, Yes);
		}
		for (const int Kind : { int(Tide::Van), int(Tide::Shark), int(Tide::Brenda), int(Tide::King) }) if (const FString Name = FString::Printf(TEXT("fury%d"), Kind - Tide::Van); Picked(Name))
		{
			// A boss just before half of its health is gone, and right after.
			const auto Cut = [Board](float Share) { return TFunction<void()>([Board, Share] { if (FTideBoard* D = Board()) for (Tide::Unit& U : D->Game.Pack) if (U.Boss()) U.Health = U.Max * Share; }); };
			Add(TEXT("put"), .5f, [Board, Kind]
			{
				FTideBoard* D = Board();
				if (!D) return;
				Tide::Match& G = D->Game;
				G.Towers.clear(); G.Pack.clear(); G.Things.clear(); G.Effects.clear(); G.Skip(29); G.Only(Kind, 1); G.Send();
				for (int I = 0; I < 200 && G.Pack.empty(); ++I) G.Advance(.1);
				for (Tide::Unit& U : G.Pack) { U.Along = U.Far = G.Road.Length * .55f; U.Ashore = true; U.Trick = 60.f; U.Max = 1.e7f; U.Health = U.Max * .55f; }
				D->Met = ~0u; D->Card = -1; D->Greeted = ~0u; D->Newcomer = ~0u; D->Entering = 0;
				G.Advance(.1);
			}, Yes, false);
			Add(TEXT("settle"), 900.f, [Calm] { *Calm = 0; }, Ready, false, true);
			Add(Name + TEXT("_a"), .2f, Cut(.49f), Yes); Add(Name + TEXT("_b"), .3f, nullptr, Yes); Add(Name + TEXT("_c"), 2.f, nullptr, Yes); Add(Name + TEXT("_d"), .3f, Cut(.24f), Yes); Add(Name + TEXT("_e"), 2.f, nullptr, Yes);
		}
	}

	static void FillPart6(FStopSink Add, const FBoardFn& Board, const FYesFn& Yes, const FPickFn& Picked)
	{
		// A whole game in pictures, as the best bot of the harness played it: -TideGame= is what "play album" wrote. Each wave early, and again where it's at its thickest.
		FString File; TArray<FString> Lines;
		FParse::Value(FCommandLine::Get(), TEXT("TideGame="), File);
		FFileHelper::LoadFileToStringArray(Lines, *File);
		TArray<TArray<FString>> Blocks;
		for (const FString& Line : Lines) { if (Line.StartsWith(TEXT("wave"))) Blocks.AddDefaulted(); if (Blocks.Num() && !Line.IsEmpty()) Blocks.Last().Add(Line); }
		const auto Put = [Board](const TArray<FString>& Block, float Share, bool bFight = false, bool bLate = false) { return TFunction<void()>([Board, Block, Share, bFight, bLate]
		{
			FTideBoard* D = Board();
			if (!D) return;
			D->Begin(D->Island, D->Level);
			Tide::Match& G = D->Game;
			TArray<FString> W; Block[0].ParseIntoArrayWS(W);
			G.Coins = 1000000;
			for (int K = 1; K < Block.Num(); ++K)
			{
				TArray<FString> P; Block[K].ParseIntoArrayWS(P);
				const auto N = [&P](int I) { return P.IsValidIndex(I) ? FCString::Atoi(*P[I]) : 0; };
				const Tide::Point To{ float(N(1)), float(N(2)) };
				int I = N(10) >= 0 ? G.Hire(N(10), To) : G.Build(N(3), To);
				// No room right there? Then as close to it as it goes.
				for (int Try = 1; I < 0 && Try < 240; ++Try)
				{
					const float Away = 2.f * Try, Round = Try * 2.4f;
					const Tide::Point Near{ To.X + FMath::Cos(Round) * Away, To.Y + FMath::Sin(Round) * Away };
					I = N(10) >= 0 ? G.Hire(N(10), Near) : G.Build(N(3), Near);
				}
				if (I < 0) { UE_LOG(LogTemp, Display, TEXT("MENU: no room for %s"), *Block[K]); continue; }
				Tide::Structure& T = G.Towers[I];
				T.Level = N(11);
				if (N(10) < 0) { T.A = N(4); T.B = N(5); T.Merge = N(6); if (T.Merge >= 0) { T.Mate.Type = N(7); T.Mate.A = N(8); T.Mate.B = N(9); } }
			}
			const auto Num = [&W](int I) { return W.IsValidIndex(I) ? FCString::Atoi(*W[I]) : 1; };
			G.Skip(Num(1)); G.Life = Num(2); G.Coins = Num(3);
			D->Met = ~0u; D->Card = -1; D->Greeted = ~0u; D->Newcomer = ~0u; D->Entering = 0; D->Selected = -1;
			for (int& One : G.Three) One = -1;
			// -TideRank=9 -TideTook=1: a driver of that level, with the second of every two talents.
			int Rank = 0, Took = 0;
			FParse::Value(FCommandLine::Get(), TEXT("TideRank="), Rank);
			FParse::Value(FCommandLine::Get(), TEXT("TideTook="), Took);
			if (const int H = G.Hired(); H >= 0 && Rank > 0)
			{
				G.Towers[H].Level = FMath::Max(G.Towers[H].Level, Rank);
				for (int Tier = 0; Tier < Tide::TalentTiers; ++Tier) G.PickTalent(Tier, Took);
			}
			// Where the wave is at its thickest, found out on a copy.
			G.Send();
			if (bLate) G.Tune.Damage = .3f; // towers far too weak, so that many get through
			Tide::Match Copy = G; float Most = 0, When = 0;
			for (float S = 0; S < 120 && Copy.State == Tide::Phase::Running; S += .5f) { Copy.Advance(.5); 
				// Or at its busiest: as many as possible near a tower.
				float Here = float(Copy.Pack.size());
				if (bFight) { Here = 0; for (const Tide::Unit& U : Copy.Pack) for (const Tide::Structure& T : Copy.Towers) if (Tide::Distance(U.Pos, T.Pos) < 150.f) { ++Here; break; } }
				if (bLate) { Here = 0; for (const Tide::Unit& U : Copy.Pack) Here += U.Along > Copy.Roads[U.Way].Length * .8f; }
				if (Here > Most) { Most = Here; When = S; } }
			for (float S = 0; S < When * Share; S += .1f) G.Advance(.1);
		}); };
		for (const TArray<FString>& Block : Blocks)
		{
			TArray<FString> W; Block[0].ParseIntoArrayWS(W);
			if (!Picked(W[1])) continue;
			// -TideBrace: as thick as it gets while its boss winds up, right before it hits, and after.
			if (FParse::Param(FCommandLine::Get(), TEXT("TideBrace")))
			{
				const auto Winds = [Board](float Until) { return TFunction<void()>([Board, Until]
				{
					FTideBoard* D = Board();
					if (!D) return;
					D->Game.Tune.Invincible = true;
					for (Tide::Unit& U : D->Game.Pack) if (U.Boss()) { U.Health = U.Max; if (!U.Plan) U.Trick = FMath::Min(U.Trick, 1.f); }
					for (int I = 0; I < 3000; ++I)
					{
						bool bThere = false;
						for (Tide::Unit& U : D->Game.Pack) if (U.Boss()) { U.Grit = U.GritFull = 1.e9f; U.Health = U.Max; bThere |= U.Plan && U.Wind <= U.WindFull * Until && U.Along > D->Game.Roads[U.Way].Length * .25f; }
						if (bThere) break;
						D->Game.Advance(.02);
					}
				}); };
				Add(FString::Printf(TEXT("wave%s_go"), *W[1]), .5f, Put(Block, .6f), Yes, false);
				Add(FString::Printf(TEXT("wave%s_brace"), *W[1]), .5f, Winds(.5f), Yes);
				Add(FString::Printf(TEXT("wave%s_hit"), *W[1]), .5f, Winds(.12f), Yes);
				Add(FString::Printf(TEXT("wave%s_after"), *W[1]), 6.f, nullptr, Yes);
				continue;
			}
			Add(FString::Printf(TEXT("wave%s_early"), *W[1]), 1.5f, Put(Block, .35f), Yes);
			Add(FString::Printf(TEXT("wave%s_thick"), *W[1]), 1.5f, Put(Block, 1.f), Yes);
			Add(FString::Printf(TEXT("wave%s_fight"), *W[1]), 1.5f, Put(Block, 1.f, true), Yes);
			Add(FString::Printf(TEXT("wave%s_fight2"), *W[1]), 1.f, nullptr, Yes);
			if (FParse::Param(FCommandLine::Get(), TEXT("TideLate"))) { Add(FString::Printf(TEXT("wave%s_late"), *W[1]), 4.f, Put(Block, 1.f, false, true), Yes); for (int I = 0; I < 3; ++I) Add(FString::Printf(TEXT("wave%s_later%d"), *W[1], I), 6.f, nullptr, Yes); }
			// With -TideRank: the next few times a talent of the driver works.
			int Rank = 0;
			FParse::Value(FCommandLine::Get(), TEXT("TideRank="), Rank);
			if (Rank > 0) for (int I = 0; I < 4; ++I)
			{
				Add(FString::Printf(TEXT("wave%s_talent%d"), *W[1], I), 400.f, nullptr, [Yes] { return Yes() && ATideCrew::TalentsLanded > 0; }, true, true);
				Add(TEXT("on"), 1.2f, nullptr, Yes, false);
			}
		}
	}
}

void AMenuTest::FillTideShow()
{
	int32 Part = 1, Wave = 0, Island = 0; float Long = 0;
	FParse::Value(FCommandLine::Get(), TEXT("TidePart="), Part);
	FParse::Value(FCommandLine::Get(), TEXT("TideWave="), Wave);
	FParse::Value(FCommandLine::Get(), TEXT("TideIsland="), Island);
	FParse::Value(FCommandLine::Get(), TEXT("TideShowSeconds="), Long);
	if (!Wave) Wave = Part == 1 ? 5 : Part == 2 ? 38 : 40;
	if (Long <= 0 && Part == 1) Long = 9.f;
	const auto Board = [this]() -> FTideBoard* { return Menu->Current() == EMenu::Defense ? Menu->Defense.Get() : nullptr; };
	const auto Yes = [Board] { return Board() != nullptr; };
	// -TidePick=merged6+new only takes those pictures.
	FString Only; FParse::Value(FCommandLine::Get(), TEXT("TidePick="), Only);
	const auto Picked = [Only](const FString& Called) { TArray<FString> Of; Only.ParseIntoArray(Of, TEXT("+")); return Of.IsEmpty() || Of.Contains(Called); };
	const auto Click = [this](float X, float Y)
	{
		return TFunction<void()>([this, X, Y]
		{
			Then([this, X, Y] { Menu->MouseMoved(Aimed(X, Y) * Player->ViewScale() * Menu->Fit); });
			Press(EKeys::LeftMouseButton);
		});
	};
	const TSharedRef<int32> Calm = MakeShared<int32>(0);
	const auto Ready = [Calm]
	{
#if WITH_EDITOR
		const bool bBusy = GShaderCompilingManager->IsCompiling() || FTextureCompilingManager::Get().GetNumRemainingTextures() || FStaticMeshCompilingManager::Get().GetNumRemainingMeshes();
		*Calm = bBusy ? 0 : *Calm + 1;
		return *Calm > 6;
#else
		return ++*Calm > 60;
#endif
	};
	const auto Stage = [Board, Part, Wave]
	{
		FTideBoard* D = Board();
		if (!D) return;
		Tide::Match& G = D->Game;
		struct FPlace { int Kind; float X, Y; int A, B; };
		static const FPlace Early[] = { { Tide::Cannon, 590, 670, 3, 0 }, { Tide::Ice, 766, 370, 0, 2 }, { Tide::Zap, 460, 380, 2, 0 } };
		static const FPlace Late[] = { { Tide::Cannon, 520, 670, 6, 2 }, { Tide::Zap, 520, 425, 2, 6 }, { Tide::Ice, 760, 425, 5, 2 }, { Tide::Fan, 400, 425, 4, 0 }, { Tide::Light, 760, 670, 2, 6 },
			{ Tide::Crab, 1010, 430, 5, 0 }, { Tide::Whirlpool, 1080, 720, 5, 0 }, { Tide::Volume, 640, 670, 5, 0 }, { Tide::Shirt, 640, 425, 4, 1 }, { Tide::Ramp, 890, 670, 6, 0 } };
		G.Coins = 100000;
		for (const FPlace& P : Part == 1 ? TArrayView<const FPlace>(Early) : TArrayView<const FPlace>(Late))
			if (const int I = G.Build(P.Kind, { P.X, P.Y }); I >= 0) { G.Towers[I].A = P.A; G.Towers[I].B = P.B; }
			else UE_LOG(LogTemp, Display, TEXT("MENU: no room for tower %d"), P.Kind);
		if (Part > 1) if (const int I = G.Hire(Part == 2 ? 1 : 0, { 980, 540 }); I >= 0) G.Towers[I].Level = 9;
		G.Coins = Part == 1 ? 420 : 900;
		G.Skip(Wave); G.Effects.clear();
		D->Selected = -1; D->Page = 0; D->Met = ~0u; D->Card = -1;
	};
	const auto Roll = [this]
	{
		FString Video, FFmpeg;
		if (FParse::Value(FCommandLine::Get(), TEXT("MenuVideo="), Video) && FParse::Value(FCommandLine::Get(), TEXT("FFmpeg="), FFmpeg)) { Tape.Start(Video, FFmpeg); Film = 0.; Since = 0.; Sign::FilmTime = 0; }
	};
	const auto Trick = [this, Board](int Which) { return TFunction<void()>([this, Board, Which]
	{
		int N = 0;
		if (FTideBoard* D = Board()) for (int I = 0; I < int(D->Game.Towers.size()); ++I) if (D->Game.Ability(I) && D->Game.Towers[I].Ready <= 0 && N++ == Which) { D->Unleash(*Menu, I); return; }
		if (FTideBoard* D = Board()) D->Unleash(*Menu);
	}); };
	const auto Star = [this, Board](int Slot) { return TFunction<void()>([this, Board, Slot]
	{
		if (FTideBoard* D = Board()) for (int I = 0; I < int(D->Game.Towers.size()); ++I) if (D->Game.Towers[I].Star >= 0) { D->Unleash(*Menu, I, Slot); return; }
	}); };
	const auto Rush = [Board](float Seconds) { return TFunction<void()>([Board, Seconds] { if (auto* D = Board()) { for (float S = 0; S < Seconds; S += .1f) D->Game.Advance(.1); D->Game.Effects.clear(); } }); };
	Stops = {
		{ TEXT("pick"), 1.f, [Board, Island, Part] { FTideBoard::bAll = true; if (auto* D = Board()) { D->bSetup = true; D->Island = Island; D->Level = Part == 1 ? 0 : 2; } }, Yes, false },
		{ TEXT("start"), 1.f, [this] { Point("StartTide"); Press(EKeys::Enter); }, Yes, false },
		// On its way to the button the pointer passes over other islands and picks one of them.
		{ TEXT("island"), .5f, [Board, Island, Part] { if (auto* D = Board(); D && D->Island != Island) { D->Begin(Island, Part == 1 ? 0 : 2); } }, [Board, Island] { return Board() && Board()->Island == Island; }, false },
		{ TEXT("stage"), 1.5f, Stage, Yes, false },
		// Once through, so that everything it needs is loaded and compiled. Then again from the start.
		{ TEXT("warm"), .5f, [this, Calm] { *Calm = 0; Press(EKeys::SpaceBar); }, Yes, false },
		{ TEXT("warmer"), 1.f, Rush(8), Yes, false },
		{ TEXT("ready"), 900.f, [Calm] { *Calm = 0; }, Ready, false, true },
		{ TEXT("again"), .6f, [Board] { if (auto* D = Board()) { D->Begin(D->Island, D->Level); } }, Yes, false },
		{ TEXT("stage2"), 1.2f, Stage, Yes, false },
		{ TEXT("ready2"), 900.f, [Calm] { *Calm = 0; }, Ready, false, true },
		{ TEXT("film"), .6f, Roll, Yes, false }
	};
	const auto Push = [this](FString StopName, float Seconds, TFunction<void()> Do, TFunction<bool()> Check, bool bShot, bool bUntil)
	{
		Stops.Add({ MoveTemp(StopName), Seconds, MoveTemp(Do), MoveTemp(Check), bShot, bUntil });
	};
	const MenuTideShowLocal::FStopSink Add{ Push };
	if (Part >= 4) Stops.SetNum(7); // no film, so once through is enough
	if (Part == 4)
	{
		MenuTideShowLocal::FillPart4(Add, Board, Yes, Picked, Calm, Ready, Only);
	}
	else if (Part == 5) MenuTideShowLocal::FillPart5(Add, Board, Yes, Picked, Click);
	else if (Part == 6) MenuTideShowLocal::FillPart6(Add, Board, Yes, Picked);
	else if (Part == 7) MenuTideShowLocal::FillPart7(Add, Board, Yes, Picked, Calm, Ready);
	else if (Part == 1) Stops.Append({
		{ TEXT("send"), 2.5f, [this] { Press(EKeys::SpaceBar); }, Yes, false },
		{ TEXT("pickone"), .7f, Click(1592, 782 - 392), Yes, false },
		{ TEXT("placeone"), .9f, Click(688, 654), Yes, false },
		{ TEXT("cannon"), .8f, Click(590, 670), Yes, false },
		{ TEXT("up1"), .9f, [this] { Press(EKeys::One); }, Yes, false },
		{ TEXT("up2"), 1.1f, [this] { Press(EKeys::One); }, Yes, false },
		{ TEXT("look"), Long, [this] { Press(EKeys::Escape); }, Yes, false }
	});
	else if (Part == 2)
	{
		// The last wave but two, right when it's at its thickest.
		Stops.Insert({ TEXT("fill"), .4f, [this, Rush] { Press(EKeys::SpaceBar); Then([Rush] { Rush(9.f)(); }); }, Yes, false }, Stops.Num() - 1);
		Stops.Append({
			{ TEXT("come"), 3.f, nullptr, Yes, false },
			{ TEXT("trick1"), 2.6f, Trick(0), Yes, false },
			{ TEXT("trick2"), 2.6f, Star(0), Yes, false },
			{ TEXT("trick3"), 2.6f, Trick(2), Yes, false },
			{ TEXT("trick4"), 2.6f, Trick(0), Yes, false },
			{ TEXT("look"), Long > 0 ? Long : 5.f, [this, Board] { if (auto* D = Board()) D->Game.Charge = 30; Press(EKeys::F); }, Yes, false } });
	}
	else
	{
		Stops.Insert({ TEXT("fill"), .4f, [this, Rush] { Press(EKeys::SpaceBar); Then([Rush] { Rush(4.5f)(); }); }, Yes, false }, Stops.Num() - 1);
		const auto King = [Board] { if (const auto* D = Board()) for (const auto& U : D->Game.Pack) if (U.Boss()) return U.Health; return 0.f; };
		Stops.Append({
			{ TEXT("arrive"), 9.f, nullptr, Yes, false },
			// A cut to the end of the fight.
			{ TEXT("cut"), 2.5f, [Board, King] { if (auto* D = Board()) { for (int I = 0; I < 600 && King() > 24000; ++I) D->Game.Advance(.1); D->Game.Effects.clear(); } }, Yes, false },
			{ TEXT("trick1"), 2.5f, Star(1), Yes, false },
			{ TEXT("trick2"), 2.5f, Trick(0), Yes, false },
			{ TEXT("fall"), 25.f, Trick(0), [King] { return King() <= 0.f; }, false, true },
			{ TEXT("after"), 4.f, nullptr, Yes, false } });
	}
}
