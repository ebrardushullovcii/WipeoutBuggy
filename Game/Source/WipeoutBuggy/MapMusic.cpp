// The music and the background of every map. All files come from art/sound. The import only takes sounds whose full name stands in the code in quotes, so every name is written out here.
#include "MapMusic.h"
#include "ModeMusic.h"
#include "Misc/PackageName.h"
#include "TunePanel.h"

namespace
{
	const FName Music[FMapMusic::Pieces][FMapMusic::Layers] = {
		{ "music_battle_1_groove", "music_battle_2_drive", "music_battle_3_tune", "music_battle_4_wild", "music_battle_5_boss" },
		{ "music_battle_b_1_groove", "music_battle_b_2_drive", "music_battle_b_3_tune", "music_battle_b_4_wild", "music_battle_b_5_boss" },
		{ "music_redwater_1_groove", "music_redwater_2_drive", "music_redwater_3_tune", "music_redwater_4_wild", "music_redwater_5_boss" },
		{ "music_redwater_b_1_groove", "music_redwater_b_2_drive", "music_redwater_b_3_tune", "music_redwater_b_4_wild", "music_redwater_b_5_boss" },
		{ "music_dam_1_groove", "music_dam_2_drive", "music_dam_3_tune", "music_dam_4_wild", "music_dam_5_boss" },
		{ "music_dam_b_1_groove", "music_dam_b_2_drive", "music_dam_b_3_tune", "music_dam_b_4_wild", "music_dam_b_5_boss" },
		{ "music_ship_1_groove", "music_ship_2_drive", "music_ship_3_tune", "music_ship_4_wild", "music_ship_5_boss" },
		{ "music_ship_b_1_groove", "music_ship_b_2_drive", "music_ship_b_3_tune", "music_ship_b_4_wild", "music_ship_b_5_boss" },
		{ "music_corn_1_groove", "music_corn_2_drive", "music_corn_3_tune", "music_corn_4_wild", "music_corn_5_boss" },
		{ "music_corn_b_1_groove", "music_corn_b_2_drive", "music_corn_b_3_tune", "music_corn_b_4_wild", "music_corn_b_5_boss" },
		{ "music_airport_1_groove", "music_airport_2_drive", "music_airport_3_tune", "music_airport_4_wild", "music_airport_5_boss" },
		{ "music_airport_b_1_groove", "music_airport_b_2_drive", "music_airport_b_3_tune", "music_airport_b_4_wild", "music_airport_b_5_boss" },
		{ "music_ski_1_groove", "music_ski_2_drive", "music_ski_3_tune", "music_ski_4_wild", "music_ski_5_boss" },
		{ "music_ski_b_1_groove", "music_ski_b_2_drive", "music_ski_b_3_tune", "music_ski_b_4_wild", "music_ski_b_5_boss" },
		{ "music_moon_1_groove", "music_moon_2_drive", "music_moon_3_tune", "music_moon_4_wild", "music_moon_5_boss" },
		{ "music_moon_b_1_groove", "music_moon_b_2_drive", "music_moon_b_3_tune", "music_moon_b_4_wild", "music_moon_b_5_boss" },
		{ "music_ship_new_1_groove", "music_ship_new_2_drive", "music_ship_new_3_tune", "music_ship_new_4_wild", "music_ship_new_5_boss" },
		{ "music_ship_b_new_1_groove", "music_ship_b_new_2_drive", "music_ship_b_new_3_tune", "music_ship_b_new_4_wild", "music_ship_b_new_5_boss" },
		{ "music_battle_new_1_groove", "music_battle_new_2_drive", "music_battle_new_3_tune", "music_battle_new_4_wild", "music_battle_new_5_boss" },
		{ "music_battle_b_new_1_groove", "music_battle_b_new_2_drive", "music_battle_b_new_3_tune", "music_battle_b_new_4_wild", "music_battle_b_new_5_boss" },
		{ "music_redwater_new_1_groove", "music_redwater_new_2_drive", "music_redwater_new_3_tune", "music_redwater_new_4_wild", "music_redwater_new_5_boss" },
		{ "music_redwater_b_new_1_groove", "music_redwater_b_new_2_drive", "music_redwater_b_new_3_tune", "music_redwater_b_new_4_wild", "music_redwater_b_new_5_boss" },
		{ "music_dam_new_1_groove", "music_dam_new_2_drive", "music_dam_new_3_tune", "music_dam_new_4_wild", "music_dam_new_5_boss" },
		{ "music_dam_b_new_1_groove", "music_dam_b_new_2_drive", "music_dam_b_new_3_tune", "music_dam_b_new_4_wild", "music_dam_b_new_5_boss" },
		{ "music_corn_new_1_groove", "music_corn_new_2_drive", "music_corn_new_3_tune", "music_corn_new_4_wild", "music_corn_new_5_boss" },
		{ "music_corn_b_new_1_groove", "music_corn_b_new_2_drive", "music_corn_b_new_3_tune", "music_corn_b_new_4_wild", "music_corn_b_new_5_boss" },
		{ "music_airport_new_1_groove", "music_airport_new_2_drive", "music_airport_new_3_tune", "music_airport_new_4_wild", "music_airport_new_5_boss" },
		{ "music_airport_b_new_1_groove", "music_airport_b_new_2_drive", "music_airport_b_new_3_tune", "music_airport_b_new_4_wild", "music_airport_b_new_5_boss" },
		{ "music_ski_new_1_groove", "music_ski_new_2_drive", "music_ski_new_3_tune", "music_ski_new_4_wild", "music_ski_new_5_boss" },
		{ "music_ski_b_new_1_groove", "music_ski_b_new_2_drive", "music_ski_b_new_3_tune", "music_ski_b_new_4_wild", "music_ski_b_new_5_boss" },
		{ "music_moon_b_new_1_groove", "music_moon_b_new_2_drive", "music_moon_b_new_3_tune", "music_moon_b_new_4_wild", "music_moon_b_new_5_boss" },
		{ "music_battle_own_1_groove", "music_battle_own_2_drive", "music_battle_own_3_tune", "music_battle_own_4_wild", "music_battle_own_5_boss" },
		{ "music_battle_b_own_1_groove", "music_battle_b_own_2_drive", "music_battle_b_own_3_tune", "music_battle_b_own_4_wild", "music_battle_b_own_5_boss" },
		{ "music_redwater_own_1_groove", "music_redwater_own_2_drive", "music_redwater_own_3_tune", "music_redwater_own_4_wild", "music_redwater_own_5_boss" },
		{ "music_redwater_b_own_1_groove", "music_redwater_b_own_2_drive", "music_redwater_b_own_3_tune", "music_redwater_b_own_4_wild", "music_redwater_b_own_5_boss" },
		{ "music_dam_own_1_groove", "music_dam_own_2_drive", "music_dam_own_3_tune", "music_dam_own_4_wild", "music_dam_own_5_boss" },
		{ "music_dam_b_own_1_groove", "music_dam_b_own_2_drive", "music_dam_b_own_3_tune", "music_dam_b_own_4_wild", "music_dam_b_own_5_boss" },
		{ "music_ship_own_1_groove", "music_ship_own_2_drive", "music_ship_own_3_tune", "music_ship_own_4_wild", "music_ship_own_5_boss" },
		{ "music_ship_b_own_1_groove", "music_ship_b_own_2_drive", "music_ship_b_own_3_tune", "music_ship_b_own_4_wild", "music_ship_b_own_5_boss" },
		{ "music_corn_own_1_groove", "music_corn_own_2_drive", "music_corn_own_3_tune", "music_corn_own_4_wild", "music_corn_own_5_boss" },
		{ "music_corn_b_own_1_groove", "music_corn_b_own_2_drive", "music_corn_b_own_3_tune", "music_corn_b_own_4_wild", "music_corn_b_own_5_boss" },
		{ "music_airport_own_1_groove", "music_airport_own_2_drive", "music_airport_own_3_tune", "music_airport_own_4_wild", "music_airport_own_5_boss" },
		{ "music_airport_b_own_1_groove", "music_airport_b_own_2_drive", "music_airport_b_own_3_tune", "music_airport_b_own_4_wild", "music_airport_b_own_5_boss" },
		{ "music_ski_own_1_groove", "music_ski_own_2_drive", "music_ski_own_3_tune", "music_ski_own_4_wild", "music_ski_own_5_boss" },
		{ "music_ski_b_own_1_groove", "music_ski_b_own_2_drive", "music_ski_b_own_3_tune", "music_ski_b_own_4_wild", "music_ski_b_own_5_boss" },
		{ "music_moon_b_own_1_groove", "music_moon_b_own_2_drive", "music_moon_b_own_3_tune", "music_moon_b_own_4_wild", "music_moon_b_own_5_boss" } };

