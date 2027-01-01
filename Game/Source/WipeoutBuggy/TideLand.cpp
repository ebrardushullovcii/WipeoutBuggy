// The islands of Tower Defense, built like the Coast: the same layered noise and colours for the ground, the same plants, rocks, props and sea.
#include "TideLand.h"
#include "TideIslands.h"
#include "Sea.h"
#include "Algo/BinarySearch.h"
#include "Async/ParallelFor.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "MeshDescription.h"
#include "PhysicsEngine/BodySetup.h"
#include "StaticMeshAttributes.h"
#include "StaticMeshResources.h"
#include "TimerManager.h"
#include "TunePanel.h"

namespace TideGround
{
	// The grid the ground is made of, in cm. It reaches far enough out for the shallows and the sandbanks.
	constexpr float West = -14500.f, East = 14500.f, South = -11000.f, North = 11000.f;
	/** Something from Content/Art. */
	UObject* Asset(const FString& Name) { return FSoftObjectPath(FString::Printf(TEXT("/Game/Art/%s.%s"), *Name, *FPaths::GetCleanFilename(Name))).TryLoad(); }
	/** Close lines where people play, wider and wider ones out in the sea. */
	TArray<float> Lines(float Low, float From, float To, float Most)
	{
		constexpr float Fine = 37.f;
		TArray<float> Out, Before;
		for (float P = From - Fine, Step = Fine; P > Low; Step = FMath::Min(Step * 1.07f, 190.f), P -= Step) Before.Add(P);
		Before.Add(Low);
		for (int32 i = Before.Num() - 1; i >= 0; --i) Out.Add(Before[i]);
		for (float P = From; P < To; P += Fine) Out.Add(P);
		for (float P = Out.Last() + Fine, Step = Fine; P < Most; Step = FMath::Min(Step * 1.07f, 190.f), P += Step) Out.Add(P);
		Out.Add(Most);
		return Out;
	}
	const TArray<float> Cols = Lines(West, -9000.f, 9000.f, East), Rows = Lines(South, -6200.f, 6200.f, North);
	const int32 W = Cols.Num(), H = Rows.Num();
	/** Half the road, how deep it lies, how far the beach goes out from the board's shore, in metres. */
	constexpr float Half = 4.3f, Deep = .34f, Beach = 8.f, Water = ATideLand::Level * .01f;

	float Smooth(float A, float B, float X) { const float T = FMath::Clamp((X - A) / (B - A), 0.f, 1.f); return T * T * (3.f - 2.f * T); }
	/** The Coast's own noise, in metres. */
	float Noise(float X, float Y) { return .46f * FMath::Sin(.45f * X + .33f * Y) + .32f * FMath::Sin(.33f * X - .76f * Y) + .22f * FMath::Sin(.93f * X + .29f * Y); }
	struct FWaves
	{
		float X, Y, N, M, Q;
		explicit FWaves(FVector2D World, int32 Map)
		{
			// Every island has its own piece of the pattern.
			X = World.Y * .01f + 61.f * Map; Y = World.X * .01f - 37.f * Map;
			N = Noise(X, Y); M = Noise(X * .23f, Y * .23f); Q = Noise(X * 3.f, Y * 3.f);
		}
	};
	FLinearColor Hex(uint32 C) { return FLinearColor(FColor((C >> 16) & 255, (C >> 8) & 255, C & 255)); }
	FLinearColor Mix(const FLinearColor& A, const FLinearColor& B, float T) { return A + (B - A) * FMath::Clamp(T, 0.f, 1.f); }

	/** Small islands around the big one, as on the Coast: where on the board, how many metres across, how high above the water. */
	struct FBank { FVector2D At; float Radius, High; };
	const TArray<FBank>& Banks()
	{
		static const TArray<FBank> All = { { { -190, 120 }, 13, .5f }, { { -215, 830 }, 16, .4f }, { { 420, 1235 }, 15, .5f }, { { 1130, 1215 }, 11, 1.2f }, { { 620, -170 }, 13, 1.3f }, { { 1240, -150 }, 15, .5f }, { { 1690, 830 }, 14, 1.f } };
		return All;
	}
	/** Headlands behind the island, seen from the player: room for houses, where they hide nobody. */
	struct FCape { FVector2D At; float Radius; };
	TArray<FCape> Capes;
	TArray<FBank> Dry; // of the small islands, those that are out of everybody's way

	/** Something that can stand on an island. In a name, # is the number of the variant and ## the same with two digits. Sink is in cm at size 1. */
	struct FKind { const TCHAR* Name; int32 Count; float Low, High, Sink; };
	enum class EWhere : uint8 { Sand, Water, Rim };
	/** Things people left lying around: how many, how much room each needs in metres, whether it turns its face to the player. */
	struct FFind { TArray<const TCHAR*> Parts; float Size; int32 Many; float Room; EWhere Where; bool bFace = false; float Sink = 0.f; };
	struct FHome { TArray<const TCHAR*> Parts; float Size, Sink, Room, Yaw; };
	/** What the sun, sky, haze and colours of a map are, from Tools/map_settings.json and Tools/maps. */
	struct FMood { float Sun; FLinearColor SunColour; float Sky; FLinearColor SkyColour, Bounce, Horizon, Middle, Top; float MiddleAt, Power, Haze; FLinearColor HazeColour; float Exposure, Warmth, Tint, Saturation, Pitch, Yaw; };
	struct FTheme
	{
		const TCHAR* Ground;
		// Pairs that the noise mixes: meadow and its shade, sand dry, wet and deep, road and its tracks. Alpha is what the ground material asks for: sandy in the desert, groomed in the snow.
		uint32 LawnA, LawnB, Shade, SandA, SandB, WetA, WetB, DeepC, TrailA, TrailB, MudA, MudB;
		float Shady, LawnAlpha, SandAlpha, RoadAlpha;
		FMood Mood;
		TArray<FKind> Trees, Bushes, Dune, Cover, Flowers, Rocks, Stacks;
		TArray<FHome> Homes;
		TArray<FFind> Finds;
		int32 Groves = 20, Blades = 2300, Drifts = 26;
		/** Another material for the road, where the ground's own would hide it. */
		const TCHAR* Road = nullptr;
	};

