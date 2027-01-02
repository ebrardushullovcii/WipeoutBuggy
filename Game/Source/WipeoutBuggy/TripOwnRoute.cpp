// Own routes of Road Trip: what is in a code, what such a route is made of, and the page where one is put together.
#include "TripOwnRoute.h"
#include "GameModes.h"
#include "GameSettings.h"
#include "HAL/PlatformApplicationMisc.h"
#include "InputCoreTypes.h"
#include "LootScreen.h"
#include "MenuKit.h"
#include "RoadTrip.h"
#include "RoundScreens.h"
#include "TripBook.h"
#include "TripCards.h"
#include "TripExtras.h"
#include "TripGarageLook.h"
#include "TripRoute.h"
#include "TripSettings.h"
#include "TripSigns.h"
#include "TripTables.h"
#include "TunePanel.h"

using namespace TripSigns;

namespace
{
	const FLinearColor Dim = Hex(0x9DB0C0);
	const TCHAR* const Letters = TEXT("0123456789ABCDEFGHJKMNPQRSTVWXYZ"); // no I, L, O and U, because people mix them up
	constexpr int32 CodeLong = 9, DataBits = 39;
	constexpr uint64 DataMask = (uint64(1) << DataBits) - 1;

	uint64 CheckOf(uint64 Data)
	{
		uint64 X = Data * 0x9E3779B97F4A7C15ull;
		X ^= X >> 29; X *= 0xBF58476D1CE4E5B9ull;
		return (X >> 41) & 63;
	}
	/** So that two codes never look almost the same. */
	uint64 Veil(uint64 Check) { return ((Check + 1) * 0x5B9D3C1E77ull) & DataMask; }

	struct FHalves { TArray<TripOwnRoute::FRule> Good, Bad; };
	const FHalves& Rules()
	{
		static FHalves Out;
		if (Out.Good.Num()) return Out;
		TMap<FName, TripOwnRoute::FRule> Bags;
		TripTables::Read(TEXT("trip_luggage.csv"), [&Bags](const FDataRow& R) { TripOwnRoute::FRule& B = Bags.Add(FName(*R.Cells[0])); B.Title = R.Text("DisplayName"); B.What = R.Text("What"); B.Icon = R.Text("Icon"); });
		TripTables::Read(TEXT("trip_own_rules.csv"), [&Bags](const FDataRow& R)
		{
			TripOwnRoute::FRule X;
			X.Name = FName(*R.Cells[0]); X.Tough = R.Num("Tough"); X.Pay = R.Num("Pay");
			const bool bGood = R.Text("Kind") == TEXT("Good");
			if (const FTripPart* Part = bGood ? TripCards::Find(X.Name) : nullptr) { X.Title = Part->Title; X.What = Part->What; X.Icon = FLootScreen::Icon(X.Name); }
			else if (const TripOwnRoute::FRule* Bag = bGood ? nullptr : Bags.Find(X.Name)) { X.Title = Bag->Title; X.What = Bag->What; X.Icon = Bag->Icon; }
			(bGood ? Out.Good : Out.Bad).Add(MoveTemp(X)); // also one that is gone, because codes count on the places
		});
		return Out;
	}

	bool IsRight(const FTripOwnMap& M)
	{
		const int32 Lands = TripTables::Lands().Num();
		for (const int32 L : M.Lands) if (L < 0 || L >= Lands) return false;
		return M.Good >= 0 && M.Good <= Rules().Good.Num() && M.Bad >= 0 && M.Bad <= Rules().Bad.Num() && M.Level >= 0 && M.Level < TripRoutes::Levels().Num() && M.Called >= 0 && M.Called < 16;
	}

	uint64 Packed(const FTripOwnMap& M)
	{
		uint64 D = 0;
		for (const int32 L : M.Lands) D = D << 4 | uint64(L & 15);
		return (((D << 5 | uint64(M.Good & 31)) << 4 | uint64(M.Bad & 15)) << 2 | uint64(M.Level & 3)) << 4 | uint64(M.Called & 15);
	}

	bool Unpack(uint64 D, FTripOwnMap& M)
	{
		M.Called = int32(D & 15); D >>= 4; M.Level = int32(D & 3); D >>= 2; M.Bad = int32(D & 15); D >>= 4; M.Good = int32(D & 31); D >>= 5;
		for (int32 i = FTripOwnMap::Stops - 1; i >= 0; --i) { M.Lands[i] = int32(D & 15); D >>= 4; }
		return IsRight(M);
	}

	bool ReadPlain(const FString& Nine, FTripOwnMap& Out)
	{
		if (Nine.Len() != CodeLong) return false;
		uint64 All = 0;
		for (const TCHAR Raw : Nine)
		{
			const TCHAR C = Raw == TEXT('O') ? TEXT('0') : Raw == TEXT('I') || Raw == TEXT('L') ? TEXT('1') : Raw == TEXT('U') ? TEXT('V') : Raw;
			int32 At = 0;
			while (At < 32 && Letters[At] != C) ++At;
			if (At == 32) return false;
			All = All << 5 | uint64(At);
		}
		const uint64 Check = All & 63, Data = (All >> 6) ^ Veil(Check);
		return Data <= DataMask && CheckOf(Data) == Check && Unpack(Data, Out);
	}

