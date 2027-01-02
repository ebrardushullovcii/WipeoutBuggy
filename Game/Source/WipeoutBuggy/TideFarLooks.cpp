// What the islands with a rule of their own look like. TideLooks.cpp has the others and says what the fields are, TideFarIslands.cpp has the rules.
#include "TideLooks.h"
#include "TideFarIslands.h"

namespace TideGround
{
	FTheme Coast(); FTheme Lagoon(); FTheme Snow(); FTheme Dusk();

#define RED(Name) TEXT("Maps/Redwater/Meshes/" Name)
#define SKI(Name) TEXT("Maps/Ski/Meshes/" Name)
#define CORN(Name) TEXT("Maps/Corn/Meshes/" Name)
#define AIR(Name) TEXT("Maps/Airport/Meshes/" Name)
#define DAM(Name) TEXT("Maps/Dam/Meshes/" Name)
#define MOON(Name) TEXT("Maps/Moon/Meshes/" Name)
#define SHIP(Name) TEXT("Maps/Ship/Meshes/" Name)
	// A fair on a clear morning, a grey sea after rain, a street in the last gold of the day, works under a wide sky, and hills in the late afternoon.
	const FMood Fairday{ 6.3f, { 1, .88f, .72f }, 1.8f, { .94f, .92f, 1 }, { .32f, .3f, .2f }, { .66f, .86f, .96f }, { .3f, .6f, .94f }, { .05f, .24f, .74f }, .45f, .5f, .0026f, { .6f, .8f, .94f }, .2f, 6750, .03f, 1.02f, 0, -16 };
	const FMood Spray{ 5.6f, { 1, .92f, .8f }, 1.8f, { .84f, .93f, 1 }, { .24f, .32f, .34f }, { .78f, .88f, .9f }, { .36f, .62f, .76f }, { .08f, .28f, .56f }, .42f, .5f, .004f, { .68f, .82f, .88f }, .22f, 6700, .01f, .98f, 0, -30 };
	const FMood Golden{ 6.3f, { 1, .72f, .42f }, 1.75f, { .9f, .84f, .96f }, { .42f, .32f, .16f }, { 1, .74f, .44f }, { .66f, .62f, .76f }, { .1f, .22f, .6f }, .42f, .5f, .0026f, { .98f, .74f, .5f }, .24f, 6600, .01f, 1.04f, 0, 22 };
	const FMood Overtime{ 5.8f, { 1, .8f, .6f }, 1.8f, { .84f, .9f, 1 }, { .3f, .28f, .22f }, { .86f, .78f, .7f }, { .46f, .6f, .74f }, { .1f, .24f, .54f }, .42f, .5f, .0036f, { .78f, .76f, .76f }, .22f, 6600, 0, 1, 0, 12 };
	const FMood Vineyard{ 6.4f, { 1, .8f, .54f }, 1.75f, { .9f, .92f, 1 }, { .38f, .34f, .14f }, { 1, .82f, .58f }, { .44f, .66f, .88f }, { .06f, .24f, .68f }, .42f, .5f, .0028f, { .88f, .78f, .64f }, .2f, 6700, .01f, 1.03f, 0, 18 };

	const FMood Riviera{ 6.5f, { 1, .86f, .62f }, 1.8f, { .92f, .94f, 1 }, { .36f, .32f, .18f }, { .84f, .9f, .88f }, { .26f, .62f, .9f }, { .03f, .24f, .7f }, .44f, .5f, .0024f, { .74f, .84f, .9f }, .2f, 6700, .03f, 1.04f, 0, -10 };