	const TCHAR* const RedGround = TEXT("Maps/Redwater/Materials/MI_Ground_Sand");
	const FMood Noon{ 6.f, { 1, .86f, .68f }, 1.7f, { 1, .88f, .72f }, { .3f, .27f, .16f }, { .25f, .53f, .95f }, { .14f, .35f, .805f }, { .03f, .17f, .66f }, .5f, .55f, .004f, { .26f, .53f, .93f }, .2f, 6850, .04f, .94f, 0, 0 };
	const FMood Red{ 6.6f, { 1, .76f, .5f }, 1.75f, { .86f, .9f, 1 }, { .42f, .2f, .1f }, { 1, .64f, .38f }, { .41f, .67f, .64f }, { .02f, .21f, .46f }, .45f, .5f, .0032f, { .95f, .62f, .4f }, .2f, 6600, 0, 1, 0, 0 };
	const FMood Winter{ 4.9f, { 1, .86f, .68f }, 1.6f, { 1, .85f, .7f }, { .55f, .55f, .58f }, { .74f, .84f, .93f }, { .24f, .52f, .9f }, { .04f, .2f, .66f }, .5f, .55f, .0016f, { .6f, .74f, .92f }, 0, 6500, 0, 1, 0, 0 };
	const FMood Evening{ 6.2f, { 1, .56f, .36f }, 1.7f, { .74f, .7f, 1 }, { .36f, .2f, .26f }, { 1, .5f, .36f }, { .62f, .38f, .62f }, { .08f, .1f, .42f }, .4f, .5f, .0036f, { .86f, .46f, .5f }, .3f, 6500, .02f, 1, -27, 28 };

#define RED(Name) TEXT("Maps/Redwater/Meshes/" Name)
#define SKI(Name) TEXT("Maps/Ski/Meshes/" Name)
	/** The six looks an island can have, in the order of Tide::Look. */
	FTheme Coast()
	{
		FTheme T{ TEXT("Materials/MI_Ground_Grass"), 0x53a938, 0xc5dc44, 0x23855a, 0xf1ddae, 0xfbecc6, 0xd8c39a, 0xe2cfa8, 0xc9c3a0, 0xde8a47, 0xffca79, 0x75412f, 0xbf7941, .4f, 1, 1, 1, Noon };
		T.Trees = { { TEXT("Plants/Palm_##_LOD0"), 5, .85f, 1.2f, 12 } };
		T.Bushes = { { TEXT("Plants/Myrtle_##_LOD0"), 4, 1.f, 1.9f, 12 }, { TEXT("Plants/Heliconia_##_LOD0"), 6, 1.1f, 1.9f, 10 } };
		T.Dune = { { TEXT("Plants/Agave_##_LOD0"), 6, 1.f, 1.8f, 10 } };
		T.Cover = { { TEXT("Plants/Dune_##_LOD0"), 14, 1.f, 1.6f, 6 }, { TEXT("Plants/Dune_##_LOD0"), 14, 1.f, 1.6f, 6 }, { TEXT("Plants/Oats_##_LOD0"), 4, 1.f, 1.6f, 6 } };
		T.Flowers = { { TEXT("Plants/Poppy_##_LOD0"), 7, 1.f, 1.7f, 6 } };
		T.Rocks = { { TEXT("Map/Tuff_##"), 8, .6f, 3.4f, 25 } };
		T.Stacks = { { TEXT("Map/Tuff_##"), 8, 3.f, 8.f, 0 } };
		T.Homes = { { { TEXT("Map/Sunbreak_Light") }, .62f, 10, 4.5f, 0 }, { { TEXT("Map/Town_house_0") }, .8f, -604, 7, 0 }, { { TEXT("Map/Town_house_1") }, .8f, -604, 7, 0 }, { { TEXT("Map/Wind_pump") }, .8f, 10, 4, 20 }, { { TEXT("Map/Town_house_2") }, .8f, -604, 7, 0 } };
		T.Finds = { { { TEXT("Map/Parasol_1") }, 1.6f, 4, 3.6f, EWhere::Sand }, { { TEXT("Map/Parasol_2") }, 1.6f, 4, 3.6f, EWhere::Sand }, { { RED("Deck_chairs") }, 1.2f, 6, 3.6f, EWhere::Sand }, { { RED("Lifeguard_chair") }, 1.f, 2, 4, EWhere::Sand, true },
			{ { RED("Sandcastle") }, .42f, 1, 4.5f, EWhere::Sand, true }, { { RED("Rowing_boat_#") }, 1.5f, 3, 4, EWhere::Sand }, { { RED("Rubber_duck") }, .75f, 2, 6, EWhere::Water }, { { RED("Regatta_boat_3") }, 1.3f, 2, 6, EWhere::Water }, { { RED("Drum_buoy_#") }, 1.2f, 4, 4, EWhere::Water } };
		return T;
	}
	FTheme Lagoon()
	{
		FTheme T = Coast();
		T.LawnA = 0x3fa35a; T.LawnB = 0xa8dc6a; T.Shade = 0x1d7f72; T.SandA = 0xf7e6c8; T.SandB = 0xfff4dc; T.WetA = 0xe0cfae; T.WetB = 0xeadbbd; T.TrailA = 0xe8a868; T.TrailB = 0xffdc9c; T.MudA = 0x8a5a3a; T.MudB = 0xc98a55;
		T.Trees.Add({ TEXT("Plants/Citrus_##_LOD0"), 3, .7f, .95f, 12 }); T.Groves = 26;
		T.Homes = { { { TEXT("Map/Town_house_2") }, .8f, -604, 7, 0 }, { { RED("Drum_beach_hut_0") }, 1.9f, 10, 4, 0 }, { { RED("Drum_beach_hut_1") }, 1.9f, 10, 4, 0 }, { { TEXT("Map/Sunbreak_Light") }, .62f, 10, 4.5f, 0 }, { { RED("Drum_beach_hut_2") }, 1.9f, 10, 4, 0 } };
		return T;
	}
	FTheme Desert()
	{
		FTheme T{ RedGround, 0xc98a55, 0xe9b26a, 0xb87446, 0xf6d894, 0xfff0b8, 0xd9b070, 0xe6c080, 0xc09a68, 0xe39a66, 0xf6c48c, 0xa85c3c, 0xc47a50, .5f, 1, 1, 0, Red };
		T.Trees = { { TEXT("Maps/Redwater/Plants/Joshua_##_LOD0"), 2, 1.f, 1.35f, 20 }, { TEXT("Plants/Saguaro_##_LOD0"), 3, 1.f, 1.5f, 10 } };
		T.Bushes = { { TEXT("Maps/Redwater/Plants/Paddle_##_LOD0"), 3, .7f, 1.1f, 5 }, { TEXT("Maps/Redwater/Plants/Barrel_##_LOD0"), 3, .8f, 1.3f, 5 }, { TEXT("Maps/Redwater/Plants/Ocotillo_##_LOD0"), 2, .7f, 1.f, 5 } };
		T.Dune = { { TEXT("Plants/Agave_##_LOD0"), 6, 1.f, 1.8f, 10 } };
		T.Cover = { { TEXT("Maps/Redwater/Plants/Goldgrass_##_LOD0"), 3, .35f, .6f, 2 } };
		T.Flowers = { { TEXT("Maps/Redwater/Plants/Marigold_##_LOD0"), 3, .4f, .65f, 0 } };
		T.Rocks = { { RED("Red_rock_boulders_0"), 1, .4f, 1.3f, 30 } };
		T.Stacks = { { RED("Red_rock_balanced_#"), 3, 1.f, 2.4f, 0 } };
		T.Homes = { { { RED("Mining_house_0") }, .72f, -672, 7, 0 }, { { RED("Mining_house_1") }, .72f, -672, 7, 0 }, { { TEXT("Map/Wind_pump") }, .8f, 10, 4, 20 }, { { RED("Red_rock_balanced_2") }, 1.f, 30, 5, 0 }, { { RED("Mining_house_2") }, .72f, -672, 7, 0 } };
		T.Finds = { { { RED("Whale_skeleton") }, .42f, 1, 9, EWhere::Sand }, { { RED("Deck_chairs") }, 1.2f, 4, 3.6f, EWhere::Sand }, { { RED("Bathtub") }, 1.6f, 2, 4, EWhere::Sand }, { { RED("Rain_barrels") }, 1.3f, 4, 3, EWhere::Rim }, { { RED("Red_rock_balanced_0") }, .6f, 3, 4, EWhere::Rim },
			{ { TEXT("Map/Parasol_1") }, 1.6f, 4, 3.6f, EWhere::Sand }, { { RED("Rowing_boat_#") }, 1.5f, 3, 4, EWhere::Sand }, { { RED("Sign_no_diving") }, 1.f, 1, 3.5f, EWhere::Sand, true }, { { RED("Drum_buoy_#") }, 1.2f, 4, 4, EWhere::Water } };
		T.Groves = 15; T.Blades = 900; T.Drifts = 18;
		T.Road = TEXT("Materials/MI_Ground_Dirt"); // Redwater blows pale sand over its hard ground, and from up here that looks like stripes on the road
		return T;
	}
	FTheme Canyon()
	{
		FTheme T = Desert(); T.Road = nullptr;
		T.Ground = TEXT("Materials/MI_Ground_Dirt"); // red earth all over, without Redwater's stripes of blown sand
		T.LawnA = 0xd58058; T.LawnB = 0xeeb084; T.Shade = 0xbc664a; T.TrailA = 0xf4d79c; T.TrailB = 0xfff0c0; T.MudA = 0x8a4634; T.MudB = 0xb06a48;
		T.SandA = 0xf3dcb0; T.SandB = 0xfcebc8; T.WetA = 0xd8b98c; T.WetB = 0xe4c79c;
		T.Stacks = { { RED("Red_butte_#"), 3, .16f, .26f, 0 } };
		return T;
	}
	FTheme Snow()
	{
		FTheme T{ TEXT("Maps/Ski/Materials/MI_Ground_Grass"), 0xdfeaf7, 0xf6f9fd, 0xbdd2ee, 0xc4dcf0, 0xdcecf8, 0xa9cbe6, 0xb6d4ea, 0x7fa8c8, 0xc3d6ee, 0xd4e3f5, 0x8fb0dc, 0xa4c0e6, .55f, 0, 0, 1, Winter };
		T.Trees = { { TEXT("Maps/Ski/Plants/Snowfir_##_LOD0"), 3, .75f, 1.1f, 0 } };
		T.Bushes = { { TEXT("Maps/Ski/Plants/Youngfir_##_LOD0"), 3, 1.f, 1.7f, 0 }, { SKI("Snow_heap_#"), 3, .5f, 1.f, 5 } };
		T.Dune = { { SKI("Snow_heap_#"), 3, .5f, .9f, 5 } };
		T.Cover = { { TEXT("Maps/Ski/Plants/Youngfir_##_LOD0"), 3, .35f, .6f, 0 } };
		T.Flowers = {};
		T.Rocks = { { SKI("Snow_heap_#"), 3, .8f, 2.2f, 0 } };
		T.Stacks = { { TEXT("Map/Tuff_##"), 8, 3.f, 8.f, 0 } };
		T.Homes = { { { SKI("Chalet_0"), SKI("Chalet_0_windows") }, .72f, 10, 7, 180 }, { { SKI("Chalet_1"), SKI("Chalet_1_windows") }, .72f, 10, 7, 180 }, { { SKI("Church"), SKI("Church_windows") }, .5f, 10, 6, 180 }, { { SKI("Chalet_2"), SKI("Chalet_2_windows") }, .66f, 10, 7, 180 }, { { SKI("Frozen_bar") }, 1.2f, 10, 5, 180 } };
		T.Finds = { { { SKI("Sledge") }, 1.5f, 4, 3, EWhere::Rim }, { { SKI("Skis_in_the_snow") }, 1.2f, 5, 2.5f, EWhere::Rim }, { { SKI("Surfer_in_the_snow") }, 1.4f, 2, 3, EWhere::Rim }, { { SKI("Snowballs") }, 1.f, 4, 3, EWhere::Rim }, { { SKI("Avalanche_fence") }, 1.f, 4, 4, EWhere::Rim, true },
			{ { SKI("Sign_slope") }, .8f, 1, 4, EWhere::Rim, true }, { { SKI("Sign_school") }, .8f, 1, 4, EWhere::Rim, true }, { { SKI("Hockey_goal") }, 1.4f, 2, 3, EWhere::Sand }, { { TEXT("Map/Parasol_1") }, 1.6f, 2, 3.6f, EWhere::Sand }, { { RED("Rubber_duck") }, .75f, 1, 6, EWhere::Water } };
		T.Groves = 20; T.Blades = 70; T.Drifts = 0;
		return T;
	}
	FTheme Dusk()
	{
		FTheme T = Coast();
		T.Mood = Evening;
		T.Finds.Add({ { RED("Fishing_boat_Hope") }, .8f, 1, 9, EWhere::Water });
		return T;
	}
#undef RED
#undef SKI
	const FTheme& Theme(int32 Map)
	{
		static const FTheme All[] = { Coast(), Desert(), Snow(), Lagoon(), Canyon(), Dusk() };
		static const unsigned Seas[] = { 0x078FAE, 0xDB6946, 0x338AC9, 0x0A6FA8, 0x2E8C9A, 0x3B4C9B }; // the board's looks are told apart by their sea
		for (int32 i = 0; i < 6; ++i) if (Tide::Islands[Map].Paint.Sea == Seas[i]) return All[i];
		return All[0];
	}
	std::vector<Tide::Trail> Roads;