	FTripBook& Book() { return FTripBook::Get(); }
	FName Shelf(int32 Which, const TCHAR* What) { return FName(*FString::Printf(TEXT("OwnMap.%d.%s"), Which, What)); }
	constexpr uint64 HalfMask = (1 << 20) - 1;

	/** What is on the shelf before anybody has changed it. */
	FTripOwnMap First(int32 Which)
	{
		static const int32 Lands[TripOwnRoute::Kept][FTripOwnMap::Stops] = { { 0, 3, 4, 5, 2, 0 }, { 2, 2, 6, 1, 1, 2 }, { 7, 1, 7, 5, 3, 7 }, { 4, 0, 6, 0, 4, 4 }, { 5, 3, 2, 6, 7, 1 } };
		FTripOwnMap M;
		const int32 Many = FMath::Max(TripTables::Lands().Num(), 1);
		for (int32 i = 0; i < FTripOwnMap::Stops; ++i) M.Lands[i] = Lands[FMath::Clamp(Which, 0, TripOwnRoute::Kept - 1)][i] % Many;
		M.Called = Which * 3;
		return M;
	}
}

const TArray<TripOwnRoute::FRule>& TripOwnRoute::Good() { return Rules().Good; }
const TArray<TripOwnRoute::FRule>& TripOwnRoute::Bad() { return Rules().Bad; }
const TripOwnRoute::FRule* TripOwnRoute::GoodOf(const FTripOwnMap& M) { return Good().IsValidIndex(M.Good - 1) ? &Good()[M.Good - 1] : nullptr; }
const TripOwnRoute::FRule* TripOwnRoute::BadOf(const FTripOwnMap& M) { return Bad().IsValidIndex(M.Bad - 1) ? &Bad()[M.Bad - 1] : nullptr; }

namespace
{
	FString Nine(const FTripOwnMap& M)
	{
		const uint64 Data = Packed(M), Check = CheckOf(Data);
		uint64 All = (Data ^ Veil(Check)) << 6 | Check;
		FString Out;
		for (int32 i = CodeLong - 1; i >= 0; --i) Out.AppendChar(Letters[(All >> (5 * i)) & 31]);
		return Out;
	}
}

FString TripOwnRoute::Code(const FTripOwnMap& Map) { const FString N = Nine(Map); return N.Left(3) + TEXT("-") + N.Mid(3, 3) + TEXT("-") + N.Right(3); }

bool TripOwnRoute::Read(const FString& Text, FTripOwnMap& Out)
{
	TArray<FString> Words;
	FString Word;
	for (const TCHAR C : Text.Left(4000).ToUpper())
	{
		if ((C >= TEXT('A') && C <= TEXT('Z')) || (C >= TEXT('0') && C <= TEXT('9'))) Word.AppendChar(C);
		else if (C != TEXT('-') && !Word.IsEmpty()) { Words.Add(Word); Word.Reset(); }
	}
	if (!Word.IsEmpty()) Words.Add(Word);
	for (const FString& W : Words) if (ReadPlain(W, Out)) return true;
	// Somebody put spaces into it.
	for (int32 i = 0; i + 2 < Words.Num(); ++i) if (Words[i].Len() == 3 && ReadPlain(Words[i] + Words[i + 1] + Words[i + 2], Out)) return true;
	return false;
}

FString TripOwnRoute::Title(const FTripOwnMap& M)
{
	static const TCHAR* const How[] = { TEXT("The long"), TEXT("The wrong"), TEXT("Grandma's"), TEXT("The scenic"), TEXT("The soggy"), TEXT("The bumpy"), TEXT("The secret"), TEXT("The last"), TEXT("The expensive"), TEXT("The sleepy"), TEXT("The famous"), TEXT("Nobody's"), TEXT("The crooked"), TEXT("The spicy"), TEXT("The golden"), TEXT("Your cousin's") };
	static const TCHAR* const Way[] = { TEXT("way home"), TEXT("shortcut"), TEXT("detour"), TEXT("school trip"), TEXT("Sunday drive"), TEXT("grocery run"), TEXT("escape plan"), TEXT("lap of honor"), TEXT("wrong turn"), TEXT("honeymoon"), TEXT("coffee break"), TEXT("treasure hunt"), TEXT("paper route") };
	FTripOwnMap Plain = M; Plain.Called = 0; Plain.Level = 1;
	const uint64 X = CheckOf(Packed(Plain)) * 7 + uint64(M.Called);
	return FString(How[(X + uint64(M.Called) * 4) % UE_ARRAY_COUNT(How)]) + TEXT(" ") + Way[X % UE_ARRAY_COUNT(Way)];
}

FName TripOwnRoute::NameOf(const FTripOwnMap& Map) { return FName(*(TEXT("Own-") + Nine(Map))); }
bool TripOwnRoute::IsOwn(FName Route) { return Route.ToString().StartsWith(TEXT("Own-")); }

namespace { bool MapOf(FName Route, FTripOwnMap& Out) { const FString S = Route.ToString(); return S.StartsWith(TEXT("Own-")) && ReadPlain(S.Mid(4).ToUpper(), Out); } }

