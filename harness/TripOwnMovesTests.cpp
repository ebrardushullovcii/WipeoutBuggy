// The moves that only one boss has: whoever drives straight on is hit, and whoever does what the boss's line says gets away. play tripmore <repo> ownmoves
#include "TripMore.h"
#include "BuggyPawn.h"
#include "TripFoes.h"

static FTripMore OwnMoves("ownmoves", [](FTripCheck& Say)
{
	struct FCase { FName Boss, Move; };   // Red lights want the brake, everything else a turn
	for (const FCase& C : { FCase{ "RiggedRita", "Claw" }, FCase{ "RedLightFred", "RedLight" }, FCase{ "Lefty", "Snap" } })
	{
		float Lost[2] = { 0.f, 0.f }; int32 Came[2] = { 0, 0 };
		for (int32 Wise = 0; Wise < 2; ++Wise)
		{
			ARoadTrip* T = Say.Open(5); if (!T) { Say(false, "a trip opens"); return; }
			TripSettings::Density = 0.f;
			for (FTripBossInfo& B : T->Enemies().Bosses) if (B.Name == C.Boss) B.Acts = { { C.Move } };
			Say.Drive(T, .5f); T->CallBoss(C.Boss);
			double Seen = 0.; float Side = 1.f;
			for (int i = 0; i < 60 * 50; ++i)
			{
				ABuggyPawn& Car = *T->Car(); Car.bAutoDrive = true; FBuggyInput& In = Car.AutoInput; In = FBuggyInput(); In.Throttle = 1.f;
				const double Clock = T->Crowd()->Clock();
				for (const FTripDanger& D : T->Enemies().Dangers) if (D.By == C.Boss && (D.bFollows || D.bStill || C.Move == "Snap"))
				{
					if (std::getenv("MOVES") && D.Lands - Clock < 1.01 / 60.) std::printf("  %d: %.1f m off at %.0f m/s\n", Wise, FVector2f::Distance(D.At, FVector2f(Car.GetActorLocation().X, Car.GetActorLocation().Y)) * .01f, Car.GetState().Velocity.Size2D() * .01);
					if (D.Born > Seen) { Seen = D.Born; ++Came[Wise]; Side = -Side; }
					if (Wise && D.bStill) { const bool bRolls = Car.GetState().Velocity.Size2D() > 250.; In.Throttle = bRolls ? -1.f : 0.f; }
					else if (Wise && D.Share(Clock) > .5f) { In.Steer = Side; Car.AddBoost(.02f); In.bBoost = true; }
				}
				if (T->IsPicking()) T->Choose(0);
				const float Was = T->Health = T->CarMax(); Say.World->Step(1.f / 60.f); Lost[Wise] += FMath::Max(Was - T->Health, 0.f);
				if (FSurfer* S = T->BossId ? T->Crowd()->Find(T->BossId) : nullptr) S->Health = S->MaxHealth;
			}
			TripSettings::Density = 1.f;
		}
		char Line[240]; std::snprintf(Line, sizeof Line, "%s: %d and %d times, straight on costs %.0f, the way out costs %.0f", TCHAR_TO_UTF8(*C.Move.ToString()), Came[0], Came[1], Lost[0], Lost[1]);
		Say(Came[0] > 2 && Came[1] > 2 && Lost[0] > 10.f && Lost[1] < Lost[0] * .5f, Line);
	}
});