	/** First is the first piece, Second the one for every other wave. Races have their own music and only use the background. */
	struct FPlace { FName Map; int32 First, Second; FName Around; };
	const FPlace Places[] = {
		{ "Coast", 0, 1, "beach_loop" }, { "Redwater", 2, 3, "redwater_loop" }, { "Dam", 4, 5, "dam_loop" },
		{ "Ship", 6, 7, "beach_loop" }, { "Corn", 8, 9, "place_corn_loop" }, { "Airport", 10, 11, "place_airport_loop" }, { "Ski", 12, 13, "place_ski_loop" }, { "Moon", 14, 15, "place_moon_loop" },
		{ "Park", 12, 13, "place_park_loop" }, { "City", 10, 11, "place_city_loop" }, { "Nap", 14, 15, "place_nap_loop" }, // only on a Road Trip
		{ "SaltRush", 0, 1, "beach_loop" }, { "PipeDream", 2, 3, "redwater_loop" }, { "DownTheDrain", 4, 5, "dam_loop" }, { "AbandonShip", 1, 0, "beach_loop" },
		{ "ShortCut", 3, 2, "place_corn_loop" }, { "FinalBoardingCall", 0, 1, "place_airport_loop" }, { "BlackRun", 5, 4, "place_ski_loop" } };
	/** Fallback pieces if a newer map's own music isn't imported yet. */
	const FPlace Before[FMapMusic::NewerMaps] = {
		{ "Ship", 1, 0, "beach_loop" },
		{ "Corn", 3, 2, "place_corn_loop" }, // coconut hooves and a jaw harp
		{ "Airport", 0, 1, "place_airport_loop" },
		{ "Ski", 5, 4, "place_ski_loop" }, // a polka
		{ "Moon", 1, 4, "place_moon_loop" } }; // a vibraphone looking out to sea
	/** What plays instead of a map's earlier piece. New came from Google's Flow Music and beat the piece in a blind test. Own was written for this game and is played by recorded instruments that may be sold with it, see docs/music-rights.md.
	 * For another one, add its five names at the end of Music, its number here, its name under "Battle music" below, and its rows in sounds.csv. */
	struct FSong { int32 Old, New, Own; };
	const FSong Songs[] = { { 0, 18, 31 }, { 1, 19, 32 }, { 2, 20, 33 }, { 3, 21, 34 }, { 4, 22, 35 }, { 5, 23, 36 }, { 6, 16, 37 }, { 7, 17, 38 }, { 8, 24, 39 }, { 9, 25, 40 }, { 10, 26, 41 }, { 11, 27, 42 }, { 12, 28, 43 }, { 13, 29, 44 }, { 15, 30, 45 } }; // the moon's first piece won its test
	const FPlace& PlaceOf(FName Map)
	{
		for (const FPlace& P : Places) if (P.Map == Map) return P;
		return Places[0];
	}
	/** The piece of this place, or the song that plays instead of it. */
	int32 Now(int32 Piece)
	{
		for (const FSong& S : Songs) if (S.Old == Piece) return FMapMusic::bOwnSongs ? S.Own : S.New;
		return Piece;
	}
}