float TripOwnRoute::Pays(const FTripOwnMap& M)
{
	TSet<int32> Seen;
	for (const int32 L : M.Lands) Seen.Add(L);
	const FRule* B = BadOf(M);
	return 1.f + PayMore * (.03f * (Seen.Num() - 1) + (B ? B->Pay : 0.f));
}

const FTripRoute* TripOwnRoute::Find(FName Route)
{
	static TMap<FName, TSharedPtr<FTripRoute>> Made;
	FTripOwnMap M;
	if (!IsOwn(Route)) return nullptr;
	if (const TSharedPtr<FTripRoute>* Has = Made.Find(Route)) { if (MapOf(Route, M)) (*Has)->Money = Pays(M); return Has->Get(); }
	if (!MapOf(Route, M)) return nullptr;
	const TArray<FName> Lands = TripTables::Lands();
	const TSharedPtr<FTripRoute> R = MakeShared<FTripRoute>();
	R->Name = Route; R->Title = Title(M); R->Line = TEXT("Nobody has ever driven this way before"); R->Picture = TEXT("overview");
	for (const int32 L : M.Lands) R->Order.Add(Lands[L]);
	R->Start = R->Order[0]; R->End = R->Order.Last();
	for (int32 i = 1; i < FTripOwnMap::Stops - 1; ++i) R->Lands.AddUnique(R->Order[i]);
	if (const FRule* G = GoodOf(M)) { R->Rule = G->Name; R->Tough = G->Tough; }
	R->Crowd = 1.05f; R->Money = Pays(M);
	Made.Add(Route, R);
	return R.Get();
}

FName TripOwnRoute::Trouble(FName Route)
{
	FTripOwnMap M;
	if (!IsOwn(Route) || !MapOf(Route, M)) return NAME_None;
	const FRule* B = BadOf(M);
	return B ? B->Name : FName();
}

bool TripOwnRoute::IsOpen() { return Book().IsOpen("Feature", "OwnRoute"); }
int32 TripOwnRoute::Current() { return FMath::Clamp(int32(Book().Note("OwnMap.Now")), 0, Kept - 1); }
void TripOwnRoute::Look(int32 Which) { Book().SetNote("OwnMap.Now", float(FMath::Clamp(Which, 0, Kept - 1))); }

FTripOwnMap TripOwnRoute::Get(int32 Which)
{
	// Two halves, because the book keeps numbers that are only exact up to sixteen millions.
	const float A = Book().Note(Shelf(Which, TEXT("A"))), B = Book().Note(Shelf(Which, TEXT("B")));
	FTripOwnMap M;
	if (A < 1.f || B < 1.f || !Unpack((uint64(A) - 1) << 20 | (uint64(B) - 1), M)) return First(Which);
	return M;
}

void TripOwnRoute::Set(int32 Which, const FTripOwnMap& Map, bool bFromFriend)
{
	if (!IsRight(Map)) return;
	const uint64 D = Packed(Map);
	// Whoever picked the old one goes the new way.
	const bool bPicked = Book().Route() == NameOf(Get(Which));
	Book().SetNote(Shelf(Which, TEXT("A")), float((D >> 20) + 1));
	Book().SetNote(Shelf(Which, TEXT("B")), float((D & HalfMask) + 1));
	Book().SetNote(Shelf(Which, TEXT("Friend")), bFromFriend ? 1.f : 0.f);
	if (bPicked) { Book().Pick("Route", NameOf(Map)); Book().Pick("Level", TripRoutes::Levels()[Map.Level].Name); }
}

bool TripOwnRoute::IsFromFriend(FName Route)
{
	for (int32 i = 0; i < Kept; ++i) if (Book().Note(Shelf(i, TEXT("Friend"))) > 0.f && NameOf(Get(i)) == Route) return true;
	return false;
}

namespace
{
	bool HasLand(FName Land) { return !TripSettings::bChallenges || Book().Total(FName(*(TEXT("Land@") + Land.ToString()))) > 0.f; }
	bool HasGood(const TripOwnRoute::FRule& R) { return !R.Title.IsEmpty() && Book().IsOpen("Card", R.Name); }
}

FTripOwnMap TripOwnRoute::Shuffled()
{
	FTripOwnMap M;
	const TArray<FName> All = TripTables::Lands();
	TArray<int32> Can, Nice;
	for (int32 i = 0; i < All.Num(); ++i) if (HasLand(All[i])) Can.Add(i);
	if (Can.IsEmpty()) Can.Add(0);
	for (int32 i = 0; i < Good().Num(); ++i) if (HasGood(Good()[i])) Nice.Add(i + 1);
	for (int32 i = 0; i < FTripOwnMap::Stops; ++i)
	{
		TArray<int32> From = Can;
		// Not twice the same in a row, if there is anything else.
		if (i && From.Num() > 1) From.Remove(M.Lands[i - 1]);
		M.Lands[i] = From[FMath::RandRange(0, From.Num() - 1)];
	}
	if (Nice.Num()) M.Good = Nice[FMath::RandRange(0, Nice.Num() - 1)];
	if (FMath::RandRange(0, 1) && Bad().Num()) M.Bad = FMath::RandRange(1, Bad().Num());
	M.Called = FMath::RandRange(0, 15);
	return M;
}

