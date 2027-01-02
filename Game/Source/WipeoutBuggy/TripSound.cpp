// What has to be heard on a Road Trip: bosses above all, then what the car wins or loses. Hundreds of surfers and up to twelve weapons stay underneath.
#include "TripSound.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "RoadTrip.h"
#include "SoundBoard.h"
#include "TripFoes.h"
#include "TunePanel.h"

namespace
{
	/** The same sounds as in the rounds, so whoever knows a boss knows who comes. */
	struct FBossVoice { const TCHAR* Boss; const TCHAR* Comes; const TCHAR* Charges; const TCHAR* Angry; };
	const FBossVoice Voices[] = {
		{ TEXT("SurfVan"), TEXT("van_entrance"), TEXT("monster_truck_boost_start"), TEXT("TripVanAngry") },
		{ TEXT("SharkRider"), TEXT("shark_rider_entrance"), TEXT("shark_rider_rise"), TEXT("shark_rider_hurt") },
		{ TEXT("BoardGiant"), TEXT("tiny_entrance"), TEXT("breaker_growl"), TEXT("tiny_hurt") },
		{ TEXT("KiteCaptain"), TEXT("kite_captain_entrance"), TEXT("kite_attack"), TEXT("kite_captain_up") },
		{ TEXT("LordThermidor"), TEXT("thermidor_entrance"), TEXT("thermidor_slide"), TEXT("thermidor_attack") },
		{ TEXT("BigBrenda"), TEXT("brenda_entrance"), TEXT("brenda_crow"), TEXT("brenda_attack") },
		{ TEXT("ExcessBaggage"), TEXT("baggage_entrance"), TEXT("baggage_growl"), TEXT("baggage_attack") },
		{ TEXT("CuckooKlaus"), TEXT("klaus_entrance"), TEXT("klaus_breath"), TEXT("klaus_cuckoo") },
		{ TEXT("PlanetGouda"), TEXT("gouda_entrance"), TEXT("gouda_inhale"), TEXT("gouda_burp") },
		{ TEXT("RiggedRita"), TEXT("trip_rita_comes"), TEXT("trip_rita_runs"), TEXT("trip_rita_tilt") },
		{ TEXT("RedLightFred"), TEXT("trip_fred_comes"), TEXT("trip_fred_runs"), TEXT("trip_fred_blinks") },
		{ TEXT("Lefty"), TEXT("trip_lefty_comes"), TEXT("trip_lefty_leaps"), TEXT("trip_lefty_hole") },
		{ TEXT("SurferKing"), TEXT("king_entrance"), TEXT("king_attack"), TEXT("king_tantrum") } };
	const FBossVoice* VoiceOf(FName Boss) { for (const FBossVoice& V : Voices) if (Boss == V.Boss) return &V; return nullptr; }

	/** Whatever belongs to the many: it may be left out, and it steps back. Everything else that is heard without a place, or is named below, comes through. */
	bool OfTheMany(const FString& Name)
	{
		for (const TCHAR* Of : { TEXT("surfer_"), TEXT("small_"), TEXT("tough_"), TEXT("flop_"), TEXT("xp_small"), TEXT("sneak_"), TEXT("kite_hit"), TEXT("goose_"), TEXT("carrier_"), TEXT("loot_idle"), TEXT("trip_coin") }) if (Name.StartsWith(Of)) return true;
		return false;
	}
	/** They happen somewhere, and still everybody has to hear them. */
	const TSet<FName>& Always()
	{
		static const TSet<FName> All = []
		{
			TSet<FName> S = { "car_hit", "car_wrecked", "car_critical", "chest_gone", "chest_appear", "trip_chest_calls", "leader_chest", "king_wave", "kite_captain_switch", "shark_rider_dive", "shark_rider_rise",
				"thermidor_bell", "klaus_bonk", "van_ram_hit", "strike_sign", "klaus_lifts_boot", "bomber_launch", "klaus_door", "leader_command", "van_doors_open", "king_fanfare", "baggage_lid", "shark_rider_bite", "brenda_flap",
				"gouda_swing", "thermidor_snip", "baggage_spins", "klaus_pendulum", "gouda_ring", "king_plug", "breaker_smash", "strike_lane", "decoy_punch", "drop_drops", "dragster_boost_start", "rubber_deflate", "van_breakdown",
				"trip_rita_falls", "trip_fred_falls", "trip_fred_red", "trip_lefty_falls", "trip_lefty_snap", "trip_kite_gust", "trip_kite_hook", "trip_kite_hooked", "trip_claw_hunts", "trip_claw_drops", "trip_claw_lands", "trip_claw_bear",
				"trip_charge", "trip_tough", "gull_dive", "klaus_breath" };
			for (const FBossVoice& V : Voices) for (const TCHAR* Of : { V.Comes, V.Charges, V.Angry }) S.Add(Of);
			return S;
		}();
		return All;
	}

