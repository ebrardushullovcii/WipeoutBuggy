// Holds the small engine against the real Unreal: whatever it has of the rows in UnrealTypeRows.h has to give the type Unreal gives.
// It's the reason a harness build can find a double in a float's braces (MSVC C2397) where the PC would: the game's code sees the same types here.
// Nothing in here ever runs. A wrong type stops the build with the row and Unreal's letter.
#include "UnrealTypes.h"

template <class Dep> void UnrealTypesHold(UNREAL_TYPE_ARGS)
{
	UNREAL_TYPE_NAMES
#define ROW(Letter, ...) if constexpr (requires { __VA_ARGS__; }) { static_assert(UnrealTypeLetter<decltype(__VA_ARGS__)>() == #Letter[0], \
	"The small engine gives another type than Unreal's (" #Letter ", letters in engine/UnrealTypes.h) for: " #__VA_ARGS__); }
#include "UnrealTypeRows.h"
#undef ROW
}
void UnrealTypesAsked_() { UNREAL_TYPE_CALL(UnrealTypesHold); }