	/** Hills: how high the first road lies at each of its corners, and other places that are lifted, X and Y on the board. All in metres above the flat island. */
	struct FRelief { TArray<float> Corners; TArray<FVector> Tops; };
	const FRelief* Relief(int32 Map)
	{
		// Low in front and high at the back, so nothing hides the road from the player.
		static const FRelief Sunscreen{ { 0, 9, 14, 26, 15, 14, 5, 5, 15, 18 },
			{ { 130, 170, 17 }, { 330, 85, 25 }, { 560, 70, 32 }, { 760, 60, 35 }, { 1000, 75, 32 }, { 1180, 110, 27 }, { 1330, 170, 24 }, { 1060, 330, 21 }, { 150, 600, 10 }, { 130, 800, 6 }, { 1330, 640, 11 }, { 1340, 860, 5 } } };
		return Map == 0 ? &Sunscreen : nullptr;
	}
	/** The road's own height every metre, and places with a height that the land between them follows. */
	TArray<float> Climb;
	TArray<FVector> Pegs;
	void Survey(int32 Map)
	{
		Climb.Reset(); Pegs.Reset();
		const FRelief* R = Relief(Map);
		if (!R || Roads.empty()) return;
		const Tide::Trail& Road = Roads[0]; const auto& Turns = Tide::Islands[Map].Roads[0];
		constexpr float M = ATideLand::Unit * .01f;
		// Where along the road each corner is
		TArray<float> Where;
		for (const Tide::Point& T : Turns)
		{
			float Best = 1e9f, At = 0.f;
			for (float A = Where.Num() ? Where.Last() : 0.f; A <= Road.Length; A += 4.f) if (const float D = Tide::Distance(Road.At(A), T); D < Best) { Best = D; At = A; }
			Where.Add(At);
		}
		TArray<float> Raw;
		for (float A = 0.f; A <= Road.Length + 1.f / M; A += 1.f / M)
		{
			int32 I = 0; while (I + 2 < Where.Num() && Where[I + 1] < A) ++I;
			Raw.Add(FMath::Lerp(R->Corners[I], R->Corners[I + 1], FMath::Clamp((A - Where[I]) / FMath::Max(Where[I + 1] - Where[I], 1.f), 0.f, 1.f)));
		}
		// No kinks: every metre is the middle of the thirteen around it.
		for (int32 I = 0; I < Raw.Num(); ++I) { float Sum = 0.f; for (int32 K = -6; K <= 6; ++K) Sum += Raw[FMath::Clamp(I + K, 0, Raw.Num() - 1)]; Climb.Add(Sum / 13.f); }
		for (int32 I = 0; I < Climb.Num(); I += 3) { const Tide::Point P = Road.At(I / M); Pegs.Add(FVector(P.X, P.Y, Climb[I])); }
		Pegs.Append(R->Tops);
	}
}
using namespace TideGround;

ATideLand::ATideLand()
{
	PrimaryActorTick.bCanEverTick = false;
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	RootComponent->SetMobility(EComponentMobility::Movable);
}

void ATideLand::EndPlay(const EEndPlayReason::Type Reason)
{
	Clear();
	Super::EndPlay(Reason);
}

void ATideLand::Clear()
{
	if (Ground) Ground->DestroyComponent();
	Ground = nullptr;
	for (UInstancedStaticMeshComponent* C : Things) if (C) C->DestroyComponent();
	for (const auto& S : Stones) if (S.Value) S.Value->DestroyComponent();
	Stones.Reset(); Things.Reset(); Taken.Reset(); Waiting.Reset(); Capes.Reset(); Dry.Reset(); Lows.Reset(); High.Reset();
	if (Sea) Sea->Destroy();
	Sea = nullptr; Map = -1;
}

void ATideLand::Show(int32 Which)
{
	if (Which != Map) Rooms.Reset();
	Clear();
	const double Start = FPlatformTime::Seconds();
	Map = FMath::Clamp(Which, 0, Tide::Maps - 1);
	Dice.Initialize(8100 + Map);
	Roads.clear();
	for (int32 i = 0; i < int32(Tide::Islands[Map].Roads.size()); ++i) { Roads.emplace_back(); Roads.back().Layout(Map, i); }
	Survey(Map);
	Settle();
	Light();
	BuildGround();
	Furnish();
	Grow();
	Finish();
	Fill();
	for (const auto& R : TMap<FVector2D, float>(Rooms)) MakeRoom(R.Key, R.Value, true);
	UE_LOG(LogTemp, Display, TEXT("Tide: island %d stands after %.0f ms, %d plants and things of %d kinds"), Map, (FPlatformTime::Seconds() - Start) * 1000., Taken.Num(), Things.Num());
}

float ATideLand::Height(FVector2D Board) const
{
	if (High.IsEmpty()) return 0.f;
	const FVector2D P = ToWorld(Board);
	const int32 I = FMath::Clamp(int32(Algo::UpperBound(Cols, float(P.Y))) - 1, 0, W - 2), J = FMath::Clamp(int32(Algo::UpperBound(Rows, float(P.X))) - 1, 0, H - 2);
	const float X = FMath::Clamp((P.Y - Cols[I]) / (Cols[I + 1] - Cols[I]), 0.f, 1.f), Y = FMath::Clamp((P.X - Rows[J]) / (Rows[J + 1] - Rows[J]), 0.f, 1.f);
	return FMath::BiLerp(High[J * W + I], High[J * W + I + 1], High[(J + 1) * W + I], High[(J + 1) * W + I + 1], X, Y);
}

// ---------------------------------------------------------------- the ground

ATideLand::FSpot ATideLand::Look(FVector2D World) const
{
	FSpot S;
	const FVector2D B = ToBoard(World);
	const Tide::Point P{ float(B.X), float(B.Y) };
	const Tide::Island& Isle = Tide::Islands[Map];
	constexpr float M = Unit * .01f;
	S.In = Tide::Inland(Map, P) * M;
	for (const Tide::Trail& Road : Roads)
	{
		for (size_t i = 1; i < Road.Nodes.size(); ++i)
		{
			const Tide::Point A = Road.Nodes[i - 1], D = Road.Nodes[i] - A, E = P - A;
			const float L = FMath::Max(D.X * D.X + D.Y * D.Y, .01f);
			const float T = FMath::Clamp((D.X * E.X + D.Y * E.Y) / L, 0.f, 1.f), Far = FMath::Sqrt(FMath::Square(E.X - D.X * T) + FMath::Square(E.Y - D.Y * T)) * M;
			if (Far >= S.Road) continue;
			S.Road = Far;
			S.Along = (Road.Lengths[i - 1] + FMath::Sqrt(L) * T) * M;
			S.Side = (E.Y * D.X - E.X * D.Y) / FMath::Sqrt(L) * M;
		}
		// The tank stands on firm ground, also where the road ends close to the shore.
		S.In = FMath::Max(S.In, 13.f - Tide::Distance(P, Road.Nodes.back()) * M);
	}
	for (const FCape& K : Capes) S.In = FMath::Max(S.In, K.Radius - float(FVector2D::Distance(B, K.At)) * M);
	for (const Tide::Pool& W2 : Isle.Pools) S.Pool = FMath::Min(S.Pool, (Tide::Distance(P, W2.At) - W2.Radius) * M);
	S.Lift = Lift(B, S);
	return S;
}

bool ATideLand::Hilly() const { return Hills > 0.f && Pegs.Num() > 0; }

float ATideLand::Lift(FVector2D Board, const FSpot& S) const
{
	if (!Hilly()) return 0.f;
	const FWaves V(ToWorld(Board), Map);
	// Around each peg the land is nearly level, and halfway to the next one it falls steeply: terraces.
	double Sum = 0., All = 0.;
	const FVector2D B = Board + FVector2D(14.f * V.N, 14.f * V.M);
	for (const FVector& P : Pegs) { const double D = FMath::Square(P.X - B.X) + FMath::Square(P.Y - B.Y) + 60., W2 = 1. / (D * D * D * D * D * D); Sum += W2 * P.Z; All += W2; }
	// A cliff all around, close to the edge of what can be built on, and the beach below it.
	const float Coast = Smooth(-4.2f, -.4f, S.In + .7f * V.N + .5f * V.M);
	const float Land_ = float(Sum / All) * Coast;
	const float A = FMath::Clamp(S.Along, 0.f, float(Climb.Num() - 1)); const int32 I = FMath::Min(int32(A), Climb.Num() - 2);
	return Hills * FMath::Lerp(FMath::Lerp(Climb[I], Climb[I + 1], A - I), Land_, Smooth(Half + 1.2f, Half + 5.f, S.Road));
}

