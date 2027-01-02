// The game's own StoreSteam.cpp, compiled with Steam switched on, against the stand-in in engine/steam. TrophyTests.cpp plays with it.
#define WB_STEAM 1
#define MakeSteamStore MakeSteamStoreForTest
#ifndef THIRD_PARTY_INCLUDES_START
#define THIRD_PARTY_INCLUDES_START
#define THIRD_PARTY_INCLUDES_END
#endif
#include "StoreSteam.cpp"