	static FTheme Carousel()
	{
		FTheme T = Lagoon(); T.Mood = Fairday;
		T.LawnA = 0x52b04a; T.LawnB = 0xb0e06a; T.Shade = 0x2c9468; T.TrailA = 0xe59a86; T.TrailB = 0xf9cdb4; T.MudA = 0xa85a58; T.MudB = 0xd48a78; T.RockA = 0x84706c; T.RockB = 0xe8cdb4;
		T.Trees = { { TEXT("Maps/Airport/Plants/Blossom_##_LOD0"), 3, .8f, 1.1f, 10 }, { TEXT("Plants/Palm_##_LOD0"), 5, .8f, 1.1f, 12 } };
		T.Bushes = { { TEXT("Maps/Airport/Plants/Azalea_##_LOD0"), 3, .9f, 1.5f, 8 } };
		T.Flowers = { { TEXT("Maps/Airport/Plants/Tulip_##_LOD0"), 6, 1.2f, 1.9f, 3 } };
		T.Homes = { { { RED("Drum_beach_hut_0") }, 1.9f, 10, 4, 0 }, { { CORN("Popcorn_kettle") }, .8f, 10, 5, 0 }, { { RED("Drum_beach_hut_1") }, 1.9f, 10, 4, 0 }, { { TEXT("Map/Town_house_2") }, .8f, -604, 7, 0 }, { { RED("Drum_beach_hut_2") }, 1.9f, 10, 4, 0 } };
		T.Marks = { { { SHIP("Water_slide") }, { 1500, 180 }, 120, .62f, 120, 9, EWhere::Water }, { { SHIP("Duck_boat") }, { -40, 620 }, 40, 1.4f, 20, 6, EWhere::Water }, { { SHIP("Duck_boat") }, { 1510, 560 }, 130, 1.4f, 20, 6, EWhere::Water }, { { RED("Rubber_duck") }, { -60, 940 }, 60, 3.f, 50, 12, EWhere::Water },
			{ { TEXT("Props/PinballMachine") }, { 1345, 185 }, 200, 4.f, 10, 7 }, { { TEXT("Props/BouncyWhale") }, { 135, 480 }, 160, .95f, 10, 7 }, { { TEXT("Props/Popcorn_Cart") }, { 118, 905 }, 150, 4.f, 5, 5 }, { { SHIP("Beach_ball") }, { 1352, 885 }, 0, .65f, 10, 4 } };
		T.Gates = { { { CORN("Gate_County_Fair") }, 0, .06f, .55f, 60 } };
		T.Finds.Add({ { SHIP("Drum_Parasol_a") }, 1.f, 6, 3.4f, EWhere::Sand }); T.Finds.Add({ { SHIP("Drum_Parasol_b") }, 1.f, 6, 3.4f, EWhere::Meadow }); T.Finds.Add({ { SHIP("Flower_box") }, .9f, 8, 2.4f, EWhere::Rim, true }); T.Finds.Add({ { SHIP("Drum_Strawberry") }, 1.1f, 2, 3, EWhere::Meadow });
		return T;
	}
	static FTheme SteppingStones()
	{
		FTheme T = Coast(); T.Mood = Spray;
		T.LawnA = 0x6f9a5a; T.LawnB = 0xaec07a; T.Shade = 0x4b7f62; T.SandA = 0xd8cdb0; T.SandB = 0xe8dfc8; T.WetA = 0xa89f88; T.WetB = 0xb8b09a; T.DeepC = 0x7f8a80; T.TrailA = 0xa98a68; T.TrailB = 0xcfb48c; T.MudA = 0x6a5038; T.MudB = 0x8e7050; T.RockA = 0x56606a; T.RockB = 0xa4aca8;
		// A tower fills its rock, so nothing bigger than heather grows there.
		T.Trees = {}; T.Bushes = { { TEXT("Plants/Myrtle_##_LOD0"), 4, .5f, .9f, 8 } }; T.Flowers = { { TEXT("Plants/Poppy_##_LOD0"), 7, .9f, 1.3f, 6 } }; T.Groves = 6; T.Blades = 900; T.Drifts = 8;
		T.Homes = {};
		T.Marks = { { { TEXT("Map/Sunbreak_Light") }, { 1525, 640 }, 0, .8f, -240, 9, EWhere::Water }, { { SHIP("Wreck_2") }, { 50, 560 }, 250, .2f, 700, 12, EWhere::Water }, { { RED("Whale_skeleton") }, { 690, 960 }, 80, .5f, 0, 12, EWhere::Water }, { { RED("Fishing_boat_Hope") }, { 1480, 300 }, 200, 1.1f, 70, 7, EWhere::Water },
			{ { RED("Fishing_boat_Hope") }, { 130, 890 }, 60, 1.f, 70, 7, EWhere::Water }, { { RED("Submarine_Optimist") }, { 480, 60 }, 75, .6f, 260, 10, EWhere::Water }, { { SHIP("Duck_boat") }, { 1380, 980 }, 210, 1.3f, 20, 6, EWhere::Water }, { { SHIP("Lifeboat") }, { 390, 430 }, 120, .8f, 60, 6, EWhere::Water } };
		T.Finds = { { { RED("Drum_buoy_#") }, 1.5f, 12, 4, EWhere::Water }, { { RED("Rubber_duck") }, .75f, 3, 6, EWhere::Water }, { { RED("Rowing_boat_#") }, 1.5f, 5, 4, EWhere::Water }, { { RED("Regatta_boat_3") }, 1.3f, 4, 6, EWhere::Water } };
		T.Bridge = { 0x8a5a38, 0xb98a5a, 0x4f3626 };
		return T;
	}
	static FTheme GoldMile()
	{
		FTheme T = Dusk(); T.Mood = Golden;
		T.LawnA = 0x5fa84c; T.LawnB = 0xbcd86a; T.Shade = 0x2f8a6c; T.TrailA = 0xb8a69a; T.TrailB = 0xdccbb8; T.MudA = 0x8a6e62; T.MudB = 0xb0948a; T.RockA = 0x8a5f4c; T.RockB = 0xf0c48a;
		T.Trees = { { TEXT("Plants/Palm_##_LOD0"), 5, .95f, 1.3f, 12 }, { TEXT("Plants/Citrus_##_LOD0"), 3, .7f, .95f, 12 } };
		T.Homes = { { { TEXT("Map/Town_house_0") }, .8f, -604, 7, 0 }, { { TEXT("Map/Town_house_2") }, .8f, -604, 7, 0 }, { { DAM("Gift_Shop") }, .6f, 10, 7, 180 }, { { TEXT("Map/Town_house_1") }, .8f, -604, 7, 0 }, { { TEXT("Map/Town_house_0") }, .8f, -604, 7, 0 } };
		// Shops on both sides of the street and a fountain in the middle of it
		T.Marks = { { { TEXT("Map/Town_house_1") }, { 640, 150 }, 0, .7f, 20, 7 }, { { TEXT("Map/Town_house_2") }, { 880, 150 }, 0, .7f, 20, 7 }, { { TEXT("Props/Arcade") }, { 1345, 205 }, 190, 3.f, 10, 6 }, { { DAM("Gift_Shop") }, { 105, 740 }, 80, .42f, 10, 6 }, { { MOON("Popcorn_bucket") }, { 1360, 640 }, 180, .4f, 20, 6 },
			{ { DAM("Town_fountain_steps"), DAM("Town_fountain_fish") }, { 445, 745 }, 180, .5f, 0, 6 }, { { RED("Express_ferry") }, { 1540, 430 }, 165, .9f, 150, 12, EWhere::Water }, { { RED("Regatta_boat_5") }, { -50, 480 }, 30, 1.8f, 20, 6, EWhere::Water } };
		T.Finds = { { { SHIP("Flower_box") }, 1.f, 16, 2.4f, EWhere::Rim, true }, { { AIR("Bags_#_float") }, 1.2f, 10, 2.4f, EWhere::Rim }, { { AIR("Trolley_float") }, 1.6f, 6, 2.6f, EWhere::Meadow }, { { SHIP("Drum_Parasol_c") }, 1.f, 7, 3.4f, EWhere::Meadow }, { { SHIP("Drum_Lounger_a") }, 1.2f, 7, 2.4f, EWhere::Sand }, { { TEXT("Map/Parasol_1") }, 1.6f, 6, 3.6f, EWhere::Sand }, { { RED("Drum_buoy_#") }, 1.2f, 4, 4, EWhere::Water } };
		T.Stakes = TEXT("Map/Link_lamp"); T.StakeSize = 1.6f;
		return T;
	}
	static FTheme ExtensionCord()
	{
		FTheme T = Coast(); T.Mood = Overtime;
		T.LawnA = 0x7f9a54; T.LawnB = 0xbcbc6c; T.Shade = 0x567f5c; T.SandA = 0xd6ccb4; T.SandB = 0xe6dec8; T.TrailA = 0x86858c; T.TrailB = 0xaaa8ac; T.MudA = 0x4e4a4c; T.MudB = 0x706a68; T.RockA = 0x5c6068; T.RockB = 0xb4b2ac;
		T.Trees = { { TEXT("Maps/Dam/Plants/Fir_##_LOD0"), 2, .6f, .9f, 10 }, { TEXT("Maps/Dam/Plants/Birch_##_LOD0"), 3, .7f, 1.f, 10 } };
		T.Bushes = { { TEXT("Maps/Dam/Plants/Bush_##_LOD0"), 3, .9f, 1.5f, 6 }, { TEXT("Maps/Dam/Plants/Fern_##_LOD0"), 3, 1.2f, 2.f, 4 } };
		T.Dune = { { TEXT("Maps/Dam/Plants/Reed_##_LOD0"), 3, .9f, 1.5f, 6 } };
		T.Cover = { { TEXT("Maps/Dam/Plants/Tuft_##_LOD0"), 3, .8f, 1.5f, 4 }, { TEXT("Maps/Dam/Plants/Fern_##_LOD0"), 3, .6f, 1.1f, 4 }, { TEXT("Maps/Dam/Plants/Tuft_##_LOD0"), 3, .9f, 1.6f, 4 } };
		T.Flowers = { { TEXT("Maps/Redwater/Plants/Marigold_##_LOD0"), 3, .45f, .7f, 0 }, { TEXT("Plants/Poppy_##_LOD0"), 7, .9f, 1.3f, 6 } }; T.Groves = 26; T.Blades *= 2; T.Drifts *= 1.5f;
		T.Homes = { { { AIR("Hangar_0_float") }, .42f, 10, 9, 180 }, { { DAM("Guard_house") }, .8f, 10, 5, 180 }, { { AIR("Fuel_tanks_float") }, .42f, 10, 9, 0 }, { { DAM("Dam_Horn") }, .6f, 10, 6, 180 }, { { AIR("Hangar_1_float") }, .42f, 10, 9, 180 } };
		T.Marks = { { { DAM("Sluice_gate_1_steel"), DAM("Sluice_gate_1_ribs"), DAM("Sluice_gate_1_beacons") }, { 420, 105 }, 0, .5f, 250, 15 }, { { DAM("Sluice_gate_2_steel"), DAM("Sluice_gate_2_ribs"), DAM("Sluice_gate_2_beacons") }, { 1040, 100 }, 0, .5f, 250, 15 }, { { AIR("Test_engine") }, { 700, 905 }, 0, .6f, 20, 5 }, { { AIR("Radar_float") }, { 1365, 300 }, 200, .5f, 10, 5 },
			{ { TEXT("Map/Wind_pump") }, { 118, 520 }, 20, 1.f, 10, 4 }, { { DAM("Giant_plug") }, { 1530, 760 }, 210, 1.3f, 60, 10, EWhere::Water }, { { DAM("Stranded_barge") }, { -50, 420 }, 120, .6f, 120, 12, EWhere::Water } };
		T.Finds = { { { DAM("Drum_lost_cone") }, 1.7f, 16, 1.6f, EWhere::Rim }, { { DAM("Drum_lost_tv") }, 1.6f, 5, 3, EWhere::Meadow, true }, { { DAM("Drum_lost_fridge") }, 1.5f, 5, 3, EWhere::Meadow, true }, { { DAM("Drum_lost_gramophone") }, 1.6f, 3, 3, EWhere::Meadow, true }, { { DAM("Drum_wet_floor_sign") }, 1.6f, 4, 2.4f, EWhere::Rim, true }, { { RED("Rain_barrels") }, 1.3f, 5, 3, EWhere::Rim }, { { RED("Drum_buoy_#") }, 1.2f, 5, 4, EWhere::Water } };
		T.Stakes = AIR("Runway_lamp_float"); T.StakeSize = 2.2f;
		return T;
	}
	static FTheme Lookout()
	{
		FTheme T = Coast(); T.Mood = Vineyard;
		T.LawnA = 0x86ac40; T.LawnB = 0xdcd662; T.Shade = 0x4f8f48; T.TrailA = 0xdca070; T.TrailB = 0xf6d4a0; T.MudA = 0x8a5038; T.MudB = 0xb8805a; T.RockA = 0x8a6450; T.RockB = 0xe0b888;
		T.Trees = { { TEXT("Maps/Corn/Plants/Poplar_##_LOD0"), 1, .7f, 1.f, 10 }, { TEXT("Plants/Citrus_##_LOD0"), 3, .7f, .95f, 12 } };
		T.Bushes = { { TEXT("Plants/Myrtle_##_LOD0"), 4, 1.f, 1.6f, 12 } };
		T.Cover = { { TEXT("Maps/Corn/Plants/Tuft_##_LOD0"), 3, .8f, 1.5f, 4 }, { TEXT("Plants/Oats_##_LOD0"), 4, 1.f, 1.6f, 6 } };
		T.Homes = { { { CORN("Farm_0"), CORN("Farm_0_windows") }, .7f, 10, 7, 0 }, { { TEXT("Map/Town_house_1") }, .8f, -604, 7, 0 }, { { SKI("Church") }, .5f, 10, 6, 180 }, { { TEXT("Map/Wind_pump") }, .8f, 10, 4, 20 }, { { CORN("Farm_2"), CORN("Farm_2_windows") }, .7f, 10, 7, 0 } };
		T.Marks = { { { SKI("Gondola_station") }, { 120, 905 }, 150, .45f, 30, 8 }, { { RED("Lifeguard_chair") }, { 1000, 450 }, 180, 1.5f, 10, 3 }, { { CORN("Tractor") }, { 470, 745 }, 70, 1.4f, 10, 5 },
			{ { MOON("Ski_jumper") }, { 1368, 850 }, 200, .8f, 10, 4 }, { { RED("Sand_ferry") }, { 1550, 620 }, 20, .8f, 60, 12, EWhere::Water }, { { RED("Regatta_boat_5") }, { -40, 700 }, 30, 1.6f, 20, 6, EWhere::Water } };
		// Vines follow the slopes in rows
		T.Fields = { { { TEXT("Maps/Corn/Plants/Hedge_##_LOD0"), 2, .42f, .55f, 5 }, { 390, 610 }, { 120, 84 }, 17, 30 }, { { TEXT("Maps/Corn/Plants/Hedge_##_LOD0"), 2, .42f, .55f, 5 }, { 1010, 690 }, { 130, 56 }, 17, 30 }, { { TEXT("Maps/Corn/Plants/Hedge_##_LOD0"), 2, .42f, .55f, 5 }, { 190, 560 }, { 60, 110 }, 17, 30 } };
		T.Finds = { { { CORN("Drum_hay_bale") }, 1.8f, 7, 3, EWhere::Meadow }, { { RED("Rain_barrels") }, 1.4f, 10, 3, EWhere::Meadow }, { { CORN("Drum_milk_can") }, 1.5f, 5, 2, EWhere::Rim }, { { TEXT("Map/Parasol_1") }, 1.6f, 6, 3.6f, EWhere::Sand }, { { RED("Deck_chairs") }, 1.2f, 6, 3.6f, EWhere::Rim }, { { RED("Rowing_boat_#") }, 1.5f, 4, 4, EWhere::Sand }, { { RED("Drum_buoy_#") }, 1.2f, 4, 4, EWhere::Water } };
		return T;
	}