	/** The big moments of the trip's own weapons. They step back like the rest of the weapons, but none of them is left out, and they carry twice as far: nobody wants to miss the last chord. */
	const TSet<FName>& Ends()
	{
		static const TSet<FName> All = { "trip_goose_honk", "trip_bus_brakes", "trip_lost_jackpot", "trip_finale_lands", "trip_finale_end", "trip_scheme_pays", "trip_call_ends", "trip_cob_blast", "trip_pawn_burp", "trip_regatta_ends", "trip_tv_laughs",
			"trip_phone_hangs_up", "trip_move_fridge", "trip_move_tub", "trip_move_sofa", "trip_tub_tips", "trip_bus_passes", "trip_cob_lands", "trip_night_stop", "trip_finale_beat", "trip_call_rings", "trip_sale_clears", "trip_cheese_opens" };
		return All;
	}

	/** What is going on right now. There is only ever one trip. */
	struct FMix
	{
		double Was = 0., QuietUntil = 0., LandedAt = 0.;
		float Busy = 0.f;
		TMap<FName, float> Each;
		/** When each of them was heard last, and how far away they usually are. */
		struct FPlace { double At = -10.; float Far = 3000.f; };
		TMap<FName, FPlace> Places;
		/** How often each was heard lately. Half of it is forgotten after half a minute. */
		struct FHeard { double At = 0.; float Often = 0.f; };
		TMap<FName, FHeard> Heard;
		FRandomStream Dice;
	};
	FMix Mixed;

	/** What one has heard again and again steps back, and is as loud as ever after a while without it. Often is how many times are fine. */
	float Worn(FName Name, double Now, float Often, float Share = 1.f)
	{
		FMix::FHeard& H = Mixed.Heard.FindOrAdd(Name);
		H.Often = H.Often * FMath::Exp(float(H.At - Now) / 43.f) + 1.f; H.At = Now;
		const float More = H.Often - 1.f;
		return 1.f - TripSound::Tired * Share * More / (More + Often);
	}

