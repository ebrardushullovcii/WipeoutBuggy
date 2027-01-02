// The live rows of the airport's departure board. The places on it are those of board() in art/map-airport/look/pieces.py, in metres from the ground below its middle.
#include "AirportBoard.h"
#include "Components/TextRenderComponent.h"
#include "GameData.h"
#include "RoundGame.h"

namespace AirportBoard
{
	/** The first row's height, how far down the next one is, and how long a row flips, in seconds. */
	constexpr float Top = 12.95f, Pitch = 1.12f, FlipFor = .9f;
	/** Left and right end of each of the three fields in a row, and where the writing's middle is. */
	constexpr float From[3] = { -13.8f, -11.2f, .4f }, Until[3] = { -11.4f, .2f, 13.8f }, Middle[3] = { -12.6f, -5.5f, 7.1f };

	/** Letters that hang in the world, around their middle. They look along +X, and the actor keeps them. */
	UTextRenderComponent* Writing(AActor* On, float Size, const FColor& Color)
	{
		UTextRenderComponent* C = NewObject<UTextRenderComponent>(On);
		C->SetMobility(EComponentMobility::Movable);
		C->SetHorizontalAlignment(EHTA_Center);
		C->SetVerticalAlignment(EVRTA_TextCenter);
		C->SetWorldSize(Size);
		C->SetTextRenderColor(Color);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetGenerateOverlapEvents(false);
		C->SetCanEverAffectNavigation(false);
		C->SetCastShadow(false);
		C->RegisterComponent();
		On->AddInstanceComponent(C);
		return C;
	}

	/** While a row flips, every letter is another one. */
	FString Shuffled(const FString& Text, int32 Seed)
	{
		FString Out = Text;
		FRandomStream Luck(Seed);
		for (TCHAR& C : Out) if (C != TEXT(' ')) C = TCHAR(TEXT('A') + Luck.RandRange(0, 25));
		return Out;
	}

	/** Who is worth a line in this wave: whoever only comes out of this hall, then those who come from anywhere, bosses first. */
	FString WhoComes(const FWaveInfo& W, int32 Hall)
	{
		const FGameData& D = FGameData::Get();
		TArray<FName> Own, All;
		for (const FWaveGroup& G : W.Groups)
		{
			const FEnemyInfo* E = D.Enemies.Find(G.Enemy);
			if (!E || G.Count <= 0 || (!E->bBoss && G.Enemy.ToString().StartsWith(TEXT("Surfer")))) continue;
			TArray<FName>& To = G.Road == Hall + 1 ? Own : All;
			if (G.Road && G.Road != Hall + 1) continue;
			if (To.Contains(G.Enemy)) continue;
			if (E->bBoss) To.Insert(G.Enemy, 0); else To.Add(G.Enemy);
		}
		const FName Who = Own.Num() ? Own[0] : All.IsValidIndex(Hall) ? All[Hall] : NAME_None;
		if (Who.IsNone()) return TEXT("SURFERS");
		if (Who == FName("BoardGiant") || Who == FName("ExcessBaggage")) return TEXT("OVERSIZE BAGGAGE");
		return D.Enemies.Find(Who)->DisplayName.ToUpper();
	}
}

TArray<FAirportBoard::FRow> FAirportBoard::RowsFor(ARoundGame& Round, EFlight Flight)
{
	TArray<FRow> Out;
	Out.Add({ TEXT("9"), TEXT("HOLIDAY"), Flight == EFlight::Delayed ? TEXT("DELAYED 9 YEARS") : Flight == EFlight::Landing ? TEXT("LANDING") : TEXT("LANDED, SORT OF") });
	const bool bReady = Round.GetPhase() == ERoundPhase::Ready;
	const int32 Wave = FMath::Max(Round.Wave() + (bReady ? 1 : 0), 1), Main = Round.MainRoad();
	const TArray<FWaveInfo>& Waves = Round.AllWaves();
	const FWaveInfo* W = Waves.IsValidIndex(Wave - 1) ? &Waves[Wave - 1] : nullptr;
	for (int32 Hall = 0; Hall < Rows - 1; ++Hall)
	{
		FRow& R = Out.AddDefaulted_GetRef();
		R.Is = FString::Chr(TCHAR(TEXT('A') + Hall));
		if (Round.IsOver() || !W) { R.Who = TEXT("NOBODY"); R.How = TEXT("CLOSED"); continue; }
		if (Hall < W->RoadsOpen)
		{
			R.Who = AirportBoard::WhoComes(*W, Hall);
			R.How = bReady ? Hall == Main ? TEXT("OPENS NEXT, BIG CROWD") : TEXT("OPENS NEXT") : Hall == Main ? TEXT("ARRIVING, BIG CROWD") : TEXT("ARRIVING");
			continue;
		}
		R.Who = TEXT("NOBODY YET");
		const FWaveInfo* First = Waves.FindByPredicate([Hall, Wave](const FWaveInfo& Q) { return Q.Number > Wave && Q.RoadsOpen > Hall; });
		R.How = First ? FString::Printf(TEXT("OPENS IN WAVE %d"), First->Number) : FString(TEXT("CLOSED"));
	}
	return Out;
}

