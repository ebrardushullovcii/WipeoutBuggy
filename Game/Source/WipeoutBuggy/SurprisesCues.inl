// The surprises' lines for the list in SoundBoard.cpp. No sounds of their own yet, so these borrow from others: art/finds/runaway-chest/README.md has every moment.
{ "RunawayNotice", { { TEXT("rubber_boing"), 1.f, .8f }, { TEXT("kite_fall"), 1.f, 1.35f, .27f } } }, { "RunawayStep", { { TEXT("small_slap"), 1.f, .8f } } }, { "RunawaySkid", { { TEXT("surfer_slide"), 1.f, 1.2f } } },
{ "RunawayTrip", { { TEXT("castle_squash"), 1.f, 1.2f }, { TEXT("tough_off"), 1.f, 1.f, .43f } } }, { "RunawayGone", { { TEXT("chest_gone") } } }, { "RunawayDig", { { TEXT("drain_open"), 1.f, .9f }, { TEXT("small_voice_cheer"), 1.f, .8f, 2.2f } } },
{ "HatSlips", { { TEXT("surfer_slide"), 1.f, .7f } } }, { "HatBounce", { { TEXT("rubber_boing"), .5f, .7f, 0.f, .6f } } }, { "HatWon", { { TEXT("unlock_new") } } },
// The six small ones. art/small-surprises/README.md says what each moment should sound like.
{ "LunchHorn", { { TEXT("dam_horn"), 1.f, 1.5f } } }, { "LunchPaper", { { TEXT("juggle_paper"), .5f, 1.2f } } }, { "LunchChew", { { TEXT("snack_bite"), .5f, 1.f, 0.f, .6f } } },
{ "GullsCome", { { TEXT("race_gull_call") }, { TEXT("gull_squabble"), 1.f, 1.f, .8f } } }, { "GullTakes", { { TEXT("race_gull_grab"), .6f, 1.15f, 0.f, .7f } } }, { "NestBursts", { { TEXT("castle_squash"), 1.f, .8f }, { TEXT("gull_squabble"), 1.f, 1.2f, .2f } } },
{ "MirageAppears", { { TEXT("wheel_blessing") }, { TEXT("tide_ooh"), 1.f, 1.f, .6f } } }, { "MirageCheer", { { TEXT("small_voice_cheer"), 1.f, .9f } } }, { "MirageDive", { { TEXT("castle_squash"), 1.f, 1.3f } } }, { "MirageGone", { { TEXT("ballet_vanish") } } },
{ "DerbyStart", { { TEXT("race_countdown"), 1.f, 1.2f }, { TEXT("race_crowd_cheer"), 1.f, 1.f, .8f } } }, { "DerbyBump", { { TEXT("rubber_boing"), .8f, 1.3f } } }, { "DerbyGold", { { TEXT("loot_epic") } } },
{ "InspectionWhistle", { { TEXT("lifeguard_whistle"), 1.f, 1.1f } } }, { "InspectionHat", { { TEXT("tough_hit_pot"), 1.f, 1.3f, 0.f, .6f } } },
{ "BurpRumble", { { TEXT("whirlpool_burp"), 1.f, .6f } } }, { "Burp", { { TEXT("king_burp"), 1.f, 1.1f }, { TEXT("whale_fall"), .5f, 1.2f, .5f, .6f } } },
{ "BurpPiano", { { TEXT("whale_flop") }, { TEXT("pinball_bumper"), 1.f, .5f } } }, { "BurpMetal", { { TEXT("tough_off"), 1.f, .7f } } }, { "BurpSoft", { { TEXT("bag_lands"), 1.f, .8f } } },
// Dustin. The vacuum itself is a loop of the arsenal, "mother_vacuum_loop". art/finds/dustin/README.md says what each moment should sound like.
{ "DustinHere", { { TEXT("chest_appear"), 1.f, 1.3f } } }, { "DustinLands", { { TEXT("rubber_boing"), 1.f, .7f }, { TEXT("loot_drop"), 1.f, 1.2f, 0.f, .7f } } }, { "DustinHop", { { TEXT("rubber_boing"), 1.f, 1.2f }, { TEXT("xp_large"), 1.f, 1.f, .1f } } },
{ "DustinGulp", { { TEXT("xp_small") } } }, { "DustinBurp", { { TEXT("gulp_burp"), 1.f, 1.15f } } }, { "DustinFlies", { { TEXT("rubber_deflate"), 1.f, 1.1f } } },
// The small ones of the five new maps borrow as well. docs/small-surprises-new-maps.md says what each moment is.
{ "MicePop", { { TEXT("shopping_cart_squeak"), 1.f, 1.6f } } }, { "MiceBonk", { { TEXT("pinball_bonk") }, { TEXT("shopping_cart_squeak"), 1.f, 1.9f, .12f } } }, { "MiceAll", { { TEXT("small_voice_cheer"), 1.f, 1.3f } } },
{ "CowUfo", { { TEXT("ufo_grab"), 1.f, .8f } } }, { "CowDrop", { { TEXT("ufo_drop") } } }, { "CowBounce", { { TEXT("bumper_boing"), 1.f, .7f }, { TEXT("swan_honk"), 1.f, .8f, .1f } } },
{ "CowBack", { { TEXT("mother_slurp") }, { TEXT("xp_large"), 1.f, 1.f, .15f } } }, { "CowLands", { { TEXT("grandpa_lands") }, { TEXT("swan_honk"), 1.f, .7f, .5f } } },
{ "SoupBark", { { TEXT("fluffy_bark") } } }, { "SoupSlurp", { { TEXT("slushie_drinks"), 1.f, 1.2f } } }, { "SoupGot", { { TEXT("samples_lick") }, { TEXT("car_repair_done"), 1.f, 1.f, .3f } } }, { "SoupGone", { { TEXT("gulp_burp"), 1.f, 1.2f } } },
{ "GooseHere", { { TEXT("goose_honk") }, { TEXT("lifeguard_whistle"), 1.f, 1.2f, .3f, .7f } } }, { "GooseClears", { { TEXT("lifeguard_whistle"), 1.f, .9f }, { TEXT("goose_honk"), 1.f, 1.2f, .25f } } }, { "GooseFlaps", { { TEXT("swan_flap"), 1.f, 1.3f } } },
{ "ReservedWraps", { { TEXT("limo_carpet_rolls"), 1.f, 1.4f } } }, { "ReservedRolls", { { TEXT("strike_ball") }, { TEXT("limo_carpet_rolls"), 1.f, 1.1f, 0.f, .7f } } }, { "ReservedPin", { { TEXT("strike_pin") } } }, { "ReservedStrike", { { TEXT("strike_sign") } } },