int32 FMapMusic::PieceFor(FName Map, int32 Wave, bool bLast)
{
	if (OnlyPiece > 0) return FMath::Min(OnlyPiece, Pieces) - 1;
	const FPlace& P = PlaceOf(Map);
	return Now(bSecondPiece && !bLast && Wave > 0 && Wave % 2 == 0 ? P.Second : P.First);
}

int32 FMapMusic::Instead(FName Map, int32 Piece)
{
	if (FModeMusic::IsPiece(Piece)) return FModeMusic::Instead(Piece);
	for (const FSong& S : Songs)
	{
		if (S.Own == Piece) return S.New;
		if (S.New == Piece) return S.Old;
	}
	for (const FPlace& B : Before) if (B.Map == Map) for (const FPlace& P : Places) if (P.Map == Map) return Piece == P.First ? B.First : Piece == P.Second ? B.Second : 0;
	return 0;
}

FName FMapMusic::Layer(int32 Piece, int32 Which) { return FModeMusic::IsPiece(Piece) ? FModeMusic::Layer(Piece, Which) : Music[FMath::Clamp(Piece, 0, Pieces - 1)][FMath::Clamp(Which, 0, Layers - 1)]; }

const TArray<FName>& FMapMusic::Titles()
{
	static const TArray<FName> All = { "music_title", "music_title_new", "music_title_own" };
	return All;
}

