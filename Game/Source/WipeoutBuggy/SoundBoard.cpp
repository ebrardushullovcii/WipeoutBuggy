#include "SoundBoard.h"
#include "PhoneApp.h"
#include "PhoneSleep.h"
#include "PhoneUnseen.h"
#include "SpeedSwitches.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "GameData.h"
#include "GameSettings.h"
#include "Items.h"
#include "KickerAct.h"
#include "Components/AudioComponent.h"
#include "Crowd.h"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "Engine/World.h"
#include "Finds.h"
#include "Kismet/GameplayStatics.h"
#include "MapActors.h"
#include "MapMusic.h"
#include "RaceDirector.h"
#include "RaceSound.h"
#include "RaceTrack.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "RoundArt.h"
#include "RoundGame.h"
#include "RoundPreload.h"
#include "SoundFile.h"
#include "SoundLimit.h"
#include "Serialization/Csv/CsvParser.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWave.h"
#include "TankActor.h"
#include "WeaponMerge.h"

namespace
{
	/** One thing that happens in the game can be several sounds, and some only now and then. */
	struct FCue { const TCHAR* Sound; float Chance = 1.f, Pitch = 1.f, Delay = 0.f, Volume = 1.f, From = 0.f; };
	const TMap<FName, TArray<FCue>>& Cues()
	{
		static const TMap<FName, TArray<FCue>> Map = {
			{ "PersonalWave", { { TEXT("personal_wave") } } }, { "PersonalWaveBig", { { TEXT("personal_wave_big") } } },
			{ "CarHit", { { TEXT("car_hit") } } }, { "CarWrecked", { { TEXT("car_wrecked") } } }, { "Ram", { { TEXT("surfer_bonk") } } },
			{ "RepairStart", { { TEXT("car_repair") } } }, { "RepairDone", { { TEXT("car_repair_done") } } },
			{ "WaterHit", { { TEXT("surfer_bonk") }, { TEXT("surfer_voice_hurt"), .17f } } }, { "Slide", { { TEXT("surfer_slide") } } },
			{ "Wipeout", { { TEXT("surfer_wipeout") }, { TEXT("surfer_voice_wipeout"), .25f } } }, { "Arrive", { { TEXT("surfer_voice_cheer"), .3f } } },
			{ "CannonShot", { { TEXT("cannon_shot") } } }, { "CannonSplash", { { TEXT("cannon_splash") } } }, { "CannonWave", { { TEXT("cannon_wave") } } }, { "CannonJet", { { TEXT("cannon_jet") } } }, { "CannonFlood", { { TEXT("cannon_flood") } } },
			{ "FreezerShot", { { TEXT("freezer_breath") } } }, { "FreezeHit", { { TEXT("freezer_freeze") }, { TEXT("surfer_voice_cold"), .2f } } }, { "IceBurst", { { TEXT("freezer_shatter") } } },
			{ "Snowmen", { { TEXT("freezer_snowball_throw") } } }, { "SnowballHit", { { TEXT("freezer_snowball_hit") } } }, { "IceAge", { { TEXT("freezer_ice_age") } } },
			{ "FanGust", { { TEXT("fan_gust") } } }, { "FanLift", { { TEXT("fan_lift"), .4f } } }, { "FanTornado", { { TEXT("fan_tornado_start") } } }, { "FanCategory6", { { TEXT("fan_category6") } } }, { "FanBoost", { { TEXT("fan_boost") } } }, { "FanLaunch", { { TEXT("fan_launch") } } }, { "FanCircus", { { TEXT("fan_circus_start") } } },
			{ "Lightning", { { TEXT("bolt_zap") } } }, { "LightningBig", { { TEXT("bolt_big") } } }, { "LightningCloud", { { TEXT("bolt_cloud") } } }, { "BigBang", { { TEXT("bolt_big_bang") } } }, { "Battery", { { TEXT("bolt_battery_fire") } } }, { "BoltCharge", { { TEXT("bolt_charge_car") } } },
			// ---- Big Phony, the decoy, and Nana's Handbag
			{ "DecoyWave", { { TEXT("decoy_wave") } } }, { "DecoyThrow", { { TEXT("decoy_throw") } } }, { "DecoyTomato", { { TEXT("decoy_tomato") } } }, { "DecoySweat", { { TEXT("decoy_sweat") } } },
			{ "DecoyPunch", { { TEXT("decoy_punch") } } }, { "DecoyTopple", { { TEXT("decoy_topple") } } }, { "DecoyFlash", { { TEXT("decoy_flash") } } }, { "DecoyPremiere", { { TEXT("decoy_premiere") } } },
			{ "DecoyRocket", { { TEXT("decoy_rocket") } } }, { "DecoyRocketFall", { { TEXT("mortar_fall"), 1.f, 0.7f } } }, { "DecoyRocketLand", { { TEXT("decoy_rocket_land") } } }, { "DecoyFireworks", { { TEXT("decoy_fireworks") } } },
			{ "DecoyDeath", { { TEXT("decoy_death") } } }, { "DecoyBagTake", { { TEXT("decoy_bag_take") } } }, { "DecoyBagThrow", { { TEXT("decoy_bag_throw") } } }, { "DecoyPurseThrow", { { TEXT("decoy_purse_throw") } } },
			{ "DecoyBagPunch", { { TEXT("decoy_bag_punch") } } }, { "DecoyBagShop", { { TEXT("decoy_bag_shop") } } },
			{ "BagFlies", { { TEXT("bag_flies") } } }, { "BagLands", { { TEXT("bag_lands") } } }, { "BagBursts", { { TEXT("bag_bursts") } } }, { "BagPopsOut", { { TEXT("bag_pops_out") } } },
			{ "BagTeethOut", { { TEXT("bag_teeth_out") } } }, { "BagTeethGone", { { TEXT("bag_teeth_gone") } } },
			{ "BagLoops", { { TEXT("bag_fight_loop") }, { TEXT("bag_strains_loop") }, { TEXT("bag_teeth_loop") } } },
			// ---- Kicker, the ramp tower
			{ "KickerCoach", { { TEXT("ramp_coach") } } }, { "KickerNut", { { TEXT("ramp_shoot") } } }, { "KickerNutLand", { { TEXT("ramp_coconut") } } }, { "KickerLaunch", { { TEXT("ramp_launch") } } }, { "KickerHoop", { { TEXT("ramp_hoop") } } },
			{ "KickerOoh", { { TEXT("ramp_ooh") } } }, { "KickerTeam", { { TEXT("ramp_team") } } }, { "KickerLand", { { TEXT("ramp_fire_land") } } }, { "KickerScore", { { TEXT("ramp_score") } } }, { "KickerTen", { { TEXT("ramp_perfect") } } }, { "KickerOuch", { { TEXT("ramp_cover_eyes") } } },
			{ "KickerKick", { { TEXT("ramp_kick") } } }, { "KickerOneTwo", { { TEXT("ramp_one_two") } } }, { "KickerGold", { { TEXT("ramp_golden") } } }, { "KickerOut", { { TEXT("ramp_knocked") } } },
			// ---- Gurgle, the whirlpool
			{ "GurgleFlush", { { TEXT("whirlpool_flush") } } }, { "GurgleClose", { { TEXT("whirlpool_close") } } }, { "GurgleDab", { { TEXT("whirlpool_dab") } } }, { "GurgleSwallow", { { TEXT("whirlpool_swallow") } } }, { "GurgleBurp", { { TEXT("whirlpool_burp") } } },
			{ "GurgleOffended", { { TEXT("whirlpool_offended") } } }, { "GurgleGulp", { { TEXT("whirlpool_gulp") } } }, { "GurgleLaugh", { { TEXT("whirlpool_laugh") } } }, { "GurgleGeyser", { { TEXT("whirlpool_geyser") } } },
			{ "GurgleMaelstrom", { { TEXT("whirlpool_maelstrom") } } }, { "GurgleRoyal", { { TEXT("whirlpool_royal") } } }, { "GurgleOut", { { TEXT("whirlpool_knocked") } } },
			// ---- Glare, the lighthouse
			{ "GlareVoice", { { TEXT("lighthouse_voice") } } }, { "GlareBurn", { { TEXT("lighthouse_burn") } } }, { "GlareLit", { { TEXT("lighthouse_lit") } } }, { "GlareHorn", { { TEXT("lighthouse_horn") } } }, { "GlareNoon", { { TEXT("lighthouse_noon") } } }, { "GlareOut", { { TEXT("lighthouse_knocked") } } },
			// ---- Whistler, the lifeguard post
			{ "WhistlerWhistle", { { TEXT("lifeguard_whistle") } } }, { "WhistlerVoice", { { TEXT("lifeguard_voice") } } }, { "WhistlerGuard", { { TEXT("lifeguard_guard") } } }, { "WhistlerSlowmo", { { TEXT("lifeguard_slowmo") } } }, { "WhistlerFlop", { { TEXT("lifeguard_flop") } } },
			{ "WhistlerRing", { { TEXT("lifeguard_ring") } } }, { "WhistlerRingHit", { { TEXT("lifeguard_ring_hit") } } }, { "WhistlerRepair", { { TEXT("lifeguard_repair") } } }, { "WhistlerTaxi", { { TEXT("lifeguard_taxi") } } },
			{ "WhistlerHunk", { { TEXT("lifeguard_hunk") } } }, { "WhistlerRescue", { { TEXT("lifeguard_rescue") } } }, { "WhistlerOut", { { TEXT("lifeguard_knocked") } } },
			// ---- Max Volume
			{ "MaxTalks", { { TEXT("max_talks") } } }, { "MaxPoints", { { TEXT("max_points") } } }, { "MaxBand", { { TEXT("max_band") } } }, { "MaxFlips", { { TEXT("max_flips") } } }, { "MaxTapeThrow", { { TEXT("max_tape_throw") } } }, { "MaxTapeLands", { { TEXT("max_tape_lands") } } },
			{ "MaxTapePlays", { { TEXT("max_tape_plays") } } }, { "MaxPodcast", { { TEXT("max_podcast") } } }, { "MaxKeynote", { { TEXT("max_keynote") } } }, { "MaxOnAir", { { TEXT("max_on_air") } } }, { "MaxOut", { { TEXT("max_knocked") } } }, { "MaxRevives", { { TEXT("max_revives") } } },
			// ---- merged towers. Each one's names start with its Sound in data/merged_looks.csv
			{ "TowersMerge", { { TEXT("towers_merge") } } },
			{ "SlushieAttack", { { TEXT("slushie_attack") } } }, { "SlushieKnocked", { { TEXT("slushie_knocked") } } }, { "SlushieCaught", { { TEXT("slushie_stuck") } } }, { "SlushieIdle", { { TEXT("slushie_drinks") } } },
			{ "CarWashAttack", { { TEXT("carwash_attack") } } }, { "CarWashKnocked", { { TEXT("carwash_knocked") } } }, { "CarWashCaught", { { TEXT("carwash_scrubbed") } } }, { "CarWashWash", { { TEXT("carwash_wash") } } },
			{ "EelAttack", { { TEXT("eel_spin") } } }, { "EelKnocked", { { TEXT("eel_knocked") } } }, { "EelCaught", { { TEXT("link_zap") } } }, { "EelIdle", { { TEXT("eel_host") } } },
			{ "DunkAttack", { { TEXT("dunk_attack") } } }, { "DunkKnocked", { { TEXT("dunk_knocked") } } }, { "DunkCaught", { { TEXT("dunk_wet") } } }, { "DunkBag", { { TEXT("dunk_bag") } } },
			{ "GlobeAttack", { { TEXT("globe_attack") } } }, { "GlobeKnocked", { { TEXT("globe_knocked") } } }, { "GlobeCaught", { { TEXT("globe_trapped") } } }, { "GlobePops", { { TEXT("globe_pops") } } }, { "GlobeIdle", { { TEXT("globe_jiggle") } } },
			{ "FridgeAttack", { { TEXT("frankenfridge_attack") } } }, { "FridgeKnocked", { { TEXT("frankenfridge_knocked") } } }, { "FridgeHug", { { TEXT("frankenfridge_hug") } } }, { "FridgeMelt", { { TEXT("frankenfridge_melt") } } }, { "FridgeIdle", { { TEXT("frankenfridge_bump") } } },
			{ "SamplesAttack", { { TEXT("samples_attack") } } }, { "SamplesKnocked", { { TEXT("samples_knocked") } } }, { "SamplesCaught", { { TEXT("samples_stuck") } } }, { "SamplesFree", { { TEXT("samples_free") } } }, { "SamplesBag", { { TEXT("samples_bag") } } },
			{ "HairDayAttack", { { TEXT("hairday_attack") } } }, { "HairDayKnocked", { { TEXT("hairday_knocked") } } }, { "HairDayCaught", { { TEXT("hairday_cling") } } },
			{ "WalterAttack", { { TEXT("walter_slaps") } } }, { "WalterKnocked", { { TEXT("walter_knocked") } } }, { "WalterCaught", { { TEXT("walter_look") } } }, { "WalterBag", { { TEXT("walter_bag") } } },
			{ "ZapperAttack", { { TEXT("zapper_attack") } } }, { "ZapperKnocked", { { TEXT("zapper_knocked") } } }, { "ZapperCaught", { { TEXT("zapper_lured") } } }, { "ZapperZap", { { TEXT("link_zap") } } }, { "ZapperBag", { { TEXT("zapper_bag") } } },
			{ "FlumeAttack", { { TEXT("flume_ride") } } }, { "FlumeKnocked", { { TEXT("flume_knocked") } } },
			// ---- Go With the Flow and Good Coach, Bad Coach. Shush, Faster, Gone, Bonk, Score and Blame still borrow. art/speaker-tower/sounds.md has every moment, and one sound per movement is enough
			{ "FlowAttack", { { TEXT("flow_attack") } } }, { "FlowKnocked", { { TEXT("flow_knocked") } } }, { "FlowCaught", { { TEXT("flow_caught") } } }, { "FlowRevive", { { TEXT("flow_revives") } } }, { "FlowIdle", { { TEXT("flow_idle") } } }, { "FlowFaster", { { TEXT("whirlpool_laugh"), 1.f, 1.f, 0.f, .5f } } },
			{ "FlowGone", { { TEXT("whirlpool_gulp"), 1.f, 1.f, .4f, .6f }, { TEXT("whirlpool_dab"), 1.f, 1.f, .95f, .5f } } }, { "FlowShush", { { TEXT("whirlpool_offended"), 1.f, 1.f, 0.f, .5f } } },
			{ "CoachAttack", { { TEXT("coach_attack") } } }, { "CoachCaught", { { TEXT("coach_caught") } } }, { "CoachBonk", { { TEXT("surfer_bonk"), 1.f, .7f } } }, { "CoachScore", { { TEXT("ramp_score") }, { TEXT("max_talks"), 1.f, 1.f, 1.f, .7f } } },
			{ "CoachBlame", { { TEXT("ramp_coach"), 1.f, 1.2f, .4f, .7f } } }, { "CoachKnocked", { { TEXT("coach_knocked") } } }, { "CoachRevive", { { TEXT("coach_revives") } } }, { "CoachIdle", { { TEXT("coach_idle") } } },
			{ "SpeedTrapAttack", { { TEXT("speedtrap_attack") } } }, { "SpeedTrapKnocked", { { TEXT("speedtrap_knocked") } } }, { "SpeedTrapCaught", { { TEXT("speedtrap_caught") } } },
			// Never played as an event. The import only brings in sounds that are named here, and these go on while the tower does.
			{ "MergedLoops", { { TEXT("slushie_road_loop") }, { TEXT("frankenfridge_march_loop") }, { TEXT("carwash_brush_loop") }, { TEXT("walter_loop") }, { TEXT("zapper_loop") } } },
			// ---- Auntie Ouch
			{ "OuchVoice", { { TEXT("ouch_talks") } } }, { "OuchSend", { { TEXT("ouch_kiss") } } }, { "OuchOops", { { TEXT("ouch_oops") } } }, { "OuchStep", { { TEXT("ouch_step") } } }, { "OuchLift", { { TEXT("ouch_lift") } } }, { "OuchBell", { { TEXT("ouch_bell") } } }, { "OuchSister", { { TEXT("ouch_sister") } } }, { "OuchSisterStep", { { TEXT("ouch_sister_step") } } },
			{ "OuchSchool", { { TEXT("ouch_school") } } }, { "OuchSitDown", { { TEXT("ouch_beanbag") } } }, { "OuchSitPop", { { TEXT("ouch_beanbag_pops") } } }, { "OuchOut", { { TEXT("ouch_knocked") } } }, { "OuchBack", { { TEXT("ouch_revives") } } },
			// ---- Sublet. The camper van's loop goes on while it drives, and stands here for the import
			{ "SubletVoice", { { TEXT("sublet_talks") } } }, { "SubletRise", { { TEXT("sublet_rises") } } }, { "SubletSettles", { { TEXT("sublet_settles") } } }, { "SubletStep", { { TEXT("sublet_step") } } }, { "SubletVan", { { TEXT("sublet_drive_loop") } } }, { "SubletSlam", { { TEXT("sublet_slam") } } }, { "SubletSits", { { TEXT("sublet_sits") } } }, { "SubletBurnt", { { TEXT("sublet_burnt") } } },
			{ "SubletKeys", { { TEXT("sublet_keys") } } }, { "SubletRoll", { { TEXT("sublet_runs_over") } } }, { "SubletPot", { { TEXT("sublet_pot") } } }, { "SubletHotel", { { TEXT("sublet_hotel") } } }, { "SubletChute", { { TEXT("sublet_chute") } } }, { "SubletPinch", { { TEXT("sublet_pinch") } } },
			{ "SubletTape", { { TEXT("sublet_posts") } } }, { "SubletDrill", { { TEXT("sublet_digs") } } }, { "SubletShipped", { { TEXT("sublet_delivered") } } }, { "SubletOut", { { TEXT("sublet_knocked") } } }, { "SubletBack", { { TEXT("sublet_revives") } } },
			// ---- Tank Topps
			{ "ToppsVoice", { { TEXT("topps_talks") } } }, { "ToppsFire", { { TEXT("topps_fires") } } }, { "ToppsWear", { { TEXT("topps_shirt_on") } } }, { "ToppsCaptain", { { TEXT("topps_captain") } } }, { "ToppsHit", { { TEXT("topps_hits") } } }, { "ToppsGoal", { { TEXT("topps_goal") } } }, { "ToppsShrink", { { TEXT("topps_shrinks") } } }, { "ToppsFinal", { { TEXT("topps_final_whistle") } } },
			{ "ToppsMatch", { { TEXT("topps_home_game") } } }, { "ToppsSign", { { TEXT("topps_signs") } } }, { "ToppsBossShirt", { { TEXT("topps_boss_shirt") } } }, { "ToppsBoss", { { TEXT("topps_boss_swings") } } }, { "ToppsOut", { { TEXT("topps_knocked") } } }, { "ToppsBack", { { TEXT("topps_revives") } } },
			// ---- Norbert. He opens his mouth 0.3 seconds after he starts to explain
			{ "NorbertVoice", { { TEXT("norbert_talks"), 1.f, 1.f, .3f } } }, { "NorbertPoint", { { TEXT("norbert_points") } } }, { "NorbertArrow", { { TEXT("norbert_shows_you") } } }, { "NorbertSign", { { TEXT("norbert_sign_falls") } } }, { "NorbertKnot", { { TEXT("norbert_junction") } } }, { "NorbertBus", { { TEXT("norbert_bus") } } },
			{ "NorbertBell", { { TEXT("norbert_stop") } } }, { "NorbertBump", { { TEXT("norbert_bus_hits") } } }, { "NorbertRush", { { TEXT("norbert_rush_hour") } } }, { "NorbertOut", { { TEXT("norbert_knocked") } } }, { "NorbertNods", { { TEXT("norbert_nods_off") } } }, { "NorbertBack", { { TEXT("norbert_revives") } } },
			// ---- Clamantha
			{ "ClamVoice", { { TEXT("clam_talks") } } }, { "ClamCollect", { { TEXT("clam_saves") } } }, { "ClamSnap", { { TEXT("clam_snaps") } } }, { "ClamPay", { { TEXT("clam_pays") } } }, { "ClamDividend", { { TEXT("clam_dividend") } } }, { "ClamRain", { { TEXT("clam_rainy_day") } } },
			{ "ClamShark", { { TEXT("clam_shark") } } }, { "ClamBite", { { TEXT("clam_briefcase") } } }, { "ClamRepo", { { TEXT("clam_repo") } } }, { "ClamTake", { { TEXT("clam_takeover") } } }, { "ClamOut", { { TEXT("clam_knocked") } } }, { "ClamBack", { { TEXT("clam_revives") } } },
			{ "Build", { { TEXT("tower_build") } } }, { "Upgrade", { { TEXT("tower_upgrade") } } }, { "UpgradeMain", { { TEXT("tower_transform_3") } } }, { "UpgradeTop", { { TEXT("tower_transform_6") } } },
			{ "TankHit", { { TEXT("tank_hit") } } }, { "TowerHit", { { TEXT("tower_hit") } } }, { "TowerAlarm", { { TEXT("tower_alarm") } } }, { "TankCrack", { { TEXT("tank_crack") } } }, { "TankCritical", { { TEXT("tank_crack"), 1.f, .9f } } }, { "TankBurst", { { TEXT("tank_burst") } } },
			{ "XpPickup", { { TEXT("xp_small") } } }, { "XpLarge", { { TEXT("xp_large") } } },
			{ "RoundStart", { { TEXT("round_start") } } }, { "WaveStart", { { TEXT("wave_start") } } }, { "LastRush", { { TEXT("wave_last_rush") } } }, { "RoadOpen", { { TEXT("road_open") } } }, { "WaveClear", { { TEXT("wave_clear") } } },
			{ "DuckHop", { { TEXT("ui_hop") } } }, { "Click", { { TEXT("ui_click") } } }, { "BuildOpen", { { TEXT("ui_pause") } } }, { "BuildClose", { { TEXT("ui_resume") } } },
			{ "TowerRepair", { { TEXT("tower_repair_done") } } }, { "TowerRepairPaid", { { TEXT("tower_repair_paid") } } }, { "TowerPark", { { TEXT("tower_repair_park") } } }, { "Denied", { { TEXT("ui_denied") } } }, { "TowerFree", { { TEXT("xp_large"), 1.f, 1.12f } } }, { "TowerOut", { { TEXT("tower_knocked") } } }, { "Trick", { { TEXT("xp_large") } } },
			// ---- the car's weapons
			{ "SharkBite", { { TEXT("shark_bite") } } }, { "BallThrow", { { TEXT("ball_throw") } } }, { "BallBounce", { { TEXT("ball_bounce") } } }, { "MortarFire", { { TEXT("mortar_fire") } } }, { "MortarLand", { { TEXT("mortar_land") } } },
			// ---- thrown from the car
			{ "BoardFling", { { TEXT("board_fling") } } }, { "BoardFlick", { { TEXT("board_flick") } } }, { "GrandpaLands", { { TEXT("grandpa_lands") } } }, { "GrandpaWakes", { { TEXT("grandpa_wakes") } } }, { "GrandpaShouts", { { TEXT("grandpa_shouts") } } },
			{ "BoardOut", { { TEXT("board_out") } } }, { "BoardAway", { { TEXT("board_away") } } }, { "GrandpaFolds", { { TEXT("grandpa_folds") } } }, { "GoatFlies", { { TEXT("goat_flies") } } }, { "GoatLands", { { TEXT("goat_lands") } } }, { "GoatButts", { { TEXT("goat_butts") } } }, { "GoatMad", { { TEXT("goat_mad") } } }, { "GoatLeaves", { { TEXT("goat_leaves") } } },
			{ "DuckOut", { { TEXT("duck_out") } } }, { "DuckBoom", { { TEXT("duck_boom") } } }, { "BoardThrow", { { TEXT("boomerang_throw") } } }, { "BoardCatch", { { TEXT("boomerang_catch") } } },
			{ "TornadoStart", { { TEXT("tornado_start") } } }, { "TornadoEnd", { { TEXT("tornado_end") } } }, { "BubbleBlow", { { TEXT("bubble_blow") } } }, { "BubblePop", { { TEXT("bubble_pop") } } },
			{ "MeteorFall", { { TEXT("meteor_fall") } } }, { "MeteorLand", { { TEXT("meteor_land") } } }, { "MeteorRex", { { TEXT("meteor_rex") } } }, { "FireStart", { { TEXT("fire_start") } } },
			{ "WhaleFall", { { TEXT("whale_fall") } } }, { "WhaleFlop", { { TEXT("whale_flop") } } }, { "WhaleExit", { { TEXT("whale_exit") } } },
			{ "PinballFire", { { TEXT("pinball_fire") } } }, { "PinballBounce", { { TEXT("pinball_bounce") } } }, { "PinballBonk", { { TEXT("pinball_bonk") } } }, { "PinballBumper", { { TEXT("pinball_bumper") }, { TEXT("pinball_kid"), .3f, 1.f, .3f } } },
			{ "TsunamiWave", { { TEXT("tsunami_wave") } } }, { "TsunamiCheer", { { TEXT("tsunami_cheer") } } }, { "TsunamiRide", { { TEXT("tsunami_ride") } } },
			{ "SpeakerBeat", { { TEXT("speaker_beat") } } }, { "SpeakerLoud", { { TEXT("speaker_loud") } } }, { "DiscoStart", { { TEXT("disco_start") } } }, { "DiscoVoice", { { TEXT("disco_voice") } } }, { "DiscoEnd", { { TEXT("disco_end") } } },
			{ "HarpoonFire", { { TEXT("harpoon_fire") } } }, { "HarpoonBite", { { TEXT("harpoon_bite") } } }, { "HarpoonHome", { { TEXT("harpoon_home") } } }, { "OctopusSwat", { { TEXT("octopus_swat") } } }, { "OctopusBored", { { TEXT("octopus_bored") } } },
			{ "ChainBoom", { { TEXT("duck_boom") } } }, { "Squash", { { TEXT("ball_bounce") } } }, { "TrickNo", { { TEXT("ui_denied"), .8f } } },
			{ "TowChain", { { TEXT("tow_truck_chain") } } }, { "WheelieUp", { { TEXT("wheelie_up") } } }, { "WheelieDown", { { TEXT("wheelie_down") } } }, { "WheelieFalls", { { TEXT("wheelie_falls") } } }, { "HammerSpins", { { TEXT("hammer_spins") } } }, { "HammerThrow", { { TEXT("hammer_throw") } } },
			// The five newest cars. Whatever nothing else in the game sounds like has its own sound, the rest is borrowed.
			{ "MowerCut", { { TEXT("mower_blades") } } }, { "MowerSuck", { { TEXT("whirlpool_gulp"), 1.f, 1.5f, 0.f, .5f } } }, { "MowerShoot", { { TEXT("ramp_shoot"), 1.f, 1.2f, 0.f, .7f } } }, { "MowerBowl", { { TEXT("surfer_bonk"), 1.f, .9f, 0.f, .8f } } },
			{ "MowerBreak", { { TEXT("kite_crash"), 1.f, .8f, 0.f, .4f } } }, { "MowerScrape", { { TEXT("carwash_scrubbed"), 1.f, 1.3f, 0.f, .7f } } }, { "MowerCompost", { { TEXT("tower_repair_done"), 1.f, 1.2f, 0.f, .6f } } }, { "MowerBurp", { { TEXT("mower_burp") } } },
			// The five that are at home somewhere. All borrowed.
			{ "CatCough", { { TEXT("mower_burp"), 1.f, 1.35f, 0.f, .8f } } }, { "CatHairball", { { TEXT("whirlpool_gulp"), 1.f, .8f, 0.f, .9f }, { TEXT("rubber_pop"), 1.f, .8f, .05f, .6f } } }, { "CatBowl", { { TEXT("surfer_bonk"), 1.f, .85f, 0.f, .8f } } }, { "CatBursts", { { TEXT("kite_crash"), 1.f, .7f, 0.f, .5f } } },
			{ "PopcornStart", { { TEXT("popcorn_fire") } } }, { "PopcornPops", { { TEXT("popcorn_pop"), 1.f, 1.f, 0.f, .5f } } }, { "PopcornSample", { { TEXT("popcorn_lands"), 1.f, 1.1f, 0.f, .6f } } },
			{ "PianoBreath", { { TEXT("tsunami_cheer"), 1.f, 1.5f, 0.f, .3f } } }, { "PianoHighNote", { { TEXT("speaker_loud"), 1.f, 1.5f } , { TEXT("swan_honk"), 1.f, 1.7f, .05f, .5f } } }, { "PianoEncore", { { TEXT("pinball_bumper"), 1.f, .8f, 0.f, .4f } } },
			{ "LuggageBursts", { { TEXT("ramp_shoot"), 1.f, .8f }, { TEXT("dragster_parasol"), 1.f, .8f, .05f, .8f } } }, { "LuggageTrips", { { TEXT("surfer_slide"), 1.f, 1.f, 0.f, .9f } } }, { "LuggageDrops", { { TEXT("bag_pops_out"), 1.f, 1.1f, 0.f, .6f } } },
			{ "SaucerHop", { { TEXT("rubber_boing"), 1.f, 1.2f, 0.f, .8f } } }, { "SaucerSpill", { { TEXT("cannon_splash"), 1.f, .8f }, { TEXT("brigade_steam"), 1.f, 1.f, .1f, .7f } } }, { "SaucerHot", { { TEXT("surfer_bonk"), 1.f, 1.3f, 0.f, .5f } } }, { "SaucerBeam", { { TEXT("bubble_blow"), 1.f, 1.5f, 0.f, .5f } } },
			{ "BumperBoing", { { TEXT("bumper_boing") } } }, { "BumperBell", { { TEXT("bumper_bell") } } }, { "BumperDing", { { TEXT("pinball_bumper"), 1.f, 1.f, 0.f, .8f } } }, { "BumperEnds", { { TEXT("pinball_bonk"), 1.f, .7f, 0.f, .6f } } },
			{ "CastleUp", { { TEXT("bubble_blow"), 1.f, .7f, 0.f, .7f } } }, { "CastleBoing", { { TEXT("pinball_bounce"), 1.f, .8f, 0.f, .6f } } },
			{ "SwanTakeoff", { { TEXT("swan_honk") } } }, { "SwanFlap", { { TEXT("swan_flap") } } }, { "SwanLands", { { TEXT("surfer_slide"), 1.f, .8f, 0.f, .9f }, { TEXT("swan_honk"), 1.f, .9f, .3f, .4f } } },
			{ "ParasolOpens", { { TEXT("dragster_parasol") } } }, { "ParasolBlast", { { TEXT("ramp_fire_land") } } },
			{ "CarpetOut", { { TEXT("limo_carpet_out") } } }, { "CarpetRolls", { { TEXT("limo_carpet_rolls") } } }, { "CarpetGrabs", { { TEXT("small_slap"), 1.f, .8f, 0.f, .4f } } }, { "CarpetDumps", { { TEXT("strike_pin"), 1.f, .8f, 0.f, .8f } } },
			{ "LimoSweep", { { TEXT("strike_pin"), 1.f, 1.f, 0.f, .6f } } }, { "VipRope", { { TEXT("loot_choose"), 1.f, 1.3f, 0.f, .4f } } },
			{ "ScoopFalls", { { TEXT("scoop_falls") } } }, { "ScoopLands", { { TEXT("scoop_lands") } } }, { "ScoopShrinks", { { TEXT("scoop_shrinks") } } }, { "ScoopBursts", { { TEXT("scoop_bursts") } } },
			// ---- loot
			{ "LootDrop", { { TEXT("loot_drop") } } }, { "LootIdle", { { TEXT("loot_idle") } } }, { "LootOpen", { { TEXT("loot_open"), 1.f, 1.f, 0.f, 1.f, .6f } } }, { "LootChoose", { { TEXT("loot_choose") } } }, { "LootRare", { { TEXT("loot_rare") } } }, { "LootEpic", { { TEXT("loot_epic") } } },
			{ "LootMerge", { { TEXT("loot_merge") } } }, { "ChestAppear", { { TEXT("chest_appear") } } }, { "ChestGone", { { TEXT("chest_gone") } } },
			{ "SmallHit", { { TEXT("small_voice_hurt"), .3f } } }, { "SmallDown", { { TEXT("small_wipeout") }, { TEXT("small_voice_wipeout"), .3f } } }, { "SmallAttack", { { TEXT("small_slap") } } },
			{ "BreakerHit", { { TEXT("breaker_hit") }, { TEXT("breaker_voice_hurt"), .25f } } }, { "BreakerDown", { { TEXT("breaker_wipeout") } } }, { "BreakerAttack", { { TEXT("breaker_smash") } } },
			{ "GooseHit", { { TEXT("goose_hit") } } }, { "GooseDown", { { TEXT("goose_wipeout") } } }, { "GooseAttack", { { TEXT("goose_bite") } } }, { "GooseHonk", { { TEXT("goose_honk") } } },
			{ "KiteHit", { { TEXT("kite_hit") } } }, { "KiteDown", { { TEXT("kite_fall") } } }, { "KiteCrash", { { TEXT("kite_crash") } } }, { "KiteAttack", { { TEXT("kite_attack") } } },
			{ "CarrierHit", { { TEXT("carrier_hit") } } }, { "CarrierBurst", { { TEXT("carrier_burst") } } }, { "CarrierAttack", { { TEXT("carrier_attack") } } },
			{ "VanArrives", { { TEXT("van_entrance") } } }, { "VanHorn", { { TEXT("van_horn") } } }, { "VanDoorsOpen", { { TEXT("van_doors_open") } } }, { "VanDrop", { { TEXT("van_drop") } } }, { "VanDoorsClose", { { TEXT("van_doors_close") } } }, { "VanRam", { { TEXT("van_ram") } } }, { "VanRamHit", { { TEXT("van_ram_hit") } } }, { "VanHit", { { TEXT("van_hit") } } }, { "VanWeak", { { TEXT("van_hit_weak") } } }, { "VanDown", { { TEXT("van_breakdown") } } },
			{ "TinyArrives", { { TEXT("tiny_entrance") } } }, { "TinyStep", { { TEXT("tiny_step") } } }, { "TinyBlock", { { TEXT("tiny_block") } } }, { "TinyHurt", { { TEXT("tiny_hurt") } } }, { "TinyHit", { { TEXT("tiny_hit") } } }, { "TinySmash", { { TEXT("tiny_smash") } } }, { "TinyDown", { { TEXT("tiny_wipeout") } } },
			{ "CaptainArrives", { { TEXT("kite_captain_entrance") } } }, { "CaptainSwitch", { { TEXT("kite_captain_switch") } } }, { "CaptainSwoop", { { TEXT("kite_captain_switch"), 1.f, 1.2f } } }, { "CaptainFalls", { { TEXT("kite_captain_fall") } } }, { "CaptainUp", { { TEXT("kite_captain_up") } } }, { "CaptainBlock", { { TEXT("kite_captain_block") } } }, { "CaptainHit", { { TEXT("kite_captain_hit") } } }, { "CaptainHurt", { { TEXT("kite_captain_hurt") } } }, { "CaptainDown", { { TEXT("kite_captain_beaten") } } },
			{ "SharkArrives", { { TEXT("shark_rider_entrance") } } }, { "SharkDives", { { TEXT("shark_rider_dive") } } }, { "SharkRises", { { TEXT("shark_rider_rise") } } }, { "SharkRiderBite", { { TEXT("shark_rider_bite") } } }, { "SharkHit", { { TEXT("shark_rider_hit") } } }, { "SharkHurt", { { TEXT("shark_rider_hurt") } } }, { "SharkDown", { { TEXT("shark_rider_beaten") } } },
			{ "KingArrives", { { TEXT("king_entrance") } } }, { "KingWave", { { TEXT("king_wave") } } }, { "KingWaveBreaks", { { TEXT("king_wave_break") } } }, { "KingDrop", { { TEXT("king_drop") } } }, { "KingAttack", { { TEXT("king_attack") } } }, { "KingHit", { { TEXT("king_hit") } } }, { "KingPlug", { { TEXT("king_plug") } } }, { "KingHurt", { { TEXT("king_hurt") } } }, { "KingTantrum", { { TEXT("king_tantrum") } } }, { "KingDown", { { TEXT("king_wipeout") } } },
#include "FindsCues.inl"
#include "SurprisesCues.inl"
#include "FreshBossCues.inl"
#include "TripCues.inl"
			// ---- what cars and drivers do on a Road Trip, with the sounds of the weapons and races they come from
			{ "BoltStun", { { TEXT("bolt_stun") } } }, { "LinkZap", { { TEXT("link_zap") } } }, { "MonsterTruckLand", { { TEXT("monster_truck_land") } } }, { "MonsterTruckWeight", { { TEXT("monster_truck_weight") } } }, { "SurferVoiceIcecream", { { TEXT("surfer_voice_icecream") } } }, { "RaceCrowdCheer", { { TEXT("race_crowd_cheer") } } }, { "FrostSneeze", { { TEXT("frost_sneeze") } } }, { "FrostBreak", { { TEXT("frost_break") } } }, { "UfoGrab", { { TEXT("ufo_grab") } } },
			// ---- the enemies with a job of their own
			{ "MumDress", { { TEXT("worrier_dresses") } } }, { "MumSpit", { { TEXT("worrier_spits") } } }, { "MumAttack", { { TEXT("worrier_swings") } } }, { "MumDown", { { TEXT("worrier_down") } } },
			{ "ComberScoop", { { TEXT("comber_scoop") } } }, { "ComberFull", { { TEXT("comber_full") } } }, { "ComberBursts", { { TEXT("comber_bursts") } } },
			{ "MelonThrow", { { TEXT("melon_throw") } } }, { "MelonFlies", { { TEXT("melon_flies") } } }, { "MelonTank", { { TEXT("melon_tank") } } }, { "MelonLands", { { TEXT("melon_lands") } } }, { "MelonCheer", { { TEXT("melon_cheer") } } }, { "MelonDown", { { TEXT("melon_down") } } },
			{ "SneakCaught", { { TEXT("sneak_caught") } } }, { "HitchHey", { { TEXT("hitch_hey") } } }, { "HitchOn", { { TEXT("hitch_on") } } }, { "HitchThanks", { { TEXT("hitch_thanks") } } }, { "HitchOff", { { TEXT("hitch_off") } } },
			{ "BuilderOpens", { { TEXT("builder_opens") } } }, { "BuilderGuest", { { TEXT("builder_guest") } } }, { "BuilderBreaks", { { TEXT("builder_breaks") } } }, { "BuilderCries", { { TEXT("builder_cries") } } },
			{ "BalloonPop", { { TEXT("balloon_pops") } } }, { "BalloonFalls", { { TEXT("balloon_falls") } } },
			{ "LullabySong", { { TEXT("lullaby_song") } } }, { "LullabyBroken", { { TEXT("lullaby_broken") } } }, { "LullabySleeps", { { TEXT("lullaby_sleeps") } } }, { "LullabyWakes", { { TEXT("lullaby_wakes") } } }, { "LullabyDown", { { TEXT("lullaby_down") } } },
			{ "TwinDown", { { TEXT("twins_one_down") } } }, { "TwinWaking", { { TEXT("twins_waking") } } }, { "TireRammed", { { TEXT("tire_rammed") } } }, { "TireFalls", { { TEXT("tire_falls") } } }, { "TireTank", { { TEXT("tire_tank") } } }, { "StrikePin", { { TEXT("strike_pin") } } },
			{ "Win", { { TEXT("music_win") } } }, { "Lose", { { TEXT("music_lose"), 1.f, 1.f, 1.8f } } },
			{ "TripWin", { { TEXT("music_trip_win") } } }, { "TripLose", { { TEXT("music_trip_lose"), 1.f, 1.f, 1.8f } } },
		};
		return Map;
	}
	constexpr int32 MostVoices = 24;
	/** Approximate NaturalSound attenuation matching Far (15 m inner radius, 105 m falloff). */
	float ApproxAtten(double AwayCm)
	{
		if (AwayCm <= 1500.0) return 1.f;
		const double Over = (AwayCm - 1500.0) / 1800.0;
		return float(1.0 / (1.0 + Over * Over));
	}
	/**
	 * True ONLY for sounds that may be dropped when inaudible/busy or stolen under the phone voice cap:
	 * repeated small crowd sounds and far (> 25 m) non-HighPriority tower shots.
	 * Engine, boost, tyres, countdown, tank/tower alarms, boss voices, driver lines, UI, music,
	 * loot, building, and everything triggered by the player or car weapons are NEVER dropped or stolen.
	 */
	bool IsDroppablePhoneSound(FName Name, FName Group, bool bHighPriority, bool bMusic, const FVector* At, double AwayCm)
	{
		if (!At || bHighPriority || bMusic) return false;
		static const TSet<FName> CrowdGroups = { "Surfers", "Enemies", "Tower breakers" };
		if (CrowdGroups.Contains(Group) || Name == "tough_hit") return true;
		if (AwayCm <= 2500.0) return false;
		static const TSet<FName> TowerGroups = {
			"Water cannon", "Freezer", "Giant fan", "Lightning tower", "Decoy",
			"Ramp tower", "Whirlpool", "Lighthouse", "Lifeguard post", "Max Volume",
			"Auntie Ouch", "Sublet", "Tank Topps", "Norbert", "Clamantha",
			"Slushie Machine", "Car Wash", "Eel of Fortune", "Dunk Tank", "Snow Globe",
			"Frankenfridge", "Free Samples", "Bad Hair Day", "Wacky Walter", "Bug Zapper",
			"Flume of Doom", "Go With the Flow", "Good Coach, Bad Coach", "Speed Trap"
		};
		return TowerGroups.Contains(Group);
	}
}

