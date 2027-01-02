// The six states and the 15 reactions between them. Two different fresh ones on the same surfer set one off, and every kind works once per surfer.
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Components/StaticMeshComponent.h"
#include "Endless.h"
#include "FxField.h"
#include "GameData.h"
#include "MergedTowers.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "ViewCull.h"

namespace
{
	constexpr int32 StateCount = (int32)ESurferState::Num, ReactionCount = (int32)EReaction::Num;
	const FLinearColor IceBlue(0.42f, 0.84f, 1.f), Snowy(0.9f, 0.97f, 1.f), Steam(0.95f, 0.97f, 1.f), Bolt(0.62f, 0.8f, 1.f), Corn(1.f, 0.88f, 0.42f), Ember(1.f, 0.4f, 0.08f), Magnet(0.66f, 0.36f, 0.95f), Gold(1.f, 0.6f, 0.07f);
	/** Tropical, melon and lagoon, like the ice pops in art/endless/ice-pop. */
	const FLinearColor Flavors[3] = { FLinearColor(1.f, 0.42f, 0.08f), FLinearColor(0.95f, 0.14f, 0.24f), FLinearColor(0.06f, 0.66f, 0.8f) };
	const FName FlavorBits[3] = { "IcePopBits_Tropical", "IcePopBits_Melon", "IcePopBits_Lagoon" };
	const ESurferClip Dances[3] = { ESurferClip::DancePoint, ESurferClip::DanceSwim, ESurferClip::DanceTwist };
	/** The ice pop stands this long, and its bits start flying on the fifth frame of their clip. */
	constexpr float PopTurns = 30.f, PopFreezes = 15.f / 30.f, PopBumps = 25.f / 30.f, BitsBreak = 5.f / 30.f, BitsLast = 46.f / 30.f;

	/** Where the gold crown sits on each tower, for the path that was finished first: the part it hangs on, its place and turn inside that part in metres and the art's axes, its size, and whether the legs stay away and it hovers. Copied from art/endless/gold-crown/places.json. */
	struct FCrownPlace { FName Tower; int32 First; FName Part; FVector At; FQuat Turn; float Size; bool bNoLegs, bHovers; };
	const FCrownPlace CrownPlaces[] = {
		{ "WaterCannon", 0, "RT_Tilt_X", FVector(0, 0.25, 11.48), FQuat(0.0262, -0.0436, 0.0011, 0.9987), 1.35f, false, false }, // Flood
		{ "WaterCannon", 1, "RT_Tilt_X", FVector(0, 0.04, 11.38), FQuat(0.0348, 0.061, -0.0021, 0.9975), 1.15f, false, true }, // Pressure
		{ "Freezer", 0, "Core_Penguin_Yaw", FVector(0, -1.25, 14.09), FQuat(0.0435, 0.0784, -0.0034, 0.996), 1.f, false, false }, // Blizzard
		{ "Freezer", 1, "Core_Penguin_Yaw", FVector(0, -0.2, 8.09), FQuat(0.0349, -0.0436, 0.0015, 0.9984), 1.f, false, false }, // Ice Beam
		{ "GiantFan", 0, "GF_H6_Hurricane", FVector(0, 0, 1.57), FQuat(0.0349, 0.0523, -0.0018, 0.998), 1.2f, false, false }, // Hurricane
		{ "GiantFan", 1, "GF_T6_Carousel", FVector(0, 0, 1.42), FQuat(0, 0, 0, 1), 1.f, true, false }, // Tailwind
		{ "LightningTower", 0, "LW_Head", FVector(0, 0, 15.35), FQuat(0.0348, -0.061, 0.0021, 0.9975), 1.05f, false, true }, // Storm
		{ "LightningTower", 1, "LW_Head", FVector(0.85, 0, 10.85), FQuat(0.0261, 0.0871, -0.0023, 0.9959), 0.95f, false, false }, // Overcharge
		{ "Decoy", 0, "A6_Statue", FVector(0, -0.05, 10.6), FQuat(0.0261, -0.061, 0.0016, 0.9978), 1.1f, false, false }, // Superstar
		{ "Decoy", 1, "BP_Body", FVector(0, -0.1, 13.7), FQuat(0.0349, 0.0523, -0.0018, 0.998), 1.15f, false, false }, // Stuntman
		{ "RampTower", 0, "KK_Head", FVector(0, -0.2, 2.95), FQuat(0.061, 0, 0, 0.9981), 0.66f, false, false }, // Stunt show
		{ "RampTower", 1, "KK_Head", FVector(0, -0.2, 2.95), FQuat(0.061, 0, 0, 0.9981), 0.66f, false, false }, // Kickboxer
		{ "Lighthouse", 0, "S6_SmallHat", FVector(0, 0, 1.37), FQuat(0.0348, 0.0784, -0.0027, 0.9963), 0.85f, false, false }, // Searchlight
		{ "Lighthouse", 1, "GL_Yaw", FVector(0, 0.35, 8.1), FQuat(0.0261, 0.0523, -0.0014, 0.9983), 1.05f, false, true }, // Lookout
		{ "Whirlpool", 0, "GU_Body", FVector(0, 0.2, 17.9), FQuat(0.0697, 0.0435, -0.003, 0.9966), 1.1f, false, true }, // Spin cycle
		{ "Whirlpool", 1, "GU_Lid", FVector(0, -4.287, 8.55), FQuat(0.2244, -0.0696, -0.0049, 0.972), 0.85f, false, false }, // Plughole
		{ "LifeguardPost", 0, "R2_TaxiSign", FVector(0, 0, 0.55), FQuat(0.0261, -0.061, 0.0016, 0.9978), 1.1f, false, false }, // Beach patrol
		{ "LifeguardPost", 1, "R6_Heli", FVector(0, 0.07, 3.07), FQuat(0, 0, 0, 1), 1.f, false, false }, // Rescue
	};
	/** The landing: 51 frames, and it hits on frame 13. */
	constexpr float CrownHits = 12.f / 30.f; // frame one is time zero

	FVector2f Flat(const FVector& V) { return FVector2f(V.X, V.Y); }
	/** True for a surfer who gets the real ice pop from art/endless/ice-pop. Everybody else gets the bar of ice made of simple shapes. */
	bool InRealPop(const ACrowd& C, const FSurfer& S) { return C.HasIcePop() && S.Kind == 0 && C.Has(S, ESurferClip::IcePopFreeze) && C.Has(S, ESurferClip::IcePop); }
	/** The flavour of a show's pop and of its bits: the one the crowd draws around this surfer. */
	int32 Flavor(int32 Who, int32 Seed) { return ACrowd::FlavorOf(Seed % 3); }
	FVector Way(const FVector& From, const FVector& To) { return FVector(To.X - From.X, To.Y - From.Y, 0).GetSafeNormal(); }
	float Eased(float T) { T = FMath::Clamp(T, 0.f, 1.f); return T * T * (3.f - 2.f * T); }

	ESurferState StateOf(const FString& S)
	{
		static const TCHAR* Names[StateCount] = { TEXT("Wet"), TEXT("Cold"), TEXT("Hot"), TEXT("Zappy"), TEXT("Floaty"), TEXT("Bonked") };
		for (int32 i = 0; i < StateCount; ++i) if (S.Equals(Names[i], ESearchCase::IgnoreCase)) return (ESurferState)i;
		return ESurferState::Num;
	}