FName FMapMusic::Title()
{
	const auto There = [](int32 I) { return FPackageName::DoesPackageExist(TEXT("/Game/Art/Sound/") + Titles()[I].ToString()); };
	static const bool bOwnThere = There(2);
	if (bOwnSongs && bOwnThere) return Titles()[2];
#if PLATFORM_IOS
	return Titles()[1];
#else
	static const bool bThere = There(1);
	return Titles()[bThere];
#endif
}

FName FMapMusic::Surroundings(FName Map) { return OnlySurroundings > 0 && AllSurroundings().IsValidIndex(OnlySurroundings - 1) ? AllSurroundings()[OnlySurroundings - 1] : PlaceOf(Map).Around; }

const TArray<FName>& FMapMusic::AllSurroundings()
{
	static const TArray<FName> All = { "beach_loop", "redwater_loop", "dam_loop", "place_corn_loop", "place_airport_loop", "place_ski_loop", "place_moon_loop", "place_park_loop", "place_city_loop", "place_nap_loop" };
	return All;
}

bool FMapMusic::IsFor(FName Sound, FName Map)
{
	if (FModeMusic::Has(Sound)) return false; // the modes bring theirs when they want to hear them
	// Called for every row of the sound catalogue, most of which have no map restriction.
	static const TMap<FName, int32> ByLayer = []
	{
		TMap<FName, int32> Out;
		for (int32 i = 0; i < Pieces; ++i) for (const FName& L : Music[i]) Out.Add(L, i);
		return Out;
	}();
	if (const int32* I = ByLayer.Find(Sound))
	{
		const FPlace& P = PlaceOf(Map);
		return *I == Now(P.First) || *I == Now(P.Second);
	}
	if (Titles().Contains(Sound)) return Sound == Title();
	return !AllSurroundings().Contains(Sound) || Sound == PlaceOf(Map).Around;
}