TArray<USoundBoard::FTrim>& USoundBoard::Trims()
{
	static TArray<FTrim> All = {
		{ "car_hit", TEXT("Fine-tuning: a hit on your car"), "TrimCarHit", 3.f, 3.f },
		{ "chest_appear", TEXT("Fine-tuning: a chest appears"), "TrimChest", -1.5f, -1.5f }, // it whistles through everything
		{ "tower_alarm", TEXT("Fine-tuning: a tower calls for help"), "TrimAlarm", 2.f, 2.f },
		{ "car_repair", TEXT("Fine-tuning: the car gets repaired"), "TrimRepair", -2.f, -2.f }, // good news that hid the alarm
		{ "tower_upgrade", TEXT("Fine-tuning: a tower upgrade"), "TrimUpgrade", 2.f, 2.f },
		{ "ui_click", TEXT("Fine-tuning: a button is pressed"), "TrimClick", -1.5f, -1.5f } };
	return All;
}

bool USoundBoard::PreviewDriver(FName Name, float Volume)
{
	FSound* S = Find(Name);
	if (!S || S->Group != "Drivers") return false;
	TGuardValue<float> NoGap(S->Gap, 0.f);
	TGuardValue<float> NoGroupGap(S->GroupGap, 0.f);
	Play(Name, nullptr, Volume);
	return true;
}