	struct FUsual { const TCHAR* Name; const TCHAR* Shown; ESurferState A, B; };
	/** In the order of EReaction. The table can change every number and word, but not which one is which. */
	const FUsual Usually[ReactionCount] = {
		{ TEXT("Popsicle"), TEXT("Popsicle"), ESurferState::Wet, ESurferState::Cold }, { TEXT("Geyser"), TEXT("Geyser"), ESurferState::Wet, ESurferState::Hot },
		{ TEXT("CongaShock"), TEXT("Conga Shock"), ESurferState::Wet, ESurferState::Zappy }, { TEXT("BubbleTrouble"), TEXT("Bubble Trouble"), ESurferState::Wet, ESurferState::Floaty },
		{ TEXT("BellyFlop"), TEXT("Belly Flop"), ESurferState::Wet, ESurferState::Bonked }, { TEXT("IceCrack"), TEXT("Ice Crack"), ESurferState::Cold, ESurferState::Hot },
		{ TEXT("BrainFreeze"), TEXT("Brain Freeze"), ESurferState::Cold, ESurferState::Zappy }, { TEXT("HailYes"), TEXT("Hail Yes"), ESurferState::Cold, ESurferState::Floaty },
		{ TEXT("Curling"), TEXT("Curling"), ESurferState::Cold, ESurferState::Bonked }, { TEXT("Popcorn"), TEXT("Popcorn"), ESurferState::Hot, ESurferState::Zappy },
		{ TEXT("HotAirBalloon"), TEXT("Hot Air Balloon"), ESurferState::Hot, ESurferState::Floaty }, { TEXT("HotPotato"), TEXT("Hot Potato"), ESurferState::Hot, ESurferState::Bonked },
		{ TEXT("Thundercloud"), TEXT("Thundercloud"), ESurferState::Zappy, ESurferState::Floaty }, { TEXT("MagneticPersonality"), TEXT("Magnetic Personality"), ESurferState::Zappy, ESurferState::Bonked },
		{ TEXT("HomeRun"), TEXT("Home Run"), ESurferState::Floaty, ESurferState::Bonked } };

	/** Both tables, read again with every new round, like all the others. */
	struct FTables
	{
		TArray<FReactionInfo> List;
		TMap<FName, ESurferState> Leaves;
		EReaction Pairs[StateCount][StateCount];
	};
	const FTables& Tables(bool bAgain = false)
	{
		static FTables T;
		if (T.List.Num() && !bAgain) return T;
		T.List.Reset(); T.Leaves.Reset();
		for (EReaction (&Row)[StateCount] : T.Pairs) for (EReaction& P : Row) P = EReaction::Num;
		const FDataTableFile& File = FGameData::Get().Table("reactions");
		for (int32 i = 0; i < ReactionCount; ++i)
		{
			FReactionInfo& I = T.List.AddDefaulted_GetRef();
			I.Name = FName(Usually[i].Name); I.DisplayName = Usually[i].Shown; I.First = Usually[i].A; I.Second = Usually[i].B;
			if (const FDataRow* R = File.Find(I.Name))
			{
				I.DisplayName = R->Text("DisplayName"); I.What = R->Text("What");
				if (const ESurferState A = StateOf(R->Text("State1")), B = StateOf(R->Text("State2")); A != ESurferState::Num && B != ESurferState::Num && A != B) { I.First = A; I.Second = B; }
				I.DamageShare = R->Num("DamageShare"); I.NeighborShare = R->Num("NeighborShare"); I.Radius = R->Num("Radius"); I.BossShare = R->Num("BossShare"); I.bReady = R->Flag("Ready");
			}
			T.Pairs[(int32)I.First][(int32)I.Second] = T.Pairs[(int32)I.Second][(int32)I.First] = (EReaction)i;
		}
		for (const FDataRow& R : FGameData::Get().Table("leaves").Rows) T.Leaves.Add(FName(*R.Cells[0]), StateOf(R.Text("State")));
		return T;
	}
}

// ---------------------------------------------------------------- what goes with what

void AEndless::ReadTables() { Tables(true); }
const TArray<FReactionInfo>& AEndless::Reactions() { return Tables().List; }
EReaction AEndless::Between(ESurferState A, ESurferState B) { return A == ESurferState::Num || B == ESurferState::Num ? EReaction::Num : Tables().Pairs[(int32)A][(int32)B]; }

ESurferState AEndless::LeftBy(FName Piece)
{
	const ESurferState* S = Tables().Leaves.Find(Piece);
	return S ? *S : ESurferState::Num;
}

namespace
{
	void StatesOf(FName Piece, TArray<ESurferState, TInlineAllocator<2>>& Out)
	{
		if (const ESurferState Direct = AEndless::LeftBy(Piece); Direct != ESurferState::Num) { Out.Add(Direct); return; }
		if (const TOptional<FMergeInfo> Merge = MergedTowers::Info(Piece))
			for (const FName Half : Merge->From)
				if (const ESurferState S = AEndless::LeftBy(Half); S != ESurferState::Num) Out.AddUnique(S);
	}
}

TArray<EReaction> AEndless::Opens(FName Piece, FName Without) const
{
	TArray<EReaction> Out;
	TArray<ESurferState, TInlineAllocator<2>> Mine;
	StatesOf(Piece, Mine);
	if (!Round || Mine.IsEmpty()) return Out;
	bool bThere[StateCount] = {};
	const auto Have = [&](FName N)
	{
		if (N == Without || N == Piece) return;
		TArray<ESurferState, TInlineAllocator<2>> Theirs;
		StatesOf(N, Theirs);
		for (const ESurferState S : Theirs) bThere[(int32)S] = true;
	};
	for (const FCarried& C : Round->Arms()->Load.Weapons) Have(C.Name);
	for (const ATowerActor* T : Round->AllTowers()) Have(T->Info->Name);
	Have("Ram"); // the car itself is always there
	for (const ESurferState M : Mine)
		for (int32 s = 0; s < StateCount; ++s) if (bThere[s]) if (const EReaction R = Between(M, (ESurferState)s); R != EReaction::Num && InfoOf(R).bReady) Out.AddUnique(R);
	return Out;
}

bool AEndless::ReactsNow() const { return bReact && Round && !Round->IsOver() && (bInNormalWaves || Round->IsEndless()); }

void AEndless::Touched(const ARoundGame* Game, const FSurfer& S, const FDamageFrom& From) { if (AEndless* E = Of(Game)) E->Note(S, From); }

void AEndless::Note(const FSurfer& S, const FDamageFrom& From)
{
	if (bPlaying || !ReactsNow()) return;
	const ATowerActor* By = From.IsCar() ? nullptr : Round->Tower(From.Tower);
	if (By) if (const ATowerActor* Whole = MergedTowers::Whole(*Round, *By)) By = Whole;
	TArray<ESurferState, TInlineAllocator<2>> Fresh;
	StatesOf(From.IsCar() ? From.Weapon : By ? By->Info->Name : NAME_None, Fresh);
	if (Fresh.IsEmpty()) return;
	const double T = Now();
	FMarks& M = Marks.FindOrAdd(S.Id);
	if (T >= M.Rest)
	{
		// With whatever else is on him. If that's several, the freshest.
		EReaction Best = EReaction::Num;
		double Latest = T;
		for (const ESurferState F : Fresh)
			for (int32 s = 0; s < StateCount; ++s)
			{
				if (s == (int32)F || M.Until[s] <= Latest) continue;
				const EReaction R = Between(F, (ESurferState)s);
				if (R == EReaction::Num || !InfoOf(R).bReady || (M.Used & (1 << (int32)R))) continue;
				Best = R; Latest = M.Until[s];
			}
		if (Best != EReaction::Num)
		{
			M.Used |= 1 << (int32)Best;
			M.Rest = T + RestFor;
			// It starts after everybody has moved and fired, never in the middle of a hit.
			Sparks.Add({ Best, S.Id, From, S.Pos });
		}
	}
	for (const ESurferState F : Fresh) M.Until[(int32)F] = T + StateFor;
}

// ---------------------------------------------------------------- helpers

FSurfer* AEndless::Who(int32 Id)
{
	// Keep dying surfers visible to the reaction until the crowd removes them.
	return Round->Crowd()->Find(Id, true);
}

