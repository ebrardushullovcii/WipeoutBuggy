// The F1 menu's page about itself.
#include "TunePanel.h"

namespace TuneGroupsPage
{
	static FTunePageMaker Page(TEXT("F1 menu"), 4, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		// Kept: "reset everything" is about the game, not about how somebody likes this menu.
		P.Switch(TEXT("Pages in groups, with a search (off: the old list)"), "TuneGroups", [] { return UTunePanel::bGroups; }, [Me](bool b) { Me->StopSearch(); UTunePanel::bGroups = b; }).Kept();
		P.Action(TEXT("Forget which pages were used last"), [Me] { Me->ForgetRecent(); });
	});
}