	bool Mix(const ARoadTrip& Trip, USoundBoard& Board, FName Name, FName Group, const FVector* At, float& Volume)
	{
		const double Now = Trip.GetWorld()->GetRealTimeSeconds();
		FMix& M = Mixed;
		if (Now < M.Was) M = FMix();
		const float Fade = FMath::Exp(float(M.Was - Now));
		M.Was = Now; M.Busy *= Fade;
		for (TPair<FName, float>& E : M.Each) E.Value *= Fade;
		const double Far = At && Trip.Car() ? FVector::Dist(*At, Trip.Car()->GetActorLocation()) : 0.;
		if (Group == "Drivers") { Volume *= TripSound::Voice; M.QuietUntil = FMath::Max(M.QuietUntil, Now + 1.4); Board.Duck(.7f); return true; }
		const FString Is = Name.ToString();
		const bool bClear = !OfTheMany(Is) && (!At || Always().Contains(Name) || Is.EndsWith(TEXT("_beaten")));
		if (bClear)
		{
			if (Is.StartsWith(TEXT("music")) || Is.StartsWith(TEXT("ui_"))) return true;
			// Cards for a new level come every few seconds in the first minutes. What a chest brings keeps its full sound.
			if (Name == "trip_level_open") Volume *= TripSound::Level;
			else Volume *= TripSound::Clear;
			// A warning is never worn out.
			if (!Always().Contains(Name)) Volume *= Worn(Name, Now, 5.f);
			M.QuietUntil = FMath::Max(M.QuietUntil, Now + .9);
			if (Always().Contains(Name)) Board.Duck(.7f);
			if (At) Volume *= FMath::Pow(10.f, 1.5f * float(FMath::Clamp((Far - 1500.) / 10500., 0., 1.))); // a warning carries twice as far as a slap
			return true;
		}
		// The more there is, the more of it is left out: first what comes from far away, then whatever there is most of.
		const float Most = FMath::Max(TripSound::Most, 1.f), Full = M.Busy / Most;
		float& Mine = M.Each.FindOrAdd(Name);
		float Chance = FMath::Clamp(4.f * (1.f - Full), 0.f, 1.f) * (Far > 3500. ? 1.f - .7f * FMath::Min(Full, 1.f) : 1.f);
		const bool bEnd = Ends().Contains(Name);
		// Four hundred slaps a minute are a rattle. Of the same sound one hears a few, and those are the ones next to the car.
		if (const float Same = FMath::Max(TripSound::Same, .2f); !bEnd)
		{
			if (Far > 7000.) return false; // nobody hears that one, and it would take the place of one that is heard
			FMix::FPlace& P = M.Places.FindOrAdd(Name);
			const bool bNear = Far <= P.Far * .9f || Far < 900.;
			P.Far += (float(Far) - P.Far) * .12f;
			if (Now - P.At < .5 / Same || Mine > Same || (Mine > Same * .5f && !bNear)) return false;
			if (M.Dice.FRand() > Chance) return false;
			P.At = Now;
		}
		Mine += 1.f; M.Busy += 1.f;
		if (bEnd) Volume *= FMath::Pow(10.f, 1.5f * float(FMath::Clamp((Far - 1500.) / 10500., 0., 1.)));
		if (Name != "xp_small") Volume *= Worn(Name, Now, bEnd ? 8.f : 15.f, .7f); // that one is a tune
		Volume *= FMath::Lerp(1.f, .8f, FMath::Min(Full, 1.f)) * (Now < M.QuietUntil ? TripSound::Below : 1.f);
		return true;
	}
}

void TripSound::Setup(ARoadTrip& Trip)
{
	USoundBoard* Board = Trip.GetSounds();
	if (!Board) return;
	Mixed = FMix();
	Board->Instead = [Me = TWeakObjectPtr<ARoadTrip>(&Trip)](FName Event) -> FName
	{
		if (Event == "Win") return "TripWin";
		if (Event == "Lose") return "TripLose";
		if (Event == "ChestAppear") return "trip_chest_calls";
		if (Event == "LootOpen") return Me.IsValid() && Me->IsLevelPick() ? "trip_level_open" : "trip_chest_opens";
		if (Event == "LootChoose") return "trip_card_take";
		return Event;
	};
	Board->Mix = [Me = TWeakObjectPtr<ARoadTrip>(&Trip), Board](FName Name, FName Group, const FVector* At, float& Volume) { return !Me.IsValid() || Mix(*Me, *Board, Name, Group, At, Volume); };
}

void TripSound::Near(ARoadTrip& Trip, FName Sound, const FVector& At, float Volume, float Pitch)
{
	const FVector Car = Trip.Car()->GetActorLocation();
	Trip.Noise(Sound, Car + (At - Car).GetClampedToMaxSize(900.), Volume, Pitch);
}

void TripSound::Comes(ARoadTrip& Trip, FName Boss)
{
	Trip.Noise2D("TripBossComes");
	if (const FBossVoice* V = VoiceOf(Boss)) Trip.Noise2D(V->Comes);
}

void TripSound::Angry(ARoadTrip& Trip, const FSurfer& Boss)
{
	if (const FBossVoice* V = VoiceOf(Boss.Info->Name)) Near(Trip, V->Angry, Boss.Pos, 1.5f);
}

void TripSound::Warns(ARoadTrip& Trip, const FSurfer& Boss, FName Act, int32 Beat)
{
	// Later beats climb a little, so one hears how far he is.
	const float Pitch = 1.f + .06f * FMath::Min(Beat, 6), Volume = Beat ? FMath::Max(.85f - .05f * Beat, .55f) : 1.f;
	if (Act == "Charge") { if (const FBossVoice* V = VoiceOf(Boss.Info->Name)) Near(Trip, V->Charges, Boss.Pos, 1.3f * Volume, Pitch); }
	else Near(Trip, FName(*(TEXT("TripAct") + Act.ToString())), Boss.Pos, Volume, Pitch);
}