float ATideLand::Stand(FVector2D Board) const
{
	float Top = Height(Board);
	if (!Hilly()) return Top;
	// Surfers and the tank are always on the road, and that's smooth.
	for (const Tide::Trail& Road : Roads) if (Road.From({ float(Board.X), float(Board.Y) }) < 50.f) return Top;
	for (int32 I = 0; I < 8; ++I) Top = FMath::Max(Top, Height(Board + FVector2D(24, 0).GetRotated(I * 45.f)));
	return Top;
}

float ATideLand::Slope(FVector2D World) const
{
	const auto At = [&](float X, float Y) { return Height(ToBoard(World + FVector2D(X, Y))); };
	return FMath::Sqrt(FMath::Square(At(90, 0) - At(-90, 0)) + FMath::Square(At(0, 90) - At(0, -90))) / 180.f;
}

float ATideLand::Rise(FVector2D World, const FSpot& S) const
{
	const float Cut = Deep + (Hilly() ? .55f * FMath::Min(Hills, 1.f) : 0.f); // between hills the road is cut into the ground
	const FWaves V(World, Map);
	// The shore winds in and out, but never inside the land the board knows.
	const float Out = Beach + 1.9f * V.M + .5f * V.N + 1.6f * FMath::Sin(V.X * .105f + V.Y * .06f) + 1.2f * FMath::Cos(V.Y * .19f - V.X * .05f);
	const float D = S.In + Out; // metres from the water's edge
	const float Meadow = .10f * V.M + .035f * V.N + .5f * Smooth(1.5f, 5.f, S.In) * Smooth(11.f, 5.f, S.In) * Smooth(7.f, 11.f, S.Road) * (.5f + .5f * V.M);
	float Z;
	if (D > 0.f) Z = FMath::Lerp(Water + .02f + .05f * D + .02f * V.N, Meadow, Smooth(0.f, Out + 2.6f, D + .35f * V.N));
	else
	{
		// Shallows as wide as on the Coast, then it drops.
		const float Reef = 13.f + 5.f * FMath::Sin(V.X * .06f - V.Y * .045f) + 3.f * V.M;
		Z = Water - .11f * FMath::Min(-D, Reef) - 6.f * Smooth(Reef - 5.f, Reef + 20.f, -D) + .05f * V.N;
	}
	for (const FBank& K : Dry)
	{
		const float Away = FVector2D::Distance(World, ToWorld(K.At)) * .01f + 1.6f * V.M + .5f * V.N + 1.5f * FMath::Sin(V.X * .16f);
		const float Up = Away < K.Radius ? Water + K.High * Smooth(K.Radius, K.Radius * .35f, Away) : Water - .12f * FMath::Min(Away - K.Radius, 9.f) - 6.f * Smooth(6.f, 26.f, Away - K.Radius);
		Z = FMath::Max(Z, Up);
	}
	// Water nobody can build on: the sea comes up in it.
	if (S.Pool < 4.f) Z = FMath::Lerp(Water - 1.1f, Z, Smooth(-2.2f, .9f, S.Pool + .3f * V.N));
	// Where a road leaves the land, it goes on over a bar of sand.
	if (S.Along > 16.f) Z = FMath::Max(Z, -.16f - .24f * FMath::Max(S.Road - Half - 1.2f, 0.f) + .04f * V.N - 2.2f * Smooth(34.f, 16.f, S.Along) * Smooth(1.f, -3.f, S.In));
	// Turf bulges a little where the road was cut into it.
	Z += .13f * Smooth(Half + .5f, Half + 1.4f, S.Road) * Smooth(Half + 3.2f, Half + 1.4f, S.Road) * Smooth(-1.f, 2.f, S.In);
	// The road is pressed into the meadow, with a soft bank on both sides.
	const float Bed = FMath::Min(Z, FMath::Max(-Cut + .02f * V.N, Water - .3f));
	const float Bridge = FMath::Max(Smooth(16.f, 34.f, S.Along), Smooth(-3.f, 1.f, S.In));
	const float Way = Smooth(Half + 1.5f, Half - .2f, S.Road + .22f * V.N + .1f * V.Q);
	return (FMath::Lerp(Z, FMath::Lerp(Bed, -Cut + .02f * V.N, Bridge), Way) + S.Lift) * 100.f;
}

FLinearColor ATideLand::Paint(FVector2D World, const FSpot& S, float Up, float Steep) const
{
	// The Coast's own recipe, with heights counted from the water.
	const FTheme& L = Theme(Map);
	const FWaves V(World, Map);
	const float N = V.N, M = V.M, Q = V.Q, X = V.X, Y = V.Y, H0 = Up * .01f - Water - S.Lift;
	FLinearColor Grass = Mix(Hex(L.LawnA), Hex(L.LawnB), Smooth(-.62f, .8f, M + .31f * N + .12f * Q + .24f * FMath::Sin(.22f * Y + .08f * X)));
	Grass = Mix(Grass, Hex(L.Shade), L.Shady * Smooth(.1f, .95f, Noise(X * .38f + 78.f, Y * .34f)));
	const FLinearColor Mud = Mix(Hex(L.MudA), Hex(L.MudB), Smooth(-.6f, .6f, Q + N));
	FLinearColor Sand = Mix(Hex(L.SandA), Hex(L.SandB), Smooth(-.6f, .6f, M + .4f * N + .3f * Q));
	Sand = Mix(Sand, Mix(Hex(L.WetA), Hex(L.WetB), Smooth(-.5f, .5f, N + Q)), Smooth(.42f, .16f, H0 + .06f * N) * Smooth(-.9f, -.25f, H0));
	Sand = Mix(Sand, Hex(L.DeepC), Smooth(-1.5f, -6.f, H0));
	// Seen from 400 m, soft paint looks out of focus next to the towers. So every point gets a dab of its own, longer along the wind, like the tips of the grass.
	const auto Dab = [](float P, float R) { const float K = FMath::Sin(P * 127.1f + R * 311.7f) * 43758.547f; return K - FMath::FloorToFloat(K); };
	const float Grit = Dab(FMath::RoundToFloat(World.X / 37.f), FMath::RoundToFloat(World.Y / 37.f)) - .5f, Tuft = Dab(FMath::FloorToFloat((World.X + World.Y) / 90.f), FMath::FloorToFloat((World.X - World.Y) / 210.f)) - .5f;
	Grass = Grass * (1.f + .30f * Grit + .22f * Tuft);
	Sand = Sand * (1.f + .09f * Grit);
	Grass.A = L.LawnAlpha; Sand.A = L.SandAlpha;
	// Grass gives way to sand where the ground starts to fall.
	FLinearColor C = Mix(Grass, Sand, Smooth(1.1f, -.9f, S.In + 1.1f * M + .8f * N + .35f * Q));
	if (Hilly())
	{
		// Steep ground is bare rock in layers, dark in the cracks, with grass hanging over the edge.
		const float Layer = .5f + .5f * FMath::Sin((Up * .01f + .8f * N + .5f * M) * 1.35f);
		FLinearColor Rock = Mix(Hex(0x9a6a48), Hex(0xe2b27c), Layer * .75f + .25f * Smooth(-.6f, .6f, Q));
		Rock = Rock * (1.f + .1f * Grit); Rock.A = 1.f; // on a wall every point is a metre high, and more would look like combed hair
		C = Mix(C, Rock, Smooth(.55f, .85f, Steep + .12f * N + .1f * Q) * Smooth(Half + .2f, Half + 1.f, S.Road));
	}
	// The road: warm trail, darker tracks, a ragged earthy rim.
	FLinearColor Trail = Mix(Hex(L.TrailA), Hex(L.TrailB), Smooth(-1.5f, .5f, M + .46f * N));
	const float A = S.Along, T = S.Side;
	// Two tyre tracks that wander a little and fade in and out, and a paler crown between them. More of them look like planks from high up.
	const float Ruts = FMath::Abs(FMath::Abs(T + .45f * FMath::Sin(A * .21f) + .2f * FMath::Sin(A * .49f)) - 1.65f);
	Trail = Mix(Trail, Mud, .5f * Smooth(.75f, .2f, Ruts + .25f * Q) * Smooth(-1.3f, .2f, N + M + .3f * Q));
	Trail = Trail * (1.f + .16f * Grit);
	Trail.A = L.RoadAlpha;
	FLinearColor Rim = Mud; Rim.A = L.RoadAlpha;
	const float Edge = S.Road + .16f * N + .14f * Q + .16f * Grit, Dry_ = Smooth(.15f, .75f, H0);
	C = Mix(C, Rim, .85f * Dry_ * Smooth(Half + .8f, Half + .35f, Edge));
	C = Mix(C, Trail, Dry_ * Smooth(Half + .12f, Half - .28f, Edge) * FMath::Lerp(1.f, .72f, Smooth(-Water - .2f, .3f, H0)));
	if (S.Pool < 5.f) C = Mix(C, Sand, Smooth(2.4f, .9f, S.Pool + .5f * N));
	const float Alpha = FMath::Clamp(C.A, 0.f, 1.f);
	// The big maps' ground keeps its colours as plain light, and the paint material makes them deeper once more. Without the same step the island looks pale next to them.
	FLinearColor Out(C.GetClamped().ToFColor(false));
	Out.A = Alpha;
	return Out;
}