/** What a finished own route counts for. */
struct FTripOwnRoute : FTripExtra
{
	bool bCounted = false;
	virtual FName Name() const override { return "OwnRoute"; }
	virtual void Start(ARoadTrip& Trip) override { bCounted = false; }
	virtual void End(ARoadTrip& Trip) override
	{
		FTripOwnMap M;
		const FName Route = Trip.Journey.Route.Name;
		if (bCounted || !Trip.bWonTrip || !MapOf(Route, M)) return;
		bCounted = true;
		TSet<int32> Seen;
		for (const int32 L : M.Lands) Seen.Add(L);
		Trip.Meta.Count("OwnRoutes", 1.f);
		if (M.Bad) Trip.Meta.Count("OwnBad", 1.f);
		if (Seen.Num() == FTripOwnMap::Stops) Trip.Meta.Count("OwnSix", 1.f);
		if (TripOwnRoute::IsFromFriend(Route)) Trip.Meta.Count("OwnFriend", 1.f);
	}
	virtual void Keep(FJsonObject& Out) const override { Out.SetBoolField(TEXT("counted"), bCounted); }
	virtual void Resume(ARoadTrip& Trip, const FJsonObject& From) override { From.TryGetBoolField(TEXT("counted"), bCounted); }
};

FTripExtra& TheTripOwnRoute() { static FTripOwnRoute One; return One; }

// ---------------------------------------------------------------- the page

static void RuleIcon(const FPainter& P, const TripOwnRoute::FRule& R, FVector2f Mid, float Size)
{
	if (HasPicture(R.Icon)) P.Standing(R.Icon, Mid - FVector2f(Size, Size) * .5f, { Size, Size });
	else Badge(P, R.Name, ETripCard::Rule, Mid, Size);
}

void FTripMapDesk::Open(FSpots& Spots)
{
	bOpen = true; Slot = 0; Wish = EWish::None; OpenedAt = Time; SaidAt = -100.;
	Spots.Focus("Stop0");
}

void FTripMapDesk::Choose(ARoadTrip& Trip, int32 Which)
{
	const int32 Now = TripOwnRoute::Current();
	FTripOwnMap M = TripOwnRoute::Get(Now);
	if (Slot < FTripOwnMap::Stops)
	{
		const TArray<FName> Lands = TripTables::Lands();
		if (!Lands.IsValidIndex(Which) || !HasLand(Lands[Which])) { Trip.Noise2D("Denied"); return; }
		M.Lands[Slot] = Which;
		Slot = FMath::Min(Slot + 1, FTripOwnMap::Stops - 1);
	}
	else if (Slot == FTripOwnMap::Stops)
	{
		if (Which && !(TripOwnRoute::Good().IsValidIndex(Which - 1) && HasGood(TripOwnRoute::Good()[Which - 1]))) { Trip.Noise2D("Denied"); return; }
		M.Good = Which;
	}
	else M.Bad = Which;
	TripOwnRoute::Set(Now, M);
	Trip.Noise2D("TripPickRoute");
}

void FTripMapDesk::Press(ARoadTrip& Trip, const FKey& Key, FSpots& Spots)
{
	const auto Is = [&Key](const FKey& A, const FKey& B, const FKey& C) { return Key == A || Key == B || Key == C; };
	FVector2f Way(0.f, 0.f);
	if (Is(EKeys::Left, EKeys::A, EKeys::Gamepad_DPad_Left)) Way.X = -1.f;
	else if (Is(EKeys::Right, EKeys::D, EKeys::Gamepad_DPad_Right)) Way.X = 1.f;
	else if (Is(EKeys::Up, EKeys::W, EKeys::Gamepad_DPad_Up)) Way.Y = -1.f;
	else if (Is(EKeys::Down, EKeys::S, EKeys::Gamepad_DPad_Down)) Way.Y = 1.f;
	else if (Is(EKeys::Enter, EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom)) Spots.Act();
	else if (Is(EKeys::SpaceBar, EKeys::Gamepad_Special_Right, EKeys::Gamepad_FaceButton_Top)) Wish = EWish::Drive;
	else if (Is(EKeys::Escape, EKeys::Escape, EKeys::Gamepad_FaceButton_Right)) Wish = EWish::Back;
	else if (Is(EKeys::Q, EKeys::Q, EKeys::Gamepad_LeftShoulder) || Is(EKeys::E, EKeys::Tab, EKeys::Gamepad_RightShoulder))
	{
		const int32 By = Is(EKeys::Q, EKeys::Q, EKeys::Gamepad_LeftShoulder) ? TripOwnRoute::Kept - 1 : 1;
		TripOwnRoute::Look((TripOwnRoute::Current() + By) % TripOwnRoute::Kept);
		Say(&Trip, TEXT("ui_hop"), 6);
	}
	if (!Way.IsZero())
	{
		const FName Was = Spots.Current;
		Spots.Step(Way);
		if (Spots.Current != Was) Say(&Trip, TEXT("ui_hop"), 6);
	}
}

