// The crowd of Road Trip comes in groups. Everybody in a group is the same kind in the same clothes, keeps a place in it, and there is always room between two groups to drive through.
// A few groups at a time come at the car. The others stop a little way off and wait for their turn, so there is always a front to drive into and a way around it.
#include "TripFoes.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "RoadTrip.h"
#include "TripSettings.h"

namespace
{
	/** The ones who come in groups, how many of them, how far apart they stand in cm and how much faster than alone they walk together. Everybody else has a job and comes alone. */
	struct FGroupKind { float First, PerHeat, Most, Apart, Pace; };
	const FGroupKind* GroupOf(FName Who)
	{
		static const TMap<FName, FGroupKind> All = {
			{ "Surfer", { 9.f, 1.7f, 26.f, 165.f, 1.35f } },
			{ "SmallSurfer", { 10.f, 2.f, 32.f, 125.f, 1.3f } },
			{ "SurferNoodles", { 7.f, 1.f, 18.f, 165.f, 1.25f } },
			{ "RubberSurfer", { 5.f, .6f, 12.f, 230.f, 1.35f } },
			{ "SurferKitchen", { 3.f, .35f, 8.f, 250.f, 1.15f } },
			{ "CarHunter", { 4.f, .5f, 11.f, 210.f, 1.25f } } };
		return All.Find(Who);
	}

	/** Where number i of a group stands: X is forward. Every kind has a shape of its own, so they can be told apart from far away. */
	FVector2f SpotIn(FName Who, int32 i, int32 Many, float Apart)
	{
		// Children walk to school two by two.
		if (Who == "SmallSurfer") return FVector2f((Many * .25f - i / 2) * Apart, (i % 2 ? .5f : -.5f) * Apart * 1.1f);
		// Noodles are a wall of two rows.
		if (Who == "SurferNoodles") { const int32 Wide = FMath::Max((Many + 1) / 2, 1); return FVector2f((i / Wide ? -.5f : .5f) * Apart, (i % Wide - (Wide - 1) * .5f) * Apart); }
		// Geese and pots and pans come as an arrow.
		if (Who == "CarHunter" || Who == "SurferKitchen") { const int32 Row = (i + 1) / 2; return FVector2f((Many * .25f - Row) * Apart * .8f, (i % 2 ? 1.f : -1.f) * Row * Apart * .75f); }
		// The others are a round bunch.
		const float R = Apart * .56f * FMath::Sqrt(i + .5f), A = i * 2.39996f;
		return FVector2f(R * FMath::Cos(A), R * FMath::Sin(A));
	}
}

bool FTripFoes::InGroups(FName Who) { return TripSettings::bGroups && GroupOf(Who); }

int32 FTripFoes::GroupSize(const ARoadTrip& Trip, FName Who) const
{
	const FGroupKind* K = GroupOf(Who);
	return K ? FMath::Max(3, FMath::RoundToInt(FMath::Min(K->First + K->PerHeat * Trip.Heat(), K->Most) * TripSettings::GroupSize)) : 1;
}

FVector2f FTripFoes::Place(const FTripGroup& G, const FVector2f& Spot) { return G.At + G.Way * Spot.X + FVector2f(-G.Way.Y, G.Way.X) * Spot.Y; }

FTripGroup& FTripFoes::Found(ARoadTrip& Trip, FName Who, const FVector2f& At, int32 Many)
{
	const FGroupKind& K = *GroupOf(Who);
	FTripGroup& G = Groups.AddDefaulted_GetRef();
	G.Id = ++LastGroup; G.Kind = Who; G.At = At; G.Many = Many;
	G.Way = (Soon(Trip, 0.f) - At).GetSafeNormal();
	G.Look = Trip.Dice.RandRange(0, 1000);
	G.Pace = FGameData::Get().Enemy(Who).Speed * 100.f * K.Pace;
	for (int32 i = 0; i < Many; ++i)
	{
		const FVector2f Spot = SpotIn(Who, i, Many, K.Apart);
		G.Wide = FMath::Max(G.Wide, Spot.Size());
		G.Free.Add(Spot);
	}
	return G;
}

void FTripFoes::Join(ARoadTrip& Trip, FTripGroup& G, FSurfer& S)
{
	// The first places are filled first, so a small group isn't full of holes.
	const FVector2f Spot = G.Free[0];
	G.Free.RemoveAt(0);
	Mates.Add(S.Id, { G.Id, Spot });
	const int32 Looks = Trip.Surfers->Kind(S).Looks.Num();
	if (Looks > 0) S.Model = G.Look % Looks;
	S.Look = .5f + (S.Look - .5f) * .6f;
	++G.Alive;
}

