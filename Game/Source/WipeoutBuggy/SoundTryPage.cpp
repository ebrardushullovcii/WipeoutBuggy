// F1 lines to hear single sounds right now, for the ones that are hard to come by while playing.
#include "SoundBoard.h"
#include "RoundGame.h"
#include "TowerTry.h"
#include "TunePanel.h"

namespace SoundTry
{
	struct FOne { const TCHAR* Label; FName Sound; };
	static const TArray<FOne>& Rare()
	{
		static const TArray<FOne> All = {
			{ TEXT("A weapon evolves"), "evolve" }, { TEXT("Pinball: jackpot"), "jackpot" },
			{ TEXT("Coast: the tide rises"), "tide_rises" }, { TEXT("Coast: the tide falls"), "tide_falls" },
			{ TEXT("Redwater: the flood comes"), "flood_rises" }, { TEXT("Redwater: the flood drains"), "flood_slurps" } };
		return All;
	}
	static int32 Which = 0;

	static void Listen(FTunePage& P, UTunePanel* Me, const TCHAR* Label, FName Key, const TArray<FName>& Families, int32& Choice)
	{
		P.Choice(Label, Key, [&Families]
		{
			TArray<FString> Options;
			for (FName Sound : Families) Options.Add(Sound.ToString().Replace(TEXT("_"), TEXT(" ")));
			return Options;
		}, [&Choice] { return Choice; }, [&Choice](int32 I) { Choice = I; }).Starts(0)
			.OnEnter([Me, &Families, &Choice]
			{
				const ARoundGame* R = TowerTry::Round(Me->World());
				if (R && R->GetSounds() && Families.IsValidIndex(Choice) && !R->GetSounds()->Audition(Families[Choice]))
					Me->Say(TEXT("This one isn't imported yet"));
			});
	}

	static FTunePageMaker Lines(TEXT("Sound"), 52, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Switch(TEXT("Extra tower, enemy and car sounds"), "GameplaySounds", [] { return USoundBoard::bDetails; }, [](bool b) { USoundBoard::bDetails = b; }).Starts(1);
		static const TArray<FName> Towers = {
			"cannon_beam_start", "cannon_beam_loop", "cannon_beam_end", "fan_blades_loop", "fan_tornado_loop", "fan_jump", "fan_circus_loop",
			"bolt_jump", "bolt_wet", "bolt_stun", "bolt_idle_loop", "bolt_cloud_loop", "bolt_battery_loop", "tower_down_loop", "lullaby_snore_loop" };
		static const TArray<FName> Crowd = {
			"kite_fly_loop", "kite_voice", "goose_run_loop", "carrier_walk_loop", "small_run_loop", "tiny_stunned_loop", "van_drive_loop",
			"breaker_step", "breaker_growl", "surfer_voice_icecream", "leader_loop", "leader_beaten", "leader_chest", "tough_hit", "tough_off_small",
			"chain_link", "chain_cancan_loop", "chain_weak", "chain_close", "chain_look_up", "chain_torn" };
		static const TArray<FName> Specials = {
			"lullaby_bonk", "melon_aims", "hitch_ride_loop", "twins_loop", "twins_attack", "twins_hug", "comber_loop", "comber_flees_loop",
			"sneak_loop", "builder_loop", "builder_swats", "builder_down", "balloon_loop", "tire_loop" };
		static const TArray<FName> Car = {
			"boost_full", "trick_ready", "flop_falls", "flop_lands", "flop_judges", "flop_judges_leave", "crowdsurf_up", "crowdsurf_loop",
			"crowdsurf_down", "bouncer_no", "flamingo_peck", "flamingo_pump" };
		static const TArray<FName> Water = {
			"tide_score", "barry_puffs", "flood_wobbles", "flood_plip", "regatta_wakes", "regatta_starts", "regatta_loop",
			"regatta_knocks", "regatta_head", "regatta_chest", "regatta_jump", "flood_hiccup" };
		static int32 T = 0, C = 0, S = 0, B = 0, W = 0;
		Listen(P, Me, TEXT("Hear a tower (Enter)"), "HearTower", Towers, T);
		Listen(P, Me, TEXT("Hear the crowd or a boss (Enter)"), "HearCrowd", Crowd, C);
		Listen(P, Me, TEXT("Hear a special enemy (Enter)"), "HearSpecial", Specials, S);
		Listen(P, Me, TEXT("Hear the car or a weapon (Enter)"), "HearCar", Car, B);
		Listen(P, Me, TEXT("Hear a water show (Enter)"), "HearWater", Water, W);
		P.Choice(TEXT("Hear a rare sound now (Enter)"), NAME_None, [] { TArray<FString> Names; for (const FOne& O : Rare()) Names.Add(O.Label); return Names; }, [] { return Which; }, [](int32 I) { Which = I; }).Starts(0)
			.OnEnter([Me]
			{
				ARoundGame* R = TowerTry::Round(Me->World());
				if (!R || !Rare().IsValidIndex(Which)) return;
				const FName Sound = Rare()[Which].Sound;
				if (!R->GetSounds() || !R->GetSounds()->Audition(Sound)) Me->Say(TEXT("This one isn't imported yet"));
			});
	}, [](UWorld* W) { return TowerTry::Round(W) != nullptr; });
}
