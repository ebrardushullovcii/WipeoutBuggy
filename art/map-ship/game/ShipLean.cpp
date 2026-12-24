// The cruise ship leans, its rail bounces you back, its net throws you back, and the F1 page for all three. Never compiled in the game yet, see art/map-ship/README.md.
#include "ShipLean.h"
#include "BuggyPawn.h"
#include "BuggyTuning.h"
#include "Kismet/GameplayStatics.h"
#include "MapActors.h"
#include "TunePanel.h"

// The same numbers as art/map-ship/lean.json
double FShipLean::Degrees = 6, FShipLean::Every = 45, FShipLean::Crowd = 25, FShipLean::Picture = 100, FShipLean::Throw = 40, FShipLean::Bounce = 70;
std::atomic<float> FShipLean::Now{ 0.f };
double FShipLean::Clock = 0;
int32 FShipLean::Low = 1;
float FShipLean::NetPause = 0.f, FShipLean::RailPause = 0.f;

namespace ShipShape
{
	constexpr double Over = 12, Stay = 8;                       // seconds to get there and back, and seconds it stays
	bool Here(const UWorld* W) { return W && ADriveMap::NameOf(W) == FName("Ship"); }

	/** Where the rail is open: X, Y on the edge of the deck and half the width of the gap, in metres on the map. The game's Y is the other way round. */
	constexpr double Gaps[][3] = {
		{ -198.2, 150, 14 },
		{ 187.8, -148.3, 14 },
		{ -190.2, -150, 14 },
		{ 186.2, 148.5, 14 },
		{ -34.2, 150, 7 },
		{ 23.8, 150, 7 },
		{ 77.8, 150, 7 },
		{ 256.1, 122.5, 7 },
		{ -46.2, -150, 7 },
		{ 61.8, -150, 7 },
		{ 111.8, -150, 7 },
		{ 256.2, -122.5, 7 },
		{ -236.2, 150, 9 },
		{ -138.2, -150, 9 },
		{ 287.4, 88.5, 9 },
		{ 287.5, -88.4, 9 },
		{ -306, 0, 11 },
		{ 312, 0, 11 },
	};
	bool Open(const FVector2D& Edge)
	{
		for (const auto& G : Gaps)
			if (FVector2D::DistSquared(Edge, FVector2D(G[0], -G[1])) < G[2] * G[2]) return true;
		return false;
	}

	/** Half the ship's width at X, in metres. The same line as half_width() in source/design.py. */
	double HalfWidth(double X)
	{
		const double Bow = FMath::Clamp((X - 150.0) / 162.0, 0.0, 1.0), Stern = FMath::Clamp((-262.0 - X) / 44.0, 0.0, 1.0);
		return 150.0 * FMath::Sqrt(1.0 - FMath::Pow(Bow, 2.6)) * FMath::Sqrt(1.0 - FMath::Pow(Stern, 3.0));
	}
	/** Metres past the edge of the deck, below zero on board, and the way out. Good to about a metre where the net hangs. */
	double Past(const FVector2D& P, FVector2D& Out)
	{
		double Best = 1e9;
		FVector2D Edge = P;
		double At = 0;
		const auto Try = [&](double Turn)
		{
			// More points towards bow and stern, where the outline turns.
			const double X = 3.0 - 309.0 * FMath::Cos(PI * FMath::Clamp(Turn, 0.0, 1.0));
			const FVector2D E(X, (P.Y < 0 ? -1.0 : 1.0) * HalfWidth(X));
			const double D = FVector2D::DistSquared(P, E);
			if (D < Best) { Best = D; Edge = E; At = Turn; }
		};
		for (int32 i = 0; i <= 200; ++i) Try(i / 200.0);
		const double Near = At;
		for (int32 i = -20; i <= 20; ++i) Try(Near + i / 4000.0); // again, finer, so the way out is right to a degree or two
		const bool bOn = P.X > -306.0 && P.X < 312.0 && FMath::Abs(P.Y) < HalfWidth(P.X);
		Out = (bOn ? Edge - P : P - Edge).GetSafeNormal();
		return bOn ? -FMath::Sqrt(Best) : FMath::Sqrt(Best);
	}
}

void FShipLean::Start(int32 Side) { Low = Side; Clock = 0; }

