// What the bosses do looks like it does in a round: each of their moves has its own movement from the art, and it hits exactly when the red circle is full. A charge runs, a hop flies, whoever is
// stopped stands there dizzy, and their looks wear down with their health. Only for show: it reads the match and changes nothing.
#include "TideCrew.h"
#include "Crowd.h"
#include "FreshBosses.h"
#include "FxStrips.h"
#include "RoundGame.h"

namespace TideBossLocal
{
	struct FMoved
	{
		int Type, Plan;
		/** While it winds up: this movement, whose hit comes after so many seconds of it. With a loop it plays once and then the loop until it is time. */
		const TCHAR* First; float Hits; const TCHAR* Loop;
		/** Afterwards. Without one, the first movement goes on to its end. */
		const TCHAR* Then; float ThenFrom; const TCHAR* Last;
		/** The last seconds before the hit take him to where it lands, this many cm high, in this movement if there is one. */
		float Leaps; float High; const TCHAR* Air;
	};
	// The hits are the frames in art/bosses, 30 a second.
	const FMoved Moves[] = {
		{ Tide::Van, Tide::Doors, TEXT("Doors_Open"), 1.03f, nullptr, TEXT("Doors_Drop_Loop"), 0.f, TEXT("Doors_Close"), 0.f, 0.f, nullptr },
		{ Tide::Van, Tide::Barge, TEXT("Attack"), 1.23f, nullptr, nullptr, 0.f, nullptr, .4f, 0.f, nullptr },
		{ Tide::Captain, Tide::Swoop, TEXT("Attack"), 1.43f, nullptr, nullptr, 0.f, nullptr, .6f, -700.f, nullptr },
		{ Tide::Shark, Tide::Dive, TEXT("Dive"), 1.23f, nullptr, TEXT("Pop"), .85f, nullptr, 0.f, 0.f, nullptr },
		{ Tide::Giant, Tide::Smash, TEXT("Attack"), 1.53f, nullptr, nullptr, 0.f, nullptr, 0.f, 0.f, nullptr },
		{ Tide::Thermidor, Tide::Snip, TEXT("Snip"), 1.3f, nullptr, nullptr, 0.f, nullptr, 0.f, 0.f, nullptr },
		{ Tide::Thermidor, Tide::Pour, TEXT("Butter"), 1.17f, nullptr, nullptr, 0.f, nullptr, 0.f, 0.f, nullptr },
		{ Tide::Brenda, Tide::Flap, TEXT("Flap"), 1.2f, nullptr, nullptr, 0.f, nullptr, 0.f, 0.f, nullptr },
		{ Tide::Baggage, Tide::Packing, TEXT("Check_In"), 1.37f, nullptr, nullptr, 0.f, nullptr, 0.f, 0.f, nullptr },
		{ Tide::Klaus, Tide::Strike, TEXT("Door"), .7f, nullptr, TEXT("Cuckoo"), 0.f, TEXT("Door_Shut"), 0.f, 0.f, nullptr },
		{ Tide::Klaus, Tide::Midnight, TEXT("Midnight"), 2.03f, nullptr, nullptr, 0.f, nullptr, 0.f, 0.f, nullptr },
		{ Tide::Gouda, Tide::Hop, TEXT("Flat"), 1.3f, nullptr, TEXT("Land"), 0.f, nullptr, .6f, 1700.f, TEXT("Air") },
		{ Tide::Gouda, Tide::Inhale, TEXT("Inhale_In"), 1.2f, TEXT("Inhale_Loop"), TEXT("Swallow"), 0.f, TEXT("Burp"), 0.f, 0.f, nullptr },
		{ Tide::King, Tide::Plunge, TEXT("Big_Wave"), 2.f, nullptr, nullptr, 0.f, nullptr, 0.f, 0.f, nullptr } };

	/** The five older bosses share the crowd's list of movements. */
	ESurferClip ClipOf(FName Is)
	{
		static const TMap<FName, ESurferClip> Names = { { "Doors_Open", ESurferClip::SpecialIn }, { "Doors_Drop_Loop", ESurferClip::SpecialLoop }, { "Doors_Close", ESurferClip::SpecialOut }, { "Attack", ESurferClip::Attack },
			{ "Dive", ESurferClip::Dive }, { "Pop", ESurferClip::Pop }, { "Big_Wave", ESurferClip::BigWave }, { "Drop", ESurferClip::Drop }, { "Tantrum", ESurferClip::Tantrum }, { "Stunned", ESurferClip::Dazed }, { "Hit", ESurferClip::Hit } };
		const ESurferClip* Found = Names.Find(Is);
		return Found ? *Found : ESurferClip::Num;
	}
}

