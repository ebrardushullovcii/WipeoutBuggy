// Recipes (TripRecipes.cpp): every row is right, every one is found by carrying its two things and does something, and a break keeps them.
#include "TripMore.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "TripLadders.h"
#include "TripRecipes.h"
#include "TripSave.h"
#include <set>

static FTripMore Recipes("recipes", [](FTripCheck& Say)
{
	FTripBook& Book = FTripBook::Get();
	const auto Str = [](const FString& S) { return std::string(TCHAR_TO_UTF8(*S)); };
	const FString Was = Book.Text();
	Book.Forget(); Book.OpenAll(); FTripSave::Forget(); TripRecipes::Reload();
	const TArray<TripRecipes::FRow>& All = TripRecipes::All();
	std::set<std::string> Seen, Pairs;
	for (const TripRecipes::FRow& R : All)
	{
		const FTripPart* A = TripCards::Find(R.A); const FTripPart* B = TripCards::Find(R.B);
		const bool bA = (A && A->Kind == ETripCard::Stunt) || FGameData::Get().Table(TEXT("weapons")).Find(R.A), bB = B && B->Kind == ETripCard::Souvenir;
		if (!bA || !bB || R.Hint.IsEmpty() || R.What.IsEmpty()) Say(false, Str(R.Name.ToString()) + " has two things, words and a hint");
		if (!Seen.insert(Str(R.When.ToString() + R.Do.ToString())).second) Say(false, Str(R.Name.ToString()) + " does what another one does");
		if (!Pairs.insert(Str(R.A.ToString())).second || !Pairs.insert(Str(R.B.ToString())).second) Say(false, Str(R.Name.ToString()) + " shares a thing with another one");
	}
	Say(All.Num() == 36, "there are 36 recipes");

	// Everything a car can do within ten seconds, over and over.
	const auto Play = [&](ARoadTrip* T, float Seconds)
	{
		FTripMoves M;
		for (int32 i = 0; i < int32(Seconds * 60.f); ++i)
		{
			if (T->IsPicking()) T->Choose(0);
			T->HealCar(T->CarMax());
			const int32 k = i % 600;
			M = FTripMoves();
			M.At = T->Car()->GetActorLocation(); M.C = FVector2f(M.At.X, M.At.Y);
			const FVector F = T->Car()->GetActorForwardVector(); M.Way = FVector2f(F.X, F.Y).GetSafeNormal();
			M.Speed = 25.f; M.Pace = .95f; M.bBoost = k > 60 && k < 200; M.Kills = 3; M.Rams = k % 5 == 0; M.Shaves = k % 6 == 0;
			M.Levels = k == 30; M.Hurt = k == 400 ? .05f : 0.f; M.Circles = k == 250; M.Flips = k == 300; M.bLanded = k == 300; M.Air = k == 300 ? 1.5f : 0.f; M.Drift = k == 350 ? 2.f : 0.f;
			if (k == 450) T->Meta.Count("Chests", 1.f);
			PretendTripMoves = &M;
			// The one that waits for a drift in progress looks at the car itself.
			T->Car()->bAutoDrive = true; T->Car()->AutoInput.Throttle = 1.f; T->Car()->AutoInput.bDrift = k > 480; T->Car()->AutoInput.Steer = k > 480 ? 1.f : .1f;
			Say.World->Step(1.f / 60.f);
		}
		PretendTripMoves = nullptr;
	};

	// Each one alone: it's found, it says so once, and it does something to the crowd or the car.
	ARoadTrip* T = Say.Open(4); Say.Drive(T, 20.f);
	int32 Found = 0, Does = 0;
	for (const TripRecipes::FRow& R : All)
	{
		T->Meta.Strip(*T);
		const auto Give = [&](FName N) { if (TripCards::Find(N)) T->Meta.Give(*T, N, 1); else { T->Weapons->Load.Give(N, 1); } };
		Give(R.A);
		Say.Drive(T, .6f);
		const bool bEarly = TripRecipes::Known(R.Name), bSmell = TripRecipes::ForCard(R.B).Len() > 0;
		Give(R.B);
		for (int32 i = 0; i < 6 && (!i || !TripRecipes::Known(R.Name)); ++i) Say.Drive(T, .6f); // a chest or a level on the way holds everything up
		const bool bFound = !bEarly && bSmell && TripRecipes::Known(R.Name);
		Found += bFound;
		const int32 Before = TripRecipes::Went.FindRef(R.Name);
		for (int32 Try = 0; Try < 3 && TripRecipes::Went.FindRef(R.Name) <= Before; ++Try) Play(T, 13.5f); // some come every twelve, and some need somebody close by
		const bool bDoes = TripRecipes::Went.FindRef(R.Name) > Before;
		Does += bDoes;
		if (!bFound || !bDoes) Say(false, Str(R.Name.ToString()) + (bFound ? " does something" : " is found when both are there, and not before"));
	}
	Say(Found == 36, "carrying both finds it, one alone only smells like it");
	Say(Does == 36, "every one of them does something within three goes of twelve seconds");
	Say(T->Meta.Counts().FindRef("Recipes") == 36.f, "each one counts once");
	Say(!T->IsOver(), "the trip goes on");

	// What is known stays known, and the cards say its name then.
	T->Meta.Strip(*T); T->Meta.Give(*T, "BunnyHop", 1);
	Say(TripRecipes::ForCard("HulaHoop") == TEXT("Recipe: Hoop hop"), "a known recipe is on the card by name");
	Say(TripRecipes::ForCard("BunnyHop").IsEmpty() && TripRecipes::ForCard("CoolBox").IsEmpty() == (FLoadout::LevelIn(T->Weapons->Load.Weapons, "RubberDuckArmy") == 0), "and only on the card that completes it");

	// A break.
	T->Meta.Give(*T, "HulaHoop", 1); Say.Drive(T, 1.f);
	FTripSave::Forget(); T->News.RoundSeconds = FMath::Max(T->News.RoundSeconds, 40.f);
	Say(FTripSave::Keep(*T), "the trip can be left"); FTripSave::GoOnNext(); T = Say.Open(4); Say.Drive(T, 1.f);
	const int32 Went = TripRecipes::Went.FindRef("HoopHop"); Play(T, 11.f);
	Say(TripRecipes::Went.FindRef("HoopHop") > Went, "it still cooks after a break");

	// A fair trip finds them too.
	Book.Forget(); Book.OpenAll(); T = Say.Open(4); Say.Drive(T, 1.f); Book.Loan.bFair = true;
	T->Meta.Give(*T, "BunnyHop", 1); T->Meta.Give(*T, "HulaHoop", 1); Say.Drive(T, 1.f);
	Say(TripRecipes::Found() == 1, "a fair trip finds them too");
	Book.Loan = FTripBook::FLoan();

	// All of them at once, which no trip can have. The car and the clock survive it.
	TripRecipes::Pace = 3.f;
	for (const TripRecipes::FRow& R : All) { TripRecipes::Try = R.Name; Say.Drive(T, .2f); if (TripCards::Find(R.A)) T->Meta.Give(*T, R.A, 1); else T->Weapons->Load.Give(R.A, 1); T->Meta.Give(*T, R.B, 1); }
	TripRecipes::Try = FName(); Play(T, 15.f); TripRecipes::Pace = 1.f;
	Say(!T->IsOver() && T->CarHealth() > 0.f, "all of them together are no problem");
	FTripSave::Forget(); Book.Forget(); Book.Read(Was);
});