void TripSound::Lands(ARoadTrip& Trip, const FTripDanger& D)
{
	// A row of eleven bombs is one rattle and no wall of noise.
	const double Now = Trip.GetWorld()->GetRealTimeSeconds();
	if (Now >= Mixed.LandedAt && Now - Mixed.LandedAt < .07) return;
	const FVector2f C(Trip.Car()->GetActorLocation().X, Trip.Car()->GetActorLocation().Y);
	using EKind = FTripDanger::EKind;
	const FVector2f At = D.Kind == EKind::Lane ? D.At + D.Way * FMath::Clamp(FVector2f::DotProduct(C - D.At, D.Way), 0.f, D.Length) : D.At;
	const float Far = FVector2f::Distance(C, At) - (D.Kind == EKind::Lane ? 0.f : D.Radius);
	if (Far > 4000.f) return;
	Mixed.LandedAt = Now;
	const FName Sound = D.Kind == EKind::Lane ? "TripHitsLane" : D.Kind == EKind::Cone ? "TripHitsCone" : D.Radius > 900.f ? "TripHitsBig" : "TripHitsCircle";
	Near(Trip, Sound, FVector(At.X, At.Y, Trip.FloorAt(At)), FMath::Clamp(1.1f - Far / 5000.f, .3f, 1.f));
}

