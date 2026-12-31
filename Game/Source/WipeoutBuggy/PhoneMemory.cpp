#include "CoreMinimal.h"

// Apple's own memory instead of Unreal's on iPhones. Unreal's asks Apple at every single release whose piece it is, and late in a round
// that was about a sixth of all the processor's work. Measured on the Mac's M3 with the iPhone app: a fifth less processor power, and no more memory.
// Unreal reads this variable before its first piece of memory. A class's +load runs before every C++ constructor in the app, so this is early enough.
#if PLATFORM_IOS
#include "IOS/IOSSystemIncludes.h"
#include <stdlib.h>

@interface WipeoutPhoneMemory : NSObject
@end

@implementation WipeoutPhoneMemory
+ (void)load
{
	// A 1 from outside keeps Unreal's, to compare the two.
	const char* const Given = getenv("WB_UNREAL_MEMORY");
	if (!Given || *Given != '1') setenv("UE4_FORCE_MALLOC_ANSI", "1", 0);
}
@end
#endif
