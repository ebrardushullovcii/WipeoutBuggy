// The second lot of souvenirs and the rules from bosses: each one does something, the bad side costs something but never the trip, and all of it goes on after a break.
#include "TripMore.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "TripCurios2.h"
#include "TripLadders.h"
#include "TripSave.h"

static FTripMore Curios2("curios2", [](FTripCheck& Say)
{
	const TArray<FName>& All = TripCurios2::Names();
	const auto Str = [](const FString& S) { return std::string(TCHAR_TO_UTF8(*S)); };
	Say(All.Num() == 28, "there are 20 souvenirs and 8 rules");
	for (const FName N : All)
	{
		const FTripPart* P = TripCards::Find(N);
		const bool bKind = P && P->Kind == (TripCurios2::IsRule(N) ? ETripCard::Rule : ETripCard::Souvenir);
		const bool bGoal = P && FTripBook::Get().Goals().ContainsByPredicate([&](const FTripGoal& G) { return G.Opens.Contains(P->Title); });
		if (!bKind || !bGoal) Say(false, Str(N.ToString()) + (bKind ? " has no challenge" : " has no row in trip_cards.csv"));
	}

	// Alone, one after the other, with a car that does everything now and then.
	const auto Play = [&](ARoadTrip* T, FName Who, float Seconds)
	{
		FTripMoves M;
		for (int32 i = 0; i < int32(Seconds * 60.f); ++i)
		{
			if (T->IsPicking()) T->Choose(0);
			if (Who != "EmergencyLane") T->HealCar(T->CarMax());
			const int32 k = i % 600;
			M = FTripMoves();
			M.At = T->Car()->GetActorLocation(); M.C = FVector2f(M.At.X, M.At.Y);
			const FVector F = T->Car()->GetActorForwardVector();
			if (i % 600 == 599 && getenv("TRIP_SAY")) std::printf("      %s: %d near, %d alive, health %.0f of %.0f, second %.0f\n", Str(Who.ToString()).c_str(), T->Crowd()->Gather(FVector2f(T->Car()->GetActorLocation().X, T->Car()->GetActorLocation().Y), 3000.f).Num(), T->Crowd()->Alive(), T->CarHealth(), T->CarMax(), T->News.RoundSeconds);
			// Half the time in bends.
			const float Turn = FMath::Atan2(float(F.Y), float(F.X)) + (k < 300 ? 0.f : .03f * (k - 300));
			M.Way = FVector2f(FMath::Cos(Turn), FMath::Sin(Turn));
			M.Speed = k >= 480 && k < 560 ? 0.f : 24.f; M.Pace = M.Speed / 26.f; M.bBoost = k > 60 && k < 160;
			M.Kills = 3; M.Rams = k % 40 == 0; M.Levels = k == 30; M.Hurt = k == 590 ? .05f : 0.f;
			if (k == 200) { M.bLanded = M.bClean = true; M.Air = 1.f; }
			PretendTripMoves = &M;
			Say.World->Step(1.f / 60.f);
			PretendTripMoves = nullptr;
		}
	};
	const TSet<FName> Price = { "WaspNest", "PaperCrown", "GooseInTheBack", "FireworkCrate", "SundaeDash", "PawnShark", "GlassDuck", "DiscountGas", "Megaphone", "BlackCat" };
	ARoadTrip* T = Say.Open(5);
	Say.Drive(T, 40.f);
	for (const FName N : All)
	{
		T->Meta.Strip(*T);
		TheTripCurios2().Start(*T);
		T->Meta.Refresh(*T);
		const auto Adds = [&](FName Stat) { float V = 0.f; TheTripCurios2().Stats(*T, [&](FName S, float A) { if (S == Stat) V += A; }); return V; };
		T->Meta.Give(*T, N, 1);
		if (N == "EmergencyLane") // nobody can hurt the car right after the cards
		{
			for (int32 i = 0; i < 20; ++i) { T->HealCar(T->CarMax()); const float Was = T->CarHealth(); T->HurtCar(T->CarMax() * .01f, TEXT("Test")); if (T->CarHealth() < Was) break; Play(T, "All", .5f); }
			T->HealCar(T->CarMax()); for (int32 i = 0; i < 400 && T->CarHealth() > T->CarMax() * .25f; ++i) T->HurtCar(T->CarMax() * .01f, TEXT("Test"));
		}
		Play(T, N, N == "EmergencyLane" ? 1.f : N == "PawnShark" ? 66.f : N == "BlackCat" ? 60.f : 40.f);
		const int32 Went = TripCurios2::Went.FindRef(N);
		Say(Went > 0 && !T->IsOver(), Str(N.ToString()) + " does something (" + std::to_string(Went) + " times)");
		if (N == "PaperCrown") Say(Adds("DamageTaken") > .2f && T->Meta.Sum("DamageTaken") != 0.f, "the crown has a price");
		else if (N == "Megaphone") Say(Adds("Crowd") > .1f, "the megaphone has a price");
		else if (Price.Contains(N) && N != "SundaeDash" && N != "BlackCat") Say(TripCurios2::Bad.FindRef(N) > 0, Str(N.ToString()) + " has a price");
	}

	// Everything at once, three copies of each. Nothing may break, and the price never ends a trip.
	for (const FName N : All) T->Meta.Give(*T, N, TripCurios2::IsRule(N) ? 1 : 3);
	T->HealCar(T->CarMax());
	TripCurios2::Price = 3.f; TripCurios2::Pace = 3.f;
	Play(T, "All", 45.f);
	TripCurios2::Price = TripCurios2::Pace = 1.f;
	Say(!T->IsOver() && T->CarHealth() > 0.f, "all of them together, three times each, and the car is still there");

	// A break. What counts, lies around or runs out is still there afterwards.
	FJsonObject Before, After;
	TheTripCurios2().Keep(Before);
	Say(Before.Values.Num() == All.Num(), "each of them is in the saved trip");
	FTripSave::Forget();
	Say(FTripSave::Keep(*T) && FTripSave::Has(), "the trip is saved");
	FTripSave::GoOnNext();
	T = Say.Open(5);
	TheTripCurios2().Keep(After);
	int32 Same = 0;
	for (const FName N : All)
	{
		const TArray<TSharedPtr<FJsonValue>>* A = nullptr; const TArray<TSharedPtr<FJsonValue>>* B = nullptr;
		bool b = T && Before.TryGetArrayField(N.ToString(), A) && After.TryGetArrayField(N.ToString(), B) && A->Num() == B->Num();
		if (b) for (int32 i = 0; i < A->Num(); ++i) b = b && FMath::Abs((*A)[i]->AsNumber() - (*B)[i]->AsNumber()) < .6 ;
		Same += b;
		if (!b) std::printf("      not the same: %s\n", Str(N.ToString()).c_str());
	}
	Say(Same == All.Num(), "all of them go on where they were");
	FTripSave::Forget();

	TheTripCurios2().Leave();
	FJsonObject Gone;
	TheTripCurios2().Keep(Gone);
	Say(Gone.Values.Num() == 0 && TripCurios2::Went.Num() == 0, "nothing stays for the next trip");
});