void FAirportBoard::Write(int32 Column, const FString& Text)
{
	using namespace AirportBoard;
	AActor* On = Home.Get();
	if (!On) return;
	UTextRenderComponent* C = Texts[Column].Get();
	if (!C)
	{
		C = AirportBoard::Writing(On, 100.f, Column == 1 ? FColor(255, 244, 222) : FColor(255, 207, 40));
		Texts[Column] = C;
		Written[Column].Reset();
		if (Column < 3)
		{
			// The font's own lines are closer together than the board's rows. Two tries say how much each step of its setting brings.
			const auto Tall = [C](float More) { C->SetVertSpacingAdjust(More); return float(C->GetTextLocalSize().Z); };
			C->SetText(FText::FromString(TEXT("H<br>H<br>H<br>H<br>H")));
			const float Five = Tall(0.f), Step = (Tall(10.f) - Five) / 50.f;
			C->SetText(FText::FromString(TEXT("H")));
			const float Line = (Five - Tall(0.f)) / 4.f;
			C->SetVertSpacingAdjust(Step > .001f ? (Pitch * 100.f - Line) / Step : 0.f);
			// The room below the last line counts too, so the whole block sits too high by half of it.
			Sunk = (Pitch * 100.f - Line) * .5f;
		}
	}
	if (Written[Column] == Text) return;
	Written[Column] = Text;
	C->SetText(FText::FromString(Text));
}

void FAirportBoard::Draw(ARoundGame& Round, const FVector& Eye, EFlight Flight, TFunctionRef<void(const FVector&, const FVector&, float)> Flap)
{
	using namespace AirportBoard;
	const double T = Round.GetWorld()->GetTimeSeconds();
	const bool bShow = bOn && Home.IsValid() && FVector::Dist2D(Eye, At) < Seen * 100.f;
	if (bShow != bShown)
	{
		bShown = bShow;
		for (const TWeakObjectPtr<UTextRenderComponent>& C : Texts) if (C.IsValid()) C->SetVisibility(bShow);
		// It has kept up while nobody looked, so it doesn't flip now.
		if (bShow) { Now.Reset(); for (double& When : Flipped) When = -9.; }
	}
	if (!bShow) return;
	bool bWrite = Now.IsEmpty() || bFlip || LastFlight != Flight;
	if (T >= NextLook || bWrite)
	{
		NextLook = T + .5;
		TArray<FRow> Next = RowsFor(Round, Flight);
		for (int32 i = 0; i < Rows; ++i) if (bFlip || (Now.IsValidIndex(i) && !(Now[i] == Next[i])))
		{
			Flipped[i] = T + i * .12;
			bWrite = true;
		}
		LastFlight = Flight;
		Now = MoveTemp(Next); bFlip = false;
	}

	// The long side of the board lies along X. The writing is on the side that the camera is on.
	const int32 Looks = Eye.Y < At.Y ? -1 : 1;
	const FQuat Turn(FRotator(0, 90.f * Looks, 0));
	// Redraw plates every frame. Rebuild strings only on a change or a new 14 Hz step of the flip.
	int32 Letters = -1;
	for (const double When : Flipped) if (T - When < FlipFor) { Letters = FMath::FloorToInt(T * 14.); break; }
	bWrite |= Letters != LastLetters;
	LastLetters = Letters;
	for (const auto& C : Texts) if (!C.IsValid()) { Side = 0; bWrite = true; break; }
	FString All[Columns];
	for (int32 i = 0; i < Rows; ++i)
	{
		const float Share = FMath::Clamp(float(T - Flipped[i]) / FlipFor, 0.f, 1.f), Z = Top - Pitch * i;
		const bool bFlips = Share < 1.f;
		const int32 Seed = Letters * 31 + i * 7;
		const FString* Parts[3] = { &Now[i].Is, &Now[i].Who, &Now[i].How };
		for (int32 k = 0; k < 3; ++k)
		{
			// Read from the front, right is the writing's -Y.
			Flap(At + Turn.RotateVector(FVector(139.f, -50.f * (From[k] + Until[k]), Z * 100.f)), FVector((Until[k] - From[k]) * 100.f, 6.f, 100.f), bFlips ? FMath::Abs(FMath::Sin(Share * 5.f * PI)) : 0.f);
			if (!bWrite) continue;
			const FString Says = bFlips ? Shuffled(*Parts[k], Seed + k) : *Parts[k];
			if (i == 0 && k == 2) { All[3] = Says; continue; }
			All[k] += Says;
		}
		// A space in the first line keeps the others where they are.
		if (bWrite && i < Rows - 1) for (int32 k = 0; k < 3; ++k) All[k] += TEXT("<br>");
	}
	if (!bWrite && Side == Looks) return;
	if (bWrite) All[2] = TEXT(" ") + All[2];
	for (int32 k = 0; k < Columns; ++k)
	{
		if (bWrite) Write(k, All[k]);
		UTextRenderComponent* C = Texts[k].Get();
		if (!C) continue;
		if (k == 3)
		{
			const FColor Is = Flight == EFlight::Delayed ? FColor(255, 110, 92) : FColor(130, 245, 170);
			if (C->TextRenderColor != Is) C->SetTextRenderColor(Is);
		}
		if (Side != Looks) C->SetWorldLocationAndRotation(At + Turn.RotateVector(FVector(146.f, -100.f * Middle[FMath::Min(k, 2)], k == 3 ? Top * 100.f : (Top - Pitch * 2.f) * 100.f - Sunk)), Turn);
	}
	Side = Looks;
}