const TArray<TripSound::FMoment>& TripSound::Moments()
{
	static const TArray<FMoment> All = []
	{
		TArray<FMoment> M = {
			{ TEXT("Boss: somebody is coming"), "TripBossComes" }, { TEXT("Boss: ram him now"), "TripBossOpen" }, { TEXT("Boss: rammed"), "TripBossHit" }, { TEXT("Boss: on his knees"), "TripBossKneels" },
			{ TEXT("Warning: slam"), "TripActSlam" }, { TEXT("Warning: rain"), "TripActRain" }, { TEXT("Warning: a row of bombs"), "TripActBombs" }, { TEXT("Warning: swoop"), "TripActSwoop" }, { TEXT("Warning: dive"), "TripActDive" }, { TEXT("Warning: wave"), "TripActWave" },
			{ TEXT("Warning: he calls for help"), "TripActSummon" }, { TEXT("Warning: people drop out"), "TripActDrop" }, { TEXT("Warning: the king's court"), "TripActArena" }, { TEXT("Warning: donuts"), "TripActDonuts" }, { TEXT("Warning: fins"), "TripActFins" }, { TEXT("Warning: rows"), "TripActRows" },
			{ TEXT("Warning: swing"), "TripActSwing" }, { TEXT("Warning: pincers"), "TripActPincers" }, { TEXT("Warning: carousel"), "TripActCarousel" }, { TEXT("Warning: clock"), "TripActClock" }, { TEXT("Warning: ripples"), "TripActRipples" },
			{ TEXT("It lands: a small one"), "TripHitsCircle" }, { TEXT("It lands: a big one"), "TripHitsBig" }, { TEXT("It lands: a lane"), "TripHitsLane" }, { TEXT("It lands: a swing"), "TripHitsCone" },
			{ TEXT("Job: an offer"), "TripJobOffer" }, { TEXT("Job: starts"), "TripJobStarts" }, { TEXT("Job: one more"), "TripJobStep" }, { TEXT("Job: through a ring"), "TripJobRing" }, { TEXT("Job: five seconds left"), "TripTick" }, { TEXT("Job: done"), "TripJobDone" }, { TEXT("Job: too late"), "TripJobFails" },
			{ TEXT("Road: exits open"), "TripExits" }, { TEXT("Road: the last exit"), "TripLastExit" }, { TEXT("Road: an exit taken"), "TripExitTaken" }, { TEXT("Road: a stop"), "TripStop" }, { TEXT("Road: mail order"), "TripMail" }, { TEXT("Road: a chest thief"), "TripThief" }, { TEXT("Road: challenge done"), "TripGoal" },
			{ TEXT("Road: new weapons"), "TripSwap" }, { TEXT("Road: a step of a secret"), "TripSecretStep" }, { TEXT("Land: siren"), "TripSiren" }, { TEXT("Land: a plane"), "TripPlane" }, { TEXT("Land: popcorn"), "TripPopcorn" }, { TEXT("Land: the combine"), "TripCombine" },
			{ TEXT("Deal: an offer"), "TripDealOffer" }, { TEXT("Deal: shady upgrade"), "TripDealCurse" }, { TEXT("Deal: pay with parts"), "TripDealBlood" }, { TEXT("Deal: a bet"), "TripDealBet" }, { TEXT("Deal: chop shop"), "TripDealSwap" }, { TEXT("Deal: double trouble"), "TripDealRush" }, { TEXT("Deal: won"), "TripDealWon" }, { TEXT("Deal: lost"), "TripDealLost" },
			{ TEXT("Level: the cards"), "trip_level_open" }, { TEXT("Level: a card taken"), "trip_card_take" }, { TEXT("Chest: here I am"), "trip_chest_calls" }, { TEXT("Chest: it opens"), "trip_chest_opens" },
			{ TEXT("Warning: the captain's wind"), "TripActGust" }, { TEXT("Warning: the captain's hook"), "TripActHook" }, { TEXT("The hook has you"), "trip_kite_hooked" }, { TEXT("Rita: she runs at you"), "trip_rita_runs" }, { TEXT("Rita: tilt"), "trip_rita_tilt" }, { TEXT("Rita: beaten"), "trip_rita_falls" }, { TEXT("Rita: the claw hunts"), "trip_claw_hunts" }, { TEXT("Rita: the claw drops"), "trip_claw_drops" }, { TEXT("Rita: the claw lands"), "trip_claw_lands" }, { TEXT("Rita: it's a bear"), "trip_claw_bear" },
			{ TEXT("Fred: he crosses the street"), "trip_fred_runs" }, { TEXT("Fred: red, then green"), "TripActRedLight" }, { TEXT("Fred: all lights at once"), "trip_fred_blinks" }, { TEXT("Fred: beaten"), "trip_fred_falls" },
			{ TEXT("Lefty: he jumps"), "trip_lefty_leaps" }, { TEXT("Lefty: stretch and snap"), "TripActSnap" }, { TEXT("Lefty: a hole"), "trip_lefty_hole" }, { TEXT("Lefty: beaten"), "trip_lefty_falls" },
			{ TEXT("Land: the Ferris wheel is loose"), "trip_wheel_loose" }, { TEXT("Land: the light is green"), "trip_light_green" }, { TEXT("Land: the street sweeper"), "trip_sweeper" }, { TEXT("Land: somebody turns over"), "trip_roll_over" }, { TEXT("Land: the cat"), "trip_cat_bed" }, { TEXT("Land: a paw"), "trip_cat_paw" },
			{ TEXT("Things: parking meter"), "trip_toy_coins" }, { TEXT("Things: mail and newspapers"), "trip_toy_paper" }, { TEXT("Things: bus stop"), "trip_toy_pole" }, { TEXT("Things: hydrant"), "trip_toy_spout" }, { TEXT("Things: pigeons"), "trip_toy_pigeon" }, { TEXT("Things: cushions and socks"), "trip_toy_soft" }, { TEXT("Things: pins and crayons"), "trip_toy_wood" },
			{ TEXT("Rita, second half: rammed in the side"), "trip_rita_shaken" }, { TEXT("Rita, second half: three prizes"), "trip_rita_prizes" }, { TEXT("Fred, second half: the driving test"), "trip_fred_exam" }, { TEXT("Fred, second half: that was red"), "trip_fred_fail" }, { TEXT("Fred, second half: green wave"), "trip_fred_green_wave" },
			{ TEXT("Lefty, second half: a loose thread"), "trip_lefty_thread" }, { TEXT("Lefty, second half: you have the end"), "trip_lefty_caught" }, { TEXT("Lefty, second half: one more row"), "trip_lefty_row" }, { TEXT("Lefty, second half: completely unravelled"), "trip_lefty_undone" }, { TEXT("Kite captain, second half: up and away"), "trip_kite_up" }, { TEXT("Kite captain, second half: a peg is out"), "trip_kite_peg" },
			{ TEXT("Somebody else comes to the road"), "trip_minute" }, { TEXT("Cards: something good"), "trip_card_rare" }, { TEXT("Cards: gold"), "trip_card_gold" },
			{ TEXT("Vacation: a stop is done"), "trip_stop_sign" }, { TEXT("Vacation: a keepsake"), "trip_keepsake" }, { TEXT("Vacation: somebody waves"), "trip_meeting" }, { TEXT("Vacation: the stamp"), "trip_stamp" }, { TEXT("Vacation: the tow truck"), "trip_tow_truck" },
			{ TEXT("Road: a coin"), "TripCoin" }, { TEXT("Road: a clean landing"), "TripLandClean" }, { TEXT("Road: a gang has an idea"), "TripGang" }, { TEXT("Road: somebody tough"), "TripTough" }, { TEXT("Road: he is about to charge"), "TripCharge" }, { TEXT("Road: a kite dives"), "TripDive" }, { TEXT("Road: a new land"), "TripNewLand" },
			{ TEXT("Road: up the ice ramp"), "TripIceRamp" }, { TEXT("Road: right over it"), "TripOver" }, { TEXT("Road: the crowd is pushed back"), "TripPush" }, { TEXT("Boss: out of breath"), "TripOutOfBreath" },
			{ TEXT("Streak"), "TripStreak" }, { TEXT("Streak: a long one"), "TripStreakBig" }, { TEXT("Special: ready"), "TripSpecialReady" }, { TEXT("Special: the second one"), "TripSecond" } };
		for (const TCHAR* Who : { TEXT("NanaNitro"), TEXT("BigTuna"), TEXT("DJCoconut"), TEXT("CaptainCrumbs"), TEXT("Pinchy"), TEXT("ProfessorPuddle"), TEXT("TinaTorque"), TEXT("LuckyLou"), TEXT("SirFloats"), TEXT("Kevin"), TEXT("Brrnard"), TEXT("ScaredyCrow"), TEXT("BellaForte"), TEXT("CaptainJetlag"), TEXT("AuntieGravity") })
		{
			static TArray<FString> Names; if (Names.IsEmpty()) Names.Reserve(20);
			M.Add({ *Names.Add_GetRef(FString(TEXT("Special: ")) + FName::NameToDisplayString(Who, false)), FName(*(FString(TEXT("Trip")) + Who)) });
		}
		for (const TCHAR* One : { TEXT("Splash"), TEXT("Flames"), TEXT("Dust"), TEXT("Whoosh"), TEXT("Cushion"), TEXT("Globe"), TEXT("Vacuum"), TEXT("Spare"), TEXT("Lane"), TEXT("Thump"), TEXT("Strike"), TEXT("Gulp"), TEXT("WhirlEnds"), TEXT("Burnout"), TEXT("Gear"), TEXT("Fireworks"), TEXT("Cheer"), TEXT("Suitcase"), TEXT("StarFalls"), TEXT("GravityBack"), TEXT("AllIn"), TEXT("Later") })
		{
			static TArray<FString> Names; if (Names.IsEmpty()) Names.Reserve(30);
			M.Add({ *Names.Add_GetRef(FString(TEXT("Car: ")) + FName::NameToDisplayString(One, false)), FName(*(FString(TEXT("Trip")) + One)) });
		}
		return M;
	}();
	return All;
}