	static FTheme SpringCleaning()
	{
		FTheme T = Coast(); T.Mood = Fairday;
		T.LawnA = 0x74b04a; T.LawnB = 0xc8e070; T.Shade = 0x3f9464; T.TrailA = 0xb89a80; T.TrailB = 0xdcc4a4; T.MudA = 0x74583e; T.MudB = 0x9c7c58; T.RockA = 0x6e6e74; T.RockB = 0xc8c0ae;
		T.Trees = { { TEXT("Maps/Dam/Plants/Birch_##_LOD0"), 3, .7f, 1.f, 10 }, { TEXT("Maps/Airport/Plants/Blossom_##_LOD0"), 3, .8f, 1.1f, 10 } };
		T.Flowers = { { TEXT("Maps/Airport/Plants/Tulip_##_LOD0"), 6, 1.2f, 1.9f, 3 } };
		T.Homes = { { { DAM("Boat_House") }, .7f, 10, 8, 180 }, { { RED("Drum_beach_hut_0") }, 1.9f, 10, 4, 0 }, { { TEXT("Map/Town_house_0") }, .8f, -604, 7, 0 }, { { RED("Drum_beach_hut_2") }, 1.9f, 10, 4, 0 }, { { TEXT("Map/Town_house_2") }, .8f, -604, 7, 0 } };
		T.Marks = { { { RED("Express_ferry") }, { -60, 560 }, 15, .9f, 150, 12, EWhere::Water }, { { RED("Fishing_boat_Hope") }, { 1520, 620 }, 170, 1.2f, 70, 7, EWhere::Water }, { { RED("Fishing_boat_Hope") }, { 560, 1020 }, 80, 1.f, 70, 7, EWhere::Water }, { { DAM("Stranded_barge") }, { 1510, 930 }, 200, .6f, 120, 12, EWhere::Water },
			{ { RED("Bathtub") }, { 120, 420 }, 40, 2.f, 5, 4 }, { { DAM("Giant_plug_painted") }, { 1350, 640 }, 200, .6f, 10, 5 } };
		T.Finds = { { { DAM("Drum_lost_suitcase") }, 1.7f, 9, 2.4f, EWhere::Rim }, { { DAM("Drum_lost_boot") }, 1.7f, 6, 2.4f, EWhere::Rim }, { { DAM("Drum_lost_glasses") }, 1.7f, 4, 2.4f, EWhere::Sand }, { { RED("Rain_barrels") }, 1.3f, 7, 3, EWhere::Meadow }, { { RED("Rowing_boat_#") }, 1.5f, 7, 4, EWhere::Sand }, { { RED("Drum_buoy_#") }, 1.4f, 7, 4, EWhere::Water }, { { DAM("Drum_lost_duck") }, 1.6f, 3, 3, EWhere::Water } };
		return T;
	}
	static FTheme Iceberg()
	{
		FTheme T = Snow();
		// Bare blue ice all over, and no firs
		T.LawnA = 0xc2e2f4; T.LawnB = 0xeef8fe; T.Shade = 0x86bfe4; T.SandA = 0x9fd2ec; T.SandB = 0xc8e8f6; T.WetA = 0x6fb4dc; T.WetB = 0x86c4e6; T.DeepC = 0x3f8cc0; T.TrailA = 0x8fb4da; T.TrailB = 0xb4d0ec; T.MudA = 0x5f8cc4; T.MudB = 0x7ca6d6; T.RockA = 0x2f7fb8; T.RockB = 0xb8e4f6;
		T.Trees = {}; T.Bushes = { { SKI("Snow_heap_#"), 3, .5f, 1.f, 5 } }; T.Cover = {}; T.Groves = 8; T.Blades = 0;
		T.Stacks = {}; T.Homes = {};
		T.Marks = { { { SKI("Frozen_bar") }, { 740, 410 }, 180, 1.3f, 10, 5 }, { { TEXT("Stone/2") }, { 1590, 150 }, 30, 15.f, 500, 20, EWhere::Water }, { { TEXT("Stone/5") }, { 1700, 250 }, 80, 9.f, 300, 12, EWhere::Water }, { { SHIP("Wreck_2") }, { 60, 900 }, 250, .2f, 700, 12, EWhere::Water }, { { RED("Submarine_Optimist") }, { 760, 1020 }, 80, .6f, 260, 10, EWhere::Water }, { { SKI("Snowman_body"), SKI("Snowman_head_float"), SKI("Snowman_things") }, { 620, 680 }, 180, .3f, 40, 6 } };
		T.Finds = { { { SKI("Snowballs") }, 1.2f, 8, 3, EWhere::Rim }, { { SKI("Surfer_in_the_snow") }, 1.5f, 3, 3, EWhere::Rim }, { { SKI("Sledge") }, 1.7f, 5, 3, EWhere::Meadow }, { { SKI("Hockey_goal") }, 1.6f, 3, 3, EWhere::Meadow }, { { RED("Deck_chairs") }, 1.2f, 4, 3.6f, EWhere::Rim }, { { SKI("Snow_heap_#") }, 1.8f, 16, 6, EWhere::Water }, { { RED("Rubber_duck") }, 1.f, 3, 6, EWhere::Water } };
		return T;
	}

