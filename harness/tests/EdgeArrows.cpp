// make -C harness arrows. Run build/arrows --old for the same checks with F1's old arrows.
#include "EdgeGuide.h"
#include "SignRoom.h"
#include <cstdio>
#include <cstring>

using namespace EdgeGuide;
using FBody = FSeeCar::FBody;
static constexpr double Rad = 3.141592653589793 / 180.;
static FVector Way(double Yaw) { return FVector(cos(Yaw * Rad), sin(Yaw * Rad), 0); }

// Unreal row vectors, X forward, Y right, Z up. Only this test needs a
// perspective lens. The engine stub's ProjectWorldToScreen always fails.
struct FLens
{
	FVector Eye, Right, Up, Forward;
	double Yaw, Width, Height, Focal, Scale;
	FMatrix Matrix;
	FLens(double Turn, int Pixels, double Hud, bool Rear = false, double Side = 0., double Pitch = -27.17, double Fov = 90.)
	{
		Yaw = Turn;
		Width = Pixels; Height = Width * 9 / 16; Scale = Hud * Height / 1080.;
		Focal = .5 * Width / tan(.5 * Fov * Rad);
		const FVector Flat = Way(Turn);
		Right = Way(Turn + 90);
		Eye = Flat * (Rear ? 230. : -1320.) + Right * Side + FVector(0, 0, Rear ? 290 : 840);
		const double Tilt = (Rear ? -9. : Pitch) * Rad;
		Forward = Flat * cos(Tilt) + FVector(0, 0, sin(Tilt));
		Up = FVector::CrossProduct(Forward, Right);
		const FVector Axes[] = { Right * (2. * Focal / Width), Up * (2. * Focal / Height), FVector::ZeroVector, Forward };
		for (int C = 0; C < 4; ++C)
		{
			for (int R = 0; R < 3; ++R) Matrix.M[R][C] = Axes[C][R];
			Matrix.M[3][C] = C == 2 ? 10. : -(Axes[C] | Eye);
		}
	}
	// Independent pinhole projection in real pixels, including the old HUD scale.
	bool Pixel(FVector P, FVector2f& Out) const
	{
		const FVector D = P - Eye;
		const double Depth = D | Forward;
		if (Depth <= 0) return false;
		Out = FVector2f(float(Width * .5 + (D | Right) * Focal / Depth), float(Height * .5 - (D | Up) * Focal / Depth));
		return true;
	}
	bool Seen(const FBody& B) const
	{
		for (double X : {0., -1., 1.}) for (double Y : {0., -1., 1.}) for (double Z : {.5, 0., 1.})
		{
			FVector2f P;
			const FVector At = B.At + FVector(B.Long * X * B.Way.X - B.Wide * Y * B.Way.Y,
				B.Long * X * B.Way.Y + B.Wide * Y * B.Way.X, Z * B.Tall);
			if (Pixel(At, P) && P.X >= 0 && P.X <= Width && P.Y >= 0 && P.Y <= Height) return true;
		}
		return false;
	}
	bool Guide(const FBody& B, bool IsChest, FHistory& History, float& Angle, int Id = 1) const
	{
		const FView View{ Matrix, Eye, FVector::ZeroVector, Yaw };
		if (bFollowCamera) return View.Arrow(B, History, { int(IsChest), Id }, Angle);
		return View.OldArrow(B.At + FVector(0, 0, IsChest ? 0 : 500), IsChest, Width / Scale, Height / Scale,
			[this](FVector At, FVector2f& S) { if (!Pixel(At, S)) return false; S = S / float(Scale); return true; }, Angle, IsChest ? 0.f : 60.f);
	}
};

static int Failures = 0;
static void Require(bool Pass, const char* What)
{
	if (!Pass) { ++Failures; std::printf("FAIL %s\n", What); }
}