const TArray<TripSound::FMoment>& TripSound::Weapons()
{
	static const TArray<FMoment> All = []
	{
		static const FName Names[] = {
			"trip_goose_peck", "trip_goose_cross", "trip_goose_honk", "trip_goose_charge_loop", "trip_phone_ring_loop", "trip_phone_lands", "trip_phone_cord", "trip_phone_hangs_up",
			"trip_shark_signs", "trip_shark_collects", "trip_move_falls", "trip_move_fridge", "trip_move_tub", "trip_move_sofa", "trip_couch_hit", "trip_couch_whee",
			"trip_tub_in", "trip_tub_slide", "trip_tub_tips", "trip_bus_horn", "trip_bus_passes", "trip_bus_brakes", "trip_mice_dig", "trip_mice_bonk",
			"trip_mice_all", "trip_lost_rummage", "trip_lost_jackpot", "trip_lost_sale", "trip_corn_throw", "trip_corn_ouch", "trip_corn_pop", "trip_finale_lands",
			"trip_finale_beat", "trip_finale_end", "trip_night_horn", "trip_night_loop", "trip_night_stop", "trip_scheme_up", "trip_scheme_down", "trip_scheme_pays",
			"trip_call_rings", "trip_call_ends", "trip_cob_lands", "trip_cob_pops", "trip_cob_blast", "trip_pawn_chomp", "trip_pawn_burp", "trip_regatta_starts",
			"trip_regatta_ends", "trip_sale_loop", "trip_sale_lands", "trip_sale_clears", "trip_cheese_opens", "trip_cheese_pop", "trip_geese_honk", "trip_geese_loop",
			"trip_house_loop", "trip_tv_laughs", };
		static TArray<FString> Labels; Labels.Reserve(UE_ARRAY_COUNT(Names)); // the moments point into it
		TArray<FMoment> M;
		for (const FName& One : Names) M.Add({ *Labels.Add_GetRef(FName::NameToDisplayString(One.ToString().RightChop(5), false)), One });
		return M;
	}();
	return All;
}