bool AEndless::Loose(const FSurfer& S) const { return !S.bDead && !S.Info->bBoss && S.Info->PushTaken >= 0.2f && S.Mood != ESurferMood::Held && S.Mood != ESurferMood::Ride && Now() >= S.FlatUntil; }

TArray<FSurfer*> AEndless::Beside(const FVector& At, float Metres, int32 But, int32 Most)
{
	TArray<FSurfer*> Out = Round->Crowd()->Gather(Flat(At), Metres * 100.f);
	Out.RemoveAll([But](const FSurfer* S) { return S->Id == But || S->bDead; });
	const FVector2f C = Flat(At);
	Out.Sort([C](const FSurfer& A, const FSurfer& B) { return FVector2f::DistSquared(A.Flat(), C) < FVector2f::DistSquared(B.Flat(), C); });
	if (Out.Num() > Most) Out.SetNum(Most);
	return Out;
}

FVector AEndless::Thickest(const FVector& At, float Metres, int32 But)
{
	// The best of a few is good enough: nobody counts them.
	const TArray<FSurfer*> List = Beside(At, Metres, But, 40);
	FVector Best = At;
	int32 Most = 0;
	for (int32 i = 0; i < FMath::Min(List.Num(), 6); ++i)
	{
		const FSurfer* S = List[Dice.RandRange(0, List.Num() - 1)];
		int32 Count = 0;
		for (const FSurfer* O : List) Count += FVector2f::DistSquared(O->Flat(), S->Flat()) < FMath::Square(350.f);
		if (Count > Most) { Most = Count; Best = S->Pos; }
	}
	return Best;
}

bool AEndless::Harm(FSurfer& S, float Share, const FDamageFrom& From, const FVector& Kick)
{
	if (S.bDead) return false;
	TGuardValue<bool> Guard(bPlaying, true);
	const FVector Had = S.Kick;
	if (!Kick.IsZero()) S.Kick = Kick;
	Round->Crowd()->Hurt(S, S.MaxHealth * Share * (From.IsCar() ? CarPower : TowerPower), From);
	if (!S.bDead) S.Kick = Had; // it only counts when this hit beats him
	return !S.bDead;
}

void AEndless::Toss(FSurfer& S, const FVector& Speed)
{
	// Whoever has just been thrown gets a rest, or a big crowd would never touch the ground again.
	if (!Loose(S) || Now() < S.PushRest) return;
	S.PushRest = Now() + Round->Rule("PushRestSeconds");
	Round->Crowd()->KnockDown(S, Speed * FMath::Clamp(S.Info->PushTaken, 0.4f, 1.f));
}

void AEndless::Knock(FShow& A, const FVector& At, float Metres, float Out, float Up)
{
	const FReactionInfo& I = InfoOf(A.Kind);
	for (FSurfer* S : Beside(At, Metres, A.Who))
	{
		bool bHad = false;
		A.Done.Add(S->Id, &bHad);
		if (bHad) continue;
		const FVector Speed = Way(At, S->Pos) * Out + FVector(0, 0, Up);
		if (Harm(*S, S->Info->bBoss ? FMath::Min(I.NeighborShare, I.BossShare) : I.NeighborShare, A.From, Speed)) Toss(*S, Speed);
	}
}

void AEndless::Tell(EReaction Kind, const FVector& At, int32 Crowd)
{
	Seen |= 1 << (int32)Kind;
	const double T = Now();
	const int32 Chain = T - LastReaction < Num("ChainSeconds") ? Shout.Chain + 1 : 1;
	LastReaction = T;
	const bool bNear = Round->Car() && FVector::Dist2D(At, Round->Car()->GetActorLocation()) < Num("NameWithin") * 100.f;
	// While a name is still popping in, only a bigger one replaces it. The counter goes up either way.
	if (!bNear || (T - Shout.At < 0.8 && (Crowd <= Shout.Crowd || Kind == Shout.Kind))) { Shout.Chain = Chain; return; }
	Shout = { Kind, Chain, Crowd, T };
}

void AEndless::Try(EReaction Kind)
{
	if (!Round || !Round->Car() || Round->IsOver() || Kind == EReaction::Num) return;
	const FVector Car = Round->Car()->GetActorLocation(), At = Car + Round->Car()->GetActorForwardVector() * 1800.f;
	TArray<const FSurfer*> List;
	for (const FSurfer& S : Round->Crowd()->Surfers) if (Loose(S) && FVector::Dist2D(S.Pos, At) < 4500.f) List.Add(&S);
	if (List.IsEmpty())
	{
		if (Trying != EReaction::Num) return; // they are on their way
		Round->DropSurfers(16);
		Trying = Kind; TryIn = 0.8f;
		return;
	}
	List.Sort([At](const FSurfer& A, const FSurfer& B) { return FVector::DistSquared2D(A.Pos, At) < FVector::DistSquared2D(B.Pos, At); });
	// Not three neighbours, so each one can be seen by itself.
	TArray<FVector> Taken;
	for (const FSurfer* S : List)
	{
		if (Taken.Num() >= 3) break;
		if (Taken.ContainsByPredicate([S](const FVector& P) { return FVector::Dist2D(P, S->Pos) < 900.f; })) continue;
		Taken.Add(S->Pos);
		Sparks.Add({ Kind, S->Id, { INDEX_NONE, "Ram" }, S->Pos });
	}
}

// ---------------------------------------------------------------- playing them

void AEndless::Play(float Dt)
{
	if (Trying != EReaction::Num && (TryIn -= Dt) <= 0.f) { const EReaction K = Trying; Trying = EReaction::Num; Try(K); }
	const bool bTidy = Now() > Tidied && Marks.Num();
	if (Sparks.IsEmpty() && Shows.IsEmpty() && !bTidy) return;
	if (bTidy)
	{
		Tidied = Now() + 5.0;
		for (auto It = Marks.CreateIterator(); It; ++It) if (!Who(It.Key())) It.RemoveCurrent();
	}
	TArray<FSpark> New = MoveTemp(Sparks);
	Sparks.Reset();
	for (const FSpark& K : New) Begin(K);
	for (int32 i = Shows.Num() - 1; i >= 0; --i)
	{
		Shows[i].T += Dt;
		if (!Step(Shows[i], Dt)) Shows.RemoveAtSwap(i);
	}
}

