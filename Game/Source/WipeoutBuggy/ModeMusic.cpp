// The import only takes sounds whose full name stands in the code in quotes, so every name is written out here.
#include "ModeMusic.h"
#include "MapMusic.h"
#include "Misc/PackageName.h"
#include "TunePanel.h"

namespace
{
	const FName Songs[FModeMusic::Pieces][FMapMusic::Layers] = {
		{ "music_tide_1_groove", "music_tide_2_drive", "music_tide_3_tune", "music_tide_4_wild", "music_tide_5_boss" },
		{ "music_tide_b_1_groove", "music_tide_b_2_drive", "music_tide_b_3_tune", "music_tide_b_4_wild", "music_tide_b_5_boss" },
		{ "music_tide_king_1_groove", "music_tide_king_2_drive", "music_tide_king_3_tune", "music_tide_king_4_wild", "music_tide_king_5_boss" },
		{ "music_trip_1_groove", "music_trip_2_drive", "music_trip_3_tune", "music_trip_4_wild", "music_trip_5_boss" },
		{ "music_trip_b_1_groove", "music_trip_b_2_drive", "music_trip_b_3_tune", "music_trip_b_4_wild", "music_trip_b_5_boss" },
		{ "music_trip_last_1_groove", "music_trip_last_2_drive", "music_trip_last_3_tune", "music_trip_last_4_wild", "music_trip_last_5_boss" },
		{ "music_trip_coast_1_groove", "music_trip_coast_2_drive", "music_trip_coast_3_tune", "music_trip_coast_4_wild", "music_trip_coast_5_boss" },
		{ "music_trip_redwater_1_groove", "music_trip_redwater_2_drive", "music_trip_redwater_3_tune", "music_trip_redwater_4_wild", "music_trip_redwater_5_boss" },
		{ "music_trip_dam_1_groove", "music_trip_dam_2_drive", "music_trip_dam_3_tune", "music_trip_dam_4_wild", "music_trip_dam_5_boss" },
		{ "music_trip_ship_1_groove", "music_trip_ship_2_drive", "music_trip_ship_3_tune", "music_trip_ship_4_wild", "music_trip_ship_5_boss" },
		{ "music_trip_corn_1_groove", "music_trip_corn_2_drive", "music_trip_corn_3_tune", "music_trip_corn_4_wild", "music_trip_corn_5_boss" },
		{ "music_trip_airport_1_groove", "music_trip_airport_2_drive", "music_trip_airport_3_tune", "music_trip_airport_4_wild", "music_trip_airport_5_boss" },
		{ "music_trip_ski_1_groove", "music_trip_ski_2_drive", "music_trip_ski_3_tune", "music_trip_ski_4_wild", "music_trip_ski_5_boss" },
		{ "music_trip_moon_1_groove", "music_trip_moon_2_drive", "music_trip_moon_3_tune", "music_trip_moon_4_wild", "music_trip_moon_5_boss" },
		{ "music_trip_park_1_groove", "music_trip_park_2_drive", "music_trip_park_3_tune", "music_trip_park_4_wild", "music_trip_park_5_boss" },
		{ "music_trip_city_1_groove", "music_trip_city_2_drive", "music_trip_city_3_tune", "music_trip_city_4_wild", "music_trip_city_5_boss" },
		{ "music_trip_nap_1_groove", "music_trip_nap_2_drive", "music_trip_nap_3_tune", "music_trip_nap_4_wild", "music_trip_nap_5_boss" } };
	/** The number of each and, behind it, what the main game has in its place. */
	const FName Tunes[][2] = { { "music_tide_build", "music_build" }, { "music_tide_win", "music_win" }, { "music_tide_lose", "music_lose" }, { "music_trip_garage", "music_build" }, { "music_trip_win", "music_win" }, { "music_trip_lose", "music_lose" } };

	/** The map's first piece in MapMusic's table, its second is the next one. Lands keeps the same order as that table does, and the lands that no map has come behind and borrow. */
	constexpr int32 Maps = 8, Borrows[] = { 6, 5, 7 }; // the park takes the ski valley's polkas, the city the airport's pieces, the bed the moon's
	int32 PieceOf(int32 Land) { return (Land < Maps ? FMath::Max(Land, 0) : Borrows[FMath::Min(Land - Maps, int32(UE_ARRAY_COUNT(Borrows)) - 1)]) * 2; }
	int32 MapPiece(FName Place) { return PieceOf(FModeMusic::Lands().IndexOfByKey(Place)); }
}

const TArray<FName>& FModeMusic::Lands()
{
	static const TArray<FName> All = { "Coast", "Redwater", "Dam", "Ship", "Corn", "Airport", "Ski", "Moon", "Park", "City", "Nap" };
	return All;
}