void USoundBoard::Setup(ARoundGame* InRound)
{
	Round = InRound;
	Open(InRound, false);
}

FName USoundBoard::PlaceName() const
{
	if (Round) if (const FName Other = Round->SoundPlace(); !Other.IsNone()) return Other;
	// A race's level has no map name of its own, so the map would always say Coast there.
	const ARaceDirector* Race = Cast<ARaceDirector>(Place);
	return Race && Race->GetTrack() ? Race->GetTrack()->TrackName : ADriveMap::NameOf(Place->GetWorld());
}

void USoundBoard::Open(AActor* InPlace, bool bRace)
{
	Place = InPlace;
	// Robot rounds and races skip the menus and their settings. Set the mix before the first cue.
	if (FSoundFile::IsCapturing() && Place) FGameSettings::Get().ApplySound(Place->GetWorld());
	FSoundLimit::Begin(Place);
	Far = NewObject<USoundAttenuation>(this);
	Far->Attenuation.AttenuationShapeExtents = FVector(1500.f);
	Far->Attenuation.FalloffDistance = 10500.f;
	Far->Attenuation.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound;
	Far->Attenuation.bAttenuateWithLPF = true;
	Far->Attenuation.LPFRadiusMin = 3000.f; Far->Attenuation.LPFRadiusMax = 12000.f;
	Far->Attenuation.LPFFrequencyAtMax = 3500.f;

	FString Text;
	if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/sounds.csv")))) return;
	const FCsvParser Csv(MoveTemp(Text));
	const FCsvParser::FRows& Rows = Csv.GetRows();
	if (Rows.Num() < 2) return;
	const auto Column = [&](const TCHAR* Name) { return Rows[0].IndexOfByPredicate([Name](const TCHAR* C) { return FCString::Stricmp(C, Name) == 0; }); };
	const int32 CSeconds = Column(TEXT("Seconds")), CName = Column(TEXT("Name")), CVersions = Column(TEXT("Versions")), CLoop = Column(TEXT("Loop")), CMost = Column(TEXT("MaxAtOnce")), CGap = Column(TEXT("MinGapMs")), CPitch = Column(TEXT("PitchPercent")), CAlways = Column(TEXT("HighPriority")), CGroup = Column(TEXT("Group")), CGroupGap = Column(TEXT("GroupGapMs"));
	if (CName < 0 || CVersions < 0) return;
	const FName SoundMap = PlaceName();
	const TSet<FString> Known(RoundPreload::NamesIn(TEXT("Sound")));
	TArray<FSoftObjectPath> Paths;
	int32 First = 0;
	for (int32 i = 1; i < Rows.Num(); ++i)
	{
		const auto Cell = [&](int32 C) { return Rows[i].IsValidIndex(C) ? FString(Rows[i][C]) : FString(); };
		const FString Name = Cell(CName);
		if (Name.IsEmpty() || (!(Few && Few->Contains(FName(*Name))) && (Name == TEXT("music_race") || Name.StartsWith(TEXT("race_")) || Name.StartsWith(TEXT("ram_")) || Name.StartsWith(TEXT("bridge_")) || Name.StartsWith(TEXT("dart_")) || Name.StartsWith(TEXT("float_")) || Name.StartsWith(TEXT("tug_"))) != bRace
			&& !(bRace && (Name == TEXT("music_title") || Name == TEXT("music_title_new") || Name == TEXT("music_title_own") || Name == TEXT("car_hit") || Name == TEXT("car_wrecked") || FMapMusic::AllSurroundings().Contains(FName(*Name)) || Name == TEXT("ui_hop") || Name == TEXT("ui_click") || Name == TEXT("ui_pause") || Name == TEXT("ui_resume") || Name == TEXT("cart_wheel") || Name == TEXT("shopping_cart_squeak") || Name == TEXT("unlock_new") || URaceSound::Borrows(SoundMap, FName(*Name)) || Cell(CGroup) == TEXT("Drivers"))))) continue;
		if (!FGameData::bTripArms && Cell(CGroup).StartsWith(TEXT("Road Trip"))) continue; // rounds never meet those weapons
		if (!FMapMusic::IsFor(FName(*Name), SoundMap)) continue; // Bring gets it when somebody wants to hear it
		FSound S;
		const int32 N = FCString::Atoi(*Cell(CVersions));
		for (int32 v = 1; v <= FMath::Max(N, 1); ++v)
		{
			const FString File = N > 1 ? FString::Printf(TEXT("%s_%02d"), *Name, v) : Name;
			if (Known.Num() ? !Known.Contains(File) : !FPackageName::DoesPackageExist(TEXT("/Game/Art/Sound/") + File)) continue; // the table lists more than there is
			S.Files.Emplace(FString::Printf(TEXT("/Game/Art/Sound/%s.%s"), *File, *File));
		}
		S.Seconds = FCString::Atof(*Cell(CSeconds));
		S.bLoop = Cell(CLoop).ToBool(); S.bAlways = Cell(CAlways).ToBool();
		// The extra drum layer at the finish is synchronized to the race music.
		S.bMusic = Name.StartsWith(TEXT("music")) || Name == TEXT("race_final_loop");
		S.Most = FMath::Max(FCString::Atoi(*Cell(CMost)), 1);
		S.Gap = FCString::Atof(*Cell(CGap)) / 1000.f; S.Pitch = FCString::Atof(*Cell(CPitch)) / 100.f;
		S.bCrowd = Name.StartsWith(TEXT("surfer_")) || Name.StartsWith(TEXT("small_"));
		S.Group = FName(*Cell(CGroup)); S.GroupGap = FCString::Atof(*Cell(CGroupGap)) / 1000.f;
		if (S.GroupGap > 0.f) Groups.Add(S.Group, -100.0);
		if (S.Files.IsEmpty()) continue;
		// The music and what the car, the menus and the start of a round play come first. Only one of the drivers will talk, and UDriverVoice fetches whoever it is.
		if (Few) { if (Few->Contains(FName(*Name))) Paths.Append(S.Files); }
		else if (S.Group == "Drivers") {} else if (S.bLoop || S.bMusic || S.bAlways) { Paths.Insert(S.Files, 0); First += S.Files.Num(); } else Paths.Append(S.Files);
		All.Add(FName(*Name), MoveTemp(S));
	}
	VoicePool.Reset(); VoicePlays.Reset();
	if (bFast && Place && GEngine && GEngine->UseSound())
	{
		UWorld* SoundWorld = Place->GetWorld();
		if (SoundWorld && SoundWorld->bAllowAudioPlayback && !SoundWorld->IsNetMode(NM_DedicatedServer))
		{
			VoicePool.Reserve(MostVoices);
			for (int32 PoolIdx = 0; PoolIdx < MostVoices; ++PoolIdx)
			{
				UAudioComponent* Pooled = NewObject<UAudioComponent>(Place);
				Pooled->bAutoActivate = false;
				Pooled->bAutoDestroy = false;
				Pooled->bStopWhenOwnerDestroyed = true;
#if WITH_EDITORONLY_DATA
				Pooled->bVisualizeComponent = false;
#endif
				Pooled->RegisterComponentWithWorld(SoundWorld);
				VoicePool.Add(Pooled);
			}
		}
	}
	if (Paths.IsEmpty()) return;
	if (Few) { Coming = UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(Paths)); return; }
	if (!bRace && RoundPreload::How == RoundPreload::EHow::Round) { FRoundArt::Sounds(MoveTemp(Paths), First); return; }
	Coming = UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(Paths), FStreamableDelegate(), FStreamableManager::DefaultAsyncLoadPriority + 2);
	if (RoundPreload::How != RoundPreload::EHow::Round && Coming) Coming->WaitUntilComplete(); // as before: all of them before the first picture
}

