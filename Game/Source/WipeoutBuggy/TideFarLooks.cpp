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

	static FTheme Carousel()
	{
		FTheme T = Lagoon(); T.Mood = Fairday;
		T.LawnA = 0x52b04a; T.LawnB = 0xb0e06a; T.Shade = 0x2c9468; T.TrailA = 0xe59a86; T.TrailB = 0xf9cdb4; T.MudA = 0xa85a58; T.MudB = 0xd48a78; T.RockA = 0x84706c; T.RockB = 0xe8cdb4;
		T.Trees = { { TEXT("Maps/Airport/Plants/Blossom_##_LOD0"), 3, .8f, 1.1f, 10 }, { TEXT("Plants/Palm_##_LOD0"), 5, .8f, 1.1f, 12 } };
		T.Bushes = { { TEXT("Maps/Airport/Plants/Azalea_##_LOD0"), 3, .9f, 1.5f, 8 } };
		T.Flowers = { { TEXT("Maps/Airport/Plants/Tulip_##_LOD0"), 6, 1.2f, 1.9f, 3 } };
		T.Homes = { { { RED("Drum_beach_hut_0") }, 1.9f, 10, 4, 0 }, { { CORN("Popcorn_kettle") }, .8f, 10, 5, 0 }, { { RED("Drum_beach_hut_1") }, 1.9f, 10, 4, 0 }, { { TEXT("Map/Town_house_2") }, .8f, -604, 7, 0 }, { { RED("Drum_beach_hut_2") }, 1.9f, 10, 4, 0 } };
		T.Marks = { { { SHIP("Water_slide") }, { 1500, 180 }, 120, .62f, 120, 9, EWhere::Water }, { { SHIP("Duck_boat") }, { -40, 620 }, 40, 1.4f, 20, 6, EWhere::Water }, { { SHIP("Duck_boat") }, { 1510, 560 }, 130, 1.4f, 20, 6, EWhere::Water }, { { RED("Rubber_duck") }, { -60, 940 }, 60, 3.f, 50, 12, EWhere::Water },
			{ { TEXT("Props/PinballMachine") }, { 1345, 185 }, 200, 4.f, 10, 7 }, { { TEXT("Props/BouncyWhale") }, { 120, 450 }, 160, 2.6f, 10, 7 }, { { TEXT("Props/Popcorn_Cart") }, { 118, 905 }, 150, 4.f, 5, 5 }, { { SHIP("Beach_ball") }, { 1352, 885 }, 0, .65f, 10, 4 } };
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
		T.Marks = { { { TEXT("Map/Town_house_1") }, { 640, 150 }, 0, .7f, 20, 7 }, { { TEXT("Map/Town_house_2") }, { 880, 150 }, 0, .7f, 20, 7 }, { { TEXT("Props/Arcade") }, { 1345, 205 }, 190, 3.f, 10, 6 }, { { AIR("Giant_suitcase_2_float") }, { 120, 770 }, 160, .8f, 10, 5 }, { { MOON("Popcorn_bucket") }, { 1360, 640 }, 180, .4f, 20, 6 },
			{ { DAM("Town_fountain"), DAM("Town_fountain_fish"), DAM("Town_fountain_steps") }, { 430, 690 }, 180, .5f, 0, 6 }, { { RED("Express_ferry") }, { 1540, 430 }, 165, .9f, 150, 12, EWhere::Water }, { { RED("Regatta_boat_5") }, { -50, 480 }, 30, 1.8f, 20, 6, EWhere::Water } };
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
		T.Cover = { { TEXT("Maps/Dam/Plants/Tuft_##_LOD0"), 3, .8f, 1.4f, 4 } }; T.Flowers = {}; T.Groves = 20;
		T.Homes = { { { AIR("Hangar_0_float") }, .42f, 10, 9, 180 }, { { DAM("Guard_house") }, .8f, 10, 5, 180 }, { { AIR("Fuel_tanks_float") }, .42f, 10, 9, 0 }, { { DAM("Dam_Horn") }, .6f, 10, 6, 180 }, { { AIR("Hangar_1_float") }, .42f, 10, 9, 180 } };
		T.Marks = { { { DAM("Sluice_gate_1_steel"), DAM("Sluice_gate_1_ribs"), DAM("Sluice_gate_1_beacons") }, { 420, 105 }, 0, .5f, 250, 15 }, { { DAM("Sluice_gate_2_steel"), DAM("Sluice_gate_2_ribs"), DAM("Sluice_gate_2_beacons") }, { 1040, 100 }, 0, .5f, 250, 15 }, { { AIR("Test_engine") }, { 700, 905 }, 0, .6f, 20, 5 }, { { AIR("Radar_float") }, { 1365, 300 }, 200, .5f, 10, 5 },
			{ { TEXT("Map/Water_tank"), TEXT("Map/Water_tank_trim") }, { 118, 520 }, 20, .7f, 10, 6 }, { { DAM("Giant_plug") }, { 1530, 760 }, 210, 1.3f, 60, 10, EWhere::Water }, { { DAM("Stranded_barge") }, { -50, 420 }, 120, .6f, 120, 12, EWhere::Water } };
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
		T.Marks = { { { SKI("Gondola_station") }, { 120, 905 }, 150, .45f, 30, 8 }, { { RED("Lifeguard_chair") }, { 1000, 505 }, 180, 1.5f, 10, 3 }, { { CORN("Tractor") }, { 470, 745 }, 70, 1.4f, 10, 5 },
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
		T.Marks = { { { SKI("Frozen_bar") }, { 740, 410 }, 180, 1.3f, 10, 5 }, { { SKI("Mountains_2") }, { 1640, 120 }, 30, .05f, 300, 20, EWhere::Water }, { { SHIP("Wreck_2") }, { 60, 900 }, 250, .2f, 700, 12, EWhere::Water }, { { RED("Submarine_Optimist") }, { 760, 1020 }, 80, .6f, 260, 10, EWhere::Water }, { { SKI("Snowman_body"), SKI("Snowman_head_float"), SKI("Snowman_things") }, { 620, 680 }, 180, .3f, 40, 6 } };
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
		T.Marks = { { { TEXT("Props/Popcorn_Cart") }, { 660, 290 }, 180, 4.f, 5, 5 }, { { TEXT("Props/Arcade") }, { 1360, 220 }, 200, 3.f, 10, 6 }, { { TEXT("Props/HandbagBig") }, { 120, 420 }, 160, 3.f, 5, 6 }, { { AIR("Giant_suitcase_1_float") }, { 120, 860 }, 150, .8f, 10, 5 }, { { AIR("Giant_suitcase_3_float") }, { 1370, 700 }, 200, .8f, 10, 5 }, { { RED("Express_ferry") }, { 1540, 480 }, 165, .9f, 150, 12, EWhere::Water }, { { RED("Sand_ferry") }, { -60, 620 }, 20, .8f, 60, 12, EWhere::Water } };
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
		// The hedges of the rule, thick and taller than a tower
		const Tide::Custom C = Tide::FarCustom(int(Tide::Far::Maze));
		for (size_t I = 0; I + 1 < C.Where.size(); I += 2)
		{
			const FVector2D A(C.Where[I].At.X, C.Where[I].At.Y), D = FVector2D(C.Where[I + 1].At.X, C.Where[I + 1].At.Y) - A;
			T.Fields.Add({ { TEXT("Maps/Corn/Plants/Corn_LOD0"), 1, 1.5f, 1.9f, 5 }, A + D * .5, { D.Size() * .5 + 12, 15 }, 7, 7.5f, float(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X))) });
		}
		T.Finds = { { { CORN("Drum_hay_bale") }, 1.9f, 9, 3, EWhere::Meadow }, { { CORN("Cow") }, 1.15f, 5, 4, EWhere::Meadow }, { { CORN("Drum_milk_can") }, 1.5f, 6, 2, EWhere::Rim }, { { RED("Rowing_boat_#") }, 1.5f, 5, 4, EWhere::Sand }, { { RED("Drum_buoy_#") }, 1.2f, 4, 4, EWhere::Water } };
		return T;
	}

	FTheme FarTheme(int Slot)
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
		default: return Lookout();
		}
	}
}
#undef RED
#undef SKI
#undef CORN
#undef AIR
#undef DAM
#undef MOON
#undef SHIP