void AEndless::Begin(const FSpark& K)
{
	const FReactionInfo& I = InfoOf(K.Kind);
	ACrowd* C = Round->Crowd();
	AFxField* Fx = Round->Fx();
	FSurfer* S = Who(K.Who);
	FShow A;
	A.Kind = K.Kind; A.Who = K.Who; A.From = K.From; A.Seed = Dice.RandRange(0, 9999);
	A.At = A.Start = A.Goal = S ? S->Pos : K.At;
	const TArray<FSurfer*> Around = Beside(A.At, I.Radius, K.Who);
	Tell(K.Kind, A.At, Around.Num());
	// A boss, somebody who was just beaten and whoever is held by a weapon only bring the bang, without the show before it.
	const bool bLoose = S && Loose(*S);
	if (S && S->Info->bBoss) Harm(*S, I.BossShare, K.From);
	// Too many at once: the damage still counts, and only the picture is left out.
	if (Shows.Num() >= Num("MostReactions")) { if (S && !S->Info->bBoss) Harm(*S, I.DamageShare, K.From); Knock(A, A.At, I.Radius, 300.f, 200.f); return; }

	switch (K.Kind)
	{
	case EReaction::Popsicle:
		Round->Noise("FreezeHit", A.At);
		Fx->Splash(A.At + FVector(0, 0, 80), 0.6f, EFxLook::Ice);
		A.Life = bLoose ? AEndless::PopStands : 0.f;
		A.Next = -1.f; // nobody has bumped into him yet
		{
			// One of three flavours, but not the one of the nearest pop that still stands.
			const FShow* Nearest = nullptr;
			for (const FShow& O : Shows) if (O.Kind == EReaction::Popsicle && O.Step == 0 && (!Nearest || FVector::DistSquared(O.At, A.At) < FVector::DistSquared(Nearest->At, A.At))) Nearest = &O;
			if (Nearest && Nearest->Seed % 3 == A.Seed % 3) A.Seed += 1 + Dice.RandRange(0, 1);
		}
		if (bLoose)
		{
			S->Pop = uint8(A.Seed % 3);
			if (InRealPop(*C, *S))
			{
				// From behind you see no face, so he turns towards the camera, by 30 degrees at most.
				const FViewCull& View = FViewCull::Current(Round->GetWorld());
				if (View.bHasCamera) { const FVector To = View.Eye - S->Pos; S->Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(S->Yaw, FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X))), -PopTurns, PopTurns); }
			}
			// Not with the frozen flag: that one stops the clip and paints him blue. In the real ice pop he shivers and waves, and the crowd draws the pop around him.
			C->Stop(*S, AEndless::PopStands + 0.3f, false, INDEX_NONE, true);
			S->StopClip = InRealPop(*C, *S) ? ESurferClip::IcePopFreeze : ESurferClip::Idle;
		}
		break;

	case EReaction::Geyser:
		Round->Noise("FanLift", A.At);
		Fx->Splash(A.At, 1.2f);
		Fx->Ring(A.At, I.Radius * 100.f, Steam, 0.4f);
		A.Life = 1.2f;
		if (S && !S->Info->bBoss && Harm(*S, I.DamageShare, K.From, FVector(0, 0, 1300.f)) && bLoose) { S->PushRest = 0; Toss(*S, FVector(0, 0, 1150.f)); }
		Knock(A, A.At, I.Radius, 260.f, 260.f);
		break;

	case EReaction::CongaShock:
		// From one to the next, up to five of them, and then they all dance.
		Round->Noise("Lightning", A.At);
		A.Life = 1.f;
		A.Guests.Add({ K.Who, A.At });
		{
			FVector From = A.At;
			TArray<FSurfer*> Left = Beside(A.At, I.Radius * 2.f, K.Who, 16);
			while (Left.Num() && A.Guests.Num() < 6)
			{
				int32 Next = 0;
				for (int32 i = 1; i < Left.Num(); ++i) if (FVector::DistSquared2D(Left[i]->Pos, From) < FVector::DistSquared2D(Left[Next]->Pos, From)) Next = i;
				if (FVector::Dist2D(Left[Next]->Pos, From) > I.Radius * 130.f) break;
				From = Left[Next]->Pos;
				A.Guests.Add({ Left[Next]->Id, From });
				Left.RemoveAtSwap(Next);
			}
			for (int32 i = 0; i < A.Guests.Num(); ++i)
			{
				FSurfer* G = Who(A.Guests[i].Id);
				if (!G || (i == 0 && G->Info->bBoss)) continue;
				if (!Harm(*G, i == 0 ? I.DamageShare : G->Info->bBoss ? FMath::Min(I.NeighborShare, I.BossShare) : I.NeighborShare, K.From) || !Loose(*G)) continue;
				if (i > 0 && !C->CanStop(*G)) continue;
				C->Stop(*G, 1.f, false, INDEX_NONE, i == 0);
				G->StopClip = Dances[(A.Seed + i) % 3];
			}
		}
		Round->Noise("SpeakerBeat", A.At);
		break;

	case EReaction::BubbleTrouble:
		Round->Noise("BubbleBlow", A.At);
		if (bLoose && C->Hold(*S, 1.9f, ESurferClip::Bubble, true)) { A.bHolds = true; A.Life = 1.6f; A.Goal = Thickest(A.At, I.Radius * 2.5f, K.Who); }
		break;

	case EReaction::BellyFlop:
		A.Life = 1.6f;
		if (bLoose) { S->PushRest = 0; Toss(*S, FVector(0, 0, 900.f)); }
		else A.Life = 0.f;
		break;

	case EReaction::IceCrack:
		Round->IceBurst(A.At, I.Radius);
		Fx->Splash(A.At + FVector(0, 0, 60), 1.5f, EFxLook::Ice);
		Fx->Burst(A.At + FVector(0, 0, 60), 20, 1.1f, IceBlue, Snowy);
		for (int32 i = 0; i < 7; ++i)
		{
			const float Turn = FMath::DegreesToRadians(A.Seed + i * 51.4f);
			FFxShot Cube;
			Cube.From = A.At + FVector(0, 0, 110); Cube.To = A.At + FVector(FMath::Cos(Turn), FMath::Sin(Turn), 0) * I.Radius * 100.f;
			Cube.Flight = 0.5f; Cube.Arch = 220.f; Cube.Size = 46.f; Cube.Look = EFxLook::Ice; Cube.Trail = 1;
			Fx->Throw(Cube);
		}
		if (S) { S->FrozenUntil = FMath::Min(S->FrozenUntil, Now()); S->Smash = 0.f; } // whatever ice was on him is gone now
		if (S && !S->Info->bBoss && Harm(*S, I.DamageShare, K.From) && bLoose) Toss(*S, FVector(0, 0, 420.f));
		Knock(A, A.At, I.Radius, 430.f, 260.f);
		return;

	case EReaction::BrainFreeze:
		Round->Noise("FreezeHit", A.At, 1.f, 1.3f);
		A.Life = 2.f;
		if (S && !S->Info->bBoss && Harm(*S, I.DamageShare, K.From) && bLoose) { C->Stop(*S, 2.f, false, INDEX_NONE, true); S->StopClip = ESurferClip::Dazed; }
		for (FSurfer* O : Around)
		{
			if (!Harm(*O, O->Info->bBoss ? FMath::Min(I.NeighborShare, I.BossShare) : I.NeighborShare, K.From) || !Loose(*O) || !C->CanStop(*O)) continue;
			C->Stop(*O, 1.1f, false);
			O->StopClip = ESurferClip::Dazed;
		}
		break;

	case EReaction::HailYes:
		Round->Noise("SnowballHit", A.At);
		A.Life = 1.9f;
		if (S && !S->Info->bBoss) Harm(*S, I.DamageShare, K.From);
		break;

	case EReaction::Curling:
	{
		Round->Noise("Slide", A.At, 1.f, 0.8f);
		A.Life = 1.4f;
		const FRoad* R = S && Round->Map().Roads.IsValidIndex(S->Road) ? &Round->Map().Roads[S->Road] : nullptr;
		const FVector2f Down = R ? -R->Forward(S->Along) : FVector2f(1, 0);
		if (S && !S->Info->bBoss && Harm(*S, I.DamageShare, K.From, FVector(Down.X * 900.f, Down.Y * 900.f, 220.f)) && bLoose) { S->PushRest = 0; C->Push(*S, I.Radius * 1.6f, Down); }
		if (!bLoose) Knock(A, A.At, I.Radius, 380.f, 220.f);
		break;
	}

	case EReaction::Popcorn:
		A.Life = 1.5f;
		break;

	case EReaction::HotAirBalloon:
		Round->Noise("BubbleBlow", A.At, 1.f, 0.7f);
		if (bLoose && C->Hold(*S, 2.2f, ESurferClip::Stuffed, true)) { A.bHolds = true; A.Life = 1.8f; A.Goal = Thickest(A.At, I.Radius * 2.f, K.Who); }
		break;

	case EReaction::HotPotato:
		if (bLoose)
		{
			FVector From = A.At;
			for (FSurfer* O : Around) if (Loose(*O) && A.Guests.Num() < 4 && FVector::Dist2D(O->Pos, From) > 90.f) { From = O->Pos; A.Guests.Add({ O->Id, From }); }
			if (A.Guests.Num() && C->Hold(*S, 0.42f * A.Guests.Num() + 0.3f, ESurferClip::Spun, true)) { A.bHolds = true; A.Life = 0.42f * A.Guests.Num(); }
		}
		Round->Noise("BallThrow", A.At);
		break;

	case EReaction::Thundercloud:
		Round->Noise("LightningCloud", A.At, 0.7f);
		A.Life = 3.f; A.Next = 0.35f;
		if (S && !S->Info->bBoss) Harm(*S, I.DamageShare, K.From);
		break;

	case EReaction::MagneticPersonality:
		Round->Noise("BoltCharge", A.At);
		// They stick to a boss too. He just goes on walking.
		A.bHolds = bLoose && C->Hold(*S, 1.8f, ESurferClip::Dazed, true);
		if (A.bHolds || (S && !S->bDead && S->Info->bBoss)) A.Life = 1.5f;
		if (A.Life > 0.f) for (FSurfer* O : Around) if (A.Guests.Num() < 7 && Loose(*O) && C->Hold(*O, 1.8f, ESurferClip::Dropped)) A.Guests.Add({ O->Id, O->Pos });
		break;

	case EReaction::HomeRun:
	{
		Round->Noise("PinballBonk", A.At, 1.f, 0.8f);
		Fx->Burst(A.At + FVector(0, 0, 110), 14, 0.9f, Gold, Snowy, 0.8f);
		// Out over the water, where they came from.
		const FRoad* R = S && Round->Map().Roads.IsValidIndex(S->Road) ? &Round->Map().Roads[S->Road] : nullptr;
		const FVector2f Sea = R ? R->At(0.f) : Flat(A.At) + FVector2f(6000, 0);
		const FVector Out = Way(A.At, FVector(Sea.X, Sea.Y, A.At.Z));
		const FVector Fly = (Out.IsZero() ? FVector(1, 0, 0) : Out) * 900.f + FVector(0, 0, 700.f);
		const bool bUp = S && !S->Info->bBoss && Harm(*S, I.DamageShare, K.From, Fly);
		Knock(A, A.At, I.Radius * 0.6f, 350.f, 220.f);
		if (bUp) { if (bLoose) { S->PushRest = 0; Toss(*S, Fly); } return; }
		if (!S || S->Info->bBoss || S->Info->bFlies || !S->bDead) return;
		// Beaten by it, so he may go as far as the ball: at 1,500 cm/s² down, this is where he lands after that time.
		constexpr float Air = 2.3f;
		const float Far = FMath::Clamp(FVector2f::Distance(Flat(A.At), Sea), 6000.f, 16000.f);
		S->Vel = (Out.IsZero() ? FVector(1, 0, 0) : Out) * Far / Air + FVector(0, 0, 750.f * Air);
		S->GoneAt = Now() + Air;
		S->SpinSpeed = 540.f;
		A.Life = Air + 0.1f;
		break;
	}
	default: return;
	}
	Shows.Add(MoveTemp(A));
}