void USoundBoard::OpenFor(AActor* InPlace, const TSet<FName>& These)
{
	Few = &These;
	Open(InPlace, false);
	Few = nullptr;
}

USoundWave* USoundBoard::LoadedFile(const FSound& S, int32 Index)
{
	if (USoundWave* Here = Cast<USoundWave>(S.Files[Index].ResolveObject())) return Here;
	USoundWave* Now = Cast<USoundWave>(S.Files[Index].TryLoad());
	if (Now) Keep.Add(Now);
	return Now;
}

USoundWave* USoundBoard::FileIfHere(const FSound& S, int32 Index)
{
	const FSoftObjectPath& File = S.Files[Index];
	if (USoundWave* Here = Cast<USoundWave>(File.ResolveObject()); Here && !Here->HasAnyFlags(RF_NeedLoad | RF_NeedPostLoad)) return Here;
	if (!Wanted.Contains(File)) Wanted.Add(File, UAssetManager::GetStreamableManager().RequestAsyncLoad(File, FStreamableDelegate(), FStreamableManager::AsyncLoadHighPriority));
	return nullptr;
}

void USoundBoard::EndRunAudio()
{
	if (Sample.IsValid()) Sample->Stop();
	Sample = nullptr;
	SampleName = NAME_None;
	for (int32 i = 0; i < 2; ++i)
	{
		if (UAudioComponent* C = Loops.FindRef(PlayingNear[i])) C->Stop();
		if (FSound* S = Find(PlayingNear[i])) S->Level = 0.f;
		PlayingNear[i] = NAME_None;
		WantedNear[i] = FNearbySound();
	}
	bBoostUsed = false;
	NextVoice = NextImpact = 0.;
	for (auto& Pair : All)
	{
		FSound& S = Pair.Value;
		const FName N = Pair.Key;
		if (!NextDetail.Contains(N) && S.Group != "Drivers" && N != "tide_rises" && N != "tide_falls" && N != "flood_rises" && N != "flood_slurps" && N != "jackpot" && N != "evolve") continue;
		for (const TWeakObjectPtr<UAudioComponent>& C : S.Now) if (C.IsValid()) C->Stop();
		S.Now.Reset();
		S.Started = -100.0;
	}
	NextDetail.Reset();
	if (double* LastDriver = Groups.Find("Drivers")) *LastDriver = -100.0;
}

