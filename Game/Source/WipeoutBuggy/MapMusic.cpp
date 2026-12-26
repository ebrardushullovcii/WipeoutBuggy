// The music and the background of every map. All files come from art/sound. The import only takes sounds whose full name stands in the code in quotes, so every name is written out here.
#include "MapMusic.h"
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
		{ "music_moon_b_new_1_groove", "music_moon_b_new_2_drive", "music_moon_b_new_3_tune", "music_moon_b_new_4_wild", "music_moon_b_new_5_boss" } };

	/** First is the first piece, Second the one for every other wave. Races have their own music and only use the background. */
	struct FPlace { FName Map; int32 First, Second; FName Around; };
	const FPlace Places[] = {
		{ "Coast", 0, 1, "beach_loop" }, { "Redwater", 2, 3, "redwater_loop" }, { "Dam", 4, 5, "dam_loop" },
		{ "Ship", 6, 7, "beach_loop" }, { "Corn", 8, 9, "place_corn_loop" }, { "Airport", 10, 11, "place_airport_loop" }, { "Ski", 12, 13, "place_ski_loop" }, { "Moon", 14, 15, "place_moon_loop" },
		{ "SaltRush", 0, 1, "beach_loop" }, { "PipeDream", 2, 3, "redwater_loop" }, { "DownTheDrain", 4, 5, "dam_loop" }, { "AbandonShip", 1, 0, "beach_loop" },
		{ "ShortCut", 3, 2, "place_corn_loop" }, { "FinalBoardingCall", 0, 1, "place_airport_loop" }, { "BlackRun", 5, 4, "place_ski_loop" } };
	/** Before the newer maps had their own music they borrowed the pieces that fit them best. F1 brings those back, in the order of FMapMusic::bBorrow. */
	const FPlace Before[FMapMusic::NewerMaps] = {
		{ "Ship", 1, 0, "beach_loop" },
		{ "Corn", 3, 2, "place_corn_loop" }, // coconut hooves and a jaw harp
		{ "Airport", 0, 1, "place_airport_loop" },
		{ "Ski", 5, 4, "place_ski_loop" }, // a polka
		{ "Moon", 1, 4, "place_moon_loop" } }; // a vibraphone looking out to sea
	/** Songs that beat a map's own piece in a blind test and play instead of it. Map is the place in FMapMusic::bEarlier. For another one, add its five names at the end of Music, a row here, its name under "Battle music" and its map's line in F1 below, and its rows in sounds.csv. */
	struct FSong { int32 Map, Old, New; };
	const FSong Songs[] = { { 0, 0, 18 }, { 0, 1, 19 }, { 3, 6, 16 }, { 3, 7, 17 }, { 1, 2, 20 }, { 1, 3, 21 }, { 2, 4, 22 }, { 2, 5, 23 }, { 4, 8, 24 }, { 4, 9, 25 }, { 5, 10, 26 }, { 5, 11, 27 }, { 6, 12, 28 }, { 6, 13, 29 },
		{ 7, 15, 30 } }; // the moon's first piece won its test
	const FPlace& PlaceOf(FName Map)
	{
		for (int32 i = 0; i < FMapMusic::NewerMaps; ++i) if (Before[i].Map == Map && (FMapMusic::bBorrowAll || FMapMusic::bBorrow[i])) return Before[i];
		for (const FPlace& P : Places) if (P.Map == Map) return P;
		return Places[0];
	}
	/** The piece of this place, or the new song that replaced it. Borrowed music stays what it was. */
	int32 Now(const FPlace& P, int32 Piece)
	{
		for (const FPlace& B : Before) if (&B == &P) return Piece;
		for (const FSong& S : Songs) if (S.Old == Piece && !FMapMusic::bEarlier[S.Map]) return S.New;
		return Piece;
	}
}

int32 FMapMusic::PieceFor(FName Map, int32 Wave, bool bLast)
{
	if (OnlyPiece > 0) return FMath::Min(OnlyPiece, Pieces) - 1;
	const FPlace& P = PlaceOf(Map);
	return Now(P, bSecondPiece && !bLast && Wave > 0 && Wave % 2 == 0 ? P.Second : P.First);
}

int32 FMapMusic::Instead(FName Map, int32 Piece)
{
	for (const FSong& S : Songs) if (S.New == Piece) return S.Old;
	for (const FPlace& B : Before) if (B.Map == Map) for (const FPlace& P : Places) if (P.Map == Map) return Piece == P.First ? B.First : Piece == P.Second ? B.Second : 0;
	return 0;
}

FName FMapMusic::Layer(int32 Piece, int32 Which) { return Music[FMath::Clamp(Piece, 0, Pieces - 1)][FMath::Clamp(Which, 0, Layers - 1)]; }

const TArray<FName>& FMapMusic::Titles()
{
	static const TArray<FName> All = { "music_title", "music_title_new" };
	return All;
}

FName FMapMusic::Title()
{
	static const bool bThere = FPackageName::DoesPackageExist(TEXT("/Game/Art/Sound/") + Titles()[1].ToString());
	return Titles()[bThere && !bEarlierTitle];
}

FName FMapMusic::Surroundings(FName Map) { return OnlySurroundings > 0 && AllSurroundings().IsValidIndex(OnlySurroundings - 1) ? AllSurroundings()[OnlySurroundings - 1] : PlaceOf(Map).Around; }

const TArray<FName>& FMapMusic::AllSurroundings()
{
	static const TArray<FName> All = { "beach_loop", "redwater_loop", "dam_loop", "place_corn_loop", "place_airport_loop", "place_ski_loop", "place_moon_loop" };
	return All;
}