bool AEndless::Step(FShow& A, float Dt)
{
	const FReactionInfo& I = InfoOf(A.Kind);
	ACrowd* C = Round->Crowd();
	AFxField* Fx = Round->Fx();
	FSurfer* S = Who(A.Who);
	if (S) A.At = S->Pos;
	const bool bUp = S && !S->bDead, bHeld = bUp && A.bHolds && S->Mood == ESurferMood::Held, bBoss = S && S->Info->bBoss;
	const FVector Ground(A.At.X, A.At.Y, C->Ground(Flat(A.At), A.At.Z + 50.f));
	const auto Main = [&](const FVector& Kick) { return bUp && !bBoss && Harm(*S, I.DamageShare, A.From, Kick); };

	switch (A.Kind)
	{
	case EReaction::Popsicle:
	{
		if (A.Step == 1) return A.T < A.Life + BitsLast; // the pieces are still rolling
		if (A.T < A.Life && bUp)
		{
			// Whoever walks into him bumps his nose.
			for (FSurfer* O : Beside(A.At, 1.5f, A.Who, 4))
			{
				if (A.Guests.ContainsByPredicate([O](const FStuck& G) { return G.Id == O->Id; }) || !Loose(*O) || !C->CanStop(*O)) continue;
				A.Guests.Add({ O->Id, O->Pos });
				C->Stop(*O, 0.4f, false);
				Round->Noise("Ram", O->Pos, 0.4f, 1.5f);
				if (A.T >= PopFreezes && A.Next < 0.f) A.Next = A.T; // he rocks on his stick
			}
			if (InRealPop(*C, *S) && Now() < S->StopUntil) S->StopClip = A.T < PopFreezes ? ESurferClip::IcePopFreeze : A.Next >= 0.f && A.T - A.Next < PopBumps && C->Has(*S, ESurferClip::IcePopBump) ? ESurferClip::IcePopBump : ESurferClip::IcePop;
			return true;
		}
		if (S && ACrowd::PopPose(S->StopClip)) S->StopClip = ESurferClip::Hit; // the pop is gone, so nothing may show it around him again
		Round->IceBurst(A.At, I.Radius);
		Fx->Burst(A.At + FVector(0, 0, 80), 24, 1.1f, Flavors[Flavor(A.Who, A.Seed)], Snowy);
		if (Main(FVector(0, 0, 700.f)) && Loose(*S)) { S->StopUntil = Now(); S->PushRest = 0; Toss(*S, FVector(0, 0, 380.f)); }
		Knock(A, A.At, I.Radius, 430.f, 260.f);
		A.Step = 1; A.Start = Ground;
		A.Life = A.T; // from here the bits count
		return Round->Arms()->Art().Has(FlavorBits[Flavor(A.Who, A.Seed)]);
	}

	case EReaction::Geyser:
		for (A.Next -= Dt; A.Next <= 0.f; A.Next += 0.035f)
			Fx->Puff(A.Start + FVector(Dice.FRandRange(-35.f, 35.f), Dice.FRandRange(-35.f, 35.f), 20.f), Dice.FRandRange(40.f, 85.f), Steam, 0.6f, 0.6f, 0.2f, FVector(Dice.FRandRange(-60.f, 60.f), Dice.FRandRange(-60.f, 60.f), Dice.FRandRange(900.f, 1400.f)));
		return A.T < A.Life;

	case EReaction::CongaShock:
		if (A.T < A.Life) return true;
		for (const FStuck& G : A.Guests) if (const FSurfer* O = Who(G.Id); O && !O->bDead) Fx->Confetti(O->Pos + FVector(0, 0, 150), 3);
		return false;

	case EReaction::BubbleTrouble:
		if (A.T < A.Life && bHeld)
		{
			const float P = Eased(A.T / A.Life);
			FVector To = FMath::Lerp(A.Start, A.Goal, P);
			To.Z = C->Ground(Flat(To), To.Z + 500.f) + 340.f * FMath::Min(P * 2.f, 1.f) + 20.f * FMath::Sin(A.T * 6.f);
			S->Vel = (To - S->Pos) / FMath::Max(Dt, 0.001f) * 0.2f;
			S->Pos = To; S->Yaw += 70.f * Dt;
			return true;
		}
		Round->Noise("BubblePop", A.At);
		Round->Splash(Ground, 1.3f);
		if (bHeld) C->LetGo(*S, FVector(0, 0, -500.f));
		Main(FVector(0, 0, 500.f));
		Knock(A, Ground, I.Radius, 420.f, 260.f);
		return false;

	case EReaction::BellyFlop:
		// Up, over, and flat onto the water that isn't there.
		if (A.T < A.Life && bUp && (A.T < 0.3f || S->Mood == ESurferMood::Fly)) return true;
		Round->Noise("CannonSplash", A.At);
		Round->Splash(Ground, 2.f);
		Fx->Ring(Ground, I.Radius * 100.f, FLinearColor(0.35f, 0.75f, 1.f), 0.45f);
		Main(FVector(0, 0, 500.f));
		Knock(A, Ground, I.Radius, 460.f, 300.f);
		return false;

	case EReaction::BrainFreeze:
		return A.T < A.Life && (bUp || A.T < 0.5f);

	case EReaction::HailYes:
		for (A.Next -= Dt; A.Next <= 0.f; A.Next += 0.09f)
		{
			const FVector Cloud = Ground + FVector(Dice.FRandRange(-190.f, 190.f), Dice.FRandRange(-190.f, 190.f), 560.f + Dice.FRandRange(-40.f, 50.f));
			Fx->Puff(Cloud, Dice.FRandRange(110.f, 190.f), Snowy * 0.85f, 0.5f, 0.85f, 0.1f);
			FFxShot Stone;
			Stone.From = Cloud; Stone.To = Ground + FVector(Dice.FRandRange(-1.f, 1.f), Dice.FRandRange(-1.f, 1.f), 0) * I.Radius * 80.f;
			Stone.Flight = 0.3f; Stone.Arch = 0.f; Stone.Size = Dice.FRandRange(20.f, 42.f); Stone.Look = EFxLook::Snow; Stone.Trail = 1;
			// Every third one hits somebody who hasn't had one yet.
			if (++A.Step % 3 == 0)
				for (FSurfer* O : Beside(Ground, I.Radius, A.Who))
				{
					if (A.Done.Contains(O->Id)) continue;
					A.Done.Add(O->Id);
					Stone.To = O->Pos + FVector(0, 0, 120);
					Round->Noise("SnowballHit", O->Pos, 0.6f, 1.2f);
					if (Harm(*O, O->Info->bBoss ? FMath::Min(I.NeighborShare, I.BossShare) : I.NeighborShare, A.From) && Loose(*O) && C->CanStop(*O)) C->Stop(*O, 0.35f, false);
					break;
				}
			Fx->Throw(Stone);
		}
		return A.T < A.Life;

	case EReaction::Curling:
		if (!bUp || A.T >= A.Life || (A.T > 0.3f && S->Mood != ESurferMood::Slide && S->Mood != ESurferMood::Fly)) return false;
		for (A.Next -= Dt; A.Next <= 0.f; A.Next += 0.06f) Fx->Puff(A.At + FVector(0, 0, 15), 34.f, Snowy, 0.5f, 0.8f, 0.15f);
		// Everybody in the way is a pin.
		for (FSurfer* O : Beside(A.At, 1.7f, A.Who))
		{
			if (A.Done.Contains(O->Id) || A.Done.Num() >= 8) continue;
			A.Done.Add(O->Id);
			const FVector Speed = S->Vel.GetSafeNormal2D() * 330.f + Way(A.At, O->Pos) * 200.f + FVector(0, 0, 280.f);
			Round->Noise("BallBounce", O->Pos);
			if (Harm(*O, O->Info->bBoss ? FMath::Min(I.NeighborShare, I.BossShare) : I.NeighborShare, A.From, Speed)) Toss(*O, Speed);
		}
		return true;

	case EReaction::Popcorn:
		if (A.Step < 3 && A.T >= A.Step * 0.5f)
		{
			++A.Step;
			Round->Noise("BubblePop", A.At, 1.f, 1.f + 0.15f * A.Step);
			Fx->Burst(A.At + FVector(0, 0, 40), 12, 0.7f, Corn, Snowy);
			const FVector Hop(Dice.FRandRange(-140.f, 140.f), Dice.FRandRange(-140.f, 140.f), 640.f);
			if (bUp && !bBoss && Harm(*S, I.DamageShare / 3.f, A.From, Hop) && Loose(*S)) { S->PushRest = 0; Toss(*S, Hop); }
			// The ones beside him hop along, a few more with every pop.
			Knock(A, A.At, I.Radius * (0.4f + 0.2f * A.Step), 90.f, 460.f);
		}
		return A.T < A.Life;

	case EReaction::HotAirBalloon:
		if (A.Step == 0 && A.T < A.Life && bHeld)
		{
			const float P = Eased(A.T / A.Life);
			FVector To = FMath::Lerp(A.Start, A.Goal, P);
			To.Z = C->Ground(Flat(To), To.Z + 700.f) + 560.f * Eased(A.T / A.Life * 1.3f);
			S->Vel = FVector::ZeroVector;
			S->Pos = To; S->Yaw += 40.f * Dt;
			for (A.Next -= Dt; A.Next <= 0.f; A.Next += 0.07f) Fx->Puff(To - FVector(0, 0, 30), 30.f, Ember, 0.35f, 0.7f, 0.8f, FVector(0, 0, -260.f));
			return true;
		}
		if (A.Step == 0)
		{
			A.Step = 1; A.Life = A.T + 2.f;
			if (bHeld) { Round->Noise("BubblePop", A.At, 1.f, 0.7f); C->LetGo(*S, FVector(0, 0, -900.f)); return true; }
		}
		if (bUp && S->Mood == ESurferMood::Fly && A.T < A.Life) return true;
		Round->Noise("Squash", A.At);
		Round->FoamPuff(Ground, 1.4f);
		Fx->Ring(Ground, I.Radius * 100.f, Ember, 0.4f);
		Main(FVector(0, 0, 450.f));
		Knock(A, Ground, I.Radius, 460.f, 320.f);
		return false;

	case EReaction::HotPotato:
	{
		constexpr float Leg = 0.42f;
		if (A.Life > 0.f && bHeld && A.Step < A.Guests.Num())
		{
			const FSurfer* To = Who(A.Guests[A.Step].Id);
			const FVector Hands = (To ? To->Pos : A.Guests[A.Step].From) + FVector(0, 0, 170.f);
			const float P = FMath::Clamp((A.T - A.Step * Leg) / Leg, 0.f, 1.f);
			FVector At = FMath::Lerp(A.Start, Hands, P);
			At.Z += 260.f * 4.f * P * (1.f - P);
			S->Pos = At; S->Yaw += 500.f * Dt; S->Vel = FVector::ZeroVector;
			for (A.Next -= Dt; A.Next <= 0.f; A.Next += 0.05f) Fx->Puff(At + FVector(0, 0, 60), 34.f, Ember, 0.35f, 0.7f, 0.7f);
			if (P < 1.f) return true;
			// Ouch, take him away!
			if (FSurfer* O = Who(A.Guests[A.Step].Id); O && !O->bDead)
			{
				A.Done.Add(O->Id);
				if (Harm(*O, I.NeighborShare, A.From) && Loose(*O) && C->CanStop(*O)) { C->Stop(*O, 0.5f, false); O->StopClip = ESurferClip::HotFeet; }
			}
			Round->Noise("BallThrow", At, 1.f, 1.f + 0.1f * A.Step);
			A.Start = At;
			if (++A.Step < A.Guests.Num()) return true;
		}
		const FVector Drop(Dice.FRandRange(-200.f, 200.f), Dice.FRandRange(-200.f, 200.f), 420.f);
		if (bHeld) C->LetGo(*S, Drop);
		Fx->Burst(A.At + FVector(0, 0, 60), 10, 0.7f, Ember, Corn);
		Main(Drop);
		Knock(A, A.At, I.Radius * 0.6f, 300.f, 220.f);
		return false;
	}

	case EReaction::Thundercloud:
	{
		A.Next -= Dt;
		if (A.T >= A.Life || (A.Done.Num() >= 6 && A.Next <= 0.f)) return false;
		const FVector Cloud = Ground + FVector(0, 0, 420.f);
		if (const int32 PuffTick = FMath::FloorToInt(A.T / 0.05f) + 1; PuffTick > A.Step) { A.Step = PuffTick; Fx->Puff(Cloud + FVector(Dice.FRandRange(-90.f, 90.f), Dice.FRandRange(-90.f, 90.f), Dice.FRandRange(-25.f, 35.f)), Dice.FRandRange(75.f, 120.f), FLinearColor(0.1f, 0.12f, 0.2f), 0.4f, 0.9f, 0.f); }
		if (A.Next > 0.f) return true;
		for (FSurfer* O : Beside(Ground, I.Radius * 1.3f, A.Who))
		{
			if (A.Done.Contains(O->Id)) continue;
			A.Done.Add(O->Id);
			A.Next = 0.45f; A.Goal = O->Pos + FVector(0, 0, 110);
			A.Guests.Reset(); A.Guests.Add({ O->Id, Cloud });
			Round->Noise("Lightning", O->Pos, 0.6f, 1.3f);
			if (Harm(*O, O->Info->bBoss ? FMath::Min(I.NeighborShare, I.BossShare) : I.NeighborShare, A.From) && Loose(*O) && C->CanStop(*O)) C->Stop(*O, 0.35f, false);
			break;
		}
		if (A.Next <= 0.f) A.Next = 0.15f; // nobody near, look again in a moment
		return true;
	}

	case EReaction::MagneticPersonality:
		if (A.T < A.Life && bUp)
		{
			// A ball of surfers that rolls on the spot.
			const float Size = S->Info->bBoss ? 170.f * FMath::Max(S->Size, 1.f) : 95.f;
			for (int32 i = 0; i < A.Guests.Num(); ++i)
			{
				FSurfer* O = Who(A.Guests[i].Id);
				if (!O || O->bDead || O->Mood != ESurferMood::Held) continue;
				const float Turn = i * 2.4f + A.T * 4.f, High = A.Guests.Num() > 1 ? float(i) / (A.Guests.Num() - 1) : 0.5f, Wide = FMath::Sin(PI * (0.15f + 0.7f * High));
				const FVector Spot = A.At + FVector(FMath::Cos(Turn) * Wide * Size, FMath::Sin(Turn) * Wide * Size, 20.f + High * Size * 1.8f);
				O->Pos = FMath::Lerp(A.Guests[i].From, Spot, Eased(A.T / 0.35f));
				O->Yaw = FMath::RadiansToDegrees(Turn);
				O->Vel = FVector::ZeroVector;
			}
			if (A.Next <= 0.f) { A.Next = 0.3f; Fx->Ring(Ground, I.Radius * 100.f * (1.f - 0.5f * A.T / A.Life), Magnet, 0.3f); }
			A.Next -= Dt;
			return true;
		}
		Round->Noise("ChainBoom", A.At);
		Fx->Burst(A.At + FVector(0, 0, 90), 18, 1.f, Magnet, Snowy, 0.6f);
		if (bHeld) C->LetGo(*S, FVector(0, 0, 420.f));
		Main(FVector(0, 0, 500.f));
		for (const FStuck& G : A.Guests)
		{
			FSurfer* O = Who(G.Id);
			if (!O || O->bDead) continue;
			A.Done.Add(O->Id);
			const FVector Speed = Way(A.At, O->Pos) * 620.f + FVector(0, 0, 380.f);
			C->LetGo(*O, Speed);
			O->PushRest = Now() + Round->Rule("PushRestSeconds");
			Harm(*O, I.NeighborShare, A.From, Speed);
		}
		Knock(A, A.At, I.Radius, 320.f, 220.f);
		return false;

	case EReaction::HomeRun:
		// Still flying: a little trail, so he can be followed. The crowd takes him away when his time is over, which is when he lands.
		if (S && S->bDead)
		{
			for (A.Next -= Dt; A.Next <= 0.f; A.Next += 0.03f) Fx->Puff(S->Pos, 26.f, Snowy, 0.6f, 0.7f, 0.4f);
			A.Goal = S->Pos;
			if (A.T < A.Life - 0.15f) return true;
		}
		Round->Splash(A.Goal, 2.2f);
		Round->Noise("CannonWave", A.Goal);
		return false;

	default: return false;
	}
}