FTripGroup* FTripFoes::SendGroup(ARoadTrip& Trip, FName Who, const FVector2f& At, int32 Many, bool bRush)
{
	if (!InGroups(Who)) { for (int32 i = 0; i < Many; ++i) { const float A = i * 2.4f, R = 90.f * FMath::Sqrt(float(i)); Trip.Send(Who, At + FVector2f(FMath::Cos(A), FMath::Sin(A)) * R); } return nullptr; }
	FTripGroup& G = Found(Trip, Who, At, Many);
	if (bRush) G.State = ETripGroup::Rush;
	for (int32 i = 0; i < Many; ++i) { const FVector2f P = Place(G, G.Free[0]); Join(Trip, G, Trip.Send(Who, P)); }
	return &G;
}

FVector2f FTripFoes::Opening(ARoadTrip& Trip, float Least, float Most) const
{
	// Ahead of a car that drives, all around one that stands. Of a few places the one furthest from every other group is best.
	const float Drive = float(Trip.Buggy->GetState().Velocity.Size2D()), Arc = Drive < 450.f ? 180.f : 62.f;
	FVector2f Best = Trip.Ahead(Most); float Room = -1.f;
	for (int32 i = 0; i < 9; ++i)
	{
		const float A = FMath::DegreesToRadians(Trip.Dice.FRandRange(-Arc, Arc)), R = Trip.Dice.FRandRange(Least, Most) + FMath::Min(Drive * .01f, 25.f);
		FVector2f P = Trip.Ahead(R * FMath::Cos(A), R * FMath::Sin(A));
		if (const FTripBoss* King = KingsCourt()) if (FVector2f::Distance(P, King->Middle) < King->Court + 500.f) P = King->Middle + (P - King->Middle).GetSafeNormal() * (King->Court + Trip.Dice.FRandRange(600.f, 2200.f));
		float Near = 1e9f;
		for (const FTripGroup& G : Groups) Near = FMath::Min(Near, FVector2f::Distance(G.At, P) - G.Wide);
		if (Near > Room) { Room = Near; Best = P; }
	}
	return Best;
}

int32 FTripFoes::FrontNow(const ARoadTrip& Trip) const { return FMath::RoundToInt((TripSettings::Front + TripSettings::FrontGrows * Trip.Heat()) * (Trip.BossId ? .3f : 1.f)); }

bool FTripFoes::StepBack(ARoadTrip& Trip, FSurfer& S, float Metres)
{
	if (Metres < 8.5f || Metres > 24.f || S.bSwinging || Pressing <= FrontNow(Trip) * 1.35f || !InGroups(S.Info->Name)) return false;
	const FVector2f Here = Soon(Trip, 0.f), Out = (S.Flat() - Here).GetSafeNormal();
	FTripGroup* G = Groups.FindByPredicate([&S](const FTripGroup& X) { return X.bGathers && X.Kind == S.Info->Name && X.Free.Num() && FVector2f::Distance(X.At, S.Flat()) < 3000.f; });
	if (!G)
	{
		G = &Found(Trip, S.Info->Name, Here + Out * (TripSettings::GroupHold * 100.f + Trip.Dice.FRandRange(200.f, 900.f)), GroupSize(Trip, S.Info->Name));
		G->bGathers = true; G->State = ETripGroup::Wait;
	}
	const int32 Model = S.Model;
	Join(Trip, *G, S);
	S.Model = Model; // nobody changes clothes in plain sight
	--Pressing;
	return true;
}

void FTripFoes::Rejoin(ARoadTrip& Trip, FSurfer& S)
{
	// Whoever the car has left behind meets others of his kind, and they turn up ahead together.
	FTripGroup* G = Groups.FindByPredicate([&S](const FTripGroup& X) { return X.bGathers && X.Kind == S.Info->Name && X.Free.Num(); });
	if (!G)
	{
		G = &Found(Trip, S.Info->Name, Opening(Trip, 52.f, 74.f), GroupSize(Trip, S.Info->Name));
		G->bGathers = true;
	}
	Join(Trip, *G, S);
	const FVector2f P = Place(*G, Mates[S.Id].Spot);
	Trip.Surfers->SetMood(S, ESurferMood::GetUp);
	S.Pos = S.Was = FVector(P.X, P.Y, Trip.FloorAt(P));
	S.bSwinging = false;
}