bool FMapMusic::IsFor(FName Sound, FName Map)
{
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
		return *I == Now(P, P.First) || *I == Now(P, P.Second);
	}
	if (Titles().Contains(Sound)) return Sound == Title();
	return !AllSurroundings().Contains(Sound) || Sound == PlaceOf(Map).Around;
}

namespace
{
	static FTunePageMaker Lines(TEXT("Sound"), 51, [](FTunePage& P, UTunePanel&)
	{
		P.Choice(TEXT("Battle music"), "MapMusic", [] { return TArray<FString>{ TEXT("This map's own"), TEXT("The coast"), TEXT("The coast, second piece"), TEXT("Redwater"), TEXT("Redwater, second piece"), TEXT("The dam"), TEXT("The dam, second piece"),
			TEXT("The ship"), TEXT("The ship, second piece"), TEXT("Corn field"), TEXT("Corn field, second piece"), TEXT("Airport"), TEXT("Airport, second piece"), TEXT("Ski valley"), TEXT("Ski valley, second piece"), TEXT("Moon"), TEXT("Moon, second piece"), TEXT("The ship, new song"), TEXT("The ship, new second song"), TEXT("The coast, new song"), TEXT("The coast, new second song"),
			TEXT("Redwater, new song"), TEXT("Redwater, new second song"), TEXT("The dam, new song"), TEXT("The dam, new second song"), TEXT("Corn field, new song"), TEXT("Corn field, new second song"), TEXT("Airport, new song"), TEXT("Airport, new second song"), TEXT("Ski valley, new song"), TEXT("Ski valley, new second song"), TEXT("Moon, new second song") }; },
			[] { return FMapMusic::OnlyPiece; }, [](int32 I) { FMapMusic::OnlyPiece = I; }).Starts(0);
		P.Switch(TEXT("Another piece of music in every second wave"), "MapMusicSecond", [] { return FMapMusic::bSecondPiece; }, [](bool b) { FMapMusic::bSecondPiece = b; }).Starts(1);
		const auto NewSongs = [&P](const TCHAR* Name, const char* Key, int32 Map) { P.Choice(Name, Key, [] { return TArray<FString>{ TEXT("New"), TEXT("The ones before") }; }, [Map] { return int32(FMapMusic::bEarlier[Map]); }, [Map](int32 I) { FMapMusic::bEarlier[Map] = I == 1; }).Starts(0); };
		NewSongs(TEXT("The coast's music"), "MapMusicSongCoast", 0);
		NewSongs(TEXT("Redwater's music"), "MapMusicSongRedwater", 1);
		NewSongs(TEXT("The dam's music"), "MapMusicSongDam", 2);
		NewSongs(TEXT("The ship's music"), "MapMusicSongShip", 3);
		NewSongs(TEXT("The corn field's music"), "MapMusicSongCorn", 4);
		NewSongs(TEXT("The airport's music"), "MapMusicSongAirport", 5);
		NewSongs(TEXT("The ski valley's music"), "MapMusicSongSki", 6);
		NewSongs(TEXT("The moon's second piece"), "MapMusicSongMoon", 7);
		P.Choice(TEXT("The menus' music"), "MapMusicSongTitle", [] { return TArray<FString>{ TEXT("New"), TEXT("The one before") }; }, [] { return int32(FMapMusic::bEarlierTitle); }, [](int32 I) { FMapMusic::bEarlierTitle = I == 1; }).Starts(0);
		P.Switch(TEXT("Newer maps: all play the music they borrowed before"), "MapMusicBorrowAll", [] { return FMapMusic::bBorrowAll; }, [](bool b) { FMapMusic::bBorrowAll = b; }).Starts(0);
		P.Switch(TEXT("The ship: borrowed music"), "MapMusicBorrowShip", [] { return FMapMusic::bBorrow[0]; }, [](bool b) { FMapMusic::bBorrow[0] = b; }).Starts(0);
		P.Switch(TEXT("Corn field: borrowed music"), "MapMusicBorrowCorn", [] { return FMapMusic::bBorrow[1]; }, [](bool b) { FMapMusic::bBorrow[1] = b; }).Starts(0);
		P.Switch(TEXT("Airport: borrowed music"), "MapMusicBorrowAirport", [] { return FMapMusic::bBorrow[2]; }, [](bool b) { FMapMusic::bBorrow[2] = b; }).Starts(0);
		P.Switch(TEXT("Ski valley: borrowed music"), "MapMusicBorrowSki", [] { return FMapMusic::bBorrow[3]; }, [](bool b) { FMapMusic::bBorrow[3] = b; }).Starts(0);
		P.Switch(TEXT("Moon: borrowed music"), "MapMusicBorrowMoon", [] { return FMapMusic::bBorrow[4]; }, [](bool b) { FMapMusic::bBorrow[4] = b; }).Starts(0);
		P.Choice(TEXT("Background"), "MapSurroundings", [] { return TArray<FString>{ TEXT("This place's own"), TEXT("Beach"), TEXT("Desert wind"), TEXT("Cold lake"), TEXT("Corn field"), TEXT("Airport"), TEXT("Mountains"), TEXT("Moon") }; },
			[] { return FMapMusic::OnlySurroundings; }, [](int32 I) { FMapMusic::OnlySurroundings = I; }).Starts(0);
		P.Number(TEXT("Background: how loud"), TEXT("%"), "MapSurroundingsVolume", 10, 0, 400, 0, [] { return FMapMusic::Volume * 100.0; }, [](double V) { FMapMusic::Volume = V / 100.0; }).Starts(100);
	});
}