namespace
{
	int32 Which = 0, WhichWeapon = 0;
	FTunePageMaker Page(TEXT("Survival sound"), 48, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::More;
		UTunePanel* Me = &Panel;
		P.Number(TEXT("Bosses, warnings, chests and jobs"), TEXT("%"), "TripClear", 5, 0, 200, 0, [] { return TripSound::Clear * 100.; }, [](double V) { TripSound::Clear = float(V) * .01f; }).Starts(125).EveryCar();
		P.Number(TEXT("Crowd and weapons meanwhile"), TEXT("%"), "TripBelow", 5, 0, 100, 0, [] { return TripSound::Below * 100.; }, [](double V) { TripSound::Below = float(V) * .01f; }).Starts(45).EveryCar();
		P.Number(TEXT("Sounds of crowd and weapons, at most"), TEXT("per second"), "TripMostSounds", 1, 2, 60, 0, [] { return TripSound::Most; }, [](double V) { TripSound::Most = float(V); }).Starts(20).EveryCar();
		P.Number(TEXT("One and the same of them, at most"), TEXT("per second"), "TripSameSound", .5, .5, 20, 1, [] { return TripSound::Same; }, [](double V) { TripSound::Same = float(V); }).Starts(3).EveryCar();
		P.Number(TEXT("Your driver's voice"), TEXT("%"), "TripVoice", 5, 0, 250, 0, [] { return TripSound::Voice * 100.; }, [](double V) { TripSound::Voice = float(V) * .01f; }).Starts(150).EveryCar();
		P.Number(TEXT("Cards of a new level open"), TEXT("%"), "TripLevelCards", 5, 0, 150, 0, [] { return TripSound::Level * 100.; }, [](double V) { TripSound::Level = float(V) * .01f; }).Starts(100).EveryCar();
		P.Number(TEXT("What was heard again and again gets quieter by"), TEXT("%"), "TripTired", 5, 0, 90, 0, [] { return TripSound::Tired * 100.; }, [](double V) { TripSound::Tired = float(V) * .01f; }).Starts(55).EveryCar();
		P.Choice(TEXT("Hear a moment (Enter)"), "TripHear", [] { TArray<FString> Names; for (const TripSound::FMoment& One : TripSound::Moments()) Names.Add(One.Label); return Names; }, [] { return Which; }, [](int32 V) { Which = V; }).Starts(0)
			.OnEnter([Me] { if (ARoadTrip* T = ARoadTrip::In(Me->World())) { if (TripSound::Moments().IsValidIndex(Which)) T->Noise2D(TripSound::Moments()[Which].Sound); } else Me->Say(TEXT("Start Survival first")); });
		P.Choice(TEXT("Hear a weapon of Survival (Enter)"), "TripHearWeapon", [] { TArray<FString> Names; for (const TripSound::FMoment& One : TripSound::Weapons()) Names.Add(One.Label); return Names; }, [] { return WhichWeapon; }, [](int32 V) { WhichWeapon = V; }).Starts(0)
			.OnEnter([Me] { if (ARoadTrip* T = ARoadTrip::In(Me->World())) { if (TripSound::Weapons().IsValidIndex(WhichWeapon)) T->Noise2D(TripSound::Weapons()[WhichWeapon].Sound); } else Me->Say(TEXT("Start Survival first")); });
	});
}