void USoundBoard::Fetch(FName Name)
{
	if (const FSound* S = Find(Name)) for (int32 i = 0; i < S->Files.Num(); ++i) FileIfHere(*S, i);
}

bool USoundBoard::IsReady(FName Name)
{
	const FSound* S = Find(Name);
	if (!S) return false;
	for (int32 i = 0; i < S->Files.Num(); ++i) if (!FileIfHere(*S, i)) return false;
	const double Now = FSoundFile::Clock();
	const double* Talked = Groups.Find(S->Group);
	return Now - S->Started >= S->Gap && (!Talked || S->GroupGap <= 0.f || Now - *Talked >= (S->Group == "Drivers" ? DriverPause : S->GroupGap));
}

UAudioComponent* USoundBoard::AcquireVoice()
{
	if (!Place || !GEngine || !GEngine->UseSound()) return nullptr;
	UWorld* SoundWorld = Place->GetWorld();
	if (!SoundWorld || !SoundWorld->bAllowAudioPlayback || SoundWorld->IsNetMode(NM_DedicatedServer)) return nullptr;
	for (TObjectPtr<UAudioComponent>& Entry : VoicePool)
	{
		if (UAudioComponent* Comp = Entry.Get(); Comp && Comp->GetWorld() == SoundWorld && !Comp->IsPlaying() && !Comp->IsActive())
			return Comp;
	}
	if (VoicePool.Num() < MostVoices * 2)
	{
		UAudioComponent* Pooled = NewObject<UAudioComponent>(Place);
		Pooled->bAutoActivate = false;
		Pooled->bAutoDestroy = false;
		Pooled->bStopWhenOwnerDestroyed = true;
#if WITH_EDITORONLY_DATA
		Pooled->bVisualizeComponent = false;
#endif
		Pooled->RegisterComponentWithWorld(SoundWorld);
		VoicePool.Add(Pooled);
		return Pooled;
	}
	return nullptr;
}

USoundBoard::FSound* USoundBoard::Find(FName Name) { return All.Find(Name); }

bool USoundBoard::Bring(FName Name)
{
	if (All.Contains(Name)) return true;
	if (Missing.Contains(Name)) return false;
	const FString File = Name.ToString();
	if (!FPackageName::DoesPackageExist(TEXT("/Game/Art/Sound/") + File)) { Missing.Add(Name); return false; }
	// Only its place is noted here. The file comes in the background when Loop asks for it, so a new piece in the middle of a round holds up no picture.
	FSound S;
	S.Files.Emplace(FString::Printf(TEXT("/Game/Art/Sound/%s.%s"), *File, *File));
	S.bLoop = true; S.Most = 1; S.bMusic = File.StartsWith(TEXT("music")) || Name == "race_final_loop";
	All.Add(Name, MoveTemp(S));
	return true;
}