namespace
{
	static FTunePageMaker Lines(TEXT("Sound"), 51, [](FTunePage& P, UTunePanel&)
	{
		P.Choice(TEXT("Songs of the maps and menus"), "OwnSongs", [] { return TArray<FString>{ TEXT("From Flow Music"), TEXT("The game's own") }; }, [] { return int32(FMapMusic::bOwnSongs); }, [](int32 I) { FMapMusic::bOwnSongs = I != 0; }).Starts(1);
#if PLATFORM_IOS
		// Phone builds omit the 15 replaced old pieces, so only list the pieces that are there (Moon's 1st piece, 15 new songs, 15 own songs).
		static const int32 PhonePieces[] = { 0, 19, 20, 21, 22, 23, 24, 17, 18, 25, 26, 27, 28, 29, 30, 15, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46 };
		P.Choice(TEXT("Battle music"), "MapMusicPhone", [] { return TArray<FString>{ TEXT("This map's own"),
			TEXT("The coast"), TEXT("The coast, second piece"), TEXT("Redwater"), TEXT("Redwater, second piece"),
			TEXT("The dam"), TEXT("The dam, second piece"), TEXT("The ship"), TEXT("The ship, second piece"),
			TEXT("Corn field"), TEXT("Corn field, second piece"), TEXT("Airport"), TEXT("Airport, second piece"),
			TEXT("Ski valley"), TEXT("Ski valley, second piece"), TEXT("Moon"), TEXT("Moon, second piece"),
			TEXT("The coast, own song"), TEXT("The coast, second own song"), TEXT("Redwater, own song"), TEXT("Redwater, second own song"), TEXT("The dam, own song"), TEXT("The dam, second own song"), TEXT("The ship, own song"), TEXT("The ship, second own song"), TEXT("Corn field, own song"), TEXT("Corn field, second own song"), TEXT("Airport, own song"), TEXT("Airport, second own song"), TEXT("Ski valley, own song"), TEXT("Ski valley, second own song"), TEXT("Moon, second own song") }; },
			[] { for (int32 i = 0; i < int32(UE_ARRAY_COUNT(PhonePieces)); ++i) if (PhonePieces[i] == FMapMusic::OnlyPiece) return i; return 0; },
			[](int32 I) { FMapMusic::OnlyPiece = PhonePieces[FMath::Clamp(I, 0, int32(UE_ARRAY_COUNT(PhonePieces)) - 1)]; }).Starts(0);
#else
		P.Choice(TEXT("Battle music"), "MapMusic", [] { return TArray<FString>{ TEXT("This map's own"), TEXT("The coast"), TEXT("The coast, second piece"), TEXT("Redwater"), TEXT("Redwater, second piece"), TEXT("The dam"), TEXT("The dam, second piece"),
			TEXT("The ship"), TEXT("The ship, second piece"), TEXT("Corn field"), TEXT("Corn field, second piece"), TEXT("Airport"), TEXT("Airport, second piece"), TEXT("Ski valley"), TEXT("Ski valley, second piece"), TEXT("Moon"), TEXT("Moon, second piece"), TEXT("The ship, new song"), TEXT("The ship, new second song"), TEXT("The coast, new song"), TEXT("The coast, new second song"),
			TEXT("Redwater, new song"), TEXT("Redwater, new second song"), TEXT("The dam, new song"), TEXT("The dam, new second song"), TEXT("Corn field, new song"), TEXT("Corn field, new second song"), TEXT("Airport, new song"), TEXT("Airport, new second song"), TEXT("Ski valley, new song"), TEXT("Ski valley, new second song"), TEXT("Moon, new second song"),
			TEXT("The coast, own song"), TEXT("The coast, second own song"), TEXT("Redwater, own song"), TEXT("Redwater, second own song"), TEXT("The dam, own song"), TEXT("The dam, second own song"), TEXT("The ship, own song"), TEXT("The ship, second own song"), TEXT("Corn field, own song"), TEXT("Corn field, second own song"), TEXT("Airport, own song"), TEXT("Airport, second own song"), TEXT("Ski valley, own song"), TEXT("Ski valley, second own song"), TEXT("Moon, second own song") }; },
			[] { return FMapMusic::OnlyPiece; }, [](int32 I) { FMapMusic::OnlyPiece = I; }).Starts(0);
#endif
		P.Switch(TEXT("Another piece of music in every second wave"), "MapMusicSecond", [] { return FMapMusic::bSecondPiece; }, [](bool b) { FMapMusic::bSecondPiece = b; }).Starts(1);
		P.Choice(TEXT("Background"), "MapSurroundings", [] { return TArray<FString>{ TEXT("This place's own"), TEXT("Beach"), TEXT("Desert wind"), TEXT("Cold lake"), TEXT("Corn field"), TEXT("Airport"), TEXT("Mountains"), TEXT("Moon") }; },
			[] { return FMapMusic::OnlySurroundings; }, [](int32 I) { FMapMusic::OnlySurroundings = I; }).Starts(0);
		P.Number(TEXT("Background: how loud"), TEXT("%"), "MapSurroundingsVolume", 10, 0, 400, 0, [] { return FMapMusic::Volume * 100.0; }, [](double V) { FMapMusic::Volume = V / 100.0; }).Starts(100);
	});
}