/** How long one of its own movements takes. 0 if it doesn't know it. */
float ATideCrew::BossSeconds(const FSurfer& S, FName Clip) const
{
	const ACrowd& Crowd = *Round->Surfers;
	if (FFreshBosses::Knows(S)) return Crowd.Fresh.Seconds(S, Clip, 0.f);
	const ESurferClip Is = TideBossLocal::ClipOf(Clip);
	if (Is == ESurferClip::Num || !Crowd.Has(S, Is)) return 0.f;
	const ACrowd::FClip& C = Crowd.Kind(S).Clips[int32(Is)];
	return FMath::Max(C.Count - 1.f, 0.f) / FMath::Max(C.Fps, 1.f);
}

/** It stands exactly there in one of its own movements. None walks on. */
void ATideCrew::BossPose(FSurfer& S, FName Clip, float Time)
{
	ACrowd& Crowd = *Round->Surfers;
	if (FFreshBosses::Knows(S))
	{
		FFreshBosses::FMind& Mind = Crowd.Fresh.Meet(S);
		Mind.Clip = Clip; Mind.ClipTime = Time;
		return;
	}
	if (Clip.IsNone()) return;
	Crowd.Play(S, TideBossLocal::ClipOf(Clip), 0.f);
	S.ClipTime = Time;
}

