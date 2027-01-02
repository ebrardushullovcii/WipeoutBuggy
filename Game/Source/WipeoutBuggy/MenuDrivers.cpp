// New drivers: the notes while driving, and the entrance after the round. See MenuScreens.h and Challenges.h.
#include "MenuScreens.h"
#include "Fingers.h"
#include "Crowd.h"
#include "Challenges.h"
#include "DriverVoice.h"
#include "GameData.h"
#include "RoundController.h"
#include "RoundGame.h"

using namespace Sign;

namespace
{
	/** unlock_new opens its padlock here. */
	constexpr float OpensAt = .75f, SpeaksAt = 2.6f;
}

/** Small signs on the right while driving. A new driver gets a big one. */
void SMenuScreens::Notes(FPainter& P)
{
	// On a phone the right side belongs to the thumb. There it comes down in the middle, in the sky below the tank, the boss and the line for tricks.
	const bool bTouch = Fingers::Used();
	float Y = bTouch ? (Round->Crowd() && Round->Crowd()->Boss() ? 236.f : 168.f) : Round->IsEndless() ? 566.f : 350.f; // below the record
	for (const FChallenges::FNote& N : Goals.Notes)
	{
		const float Lasts = N.bNew ? 5.f : 2.6f, In = EaseOut(N.Age / .25f), Out = FMath::Clamp((Lasts - N.Age) / .25f, 0.f, 1.f), Slide = (1.f - In * Out) * 640.f;
		const FLinearColor C = N.bNew ? Ink : Cream;
		const float Px = N.bNew ? 40.f : bTouch ? 30.f : 28.f, Face = N.bNew ? 116.f : bTouch ? 54.f : 72.f, High = N.bNew ? 148.f : bTouch ? 66.f : 88.f;
		const float TW = Measure(N.Text, Font(N.bNew ? EFont::Sign : EFont::Bold, Px)).X, Most = 600.f, K = FMath::Min(1.f, (Most - Face - 70.f) / FMath::Max(TW, 1.f)), Wide = FMath::Max(Face + 70.f + TW * K, N.bNew ? 480.f : 0.f);
		const FVector2f At = bTouch ? FVector2f((W - Wide) * .5f, Y - Slide * .6f) : FVector2f(W - 30.f - Wide + Slide, Y);
		P.Plate(N.bNew ? EPlate::Mustard : EPlate::Navy, At, { Wide, High });
		const float Hop = N.bNew && !FGameSettings::Live.bCalm ? 8.f * FMath::Abs(FMath::Sin(N.Age * 7.f)) : 0.f;
		P.Image(FChallenges::Icon(N.Driver, !N.bNew), At + FVector2f(22, (High - Face) * .5f - Hop), { Face, Face });
		if (N.bNew) P.Text(TEXT("New driver!"), At + FVector2f(Face + 42, 24), EFont::ExtraBold, 30, C);
		P.Text(N.Text, At + FVector2f(Face + 42, N.bNew ? 64.f : (High - Px * 1.25f) * .5f), N.bNew ? EFont::Sign : EFont::Bold, Px * K, C);
		if (N.bNew && Heralded != N.Driver) { Heralded = N.Driver; Sound(TEXT("pick_driver"), 10, FChallenges::Everyone().Find(N.Driver) % 10 + 1); Confetti(At + FVector2f(80, 74), 26); }
		Y += High + 18.f;
	}
}