	// A clear blue hour: dark enough for a lighthouse, and light enough to see who comes.
	const FMood BlueHour{ 5.f, { 1, .62f, .5f }, 1.7f, { .56f, .62f, 1 }, { .24f, .22f, .34f }, { .96f, .5f, .5f }, { .34f, .3f, .66f }, { .03f, .06f, .3f }, .38f, .5f, .003f, { .5f, .4f, .66f }, .34f, 6500, .02f, 1.02f, 0, 40 };
	static FTheme LighthousePoint()
	{
		FTheme T = Dusk(); T.Mood = BlueHour; T.Starts = .7f;
		T.LawnA = 0x4f9a64; T.LawnB = 0x9ccf84; T.Shade = 0x2c7274; T.TrailA = 0xb89488; T.TrailB = 0xdcb8a4; T.MudA = 0x6a4a50; T.MudB = 0x8e6a68; T.RockA = 0x4c4a66; T.RockB = 0xb098a8;
		T.Homes = { { { TEXT("Map/Town_house_2") }, .8f, -604, 7, 0 }, { { RED("Drum_beach_hut_1") }, 1.9f, 10, 4, 0 }, { { TEXT("Map/Town_house_0") }, .8f, -604, 7, 0 }, { { DAM("Boat_House") }, .7f, 10, 8, 180 }, { { RED("Drum_beach_hut_2") }, 1.9f, 10, 4, 0 } };
		T.Marks = { { { TEXT("Map/Sunbreak_Light") }, { 740, 560 }, 0, .9f, 10, 8 }, { { SHIP("Wreck_2") }, { 60, 950 }, 250, .2f, 700, 12, EWhere::Water }, { { RED("Fishing_boat_Hope") }, { 1510, 560 }, 190, 1.2f, 70, 7, EWhere::Water }, { { RED("Fishing_boat_Hope") }, { -40, 420 }, 30, 1.1f, 70, 7, EWhere::Water }, { { RED("Submarine_Optimist") }, { 760, 1040 }, 80, .6f, 260, 10, EWhere::Water } };
		T.Finds.Add({ { AIR("Lamp_float") }, 1.2f, 10, 3, EWhere::Rim }); T.Finds.Add({ { RED("Drum_buoy_#") }, 1.5f, 8, 4, EWhere::Water });
		T.Stakes = TEXT("Map/Link_lamp"); T.StakeSize = 1.6f;
		return T;
	}
	static FTheme BargainBay()
	{
		FTheme T = Lagoon(); T.Mood = Fairday;
		T.LawnA = 0x6cb84c; T.LawnB = 0xc4e274; T.Shade = 0x34986c; T.TrailA = 0xd88c84; T.TrailB = 0xf4c0ac; T.MudA = 0x96564e; T.MudB = 0xc07c6c; T.RockA = 0x86706a; T.RockB = 0xf0ccb0;
		T.Homes = { { { TEXT("Map/Town_house_0") }, .8f, -604, 7, 0 }, { { DAM("Gift_Shop") }, .6f, 10, 7, 180 }, { { TEXT("Map/Town_house_1") }, .8f, -604, 7, 0 }, { { CORN("Popcorn_kettle") }, .8f, 10, 5, 0 }, { { TEXT("Map/Town_house_2") }, .8f, -604, 7, 0 } };
		T.Marks = { { { TEXT("Props/Popcorn_Cart") }, { 660, 290 }, 180, 4.f, 5, 5 }, { { TEXT("Props/Arcade") }, { 1360, 220 }, 200, 3.f, 10, 6 }, { { TEXT("Props/HandbagBig") }, { 120, 420 }, 160, 3.f, 5, 6 }, { { TEXT("Props/Arcade") }, { 130, 850 }, 150, 3.f, 10, 6 }, { { DAM("Gift_Shop") }, { 1350, 700 }, 130, .7f, 10, 5 }, { { AIR("Trolley_float") }, { 1550, 690 }, 215, 13.f, 60, 16, EWhere::Water }, { { AIR("Giant_suitcase_1_float") }, { 960, 1085 }, 20, .42f, 60, 6, EWhere::Water }, { { RED("Express_ferry") }, { 1540, 480 }, 165, .9f, 150, 12, EWhere::Water }, { { RED("Sand_ferry") }, { -60, 620 }, 20, .8f, 60, 12, EWhere::Water } };
		T.Finds = { { { SHIP("Drum_Parasol_a") }, 1.1f, 8, 3.4f, EWhere::Meadow }, { { SHIP("Drum_Parasol_c") }, 1.1f, 8, 3.4f, EWhere::Meadow }, { { AIR("Trolley_float") }, 1.8f, 14, 2.6f, EWhere::Rim }, { { AIR("Bags_#_float") }, 1.3f, 12, 2.4f, EWhere::Sand }, { { SHIP("Flower_box") }, 1.f, 8, 2.4f, EWhere::Rim, true }, { { SHIP("Drum_Buffet") }, 1.f, 4, 4, EWhere::Meadow, true }, { { RED("Drum_buoy_#") }, 1.3f, 5, 4, EWhere::Water } };
		return T;
	}
	static FTheme LostInTheCorn()
	{
		FTheme T = Coast(); T.Mood = Vineyard;
		T.LawnA = 0x8cae3c; T.LawnB = 0xdcd25c; T.Shade = 0x5c8f40; T.TrailA = 0xcc9058; T.TrailB = 0xf0c48c; T.MudA = 0x74482c; T.MudB = 0xa87444; T.RockA = 0x86603c; T.RockB = 0xdcb070;
		T.Trees = { { TEXT("Maps/Corn/Plants/Oak_##_LOD0"), 1, .7f, 1.f, 10 }, { TEXT("Maps/Corn/Plants/Poplar_##_LOD0"), 1, .7f, 1.f, 10 } };
		T.Bushes = { { TEXT("Maps/Corn/Plants/Hedge_##_LOD0"), 2, .7f, 1.1f, 5 } };
		T.Dune = { { TEXT("Maps/Corn/Plants/Tuft_##_LOD0"), 3, 1.f, 1.8f, 4 } };
		T.Cover = { { TEXT("Maps/Corn/Plants/Tuft_##_LOD0"), 3, .8f, 1.5f, 4 } };
		T.Homes = { { { CORN("Farm_0"), CORN("Farm_0_windows") }, .7f, 10, 7, 0 }, { { CORN("Popcorn_silo") }, .6f, 10, 5, 0 }, { { CORN("Farm_1"), CORN("Farm_1_windows") }, .7f, 10, 7, 0 }, { { CORN("Wind_pump") }, .8f, 10, 4, 20 }, { { CORN("Farm_2"), CORN("Farm_2_windows") }, .7f, 10, 7, 0 } };
		T.Marks = { { { CORN("Scarecrow") }, { 1040, 700 }, 180, .36f, 40, 4 }, { { CORN("Tractor") }, { 120, 860 }, 60, 1.5f, 10, 5 }, { { CORN("Popcorn_silo") }, { 1365, 680 }, 0, .5f, 40, 7 }, { { RED("Rowing_boat_0") }, { 1480, 300 }, 30, 2.f, 10, 5, EWhere::Water } };
		T.Gates = { { { CORN("Gate_County_Fair") }, 0, .05f, .55f, 60 } };
		// The corn of the rule is in TideQuirkShow.cpp, because it can be pressed flat.
		T.Finds = { { { CORN("Drum_hay_bale") }, 1.9f, 9, 3, EWhere::Meadow }, { { CORN("Cow") }, 1.15f, 5, 4, EWhere::Meadow }, { { CORN("Drum_milk_can") }, 1.5f, 6, 2, EWhere::Rim }, { { RED("Rowing_boat_#") }, 1.5f, 5, 4, EWhere::Sand }, { { RED("Drum_buoy_#") }, 1.2f, 4, 4, EWhere::Water } };
		return T;
	}