/** What a boss is doing right now. False when it just walks. */
bool ATideCrew::BossMove(const Tide::Unit& U, FRiderShown& R, FSurfer& S, float Dt)
{
	using namespace TideBossLocal;
	ACrowd& Crowd = *Round->Surfers;
	const bool bFresh = FFreshBosses::Knows(S);
	const float Share = U.Health / FMath::Max(U.Max, 1.f);
	const int32 Worn = Share > .66f ? 0 : Share > .33f ? 1 : 2;
	if (bFresh)
	{
		// Without this the newer ones have no movements at all, not even for walking.
		FFreshBosses::FMind& Mind = Crowd.Fresh.Meet(S);
		Crowd.Fresh.Bigger = S.Size;
		Mind.bArrived = true;
		if (U.Type == Tide::Klaus)
		{
			// It walks on its second hand. The big one shows how long until it strikes.
			if (U.Held <= 0.f) Mind.Step = FMath::Fmod(Mind.Step + Dt, 2.f);
			Mind.Hand = U.Plan ? 1.f : FMath::Clamp(1.f - U.Trick / 8.5f, 0.f, 1.f);
		}
		if (U.Type == Tide::Gouda)
		{
			// As much of the ring as is left in the match.
			Mind.Turned = FMath::Fmod(Mind.Turned + Dt * .45f, 2.f * PI);
			const int32 Has = FMath::CeilToInt(FMath::Clamp(U.Ring / 24.f, 0.f, 1.f) * Mind.Ring.Num());
			for (int32 I = 0; I < Mind.Ring.Num(); ++I) Mind.Ring[I] = I < Has;
		}
		if (U.Type != Tide::Baggage) Mind.Stage = Worn;
	}
	if (!bBossMoves)
	{
		if (!R.Move.IsNone()) { R.Move = NAME_None; BossPose(S, NAME_None, 0.f); }
		R.Plan = 0;
		return false;
	}
	// It grows while it winds up, or it gets lost between the towers.
	R.Looms = FMath::FInterpTo(R.Looms, U.Plan && U.Plan != Tide::Dive && U.Type != Tide::King && bHush ? 1.f : 0.f, Dt, 6.f);
	S.Size *= 1.f + .22f * R.Looms;
	const auto Begin = [&R](const TCHAR* Clip, float Since = 0.f, const TCHAR* Next = nullptr) { R.Move = Clip; R.MoveTime = Since; R.MoveNext = Next ? FName(Next) : FName(); };

	// The looks wear down. The king tears his robe for it, the others lose something in a cloud of foam.
	if (R.bNew) { S.Model = U.Type == Tide::Baggage ? 0 : Worn; R.Worn = Worn; R.DidMoves = int32(U.Did); }
	if (Worn != R.Worn)
	{
		const bool bDown = Worn > R.Worn;
		R.Worn = Worn;
		if (bDown && U.Type == Tide::King && !U.Plan) { Begin(TEXT("Tantrum")); R.Tears = .27f; }
		else R.Tears = .01f;
	}
	if (R.Tears > 0.f && (R.Tears -= Dt) <= 0.f && U.Type != Tide::Baggage)
	{
		S.Model = R.Worn; S.Flash = 1.f;
		AFxStrips::Play(this, FStrip("Foam_Pop", S.Pos + FVector(0, 0, Crest(S, true) * .5f), 3.2f));
	}

	if (U.Plan)
	{
		const FMoved* Is = nullptr;
		for (const FMoved& M : Moves) if (M.Type == U.Type && M.Plan == U.Plan) Is = &M;
		R.Plan = U.Plan;
		if (!Is) return false;
		const float Gone = U.WindFull - U.Wind, Long = BossSeconds(S, Is->First);
		if (Long <= 0.f) return false;
		FName Clip(Is->First);
		float Time = Is->Hits * FMath::Clamp(Gone / FMath::Max(U.WindFull, .1f), 0.f, 1.f);
		if (Is->Loop)
		{
			Time = Gone;
			if (const float Once = BossSeconds(S, Is->Loop); Gone > Long && Once > 0.f) { Clip = Is->Loop; Time = FMath::Fmod(Gone - Long, Once); }
		}
		if (U.Plan == Tide::Dive)
		{
			// Everybody sees her go under. After that there's only the fin.
			Time = Gone;
			S.bUnder = Gone > .85f;
		}
		if (Is->Leaps > 0.f && U.Wind < Is->Leaps)
		{
			const float K = FMath::Clamp(1.f - U.Wind / Is->Leaps, 0.f, 1.f);
			const FVector Lands = At(U.Mark) + FVector(0, 0, S.Lift);
			S.Pos = FMath::Lerp(S.Pos, Lands, Is->High > 0.f ? K : K * K) + FVector(0, 0, FMath::Sin(K * PI) * Is->High);
			if (Is->Air) if (const float Flies = BossSeconds(S, Is->Air); Flies > 0.f) { Clip = Is->Air; Time = K * Flies; }
		}
		R.Move = Clip; R.MoveTime = Time; R.MoveNext = NAME_None; R.Stood = S.Pos;
		BossPose(S, Clip, Time);
		return true;
	}
	if (R.Plan)
	{
		const int32 Was = R.Plan;
		R.Plan = 0;
		R.Back = R.Stood - S.Pos; // it hit a tower beside the road, and rolls back from there
		// Stopped: it stands there and everything spins. The clock's own punch hits itself.
		R.bStopped = U.Soft > 2.3f && U.Held > 0.f;
		if (R.bStopped) Begin(U.Type == Tide::Klaus ? TEXT("Backfire") : U.Type == Tide::King ? TEXT("Hit") : TEXT("Stunned"), 0.f, U.Type == Tide::Klaus ? TEXT("Stunned") : nullptr);
		else for (const FMoved& M : Moves) if (M.Type == U.Type && M.Plan == Was) { if (M.Then) Begin(M.Then, M.ThenFrom, M.Last); else Begin(M.First, M.Hits); }
	}
	else if (U.Type == Tide::Brenda && int32(U.Did) > R.DidMoves && !R.bNew) Begin(TEXT("Lay"), 1.3f); // the egg is there
	else if (U.Type == Tide::King && U.Stage > R.Act && R.Act >= 0 && R.Move != "Tantrum") Begin(TEXT("Drop")); // his crew jumps off
	R.DidMoves = int32(U.Did);
	S.Pos += R.Back;
	R.Back *= FMath::Exp(-5.f * Dt);
	if (R.Move.IsNone()) return false;

	R.MoveTime += Dt;
	float Long = BossSeconds(S, R.Move);
	if (R.bStopped && R.MoveNext.IsNone() && U.Held > 0.f && Long > 0.f) R.MoveTime = FMath::Fmod(R.MoveTime, Long);
	if (R.MoveTime >= Long && !R.MoveNext.IsNone())
	{
		R.MoveTime -= Long; R.Move = R.MoveNext; R.MoveNext = NAME_None;
		Long = BossSeconds(S, R.Move);
	}
	if (R.MoveTime >= Long || (R.bStopped && U.Held <= 0.f))
	{
		R.Move = NAME_None; R.bStopped = false;
		BossPose(S, NAME_None, 0.f);
		Crowd.Play(S, ESurferClip::Run);
		return false;
	}
	BossPose(S, R.Move, R.MoveTime);
	return true;
}
