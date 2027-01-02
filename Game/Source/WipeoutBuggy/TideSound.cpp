// What Tower Defense sounds like.
#include "TideSound.h"
#include "TideBoard.h"
#include "TideLegends.h"
#include "TunePanel.h"

namespace TideSoundLocal
{
	/** One sound: its name in sounds.csv, how many versions there are and how loud it is here. */
	struct FLine
	{
		const TCHAR* Name = nullptr;
		int32 Versions = 1;
		float Volume = 0;
		FLine() = default;
		FLine(const TCHAR* InName, int32 InVersions, float InVolume) : Name(InName), Versions(InVersions), Volume(InVolume) { All().Add({ InName, InVersions }); }
		/** Every sound in this file, so that none is forgotten when the island opens. */
		struct FOne { const TCHAR* Name; int32 Versions; };
		static TArray<FOne>& All() { static TArray<FOne> Names; return Names; }
	};
	using namespace Tide;

	/** What TideIslandShow plays. It names events, and these are the sounds behind them, in as many versions as there are. */
	const FLine Shows[] = { { TEXT("tower_alarm"), 0, 1 }, { TEXT("bubble_blow"), 0, 1 }, { TEXT("van_horn"), 0, 1 }, { TEXT("pinball_bounce"), 0, 1 }, { TEXT("disco_end"), 0, 1 }, { TEXT("tornado_end"), 0, 1 }, { TEXT("tsunami_wave"), 0, 1 }, { TEXT("king_wave"), 0, 1 }, { TEXT("tire_tank"), 0, 1 }, { TEXT("tire_falls"), 0, 1 },
		{ TEXT("bumper_boing"), 0, 1 }, { TEXT("cannon_flood"), 0, 1 }, { TEXT("tornado_start"), 0, 1 }, { TEXT("kite_captain_switch"), 0, 1 }, { TEXT("swan_honk"), 0, 1 }, { TEXT("wheelie_down"), 0, 1 }, { TEXT("king_wave_break"), 0, 1 }, { TEXT("tsunami_ride"), 0, 1 }, { TEXT("whale_fall"), 0, 1 }, { TEXT("whale_flop"), 0, 1 },
		{ TEXT("ramp_ooh"), 0, 1 }, { TEXT("ramp_launch"), 0, 1 }, { TEXT("fan_gust"), 0, 1 }, { TEXT("disco_start"), 0, 1 }, { TEXT("speaker_beat"), 0, 1 }, { TEXT("gnorman_too_small"), 0, 1 },
		{ TEXT("tide_far"), 0, 1 }, { TEXT("tide_turn_go"), 0, 1 }, { TEXT("tide_turn_stop"), 0, 1 }, { TEXT("tide_tidy"), 0, 1 }, { TEXT("tide_plug"), 0, 1 }, { TEXT("tide_floe_crack"), 0, 1 }, { TEXT("tide_floe_off"), 0, 1 }, { TEXT("tide_half_price"), 0, 1 }, { TEXT("tide_fork"), 0, 1 } };

	// ---------------------------------------------------------------- underneath: shots and whoever falls

	/** One for each kind of tower. The shop windows of Max and Clamantha have nothing to hear, they only talk. */
	const FLine Shots[Kinds] = { { TEXT("cannon_shot"), 8, .3f }, { TEXT("freezer_breath"), 6, .3f }, { TEXT("fan_gust"), 6, .3f }, { TEXT("bolt_zap"), 8, .3f }, { TEXT("decoy_punch"), 5, .35f },
		{ TEXT("whirlpool_gulp"), 3, .35f }, { TEXT("ramp_kick"), 6, .35f }, { TEXT("lighthouse_burn"), 6, .3f }, { TEXT("lifeguard_whistle"), 6, .25f }, { TEXT("max_band"), 5, .22f }, { TEXT("ouch_step"), 8, .25f },
		{ TEXT("sublet_pinch"), 5, .4f }, { TEXT("topps_hits"), 7, .35f }, { TEXT("norbert_points"), 5, .35f }, { TEXT("clam_saves"), 5, .2f } };
	/** And where something bursts. */
	const FLine Blasts[Kinds] = { { TEXT("cannon_splash"), 8, .35f }, { TEXT("freezer_shatter"), 6, .35f }, { TEXT("fan_lift"), 4, .3f }, { TEXT("bolt_big"), 5, .35f }, { TEXT("decoy_tomato"), 7, .4f },
		{ TEXT("whirlpool_geyser"), 4, .35f }, { TEXT("ramp_fire_land"), 4, .25f }, { TEXT("lighthouse_burn"), 6, .35f }, { TEXT("lifeguard_ring_hit"), 6, .4f }, { TEXT("speaker_beat"), 8, .35f }, { TEXT("ouch_step"), 8, .35f },
		{ TEXT("crab_pinch"), 9, .5f }, { TEXT("topps_hits"), 7, .4f }, { TEXT("norbert_points"), 5, .35f }, { TEXT("clam_snaps"), 6, .35f } };
	/** What the drivers throw: Nana's handbag, coconuts, the gull, bubbles, claws, cold breath, a fright, and what floats. Kevin borrows. */
	const FLine Throws[Heroes] = { { TEXT("decoy_bag_punch"), 3, .25f }, { TEXT("ramp_coconut"), 6, .3f }, { TEXT("gull_dive"), 9, .3f }, { TEXT("bubble_blow"), 6, .3f }, { TEXT("crab_pinch"), 9, .4f }, { TEXT("frost_sneeze"), 7, .3f }, { TEXT("ghost_boo"), 7, .4f }, { TEXT("ufo_drop"), 6, .3f }, { TEXT("board_flick"), 4, .3f } };
	const FLine Bursts[Heroes] = { { TEXT("cannon_splash"), 8, .25f }, { TEXT("ramp_coconut"), 6, .35f }, { TEXT("gull_dive"), 9, .3f }, { TEXT("bubble_pop"), 7, .6f }, { TEXT("crab_pinch"), 9, .4f }, { TEXT("frost_break"), 5, .4f }, { TEXT("ghost_boo"), 7, .4f }, { TEXT("ufo_drop"), 6, .3f }, { TEXT("board_flick"), 4, .35f } };
	const FLine Pops[Riders] = { { TEXT("surfer_wipeout"), 10, .3f }, { TEXT("small_wipeout"), 7, .3f }, { TEXT("breaker_wipeout"), 5, .4f }, { TEXT("kite_fall"), 5, .35f }, { TEXT("rubber_pop"), 4, .4f }, { TEXT("leader_beaten"), 4, .4f }, { TEXT("worrier_down"), 2, .35f }, { TEXT("carrier_burst"), 4, .4f },
		{ TEXT("tough_off_small"), 4, .35f }, { TEXT("tough_off"), 4, .4f }, { TEXT("sneak_caught"), 4, .35f }, { TEXT("twins_one_down"), 3, .35f }, { TEXT("balloon_pops"), 8, .4f }, { TEXT("tire_falls"), 3, .4f }, { TEXT("lullaby_down"), 2, .45f }, { TEXT("builder_down"), 2, .35f }, { TEXT("melon_down"), 3, .4f },
		{ TEXT("comber_bursts"), 3, .4f }, { TEXT("chain_torn"), 5, .35f }, { TEXT("goose_wipeout"), 2, .5f }, { TEXT("hitch_off"), 5, .35f }, { TEXT("castle_lost"), 2, .3f }, { TEXT("egg_hatches"), 6, .3f },
		{ TEXT("van_breakdown"), 1, .8f }, { TEXT("kite_captain_beaten"), 1, .8f }, { TEXT("shark_rider_beaten"), 1, .8f }, { TEXT("tiny_wipeout"), 1, .8f }, { TEXT("thermidor_beaten"), 1, .8f }, { TEXT("brenda_beaten"), 1, .8f }, { TEXT("baggage_beaten"), 1, .8f }, { TEXT("klaus_beaten"), 1, .8f }, { TEXT("gouda_beaten"), 1, .8f }, { TEXT("king_wipeout"), 1, .8f } };
	const FLine Tricks[Tide::Merges] = { { TEXT("slushie_attack"), 2, .45f }, { TEXT("carwash_attack"), 2, .45f }, { TEXT("eel_spin"), 2, .45f }, { TEXT("dunk_attack"), 2, .45f }, { TEXT("globe_attack"), 2, .45f }, { TEXT("frankenfridge_attack"), 2, .45f }, { TEXT("samples_attack"), 2, .45f }, { TEXT("hairday_attack"), 2, .45f }, { TEXT("walter_slaps"), 3, .45f }, { TEXT("zapper_attack"), 2, .45f }, { TEXT("flume_ride"), 2, .45f }, { TEXT("speedtrap_attack"), 2, .45f }, { TEXT("flow_attack"), 2, .45f }, { TEXT("coach_attack"), 3, .45f } };