static void Sweep()
{
	int Cases = 0, Visible = 0, FalseBoss = 0, FalseChest = 0, Wrong = 0, Missing = 0, Turns = 0, Changes = 0, Misplaced = 0;
	for (int Pixels : {1280, 1920, 2560}) for (double Hud : {.8, .9, 1., 1.1, 1.2})
	for (bool Rear : {false, true}) for (int Kind : {0, 1, 2, 3})
	for (int Metres : {5, 10, 13, 15, 25, 40, 60, 89, 90, 91, 120, 180, 250})
	{
		const bool IsChest = Kind < 2;
		FBody B = IsChest ? Chest(Way(0) * (Metres * 100.), Kind == 1) : Body(Way(0) * (Metres * 100.), 330, 800);
		if (Kind == 3) { B.Long = 640; B.Tall = 700; B.Way = FVector2f(.6f, .8f); }
		FHistory History;
		int Last = 0, Flips = 0;
		bool InView[360] = {};
		int Steps[360] = {};
		for (int Turn = 0; Turn < 360; ++Turn)
		{
			const FLens Lens(Turn, Pixels, Hud, Rear);
			History.Begin();
			float Angle = 0;
			const bool Shown = Lens.Guide(B, IsChest, History, Angle), Seen = Lens.Seen(B);
			InView[Turn] = Seen;
			++Cases; Visible += Seen;
			if (Shown && Seen) ++(IsChest ? FalseChest : FalseBoss);
			if (!Shown)
			{
				// A whole box behind the eye must get a cue. The old boss
				// setting, 60 m, also runs here as it does in the game.
				if (((B.At - Lens.Eye) | Lens.Forward) < -B.Long - B.Wide - B.Tall) ++Missing;
				continue;
			}
			const int Side = Angle == 180 || Angle == -180 ? 0 : Angle > 0 ? 1 : -1;
			SignRoom::FArrows Layout;
			Layout.Wide = float(Pixels / Lens.Scale); Layout.High = float(Lens.Height / Lens.Scale);
			FVector2f Place;
			if (!Layout.Put(float(FRotator::ClampAxis(Angle)), 96, 114, 104, Place, bFollowCamera)
				|| (Place.X - Layout.Wide * .5f) * Side < 0) ++Misplaced;
			if (Last && Side && Side != Last) ++Flips;
			if (Side) Last = Side;
			if (Seen) continue;
			++Turns;
			// A straight back cue permits either turn. Start with the shorter one.
			Steps[Turn] = Side ? Side : Turn <= 180 ? -1 : 1;
		}
		// Follow every start to the first independently visible sample. Adjacent
		// starts share the same lens samples. With X held the whole car turns.
		for (int Start = 0; Start < 360; ++Start)
		{
			if (!Steps[Start]) continue;
			for (int At = Start; !InView[At]; )
			{
				const int Next = (At + Steps[Start] + 360) % 360;
				if ((Steps[At] && Steps[At] != Steps[Start]) || std::min(Next, 360 - Next) >= std::min(At, 360 - At))
				{
					++Wrong;
					break;
				}
				At = Next;
			}
		}
		Changes += Flips > 1;
	}
	std::printf("%d views, %d visible, visible with arrows: %d bosses, %d chests. %d turns, %d wrong, %d missing, %d repeated flips\n",
		Cases, Visible, FalseBoss, FalseChest, Turns, Wrong, Missing, Changes);
	Require(!FalseBoss && !FalseChest, "a visible body has an arrow");
	Require(Turns && !Wrong && !Missing, "turning toward an arrow must lead into view");
	Require(!Misplaced, "place each cue on the side it points to");
	Require(!Changes, "more than one side change in one slow turn");
}

static void DrivePast()
{
	int Bad = 0;
	for (int Pixels : {1280, 1920, 2560}) for (double Hud : {.8, .9, 1., 1.1, 1.2})
	for (int D : {5, 20, 60, 90, 150, 250}) for (bool IsChest : {false, true})
	{
		FHistory H;
		int Last = 0, Changes = 0;
		const FLens Lens(0, Pixels, Hud);
		for (int Y = -20000; Y <= 20000; Y += 50)
		{
			const FVector At(-D * 100., Y, 0.);
			const FBody B = IsChest ? Chest(At, false) : Body(At, 330, 800);
			H.Begin();
			float A;
			if (!Lens.Guide(B, IsChest, H, A) || fabs(A) == 180) continue;
			const int Side = A > 0 ? 1 : -1;
			Changes += Last && Last != Side;
			Last = Side;
			if (Side * Y < 0 || Lens.Seen(B)) ++Bad;
		}
		if (Changes > 1) ++Bad;
	}
	Require(!Bad, "slow drive past a target");
}

