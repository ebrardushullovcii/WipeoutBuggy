// What an online race adds to the race's screens: names over the cars, and a result that goes on until everybody is home. See RaceNet.h.
#include "RaceScreens.h"
#include "Fingers.h"
#include "Camera/PlayerCameraManager.h"
#include "Challenges.h"
#include "Engine/GameViewportClient.h"
#include "Engine/LocalPlayer.h"
#include "RaceController.h"
#include "RaceDirector.h"
#include "RaceNet.h"
#include "SceneView.h"

using namespace Sign;

void SRaceScreens::NameTags(const FPainter& P) const
{
	const FRaceNet* Net = FRaceNet::Now();
	if (!Net || !bNameTags || !Owner.IsValid() || Race->GetPhase() == ERacePhase::Done) return;
	const ULocalPlayer* Player = Owner->GetLocalPlayer();
	const APlayerCameraManager* Cam = Owner->PlayerCameraManager;
	FSceneViewProjectionData Data;
	if (!Cam || !Player || !Player->ViewportClient || !Player->GetProjectionData(Player->ViewportClient->Viewport, Data)) return;
	const FMatrix Matrix = Data.ComputeViewProjectionMatrix();
	for (const FRacer& X : Race->GetRacers())
	{
		if (X.Slot < 0 || X.bPlayer) continue;
		const double Far = FVector::Dist(Cam->GetCameraLocation(), X.Pos) * 0.01;
		const FVector4 At = Matrix.TransformPosition(X.Pos + FVector(0, 0, 210));
		if (Far > 160. || At.W < 100.) continue;
		const FVector2f C((float(At.X / At.W) * .5f + .5f) * W, (.5f - float(At.Y / At.W) * .5f) * H);
		if (C.X < 0 || C.X > W || C.Y < 60 || C.Y > H) continue;
		// Smaller with the distance, but never too small to read.
		const float Px = FMath::Lerp(32.f, 20.f, FMath::Clamp(float(Far) / 60.f, 0.f, 1.f));
		const float Silent = X.bLeft ? 0.f : Net->SilenceOf(X.Slot);
		const FPainter Q = P.Faded(FMath::Clamp(float(160. - Far) / 30.f, 0.f, 1.f));
		Q.Text(Silent > 1.5f ? X.Row.Title + TEXT("...") : X.Row.Title, C - FVector2f(0, Px * 1.3f), EFont::ExtraBold, Px, X.bLeft ? Hex(0xAAB4B9) : Cream, EAlign::Center, 4);
		P.Layer = Q.Layer;
	}
}