	// ---------------------------------------------------------------- who comes

	/** The first of a kind in every wave says who is there. Ordinary surfers only cheer. */
	const FLine Comes[Riders] = { { TEXT("surfer_voice_cheer"), 6, .5f }, { TEXT("small_voice_cheer"), 7, .5f }, { TEXT("breaker_growl"), 5, .5f }, { TEXT("kite_voice"), 5, .5f }, { TEXT("rubber_boing"), 9, .5f }, { TEXT("leader_command"), 5, .5f }, { TEXT("worrier_dresses"), 6, .45f }, { TEXT("carrier_attack"), 3, .4f },
		{ TEXT("surfer_voice_cheer"), 6, .5f }, { TEXT("tough_hit_pot"), 8, .5f }, {}, { TEXT("twins_attack"), 3, .45f }, { TEXT("builder_guest"), 5, .4f }, { TEXT("tire_falls"), 3, .3f }, { TEXT("lullaby_bonk"), 3, .4f }, { TEXT("builder_opens"), 2, .3f }, { TEXT("melon_throw"), 4, .5f },
		{ TEXT("comber_scoop"), 5, .5f }, { TEXT("chain_link"), 4, .5f }, { TEXT("goose_honk"), 7, .6f }, { TEXT("hitch_hey"), 5, .6f }, {}, {} };
	/** Every quarter of a boss's health, and when a rider has done what makes them special. */
	const FLine Horns[Riders] = { {}, {}, {}, {}, {}, {}, { TEXT("worrier_dresses"), 6, .3f }, {}, {}, {}, {}, { TEXT("twins_attack"), 3, .4f }, {}, {}, { TEXT("lullaby_song"), 3, .4f }, {}, {}, {}, {}, {}, {}, {}, {},
		{ TEXT("van_horn"), 3, .7f }, { TEXT("kite_captain_hurt"), 5, .9f }, { TEXT("shark_rider_hurt"), 5, .9f }, { TEXT("tiny_hurt"), 6, .9f }, { TEXT("thermidor_bell"), 3, .8f }, { TEXT("brenda_hurt"), 6, .9f }, { TEXT("baggage_hurt"), 5, .9f }, { TEXT("klaus_hurt"), 5, .9f }, { TEXT("gouda_hurt"), 5, .9f }, { TEXT("king_tantrum"), 2, .7f } };
	/** What a boss is about to do: the sound that warns in a round as well. */
	const FLine Warns[Moves] = { {}, { TEXT("van_doors_open"), 1, .9f }, { TEXT("van_ram"), 2, .8f }, { TEXT("kite_captain_switch"), 3, .9f }, { TEXT("shark_rider_dive"), 3, .9f }, { TEXT("tower_alarm"), 2, .7f }, { TEXT("thermidor_clack"), 4, 1 }, { TEXT("thermidor_pour"), 2, .9f }, { TEXT("brenda_crow"), 3, .9f },
		{ TEXT("baggage_lid"), 3, .9f }, { TEXT("klaus_door"), 2, .9f }, { TEXT("klaus_breath"), 1, .9f }, { TEXT("gouda_flat"), 2, .9f }, { TEXT("gouda_inhale"), 2, .9f }, { TEXT("king_plug"), 5, 1 } };
	/** And what it sounds like if nobody stopped it. */
	const FLine Lands[Moves] = { {}, { TEXT("van_drop"), 5, .9f }, { TEXT("van_ram_hit"), 2, .8f }, { TEXT("kite_crash"), 4, .5f }, { TEXT("shark_rider_rise"), 3, .7f }, { TEXT("tiny_smash"), 2, .65f }, { TEXT("thermidor_snip"), 3, .7f }, { TEXT("thermidor_butter"), 2, .7f }, { TEXT("brenda_flap"), 2, .7f },
		{ TEXT("baggage_pack"), 2, .7f }, { TEXT("klaus_cuckoo"), 3, .7f }, { TEXT("klaus_midnight"), 1, .65f }, { TEXT("gouda_land"), 2, .6f }, { TEXT("gouda_swallow"), 2, .7f }, { TEXT("king_wave"), 2, .65f } };
	/** Stopped in time: what it does to them. */
	const FLine Stopped[] = { { TEXT("van_hit_weak"), 5, .8f }, { TEXT("kite_captain_fall"), 2, .7f }, { TEXT("shark_rider_hurt"), 5, .9f }, { TEXT("tiny_hurt"), 6, .9f }, { TEXT("thermidor_tip"), 2, .6f }, { TEXT("brenda_stare"), 2, .7f }, { TEXT("baggage_up"), 2, .8f }, { TEXT("klaus_backfire"), 1, .7f }, { TEXT("gouda_hiccup"), 5, .9f }, { TEXT("king_burp"), 4, .8f } };
	const FLine Entrances[] = { { TEXT("van_entrance"), 1, .8f }, { TEXT("kite_captain_entrance"), 1, .8f }, { TEXT("shark_rider_entrance"), 1, .8f }, { TEXT("tiny_entrance"), 1, .8f }, { TEXT("thermidor_entrance"), 1, .8f }, { TEXT("brenda_entrance"), 1, .8f }, { TEXT("baggage_entrance"), 1, .8f }, { TEXT("klaus_entrance"), 1, .8f }, { TEXT("gouda_entrance"), 1, .8f }, { TEXT("king_entrance"), 1, .8f } };
	/** Heard for as long as they are on the island. */
	const FLine Rolls[] = { { TEXT("van_drive_loop"), 1, .5f }, { TEXT("kite_captain_fly_loop"), 1, .5f }, { TEXT("shark_rider_swim_loop"), 1, .5f }, {}, { TEXT("thermidor_roll_loop"), 1, .5f }, {}, {}, {}, { TEXT("gouda_feet_loop"), 1, .5f }, { TEXT("king_ride_loop"), 1, .5f } };