void ATideLand::BuildGround()
{
	High.SetNumUninitialized(W * H);
	TArray<FSpot> Spots; Spots.SetNumUninitialized(W * H);
	const auto At = [](int32 I, int32 J) { return FVector2D(Rows[J], Cols[I]); };
	ParallelFor(H, [&](int32 J) { for (int32 I = 0; I < W; ++I) { FSpot& S = Spots[J * W + I]; S = Look(At(I, J)); High[J * W + I] = Rise(At(I, J), S); } });

	TArray<FVector3f> Up; TArray<FVector4f> Dye; Up.SetNumUninitialized(W * H); Dye.SetNumUninitialized(W * H);
	ParallelFor(H, [&](int32 J)
	{
		for (int32 I = 0; I < W; ++I)
		{
			const int32 A = FMath::Max(I - 1, 0), B = FMath::Min(I + 1, W - 1), C = FMath::Max(J - 1, 0), D = FMath::Min(J + 1, H - 1);
			const float North_ = (High[D * W + I] - High[C * W + I]) / (Rows[D] - Rows[C]), East_ = (High[J * W + B] - High[J * W + A]) / (Cols[B] - Cols[A]);
			Up[J * W + I] = FVector3f(-North_, -East_, 1.f).GetSafeNormal();
			Dye[J * W + I] = FVector4f(Paint(At(I, J), Spots[J * W + I], High[J * W + I], FMath::Sqrt(North_ * North_ + East_ * East_)));
		}
	});

	FMeshDescription Mesh;
	FStaticMeshAttributes Looks(Mesh);
	Looks.Register();
	Looks.GetVertexInstanceUVs().SetNumChannels(2);
	const FPolygonGroupID Group = Mesh.CreatePolygonGroup();
	Looks.GetPolygonGroupMaterialSlotNames()[Group] = "Ground";
	const TCHAR* Paved = Theme(Map).Road; FPolygonGroupID Way = Group;
	if (Paved) { Way = Mesh.CreatePolygonGroup(); Looks.GetPolygonGroupMaterialSlotNames()[Way] = "Road"; }
	Mesh.ReserveNewVertices(W * H); Mesh.ReserveNewVertexInstances(W * H); Mesh.ReserveNewTriangles(W * H * 2); Mesh.ReserveNewEdges(W * H * 3);
	auto Places = Looks.GetVertexPositions(); auto Normals = Looks.GetVertexInstanceNormals(); auto Tangents = Looks.GetVertexInstanceTangents();
	auto Signs = Looks.GetVertexInstanceBinormalSigns(); auto Colours = Looks.GetVertexInstanceColors(); auto Uvs = Looks.GetVertexInstanceUVs();
	TArray<FVertexInstanceID> Corners; Corners.Reserve(W * H);
	for (int32 J = 0; J < H; ++J)
		for (int32 I = 0; I < W; ++I)
		{
			const int32 K = J * W + I; const FVector2D P = At(I, J);
			const FVertexID V = Mesh.CreateVertex();
			Places[V] = FVector3f(P.X, P.Y, High[K]);
			const FVertexInstanceID C = Corners.Add_GetRef(Mesh.CreateVertexInstance(V));
			Normals[C] = Up[K]; Tangents[C] = FVector3f(1, 0, 0); Signs[C] = 1.f; Colours[C] = Dye[K]; // The snow draws its piste from these: metres from its middle, with the edge at 6.85, and metres along. The second layer is for round jumps and lips, there are none.
			Uvs.Set(C, 0, FVector2f(FMath::Min(Spots[K].Road * 6.85f / Half, 400.f) * (Spots[K].Side < 0.f ? -1.f : 1.f), 1.f - FMath::Min(Spots[K].Along, 900.f))); Uvs.Set(C, 1, FVector2f(900.f, -899.f));
		}
	for (int32 J = 0; J + 1 < H; ++J)
		for (int32 I = 0; I + 1 < W; ++I)
		{
			const int32 A = J * W + I, B = A + 1, C = A + W, D = C + 1;
			const auto On = [&](int32 K) { return Spots[K].Road < Half + .25f && Spots[K].In > -3.f; };
			const FPolygonGroupID G = Paved && On(A) && On(B) && On(C) && On(D) ? Way : Group;
			// Split along the flatter way, so banks and shores don't look like teeth.
			if (FMath::Abs(High[A] - High[D]) < FMath::Abs(High[B] - High[C])) { Mesh.CreateTriangle(G, { Corners[A], Corners[B], Corners[D] }); Mesh.CreateTriangle(G, { Corners[A], Corners[D], Corners[C] }); }
			else { Mesh.CreateTriangle(G, { Corners[A], Corners[B], Corners[C] }); Mesh.CreateTriangle(G, { Corners[B], Corners[D], Corners[C] }); }
		}

	UStaticMesh* Made = NewObject<UStaticMesh>(this, NAME_None, RF_Transient);
#if WITH_EDITORONLY_DATA
	Made->GetStaticMaterials().Add(FStaticMaterial(nullptr, "Ground", "Ground"));
	if (Paved) Made->GetStaticMaterials().Add(FStaticMaterial(nullptr, "Road", "Road"));
#else
	Made->GetStaticMaterials().Add(FStaticMaterial(nullptr, "Ground"));
	if (Paved) Made->GetStaticMaterials().Add(FStaticMaterial(nullptr, "Road"));
#endif
	Made->bAllowCPUAccess = true; // the ground is also what the sea feels and gulls sit on
	UStaticMesh::FBuildMeshDescriptionsParams How;
	How.bFastBuild = true; How.bCommitMeshDescription = false; How.bMarkPackageDirty = false; How.bAllowCpuAccess = true;
	How.PerLODOverrides.AddDefaulted_GetRef().bUseFullPrecisionUVs = true; // half the bits are too few for metres along a road
	if (!Made->BuildFromMeshDescriptions({ &Mesh }, How) || !Made->GetRenderData()) return;
	for (FStaticMaterial& Worn : Made->GetStaticMaterials()) if (!Worn.UVChannelData.bInitialized) Worn.UVChannelData = FMeshUVChannelInfo(1.f);
	if (UBodySetup* Body = Made->GetBodySetup()) { Body->CollisionTraceFlag = CTF_UseComplexAsSimple; Body->CreatePhysicsMeshes(); }

	Ground = NewObject<UStaticMeshComponent>(this);
	Ground->SetupAttachment(RootComponent);
	Ground->SetStaticMesh(Made);
	const auto Worn = [this](const TCHAR* Name)
	{
		// The paint's own mottling is made for a driver's eyes. From up here a finer and fainter one looks sharper.
		UMaterialInstanceDynamic* Paint = UMaterialInstanceDynamic::Create(Cast<UMaterialInterface>(Asset(Name)), this);
		if (Paint) { Paint->SetScalarParameterValue("Freq", 1.7f * Strokes); Paint->SetScalarParameterValue("Mottle", .6f); }
		return Paint;
	};
	Ground->SetMaterial(0, Worn(Theme(Map).Ground));
	if (Paved) Ground->SetMaterial(1, Worn(Paved));
	Ground->SetCollisionProfileName("BlockAll");
	Ground->SetCanEverAffectNavigation(false);
	Ground->RegisterComponent();
}

// ---------------------------------------------------------------- what stands on it

bool ATideLand::Free(FVector2D World, float Gap)
{
	for (const auto& T : Taken) if (FVector2D::DistSquared(T.Key, World) < FMath::Square((T.Value + Gap) * 100.f)) return false;
	return true;
}

void ATideLand::Put(const FString& Mesh, FVector2D World, float Yaw, float Size, float Sink, bool bLean, float Up)
{
	const float Z = Up < MAX_flt ? Up : Height(ToBoard(World)) - Sink;
	FQuat Turn(FVector::UpVector, FMath::DegreesToRadians(Yaw));
	if (bLean)
	{
		const auto High_ = [&](float X, float Y) { return Height(ToBoard(World + FVector2D(X, Y))); };
		Turn = FQuat::FindBetweenNormals(FVector::UpVector, FVector(High_(-90, 0) - High_(90, 0), High_(0, -90) - High_(0, 90), 180.).GetSafeNormal()) * Turn;
	}
	Waiting.FindOrAdd(Mesh).Add(FTransform(Turn, FVector(World, Z), FVector(Size)));
}