/** Somebody new wants to drive: a padlock, a silhouette, and then the whole person on the beach. */
void SMenuScreens::Meet(FPainter& P)
{
	const FKeyName KeyTake = FGameSettings::Get().Hint(EAct::Accept);
	const FKeyName KeyLater = FGameSettings::Get().Hint(EAct::Back);
	const TArray<FName>& New = Me().NewDrivers();
	if (New.IsEmpty()) { Open(AfterMeet); return; }
	const FName Who = New[0];
	const FDataRow& Row = FGameData::Get().Table("drivers").Get(Who);
	const float T = Now - PageAt;
	const bool bCalm = FGameSettings::Live.bCalm;
	if (MeetStep == 0) { MeetStep = 1; Sound(TEXT("unlock_new")); }
	if (MeetStep == 1 && T > SpeaksAt) { MeetStep = 2; if (!UDriverVoice::Hello(Owner.Get(), Who)) Sound(TEXT("pick_driver"), 10, FChallenges::Everyone().Find(Who) % 10 + 1); }

	if (T < OpensAt)
	{
		// Who is it?
		P.Fill({ 0, 0 }, { W, H }, Red);
		const FVector2f C(W * .5f, H * .47f);
		P.Fan(C, 1700.f, 20, bCalm ? 0.0 : Now * 10.0, Mustard);
		const float Rattle = bCalm ? 0.f : FMath::Sin(T * 70.f) * 9.f * T / OpensAt, S = 460.f + 60.f * T;
		P.Image(FChallenges::Icon(Who), C - FVector2f(S, S) * .5f + FVector2f(Rattle, 0), { S, S }, Ink);
		Lock(P, C + FVector2f(Rattle, 40), 190);
		P.Text(TEXT("Somebody wants to drive!"), { W * .5f, H - 200 }, EFont::Sign, 64, Cream, EAlign::Center, 6);
		return;
	}
	if (MeetShown != Who) { MeetShown = Who; for (const float X : { .2f, .5f, .8f }) Confetti({ W * X, H * .3f }, 40); }
	const float In = T - OpensAt;
	Backdrop(P, *FChallenges::Photo(Who));
	if (In < .25f) P.Fill({ 0, 0 }, { W, H }, FLinearColor(1.f, .95f, .8f, bCalm ? 0.f : 1.f - In / .25f));

	float Angle; const float S = Slam(In / .4f, Angle);
	const FString Name = Row.Text("DisplayName");
	const float NPx = FMath::Min(96.f, 96.f * 800.f / FMath::Max(Measure(Name, Font(EFont::Sign, 96)).X, 1.f));
	const FPainter Q = P.Group({ W - 960, 70 }, { 900, 260 }, S, Angle);
	Q.Plate(EPlate::Rivets, { 0, 0 }, { 900, 220 });
	Q.Text(TEXT("New driver"), { 50, 26 }, EFont::ExtraBold, 36, Cream);
	Q.Text(Name, { 50, 76 }, EFont::Sign, NPx, Mustard);
	P.Layer = Q.Layer;
	if (const float A = EaseOut((In - .5f) / .35f); A > 0.f)
	{
		const FPainter B = P.Faded(A);
		const FVector2f At(W - 960, H - 372 + (1.f - A) * 50.f);
		B.Plate(EPlate::Navy, At, { 900, 170 });
		B.Text(TEXT("How you did it"), At + FVector2f(34, 22), EFont::ExtraBold, 26, Cream);
		const float Room = 832.f; const FString How = FChallenges::Text(Who), Good = Row.Text("What");
		B.Text(How, At + FVector2f(34, 56), EFont::Bold, FMath::Min(29.f, 29.f * Room / FMath::Max(Measure(How, Font(EFont::Bold, 29)).X, 1.f)), Cream);
		const float GW = Measure(Good, Font(EFont::ExtraBold, 29)).X;
		B.Fill(At + FVector2f(34, 102), { GW + 36, 50 }, Ink, 10);
		B.Text(Good, At + FVector2f(52, 107), EFont::ExtraBold, 29, Mustard);
		P.Layer = B.Layer;
	}
	if (In < .9f) return;
	Button(P, "Take", EPlate::Mustard, { W - 960, H - 134 }, { 560, 100 }, TEXT("Take the wheel!"), 40, [this, Who] { Pick.Driver = Who; ShownDriver = FMath::Max(FChallenges::Everyone().Find(Who), 0); Keep(); Sound(TEXT("ui_click"), 3); Greeted(Who); }, &KeyTake);
	Button(P, "Later", EPlate::Navy, { W - 380, H - 134 }, { 320, 100 }, TEXT("Later"), 36, [this, Who] { Sound(TEXT("ui_back"), 2); Greeted(Who); }, &KeyLater);
}

/** The next one in the queue, or on to where the player was going. */
void SMenuScreens::Greeted(FName Who)
{
	Me().Met(Who);
	const EMenu To = Me().NewDrivers().Num() ? EMenu::Meet : AfterMeet;
	Open(To);
}