// ---------------------------------------------------------------- what can be seen

void AEndless::Draw(FPropArt& Art, float Dt)
{
	if (!Round) return;
	if (Crowns.Num() > Round->AllTowers().Num())
		for (auto It = Crowns.CreateIterator(); It; ++It) if (!It.Key().IsValid()) It.RemoveCurrent();
	for (const ATowerActor* T : Round->AllTowers())
	{
		if (!T || T->IsVisualHidden() || T->bTowed || T->IsMergedTower()) continue;
		if (!bCrownAll && (T->Tier[0] <= 2 || T->Tier[1] <= 2)) { if (Crowns.Num()) Crowns.Remove(T); continue; }
		if (!MergedTowers::Whole(*Round, *T)) DrawCrown(*T, Art, Dt);
	}
	bCrownLandNow = false;
	if (Shows.IsEmpty()) return;
	for (FShow& A : Shows) DrawShow(A, Art);
}

void AEndless::DrawShow(FShow& A, FPropArt& Art)
{
	AFxField* Fx = Round->Fx();
	const FSurfer* S = Who(A.Who);
	const FVector At = S ? S->Pos : A.At;
	switch (A.Kind)
	{
	case EReaction::Popsicle:
		if (A.Step == 1) { Art.Put(FlavorBits[Flavor(A.Who, A.Seed)], FTransform(FPropArt::Facing(float(A.Seed % 360)), A.Start), "IcePopBits_Burst", A.T - A.Life + BitsBreak, &A.Memo); break; }
		if (S && !S->bDead && !S->Info->bBoss && !(InRealPop(*Round->Crowd(), *S) && ACrowd::InIcePop(*S)))
		{
			// Without the real ice pop, and for everybody who doesn't fit into it: a round bar of ice on a stick, with him inside.
			const float Size = FMath::Max(S->Size, 0.5f), Grow = FMath::Min(A.T * 7.f, 1.f), Shiver = A.T > A.Life - 0.25f ? 5.f * FMath::Sin(A.T * 90.f) : 0.f;
			const FVector P = At + FVector(Shiver, 0, 0);
			Fx->Beam(P, P + FVector(0, 0, 55.f * Size), 26.f * Size, FLinearColor(0.78f, 0.55f, 0.3f), 0.05f);
			Fx->Beam(P + FVector(0, 0, 50.f * Size), P + FVector(0, 0, (50.f + 185.f * Grow) * Size), 125.f * Size, Flavors[Flavor(A.Who, A.Seed)], 0.2f);
			Fx->Beam(P + FVector(0, 0, (50.f + 185.f * Grow) * Size), P + FVector(0, 0, (50.f + 215.f * Grow) * Size), 95.f * Size, Flavors[Flavor(A.Who, A.Seed)] * 1.15f, 0.25f);
		}
		break;

	case EReaction::CongaShock:
		if (A.T < 0.45f) for (int32 i = 1; i < A.Guests.Num(); ++i)
			Fx->Bolt(A.Guests[i - 1].From + FVector(0, 0, 110), A.Guests[i].From + FVector(0, 0, 110), 14.f, Bolt, A.Seed + i + 10 * FMath::FloorToInt(A.T * 20.f));
		break;

	case EReaction::BubbleTrouble:
		if (S && A.bHolds && S->Mood == ESurferMood::Held) Art.Put("Bubble", FTransform(FPropArt::Facing(S->Yaw), At - FVector(0, 0, 45), FVector(1.15f * FMath::Clamp(A.T * 4.f, 0.3f, 1.f))), "Bubble_Float", A.T, &A.Memo);
		break;

	case EReaction::BrainFreeze:
		for (int32 i = 0; i < 4; ++i)
		{
			const float Turn = A.T * 4.5f + i * PI * 0.5f, Size = S ? FMath::Max(S->Size, 0.5f) : 1.f;
			Fx->Star(At + FVector(FMath::Cos(Turn) * 62.f, FMath::Sin(Turn) * 62.f, 205.f + 8.f * FMath::Sin(A.T * 7.f + i)) * Size, FMath::RadiansToDegrees(Turn), 0.45f * Size, false);
		}
		break;

	case EReaction::Curling:
		if (S && !S->bDead) Fx->Disc(At, 95.f, IceBlue, 0.55f);
		break;

	case EReaction::Thundercloud:
		if (A.Guests.Num() && A.Next > 0.33f) Fx->Bolt(A.Guests[0].From, A.Goal, 12.f, Bolt, A.Seed + A.Done.Num());
		break;

	case EReaction::MagneticPersonality:
		for (int32 i = 0; i < FMath::Min(A.Guests.Num(), 4); ++i)
			if (const FSurfer* O = Who(A.Guests[i].Id); O && !O->bDead && A.T < 0.5f) Fx->Bolt(At + FVector(0, 0, 100), O->Pos + FVector(0, 0, 100), 7.f, Magnet, A.Seed + i + 10 * FMath::FloorToInt(A.T * 15.f));
		break;

	default: break;
	}
}