/** Looks for room behind the island for the houses, and leaves out the small islands that would lie in the way. */
void ATideLand::Settle()
{
	const float M = Unit * .01f;
	Capes.Reset(); Dry.Reset();
	const auto Ships = [&](FVector2D B, float Gap)
	{
		for (const Tide::Trail& R : Roads)
		{
			const Tide::Point A = R.Nodes.front(), I = R.At(30.f), Way = (A - I) * (1.f / FMath::Max(Tide::Distance(A, I), .01f)), Ship = A + Way * 220.f;
			if (Tide::Distance({ float(B.X), float(B.Y) }, Ship) * M < Gap) return true;
		}
		return false;
	};
	const int32 Homes = Theme(Map).Homes.Num();
	for (int32 i = 0; i < Homes; ++i)
		for (float Off = 0.f; Off < 130.f; Off += 13.f)
		{
			// The first one stands in the west, the others follow with room for palms in between.
			const float X = 128.f + i * 1130.f / FMath::Max(Homes - 1, 1) + (i == 2 ? -170.f : 0.f) + Off; float Y = -60.f;
			while (Y < 700.f && Tide::Inland(Map, { X, Y }) < 0.f) Y += 6.f;
			const FVector2D B(X, Y - 26.f); const FSpot S = Look(ToWorld(B));
			if (Y > 420.f || S.Road < 12.5f || Ships(B, 27.f)) continue;
			bool bFree = true; for (const FCape& K : Capes) bFree &= FVector2D::Distance(K.At, B) * M > 15.f;
			if (!bFree) continue;
			Capes.Add({ B, 10.5f }); break;
		}
	for (const FBank& K : Banks())
	{
		if (Tide::Inland(Map, { float(K.At.X), float(K.At.Y) }) * M > -(K.Radius + 9.f) || Ships(K.At, K.Radius + 26.f)) continue;
		Dry.Add(K);
	}
}

/** The weather of the map the island borrows its look from. */
void ATideLand::Evening(float Late, bool bLast)
{
	Hour = FMath::Clamp(Late, 0.f, 1.f);
	Light(bLast);
}

void ATideLand::Light(bool bSky)
{
	FMood L = Theme(Map).Mood; UWorld* World = GetWorld();
	if (Hour > 0.f)
	{
		// Every island gets the same end of its day: two thirds of the way to gold, and then on to a violet dusk. The sun is low then, so flat ground gets most of its light from the sky.
		const FMood Gold{ 15.f, { 1, .45f, .14f }, 1.7f, { 1, .62f, .42f }, { .5f, .25f, .13f }, { 1, .55f, .26f }, { .72f, .48f, .55f }, { .14f, .19f, .5f }, .42f, .5f, .0036f, { .96f, .54f, .34f }, .25f, 8300, .06f, 1.08f, 0, 0 };
		const FMood Dusk{ 11.f, { 1, .28f, .12f }, 1.35f, { .72f, .5f, .95f }, { .3f, .14f, .25f }, { 1, .36f, .24f }, { .5f, .24f, .5f }, { .05f, .06f, .3f }, .4f, .5f, .0042f, { .75f, .32f, .42f }, .1f, 7300, .1f, 1.1f, 0, 0 };
		constexpr float Turns = .66f;
		const float Golden = FMath::Min(Hour / Turns, 1.f), Dark = FMath::Max((Hour - Turns) / (1.f - Turns), 0.f);
		float Part = 0.f;
		const auto Warm = [&Part](FLinearColor& A, const FLinearColor& B) { A = FMath::Lerp(A, B, Part); };
		const auto Move = [&Part](float& A, float B) { A = FMath::Lerp(A, B, Part); };
		const auto To = [&](const FMood& Mood, float How)
		{
			Part = How;
			Warm(L.SunColour, Mood.SunColour); Warm(L.SkyColour, Mood.SkyColour); Warm(L.Bounce, Mood.Bounce); Warm(L.Horizon, Mood.Horizon); Warm(L.Middle, Mood.Middle); Warm(L.Top, Mood.Top); Warm(L.HazeColour, Mood.HazeColour);
			Move(L.Sun, Mood.Sun); Move(L.Sky, Mood.Sky); Move(L.MiddleAt, Mood.MiddleAt); Move(L.Power, Mood.Power); Move(L.Haze, Mood.Haze); Move(L.Exposure, Mood.Exposure); Move(L.Warmth, Mood.Warmth); Move(L.Tint, Mood.Tint); Move(L.Saturation, Mood.Saturation);
		};
		To(Gold, Golden); if (Dark > 0.f) To(Dusk, Dark);
	}
	if (TActorIterator<ADirectionalLight> It(World); It)
	{
		if (!bKnown) { Sun = It->GetActorRotation(); bKnown = true; }
		It->SetActorRotation(L.Pitch != 0.f ? FRotator(L.Pitch, Sun.Yaw + L.Yaw, 0) : Sun);
		It->GetLightComponent()->SetIntensity(L.Sun); It->GetLightComponent()->SetLightColor(L.SunColour, true);
	}
	for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
		if (UStaticMeshComponent* C = It->GetStaticMeshComponent(); C->GetStaticMesh() && C->GetStaticMesh()->GetName().Contains(TEXT("SkySphere")))
			if (UMaterialInstanceDynamic* Now = Cast<UMaterialInstanceDynamic>(C->GetMaterial(0)) ? Cast<UMaterialInstanceDynamic>(C->GetMaterial(0)) : C->CreateDynamicMaterialInstance(0))
			{
				Now->SetVectorParameterValue("Horizon", L.Horizon); Now->SetVectorParameterValue("Middle", L.Middle); Now->SetVectorParameterValue("Top", L.Top);
				Now->SetScalarParameterValue("Power", L.Power); Now->SetScalarParameterValue("MiddleAt", L.MiddleAt);
			}
	if (TActorIterator<ASkyLight> It(World); It)
	{
		USkyLightComponent* C = It->GetLightComponent();
		C->SetIntensity(L.Sky); C->SetLightColor(L.SkyColour); C->SetLowerHemisphereColor(L.Bounce); if (bSky) C->RecaptureSky();
	}
	if (TActorIterator<AExponentialHeightFog> It(World); It)
	{
		// The camera sits 400 m away here, so the haze only starts behind the island.
		It->GetComponent()->SetFogDensity(L.Haze); It->GetComponent()->SetFogInscatteringColor(L.HazeColour); It->GetComponent()->SetStartDistance(42000.f);
	}
	if (TActorIterator<APostProcessVolume> It(World); It)
	{
		FPostProcessSettings& P = It->Settings;
		P.AutoExposureBias = L.Exposure; P.WhiteTemp = L.Warmth; P.WhiteTint = L.Tint; P.ColorSaturation = FVector4(1, 1, 1, L.Saturation);
		// The evening also tints what the lights can't: bright places turn to gold, and the shade to violet.
		const double Late = FMath::Clamp(Hour / .66f, 0.f, 1.f), Dark = FMath::Max((Hour - .66f) / .34f, 0.f);
		P.bOverride_ColorGainHighlights = P.bOverride_ColorGainShadows = P.bOverride_ColorGainMidtones = true;
		P.ColorGainHighlights = FVector4(1 + .06 * Late, 1 - .05 * Late - .04 * Dark, 1 - .22 * Late - .02 * Dark, 1);
		P.ColorGainMidtones = FVector4(1 + .07 * Late, 1 - .03 * Late - .09 * Dark, 1 - .1 * Late + .1 * Dark, 1 - .1 * Dark);
		P.ColorGainShadows = FVector4(1, 1 - .1 * Late - .1 * Dark, 1 + .12 * Late + .18 * Dark, 1 - .12 * Dark);
	}
}