	// ---------------------------------------------------------------- towers and drivers

	/** What they say when they are built or chosen. The first four have no voice. */
	const FLine Voices[Kinds] = { {}, {}, { TEXT("fan_boost"), 3, .5f }, { TEXT("bolt_stun"), 4, .6f }, { TEXT("decoy_sweat"), 5, .8f }, { TEXT("whirlpool_laugh"), 4, .7f }, { TEXT("ramp_coach"), 7, .7f }, { TEXT("lighthouse_voice"), 5, .7f }, { TEXT("lifeguard_voice"), 5, .7f }, { TEXT("max_talks"), 8, .7f }, { TEXT("ouch_talks"), 8, .7f }, { TEXT("sublet_talks"), 8, .7f }, { TEXT("topps_talks"), 8, .7f }, { TEXT("norbert_talks"), 8, .7f }, { TEXT("clam_talks"), 8, .7f } };
	/** Left path, right path. Where there is nothing the tower has no button for it. */
	const FLine Powers[Kinds*2] = { { TEXT("cannon_flood"), 2, .8f }, {}, { TEXT("freezer_ice_age"), 1, .8f }, { TEXT("freezer_shatter"), 6, .9f }, { TEXT("fan_category6"), 1, .8f }, { TEXT("fan_circus_start"), 1, .8f }, { TEXT("bolt_big_bang"), 1, .8f }, { TEXT("bolt_battery_fire"), 1, .8f },
		{ TEXT("decoy_premiere"), 1, .8f }, { TEXT("decoy_rocket"), 1, .8f }, { TEXT("whirlpool_maelstrom"), 1, .8f }, { TEXT("whirlpool_royal"), 2, .8f }, { TEXT("ramp_perfect"), 1, .8f }, { TEXT("ramp_golden"), 2, .8f }, {}, { TEXT("lighthouse_horn"), 4, .8f }, { TEXT("lifeguard_hunk"), 1, .8f }, {},
		{ TEXT("max_keynote"), 1, .8f }, {}, { TEXT("ouch_school"), 1, .8f }, { TEXT("ouch_beanbag"), 2, .8f }, { TEXT("sublet_hotel"), 1, .8f }, {}, { TEXT("topps_home_game"), 1, .8f }, { TEXT("topps_signs"), 1, .8f }, { TEXT("norbert_junction"), 1, .8f }, { TEXT("norbert_rush_hour"), 1, .8f }, {}, { TEXT("clam_takeover"), 1, .8f } };
	/** Every legend has a sound that no other one has. */
	const FLine Legends[Kinds] = { { TEXT("cannon_flood"), 2, .55f }, { TEXT("freezer_ice_age"), 1, .55f }, { TEXT("fan_category6"), 1, .55f }, { TEXT("bolt_big_bang"), 1, .55f }, { TEXT("decoy_premiere"), 1, .55f }, { TEXT("whirlpool_maelstrom"), 1, .55f }, { TEXT("ramp_perfect"), 1, .55f }, { TEXT("lighthouse_noon"), 1, .55f },
		{ TEXT("lifeguard_hunk"), 1, .55f }, { TEXT("max_keynote"), 1, .55f }, { TEXT("ouch_school"), 1, .55f }, { TEXT("sublet_hotel"), 1, .55f }, { TEXT("topps_home_game"), 1, .55f }, { TEXT("norbert_rush_hour"), 1, .55f }, { TEXT("clam_dividend"), 1, .6f } };
	/** Under the driver's own line: what their first and second ability sounds like. */
	const FLine Shines[Heroes][2] = { { { TEXT("fan_launch"), 2, .5f }, { TEXT("decoy_bag_throw"), 3, .9f } }, { { TEXT("dance_drop"), 4, .7f }, { TEXT("disco_start"), 2, .9f } }, { { TEXT("bomber_snack"), 4, .8f }, { TEXT("gull_squabble"), 3, 1.2f } },
		{ { TEXT("bubble_blow"), 6, 1.1f }, { TEXT("tsunami_wave"), 8, .8f } }, { { TEXT("crab_king"), 3, .9f }, { TEXT("crab_out"), 4, 1.3f } }, { { TEXT("freezer_freeze"), 6, 1.1f }, { TEXT("freezer_snowball_throw"), 3, 1 } },
		{ { TEXT("ghost_start"), 4, 1.2f }, { TEXT("spare_boo"), 7, 1.1f } }, { { TEXT("ufo_fire"), 5, 1.2f }, { TEXT("ufo_drop"), 6, 1.1f } }, { { TEXT("board_flick"), 4, 1 }, { TEXT("ramp_ooh"), 3, .7f } } };

	/** The beach bag: picnic, drinks, the night bus, ice, sandbags and the full moon. */
	const FLine Helpers_[Helpers] = { { TEXT("snack_bite"), 5, 1 }, { TEXT("fan_launch"), 2, .6f }, { TEXT("norbert_bus"), 3, .8f }, { TEXT("freezer_ice_age"), 1, .7f }, { TEXT("bag_lands"), 3, 1 }, { TEXT("tsunami_cheer"), 3, .8f } };

	// ---------------------------------------------------------------- the rest, by what it says