void SRaceScreens::ResultTogether(const FPainter& P) const
{
	FRaceNet* Net = FRaceNet::Now();
	if (!Net) return;
	const float T = Race->GetDoneAge() - 1.2f;
	TArray<const FRacer*> List;
	for (const FRacer& X : Race->GetRacers()) List.Add(&X);
	List.StableSort([](const FRacer& A, const FRacer& B) { return A.bGone != B.bGone ? B.bGone : A.bGone ? A.Time > B.Time : A.bFinished != B.bFinished ? A.bFinished : A.bFinished ? A.Time < B.Time : A.Spot.S > B.Spot.S; });
	const bool bOver = !Net->AnyoneDriving(*Race);
	float Y, An; Drop(T / .75f, Y, An);
	const float Wide = 940.f, Line = Fingers::Used() ? FMath::Min((H - 430.f) / FMath::Max(List.Num(), 1), 74.f) : 74.f, Tall = 176.f + List.Num() * Line + 232.f;
	const FVector2f Base(Fingers::Used() ? (W - Wide) * .5f : W - 60 - Wide, FMath::Max((H - Tall) * .5f, Fingers::Used() ? 4.f : 30.f));
	const FPainter S = P.Group(Base + FVector2f(0, Y), { Wide, Tall }, 1, An, { .5f, -.25f });
	S.Plate(EPlate::Navy, { 0, 0 }, { Wide, Tall });
	const int32 Mine = List.IndexOfByKey(Me);
	static const TCHAR* Ends[] = { TEXT("th"), TEXT("st"), TEXT("nd"), TEXT("rd") };
	S.Text(Me->bGone ? FString(TEXT("SPLASH!")) : !Me->bFinished ? FString(TEXT("OUT OF TIME")) : Mine == 0 ? FString(TEXT("YOU WIN!")) : FString::Printf(TEXT("YOU'RE %d%s"), Mine + 1, Ends[Mine < 3 ? Mine + 1 : 0]), { 48, 26 }, EFont::Sign, 76, Mustard);
	S.Text(bOver ? FString::Printf(TEXT("+%d garage points"), Race->GetGaragePoints()) : FString(TEXT("The others are still racing.")), { 50, 122 }, EFont::Bold, 30);
	for (int32 i = 0; i < List.Num(); ++i)
	{
		const FRacer& X = *List[i];
		const FVector2f At(44, 176 + i * Line);
		S.Fill(At, { Wide - 88, Line - 8 }, X.bPlayer ? NavyLight : Ink, 12);
		S.Text(FString::FromInt(i + 1), At + FVector2f(34, 6), EFont::Sign, 42, X.bPlayer ? Mustard : Cream, EAlign::Center);
		S.Circle(At + FVector2f(100, 33), 29, X.bPlayer ? Mustard : X.Slot >= 0 ? Teal : Empty);
		S.Image(FaceOf(*Race, X), At + FVector2f(73, 6), { 54, 54 });
		const FRacePerson* Self = X.bPlayer ? Net->Person(Net->GetMe()) : nullptr;
		S.Text(Self ? Self->Name + TEXT(" (you)") : X.Row.Title, At + FVector2f(148, 14), EFont::ExtraBold, 31, X.bPlayer ? Mustard : Cream);
		const float Time = FMath::RoundToFloat(X.Time * 100.f) / 100.f;
		const FString Is = X.bGone ? FString(TEXT("went for a swim")) : X.bFinished ? FString::Printf(TEXT("%d:%05.2f"), int32(Time) / 60, FMath::Fmod(Time, 60.f)) : bOver ? FString(TEXT("-")) : FString::Printf(TEXT("%d%%"), FMath::Clamp(FMath::FloorToInt(X.Spot.S / FMath::Max(Race->LineFor(X), 1.f) * 100.f), 0, 99));
		const float Used = S.Text(Is, At + FVector2f(Wide - 88 - 24, 12), EFont::Black, 34, X.bFinished && !X.bGone ? Cream : Hex(0xAAB4B9), EAlign::Right);
		if (X.bLeft) S.Text(TEXT("left"), At + FVector2f(Wide - 88 - 44 - Used, 18), EFont::Bold, 26, Hex(0xAAB4B9), EAlign::Right);
	}
	float L = 176 + List.Num() * Line + 14;
	const bool bHost = Net->IsHost(), bAlone = Net->GetPeople().Num() < 2;
	S.Text(bAlone ? TEXT("Everybody else has left.") : !bHost ? TEXT("The host starts the next race. You come along by yourself.") : bOver ? TEXT("You're the host. Another one?") : TEXT("You're the host, so you can go on once everybody is home."), { 50, L }, EFont::Bold, 27);
	L += 56 + 34;
	ARaceController* C = Owner.Get();
	struct FButton { FName Id; const TCHAR* Text; EPlate Kind; float Wide; TFunction<void()> Act; };
	TArray<FButton> Buttons;
	if (bHost && !bAlone) Buttons.Add({ "Again", TEXT("Race again"), bOver ? EPlate::Mustard : EPlate::Off, 320, [C, bOver] { if (bOver) C->AgainTogether(); } });
	Buttons.Add({ "Lobby", TEXT("To the lobby"), bHost && !bOver ? EPlate::Off : Buttons.IsEmpty() ? EPlate::Mustard : EPlate::Cream, 290, [C] { C->LeaveTogether(true); } });
	Buttons.Add({ "Leave", TEXT("Leave"), EPlate::Cream, 190, [C] { C->LeaveTogether(false); } });
	float X = 44;
	for (const FButton& B : Buttons)
	{
		const FVector2f A(X, L), Size(B.Wide, 92);
		if (Spots.Is(B.Id)) S.FocusRing(A, Size);
		S.Plate(B.Kind, A, Size);
		S.Text(B.Text, A + FVector2f(Size.X * .5f, 25), EFont::Sign, 32, B.Kind == EPlate::Off ? Cream : Ink, EAlign::Center);
		Spots.Add({ B.Id, Base + A, Size, B.Act });
		X += B.Wide + 16;
	}
	P.Layer = S.Layer;
}