// Somebody who walks to and fro right behind the car. In the film of 29 December the arrow changed its place 9 times in 5 seconds.
static void Swaying()
{
	int Hops = 0, Covers = 0, Rough = 0, Views = 0;
	for (int Pixels : {1280, 1920, 2560}) for (double Hud : {.8, .9, 1., 1.2})
	for (int Metres : {30, 45, 80, 150}) for (double Wide : {1.5, 2.2, 4., 10.})
	{
		const FLens Lens(0, Pixels, Hud);
		const float SheetWide = float(Lens.Width / Lens.Scale), SheetHigh = float(Lens.Height / Lens.Scale);
		const double Farthest = atan2(Wide, double(Metres) - 13.2) / Rad;
		FHistory H; FGlide Glide;
		FVector2f Before(-1.f, -1.f), Goal(-1.f, -1.f);
		int Places = 0;
		for (int Frame = 0; Frame < 600; ++Frame)
		{
			const double Now = Frame / 60.;
			H.Begin();
			float A = 0.f;
			if (!Lens.Guide(Body(FVector(-Metres * 100., Wide * 100. * sin(Now * 2.4), 0.), 330, 700), false, H, A)) { ++Hops; break; }
			SignRoom::FArrows Layout;
			Layout.Wide = SheetWide; Layout.High = SheetHigh;
			FVector2f Place;
			if (!Layout.Put(float(FRotator::ClampAxis(A)), 96, 114, 104, Place, bFollowCamera)) { ++Hops; break; }
			Places += Frame && FVector2f::Distance(Place, Goal) > 60.f;
			Goal = Place;
			float Size = 1.f, Turn = A;
			if (bFollowCamera) Place = Glide.Move({ 1, 1 }, Place, Size, Turn, Now);
			++Views;
			// In the middle it lies below the car, which reaches down to about 330 above the lower edge from the usual distance.
			if (A == 180.f && Goal.Y < SheetHigh - 200.f) ++Covers;
			// A hop is up to 580 wide. No picture may move it by more than an eye can follow.
			if (Frame && FVector2f::Distance(Place, Before) > 110.f) ++Rough;
			Before = Place;
		}
		// Within the calm middle it stays where it is. Somebody who really walks from one side to the other takes it along,
		// into the middle and out of it each time, and with a small HUD past the boost bar: 23 in these 10 seconds at most.
		if (Farthest < 14. ? Places > 0 : Places > 24) ++Hops;
	}
	std::printf("%d views of somebody swaying behind the car: %d hop, %d cover the car, %d rough moves\n", Views, Hops, Covers, Rough);
	Require(!Hops, "somebody who sways behind the car doesn't make the arrow hop");
	Require(!Covers, "straight behind, the arrow lies below the car");
	Require(!Rough, "an arrow glides to another place");
}