/** The things people brought and what the sea left: they come first, plants go around them. */
void ATideLand::Furnish()
{
	const FTheme& L = Theme(Map);
	const auto Take = [this](FVector2D P, float R) { Taken.Emplace(P, R); };
	const auto Any = [this](float A, float B) { return Dice.FRandRange(A, B); };
	const auto Where = [&] { return FVector2D(Any(South + 1500, North - 1500), Any(West + 1500, East - 1500)); };
	for (const Tide::Trail& Road : Roads)
	{
		// The surfers come off a landing ship, as on the Coast. Its bow lies on the beach where each road starts.
		const Tide::Point A = Road.Nodes.front(), B = Road.At(30.f); const FVector2D Bow = ToWorld({ A.X, A.Y }), In = (ToWorld({ B.X, B.Y }) - Bow).GetSafeNormal(), C = Bow - In * 2650.f;
		const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(In.Y, In.X)) + 90.f;
		for (const TCHAR* Part : { TEXT("Map/Reef_runner_landing_ship"), TEXT("Map/Reef_runner_sail_and_pennants") }) Put(Part, C, Yaw, 1.f, 0.f, false, Level);
		Take(C, 23.f);
		// Small stones along both sides of the road
		for (float Along = 100.f; Along < Road.Length - 60.f; Along += Any(3.f, 9.f))
		{
			const float Side = Dice.FRand() < .5f ? -1.f : 1.f; const Tide::Point P = Road.At(Along), S = Road.Side(Along); const bool bMiddle = Dice.FRand() < .18f; const float Off = (bMiddle ? Any(-3.f, 3.f) : Any(36.f, 43.f)) * Side;
			const FVector2D Q = ToWorld({ P.X + S.X * Off, P.Y + S.Y * Off });
			if (bMiddle || Look(Q).Road > 4.1f) Put(FString::Printf(TEXT("Map/Shingle_0%d"), Dice.RandHelper(5)), Q, Any(0, 360), bMiddle ? Any(.3f, .6f) : Any(.5f, 1.3f), 2.f, true);
		}
		// Flags show where the road comes ashore, stakes stand on the outside of its bends.
		for (const float Side : { -1.f, 1.f })
		{
			const auto Beside = [&](float Along, float Off) { const Tide::Point P = Road.At(Along), S = Road.Side(Along); return ToWorld(FVector2D(P.X + S.X * Off * Side, P.Y + S.Y * Off * Side)); };
			for (int32 k = 0; k < 2; ++k)
			{
				const FVector2D P = Beside(18.f + 42.f * k, 52.f);
				Put(FString::Printf(TEXT("Map/Port_flag_%d"), 1 + (k * 2 + (Side > 0 ? 1 : 0)) % 4), P, 90.f, 1.7f, 15.f); Take(P, 1.4f);
			}
			for (float Along = 150.f; Along < Road.Length - 150.f; Along += 74.f)
			{
				const Tide::Point Was = Road.Side(Along - 30.f), Is = Road.Side(Along + 30.f);
				if (Was.X * Is.X + Was.Y * Is.Y > .93f || (Was.X * Is.Y - Was.Y * Is.X) * Side > 0.f) continue;
				const FVector2D P = Beside(Along, 47.f);
				if (Look(P).Road < 5.f || !Free(P, .6f)) continue;
				Put(TEXT("Map/Course_stake"), P, Any(0, 360), 1.9f); Take(P, .5f);
			}
		}
	}
	for (int32 i = 0; i < Capes.Num() && i < L.Homes.Num(); ++i)
	{
		const FHome& Home = L.Homes[i]; const FVector2D P = ToWorld(Capes[i].At);
		for (const TCHAR* Part : Home.Parts) Put(Part, P, Home.Yaw, Home.Size, Home.Sink);
		Take(P, Home.Room);
	}

	// Each group of rocks has one big one.
	FVector2D P; FSpot S;
	for (int32 Try = 0, Groups = 0; Try < 5000 && Groups < 9; ++Try)
	{
		P = Where(); S = Look(P);
		if (S.In < -22.f || S.In > -7.f || S.Road < 9.f || S.Pool < 3.f || !Free(P, 9.f)) continue;
		++Groups; Take(P, 4.f);
		for (int32 k = 0; k < 5; ++k)
		{
			const FKind& R = L.Rocks[Dice.RandHelper(L.Rocks.Num())]; const float Size = k ? Any(R.Low, FMath::Lerp(R.Low, R.High, .4f)) : Any(FMath::Lerp(R.Low, R.High, .55f), R.High), A = Any(0, 360);
			Put(Name(R), P + (k ? FVector2D(1, 0).GetRotated(A) * Any(190, 420) : FVector2D::ZeroVector), Any(0, 360), Size, R.Sink * Size);
		}
	}
	// Rocks break out of the cliffs and the steep banks between the terraces.
	if (Hilly())
		for (int32 Try = 0, Done = 0; Try < 60000 && Done < 640; ++Try)
		{
			P = Where(); S = Look(P);
			if (S.In < -5.f || S.Road < 7.f) continue;
			const float Steep = Slope(P); if (Steep < .8f) continue;
			const FKind& R = L.Rocks[Dice.RandHelper(L.Rocks.Num())]; const float Size = Any(.7f, FMath::Clamp(.6f + Steep * .8f, 1.3f, 3.2f)); // the higher the wall, the bigger the rocks
			++Done; Put(Name(R), P, Any(0, 360), Size, 55.f * Size);
		}
	// What people left on the beach, in the water and at the edge of the meadow. Tall things stay where they hide nothing.
	for (const FFind& F : L.Finds)
		for (int32 Try = 0, Done = 0, Many = FMath::RoundToInt(F.Many * Finds); Try < 7000 && Done < Many; ++Try)
		{
			P = Where(); S = Look(P); const float Z = Height(ToBoard(P));
			const bool bFits = F.Where == EWhere::Sand ? S.In > (Hilly() ? -8.5f : -6.f) && S.In < -1.8f && Z > Level + 30.f : F.Where == EWhere::Water ? S.In > -30.f && S.In < -13.f && Z < Level - 45.f : S.In > -2.5f && S.In < 2.5f && Z > Level + 80.f;
			if (!bFits || (Hilly() && Slope(P) > .45f) || S.Road < 8.f + F.Room * .5f || S.Pool < 4.f || !Free(P, F.Room)) continue;
			const float Yaw = F.bFace ? Any(-20, 20) : Any(0, 360);
			for (const TCHAR* Part : F.Parts) Put(Name({ Part, 2, 1, 1, 0 }), P, Yaw, F.Size, F.Sink, false, F.Where == EWhere::Water ? Level - 12.f : MAX_flt);
			++Done; Take(P, F.Room);
		}
	// Shingles gather in drifts along the water, with a starfish here and there.
	for (int32 Try = 0, Done = 0; Try < 9000 && Done < 190 * Finds; ++Try)
	{
		P = Where();
		const float Z = Height(ToBoard(P)); const FWaves V(P, Map);
		if (Z < Level - 25.f || Z > Level + 85.f || V.M + .5f * V.N < -.1f) continue;
		S = Look(P); if (S.Road < 6.f) continue;
		++Done; Put(FString::Printf(TEXT("Map/Shingle_0%d"), Dice.RandHelper(5)), P, Any(0, 360), Any(.35f, 1.1f), 0.f, true);
		if (Done % 14 == 0) { const FVector2D Q = P + FVector2D(Any(-200, 200), Any(-200, 200)); Put(FString::Printf(TEXT("Map/Ochre_star_%d"), Dice.RandHelper(2)), Q, Any(0, 360), Any(1.f, 1.7f), 0.f, true); }
	}
	// Stacks out in the deep.
	for (const FVector2D B : { FVector2D(-330, -60), FVector2D(-420, 610), FVector2D(60, 1330), FVector2D(870, -260), FVector2D(1500, -210), FVector2D(1620, 1200), FVector2D(840, 1390) })
	{
		const FVector2D C = ToWorld(B); if (!Free(C, 12.f)) continue;
		for (int32 k = 0; k < 5; ++k)
		{
			const FKind& R = L.Stacks[Dice.RandHelper(L.Stacks.Num())]; const float Size = k ? Any(R.Low, FMath::Lerp(R.Low, R.High, .5f)) : Any(FMath::Lerp(R.Low, R.High, .6f), R.High);
			Put(Name(R), C + (k ? FVector2D(1, 0).GetRotated(k * 90.f + Any(-30, 30)) * Any(450, 800) : FVector2D::ZeroVector), Any(0, 360), Size, 0.f, false, Level - 180.f + (k ? 0.f : 120.f));
		}
	}
}

FString ATideLand::Name(const FKind& Kind)
{
	const int32 K = Dice.RandHelper(Kind.Count);
	return FString(Kind.Name).Replace(TEXT("##"), *FString::Printf(TEXT("%02d"), K)).Replace(TEXT("#"), *FString::FromInt(K));
}

/** Dense along the rim, low in the meadow, nothing tall where it would hide the road or a tower. */
void ATideLand::Grow()
{
	const FTheme& L = Theme(Map);
	const auto Any = [this](float A, float B) { return Dice.FRandRange(A, B); };
	const auto Plant = [&](const TArray<FKind>& From, FVector2D P, bool bLean = false) { const FKind& K = From[Dice.RandHelper(From.Num())]; Put(Name(K), P, Any(0, 360), Any(K.Low, K.High), K.Sink, bLean); };
	const auto Where = [&] { return FVector2D(Any(South + 1200, North - 1200), Any(West + 1200, East - 1200)); };
	FVector2D P;
	// On a hill the tank stands high, and a palm below it would hide it.
	const auto Hides = [&](FVector2D Q) { return Hilly() && !Roads.empty() && FVector2D::Distance(Q, ToWorld({ Roads[0].Nodes.back().X, Roads[0].Nodes.back().Y })) < 2300.; };
	// Trees in groups on the sand and the rim. In the south they stand further out: the camera looks over them from there.
	for (int32 Try = 0, Groups = 0; Try < 9000 && Groups < FMath::RoundToInt(L.Groves * Plants); ++Try)
	{
		P = Where(); const FSpot S = Look(P); const FVector2D B = ToBoard(P); const float Z = Height(B);
		const bool bBank = S.In < -20.f && Z > Level + 35.f, bSouth = B.Y > 830., bBack = Hilly() && B.Y < 170.;
		if (!bBank && (S.In < -6.5f || S.In > (bSouth ? -4.f : bBack ? 9.f : 2.5f) || S.Road < 11.f || S.Pool < 6.f || Z < Level + 40.f)) continue;
		if (!Free(P, bBank ? 5.f : 7.f) || (Hilly() && Slope(P) > .6f) || Hides(P)) continue;
		++Groups; const int32 Many = 2 + Dice.RandHelper(3);
		for (int32 k = 0; k < Many; ++k)
		{
			const FVector2D Q = k ? P + FVector2D(1, 0).GetRotated(k * 360.f / Many + Any(-40, 40)) * Any(260, 480) : P; const FSpot T = Look(Q);
			if (T.Road < 9.f || (T.In > (bSouth ? -3.f : bBack ? 10.f : 3.5f)) || Height(ToBoard(Q)) < Level + 25.f || (Hilly() && Slope(Q) > .6f) || Hides(Q)) continue;
			Plant(L.Trees, Q); Taken.Emplace(Q, 1.6f);
			for (int32 j = 0; j < 4; ++j)
			{
				const FVector2D R = Q + FVector2D(1, 0).GetRotated(Any(0, 360)) * Any(130, 300);
				if (Look(R).Road < 6.8f || Height(ToBoard(R)) < Level + 30.f) continue;
				Plant(j % 2 ? L.Bushes : L.Dune, R);
			}
		}
		Taken.Emplace(P, 3.5f);
	}
	// Bushes and big leaves along the edge of the meadow
	for (int32 Try = 0, Done = 0; Try < 12000 && Done < 230 * Plants; ++Try)
	{
		P = Where(); const FSpot S = Look(P); const FWaves V(P, Map);
		if (S.In < -3.2f || S.In > 4.f || S.Road < 7.4f || S.Pool < 1.6f || Height(ToBoard(P)) < Level + 40.f || V.M + .6f * V.N < -.15f || !Free(P, .7f) || (Hilly() && Slope(P) > .8f)) continue;
		++Done; Plant(S.In < -1.2f ? L.Dune : L.Bushes, P); Taken.Emplace(P, .8f);
	}
	// Fine grass everywhere, thicker in patches, thin where the grass is short, and never on the road.
	for (int32 Try = 0, Done = 0; Try < 40000 && Done < L.Blades * Plants; ++Try)
	{
		P = Where(); const FSpot S = Look(P); const FWaves V(P, Map);
		if (S.In < -1.2f || S.Road < 6.3f || S.Pool < 1.4f || (Hilly() && Slope(P) > .6f)) continue;
		if (Dice.FRand() > Smooth(-.35f, .6f, Noise(V.X * .3f + 20.f, V.Y * .3f)) * .75f + .35f * Smooth(6.f, 1.f, S.In)) continue;
		++Done; Plant(L.Cover, P, true);
	}
	// Flowers in drifts of one colour
	for (int32 Try = 0, Drifts = 0; Try < 3000 && Drifts < L.Drifts * Plants && L.Flowers.Num(); ++Try)
	{
		P = Where(); const FSpot S = Look(P);
		if (S.In < 0.f || S.Road < 7.f || S.Pool < 2.5f || !Free(P, 5.f)) continue;
		++Drifts; Taken.Emplace(P, 2.f); const FKind& K = L.Flowers[Dice.RandHelper(L.Flowers.Num())]; const FString Same = Name(K);
		for (int32 k = 0; k < 11; ++k)
		{
			const FVector2D Q = P + FVector2D(Any(-230, 230), Any(-330, 330)); const FSpot T = Look(Q);
			if (T.In < -.5f || T.Road < 6.2f || (Hilly() && Slope(Q) > .6f)) continue;
			Put(Same, Q, Any(0, 360), Any(K.Low, K.High), K.Sink);
		}
	}
}