void FTripFoes::MoveGroups(ARoadTrip& Trip, float Dt)
{
	ACrowd& C = *Trip.Surfers;
	const FVector2f Here = Soon(Trip, 0.f), Motion = Soon(Trip, 1.f) - Here;
	const float Drive = Motion.Size();
	// Who is still there, and how many have the car to themselves right now.
	TMap<int32, int32> Count;
	Pressing = 0;
	for (const FSurfer& S : C.Surfers)
	{
		if (S.bDead || S.Info->bBoss) continue;
		const FTripMate* M = Mates.Find(S.Id);
		if (M) ++Count.FindOrAdd(M->Group);
		else if (FVector2f::DistSquared(S.Flat(), Here) < 1800.f * 1800.f) ++Pressing;
	}
	if ((MatesIn -= Dt) < 0.f)
	{
		MatesIn = 1.f;
		for (auto It = Mates.CreateIterator(); It; ++It) if (!C.Find(It.Key()) || !Groups.ContainsByPredicate([&](const FTripGroup& G) { return G.Id == It.Value().Group; })) It.RemoveCurrent();
	}
	int32 Rushing = 0;
	for (FTripGroup& G : Groups) { G.Alive = Count.FindRef(G.Id); if (G.State == ETripGroup::Rush) Rushing += G.Alive; }
	const float Hold = TripSettings::GroupHold * 100.f;
	FTripGroup* Next = nullptr; float Longest = 0.f;
	for (FTripGroup& G : Groups)
	{
		G.Time += Dt;
		if (G.bGathers && G.Time > 2.5f) G.bGathers = false;
		const FVector2f To = Here - G.At;
		const float Far = To.Size();
		// Left behind, all of them together turn up ahead again.
		if (Far > 12800.f || (Far > 5200.f + G.Wide && Drive > 700.f && FVector2f::DotProduct(To, Motion) > 0.f))
		{
			G.At = Opening(Trip, 52.f, 74.f); G.Way = (Here - G.At).GetSafeNormal(); G.State = ETripGroup::Come; G.Time = 0.f;
			continue;
		}
		const FVector2f Aim = To + Motion * FMath::Min(Far / 2200.f, 1.3f);
		const float Turn = FMath::FindDeltaAngleRadians(FMath::Atan2(G.Way.Y, G.Way.X), FMath::Atan2(Aim.Y, Aim.X)), Most = (G.State == ETripGroup::Rush ? 2.2f : 1.1f) * Dt;
		G.Way = G.Way.GetRotated(FMath::RadiansToDegrees(FMath::Clamp(Turn, -Most, Most)));
		float Pace = 0.f;
		if (G.State == ETripGroup::Come)
		{
			Pace = G.Pace;
			if (Far < Hold + G.Wide * .5f) { G.State = ETripGroup::Wait; G.Waited = 0.f; }
		}
		else if (G.State == ETripGroup::Wait)
		{
			G.Waited += Dt;
			if (Far > Hold * 1.35f + G.Wide) G.State = ETripGroup::Come;
			// Geese don't wait for anybody, and the closest of the others goes first.
			const float Patience = G.Waited + (G.Kind == "CarHunter" ? 100.f : 0.f) + FMath::Max(0.f, 3000.f - Far) * .002f;
			if (Patience > Longest) { Longest = Patience; Next = &G; }
		}
		else
		{
			Pace = G.Pace * 1.3f;
			if (Far < 1000.f + G.Wide * .5f || G.Time > 9.f) G.State = ETripGroup::Loose;
		}
		if (G.State == ETripGroup::Loose || (G.Alive < 3 && !G.bGathers)) { G.State = ETripGroup::Loose; continue; }
		G.At += G.Way * (Pace * TripSettings::Speed * Dt);
	}
	// Room between them, always. That's where the car goes through.
	const FTripBoss* King = KingsCourt();
	if (King) for (FTripGroup& G : Groups)
	{
		const FVector2f Out = G.At - King->Middle;
		const float Least = King->Court + G.Wide + 150.f;
		if (Out.Size() < Least) { G.At += Out.GetSafeNormal() * FMath::Min(Least - Out.Size(), 900.f * Dt); G.State = ETripGroup::Wait; }
	}
	const float Lane = TripSettings::GroupGap * 100.f;
	for (int32 i = 0; i < Groups.Num(); ++i) for (int32 k = 0; k < i; ++k)
	{
		FTripGroup& A = Groups[i]; FTripGroup& B = Groups[k];
		if (A.State == ETripGroup::Loose || B.State == ETripGroup::Loose) continue;
		const FVector2f Gap = A.At - B.At;
		const float Len = FMath::Max(Gap.Size(), 1.f), Over = A.Wide + B.Wide + Lane - Len;
		if (Over <= 0.f) continue;
		const FVector2f Push = Gap / Len * FMath::Min(Over, 420.f * Dt) * .5f;
		if (A.State != ETripGroup::Rush) A.At += Push;
		if (B.State != ETripGroup::Rush) B.At -= Push;
	}
	const int32 Room = FrontNow(Trip);
	if (Next && !King && Pressing + Rushing < Room && Trip.News.RoundSeconds >= NextRush)
	{
		NextRush = Trip.News.RoundSeconds + .35f;
		Next->State = ETripGroup::Rush; Next->Time = 0.f;
	}
	Groups.RemoveAll([](const FTripGroup& G) { return G.State == ETripGroup::Loose; });
}