	const FLine Leak(TEXT("tank_hit"), 6, .85f), Melonade(TEXT("melon_tank"), 5, .8f), Crack(TEXT("tank_crack"), 2, .7f), Alarm(TEXT("tank_alarm_loop"), 1, .8f);
	const FLine Flood(TEXT("tsunami_wave"), 8, .9f), FloodFull(TEXT("boost_full"), 3, 1.1f), Ready(TEXT("trick_ready"), 1, .8f);
	const FLine Drops(TEXT("loot_drop"), 3, .8f), Opens(TEXT("loot_open"), 2, .8f), Pays(TEXT("xp_large"), 3, .7f), Coin(TEXT("xp_small"), 5, .5f);
	const FLine CarHit(TEXT("car_hit"), 6, .55f), CarHitsBoss(TEXT("car_hit"), 6, .7f), Pin(TEXT("strike_pin"), 8, .45f), Bonk(TEXT("surfer_bonk"), 10, .5f);
	const FLine Sleeps(TEXT("lullaby_sleeps"), 3, .5f), Shaken(TEXT("tower_hit"), 6, .6f), Out(TEXT("tower_knocked"), 4, .45f), Awake(TEXT("tide_wakes"), 6, .4f), Free(TEXT("baggage_unpack"), 2, .8f);
	const FLine Rescue(TEXT("lifeguard_rescue"), 1, .5f), Bites(TEXT("goose_bite"), 4, .8f), GetsOn(TEXT("hitch_on"), 4, .6f), GetsOff(TEXT("hitch_thanks"), 3, .6f), FliesOff(TEXT("hitch_off"), 5, .8f);
	const FLine Spray(TEXT("cannon_splash"), 8, .35f), BellyFlop(TEXT("whale_flop"), 3, .9f);
	const FLine Build(TEXT("tower_build"), 3, .7f), Step(TEXT("tower_upgrade"), 3, .6f), StepThree(TEXT("tower_transform_3"), 1, .7f), StepSix(TEXT("tower_transform_6"), 1, .8f), Fuses(TEXT("towers_merge"), 1, .9f), Pair(TEXT("tide_pair"), 4, 1), Clap(TEXT("loot_epic"), 1, .8f);
	const FLine LevelUp(TEXT("tide_level"), 5, .9f), Newcomer(TEXT("tide_level"), 5, .8f), Card(TEXT("max_flips"), 4, .9f);
	const FLine Pause(TEXT("ui_pause"), 1, .7f), Resume(TEXT("ui_resume"), 1, .7f), Click(TEXT("ui_click"), 3, .8f), Back(TEXT("ui_back"), 2, .8f), No(TEXT("ui_denied"), 2, .8f);
	const FLine Crowd(TEXT("crowd_far"), 1, 2.2f), Masses(TEXT("crowd_big"), 1, 1.6f), Broken(TEXT("tower_down_loop"), 1, .5f), Snores(TEXT("lullaby_snore_loop"), 1, .4f), Rides(TEXT("hitch_ride_loop"), 1, .6f);
	const FLine Caught(TEXT("bag_lands"), 3, .9f);
	const FLine Strikes(TEXT("tire_rammed"), 5, .6f), Cheers(TEXT("surfer_voice_cheer"), 6, .8f);
	/** A driver's talent at work and the steps of a journey, in the order of FTideSound::EWork and EStep. */
	const FLine Work[] = { { TEXT("tide_talent_throw"), 6, .5f }, { TEXT("tide_talent_slam"), 6, .55f }, { TEXT("tide_talent_crate"), 4, .6f }, { TEXT("tide_talent_grow"), 4, .7f }, { TEXT("tide_talent_help"), 4, .5f }, { TEXT("tide_talent_pays"), 5, .55f } };
	const FLine Steps_[] = { { TEXT("tide_journey_go"), 3, .9f }, { TEXT("tide_ashore"), 4, .8f }, { TEXT("tide_shop"), 3, .8f }, { TEXT("tide_garage"), 3, .8f }, { TEXT("tide_event"), 4, .8f }, { TEXT("tide_luck"), 4, .9f }, { TEXT("tide_mishap"), 4, .9f }, { TEXT("tide_buys"), 4, .8f }, { TEXT("tide_journey_won"), 1, 1 } };
	/** In the garage, where the board picks the version: the tank, or the driver. */
	const FLine Mends(TEXT("tide_mends"), 2, .8f);
	/** Played by the board itself: the beginning and the end of a wave and of the game. */
	const FLine Board[] = { { TEXT("tide_wave_go"), 7, 1 }, { TEXT("tide_wave_done"), 7, 1 }, { TEXT("tide_bargain"), 4, 1 }, { TEXT("tide_curse"), 15, 1 }, { TEXT("tide_ring_bursts"), 6, 1 }, { TEXT("tide_giant_drinks"), 4, 1 }, { TEXT("tide_tier"), 5, 1 }, { TEXT("tide_medal"), 3, 1 }, { TEXT("tank_burst"), 1, 1 }, { TEXT("music_tide_win"), 1, 1 }, { TEXT("music_tide_lose"), 1, 1 }, { TEXT("decoy_fireworks"), 4, 1 }, { TEXT("race_crowd_cheer"), 3, 1 }, { TEXT("loot_choose"), 3, 1 }, { TEXT("strike_sign"), 4, 1 }, { TEXT("unlock_new"), 1, 1 } };

	/** The drivers' voices, and how many times each line was spoken. */
	const TCHAR* const People[Heroes] = { TEXT("nana_nitro"), TEXT("dj_coconut"), TEXT("captain_crumbs"), TEXT("professor_puddle"), TEXT("pinchy"), TEXT("brrnard"), TEXT("scaredy_crow"), TEXT("auntie_gravity"), TEXT("kevin") };
	struct FSpoken { const TCHAR* What; int32 Takes; };
	const FSpoken Spoken[] = { { TEXT("start"), 2 }, { TEXT("boost"), 4 }, { TEXT("jump"), 3 }, { TEXT("ouch"), 4 }, { TEXT("win"), 2 }, { TEXT("lose"), 2 } };
	/** Names for the F1 menu that are put together here, for as long as the game runs. */
	const TCHAR* Kept(FString Words) { static TArray<TUniquePtr<FString>> All; All.Add(MakeUnique<FString>(MoveTemp(Words))); return **All.Last(); }

	// ---------------------------------------------------------------- how loud

	struct FTower { float Asleep = 0, Ready = 0, Again = 0; int Level = 0; bool bPacked = false; };
	/** What was there in the last picture, and how much has been heard lately. */
	struct FEar
	{
		uint32 Game = ~0u;
		/** How many quiet sounds began in about the last second, and how long something important goes on. */
		float Busy = 0, Hush = 0, Quiet = 1;
		double Now = 0, Worked = -100, Talked = -100, Crowned = -100, Woke = -100, Came = -100, Told = -100;
		int Plans[Riders] = {};
		TMap<unsigned, FTower> Towers;
		struct FLater { const FLine* Line; float In; };
		TArray<FLater> Later;
		/** How often each sound was heard lately. Half of it is forgotten after half a minute. */
		struct FHeard { double At = 0; float Often = 0; };
		TMap<FName, FHeard> Heard;
		bool bPaused = false, bAuto = false, bMerge = false, bBag = false, bFull = false, bLow = false;
		int Speed = 1, Tool = -1, Selected = -1, Fresh = -1, Card = -1, Wave = -1, Bags = 0;
		float Life = 1, Alarm = 0;
		uint32 Seen = 0;
	};
	FEar Ear;