bool AEndless::DrawRealCrown(const ATowerActor& T, FPropArt& Art, float Dt)
{
	static const FName Full("GoldCrown"), Bare("GoldCrown_NoLegs"), Mid("GoldCrown_Far"), Tiny("GoldCrown_Tiny");
	static const FName MidBare("GoldCrown_FarNoLegs"), TinyBare("GoldCrown_TinyNoLegs"), Land("GC_Land"), Kick("GC_Kick");
	constexpr float CrownLands = FCrown::Landing;
	if (!Art.HasModel(Full)) return false;
	const bool bBoth = T.Tier[0] >= 6 && T.Tier[1] >= 6;
	const FIntPoint Look = LookOf(Round, T);
	FCrown& C = Crowns.FindOrAdd(&T);
	const int32 Path = Look.X == 6 && Look.Y == 2 ? 0 : Look.X == 2 && Look.Y == 6 ? 1 : INDEX_NONE;
	if (C.Path != Path)
	{
		C.Path = Path;
		C.Anchor = C.Part = INDEX_NONE;
		if (Path != INDEX_NONE) for (int32 i = 0; i < UE_ARRAY_COUNT(CrownPlaces); ++i)
		{
			const FCrownPlace& P = CrownPlaces[i];
			if (P.Tower != T.Info->Name || P.First != Path) continue;
			C.Anchor = i;
			C.Part = T.Pieces.IndexOfByPredicate([&P](const ATowerActor::FPiece& X) { return X.Name == P.Part; });
			break;
		}
	}
	const int32 Part = C.Part;
	const FCrownPlace* Place = C.Anchor != INDEX_NONE && T.IsPieceVisible(Part) ? &CrownPlaces[C.Anchor] : nullptr;
	if (C.T < 0.f || bCrownLandNow) { C.T = 0.f; C.bHit = false; } else C.T += Dt;
	// Smaller until both paths are finished, as the crown of light was.
	const float BaseSize = CrownSize * (bBoth ? 1.f : 0.65f);
	const float Size = BaseSize * T.ViewSize;
	FTransform At;
	if (Place)
	{
		// The art has its front at -Y, like the towers' own parts.
		At = FTransform(FQuat(-Place->Turn.X, Place->Turn.Y, -Place->Turn.Z, Place->Turn.W), FVector(Place->At.X, -Place->At.Y, Place->At.Z) * 100., FVector(Place->Size * (T.IsInstanced() ? BaseSize : Size))) * T.PieceWorldTransform(Part);
	}
	else
	{
		// A tower without a place of its own, or one that doesn't show its finished shape: on top of whatever it shows.
		const float Top = float(T.VisibleTopZ());
		At = FTransform(T.GetActorQuat(), FVector(T.GetActorLocation().X, T.GetActorLocation().Y, Top > 0.f ? Top : T.GetActorLocation().Z + 1300.f), FVector(Size));
	}
	const bool bLands = C.T < CrownLands;
	if (!bLands && (!Place || Place->bHovers))
	{
		const double H = Now() + T.GetActorLocation().X * 0.01;
		At.AddToTranslation(FVector(0, 0, (Place ? 25.f : 60.f) + 18.f * float(FMath::Sin(H * 1.7))) * Size);
		At.SetRotation(At.GetRotation() * FQuat(FVector::ForwardVector, 0.05f * float(FMath::Sin(H * 1.1))));
	}
	if (bLands && !C.bHit && C.T >= CrownHits)
	{
		C.bHit = true;
		Round->Noise("Ram", At.GetLocation(), 0.8f, 0.6f);
		Round->Fx()->Burst(At.GetLocation(), 14, 0.9f, Gold, FLinearColor(0.93f, 0.85f, 0.62f));
	}
	// From far away the lighter ones, and the legs keep still.
	const FViewCull& View = FViewCull::Current(Round->GetWorld());
	const double FarSq = View.bHasCamera ? FVector::DistSquared(View.Eye, At.GetLocation()) : 0.;
	const bool bLegs = !(Place && Place->bNoLegs);
	const FName FarPiece = bLegs ? Mid : MidBare, TinyPiece = bLegs ? Tiny : TinyBare;
	if (!bLands && FarSq > FMath::Square(15000.) && Art.HasModel(TinyPiece)) Art.Put(TinyPiece, At);
	else if (!bLands && FarSq > FMath::Square(6000.) && Art.HasModel(FarPiece)) Art.Put(FarPiece, At);
	else if (!bLegs && Art.HasModel(Bare)) Art.Put(Bare, At, Land, FMath::Min(C.T, CrownLands), &C.Memo, T.ViewSeen);
	else if (bLands) Art.Put(Full, At, Land, C.T, &C.Memo, T.ViewSeen);
	else if (bCrownKicks) Art.Put(Full, At, Kick, C.T - CrownLands, &C.Memo, T.ViewSeen);
	else Art.Put(Full, At, Land, CrownLands, &C.Memo, T.ViewSeen);
	return true;
}