// The signs at 1080p with everything on: the keys, the health sign, a boss, the map, the buttons, the car's corner and the weapons. In the film of 29 December a chest's tag lay
// on the health sign and half under the keys.
static void Readable()
{
	const FVector2f Sheet(1920.f, 1080.f);
	const TArray<FBox2f> Always = { FBox2f(FVector2f(655, 18), FVector2f(1255, 151)), FBox2f(FVector2f(636, 178), FVector2f(1284, 278)), FBox2f(FVector2f(1540, 28), FVector2f(1920, 323)),
		FBox2f(FVector2f(26, 660), FVector2f(400, 820)), FBox2f(FVector2f(0, 846), FVector2f(540, 1080)), FBox2f(FVector2f(1372, 868), FVector2f(1920, 1080)) };
	int Hidden = 0, Full = 0, Small = 0, Lost = 0, Faces = 0, FacesHidden = 0, FacesLost = 0;
	for (bool Keys : {false, true}) for (int X = 0; X <= 1920; X += 24) for (int Y = 0; Y <= 1080; Y += 24)
	{
		TArray<FBox2f> Signs = Always;
		if (Keys) Signs.Add(FBox2f(FVector2f(30, 196), FVector2f(550, 690)));
		const FVector2f Spot = FVector2f(float(X), float(Y));
		SignRoom::FArrows Room;
		Room.Placed = Signs; if (Keys) Room.TagMost = 460.f;
		FVector2f At;
		const auto Clear = [&](float Half, float Above, float Below)
		{
			const FBox2f Mine(At - FVector2f(Half, Above) + FVector2f(.1f, .1f), At + FVector2f(Half, Below) - FVector2f(.1f, .1f));
			bool Good = Mine.Min.X >= 0 && Mine.Min.Y >= 0 && Mine.Max.X <= Sheet.X && Mine.Max.Y <= Sheet.Y;
			for (const FBox2f& B : Signs) Good &= !SignRoom::Touch(Mine, B);
			return Good;
		};
		if (Room.Tag(Spot, 66, 44, 66, At, true)) { ++Full; Hidden += !Clear(66, 44, 66); }
		else if (Room.Tag(Spot, 16, 16, 16, At, true)) { ++Small; Hidden += !Clear(16, 16, 16); }
		else ++Lost;
		if (SignRoom::Beside(Spot, 21, 21, 21, Signs, Sheet, 450, At)) { ++Faces; FacesHidden += !Clear(21, 21, 21); }
		// Only where the keys lie over the middle of the left side is it farther to a free place.
		else if (!Keys || X > 550) ++FacesLost;
	}
	std::printf("Chest tags beside the signs: %d with their time, %d small, %d without room, %d not readable. Faces: %d, %d not readable, %d missing\n", Full, Small, Lost, Hidden, Faces, FacesHidden, FacesLost);
	Require(!Hidden && !FacesHidden, "a tag or a face lies on a sign");
	Require(!FacesLost, "a face finds a place beside every sign");
	Require(Lost * 50 < Full, "nearly every chest in the picture keeps its tag");
}