	void Play(SMenuScreens& M, const FLine& L, float Volume) { if (L.Name && L.Volume * Volume > .001f) FTideBoard::Play(M, L.Name, L.Versions, L.Volume * Volume); }
	/** What one has heard again and again steps back, and is as loud as ever after a while without it. Often is how many times are fine. */
	float Worn(const FLine& L, float Often)
	{
		FEar::FHeard& H = Ear.Heard.FindOrAdd(FName(L.Name));
		H.Often = H.Often * FMath::Exp(FMath::Min(float(H.At - Ear.Now), 0.f) / 43) + 1; H.At = Ear.Now;
		return 1 - FTideSound::Tired * (H.Often - 1) / (H.Often - 1 + Often);
	}
	// Measured with harness/sound_mix.py on games that a bot plays: one shot lies about ten decibels under everything else, an alert a few above it.
	constexpr float Under = 2.1f, Middle = 1.4f, Above = 1.35f;
	/** One of many. Twenty towers together are about as loud as eight. */
	void Low(SMenuScreens& M, const FLine& L, float Much = 1)
	{
		if (!L.Name) return;
		if (Ear.Busy > 16 && FMath::FRand() < .5f) return;
		Ear.Busy += 1;
		Play(M, L, Much * Under * FTideBoard::Loud * FTideSound::Below * FTideSound::Quiet() * Worn(L, 25) / FMath::Sqrt(1 + FMath::Max(0.f, Ear.Busy - 6) * .1f));
	}
	void Usual(SMenuScreens& M, const FLine& L, float Much = 1) { if (L.Name) Play(M, L, Much * Middle * FTideBoard::Loud * Worn(L, 8)); }
	/** The player has to hear it. Everything else steps back for that long. */
	void Loudly(SMenuScreens& M, const FLine& L, float For, float Much = 1) { if (!L.Name) return; Ear.Hush = FMath::Max(Ear.Hush, For); Play(M, L, Much * Above * FTideSound::Alerts); }
	void Talks(SMenuScreens& M, int Type)
	{
		if (Type < 0 || Type >= Kinds || !Voices[Type].Name || Ear.Now - Ear.Talked < 5) return;
		Ear.Talked = Ear.Now; Play(M, Voices[Type], FTideSound::Voices);
	}
	/** Which of the drivers' tricks are used right now. */
	int Role(const Match& G) { const int H = G.Hired(); return H >= 0 ? FMath::Clamp(G.Towers[H].Role >= 0 ? G.Towers[H].Role : G.Towers[H].Star, 0, Heroes - 1) : 0; }
	bool IsBoss(int Type) { return Type >= Van && Type < Riders; }
}

const TSet<FName>& FTideSound::Used()
{
	static TSet<FName> All;
	if (All.IsEmpty()) Each([](const FString& Name, int32) { All.Add(*Name); });
	return All;
}

void FTideSound::Each(TFunctionRef<void(const FString&, int32)> Do)
{
	using namespace TideSoundLocal;
	for (const FLine::FOne& One : FLine::All()) Do(One.Name, One.Versions);
	for (const TCHAR* Who : People) for (const FSpoken& One : Spoken) Do(FString::Printf(TEXT("%s_%s"), Who, One.What), One.Takes);
}

float FTideSound::Quiet() { return TideSoundLocal::Ear.Quiet; }
float FTideSound::Song() { return 1.25f * Quiet(); }

void FTideSound::Say(SMenuScreens& M, int Hero, const TCHAR* What)
{
	if (Hero < 0 || Hero >= Tide::Heroes) return;
	for (const TideSoundLocal::FSpoken& One : TideSoundLocal::Spoken) if (!FCString::Strcmp(One.What, What))
		if (const float Volume = .9f * Voices * Talk(); Volume > 0) FTideBoard::Play(M, *FString::Printf(TEXT("%s_%s"), TideSoundLocal::People[Hero], What), One.Takes, Volume);
}

void FTideSound::Works(EWork Kind)
{
	using namespace TideSoundLocal;
	if (!FTideBoard::Live || !Menu || Talents <= 0) return;
	// A trick is used once in a while and always heard. Of the others one at a time.
	if (Kind != EWork::Grow) { if (Ear.Now - Ear.Worked < .35) return; Ear.Worked = Ear.Now; }
	const FLine& L = Work[int(Kind)];
	Play(*Menu, L, Talents * FTideBoard::Loud * Quiet() * Worn(L, 12));
}

void FTideSound::Travels(SMenuScreens& M, EStep Step)
{
	using namespace TideSoundLocal;
	Play(M, Steps_[int(Step)], Alerts);
}

void FTideSound::Built(SMenuScreens& M, int Type)
{
	using namespace TideSoundLocal;
	Usual(M, Build);
	if (Type >= 0 && Type < Tide::Kinds && TideSoundLocal::Voices[Type].Name && Ear.Now - Ear.Talked > 5) { Ear.Talked = Ear.Now; Ear.Later.Add({ &TideSoundLocal::Voices[Type], .5f }); }
}

void FTideSound::Better(SMenuScreens& M, const Tide::Structure& Was, const Tide::Structure& Now)
{
	using namespace TideSoundLocal;
	const int New = Now.A > Was.A ? Now.A : Now.B;
	if (New >= Tide::Steps) Loudly(M, StepSix, 2.5f);
	else if (New == 3) Usual(M, StepThree);
	else Usual(M, Step);
}

void FTideSound::Crowned(SMenuScreens& M, int Type)
{
	using namespace TideSoundLocal;
	Loudly(M, StepSix, 4, 1.1f);
	Ear.Later.Add({ &Clap, 1.3f });
	Ear.Crowned = Ear.Now + 2; // the first trick comes soon, and this is louder
}

void FTideSound::Ability(SMenuScreens& M, int Which)
{
	using namespace TideSoundLocal;
	if (Which >= 0 && Which < Tide::Kinds*2) Loudly(M, Powers[Which], 1.6f);
}

void FTideSound::HeroAbility(SMenuScreens& M, const Tide::Structure& Hero, int Slot)
{
	using namespace TideSoundLocal;
	Say(M, Hero.Star, TEXT("boost"));
	Loudly(M, Shines[FMath::Clamp(Hero.Role >= 0 ? Hero.Role : Hero.Star, 0, Tide::Heroes - 1)][Slot ? 1 : 0], 1.2f);
}