void AEndless::DrawCrown(const ATowerActor& T, FPropArt& Art, float Dt)
{
	if (DrawRealCrown(T, Art, Dt)) return;
	// On top of whatever the tower shows right now.
	const float Top = float(T.VisibleTopZ());
	const bool bBoth = T.Tier[0] >= 6 && T.Tier[1] >= 6;
	const float R = bBoth ? 130.f : 85.f, High = bBoth ? 150.f : 95.f, Turn = bBoth ? float(FMath::Fmod(Now() * 0.6, 2.0 * PI)) : 0.f;
	const FVector C(T.GetActorLocation().X, T.GetActorLocation().Y, (Top > 0.f ? Top : T.GetActorLocation().Z + 1300.f) + 45.f);
	const auto On = [&](float Step, float Wide, float Up) { const float A = Turn + Step * 2.f * PI / 10.f; return C + FVector(FMath::Cos(A) * Wide, FMath::Sin(A) * Wide, Up); };
	AFxField* Fx = Round->Fx();
	for (int32 i = 0; i < 10; ++i)
	{
		Fx->Beam(On(i, R, 0), On(i + 1, R, 0), 34.f, Gold, 0.35f);
		// Up and down, like a paper crown.
		const bool bTip = i % 2 == 0;
		Fx->Beam(On(i, bTip ? R * 1.15f : R, bTip ? High : 30.f), On(i + 1, bTip ? R : R * 1.15f, bTip ? 30.f : High), 22.f, Gold, 0.35f);
		if (bTip && bBoth) Fx->Star(On(i, R * 1.18f, High + 12.f), FMath::RadiansToDegrees(Turn) + i * 36.f, 0.5f, false);
	}
}