void FRunwaySigns::Draw(AActor* Home, double Time, const FVector& Eye, FAirportBoard::EFlight Flight, bool bComesNow, TFunctionRef<void(int32, const FVector&, const FVector&, const FLinearColor&, const FQuat&, float)> Bit)
{
	struct FMessage { const TCHAR* Text; FLinearColor Panel; FColor Letters; };
	static const FMessage Messages[4] = {
		{ TEXT("RUNWAY AHEAD<br>PLANE 9 YEARS LATE"), FLinearColor(.95f, .66f, .06f), FColor(22, 38, 79) },
		{ TEXT("RUNWAY AHEAD<br>PLANE ON ITS WAY"), FLinearColor(.95f, .30f, .04f), FColor(255, 255, 255) },
		{ TEXT("STAY OFF THE RUNWAY<br>PLANE IS LANDING"), FLinearColor(.80f, .02f, .03f), FColor(255, 255, 255) },
		{ TEXT("RUNWAY AHEAD<br>PLANE PARKED BADLY"), FLinearColor(.95f, .66f, .06f), FColor(22, 38, 79) } };
	const int32 Says = Flight == FAirportBoard::EFlight::Landed ? 3 : bComesNow ? 2 : Flight == FAirportBoard::EFlight::Landing ? 1 : 0;
	const FMessage& M = Messages[Says];
	for (int32 i = 0; i < Signs.Num(); ++i)
	{
		FSign& S = Signs[i];
		const bool bNear = bOn && Home && FVector::Dist2D(Eye, S.At) < Seen * 100.f;
		// From behind there is nothing to read.
		const bool bReads = bNear && FVector2f(float(Eye.X - S.At.X), float(Eye.Y - S.At.Y)).Dot(S.Way) < 0.f;
		if (S.bShown != bReads) { S.bShown = bReads; if (UTextRenderComponent* C = S.Text.Get()) C->SetVisibility(bReads); }
		if (!bNear) continue;
		const float Swing = FMath::Sin(float(Time) * .9f + i * 1.7f);
		// The writing looks at whoever comes along.
		const FQuat Turn(FRotator(Swing * 2.f, FMath::RadiansToDegrees(FMath::Atan2(-S.Way.Y, -S.Way.X)), 0));
		const FVector At = S.At + FVector(0, 0, 900.f + 14.f * Swing);
		// While the plane lands, it blinks.
		Bit(0, At, FVector(26, 1360, 330), M.Panel, Turn, Says == 2 ? .5f + .5f * FMath::Sin(float(Time) * 9.f) : .1f);
		Bit(0, At, FVector(20, 1400, 370), FLinearColor(.93f, .95f, .97f), Turn, 0.f);
		for (const float K : { -1.f, 1.f })
		{
			Bit(2, At + Turn.RotateVector(FVector(0, K * 560.f, 260.f)), FVector(7, 7, 200), FLinearColor(.07f, .08f, .09f), Turn, 0.f);
			Bit(1, At + Turn.RotateVector(FVector(0, K * 560.f, 470.f + 10.f * K * Swing)), FVector(250, 250, 300), K < 0.f ? FLinearColor(.80f, .03f, .05f) : FLinearColor(.02f, .36f, .33f), Turn, 0.f);
		}
		if (!bReads) continue;
		UTextRenderComponent* C = S.Text.Get();
		if (!C) { C = AirportBoard::Writing(Home, 125.f, M.Letters); S.Text = C; S.Says = -1; }
		if (S.Says != Says) { S.Says = Says; C->SetText(FText::FromString(M.Text)); C->SetTextRenderColor(M.Letters); }
		C->SetWorldLocationAndRotation(At + Turn.RotateVector(FVector(17, 0, 0)), Turn);
	}
}