void FTideSound::Helps(SMenuScreens& M, int Which)
{
	using namespace TideSoundLocal;
	Usual(M, Opens, .6f);
	if (Which >= 0 && Which < Tide::Helpers) Ear.Later.Add({ &Helpers_[Which], .45f });
}

void FTideSound::Enters(SMenuScreens& M, int Boss) { TideSoundLocal::Loudly(M, TideSoundLocal::Entrances[Boss], 3); }

bool FTideSound::Legend(SMenuScreens& M, int Type)
{
	using namespace TideSoundLocal;
	if (Ear.Now - Ear.Crowned < 3) return false;
	Ear.Crowned = Ear.Now;
	Loudly(M, Legends[Type], 1.5f);
	return true;
}

void FTideSound::Hear(FTideBoard& B, SMenuScreens& M, const Tide::Effect& E)
{
	using namespace TideSoundLocal;
	using Tide::Cue;
	const bool bRider = E.Type >= 0 && E.Type < Tide::Riders;
	switch (E.What)
	{
	case Cue::Shot: if (E.Type == Tide::Kinds) Low(M, Throws[Role(B.Game)]); else if (E.Type >= 0 && E.Type < Tide::Kinds) Low(M, Shots[E.Type]); break;
	case Cue::Blast: if (E.Type == Tide::Kinds) Low(M, Bursts[Role(B.Game)]); else if (E.Type >= 0 && E.Type < Tide::Kinds) Low(M, Blasts[E.Type], E.Total > .55f ? 1.3f : 1.f); break;
	case Cue::Pop: if (bRider) { if (IsBoss(E.Type)) Loudly(M, Pops[E.Type], 3.5f); else Low(M, Pops[E.Type]); } break;
	// A merged tower's own trick is short. The long ones are two towers that become one, and the two that go for a legend.
	case Cue::Merge: if (E.Total < .6f) { if (E.Type >= 0 && E.Type < Tide::Merges) Usual(M, Tricks[E.Type]); } else if (E.Total < .65f) Loudly(M, Fuses, 1.6f); break;
	case Cue::Ram:
		if (!bRider) { Usual(M, CarHit); if (E.Size > .6f) if (const int H = B.Game.Hired(); H >= 0 && Ear.Now - Ear.Told > 6) { Ear.Told = Ear.Now; Say(M, B.Game.Towers[H].Star, TEXT("ouch")); } }
		else if (IsBoss(E.Type)) Usual(M, CarHitsBoss);
		else if (E.Type == Tide::Roller) Usual(M, Strikes);
		else Usual(M, B.Bowled % 3 == 0 ? Pin : Bonk);
		break;
	case Cue::Cheered: break; // the board plays this one, with its words
	case Cue::Parcel: Loudly(M, Drops, .8f); break;
	case Cue::Opened: Loudly(M, Opens, 1); Usual(M, Pays); break;
	case Cue::Doze: Usual(M, E.Type == Tide::Lullaby ? Sleeps : E.Type == Tide::Heavy ? Shaken : Out); break;
	case Cue::Save: Usual(M, Rescue); break;
	case Cue::Pay: Low(M, Coin); break;
	case Cue::Leak: if (B.Game.Bags < Ear.Bags) Loudly(M, Caught, .5f); else Loudly(M, E.Type == Tide::Melon ? Melonade : Leak, .7f, E.Size >= 5 ? 1.2f : 1.f); break;
	case Cue::Horn:
		// The same signal for very different things. The Backwash and the riders have no size, and a tower's or legend's ability is heard elsewhere.
		if (E.Size > 0) break;
		if (E.Type == 0 && E.Total == .7f) Loudly(M, Flood, 1.5f);
		else if (bRider && E.Type > Tide::Surfer && E.Total != .38f && E.Total != .45f) { if (IsBoss(E.Type)) Loudly(M, Horns[E.Type], .8f); else Low(M, Horns[E.Type]); }
		break;
	case Cue::Warn:
		if (bRider)
		{
			int& Plan = Ear.Plans[E.Type];
			for (const auto& U : B.Game.Pack) if (U.Type == E.Type && U.Plan > 0) Plan = U.Plan;
			Loudly(M, Warns[Plan], FMath::Min(E.Total, 1.5f));
			// The claw clacks twice, and the king plunges three times.
			if (Plan == Tide::Snip || Plan == Tide::Plunge) Ear.Later.Add({ &Warns[Plan], Plan == Tide::Snip ? .45f : .8f });
			if (Plan == Tide::Plunge) Ear.Later.Add({ &Warns[Plan], 1.6f });
		}
		break;
	case Cue::Land: if (bRider) Loudly(M, Lands[Ear.Plans[E.Type]], 1); break;
	case Cue::Broke: if (IsBoss(E.Type)) { Loudly(M, Stopped[E.Type - Tide::Van], 1); Ear.Later.Add({ &Cheers, .25f }); } break;
	case Cue::Freed: Usual(M, Free); break;
	case Cue::Board:
		if (E.Type == Tide::Hunter) { Loudly(M, Bites, .5f); if (const int H = B.Game.Hired(); H >= 0) Say(M, B.Game.Towers[H].Star, TEXT("ouch")); }
		else Usual(M, E.Size > 1.5f ? FliesOff : E.Size > .5f ? GetsOff : GetsOn);
		break;
	case Cue::Splash: if (E.Total > 1) Loudly(M, BellyFlop, 1); else Low(M, Spray); break; // whoever Gnorman throws back, or a driver's talent
	case Cue::Build: case Cue::Hook: break; // the button that did it, and Gnorman in TideCrew.cpp
	}
}