void ATideLand::Finish()
{
	for (auto& Kind : Waiting)
	{
		const FString Name = FPaths::GetCleanFilename(Kind.Key);
		UStaticMesh* Mesh = Cast<UStaticMesh>(Asset(Kind.Key));
		if (!Mesh) { UE_LOG(LogTemp, Warning, TEXT("Tide: no mesh %s"), *Kind.Key); continue; }
		const bool bPlant = Kind.Key.Contains(TEXT("Plants/")), bCover = Name.StartsWith(TEXT("Dune")) || Name.StartsWith(TEXT("Oats")) || Name.StartsWith(TEXT("Goldgrass")), bLow = bCover || Name.StartsWith(TEXT("Poppy")) || Name.StartsWith(TEXT("Marigold")) || Name.StartsWith(TEXT("Youngfir"));
		UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(this, Mesh->GetNumLODs() > 1 ? UHierarchicalInstancedStaticMeshComponent::StaticClass() : UInstancedStaticMeshComponent::StaticClass());
		if (bPlant) C->ShadowCacheInvalidationBehavior = EShadowCacheInvalidationBehavior::Rigid; // they sway, their shadows stay
		C->SetupAttachment(RootComponent);
		C->SetStaticMesh(Mesh);
		C->SetCollisionProfileName(bPlant ? "NoCollision" : "BlockAll");
		if (Name.StartsWith(TEXT("Tuff")) || Name.StartsWith(TEXT("Shingle")) || Name.StartsWith(TEXT("Red_")) || Name.StartsWith(TEXT("Snow_heap")) || Name.StartsWith(TEXT("Rubber")) || Name.StartsWith(TEXT("Regatta")) || Name.StartsWith(TEXT("Drum_buoy")) || Name.StartsWith(TEXT("Fishing"))) C->SetCollisionObjectType(ECC_WorldDynamic); // the sea would paint a white plate around every rock
		C->SetCanEverAffectNavigation(false);
		C->SetGenerateOverlapEvents(false);
		C->SetCastShadow(!bCover);
		C->RegisterComponent();
		C->AddInstances(Kind.Value, false, true);
		Things.Add(C);
		if (bLow) for (int32 i = 0; i < Kind.Value.Num(); ++i) Lows.Add({ C, i, Kind.Value[i] });
	}
	Waiting.Reset();
}

void ATideLand::MakeRoom(FVector2D Board, float Radius, bool bRoom)
{
	const FVector2D P = ToWorld(Board);
	if (bRoom) Rooms.Add(Board, Radius); else Rooms.Remove(Board);
	if (TObjectPtr<UStaticMeshComponent> Old; Stones.RemoveAndCopyValue(Board, Old) && Old) Old->DestroyComponent();
	if (bRoom && Hilly())
	{
		const float Top = Stand(Board); float Low = Top;
		for (int32 I = 0; I < 12; ++I) Low = FMath::Min(Low, Height(Board + FVector2D(36, 0).GetRotated(I * 30.f)));
		if (Top - Low > 70.f)
		{
			UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
			C->SetupAttachment(RootComponent);
			C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder")));
			if (const UStaticMesh* Rock = Cast<UStaticMesh>(Asset(TEXT("Map/Tuff_00")))) C->SetMaterial(0, Rock->GetMaterial(0));
			C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			C->SetRelativeTransform(FTransform(FQuat::Identity, FVector(P, (Top + Low - 60.f) * .5f), FVector(8.6f, 8.6f, (Top - Low + 60.f) * .01f)));
			C->RegisterComponent();
			Stones.Add(Board, C);
		}
	}
	for (const FLow& L : Lows)
	{
		if (FVector2D::DistSquared(FVector2D(L.At.GetLocation()), P) > FMath::Square(Radius) || !L.In.IsValid()) continue;
		FTransform T = L.At; if (bRoom) T.SetScale3D(FVector(.001f));
		L.In->UpdateInstanceTransform(L.Index, T, true, true, true);
	}
}

/** The sea feels the ground once when it starts, so every island gets a new one. */
void ATideLand::Fill()
{
	UWorld* World = GetWorld();
	for (TActorIterator<ASea> It(World); It; ++It) It->Destroy();
	const FTransform At(FVector(0, 0, Level));
	Sea = World->SpawnActorDeferred<ASea>(ASea::StaticClass(), At);
	Sea->Sheet->SetStaticMesh(Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Game/Art/Water/Sea.Sea")).TryLoad()));
	Sea->AreaMin = FVector(South, West, 0); Sea->AreaMax = FVector(North, East, 0);
	Sea->FinishSpawning(At);
	if (auto* Look_ = Cast<UMaterialParameterCollection>(FSoftObjectPath(TEXT("/Game/Art/Materials/MPC_Water.MPC_Water")).TryLoad()))
		if (UMaterialParameterCollectionInstance* Now = World->GetParameterCollectionInstance(Look_)) Now->SetScalarParameterValue("SeaLevel", Level);
}

/** Building takes about a second, so it waits until the slider rests. */
void ATideLand::Again()
{
	for (TObjectIterator<ATideLand> It; It; ++It)
	{
		ATideLand* L = *It; UWorld* World = L->GetWorld();
		if (!World || !World->IsGameWorld() || L->Map < 0) continue;
		World->GetTimerManager().SetTimer(L->Wait, FTimerDelegate::CreateWeakLambda(L, [L] { L->Show(L->Map); }), .4f, false);
	}
}

static FTunePageMaker TideLandPage(TEXT("Tower Defense: islands"), 74, [](FTunePage& P, UTunePanel&)
{
	P.Group = ETuneGroup::Rounds;
	P.Number(TEXT("Plants on the island"), TEXT("%"), "TidePlants", 10, 0, 200, 0, [] { return ATideLand::Plants * 100.; }, [](double V) { const float New = float(V * .01); if (New != ATideLand::Plants) { ATideLand::Plants = New; ATideLand::Again(); } }).Starts(100);
	P.Number(TEXT("How high the hills are, on islands that have any"), TEXT("%"), "TideHills", 10, 0, 200, 0, [] { return ATideLand::Hills * 100.; }, [](double V) { const float New = float(V * .01); if (New != ATideLand::Hills) { ATideLand::Hills = New; ATideLand::Again(); } }).Starts(100);
	P.Number(TEXT("Things lying on the beach"), TEXT("%"), "TideFinds", 10, 0, 300, 0, [] { return ATideLand::Finds * 100.; }, [](double V) { const float New = float(V * .01); if (New != ATideLand::Finds) { ATideLand::Finds = New; ATideLand::Again(); } }).Starts(100);
	P.Number(TEXT("How fine the brush strokes on the ground are"), TEXT("%"), "TideStrokes", 10, 40, 300, 0, [] { return ATideLand::Strokes * 100.; }, [](double V) { const float New = float(V * .01); if (New != ATideLand::Strokes) { ATideLand::Strokes = New; ATideLand::Again(); } }).Starts(100);
});
