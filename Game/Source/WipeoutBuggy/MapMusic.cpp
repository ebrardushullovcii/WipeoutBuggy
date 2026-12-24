// The music and the background of every map. All files come from art/sound. The import only takes sounds whose full name stands in the code in quotes, so every name is written out here.
#include "MapMusic.h"
#include "TunePanel.h"

namespace
{
	const FName Music[FMapMusic::Pieces][FMapMusic::Layers] = {
		{ "music_battle_1_groove", "music_battle_2_drive", "music_battle_3_tune", "music_battle_4_wild", "music_battle_5_boss" },
		{ "music_battle_b_1_groove", "music_battle_b_2_drive", "music_battle_b_3_tune", "music_battle_b_4_wild", "music_battle_b_5_boss" },
		{ "music_redwater_1_groove", "music_redwater_2_drive", "music_redwater_3_tune", "music_redwater_4_wild", "music_redwater_5_boss" },
		{ "music_redwater_b_1_groove", "music_redwater_b_2_drive", "music_redwater_b_3_tune", "music_redwater_b_4_wild", "music_redwater_b_5_boss" },
		{ "music_dam_1_groove", "music_dam_2_drive", "music_dam_3_tune", "music_dam_4_wild", "music_dam_5_boss" },
		{ "music_dam_b_1_groove", "music_dam_b_2_drive", "music_dam_b_3_tune", "music_dam_b_4_wild", "music_dam_b_5_boss" } };

	/** First is the first piece, Second the one for every other wave. Races have their own music and only use the background. */
	struct FPlace { FName Map; int32 First, Second; FName Around; };
	const FPlace Places[] = {
		{ "Coast", 0, 1, "beach_loop" }, { "Redwater", 2, 3, "redwater_loop" }, { "Dam", 4, 5, "dam_loop" },
		// The new maps have no music of their own yet and borrow the pieces that fit them best.
		{ "Ship", 1, 0, "beach_loop" },
		{ "Corn", 3, 2, "place_corn_loop" }, // coconut hooves and a jaw harp
		{ "Airport", 0, 1, "place_airport_loop" },
		{ "Ski", 5, 4, "place_ski_loop" }, // a polka
		{ "Moon", 1, 4, "place_moon_loop" }, // a vibraphone looking out to sea
		{ "SaltRush", 0, 1, "beach_loop" }, { "PipeDream", 2, 3, "redwater_loop" }, { "DownTheDrain", 4, 5, "dam_loop" }, { "AbandonShip", 1, 0, "beach_loop" },
		{ "ShortCut", 3, 2, "place_corn_loop" }, { "FinalBoardingCall", 0, 1, "place_airport_loop" }, { "BlackRun", 5, 4, "place_ski_loop" } };
	const FPlace& PlaceOf(FName Map) { for (const FPlace& P : Places) if (P.Map == Map) return P; return Places[0]; }
}

int32 FMapMusic::PieceFor(FName Map, int32 Wave, bool bLast)
{
	if (OnlyPiece > 0) return FMath::Min(OnlyPiece, Pieces) - 1;
	const FPlace& P = PlaceOf(Map);
	return bSecondPiece && !bLast && Wave > 0 && Wave % 2 == 0 ? P.Second : P.First;
}

FName FMapMusic::Layer(int32 Piece, int32 Which) { return Music[FMath::Clamp(Piece, 0, Pieces - 1)][FMath::Clamp(Which, 0, Layers - 1)]; }

FName FMapMusic::Surroundings(FName Map) { return OnlySurroundings > 0 && AllSurroundings().IsValidIndex(OnlySurroundings - 1) ? AllSurroundings()[OnlySurroundings - 1] : PlaceOf(Map).Around; }

const TArray<FName>& FMapMusic::AllSurroundings()
{
	static const TArray<FName> All = { "beach_loop", "redwater_loop", "dam_loop", "place_corn_loop", "place_airport_loop", "place_ski_loop", "place_moon_loop" };
	return All;
}

bool FMapMusic::IsFor(FName Sound, FName Map)
{
	const FPlace& P = PlaceOf(Map);
	if (AllSurroundings().Contains(Sound)) return Sound == P.Around;
	for (int32 i = 0; i < Pieces; ++i) for (const FName& L : Music[i]) if (L == Sound) return i == P.First || i == P.Second;
	return true;
}

namespace
{
	static FTunePageMaker Lines(TEXT("Sound"), 51, [](FTunePage& P, UTunePanel&)
	{
		P.Choice(TEXT("Battle music"), "MapMusic", [] { return TArray<FString>{ TEXT("This map's own"), TEXT("The coast"), TEXT("The coast, second piece"), TEXT("Redwater"), TEXT("Redwater, second piece"), TEXT("The dam"), TEXT("The dam, second piece") }; },
			[] { return FMapMusic::OnlyPiece; }, [](int32 I) { FMapMusic::OnlyPiece = I; }).Starts(0);
		P.Switch(TEXT("Another piece of music in every second wave"), "MapMusicSecond", [] { return FMapMusic::bSecondPiece; }, [](bool b) { FMapMusic::bSecondPiece = b; }).Starts(1);
		P.Choice(TEXT("Background"), "MapSurroundings", [] { return TArray<FString>{ TEXT("This place's own"), TEXT("Beach"), TEXT("Desert wind"), TEXT("Cold lake"), TEXT("Corn field"), TEXT("Airport"), TEXT("Mountains"), TEXT("Moon") }; },
			[] { return FMapMusic::OnlySurroundings; }, [](int32 I) { FMapMusic::OnlySurroundings = I; }).Starts(0);
		P.Number(TEXT("Background: how loud"), TEXT("%"), "MapSurroundingsVolume", 10, 0, 400, 0, [] { return FMapMusic::Volume * 100.0; }, [](double V) { FMapMusic::Volume = V / 100.0; }).Starts(100);
	});
}