void USoundBoard::Surroundings(float Level, float Dt)
{
	FName Here = FMapMusic::Surroundings(PlaceName());
	if (!Bring(Here)) { Here = "beach_loop"; Bring(Here); } // not imported yet
	for (const FName& N : FMapMusic::AllSurroundings()) if (N == Here || Loops.Contains(N)) Loop(N, N == Here ? Level * FMapMusic::Volume : 0.f, Dt, 1.f);
}

void USoundBoard::Play(FName Event, const FVector* At, float Volume, float Pitch)
{
	if (FSpeedLab::bNoSounds) return;
#if defined(WB_HARNESS)
	if (Requested) Requested(Event);
#endif
	if (bOwnEnd && (Event == "Win" || Event == "Lose")) return;
	// A Road Trip has sounds of its own for some events, as long as they are there.
	if (Instead)
	{
		const FName Own = Instead(Event);
		const TArray<FCue>* Ours = Cues().Find(Own);
		if (Find(Ours && Ours->Num() ? (*Ours)[0].Sound : Own)) Event = Own;
	}
	const TArray<FCue>* List = Cues().Find(Event);
	if (!List)
	{
		if (bFast && Find(Event)) Start(Event, At, Volume, Pitch);
		else
		{
			// Cache FName -> (Base, Index) split so missing/plain event names never allocate FStrings per Play() call.
			static TMap<FName, TPair<FName, int32>> HashSplitCache;
			TPair<FName, int32>* Cached = HashSplitCache.Find(Event);
			if (!Cached)
			{
				FString Name = Event.ToString(), Which;
				if (Name.Split(TEXT("#"), &Name, &Which))
					Cached = &HashSplitCache.Add(Event, { FName(*Name), FMath::Max(FCString::Atoi(*Which) - 1, 0) });
				else
					Cached = &HashSplitCache.Add(Event, { NAME_None, -1 });
			}
			if (Cached->Value >= 0)
			{
				if (FSound* S = Find(Cached->Key)) S->Next = Cached->Value;
				Start(Cached->Key, At, Volume, Pitch);
			}
			else if (!bFast) Start(Event, At, Volume, Pitch);
		}
	}
	else
		for (const FCue& C : *List) if (C.Chance >= 1.f || FMath::FRand() < C.Chance) Start(C.Sound, At, Volume * C.Volume, C.Pitch * Pitch, C.Delay, C.From);
	if (Event == "UpgradeTop" || Event == "CannonFlood" || Event == "IceAge") DuckTime = Event == "UpgradeTop" ? 3.5f : 3.f;
	if (Event == "LootMerge") DuckTime = 4.f; else if (Event == "WhaleFlop") DuckTime = FMath::Max(DuckTime, 0.8f);
	if (Event == "PinballFire") BumperStep = 0;
	if (AFinds::IsBig(Event)) DuckTime = 3.f;
	static const TMap<FName, float> Quiet = { { "KickerTen", 3.f }, { "KickerGold", 1.5f }, { "GurgleMaelstrom", 4.f }, { "GurgleRoyal", 3.f }, { "GlareNoon", 4.f }, { "WhistlerHunk", 3.f }, { "MaxKeynote", 6.f }, { "TowersMerge", 3.f }, { "ToppsMatch", 4.f }, { "OuchSchool", 2.5f }, { "SubletHotel", 3.f }, { "NorbertRush", 3.f }, { "NorbertKnot", 2.f }, { "ClamDividend", 2.5f }, { "DecoyPremiere", 5.f }, { "DecoyDeath", 5.f }, { "jackpot", 3.f } }; // the music steps back this long
	if (const float* For = Quiet.Find(Event)) DuckTime = FMath::Max(DuckTime, *For);
}

void USoundBoard::Start(FName Name, const FVector* At, float Volume, float Pitch, float Delay, float From)
{
	FSound* S = Find(Name);
	if (!S || !IsValid(Place) || !GEngine || (!GEngine->UseSound() && !Heard)) return;
	// Surfers can still be swinging at towers while the score is up. Let the last hit ring out,
	// but don't call the player back to defend a tower after the round is over.
	if (bQuietResults && Round && Round->IsOver() &&
		(Name == "tower_alarm" || Name == "tower_hit" || Name == "breaker_smash" || Name == "carrier_attack" || Name.ToString().EndsWith(TEXT("_knocked")))) return;
	if (Delay > 0.f)
	{
		// Later, from the beginning. A sound that is stopped to wait is gone for good, because it cleans up after itself.
		const int32 RoundSerial = Round ? Round->Serial : -1;
		FTimerHandle T; TWeakObjectPtr<USoundBoard> Me = this; TOptional<FVector> Where; if (At) Where = *At;
		Place->GetWorld()->GetTimerManager().SetTimer(T, [Me, Name, Where, Volume, Pitch, From, RoundSerial]
		{
			if (Me.IsValid() && IsValid(Me->Place) && (!Me->Round || Me->Round->Serial == RoundSerial))
				Me->Start(Name, Where.IsSet() ? &Where.GetValue() : nullptr, Volume, Pitch, 0.f, From);
		}, Delay, false);
		return;
	}
	const double Now = FSoundFile::Clock();
	const float Ease = S->bCrowd ? CrowdEase : 0.f;
	if (Now - S->Started < S->Gap * (1.f + 2.5f * Ease)) return;
	Volume *= 1.f - .45f * Ease;
	if (Name == "surfer_bonk" || Name == "tough_hit")
	{
		// In a thick crowd they become one long rattle. A skipped one still counts, or the next would come a moment later instead.
		HitsNow = HitsNow * FMath::Exp(float(HitAt - Now)) + 1.f; HitAt = Now;
		if (HitsNow > 5.f && FMath::FRand() < ThinHits) { S->Started = Now; return; }
	}
	double* Talked = Groups.Find(S->Group);
	if (Talked && S->GroupGap > 0.f && Now - *Talked < (S->Group == "Drivers" ? DriverPause : S->GroupGap)) return;
	// In the building view the world is quiet.
	if (At && Round && Round->IsBuilding()) return;
	FVector Ear = FVector::ZeroVector;
	if (const APlayerController* PC = Place->GetWorld()->GetFirstPlayerController()) if (PC->PlayerCameraManager) Ear = PC->PlayerCameraManager->GetCameraLocation();
	const double Away = At ? FVector::Dist(*At, Ear) : 0.0;
	if (Away > 12000.0) return;

	const bool bPhoneAudio = FPhoneUnseen::SoundCull() && !S->bMusic && !Heard;
	const bool bDroppable = bPhoneAudio && IsDroppablePhoneSound(Name, S->Group, S->bAlways, S->bMusic, At, Away);
	const float MixGain = S->Group == "Drivers" ? EffectVolume : EffectVolume * FGameSettings::Live.Effects;
	const float EstGain = Volume * (At ? ApproxAtten(Away) : 1.f) * MixGain;
	if (bDroppable)
	{
		if (Away > double(FPhoneUnseen::SoundMaxDistM) * 100.0 || EstGain < FPhoneUnseen::SoundMinGain)
		{
			++FPhoneUnseen::StatSoundsDropped;
			return;
		}
	}

	S->Now.RemoveAll([](const TWeakObjectPtr<UAudioComponent>& C) { return !C.IsValid() || !C->IsPlaying(); });
	if (S->Now.Num() >= S->Most)
	{
		// Full: only a closer or more important one may take the place of the farthest.
		UAudioComponent* Out = nullptr; double Worst = S->bAlways ? -1.0 : Away + 800.0;
		for (const auto& C : S->Now) if (const double D = C->bAllowSpatialization ? FVector::Dist(C->GetComponentLocation(), Ear) : 0.0; D > Worst) { Worst = D; Out = C.Get(); }
		if (!Out) return;
		if (bDroppable) Out->Stop();
		else Out->FadeOut(0.03f, 0.f);
	}
	// Sounds that are over don't count, whichever list they are in.
	Voices.RemoveAll([](const FVoice& V) { return !V.Sound.IsValid() || !V.Sound->IsPlaying(); });
	if (bPhoneAudio)
	{
		const int32 HardCap = FMath::Clamp(FPhoneUnseen::MaxVoices, 8, MostVoices);
		// Drop quiet small-crowd / far-tower sounds masked by an already busy mix.
		if (bDroppable && Voices.Num() >= HardCap / 2 && EstGain < 0.08f)
		{
			++FPhoneUnseen::StatSoundsDropped;
			return;
		}
		if (Voices.Num() >= HardCap)
		{
			// Protected sounds (engine, boost, tyres, countdown, alarms, bosses, drivers, player actions) are never
			// dropped or stolen. They may steal a low-priority stealable voice, or exceed the soft cap up to MostVoices.
			int32 WorstIdx = INDEX_NONE;
			float WorstScore = bDroppable ? (EstGain - 0.01f) : FLT_MAX;
			for (int32 vi = 0; vi < Voices.Num(); ++vi)
			{
				if (!Voices[vi].bStealable) continue;
				UAudioComponent* Comp = Voices[vi].Sound.Get();
				if (!Comp) continue;
				const float CompAtten = Comp->bAllowSpatialization ? ApproxAtten(FVector::Dist(Comp->GetComponentLocation(), Ear)) : 1.f;
				const float Score = Comp->VolumeMultiplier * CompAtten;
				if (Score < WorstScore) { WorstScore = Score; WorstIdx = vi; }
			}
			if (WorstIdx != INDEX_NONE)
			{
				Voices[WorstIdx].Sound->Stop();
				Voices.RemoveAtSwap(WorstIdx, EAllowShrinking::No);
			}
			else if (bDroppable)
			{
				++FPhoneUnseen::StatSoundsDropped;
				return;
			}
		}
	}
	else if (Voices.Num() >= MostVoices && !S->bAlways && Away > 2500.0) return;

	if (Mix && !Mix(Name, S->Group, At, Volume)) return;

	int32 Pick = FMath::RandHelper(S->Files.Num());
	if (Name == "xp_small" && Mix) Pick = 0; // a trip plays a tune with it, see ARoadTrip::HearStar
	else if (Name == "xp_small")
	{
		// A row of pickups climbs a little scale.
		XpStep = Now - XpAt < 0.6 ? FMath::Min(XpStep + 1, S->Files.Num() - 1) : 0;
		XpAt = Now; Pick = XpStep;
	}
	else if (Name == "foamparty_goes")
	{
		// One patch after the other, and every one a step higher.
		FoamStep = Now - FoamAt < 0.6 ? FMath::Min(FoamStep + 1, S->Files.Num() - 1) : 0;
		FoamAt = Now; Pick = FoamStep;
	}
	else if (const int32* Step = FSoundStep::Now.Find(Name)) Pick = FMath::Clamp(*Step - 1, 0, S->Files.Num() - 1); // the weapon says how high
	else if (Name == "pinball_bumper") Pick = FMath::Min(BumperStep++, S->Files.Num() - 1); // the bells climb with every hit
	else if (Name == "ramp_score") Pick = FMath::Clamp(FKicker::Flips - 1, 0, S->Files.Num() - 1); // one flip, two, three, more
	else if (Name == "scoop_shrinks") Pick = FMath::Min(S->Last == 0 ? 1 : 0, S->Files.Num() - 1); // half eaten, then nearly gone
	else if (S->Next >= 0) { Pick = S->Next % S->Files.Num(); S->Next = -1; }
	else if (Pick == S->Last) Pick = (Pick + 1) % S->Files.Num();
	if (const int32 Step = AFinds::StepOf(Name); Step >= 0) Pick = FMath::Min(Step, S->Files.Num() - 1);
	S->Last = Pick; S->Started = Now;
	if (Talked)
	{
		// One at a time: whoever cries out doesn't finish the sentence.
		*Talked = Now;
		for (const FVoice& V : Voices) if (V.Group == S->Group && V.Sound.IsValid()) V.Sound->FadeOut(0.05f, 0.f);
	}
	const float Tone = Pitch * (1.f + FMath::FRandRange(-S->Pitch, S->Pitch));
	for (const FTrim& T : Trims()) if (T.Sound == Name) Volume *= FMath::Pow(10.f, T.Now / 20.f);
	if (Heard) Heard(S->Files[Pick].GetAssetName(), At, Volume, Tone);
	if (!GEngine->UseSound()) return;
	if (USoundWave* Wave = FileIfHere(*S, Pick)) { Voice(Name, Wave, At, Volume, Tone, From, bDroppable); return; }
	// In the first seconds of a level it may still be on its way. Then it starts as soon as it's here, unless its moment is over. Music goes on from where it would be by then.
	const TSharedPtr<FStreamableHandle> Way = Wanted.FindRef(S->Files[Pick]);
	if (!Way || !Way->IsLoadingInProgress()) return;
	TOptional<FVector> Where; if (At) Where = *At;
	const FSoftObjectPath File = S->Files[Pick]; const bool bTune = S->bMusic;
	const int32 RoundSerial = Round ? Round->Serial : -1;
	Way->BindCompleteDelegate(FStreamableDelegate::CreateWeakLambda(this, [this, Name, File, Where, Volume, Tone, From, Now, bTune, RoundSerial, bDroppable]
	{
		const float Since = float(FSoundFile::Clock() - Now);
		USoundWave* Come = Cast<USoundWave>(File.ResolveObject());
		if (Come && IsValid(Place) && (!Round || Round->Serial == RoundSerial) && Since < (bTune ? 2.f : .4f))
			Voice(Name, Come, Where.IsSet() ? &Where.GetValue() : nullptr, Volume, Tone, bTune ? From + Since : From, bDroppable);
	}));
}

