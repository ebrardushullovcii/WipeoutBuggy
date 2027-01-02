// What a trip takes along (TripPacking.cpp): as many as somebody new has, in pairs that merge, with what is pinned or brand new, and the same after a break.
#include "TripMore.h"
#include "Arsenal.h"
#include "TripAlbum.h"
#include "TripExtras.h"
#include "TripPacking.h"
#include "TripSave.h"

static bool Alike(const TSet<FName>& A, const TSet<FName>& B) { for (const FName N : A) if (!B.Contains(N)) return false; return A.Num() == B.Num(); }

static FTripMore Packing("packing", [](FTripCheck& Say)
{
	FTripBook& Book = FTripBook::Get(); FTripSave::Forget();
	const auto Count = [](ARoadTrip* T, bool bEffects) { int N = 0; for (const FOffer& O : T->Arms()->Load.Possible()) N += O.bEffect == bEffects && !O.From; for (const FCarried& C : T->Arms()->Load.Weapons) N += !bEffects && C.Level > 0; return N; };
	// Somebody new has everything along.
	ARoadTrip* T = Say.Open(3); if (!T) { Say(false, "a trip opens"); return; }
	Say(Count(T, false) == 9 && Count(T, true) == 9, "a new player takes everything along: " + std::to_string(Count(T, false)) + " and " + std::to_string(Count(T, true)));
	Book.OpenAll();
	int Pairs = 0, Lonely = 0; bool bTen = true, bKeys = true; TSet<FName> Seen;
	for (int Seed = 1; Seed <= 12; ++Seed)
	{
		T = Say.Open(Seed); const FLoadout& Load = T->Arms()->Load; const TSet<FName>& In = TripPacking::Packed();
		bTen &= Count(T, false) == 10 && Count(T, true) == 10; for (const FName N : In) Seen.Add(N);
		TSet<FName> Paired; for (const FRecipe& R : Load.AllRecipes()) if (R.bReady && In.Contains(R.Weapon1) && In.Contains(R.Weapon2)) { ++Pairs; Paired.Add(R.Weapon1); Paired.Add(R.Weapon2); bKeys &= Load.IsOpen(R); }
		for (const FName N : Load.WeaponNames()) Lonely += In.Contains(N) && !Paired.Contains(N);
	}
	Say(bTen, "a full garage packs ten weapons and ten effects"); Say(bKeys, "with the effect every merge in the trunk needs");
	Say(Pairs >= 48 && Lonely <= 24, "most of them fit together: " + std::to_string(Pairs) + " merges and " + std::to_string(Lonely) + " alone in 12 trips"); Say(Seen.Num() >= 50, "every trip packs something else: " + std::to_string(Seen.Num()) + " cards seen");
	T = Say.Open(5); const TSet<FName> Same = TripPacking::Packed(); T = Say.Open(5); Say(Alike(Same, TripPacking::Packed()), "the same seed packs the same");
	// Pins, through the page.
	FTripTilePage& Page = TripAlbum::Home(); const auto Tile = [&](FName N) { for (const FTripTile& X : Page.Tiles(0)) if (X.Name == N) return X; return FTripTile(); };
	const FName Want[] = { "SharkPack", "UFO", "GhostCars", "CrabCrew" };
	for (int i = 0; i < 3; ++i) Page.Take(*T, Tile(Want[i])); Say(TripPacking::Pinned(ETripCard::Weapon) == 3 && Tile("UFO").bPicked && Tile("UFO").Note == TEXT("Always"), "three weapons can be pinned");
	Say(Page.Verb(Tile("CrabCrew")) == TEXT("Leave at home") && !TripPacking::Pin("CrabCrew", ETripCard::Weapon, true), "and not a fourth");
	bool bAll = true; for (int Seed = 20; Seed < 26; ++Seed) { T = Say.Open(Seed); for (int i = 0; i < 3; ++i) bAll &= T->Meta.Allowed(Want[i]); } Say(bAll, "they come along on every trip");
	Page.Take(*T, Tile("UFO")); Say(Book.StaysHome("UFO") && !TripPacking::IsPinned("UFO") && !Tile("UFO").bOpen, "one more press leaves it at home"); Page.Take(*T, Tile("UFO")); Say(!Book.StaysHome("UFO") && !TripPacking::IsPinned("UFO"), "and the next one takes it along when there is room");
	// What the car has never had comes along by itself.
	for (const FName N : T->Arms()->Load.WeaponNames()) if (N != "TornadoDrift") Book.Totals.FindOrAdd(FName(*(TEXT("Had@") + N.ToString()))) = 3.f;
	bAll = true; for (int Seed = 30; Seed < 36; ++Seed) { T = Say.Open(Seed); bAll &= T->Meta.Allowed("TornadoDrift"); } Say(bAll, "a weapon nobody has tried yet is always there");
	// A break, a fair trip, and F1.
	T = Say.Open(41); const TSet<FName> Before = TripPacking::Packed(); Say.Drive(T, 2.f); T->News.RoundSeconds = FMath::Max(T->News.RoundSeconds, 40.f); const bool bKept = FTripSave::Keep(*T); FTripSave::GoOnNext(); T = Say.Open(99); Say.Drive(T, .6f); const bool bBack = bKept && T->Seed() == 41; Say(bBack && Alike(Before, TripPacking::Packed()) && Count(T, false) == 10, "a break changes nothing in the trunk");
	FTripSave::Forget();
	{ const TGuardValue<int32> A(TripPacking::Weapons, 0), B(TripPacking::Effects, 0); T = Say.Open(7); Say(TripPacking::Packed().Contains("SharkPack") && Count(T, false) > 30, "0 in F1 takes everything along"); }
	T = Say.Open(50); Book.Loan.bFair = true; TheTripPacking().Start(*T); const TSet<FName> Fair = TripPacking::Packed(); Book.Totals.Reset(); Book.SetNote("Pin.SharkPack", 0.f); Book.SetNote("Pin.GhostCars", 0.f); TheTripPacking().Start(*T);
	Say(Fair.Num() == 20 && Alike(Fair, TripPacking::Packed()), "a fair trip packs the same for everybody"); Book.Loan = FTripBook::FLoan();
});