void FTripMapDesk::Paint(const FPainter& P, ARoadTrip& Trip, FSpots& Spots, float W, float H, double Now)
{
	Time = Now;
	const bool bCalm = FGameSettings::Live.bCalm;
	const float Age = float(Now - OpenedAt);
	const int32 Mine = TripOwnRoute::Current();
	const FTripOwnMap M = TripOwnRoute::Get(Mine);
	const TArray<FLandZone>& Zones = Trip.Land->AllZones();
	const TArray<FName> Lands = TripTables::Lands();
	const TArray<FTripLevel>& Levels = TripRoutes::Levels();
	const auto Land = [&](int32 L) { return Lands.IsValidIndex(L) ? Lands[L] : FName("Coast"); };
	const auto LandName = [&](int32 L) { const FName N = Land(L); const FLandZone* Z = Zones.FindByPredicate([N](const FLandZone& X) { return X.Name == N; }); return Z ? Z->DisplayName : N.ToString(); };
	ARoadTrip* T = &Trip;

	static MenuKit::FScene Scene;
	Scene.Show(TripGarage::PictureOf(Land(M.Lands[FMath::Min(Slot, FTripOwnMap::Stops - 1)])), Now);
	FPainter B = P;
	Scene.Paint(B, { W, H }, Now, true, .36f, bCalm);
	P.Layer = B.Layer;
	MenuKit::ShadeDown(P, { 0, 0 }, { W, 190 }, .6f, 0.f);

	// ---- the top: back, its name, and the five that are kept
	const FKeyName BackKey = FGameSettings::Get().Hint(EAct::Back), Go = FGameSettings::Get().Hint(EAct::Accept);
	Button(P, Spots, "Back", EPlate::Cream, { 30, 24 }, { 240, 66 }, TEXT("Back"), 26, [this, T] { Say(T, TEXT("ui_back"), 2); Wish = EWish::Back; }, &BackKey, true);
	const float Each = 66.f, TabsX = W - 30.f - Each * TripOwnRoute::Kept;
	for (int32 i = 0; i < TripOwnRoute::Kept; ++i)
	{
		const FName Id(*FString::Printf(TEXT("Map%d"), i));
		const FVector2f At(TabsX + i * Each, 24.f), Size(Each - 8.f, 66.f);
		const FPainter Q = P.Group(At, Size, Spots.Is(Id) ? 1.06f : 1.f);
		if (Spots.Is(Id)) Q.FocusRing({ 0, 0 }, Size);
		Q.Plate(i == Mine ? EPlate::Teal : EPlate::Navy, { 0, 0 }, Size);
		Q.Text(FString::FromInt(i + 1), { Size.X * .5f, 12 }, EFont::Sign, 34, Cream, EAlign::Center);
		if (Book().Route() == TripOwnRoute::NameOf(TripOwnRoute::Get(i))) Q.Circle({ Size.X - 7.f, 7.f }, 10.f, Mustard, 3.f, Ink);
		P.Layer = Q.Layer;
		Spots.Add({ Id, At, Size, [T, i] { TripOwnRoute::Look(i); Say(T, TEXT("ui_click"), 3); }, true });
	}
	const float NameW = TabsX - 300.f - 214.f;
	MenuKit::Fitted(P, TripOwnRoute::Title(M), { 296.f + NameW * .5f, 30 }, NameW, EFont::Sign, 50, Mustard, EAlign::Center, 6);
	Button(P, Spots, "Name", EPlate::Navy, { TabsX - 206.f, 30 }, { 190, 54 }, TEXT("Other name"), 23, [T, M, Mine] { FTripOwnMap N = M; N.Called = (N.Called + 1) % 16; TripOwnRoute::Set(Mine, N); Say(T, TEXT("ui_click"), 3); }, nullptr, true);

	// ---- the road with its six stops
	constexpr float Edge = 34.f, Gap = 16.f, RowTop = 142.f, RowHigh = 246.f;
	const float CardW = (W - Edge * 2.f - Gap * (FTripOwnMap::Stops - 1)) / FTripOwnMap::Stops;
	P.Fill({ 0, RowTop + 92.f }, { W, 34 }, Hex(0x2B3742), 0);
	for (float X = 10.f; X < W; X += 52.f) P.Fill({ X, RowTop + 106.f }, { 28, 6 }, Cream.CopyWithNewOpacity(.75f), 3);
	for (int32 i = 0; i < FTripOwnMap::Stops; ++i)
	{
		const FName Id(*FString::Printf(TEXT("Stop%d"), i));
		const bool bOn = Spots.Is(Id), bHere = Slot == i;
		const float In = MenuKit::Come(Age, .03f * i, .3f, bCalm);
		const FVector2f At(Edge + i * (CardW + Gap), RowTop), Size(CardW, RowHigh);
		const FPainter Q = P.Group(At + FVector2f(0.f, (1.f - In) * -60.f), Size, bOn ? 1.03f : 1.f, (i % 2 ? .8f : -.8f) * (bHere ? 0.f : 1.f)).Faded(In);
		if (bOn) Q.FocusRing({ 0, 0 }, Size);
		MenuKit::Postcard(Q, Size, RowHigh - 74.f, TripGarage::PictureOf(Land(M.Lands[i])), 1.04f, { .5f, .5f }, bHere);
		MenuKit::Fitted(Q, LandName(M.Lands[i]), { CardW * .5f, RowHigh - 52.f }, CardW - 34.f, EFont::Sign, 29, Ink, EAlign::Center);
		MenuKit::Tag(Q, { CardW * .5f, -16 }, i == 0 ? FString(TEXT("Start")) : i == FTripOwnMap::Stops - 1 ? FString(TEXT("The king")) : FString::FromInt(i + 1), bHere ? EPlate::Teal : EPlate::Navy, FString(), false, 22, EAlign::Center);
		if (i == FTripOwnMap::Stops - 1) Q.Image(SRoundScreens::EnemyIcon("SurferKing"), { CardW - 92.f, RowHigh - 150.f }, { 84, 84 });
		P.Layer = Q.Layer;
		Spots.Add({ Id, At, Size, [this, T, i] { Slot = i; Say(T, TEXT("ui_click"), 3); }, true });
	}

	// ---- what can be chosen for it
	constexpr float Low = 412.f, Foot = 150.f;
	const float SideX = W - 590.f, PW = SideX - Edge - 22.f, PH = H - Low - Foot;
	P.Plate(EPlate::Rivets, { Edge, Low }, { PW, PH });
	const bool bLand = Slot < FTripOwnMap::Stops, bGood = Slot == FTripOwnMap::Stops;
	const FString Head = bLand ? (Slot == 0 ? FString(TEXT("Where does it start?")) : Slot == FTripOwnMap::Stops - 1 ? FString(TEXT("Where does the king wait?")) : FString::Printf(TEXT("Where to after boss %d?"), Slot)) : bGood ? FString(TEXT("Something nice for the whole way")) : FString(TEXT("Something nasty. It pays"));
	MenuKit::Fitted(P, Head, { Edge + 34.f, Low + 20.f }, PW - 68.f, EFont::Sign, 32, Mustard);
	const int32 Many = bLand ? Lands.Num() : (bGood ? TripOwnRoute::Good().Num() : TripOwnRoute::Bad().Num()) + 1;
	const int32 Across = bLand ? FMath::Clamp(FMath::CeilToInt(Many / 3.f), 3, 6) : bGood ? FMath::Clamp(FMath::FloorToInt(PW / 190.f), 4, 6) : FMath::Clamp(FMath::FloorToInt(PW / 240.f), 3, 5), Rows = FMath::DivideAndRoundUp(Many, Across);
	constexpr float Space = 10.f;
	const float WhatHigh = bLand ? 0.f : 46.f;
	const FVector2f Grid(Edge + 30.f, Low + 72.f), Cell((PW - 60.f - Space * (Across - 1)) / Across, FMath::Min((PH - 72.f - 28.f - WhatHigh + Space) / Rows - Space, 190.f));
	FString What;
	for (int32 i = 0; i < Many; ++i)
	{
		const FName Id(*FString::Printf(TEXT("Pick%d"), i));
		const FVector2f At = Grid + FVector2f((i % Across) * (Cell.X + Space), (i / Across) * (Cell.Y + Space));
		const TripOwnRoute::FRule* R = bLand || !i ? nullptr : bGood ? &TripOwnRoute::Good()[i - 1] : &TripOwnRoute::Bad()[i - 1];
		const bool bOn = Spots.Is(Id), bHas = bLand ? HasLand(Land(i)) : !bGood || !R || HasGood(*R), bIs = (bLand ? M.Lands[Slot] : bGood ? M.Good : M.Bad) == i;
		const FPainter Q = P.Group(At, Cell, bOn ? 1.03f : 1.f);
		if (bOn) Q.FocusRing({ 0, 0 }, Cell);
		if (bLand)
		{
			Q.Fill({ 0, 0 }, Cell, bIs ? Mustard : Cream, 12);
			MenuKit::Photo(Q, TripGarage::PictureOf(Land(i)), { 6, 6 }, Cell - FVector2f(12, 12), bOn ? 1.08f : 1.02f, { .5f, .5f }, bHas ? FLinearColor::White : FLinearColor(.16f, .2f, .27f));
			Q.Fill({ 6, Cell.Y - 46.f }, { Cell.X - 12.f, 40 }, Ink.CopyWithNewOpacity(.72f), 0);
			MenuKit::Fitted(Q, LandName(i), { Cell.X * .5f, Cell.Y - 41.f }, Cell.X - 30.f, EFont::ExtraBold, 25, bHas ? Cream : Dim, EAlign::Center);
			if (!bHas) Q.Image(TEXT("lock"), { Cell.X * .5f - 27.f, (Cell.Y - 46.f) * .5f - 25.f }, { 54, 54 });
		}
		else
		{
			Q.Plate(bIs ? EPlate::Mustard : bHas ? EPlate::Cream : EPlate::Navy, { 0, 0 }, Cell);
			const float Pic = FMath::Min(Cell.Y - 18.f, 58.f);
			if (R && !bHas) Q.Image(TEXT("lock"), { 12, (Cell.Y - Pic) * .5f }, { Pic, Pic });
			else if (R) RuleIcon(Q, *R, { 12.f + Pic * .5f, Cell.Y * .5f }, Pic);
			const float Left = R ? Pic + 20.f : 14.f, Long = Cell.X - Left - 14.f;
			const FString Title = R ? R->Title : FString(bGood ? TEXT("Nothing") : TEXT("Nothing, thanks"));
			const bool bTwo = Cell.Y > 62.f && LineCount(Title, Long, Font(EFont::ExtraBold, 22)) > 1;
			if (bTwo) Block(Q, Title, { Left, Cell.Y * .5f - 27.f }, { Long, 56 }, EFont::ExtraBold, 22, bHas ? Ink : Dim, EAlign::Left);
			else MenuKit::Fitted(Q, Title, { Left, Cell.Y * .5f - 15.f }, Long, EFont::ExtraBold, 23, bHas ? Ink : Dim);
			if (bOn) What = !R ? FString() : !bHas ? FString(TEXT("You haven't found this rule yet")) : R->Pay > 0.f ? R->What + FString::Printf(TEXT(". Pays %d%% more"), FMath::RoundToInt(R->Pay * TripOwnRoute::PayMore * 100.f)) : R->What;
		}
		P.Layer = Q.Layer;
		Spots.Add({ Id, At, Cell, [this, T, i] { Choose(*T, i); }, true });
	}
	if (!bLand)
	{
		if (What.IsEmpty()) if (const TripOwnRoute::FRule* R = bGood ? TripOwnRoute::GoodOf(M) : TripOwnRoute::BadOf(M)) What = R->What;
		MenuKit::Fitted(P, What, { Edge + PW * .5f, Low + PH - 60.f }, PW - 80.f, EFont::Bold, 26, Cream, EAlign::Center);
	}

	// ---- the plate at the right: two rules, what it pays, and the code
	const FVector2f Side(SideX, Low);
	P.Plate(EPlate::Rivets, Side, { TripGarage::Plate, PH });
	const auto RuleLine = [&](int32 At, FName Id, float Y, const TCHAR* Word, const TripOwnRoute::FRule* R)
	{
		const FVector2f Spot = Side + FVector2f(28, Y), Size(TripGarage::Plate - 56.f, 84);
		const FPainter Q = P.Group(Spot, Size, Spots.Is(Id) ? 1.03f : 1.f);
		if (Spots.Is(Id)) Q.FocusRing({ 0, 0 }, Size);
		Q.Plate(Slot == At ? EPlate::Teal : EPlate::Cream, { 0, 0 }, Size);
		const FLinearColor Words = Slot == At ? Cream : Ink;
		if (R) RuleIcon(Q, *R, { 50, 42 }, 62); else { Q.Circle({ 50, 42 }, 26.f, Hex(0x0E1B28, .25f)); Q.Text(TEXT("+"), { 50, 16 }, EFont::Sign, 42, Words, EAlign::Center); }
		Q.Text(Word, { 96, 11 }, EFont::ExtraBold, 21, Slot == At ? Mustard : DarkRed);
		MenuKit::Fitted(Q, R ? R->Title : FString(TEXT("Nothing")), { 96, 36 }, Size.X - 120.f, EFont::Sign, 30, Words);
		P.Layer = Q.Layer;
		Spots.Add({ Id, Spot, Size, [this, T, At] { Slot = At; Say(T, TEXT("ui_click"), 3); }, true });
	};
	RuleLine(FTripOwnMap::Stops, "Good", 24.f, TEXT("Good rule"), TripOwnRoute::GoodOf(M));
	RuleLine(FTripOwnMap::Stops + 1, "Bad", 118.f, TEXT("Bad rule"), TripOwnRoute::BadOf(M));
	const FTripLevel& Level = Levels[FMath::Clamp(M.Level, 0, Levels.Num() - 1)];
	{
		const FVector2f Spot = Side + FVector2f(28, 214), Size((TripGarage::Plate - 68.f) * .5f, 76);
		Button(P, Spots, "Level", EPlate::Cream, Spot, Size, Level.Title, 30, [T, M, Mine, Of = Levels.Num()] { FTripOwnMap N = M; N.Level = (N.Level + 1) % FMath::Max(Of, 1); TripOwnRoute::Set(Mine, N); T->Noise2D("TripPickLevel"); }, nullptr, true);
		const FVector2f Pay = Spot + FVector2f(Size.X + 12.f, 0.f);
		P.Fill(Pay, Size, NavyLight, 12);
		MenuKit::Fitted(P, TEXT("Gas money"), Pay + FVector2f(Size.X * .5f, 8), Size.X - 20.f, EFont::ExtraBold, 22, Mustard, EAlign::Center);
		MenuKit::Fitted(P, FString::Printf(TEXT("%d%%"), FMath::RoundToInt(TripOwnRoute::Pays(M) * Level.Money * 100.f)), Pay + FVector2f(Size.X * .5f, 34), Size.X - 20.f, EFont::ExtraBold, 30, Cream, EAlign::Center);
	}
	// A friend types nothing: the code goes into any message and comes back out of it.
	const float CodeY = 306.f, CodeHigh = FMath::Min(PH - CodeY - 26.f, 196.f);
	P.Fill(Side + FVector2f(28, CodeY), { TripGarage::Plate - 56.f, CodeHigh }, Ink.CopyWithNewOpacity(.6f), 14);
	const bool bSays = Now - SaidAt < 3.5;
	MenuKit::Fitted(P, bSays ? Said : FString(TEXT("The code of this route")), Side + FVector2f(TripGarage::Plate * .5f, CodeY + 10.f), TripGarage::Plate - 90.f, EFont::Bold, 23, bSays ? Mustard : Cream, EAlign::Center);
	const FString Code = TripOwnRoute::Code(M);
	MenuKit::Fitted(P, Code, Side + FVector2f(TripGarage::Plate * .5f, CodeY + 40.f), TripGarage::Plate - 100.f, EFont::Sign, 46, Cream, EAlign::Center);
	const FVector2f Half((TripGarage::Plate - 56.f - 36.f) * .5f, FMath::Min(CodeHigh - 112.f, 62.f));
	Button(P, Spots, "Copy", EPlate::Cream, Side + FVector2f(40, CodeY + CodeHigh - Half.Y - 12.f), Half, TEXT("Copy"), 26, [this, T, Code, M]
	{
		FPlatformApplicationMisc::ClipboardCopy(*(TripOwnRoute::Title(M) + TEXT(": ") + Code));
		Tell(TEXT("Copied. Send it to a friend")); Say(T, TEXT("ui_click"), 3);
	}, nullptr, true);
	Button(P, Spots, "Paste", EPlate::Cream, Side + FVector2f(52.f + Half.X, CodeY + CodeHigh - Half.Y - 12.f), Half, TEXT("Paste a code"), 26, [this, T, Mine, M]
	{
		FString Clip; FTripOwnMap N;
		FPlatformApplicationMisc::ClipboardPaste(Clip);
		if (!TripOwnRoute::Read(Clip, N)) { Tell(TEXT("Copy a friend's code first, then press this")); T->Noise2D("Denied"); return; }
		if (N == M) { Tell(TEXT("That's this one")); return; }
		TripOwnRoute::Set(Mine, N, true);
		Tell(TEXT("There it is. Good luck out there")); T->Noise2D("TripPickRoute");
	}, nullptr, true);

	// ---- below
	Button(P, Spots, "Mix", EPlate::Cream, { Edge, H - 122.f }, { 300, 84 }, TEXT("Surprise me"), 30, [T, Mine, M] { FTripOwnMap N = TripOwnRoute::Shuffled(); N.Level = M.Level; TripOwnRoute::Set(Mine, N); T->Noise2D("TripPickRoute"); }, Spots.Is("Mix") ? &Go : nullptr, true);
	const FKeyName Off{ TEXT("Space"), TEXT("Y") };
	Button(P, Spots, "Go", EPlate::Mustard, { SideX, H - 134.f }, { TripGarage::Plate, 104 }, TEXT("Drive this way"), 40, [this] { Wish = EWish::Drive; }, &Off, true);
}