void FTideSound::Follow(FTideBoard& B, SMenuScreens& M, float Dt)
{
	using namespace TideSoundLocal;
	FEar& F = Ear;
	Menu = &M;
	F.Now += Dt; F.Hush -= Dt; F.Busy *= FMath::Exp(-Dt);
	F.Quiet = FMath::FInterpConstantTo(F.Quiet, F.Hush > 0 ? 1 - Ducks : 1.f, Dt, F.Hush > 0 ? 6.f : 1.2f);
	const Tide::Match& G = B.Game;
	const bool bHere = !B.bSetup, bRuns = bHere && !B.bPaused && G.State == Tide::Phase::Running;

	// ---- what goes on for longer
	int Bosses = 0, Asleep = 0, Snoring = 0, Riding = 0;
	float Roll[UE_ARRAY_COUNT(Rolls)] = {};
	if (bHere)
	{
		for (const auto& U : G.Pack) if (U.Boss() && U.Ashore && U.Health > 0 && U.Under <= 0 && Bosses++ < 2) Roll[U.Type - Tide::Van] = 1;
		for (const auto& T : G.Towers) { if (T.Asleep > 0) ++Asleep; Riding += T.Riding; }
	}
	const float Goes = bRuns && !G.Choosing() ? 1.f : 0.f;
	const auto Keep = [Dt](const FLine& L, float Want) { if (L.Name) Hum(L.Name, Want * L.Volume * Loops, Dt); };
	for (int I = 0; I < int(UE_ARRAY_COUNT(Rolls)); ++I) Keep(Rolls[I], Goes * Roll[I] * Quiet());
	const float Many = Goes * float(G.Pack.size());
	Keep(Crowd, FMath::Min(Many / 15, 1.f)); Keep(Masses, FMath::Clamp((Many - 15) / 35, 0.f, 1.f) * Quiet());
	Keep(Broken, Goes * FMath::Min(Asleep, 1)); Keep(Rides, Goes * FMath::Min(Riding, 1));
	const float Life = bHere ? float(G.Life) / FMath::Max(G.Full, 1) : 1.f;
	// Loud for the first three seconds, then it only reminds.
	const bool bBad = bRuns && Life <= Gone && Life > 0;
	F.Alarm = bBad ? F.Alarm + Dt : 0;
	Hum(Alarm.Name, bBad ? Alarm.Volume * Alerts * (F.Alarm < 3 ? 1.f : .55f) : 0, Dt);

	// ---- a new game, another page: look, but say nothing
	const bool bNew = F.Game != FTideBoard::Games || !bHere;
	if (bNew) { F.Game = FTideBoard::Games; F.Towers.Reset(); F.Later.Reset(); F.Seen = 0; F.Wave = -1; F.Hush = 0; Did = EDid::Nothing; FMemory::Memzero(F.Plans); }
	for (int I = F.Later.Num() - 1; I >= 0; --I) if ((F.Later[I].In -= Dt) <= 0) { const FLine* L = F.Later[I].Line; F.Later.RemoveAt(I); Usual(M, *L); }

	// ---- the buttons, whichever way they were pressed
	if (!bNew)
	{
		if (Did == EDid::Refused) Play(M, No, 1);
		else if (Did == EDid::Sold) { Usual(M, Pays); Play(M, Back, 1); }
		else if (B.Tool != F.Tool && B.Tool >= 0) Play(M, Click, 1);
		else if (B.bMerge && !F.bMerge) Play(M, Pair, .8f);
		else if (B.bBag != F.bBag) Play(M, B.bBag ? Click : Back, 1);
		else if (B.Speed != F.Speed || B.bAuto != F.bAuto) Play(M, Click, 1);
		else if (G.Towers.size() == size_t(F.Towers.Num()) && ((F.Tool >= 0 && B.Tool < 0) || (F.bMerge && !B.bMerge))) Play(M, Back, 1); // put away again
		if (B.bPaused != F.bPaused && !G.Finished()) Play(M, B.bPaused ? Pause : Resume, 1);
		if (B.Selected != F.Selected && G.Valid(B.Selected) && G.Towers.size() == size_t(F.Towers.Num())) if (const auto& T = G.Towers[B.Selected]; T.Star < 0 && T.Merge < 0) Talks(M, T.Type);
		if (B.Fresh >= 0 && B.Fresh != F.Fresh) { F.Later.Add({ &Newcomer, 2.2f }); }
		if (B.Card >= 0 && B.Card != F.Card) Play(M, Card, 1);
	}
	Did = EDid::Nothing;
	F.Tool = B.Tool; F.bMerge = B.bMerge; F.Speed = B.Speed; F.bAuto = B.bAuto; F.bPaused = B.bPaused; F.Selected = B.Selected; F.Fresh = B.Fresh; F.Card = B.Card; F.bBag = B.bBag; F.Bags = G.Bags;

	// ---- what is ready, who wakes up, who got better
	TMap<unsigned, FTower> Now;
	bool bReady = false;
	for (int I = 0; I < int(G.Towers.size()) && bHere; ++I)
	{
		const auto& T = G.Towers[I];
		FTower& New = Now.Add(T.Id);
		New = { T.Asleep, T.Ready, T.Again, T.Level, T.bPacked };
		const FTower* Was = F.Towers.Find(T.Id);
		if (!Was) continue;
		if (Was->Asleep > 0 && T.Asleep <= 0 && !Was->bPacked && F.Now - F.Woke > .8 && bRuns) { F.Woke = F.Now; Usual(M, Awake); }
		if (Was->Ready > 0 && T.Ready <= 0) bReady |= G.Ability(I) != nullptr;
		if (Was->Again > 0 && T.Again <= 0) bReady |= G.Ability(I, 1) != nullptr;
		if (T.Star >= 0 && T.Level > Was->Level) Usual(M, LevelUp);
	}
	F.Towers = MoveTemp(Now);
	if (bReady && bRuns && F.Now - F.Told > 1.5) { F.Told = F.Now; Play(M, Ready, Alerts); }
	const bool bFull = bHere && !G.Rule().Pure && G.Charge >= G.SeaAt();
	if (bFull && !F.bFull && !bNew) Loudly(M, FloodFull, .5f);
	F.bFull = bFull;
	// It cracks twice, as in a round.
	if (!bNew && Life < F.Life && Life > 0) { if (F.Life > Gone && Life <= Gone) Loudly(M, Crack, 1.2f, 1.3f); else if (F.Life > .7f && Life <= .7f) Loudly(M, Crack, .8f); }
	F.Life = Life;

	// ---- the first of every kind in a wave
	if (G.Wave != F.Wave) { F.Wave = G.Wave; F.Seen = 0; }
	if (bRuns && F.Now - F.Came > .7)
		for (const auto& U : G.Pack) if (U.Ashore && U.Health > 0 && U.Type < Tide::Van && !(F.Seen >> U.Type & 1))
		{
			F.Seen |= 1u << U.Type;
			if (!Comes[U.Type].Name) continue;
			F.Came = F.Now;
			if (U.Type == Tide::Hunter) Loudly(M, Comes[U.Type], .6f); else Usual(M, Comes[U.Type]);
			break;
		}
}