static void Regressions()
{
	FHistory H;
	float A;
	const FLens Front(0, 1920, .9);
	// The lens can move sideways. Here the chest is right of the car,
	// behind and left of the lens.
	const FLens Offset(0, 1920, .9, false, 400);
	Require(Offset.Guide(Chest(FVector(-2500, 100, 0), false), true, H, A) && A < 0, "turn from the eye");
	Require(!Front.Guide(Body(FVector(11000, 0, 0), 330, 800), false, H, A, 2)
		&& Front.Guide(Body(FVector(0, 12500, 0), 330, 800), false, H, A, 3) && A > 0, "two independent bosses");
	const FLens Steep(0, 1920, .9, false, 0, -45);
	Require(Steep.Guide(Chest(FVector(17500, 0, 0), false), true, H, A) && A == 0, "look up for a target over the top");
	const FBody Behind = Chest(FVector(-10000, 0, 0), false);
	const FLens Back(180, 1920, .9, true);
	// Exercise the common camera cut directly. The old race warnings had
	// their own rules, so don't treat these as bosses in the comparison.
	const FView AheadView{ Front.Matrix, Front.Eye, FVector::ZeroVector, Front.Yaw };
	const FView BackView{ Back.Matrix, Back.Eye, FVector::ZeroVector, Back.Yaw };
	for (const auto& Target : { Body(Behind.At, 150, 300), Body(Behind.At, 100, 220), Body(Behind.At, 210, 240) })
	{
		H.Begin();
		Require(AheadView.Arrow(Target, H, {4, 1}, A), "rear target has guidance while looking ahead");
		H.Begin();
		Require(Back.Seen(Target) && !BackView.Arrow(Target, H, {4, 1}, A), "X reveals a pickup, a straggler or a rival");
		H.Begin();
		Require(AheadView.Arrow(Target, H, {4, 1}, A), "release X restores the direction immediately");
	}
	bool Stable = true;
	for (double Yaw : {179.8, 180.2, 179.9, 180.1})
	{
		H.Begin();
		Stable &= FLens(Yaw - 180., 1920, .9).Guide(Behind, true, H, A) && A == 180.f;
	}
	Require(Stable, "rear jitter must keep a neutral cue");
	H.Begin();
	const auto Rim = [](double X) { return Chest(FVector(8680, X, 840), false); };
	const FLens Level(0, 1920, 1., false, 0., 0.);
	// The far corner is 10,155 cm deep and 155 cm closer to the middle.
	// At 90 degrees, the last sliver disappears at Y = 10,310 cm.
	Require(Level.Seen(Rim(10309)) && !Level.Seen(Rim(10315)) && !Level.Seen(Rim(10520)), "border fixture straddles the last visible corner");
	Require(!Level.Guide(Rim(10309), true, H, A), "first visible sliver");
	H.Begin();
	Require(!Level.Guide(Rim(10315), true, H, A), "no flicker five cm outside");
	H.Begin();
	Require(Level.Guide(Rim(10520), true, H, A), "arrow returns once clear");
	struct FBoxOnRoad { FVector At; bool bLeaving = false, bLanded = true; };
	TArray<FBoxOnRoad> Boxes = { { FVector(0, -5000, 0) }, { FVector(0, 5000, 0) } };
	FChoice Choice;
	int Switches = 0, Before = 0;
	for (int Y = -1000; Y <= 1000; Y += 5)
	{
		const FVector Car(0, Y + (Y % 10 ? 15 : -15), 0);
		const auto* Target = Choice.Pick(Boxes, Car, bFollowCamera);
		const int Side = Target == &Boxes[0] ? -1 : 1;
		Switches += Before && Side != Before; Before = Side;
	}
	std::printf("Chest switches in a drive past equal distances: %d\n", Switches);
	Require(Switches == 1, "a clearly nearer chest takes over once");
	Boxes[1].bLeaving = true;
	Require(Choice.Pick(Boxes, FVector(0, 4999, 0), bFollowCamera) == &Boxes[0], "a leaving chest releases the arrow");
	// Block the requested corner, including the wave plate, then the whole side.
	SignRoom::FArrows Room;
	Room.Placed.Add(FBox2f(FVector2f(0, 0), FVector2f(720, 490)));
	FVector2f Place;
	Require(Room.Put(300, 96, 96, 104, Place, bFollowCamera) && Place.X < 960 && Place.Y >= 586, "left arrow clears the wave plate");
	Room.Placed.Add(FBox2f(FVector2f(0, 0), FVector2f(960, 1080)));
	Require(!Room.Put(270, 96, 96, 104, Place, bFollowCamera) || Place.X < 960, "no left arrow on the right");
	SignRoom::FArrows Full;
	Full.Placed.Add(FBox2f(FVector2f(0, 0), FVector2f(935, 1080)));
	Full.Placed.Add(FBox2f(FVector2f(985, 0), FVector2f(1920, 1080)));
	Require(!Full.Tag({960, 540}, 80, 50, 60, Place, true) && Full.Tag({960, 540}, 16, 16, 16, Place, true), "compact badge when no timer fits");
}

int main(int argc, char** argv)
{
	bFollowCamera = !(argc > 1 && !std::strcmp(argv[1], "--old"));
	Sweep();
	DrivePast();
	Swaying();
	Readable();
	Regressions();
	return Failures ? 1 : 0;
}

// Core.cpp normally links the whole game. No asset lookup belongs in a lens test.
[[noreturn]] void HarnessFail(const char* What, const char* File, int Line)
{
	std::fprintf(stderr, "%s:%d: %s\n", File, Line, What);
	std::abort();
}
bool HasAsset_(const FString&) { HarnessFail("unexpected asset lookup", __FILE__, __LINE__); }