// ---------------------------------------------------------------- F1

namespace
{
	FTunePageMaker OwnRoutePage(TEXT("Survival own routes"), 51, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		UTunePanel* Me = &Panel;
		const auto OnTrip = [](UWorld* World) { return ARoadTrip::In(World) != nullptr; };
		P.Number(TEXT("What bad rules and many lands pay"), TEXT("x"), "TripOwnPay", .1, 0, 5, 1, [] { return TripOwnRoute::PayMore; }, [](double V) { TripOwnRoute::PayMore = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("The one that is looked at"), TEXT(""), NAME_None, 1, 1, TripOwnRoute::Kept, 0, [] { return double(TripOwnRoute::Current() + 1); }, [](double V) { TripOwnRoute::Look(int32(V) - 1); }).Live();
		P.Action(TEXT("Mix a new one"), [] { TripOwnRoute::Set(TripOwnRoute::Current(), TripOwnRoute::Shuffled()); }, [] { return TripOwnRoute::Title(TripOwnRoute::Get(TripOwnRoute::Current())); }).Live();
		P.Action(TEXT("Copy its code"), [] { FPlatformApplicationMisc::ClipboardCopy(*TripOwnRoute::Code(TripOwnRoute::Get(TripOwnRoute::Current()))); }, [] { return TripOwnRoute::Code(TripOwnRoute::Get(TripOwnRoute::Current())); }).Live();
		P.Action(TEXT("Start a trip on it now"), [Me]
		{
			if (!ARoadTrip::In(Me->World())) return;
			FTripBook::Get().Pick("Route", TripOwnRoute::NameOf(TripOwnRoute::Get(TripOwnRoute::Current())));
			if (Me->IsOpen()) Me->Key(EKeys::F1);
			ARoadTrip::StartTrip(Me->World());
		}).When(OnTrip);
		P.Action(TEXT("Put all five back"), [] { FTripBook::Get().Prune([](FName K) { return K.ToString().StartsWith(TEXT("OwnMap.")); }); }).Live();
	}, [](UWorld* World) { return FGameModes::InMenu("RoadTrip") || ARoadTrip::In(World) != nullptr; });
}
