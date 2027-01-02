#include "Barefoot.h"
#include "GameData.h"
#include "MenuScreens.h"
#include "SignKit.h"
#include "Trophies.h"
#include "TunePanel.h"

using namespace Sign;

namespace
{
	FName FootKey(FName Mode, FName Place) { return FName(*FString::Printf(TEXT("Foot_%s_%s"), *Mode.ToString(), *Place.ToString())); }
	double PressedAt = -100.;
}

bool Barefoot::Has(FName Mode, FName Place) { return FTrophies::Get().BestOf(FootKey(Mode, Place)) > 0.; }
int32 Barefoot::Count(FName Mode) { return FTrophies::Get().BestsLike(Mode.IsNone() ? FString(TEXT("Foot_")) : FString::Printf(TEXT("Foot_%s_"), *Mode.ToString())); }

void Barefoot::Win(FName Mode, FName Place)
{
	if (Place.IsNone()) return;
	FTrophies::Get().Best(FootKey(Mode, Place), 1.);
	FTrophies::Get().Best("Footprints", Count());
}

void Barefoot::TakeBack() { FTrophies::Get().ForgetBests(TEXT("Foot")); }

void Barefoot::Print(const FPainter& P, FVector2f Middle, float High, const FLinearColor& Color, float Degrees)
{
	const FPainter Q = P.Group(Middle - FVector2f(High * .5f, High * .5f), { High, High }, 1.f, Degrees);
	const float K = High / 100.f;
	// The sole, a little narrower on the inside, and five toes above it.
	TArray<FVector2f> Sole;
	for (int32 i = 0; i < 28; ++i)
	{
		const float A = i * 2.f * PI / 28.f, Down = -FMath::Cos(A), Wide = FMath::Lerp(25.f, 15.f, (Down + 1.f) * .5f);
		Sole.Add(FVector2f(50.f + FMath::Sin(A) * Wide, 63.f + Down * 35.f) * K);
	}
	Q.Shape(Sole, Color);
	const FVector3f Toes[] = { { 33, 20, 9.5f }, { 48, 12, 7 }, { 61, 13, 6 }, { 72, 18, 5.5f }, { 80, 27, 5 } };
	for (const FVector3f& T : Toes) Q.Circle(FVector2f(T.X, T.Y) * K, T.Z * K, Color);
	P.Layer = Q.Layer;
}

void Barefoot::Face(const FPainter& P, FVector2f At, FVector2f Size, bool bFocus, FName Mode, FName Place)
{
	const FPainter B = P.Group(At, Size, bFocus ? 1.04f : 1.f);
	if (bFocus) B.FocusRing({ 0, 0 }, Size);
	B.Plate(bOn ? EPlate::Mustard : EPlate::Navy, { 0, 0 }, Size);
	const FLinearColor Ink2 = bOn ? Ink : Cream;
	const float Foot = FMath::Min(Size.Y * .62f, 54.f), Px = FMath::Min(Size.Y * .42f, 34.f), Left = Foot + 26.f, Box = Px * 1.1f;
	Print(B, { 16.f + Foot * .5f, Size.Y * .5f }, Foot, Has(Mode, Place) ? (bOn ? Red : Mustard) : Ink2, 14.f);
	const float Room = Size.X - Left - Box - 34.f, Fits = FMath::Min(Px, Px * Room / FMath::Max(Measure(TEXT("Barefoot"), Font(EFont::Sign, Px)).X, 1.f));
	B.Text(TEXT("Barefoot"), { Left, Size.Y * .5f - Fits * .70f }, EFont::Sign, Fits, Ink2);
	const FVector2f C(Size.X - 20.f - Box, (Size.Y - Box) * .5f);
	B.Outlined(C, { Box, Box }, bOn ? Teal : Hex(0x0E1B28), 8, 3, Ink2);
	if (bOn) B.Piece(TEXT("check"), C + FVector2f(3, 3), { Box - 6.f, Box - 6.f });
	P.Layer = B.Layer;
}

void Barefoot::Note(const FPainter& P, FVector2f At, float Wide, bool bUp, FName Mode, FName Place)
{
	const FString Says = Has(Mode, Place) ? FString(TEXT("Your footprint is here already. Win with nothing you bought to walk it again.")) : FString(TEXT("Everything you bought stays at home. Win like that and you leave a footprint here."));
	const float High = LineCount(Says, Wide - 44.f, Font(EFont::Bold, 26)) * 31.f + 34.f;
	FPainter Q = P;
	Q.Layer += 400; // over whatever the page paints after it
	const FVector2f A(At.X, bUp ? At.Y - High - 10.f : At.Y);
	Q.Plate(EPlate::Navy, A, { Wide, High });
	Q.Wrapped(Says, A + FVector2f(22, 16), Wide - 44.f, EFont::Bold, 26, Cream, 1.18f);
}

void Barefoot::Press() { bOn = !bOn; PressedAt = FPlatformTime::Seconds(); }
bool Barefoot::JustPressed() { return FPlatformTime::Seconds() - PressedAt < 4.; }

struct FBarefootSwitch { static void Draw(SMenuScreens& M, const FPainter& P, FVector2f At, FVector2f Size, FName Mode, FName Place, bool bNoteUp); };
void Barefoot::Button(SMenuScreens& M, const FPainter& P, FVector2f At, FVector2f Size, FName Mode, FName Place, bool bNoteUp) { FBarefootSwitch::Draw(M, P, At, Size, Mode, Place, bNoteUp); }

void FBarefootSwitch::Draw(SMenuScreens& M, const FPainter& P, FVector2f At, FVector2f Size, FName Mode, FName Place, bool bNoteUp)
{
	using namespace Barefoot;
	const bool bFocus = M.On("Barefoot");
	Face(P, At, Size, bFocus, Mode, Place);
	if (bFocus || JustPressed()) Note(P, { FMath::Min(At.X, M.W - 450.f), bNoteUp ? At.Y : At.Y + Size.Y + 10.f }, 420.f, bNoteUp, Mode, Place);
	M.Add("Barefoot", At, Size, [&M] { Press(); M.Sound(TEXT("ui_click"), 3); }, true);
}

static FTunePageMaker BarefootTune(TEXT("Barefoot"), 52, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	P.Group = ETuneGroup::Rounds;
	// The same switch as on the pages before a game, so it changes nobody's rules behind their back.
	P.Switch(TEXT("Barefoot from the next game on"), "Barefoot", [] { return Barefoot::bOn; }, [](bool b) { Barefoot::bOn = b; }).Starts(0).EveryCar().Looks();
	P.Action(TEXT("Footprints"), [] {}, [] { return FString::Printf(TEXT("%d: Wipeout %d, Survival %d, Tower Defense %d, Races %d"), Barefoot::Count(), Barefoot::Count("Wipeout"), Barefoot::Count("Survival"), Barefoot::Count("TowerDefense"), Barefoot::Count("Races")); }).Looks();
	P.Action(TEXT("Leave footprints everywhere"), [Me]
	{
		for (const FDataRow& R : FGameData::Get().Table("maps").Rows) Barefoot::Win("Wipeout", FName(*R.Cells[0]));
		Me->Say(TEXT("One on every map of the main game"));
	}).Careful();
	P.Action(TEXT("Wash all footprints away"), [Me] { Barefoot::TakeBack(); Me->Say(TEXT("The sand is smooth again")); }).Careful();
});