const TArray<FTideSound::FMoment>& FTideSound::Moments()
{
	using namespace TideSoundLocal;
	static TArray<FMoment> All;
	if (!All.IsEmpty()) return All;
	const auto Put = [](const TCHAR* Label, const FLine& L) { if (L.Name) All.Add({ Label, L.Name, L.Versions, L.Volume }); };
	Put(TEXT("Somebody gets to the tank"), Leak); Put(TEXT("A melon hits the tank"), Melonade); Put(TEXT("The tank cracks"), Crack);
	Put(TEXT("The Backwash is full"), FloodFull); Put(TEXT("Backwash!"), Flood); Put(TEXT("An ability is ready"), Ready);
	Put(TEXT("A crate falls"), Drops); Put(TEXT("The crate opens"), Opens);
	Put(TEXT("A wave is over"), { TEXT("tide_wave_done"), 7, .9f });
	Put(TEXT("A wave starts"), { TEXT("tide_wave_go"), 7, .7f }); Put(TEXT("Endless: a bargain"), { TEXT("tide_bargain"), 4, .9f }); Put(TEXT("Endless: a curse, any of the fifteen"), { TEXT("tide_curse"), 15, 1 });
	Put(TEXT("Giant: a ring bursts"), { TEXT("tide_ring_bursts"), 6, .9f }); Put(TEXT("Giant: he drinks at the tank"), { TEXT("tide_giant_drinks"), 4, .9f }); Put(TEXT("Giant: a tier is done, any of the five"), { TEXT("tide_tier"), 5, 1 }); Put(TEXT("Time trial: a medal, any of the three"), { TEXT("tide_medal"), 3, 1 });
	Put(TEXT("Newer islands: something happens, any of the eleven"), { TEXT("tide_far"), 11, .9f }); Put(TEXT("Twin Tanks: the other tank is the fuller one"), { TEXT("tide_fork"), 4, .7f }); Put(TEXT("Carousel: it turns"), { TEXT("tide_turn_go"), 3, .7f }); Put(TEXT("Carousel: it stops"), { TEXT("tide_turn_stop"), 3, .7f }); Put(TEXT("Lost property: all clear"), { TEXT("tide_tidy"), 4, .9f }); Put(TEXT("Extension Cord: a tower gets its cable"), { TEXT("tide_plug"), 4, .8f });
	Put(TEXT("Ice: a floe cracks"), { TEXT("tide_floe_crack"), 3, .9f }); Put(TEXT("Ice: a floe sails away"), { TEXT("tide_floe_off"), 3, 1 }); Put(TEXT("Market: half price"), { TEXT("tide_half_price"), 5, .7f }); Put(TEXT("The merge page opens"), Pair);
	Put(TEXT("A tower gets to step 3"), StepThree); Put(TEXT("A tower gets to step 6"), StepSix); Put(TEXT("Two towers become one"), Fuses);
	static const TCHAR* const Worked[] = { TEXT("flies at a surfer"), TEXT("slams down at a ram"), TEXT("jumps out of a crate"), TEXT("grows huge with a trick"), TEXT("helps a tower"), TEXT("pays extra") };
	for (int I = 0; I < int(UE_ARRAY_COUNT(Work)); ++I) Put(Kept(FString::Printf(TEXT("Driver's talent: it %s"), Worked[I])), Work[I]);
	static const TCHAR* const Way[] = { TEXT("it begins"), TEXT("ashore"), TEXT("the shop"), TEXT("the garage"), TEXT("something happens"), TEXT("that went well"), TEXT("oh dear"), TEXT("something is bought"), TEXT("all of it is won") };
	for (int I = 0; I < int(UE_ARRAY_COUNT(Steps_)); ++I) Put(Kept(FString::Printf(TEXT("Journey: %s"), Way[I])), Steps_[I]);
	Put(TEXT("Journey: mended or trained"), Mends);
	Put(TEXT("The driver gets a level"), LevelUp); Put(TEXT("A tower wakes up"), Awake);
	for (int I = 1; I < Tide::Moves; ++I) Put(Kept(FString::Printf(TEXT("Boss warns: %s"), UTF8_TO_TCHAR(Tide::Stunts[I].Name))), Warns[I]);
	for (int I = 1; I < Tide::Moves; ++I) Put(Kept(FString::Printf(TEXT("Boss does it: %s"), UTF8_TO_TCHAR(Tide::Stunts[I].Name))), Lands[I]);
	for (int I = Tide::Van; I < Tide::Riders; ++I) Put(Kept(FString::Printf(TEXT("Stopped in time: %s"), UTF8_TO_TCHAR(Tide::Visitors[I].Name))), Stopped[I - Tide::Van]);
	for (int I = 0; I < Tide::Kinds; ++I) Put(Kept(FString::Printf(TEXT("Legend: %s"), UTF8_TO_TCHAR(Tide::LegendTable[I].Name))), Legends[I]);
	return All;
}

static FTunePageMaker TideSoundPage(TEXT("Tower Defense: sound"), 74, [](FTunePage& P, UTunePanel& Panel)
{
	P.Group = ETuneGroup::Modes;
	const auto Percent = [&P](const TCHAR* Title, FName Id, float& Number, int Usual = 100, int Most = 300)
	{
		P.Number(Title, TEXT("%"), Id, 5, 0, Most, 0, [&Number] { return Number * 100.; }, [&Number](double V) { Number = float(V * .01); }).Starts(Usual);
	};
	Percent(TEXT("Loudness of what you have to hear: leaks, bosses about to act, crates, legends"), "TideAlerts", FTideSound::Alerts);
	Percent(TEXT("Loudness of shots and of surfers who fall"), "TideBelow", FTideSound::Below);
	Percent(TEXT("How far shots and music step back for it"), "TideDucks", FTideSound::Ducks, 30, 100);
	Percent(TEXT("Loudness of what towers and drivers say"), "TideVoices", FTideSound::Voices);
	Percent(TEXT("Loudness of the drivers' talents at work"), "TideTalentsLoud", FTideSound::Talents);
	Percent(TEXT("Loudness of the crowd, of bosses on their way and of broken towers"), "TideLoops", FTideSound::Loops);
	Percent(TEXT("Loudness of what the islands do: sirens, big waves, the plane"), "TideIslandsLoud", FTideSound::Islands);
	P.Number(TEXT("What was heard again and again gets quieter by"), TEXT("%"), "TideTired", 5, 0, 90, 0, [] { return FTideSound::Tired * 100.; }, [](double V) { FTideSound::Tired = float(V * .01); }).Starts(50);
	P.Number(TEXT("A legend's trick is heard again after"), TEXT("s"), "TideLegendAgain", 1, 3, 60, 0, [] { return double(FTideSound::Again); }, [](double V) { FTideSound::Again = float(V); }).Starts(14);
	Percent(TEXT("The tank's alarm starts below this much life"), "TideAlarmAt", FTideSound::Gone, 35, 100);
	static int32 Which = 0;
	UTunePanel* Me = &Panel;
	P.Choice(TEXT("Hear a moment (Enter)"), "TideHear", [] { TArray<FString> Names; for (const FTideSound::FMoment& One : FTideSound::Moments()) Names.Add(One.Label); return Names; }, [] { return Which; }, [](int32 V) { Which = V; }).Starts(0)
		.OnEnter([Me]
		{
			const TArray<FTideSound::FMoment>& All = FTideSound::Moments();
			if (!All.IsValidIndex(Which)) return;
			if (FTideBoard::Live && FTideSound::Menu) FTideBoard::Play(*FTideSound::Menu, All[Which].Name, All[Which].Versions, All[Which].Volume * FTideSound::Alerts);
			else Me->Say(TEXT("Open Tower Defense first"));
		});
});