void USoundBoard::Voice(FName Name, USoundWave* Wave, const FVector* At, float Volume, float Tone, float From, bool bStealable)
{
	FSound* S = Find(Name);
	if (!S) return;
	const bool bIsMusic = bFast ? S->bMusic : Name.ToString().StartsWith(TEXT("music"));
	// A driver's lines come with the volume of their own slider.
	const float TargetVol = Volume * (bIsMusic && !At ? MusicVolume * FGameSettings::Live.Music * FPhoneApp::MusicScale() : S->Group == "Drivers" ? EffectVolume : EffectVolume * FGameSettings::Live.Effects);
	UAudioComponent* C = nullptr;
	if (bFast)
	{
		if (UAudioComponent* Pooled = AcquireVoice())
		{
			// It may still be on the list of the sound it played last. There it would count as one of that sound's voices, and be faded out as one of them.
			if (const FName* Was = VoicePlays.Find(Pooled)) if (FSound* Old = Find(*Was)) Old->Now.RemoveAll([Pooled](const TWeakObjectPtr<UAudioComponent>& V) { return V.Get() == Pooled; });
			// The same for the list of all voices. Play() clears it of finished ones first, but a sound that arrives late comes here directly, and then this voice would still belong to its old group and fall silent when somebody of that group speaks.
			Voices.RemoveAll([Pooled](const FVoice& V) { return V.Sound.Get() == Pooled; });
			VoicePlays.Add(Pooled, Name);
			Pooled->SetSound(Wave);
			Pooled->bAllowSpatialization = At != nullptr;
			Pooled->AttenuationSettings = At ? Far.Get() : nullptr;
			Pooled->bIsUISound = !At;
			if (At) Pooled->SetWorldLocationAndRotation(*At, FRotator::ZeroRotator);
			Pooled->SetVolumeMultiplier(TargetVol);
			Pooled->SetPitchMultiplier(Tone);
			Pooled->SubtitlePriority = Wave->GetSubtitlePriority();
			Pooled->Play(From);
			C = Pooled;
		}
	}
	if (!C)
	{
		// On phone, never drop protected sounds; only skip pool-overflow spawns for droppable crowd / far-tower sounds.
		if (FPhoneUnseen::SoundCull() && bFast && bStealable)
		{
			++FPhoneUnseen::StatSoundsDropped;
			return;
		}
		C = At ? UGameplayStatics::SpawnSoundAtLocation(Place, Wave, *At, FRotator::ZeroRotator, TargetVol, Tone, From, Far)
			: UGameplayStatics::SpawnSound2D(Place, Wave, TargetVol, Tone, From, nullptr, false, true);
		if (!C) return;
		C->bIsUISound = !At; // these keep playing while the game is paused for building
	}
	if (const float Back = Name == "cannon_flood" ? LongWaves : Name == "fan_category6" ? LongWaves * .67f : 0.f; Back != 0.f) C->AdjustVolume(1.5f, FMath::Pow(10.f, Back / 20.f));
	S->Now.Add(C);
	Voices.Add({ C, S->Group, bStealable });
}

UAudioComponent* USoundBoard::LoopVoice(const FSound& S, USoundWave* Wave)
{
	const float Volume = S.Level * (S.bMusic ? MusicVolume * FGameSettings::Live.Music * FPhoneApp::MusicScale() : EffectVolume * FGameSettings::Live.Effects);
	if (!S.bMusic) return UGameplayStatics::SpawnSound2D(Place, Wave, Volume, 1.f, 0.f, nullptr, false, false);
	// The layers of a song only fit while they run side by side. Unreal plays 32 sounds at once and drops the quietest first, and that's always a layer that waits for its turn.
	// It then came back from the beginning of the song, seconds beside the others. So music is never dropped.
	Wave->VirtualizationMode = EVirtualizationMode::PlayWhenSilent;
	UAudioComponent* C = UGameplayStatics::CreateSound2D(Place, Wave, Volume, 1.f, 0.f, nullptr, false, false);
	if (!C) return nullptr;
	C->bAlwaysPlay = true;
	C->bIsUISound = true;
	C->Play();
	return C;
}

void USoundBoard::Loop(FName Name, float Want, float Dt, float Rate, const FVector* At, float Tone)
{
	FSound* S = Find(Name);
	if (!S) return;
	S->Level = FMath::FInterpConstantTo(S->Level, Want, Dt, Rate);
	// Music keeps time at zero. A muted effect can stop and restart at the current level.
	const float Gain = S->bMusic ? MusicVolume * FGameSettings::Live.Music * FPhoneApp::MusicScale() : EffectVolume * FGameSettings::Live.Effects;
	if (!S->bMusic && Gain <= 0.f)
	{
		if (const TObjectPtr<UAudioComponent>* C = Loops.Find(Name); C && *C && (*C)->IsPlaying()) (*C)->Stop();
		S->LastVol = -1.f;
		return;
	}
	// Moving loops reuse the same component as their source changes.
	if (At && S->Level > 0.f)
	{
		if (!GEngine || !GEngine->UseSound()) return;
		TObjectPtr<UAudioComponent>& C = Loops.FindOrAdd(Name);
		if (!C)
		{
			USoundWave* Wave = FileIfHere(*S, 0);
			if (!Wave) return;
			Wave->bLooping = true;
			C = UGameplayStatics::SpawnSoundAtLocation(Place, Wave, *At, FRotator::ZeroRotator, .001f, Tone, 0.f, Far, nullptr, false);
			S->LastTone = Tone;
			if (!C) return;
		}
		if (!C->GetComponentLocation().Equals(*At, 1.)) C->SetWorldLocation(*At);
		if (!FMath::IsNearlyEqual(S->LastTone, Tone)) { C->SetPitchMultiplier(Tone); S->LastTone = Tone; }
	}
	if (bFast)
	{
		if (!GEngine || !GEngine->UseSound()) return;
		if (S->Level <= 0.f)
		{
			if (TObjectPtr<UAudioComponent>* Found = Loops.Find(Name); Found && *Found)
			{
				if ((*Found)->IsPlaying()) { (*Found)->Stop(); S->LastVol = 0.f; }
			}
			return;
		}
		TObjectPtr<UAudioComponent>& C = Loops.FindOrAdd(Name);
		if (!C)
		{
			USoundWave* Wave = FileIfHere(*S, 0);
			if (!Wave) return;
			Wave->bLooping = true;
			C = LoopVoice(*S, Wave);
			if (!C) return;
			C->bIsUISound = true;
			S->LastVol = -1.f;
		}
		if (!C->IsPlaying()) { C->Play(); S->LastVol = -1.f; }
		static const FName WheelieLoop(TEXT("wheelie_loop"));
		if (Name == WheelieLoop && Round->Trick.IsOn()) C->SetPitchMultiplier(1.f + .12f * (1.f - Round->Trick.Charge())); // climbs until he has to come down
		const float TargetVol = S->Level * Gain;
		if ((TargetVol == 0.f) != (S->LastVol == 0.f) || FMath::Abs(TargetVol - S->LastVol) > 0.0005f) { C->SetVolumeMultiplier(TargetVol); S->LastVol = TargetVol; }
		return;
	}
	TObjectPtr<UAudioComponent>& C = Loops.FindOrAdd(Name);
	if (!C)
	{
		if (S->Level <= 0.f) return;
		USoundWave* Wave = FileIfHere(*S, 0);
		if (!Wave) return;
		Wave->bLooping = true;
		C = LoopVoice(*S, Wave);
		if (!C) return;
		C->bIsUISound = true;
	}
	S->LastVol = -1.f;
	if (S->Level > 0.f && !C->IsPlaying()) C->Play();
	if (Name == "wheelie_loop" && Round->Trick.IsOn()) C->SetPitchMultiplier(1.f + .12f * (1.f - Round->Trick.Charge()));
	if (S->Level <= 0.f) { if (C->IsPlaying()) C->Stop(); }
	else C->SetVolumeMultiplier(S->Level * Gain);
}