int32 FModeMusic::TidePiece(FName Place, int32 Wave, bool bKing)
{
	if (OnlyTide > 0) return OnlyTide <= 3 ? Tide + OnlyTide - 1 : MapPiece(Place) + OnlyTide - 4;
	if (bKing) return TideKing;
	switch (FMath::Max(Wave - 1, 0) % 4) { case 0: return Tide; case 1: return MapPiece(Place); case 2: return TideB; default: return MapPiece(Place) + 1; }
}

int32 FModeMusic::TripPiece(FName Land, int32 Turn, bool bLast)
{
	const int32 Own = TripCoast + FMath::Max(Lands().IndexOfByKey(Land), 0);
	if (OnlyTrip > 0) return OnlyTrip == 1 ? Own : OnlyTrip <= 4 ? Trip + OnlyTrip - 2 : MapPiece(Land) + OnlyTrip - 5;
	if (bLast) return TripLast;
	// Which road song and which of the map's pieces come also depends on the land, so that two lands in a row don't bring the same ones.
	const int32 Side = (Own + FMath::Max(Turn - 1, 0) / 4) % 2;
	switch (FMath::Max(Turn - 1, 0) % 4) { case 0: return Own; case 1: return Trip + Side; case 2: return MapPiece(Land) + Side; default: return Trip + 1 - Side; }
}

FName FModeMusic::Layer(int32 Piece, int32 Which) { return Songs[FMath::Clamp(Piece - First, 0, Pieces - 1)][FMath::Clamp(Which, 0, FMapMusic::Layers - 1)]; }

float FModeMusic::GoesOnAt(float Played)
{
	constexpr float Part = 12.f, Song = 6.f * Part;
	const float At = FMath::Fmod(FMath::Max(Played, 0.f), Song);
	return FMath::Fmod(Part * FMath::FloorToFloat((At + Part - 4.f) / Part), Song);
}

bool FModeMusic::Has(FName Sound)
{
	static const TSet<FName> All = [] { TSet<FName> Out; for (const auto& Song : Songs) for (const FName& L : Song) Out.Add(L); return Out; }();
	return All.Contains(Sound);
}

int32 FModeMusic::Instead(int32 Piece)
{
	static constexpr int32 Before[] = { 0, 1, 0, 0, 1, 1 };
	return Piece >= TripCoast ? PieceOf(Piece - TripCoast) : Before[FMath::Clamp(Piece - First, 0, 5)];
}

FName FModeMusic::Tune(ETune Which)
{
	const FName* Names = Tunes[int32(Which)];
	static int8 There[UE_ARRAY_COUNT(Tunes)] = {}; // asked every frame, and looking on the disk takes time
	int8& Is = There[int32(Which)];
	if (!Is) Is = FPackageName::DoesPackageExist(TEXT("/Game/Art/Sound/") + Names[0].ToString()) ? 1 : 2;
	return Names[Is - 1];
}

namespace
{
	FTunePageMaker SongsPage(TEXT("Songs of the modes"), 52, [](FTunePage& P, UTunePanel&)
	{
		P.Group = ETuneGroup::More;
		P.Choice(TEXT("Tower Defense plays"), "TideSongs", [] { return TArray<FString>{ TEXT("All in turn"), TEXT("The guard of the sandcastle"), TEXT("The bucket brigade"), TEXT("The king dances"), TEXT("The island's map"), TEXT("The island's map, second piece") }; },
			[] { return FModeMusic::OnlyTide; }, [](int32 I) { FModeMusic::OnlyTide = I; }).Starts(0);
		P.Choice(TEXT("Survival plays"), "TripSongs", [] { return TArray<FString>{ TEXT("All in turn"), TEXT("The land's own song"), TEXT("Windows down"), TEXT("The night shift"), TEXT("The last exit"), TEXT("The land's map"), TEXT("The land's map, second piece") }; },
			[] { return FModeMusic::OnlyTrip; }, [](int32 I) { FModeMusic::OnlyTrip = I; }).Starts(0);
		P.Number(TEXT("Survival: the next song after"), TEXT("times"), "TripSongRounds", 1, 1, 10, 0, [] { return FModeMusic::TripRounds; }, [](double V) { FModeMusic::TripRounds = float(V); }).Starts(2);
		P.Switch(TEXT("Tower Defense: a song goes on where it stopped the last time"), "TideSongGoesOn", [] { return FModeMusic::bGoesOn; }, [](bool b) { FModeMusic::bGoesOn = b; }).Starts(1);
	});
}