bool FTripFoes::March(ARoadTrip& Trip, FSurfer& S, float Dt)
{
	const FTripMate* M = Mates.Find(S.Id);
	if (!M || S.bSwinging) return false;
	FTripGroup* G = Groups.FindByPredicate([M](const FTripGroup& X) { return X.Id == M->Group; });
	if (!G) { Mates.Remove(S.Id); return false; }
	const FVector2f Here = Soon(Trip, 0.f), Goal = Place(*G, M->Spot), Go = Goal - S.Flat();
	const float Far = FVector2f::Distance(Here, S.Flat()), Off = Go.Size();
	if (Off > 3500.f)
	{
		// The group has moved on to somewhere ahead, out of sight. So has he.
		Trip.Surfers->SetMood(S, ESurferMood::GetUp);
		S.Pos = S.Was = FVector(Goal.X, Goal.Y, Trip.FloorAt(Goal));
		S.MoodTime = 0.f;
		return true;
	}
	// A car this close is everybody's own business.
	if (Far < 750.f) return false;
	const float Least = G->Pace * TripSettings::Speed * S.WalkShare(Trip.Surfers->Clock()), Pace = FMath::Min(Off * 3.f, Least * 1.7f);
	if (Off > 45.f) Walk(Trip, S, Go / Off, Pace, Dt);
	else { S.Vel = FVector::ZeroVector; Trip.Surfers->Play(S, G->State == ETripGroup::Wait && S.Id % 4 == 0 ? ESurferClip::Cheer : ESurferClip::Idle); }
	S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(G->Way.Y, G->Way.X));
	return true;
}

void FTripFoes::ShowDanger(ARoadTrip& Trip)
{
	// Whoever can do something special stands on a bright spot, so one look finds him among a hundred others.
	if (TripSettings::Spots <= 0.f) return;
	const FVector Here = Trip.Buggy->GetActorLocation();
	for (const auto& Each : Minds)
	{
		const FTripMind& M = Each.Value;
		const FSurfer* S = Trip.Surfers->Find(Each.Key);
		if (!S || S->bUnder || FVector::DistSquared2D(S->Pos, Here) > 6500. * 6500.) continue;
		const bool bElite = M.Twist != ETripTwist::None;
		if (!bElite && (M.Job == ETripJob::None || M.Job == ETripJob::Link || M.Job == ETripJob::Ring || M.Job == ETripJob::Run || (M.Job == ETripJob::Hide && M.State == 0))) continue;
		const FLinearColor Color = bElite ? TwistColor(M.Twist) : M.Job == ETripJob::Steal || M.Job == ETripJob::Dress ? FLinearColor(1.f, .8f, .05f) : FLinearColor(1.f, .02f, .35f);
		const FVector At(S->Pos.X, S->Pos.Y, S->Pos.Z - S->Lift);
		const float Wide = (bElite ? 190.f : 135.f) * FMath::Max(S->Size, 1.f) * TripSettings::Spots;
		Trip.Effects->Disc(At, Wide, Color, .55f);
		Trip.Effects->Disc(At + FVector(0, 0, 4), Wide * .62f, FLinearColor(1.f, .95f, .9f), .3f);
	}
}