	/** Lemon terraces above a turquoise bay: pale cliffs, stone houses, and somebody who sells what grows here. */
	static FTheme TwinTanks()
	{
		FTheme T = Lagoon(); T.Mood = Riviera; T.bLemons = true;
		T.LawnA = 0x5fae48; T.LawnB = 0xcfe06a; T.Shade = 0x2f8f74; T.TrailA = 0xe8c07c; T.TrailB = 0xfbe6b4; T.MudA = 0xa8743c; T.MudB = 0xd0a060; T.RockA = 0x9a8674; T.RockB = 0xfff0d4;
		T.Trees = { { TEXT("Plants/Citrus_##_LOD0"), 3, .7f, 1.05f, 12 }, { TEXT("Plants/Citrus_##_LOD0"), 3, .6f, .9f, 12 }, { TEXT("Plants/Palm_##_LOD0"), 5, .8f, 1.1f, 12 } }; T.Groves = 34;
		// The lemon groves, in rows. A tower takes their place.
		const FKind Lemons = { TEXT("Plants/Citrus_##_LOD0"), 3, .85f, 1.1f, 12 };
		T.Fields = { { Lemons, { 970, 545 }, { 120, 50 }, 50, 50, 4 }, { Lemons, { 115, 590 }, { 50, 150 }, 50, 50 }, { Lemons, { 850, 815 }, { 75, 50 }, 50, 50 }, { Lemons, { 660, 215 }, { 125, 25 }, 50, 50, -8 },
			{ Lemons, { 1130, 745 }, { 50, 50 }, 50, 50 }, { Lemons, { 400, 690 }, { 60, 50 }, 50, 50, 6 }, { Lemons, { 980, 330 }, { 75, 25 }, 50, 50 }, { Lemons, { 400, 125 }, { 150, 25 }, 50, 50 }, { Lemons, { 1060, 130 }, { 250, 25 }, 50, 50 } };
		T.Homes = { { { TEXT("Map/Town_house_0") }, .8f, -604, 7, 0 }, { { TEXT("Map/Town_house_1") }, .8f, -604, 7, 0 }, { { RED("Drum_beach_hut_1") }, 1.9f, 10, 4, 0 }, { { TEXT("Map/Town_house_2") }, .8f, -604, 7, 0 }, { { CORN("Popcorn_kettle") }, .8f, 10, 5, 0 } };
		T.Marks = { { { DAM("Town_fountain_steps"), DAM("Town_fountain_fish") }, { 1090, 560 }, 180, .45f, 0, 6 }, { { DAM("Gift_Shop") }, { 110, 760 }, 80, .42f, 10, 6 }, { { SHIP("Water_slide") }, { 1520, 625 }, 120, .6f, 120, 9, EWhere::Water }, { { RED("Regatta_boat_5") }, { -50, 480 }, 30, 1.8f, 20, 6, EWhere::Water }, { { RED("Fishing_boat_Hope") }, { 1470, 900 }, 200, 1.1f, 70, 7, EWhere::Water }, { { TEXT("Props/Popcorn_Cart") }, { 1355, 250 }, 180, 4.f, 5, 5 }, { { TEXT("Giant/3") }, { 1545, 320 }, 90, 9.f, 160, 24, EWhere::Water } };
		T.Finds = { { { SHIP("Flower_box") }, 1.f, 16, 2.4f, EWhere::Rim, true }, { { TEXT("Map/Parasol_1") }, 1.6f, 9, 3.6f, EWhere::Sand }, { { SHIP("Drum_Lounger_a") }, 1.2f, 9, 2.4f, EWhere::Sand }, { { RED("Rain_barrels") }, 1.3f, 5, 3, EWhere::Rim }, { { RED("Rowing_boat_#") }, 1.5f, 5, 4, EWhere::Sand }, { { RED("Drum_buoy_#") }, 1.3f, 5, 4, EWhere::Water } };
		return T;
	}