void USoundBoard::Follow(float Dt)
{
	if (FSpeedLab::bNoSounds) return;
	if (!Round || !Round->Crowd()) return;
	AuditionTick();
	const bool bQuietSound = FPhoneSleep::MenuSleep() && (Round->IsBuilding() || Round->GetWorld()->IsPaused() || Round->Mood >= 2);
	const float SoundStep = bQuietSound ? 0.2f : FPhoneSleep::SoundStep();
	if (SoundStep > 0.f && !Sample.IsValid())
	{
		FollowSleepAccum += Dt;
		if (FollowSleepAccum < SoundStep) return;
		Dt = FollowSleepAccum;
		FollowSleepAccum = 0.f;
	}
	else
	{
		FollowSleepAccum = 0.f;
	}
	FollowNearby(Dt, !Round->IsOver() && !Round->IsBuilding() && !Round->GetWorld()->IsPaused() && Round->GetPhase() == ERoundPhase::Fighting);
	if (All.IsEmpty()) return;
	const bool bBuild = Round->IsBuilding();
	int32 Near = 0;
	if (bFast)
	{
		CrowdScanTimer -= Dt;
		if (CrowdScanTimer <= 0.f)
		{
			CrowdScanTimer = 0.1f;
			CachedNearCar = 0;
			CachedWildNear = 0;
			if (Round->Car())
			{
				const FVector C = Round->Car()->GetActorLocation();
				const FVector2f T = Round->Map().Tank;
				constexpr double CarR2 = 6000.0 * 6000.0;
				constexpr double WildCarR2 = 4500.0 * 4500.0;
				constexpr float WildTankR2 = 4500.f * 4500.f;
				for (const FSurfer& S : Round->Crowd()->Surfers)
				{
					if (S.bDead) continue;
					const double DC2 = FVector::DistSquared2D(S.Pos, C);
					if (DC2 < CarR2) ++CachedNearCar;
					if (DC2 < WildCarR2 || FVector2f::DistSquared(FVector2f((float)S.Pos.X, (float)S.Pos.Y), T) < WildTankR2) ++CachedWildNear;
				}
			}
		}
		Near = CachedNearCar;
	}
	else if (Round->Car())
	{
		const FVector C = Round->Car()->GetActorLocation();
		for (const FSurfer& S : Round->Crowd()->Surfers) Near += !S.bDead && FVector::DistSquared2D(S.Pos, C) < FMath::Square(6000.0);
	}
	static const FName CrowdFar(TEXT("crowd_far")), CrowdBig(TEXT("crowd_big")), CarCritical(TEXT("car_critical")), CarCritLoop(TEXT("car_critical_loop")), TankAlarmLoop(TEXT("tank_alarm_loop"));
	const bool bStill = Round->GetWorld()->IsPaused();
	const bool bLive = !Round->IsOver() && !bBuild && !bStill;
	const float Bed = 1.f - .6f * CrowdEase; // only a Road Trip turns a dense crowd down
	Loop(CrowdFar, bLive ? Bed * FMath::Clamp((Near - 5) / 35.f, 0.f, 1.f) : 0.f, Dt, 1.f);
	Loop(CrowdBig, bLive ? Bed * FMath::Clamp((Near - 40) / 110.f, 0.f, 1.f) : 0.f, Dt, 1.f);
	Surroundings(1.f, Dt);
	const bool bWeakCar = !Round->IsOver() && Round->CarHealth() <= Round->CarMax() * .3f;
	const bool bLow = bLive && bWeakCar;
	if (bLow && !bCrit) Start(CarCritical, nullptr, 1.f);
	bCrit = bWeakCar;
	Loop(CarCritLoop, bLow ? 1.f : 0.f, Dt);
	float Alarm = 0.f;
	if (bLive && Round->GetPhase() == ERoundPhase::Fighting && Round->TankLook() == 2)
	{
		const FSound* Call = Find(TankAlarmLoop);
		Alarm = Call && Round->Crowd()->Clock() - Round->News.TankLookChanged < Call->Seconds ? TankCall : TankRepeat;
	}
	Loop(TankAlarmLoop, Alarm, Dt);
	// Weapons and the closest chest say what should hum. The world is quiet while it stands still.
	if (Round->Arms()) for (const TPair<FName, float>& L : Round->Arms()->Loops) Loop(L.Key, bStill || Round->IsOver() ? 0.f : L.Value, Dt, 5.f);
	if (Round->Items()) for (const TPair<FName, float>& L : Round->Items()->Loops) Loop(L.Key, bStill || Round->IsOver() ? 0.f : L.Value, Dt, 5.f);
	const bool bFights = bLive && !bStill && Round->GetPhase() == ERoundPhase::Fighting;
	for (const TPair<FName, float>& L : Round->Crowd()->Hums) if (const float* E = Extra.Find(L.Key); !E || *E < L.Value) Loop(L.Key, bFights ? L.Value : 0.f, Dt, 4.f);
	for (const TPair<FName, float>& L : Extra) if (const float* H = bFights ? Round->Crowd()->Hums.Find(L.Key) : nullptr; !H || *H <= L.Value) Loop(L.Key, bStill ? 0.f : L.Value, Dt, 2.f);
	Music(Dt);
}

void USoundBoard::Music(float Dt)
{
	DuckTime = FMath::Max(DuckTime - Dt, 0.f);
	const float Duck = AFinds::bHush ? 0.f : Hush * (Round->IsPicking() ? .4f : DuckTime > 0.f ? .55f : 1.f);
	const bool bFight = Round->GetPhase() == ERoundPhase::Fighting;
	const double Now = Round->Crowd()->Clock(), Since = Now - Round->News.WaveStarted;
	float Wild = Now - Round->News.TankHit < 5.0 ? .3f : 0.f;
	if (Round->Car())
	{
		if (bFast) Wild += CachedWildNear / 100.f;
		else
		{
			const FVector C = Round->Car()->GetActorLocation(); const FVector2f T = Round->Map().Tank; int32 N = 0;
			for (const FSurfer& S : Round->Crowd()->Surfers) N += !S.bDead && (FVector::DistSquared2D(S.Pos, C) < FMath::Square(4500.0) || FVector2f::DistSquared(FVector2f(S.Pos.X, S.Pos.Y), T) < FMath::Square(4500.f));
			Wild += N / 100.f;
		}
	}
	const float From[4] = { 0.f, .15f, .4f, .75f };
	const bool bRush = Round->Wave() == Round->WaveCount() && Round->WaveInfo() && Round->WaveInfo()->Rush() && Since > Round->WaveInfo()->Rush()->StartSecond;
	// Every wave may bring another piece. Its five layers start together from the beginning, and nobody hears the change, because a wave opens without music.
	const bool bTravels = !Round->SoundPlace().IsNone(); // from land to land without a pause, so one song has to fade into the next
	const FName Home = bTravels ? Round->SoundPlace() : Round->MapName();
	if (bTravels && Now - Round->News.CarHit < 4.0) Wild += .3f; // there is no tank to worry about, only the car
	const int32 Asked = Round->Song() != INDEX_NONE ? Round->Song() : FMapMusic::PieceFor(Home, Round->SongTurn(), !bTravels && Round->Wave() == Round->WaveCount());
	if (Piece < 0 || (Asked != Piece && (PieceSince != Round->News.WaveStarted || Asked != PieceAsked)))
	{
		const int32 Previous = Piece;
		Piece = Asked;
		const auto Has = [this](int32 P) { bool b = true; for (int32 i = 0; i < FMapMusic::Layers; ++i) b &= Bring(FMapMusic::Layer(P, i)); return b; };
		const bool bHas = Has(Asked);
		for (int32 Try = 0; !Has(Piece) && Try < 4; ++Try) Piece = FMapMusic::Instead(Home, Piece); // not imported yet. A new song has the map's earlier piece behind it, and that one the borrowed one
		// The PC's tests read this line, so they can tell that every map plays its own music. The end of a layer's name is cut off: music_ship_b_1_groove is music_ship_b.
		const auto Called = [](int32 P) { return FMapMusic::Layer(P, 0).ToString().LeftChop(9); };
		UE_LOG(LogTemp, Display, TEXT("Battle music: %s, wave %d: %s%s"), *Home.ToString(), Round->Wave(), *Called(Piece), bHas ? TEXT("") : *FString::Printf(TEXT(" instead of %s, which isn't imported"), *Called(Asked)));
		if (Previous >= 0 && Previous != Piece)
		{
			if (bTravels) SongSince = Now;
			for (int32 i = 0; i < FMapMusic::Layers; ++i)
			{
				const FName Old = FMapMusic::Layer(Previous, i);
				if (Loops.Contains(Old)) FadingLayers.AddUnique(Old);
				// F1 can bring a piece back before it has finished fading.
				FadingLayers.Remove(FMapMusic::Layer(Piece, i));
			}
		}
	}
	PieceAsked = Asked; PieceSince = Round->News.WaveStarted;
	for (int32 i = FadingLayers.Num() - 1; i >= 0; --i)
	{
		const FName Layer = FadingLayers[i];
		Loop(Layer, 0.f, Dt, bTravels ? .5f : 8.f);
		if (const FSound* S = Find(Layer); !S || S->Level <= 0.f) FadingLayers.RemoveAtSwap(i, 1, EAllowShrinking::No);
	}
	// The five layers run side by side, so none of them starts before all are here, and none stops before the round is over. One that isn't wanted is only too quiet to hear.
	bool bLayers = true;
	if (GEngine && GEngine->UseSound()) for (int32 i = 0; i < FMapMusic::Layers; ++i) if (const FName L = FMapMusic::Layer(Piece, i); !Loops.FindRef(L)) if (const FSound* S = Find(L)) bLayers &= FileIfHere(*S, 0) != nullptr;
	const bool bBoss = (Round->Crowd()->Boss() || bBossEarly) && !Round->IsOver();
	const auto Ducked = [Duck](float Level) { return Level > 0.f ? FMath::Max(Level * Duck, .0001f) : 0.f; };
	for (int32 i = 0; i < 4; ++i)
	{
		const bool bOpen = bFight && Since > 2.05 && (i == 0 || bRush || Wild >= From[i] || (bBoss && i < 3)); // a boss never comes to a half empty stage
		if (bOpen) LayerOpened[i] = Now;
		// A new round starts its clock at 0 again. A time from the round before then lies ahead and doesn't count.
		const bool bHeld = bFight && (bOpen || (LayerOpened[i] > 0.0 && Now >= LayerOpened[i] && Now - LayerOpened[i] < 12.0 && LayerOpened[i] > Round->News.WaveStarted));
		const float Level = Round->IsOver() || Round->Mood == 2 ? 0.f : Round->IsBuilding() || Round->Mood || bRests ? 0.001f : bHeld ? 1.f : 0.001f;
		if (bLayers) Loop(FMapMusic::Layer(Piece, i), Ducked(Level), Dt, Round->IsOver() ? 4.f : Round->IsBuilding() || bRests ? 1.7f : bHeld ? (bTravels && Now - SongSince < 3.0 ? .5f : 8.f) : .33f);
	}
	const FName BuildMusic = Round->CalmTune();
	if (BuildMusic != "music_build") Bring(BuildMusic);
	// The boss's layer runs along from the start like the others. It used to begin when the boss came, in the middle of the others' song.
	if (bLayers) Loop(FMapMusic::Layer(Piece, 4), Ducked(bBoss ? (Round->IsBuilding() || bRests ? .001f : 1.f) : Round->IsOver() || Round->Mood == 2 ? 0.f : .001f), Dt, 1.5f);
	// The calm tune plays while building and between waves, once the all clear has rung out. When the next wave comes by itself, only before the first one: two seconds of it would be silly.
	const bool bRest = Round->GetPhase() == ERoundPhase::Ready && !(FNonstop::Runs(*Round) && Round->Nonstop.Left() < 8.f);
	const bool bCalm = bRests || Round->Mood == 1 || (Round->Mood == 0 && (Round->IsBuilding() || (bRest && Now - Round->News.WaveCleared > 3.0)));
	// The start of a round is three seconds of that same tune, so it begins right after.
	const bool bOpening = Round->GetWorld()->GetRealTimeSeconds() - Round->News.Began < 3.0;
	Loop(BuildMusic, bCalm && !bOpening ? Duck : 0.f, Dt, 1.7f);
}