void FShipLean::Tick(UWorld* World, float Dt)
{
	using namespace ShipShape;
	if (!Here(World)) { Now = 0.f; Clock = 0; Low = 1; return; }
	Clock += Dt;
	if (Clock >= FMath::Max(Every, 2 * Over + Stay)) { Clock = 0; Low = -Low; }
	double K = Clock < Over ? Clock / Over : Clock < Over + Stay ? 1.0 : FMath::Max(1.0 - (Clock - Over - Stay) / Over, 0.0);
	K = K * K * (3 - 2 * K);
	Now = Degrees * K * Low;

	// The net: whoever drives out into it with some speed flies back onto the deck. Slowly you can use it as a road round the ship.
	NetPause -= Dt;
	RailPause -= Dt;
	ABuggyPawn* Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(World, 0));
	if (!Car) return;
	const FVector At = Car->GetActorLocation() / 100.0, Vel = Car->GetVelocity() / 100.0;
	FVector2D Out;
	const double Far = Past(FVector2D(At), Out), Toward = FVector2D(Vel) | Out;

	// The rail: 1.1 m high and 2.6 m inside the edge. Whoever is about to touch it from the deck bounces off. Jumping over it works, and so does driving in through a gap.
	const double Nose = Far + 2.0 + Toward * 0.05;               // where the front of the car is in three frames
	if (Bounce > 0 && RailPause <= 0.f && Toward > 2 && Far < -2.2 && Nose > -2.6 && At.Z < 15 && !Open(FVector2D(At) - Out * Far))
	{
		RailPause = 0.25f;
		const FVector2D New = FVector2D(Vel) - Out * (Toward * (1 + Bounce / 100.0));
		Car->LaunchFrom(FVector(New, FMath::Max(Vel.Z, 1.5)) * 100.0, Car->GetActorLocation());
		return;
	}
	if (Throw <= 0 || NetPause > 0.f) return;
	if (Far < 3 || Far > 22 || At.Z > 16 || Toward < 6) return;
	NetPause = 2.f;
	const double G = Car->Tuning().Gravity, Up = 9, T = FMath::Sqrt(2 * Up / G) + FMath::Sqrt(2 * (Up - 4) / G);       // 9 m up, and the deck is about 4 m above the net
	Car->LaunchFrom(FVector(-Out * Throw / T, FMath::Sqrt(2 * G * Up)) * 100.0, Car->GetActorLocation());
}

static FTunePageMaker ShipPage(TEXT("Ship"), 37, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	const auto Line = [&P](const TCHAR* Name, const TCHAR* Unit, FName Key, double Step, double Least, double Most, double& Value)
	{
		const double Start = Value;
		double* V = &Value;
		P.Number(Name, Unit, Key, Step, Least, Most, 0, [V] { return *V; }, [V](double New) { *V = New; }).Starts(Start).EveryCar();
	};
	Line(TEXT("How far the deck leans"), TEXT("deg"), "ShipLean", 1, 0, 15, FShipLean::Degrees);
	Line(TEXT("How often it leans"), TEXT("s"), "ShipEvery", 5, 35, 180, FShipLean::Every);
	const auto Shown = [] { return FString::Printf(TEXT("%+.1f deg"), FShipLean::Angle()); };
	P.Action(TEXT("Lean to port now"), [] { FShipLean::Start(1); }, Shown);
	P.Action(TEXT("Lean to starboard now"), [] { FShipLean::Start(-1); }, Shown);
	Line(TEXT("How much the picture leans along"), TEXT("%"), "ShipPicture", 10, 0, 150, FShipLean::Picture);
	Line(TEXT("How much crowds speed up and slow down"), TEXT("%"), "ShipCrowd", 5, 0, 75, FShipLean::Crowd);
	Line(TEXT("How hard the rail bounces you back"), TEXT("%"), "ShipBounce", 10, 0, 150, FShipLean::Bounce);
	Line(TEXT("How far the net throws you"), TEXT("m"), "ShipThrow", 5, 0, 80, FShipLean::Throw);
	Panel.EveryFrame([Me](float) { if (UWorld* W = Me->World(); W && !W->IsPaused()) FShipLean::Tick(W, W->GetDeltaSeconds()); });
}, [](UWorld* W) { return ShipShape::Here(W); });