	FNook Ready(const char* Name); // TideLooks.cpp
	/** Flowers in a ring, with something in the middle. */
	static FNook Flowers(const TCHAR* Flower, float Wide, int32 Many, float Size, const TArray<FPiece>& Middle)
	{
		FNook N{ Wide + .5f, Middle, 2 };
		for (int32 I = 0; I < Many; ++I) N.Pieces.Add({ { Flower }, Wide * FMath::Cos(2.f * PI * I / Many), Wide * FMath::Sin(2.f * PI * I / Many), Size, I * 137.f, 4 });
		return N;
	}
	enum class ESky : uint8 { Summer, Evening, Winter };
	static void Horizon(FTheme& T, ESky Sky, int32 Islands, float Wide, TArray<FFar> More = {})
	{
		if (Sky == ESky::Summer) T.Beyond = { { { SHIP("Cloud_0") }, 5, 330, 1500, 150 }, { { SHIP("Cloud_1") }, 5, 420, 1500, 230 }, { { SHIP("Cloud_2") }, 5, 300, 1500, 330 } };
		if (Sky == ESky::Evening) T.Beyond = { { { RED("Evening_cloud_0") }, 4, 420, 1500, 120 }, { { RED("Evening_cloud_1") }, 4, 520, 1500, 190 }, { { RED("Evening_cloud_2") }, 4, 420, 1500, 290 } };
		if (Sky == ESky::Winter) T.Beyond = { { { SKI("Winter_cloud_0") }, 6, 420, 1500, 170 }, { { SKI("Winter_cloud_1") }, 6, 520, 1500, 260 } };
		T.Beyond.Add({ { TEXT("Stone/#") }, Islands, Wide, 820 }); T.Beyond.Append(More);
	}
	/** What fills the lawns, the sea and the horizon. */
	static void Fill(Tide::Far Which, FTheme& T)
	{
		const auto Boats = [&T](int32 Fishing, int32 Sails, int32 Ducks) { T.Movers.Append({ { RED("Fishing_boat_Hope"), Fishing, 3.2f, 1.3f, 180 }, { RED("Regatta_boat_3"), Sails, 2, 1.6f, 180 }, { RED("Regatta_boat_5"), Sails, 2.2f, 1.6f, 180 }, { SHIP("Duck_boat"), Ducks, 1.8f, 1.5f, 0 } }); T.Movers.RemoveAll([](const FMover& M) { return M.Many <= 0; }); };
		const auto Sea = [&T](float Waves, float Clear, float Glow) { T.Waves = Waves; T.Clear = Clear; T.Glow = Glow; };
		const TCHAR* const Tulip = TEXT("Maps/Airport/Plants/Tulip_00_LOD0"); const TCHAR* const Poppy = TEXT("Plants/Poppy_05_LOD0");
		T.Movers = {}; T.Scenes = {}; T.Drawn = {}; T.Hamlet = {}; T.Ship = {};
		switch (Which)
		{
		case Tide::Far::Carousel:
			T.Stone = EStone::Boulder; T.StoneTop = 0x8fd06a; Sea(1.2f, 1.7f, 2.5f); Boats(0, 1, 4); Horizon(T, ESky::Summer, 4, 110);
			T.Drawn = { { EDraw::Ring, { 740, 560 }, 58, 0xfff0d0, .8f }, { EDraw::Star, { 340, 690 }, 20, 0xf6d24a, .7f }, { EDraw::Target, { 1150, 740 }, 20, 0xee6a7a, .6f } };
			T.Hamlet = { { { RED("Drum_beach_hut_0") }, 1.6f, 10, 3, 0 }, { { CORN("Popcorn_kettle") }, .5f, 10, 3.4f, 0 }, { { RED("Drum_beach_hut_2") }, 1.6f, 10, 3, 0 }, { { RED("Drum_beach_hut_1") }, 1.8f, 10, 3.4f, 0 } };
			T.Scenes = { Flowers(Tulip, 2.8f, 14, 1.9f, { { { SHIP("Drum_Blown_palm") }, 0, 0, 1.2f } }), Ready("PoolParty"), Ready("Drums"), Ready("Sunbath"), Ready("Towel") }; break;
		case Tide::Far::Stones:
			// Columns like organ pipes, with a green cap on each
			T.Stone = EStone::Column; T.StoneTop = 0xa4cc74; T.Chunk = 1.15f; Sea(2.3f, 1.3f, 1.2f); Boats(3, 2, 1); Horizon(T, ESky::Winter, 9, 90); T.Flocks = 4; break;
		case Tide::Far::GoldMile:
			T.Marks.Add({ { TEXT("Props/GoldCrown") }, { 1535, 530 }, 190, 6.5f, 60, 12, EWhere::Water });
			T.Stone = EStone::Slab; T.StoneTop = 0xa8c860; Sea(1.1f, 1.3f, 1.6f); Boats(0, 2, 1); Horizon(T, ESky::Evening, 5, 120);
			T.Drawn = { { EDraw::Checks, { 860, 690 }, 26, 0xf2c860, .55f }, { EDraw::Sun, { 610, 385 }, 20, 0xf6c04a, .6f } };
			T.Hamlet = { { { TEXT("Map/Town_house_2") }, .5f, -604, 4.5f, 0 }, { { TEXT("Map/Town_house_1") }, .5f, -604, 4.5f, 0 }, { { TEXT("Map/Town_house_0") }, .5f, -604, 4.5f, 0 } };
			T.Scenes = { Ready("Bags"), Ready("Kiosk"), Ready("Feast"), Ready("Waiting"), Flowers(Poppy, 2.4f, 12, 1.6f, { { { SHIP("Drum_Champagne") }, 0, 0, 1.4f } }) };
			T.Ship = { { { RED("Express_ferry"), RED("Express_ferry_trim") }, 0, 0, 1.8f, 0 } }; break;
		case Tide::Far::Cord:
			T.Stone = EStone::Slab; T.StoneTop = 0x93a468; Sea(1.8f, .9f, .9f); Boats(2, 1, 0); Horizon(T, ESky::Winter, 6, 130);
			T.Drawn = { { EDraw::Landing, { 1060, 760 }, 22, 0xf0ead8, .8f }, { EDraw::Stripes, { 440, 660 }, 20, 0xf0c040, .5f, 30 } };
			T.Scenes = { Ready("RoadWorks"), Ready("Kitchen"), Ready("LivingRoom"), Ready("Concert") };
			T.Ship = { { { RED("Sand_ferry"), RED("Sand_ferry_trim") }, 0, 0, 1.8f, 0 } }; break;
		case Tide::Far::Lookout:
			T.Marks.Add({ { TEXT("Giant/1") }, { 1535, 340 }, 112, 11.5f, 120, 12, EWhere::Water });
			T.Stone = EStone::Slab; T.StoneTop = 0xb0bc54; Sea(1.4f, 1.3f, 1.4f); Boats(1, 2, 0); Horizon(T, ESky::Evening, 6, 150, { { { SKI("Mountains_2") }, 2, 700, 1800 } });
			T.Drawn = { { EDraw::Compass, { 720, 690 }, 20, 0xf6ecc8, .7f } };
			T.Hamlet = { { { CORN("Farm_1"), CORN("Farm_1_windows") }, .42f, 10, 4.5f, 20 }, { { TEXT("Map/Town_house_2") }, .5f, -604, 4.5f, 0 }, { { CORN("Farm_0"), CORN("Farm_0_windows") }, .42f, 10, 4.5f, -20 } };
			T.Scenes = { Ready("DeckChairs"), Ready("Bales"), Ready("Feast"), Ready("FlowerBoat"), Ready("Cows") }; break;
		case Tide::Far::Spring:
			T.Marks.Add({ { TEXT("Giant/2") }, { 1535, 640 }, 90, 8.5f, 200, 14, EWhere::Water });
			// Tidy everywhere but on the six heaps, or nobody would know what there is to clear.
			T.Stone = EStone::Boulder; T.StoneTop = 0x8cc060; Sea(1.3f, 1.5f, 1.9f); Boats(2, 1, 1); Horizon(T, ESky::Summer, 5, 110);
			T.Drawn = { { EDraw::Checks, { 1130, 640 }, 20, 0xfff2e0, .5f, 20 }, { EDraw::Heart, { 480, 520 }, 15, 0xf08aa0, .6f } };
			T.Hamlet = { { { RED("Drum_beach_hut_0") }, 1.6f, 10, 3, 0 }, { { TEXT("Map/Town_house_1") }, .5f, -604, 4.5f, 0 }, { { RED("Drum_beach_hut_2") }, 1.6f, 10, 3, 0 } };
			T.Scenes = { Flowers(Tulip, 2.8f, 14, 1.9f, {}), Flowers(Poppy, 2.4f, 12, 1.6f, {}), Ready("FlowerBoat"), Ready("DeckChairs"), Ready("Towel") }; break;
		case Tide::Far::Iceberg:
			T.Stone = EStone::Ice; T.StoneTop = 0xf4fbff; T.Chunk = 1.25f; Sea(.7f, 1.8f, 2.2f); Boats(1, 0, 1); Horizon(T, ESky::Winter, 11, 110, { { { SKI("Mountains_2") }, 3, 900, 1700 } });
			T.Drawn = { { EDraw::Target, { 620, 390 }, 20, 0x3f8cd0, .5f }, { EDraw::Landing, { 1120, 640 }, 20, 0xe0506a, .5f } };
			T.Scenes = { Ready("SnowFight"), Ready("SnowBar"), Ready("Sledges") };
			T.Ship = { { { TEXT("Floe/0") }, 0, 4, 21.f, 0, 110 }, { { TEXT("Floe/1") }, 14, -24, 8.f, 0, 20 }, { { TEXT("Floe/2") }, -17, -20, 6.f, 0, 40 }, { { SKI("Frozen_bar") }, -8, -2, 1.3f, 90, -300 }, { { SKI("Snowballs") }, 8, -6, 1.3f, 0, -300 } }; break;
		case Tide::Far::Beacon:
			T.Stone = EStone::Column; T.StoneTop = 0x74b080; Sea(1.9f, .8f, .5f); Boats(3, 1, 0); Horizon(T, ESky::Evening, 8, 110); T.Flocks = 3;
			T.Drawn = { { EDraw::Compass, { 740, 560 }, 34, 0xf2dcc0, .7f } };
			T.Hamlet = { { { TEXT("Map/Town_house_1") }, .5f, -604, 4.5f, 0 }, { { RED("Drum_beach_hut_0") }, 1.6f, 10, 3, 0 }, { { TEXT("Map/Town_house_0") }, .5f, -604, 4.5f, 0 } };
			T.Scenes = { Ready("Camp"), Ready("Boats"), Ready("Camp"), Ready("DeckChairs") }; break;
		case Tide::Far::Bargain:
			T.Stone = EStone::Boulder; T.StoneTop = 0x9cd468; Sea(1.2f, 1.8f, 2.6f); Boats(0, 2, 2); Horizon(T, ESky::Summer, 4, 110);
			T.Drawn = { { EDraw::Stripes, { 660, 400 }, 24, 0xf06a7a, .5f }, { EDraw::Checks, { 1010, 680 }, 20, 0xf8d860, .5f } };
			T.Hamlet = { { { TEXT("Map/Town_house_2") }, .5f, -604, 4.5f, 0 }, { { RED("Drum_beach_hut_0") }, 1.6f, 10, 3, 0 }, { { TEXT("Map/Town_house_1") }, .5f, -604, 4.5f, 0 }, { { CORN("Popcorn_kettle") }, .5f, 10, 3.4f, 0 } };
			T.Scenes = { Ready("Bags"), Ready("Kiosk"), Ready("Buffet"), Ready("PinkBath"), Flowers(Tulip, 2.8f, 14, 1.9f, { { { TEXT("Props/HandbagBig") }, 0, 0, 1.2f, 180 } }) };
			T.Ship = { { { RED("Express_ferry"), RED("Express_ferry_trim") }, 0, 0, 1.8f, 0 } }; break;
		case Tide::Far::Maze:
			T.Stone = EStone::Boulder; T.StoneTop = 0xa8b048; Sea(1.1f, 1.2f, 1.3f); Boats(1, 1, 0); Horizon(T, ESky::Evening, 6, 150);
			T.Movers.Add({ CORN("UFO"), 1, 2.2f, .55f, 0, 12, { 1440, 980 }, { 60, 46 }, .8f });
			T.Drawn = { { EDraw::Ring, { 1230, 640 }, 24, 0xe8d070, .7f }, { EDraw::Spiral, { 230, 560 }, 18, 0xc89a34, .7f } };
			T.Hamlet = { { { CORN("Farm_1"), CORN("Farm_1_windows") }, .42f, 10, 4.5f, 20 }, { { CORN("Popcorn_silo") }, .36f, 10, 3.5f, 0 }, { { CORN("Farm_0"), CORN("Farm_0_windows") }, .42f, 10, 4.5f, -20 } };
			T.Scenes = { Ready("Cows"), Ready("Bales"), Ready("Pie"), Ready("GreenPie") }; break;
		case Tide::Far::Twins:
			T.Stone = EStone::Slab; T.StoneTop = 0xb4d060; Sea(1.1f, 1.9f, 2.8f); Boats(1, 3, 1); Horizon(T, ESky::Summer, 7, 140, { { { SKI("Mountains_2") }, 1, 600, 1900 } });
			T.Drawn = { { EDraw::Sun, { 400, 410 }, 24, 0xffe05a, .7f }, { EDraw::Checks, { 1090, 560 }, 26, 0xfff2c8, .55f } };
			T.Hamlet = { { { TEXT("Map/Town_house_1") }, .5f, -604, 4.5f, 0 }, { { TEXT("Map/Town_house_2") }, .5f, -604, 4.5f, 0 }, { { TEXT("Map/Town_house_0") }, .5f, -604, 4.5f, 0 } };
			T.Scenes = { Flowers(Tulip, 2.8f, 14, 1.9f, { { { SHIP("Flower_box") }, 0, 0, 1.3f } }), Ready("Feast"), Ready("Kiosk"), Ready("DeckChairs"), Ready("FlowerBoat") }; break;
		}
	}

	static FTheme Bare(int Slot)
	{
		switch (Tide::Far(Slot))
		{
		case Tide::Far::Carousel: return Carousel();
		case Tide::Far::Stones: return SteppingStones();
		case Tide::Far::GoldMile: return GoldMile();
		case Tide::Far::Cord: return ExtensionCord();
		case Tide::Far::Spring: return SpringCleaning();
		case Tide::Far::Iceberg: return Iceberg();
		case Tide::Far::Beacon: return LighthousePoint();
		case Tide::Far::Bargain: return BargainBay();
		case Tide::Far::Maze: return LostInTheCorn();
		case Tide::Far::Twins: return TwinTanks();
		default: return Lookout();
		}
	}
	FTheme FarTheme(int Slot) { FTheme T = Bare(Slot); Fill(Tide::Far(Slot), T); return T; }
}
#undef RED
#undef SKI
#undef CORN
#undef AIR
#undef DAM
#undef MOON
#undef SHIP
