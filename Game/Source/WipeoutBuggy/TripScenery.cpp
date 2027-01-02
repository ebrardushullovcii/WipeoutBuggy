#include "TripScenery.h"
#include "TripTables.h"

namespace
{
	/** Big things keep to squares this wide, so that a car always fits between two of them. */
	constexpr double BigSquare = 4800.;
	/** Corn stands this far apart. */
	constexpr double FieldStep = 480.;
	/** Nothing stands this close to where a trip starts. */
	constexpr double StartFree = 2800.;
}

FLandScenery::FLandScenery(TSharedPtr<const FEndlessLand> InLand) : Land(InLand)
{
	const TArray<FLandZone>& Zones = Land->AllZones();
	for (auto& Kind : Of) Kind.SetNum(Zones.Num());
	RowsOf.SetNum(Zones.Num());
	static const FName Places[] = { "Any", "Dry", "Shore", "Level", "Lane", "Field", "Verge", "Belt", "Grass", "Road", "Plaza", "Lawn" };
	const auto Pieces = [](const FDataRow& R, FLandModel& M)
	{
		TArray<FString> Parts;
		R.Text("Models").ParseIntoArray(Parts, TEXT("+"));
		FString Folder;
		for (const FString& Part : Parts)
		{
			FString Path = Part, High;
			if (Part.Split(TEXT("^"), &Path, &High)) M.Lift.Add(FCString::Atof(*High)); else M.Lift.Add(0.f);
			if (Path.Contains(TEXT("/"))) Folder = FPaths::GetPath(Path) + TEXT("/"); else Path = Folder + Path;
			M.Pieces.Add(Path);
		}
		M.Scale = R.Num("Scale"); M.Sink = R.Num("Sink"); M.Solid = R.Num("Solid"); M.SolidHigh = R.Num("SolidHigh");
		return !M.Pieces.IsEmpty();
	};
	TripTables::Read(TEXT("trip_scenery.csv"), [&](const FDataRow& R)
	{
		const FName Home = R.Name("Zone");
		const int32 Zone = Zones.IndexOfByPredicate([&](const FLandZone& Z) { return Z.Name == Home; });
		if (Zone == INDEX_NONE) return;
		FLandModel M;
		M.Name = R.Name("Name"); M.DisplayName = R.Text("DisplayName"); M.Zone = Zone; M.Prize = R.Name("Prize");
		static const FName Kinds[] = { "Sight", "Big", "Small", "Field", "Tuft", "Giant", "Bed" };
		for (int32 i = 0; i < 7; ++i) if (R.Name("Kind") == Kinds[i]) M.Kind = FLandModel::EKind(i);
		for (int32 i = 0; i < 12; ++i) if (R.Name("Where") == Places[i]) M.Where = FLandModel::EWhere(i);
		if (!Pieces(R, M)) return;
		M.Crown = R.Num("Crown"); M.PerTile = R.Num("PerTile");
		if (R.Name("Kind") == "Row")
		{
			M.RowStep = FMath::Max(M.Solid, 1.f); M.RowTurn = M.SolidHigh;
			M.Solid = M.SolidHigh = 0.f;
			M.Where = FLandModel::EWhere::Road;
			RowsOf[Zone].Add(All.Num());
		}
		else Of[int32(M.Kind)][Zone].Add(All.Num());
		All.Add(MoveTemp(M));
	});
	// Each line is a part of a place. The same model in the same size is one model, however often it stands there.
	const auto Part = [&](const FDataRow& R, const TCHAR* Column, TArray<FLandPlace>& To)
	{
		const FName Home = R.Name("Zone"), Name = R.Name(Column);
		const int32 Zone = Zones.IndexOfByPredicate([&](const FLandZone& Z) { return Z.Name == Home; });
		FLandModel M;
		if (Zone == INDEX_NONE || !Pieces(R, M)) return;
		FLandPlace* P = To.FindByPredicate([&](const FLandPlace& Set) { return Set.Name == Name && Set.Zone == Zone; });
		if (!P)
		{
			P = &To.AddDefaulted_GetRef();
			P->Name = Name; P->Zone = Zone; P->Share = R.Num("Share"); P->Beside = R.Num("Beside");
			for (int32 i = 0; i < 12; ++i) if (R.Name("Where") == Places[i]) P->Where = FLandModel::EWhere(i);
		}
		M.Name = FName(*FPaths::GetCleanFilename(M.Pieces[0])); M.Zone = Zone; M.PostX = R.Num("PostX"); M.PostY = R.Num("PostY");
		M.Kind = R.Num("Big") > 0.f ? FLandModel::EKind::Big : FLandModel::EKind::Small;
		int32 Index = All.IndexOfByPredicate([&](const FLandModel& Known) { return Known.PerTile == 0.f && Known.Kind == M.Kind && Known.Zone == Zone && Known.Pieces == M.Pieces && Known.Scale == M.Scale && Known.Solid == M.Solid && Known.Sink == M.Sink && Known.PostX == M.PostX && Known.PostY == M.PostY; });
		if (Index == INDEX_NONE) Index = All.Add(MoveTemp(M));
		P->Parts.Add({ Index, FVector2D(R.Num("X"), R.Num("Y")), R.Num("Yaw") });
	};
	TripTables::Read(TEXT("trip_places.csv"), [&](const FDataRow& R) { Part(R, TEXT("Place"), Sets); });
	TripTables::Read(TEXT("trip_sights.csv"), [&](const FDataRow& R) { Part(R, TEXT("Sight"), SightSets); });
}

const FLandPlace* FLandScenery::Around(FIntPoint Patch) const
{
	// The start's sight stands on ordinary ground.
	const int32 Yard = Patch == FIntPoint(0, 0) ? INDEX_NONE : Land->YardOf(Patch);
	if (Yard == INDEX_NONE) return nullptr;
	const int32 Zone = Land->ZoneOf(Patch);
	const FName Name = Land->AllZones()[Zone].Yards[Yard].Sight;
	return SightSets.FindByPredicate([&](const FLandPlace& Set) { return Set.Name == Name && Set.Zone == Zone; });
}

bool FLandScenery::PlaceOn(FIntPoint K, float More, int32& Set, FVector2D& Middle, float& Yaw) const
{
	if (!PickPlace(K, More, Set, Middle, Yaw)) return false;
	// A giant that stands there has the ground to itself, so whoever asks gets the same answer as the land.
	const FIntPoint Cell(FMath::FloorToInt32(Middle.X / (GiantStep * 100.)), FMath::FloorToInt32(Middle.Y / (GiantStep * 100.)));
	for (int32 Y = -1; Y <= 1; ++Y) for (int32 X = -1; X <= 1; ++X)
		if (FLandThing G; Giant(Cell + FIntPoint(X, Y), G) && (Middle - FVector2D(G.At)).SizeSquared() < FMath::Square(All[G.Model].Solid * 100. + 2600.)) return false;
	return true;
}

bool FLandScenery::PickPlace(FIntPoint K, float More, int32& Set, FVector2D& Middle, float& Yaw) const
{
	if (Sets.IsEmpty() || More <= 0.f) return false;
	// What stands on a plaza stands in the middle of it, and nearly every plaza has something. A tile never holds two of them.
	const FVector2D Center((K.X + .5) * Tile, (K.Y + .5) * Tile);
	if (Land->IsCity())
	{
		// One block, one place. It has room for a whole row of houses.
		const FLandMix Mix = Land->MixAt(Center);
		static const FLandModel::EWhere Kinds[] = { FLandModel::EWhere::Plaza, FLandModel::EWhere::Lawn, FLandModel::EWhere::Field };
		const FLandModel::EWhere Kind = Kinds[Land->BlockKind(K.X, K.Y)];
		if (Mix.ToMiddle < 60.f || (Center - Land->Middle(FIntPoint(0, 0))).Size() < 6000.) return false;
		float Sum = 0.f;
		for (const FLandPlace& S : Sets) if (S.Zone == Mix.Main && S.Where == Kind) Sum += S.Share;
		float Roll = Land->Chance(K.X, K.Y, 36) * Sum;
		for (int32 i = 0; i < Sets.Num(); ++i) if (Sets[i].Zone == Mix.Main && Sets[i].Where == Kind && (Roll -= Sets[i].Share) < 0.f)
		{
			Set = i; Middle = Center; Yaw = int32(Land->Chance(K.X, K.Y, 37) * 4.f) * (Kind == FLandModel::EWhere::Field ? 180.f : 90.f); // the bays of a car park all lie one way
			return true;
		}
		return false;
	}
	if (const FLandMix Mix = Land->MixAt(Center); Land->AllZones()[Mix.Main].Pattern == ELandPattern::Park)
	{
		FVector2D P;
		Land->Plaza(Center.X / 100., Center.Y / 100., P);
		P *= 100.;
		if (P.X >= K.X * Tile && P.X < (K.X + 1) * Tile && P.Y >= K.Y * Tile && P.Y < (K.Y + 1) * Tile)
		{
			float Sum = 0.f;
			for (const FLandPlace& S : Sets) if (S.Zone == Mix.Main && S.Where == FLandModel::EWhere::Plaza) Sum += S.Share;
			float Roll = Land->Chance(K.X, K.Y, 36) * Sum * 1.1f;
			const FLandMix Own = Land->MixAt(P);
			if (Own.Main == Mix.Main && Own.ToMiddle > 60.f && FMath::Abs(Land->RoadAt(P)) > 27. && P.SizeSquared() > 3600. * 3600. && (P - Land->Middle(FIntPoint(0, 0))).Size() > 6000.)
				for (int32 i = 0; i < Sets.Num(); ++i) if (Sets[i].Zone == Mix.Main && Sets[i].Where == FLandModel::EWhere::Plaza && (Roll -= Sets[i].Share) < 0.f)
				{
					Set = i; Middle = P; Yaw = int32(Land->Chance(K.X, K.Y, 37) * 6.f) * 60.f;
					return true;
				}
			return false;
		}
	}
	if (Sets.IsEmpty() || PlaceShare <= 0.f) return false;
	// One tile in sixteen of the bed belongs to the sheep, so that whoever wants to count them never has far to go.
	const bool bBed = Land->AllZones()[Land->MixAt(FVector2D(K.X + .5, K.Y + .5) * Tile).Main].Name == "Nap", bSheep = bBed && (K.X & 3) == 1 && (K.Y & 3) == 2;
	if (!bSheep && Land->Chance(K.X, K.Y, 31) * 100.f >= PlaceShare * FMath::Min(More, 1.5f)) return false;
	// A few tries, because half of the land is a slope, a pool or already taken by a hump.
	const int32 Tries = bBed ? 14 : 6;
	for (int32 Again = 0; Again < Tries; ++Again)
	{
		const uint32 Salt = 40u + uint32(Again) * 5u;
		FVector2D P((K.X + .27 + .46 * Land->Chance(K.X, K.Y, Salt)) * Tile, (K.Y + .27 + .46 * Land->Chance(K.X, K.Y, Salt + 1)) * Tile);
		const int32 Zone = Land->MixAt(P).Main;
		float Sum = 0.f;
		for (const FLandPlace& S : Sets) if (S.Zone == Zone && S.Where != FLandModel::EWhere::Plaza) Sum += S.Share;
		float Roll = Land->Chance(K.X, K.Y, Salt + 2) * Sum;
		int32 Pick = INDEX_NONE;
		if (bSheep) Pick = Sets.IndexOfByPredicate([&](const FLandPlace& S) { return S.Zone == Zone && S.Name == "SheepPen"; });
		for (int32 i = 0; i < Sets.Num() && Pick == INDEX_NONE; ++i) if (Sets[i].Zone == Zone && Sets[i].Where != FLandModel::EWhere::Plaza && (Roll -= Sets[i].Share) < 0.f) Pick = i;
		if (Pick == INDEX_NONE) continue;
		const FLandPlace& S = Sets[Pick];
		float Turn = Land->Chance(K.X, K.Y, Salt + 3) * 360.f;
		const bool bRoad = S.Where == FLandModel::EWhere::Road;
		if (bRoad)
		{
			const double Side = Land->Chance(K.X, K.Y, Salt + 4) < .5f ? -1. : 1.;
			if (!Land->ToRoad(P, S.Beside * Side, Turn)) continue;
			// The same side of it always looks at the road.
			if (Side < 0.) Turn += 180.f;
			// It has to stay on its own tile, whose ground it stands on.
			const FVector2D In = P / Tile - FVector2D(K);
			if (In.X < .22 || In.X > .78 || In.Y < .22 || In.Y > .78) continue;
		}
		else if (FMath::Abs(Land->RoadAt(P)) < 24.) continue;
		const FLandMix Mix = Land->MixAt(P);
		if (Mix.Main != Zone || Mix.ToMiddle < Land->YardWide(Mix.Patch) - 9.f || P.SizeSquared() < 3600. * 3600. || (P - Land->Middle(FIntPoint(0, 0))).Size() < 6000.) continue;
		const float H = Land->Height(P);
		if (!Suits(bRoad ? FLandModel::EWhere::Dry : S.Where, P, Mix, H)) continue;
		float Low = H, High = H;
		for (int32 i = 0; i < 6; ++i)
		{
			const float There = Land->Height(P + FVector2D(FMath::Cos(i * UE_PI / 3.), FMath::Sin(i * UE_PI / 3.)) * 1200.);
			Low = FMath::Min(Low, There); High = FMath::Max(High, There);
		}
		if (High - Low > 330.f) continue;
		// What lies on the bed is large. A slope is fine, but nothing of it may drown behind a fold of the blanket.
		if (Land->AllZones()[Zone].Name == "Nap")
		{
			float Fold = 0.f;
			for (int32 i = 0; i < 8; ++i)
			{
				const FVector2D Out = FVector2D(FMath::Cos(i * UE_PI / 8.), FMath::Sin(i * UE_PI / 8.)) * (i % 2 ? 1900. : 1000.);
				Fold = FMath::Max(Fold, FMath::Abs(.5f * (Land->Height(P + Out) + Land->Height(P - Out)) - H));
			}
			if (Fold > 110.f) continue;
		}
		Set = Pick; Middle = P; Yaw = Turn;
		return true;
	}
	return false;
}

bool FLandScenery::Suits(FLandModel::EWhere Where, const FVector2D& At, const FLandMix& Mix, float Height) const
{
	using EWhere = FLandModel::EWhere;
	if (Where == EWhere::Any) return true;
	const FLandZone& Z = Land->AllZones()[Mix.Main];
	if (Where == EWhere::Lane) return !Land->InField(At);
	if (Where == EWhere::Field) return Land->InField(At);
	if (Where == EWhere::Belt || Where == EWhere::Verge)
	{
		const double Strip = FEndlessLand::BeltStrip * 100., Side = FMath::Abs(At.Y - (FMath::FloorToDouble(At.Y / Strip) + .5) * Strip);
		if (Where == EWhere::Belt) return Side < FEndlessLand::BeltWide * 35.;
		return Side > FEndlessLand::BeltWide * 50. + 500. && Land->Runway(At + FVector2D(700., 0.), Mix) + Land->Runway(At - FVector2D(700., 0.), Mix) <= 0.f;
	}
	if (Where == EWhere::Road && Land->IsCity())
	{
		// Beside the street, and never on a crossing.
		const double Half = FEndlessLand::Block * .5, X = FMath::Abs(At.X / 100. - Land->Snap(At.X / 100.)), Y = FMath::Abs(At.Y / 100. - Land->Snap(At.Y / 100.));
		return FMath::Min(X, Y) < Half - 15.;
	}
	if (Where == EWhere::Road) return FMath::Abs(Land->PisteAt(At.X / 100., At.Y / 100.)) > FEndlessLand::RoadWide * .5 && (Z.Pool < -99.f || Height / 100.f - Z.Base - Z.Pool > .9f);
	if (Where == EWhere::Grass) return Z.TopFrom < -99.f || Height / 100.f - Z.Base > Z.TopFrom + .5f;
	if (Where == EWhere::Lawn) return !Land->OnPath(At.X / 100., At.Y / 100.);
	if (Where == EWhere::Plaza) { FVector2D P; return Land->Plaza(At.X / 100., At.Y / 100., P) < 18.; }
	const float Over = Height / 100.f - Z.Base - Z.Pool;
	if (Where == EWhere::Shore) return Over > .9f && Over < 3.f;
	if (Z.Pool > -99.f && Over < 1.4f) return false;
	if (Z.Pattern == ELandPattern::Planks && Land->DeckPool(At.X / 100., At.Y / 100.) > -4.) return false;
	return Land->Normal(At).Z > (Where == EWhere::Level ? .97 : .88);
}

bool FLandScenery::Sight(FIntPoint Patch, FLandThing& Out) const
{
	const TArray<int32>& Choice = Of[0][Land->ZoneOf(Patch)];
	if (Choice.IsEmpty()) return false;
	// The land says which, because the ground there belongs to it.
	const int32 Yard = Land->YardOf(Patch);
	const int32* Own = Yard == INDEX_NONE ? nullptr : Choice.FindByPredicate([&](int32 i) { return All[i].Name == Land->AllZones()[All[i].Zone].Yards[Yard].Sight; });
	// Without a list of yards: in turn, so that neighbours don't show the same one.
	const int32 Turn = Patch.X + (Choice.Num() == 2 ? Patch.Y : 2 * Patch.Y) + int32(Land->Chance(0, 0, 1) * 60.f);
	Out.Model = Own ? *Own : Choice[((Turn % Choice.Num()) + Choice.Num()) % Choice.Num()];
	const FLandModel& M = All[Out.Model];
	const FVector2D P = Land->Middle(Patch);
	// It must not float over any side of its foot.
	float Low = Land->Height(P);
	for (int32 i = 0; i < 8; ++i) Low = FMath::Min(Low, Land->Height(P + FVector2D(FMath::Cos(i * UE_PI / 4.), FMath::Sin(i * UE_PI / 4.)) * FMath::Max(M.Solid, 6.f) * 100.));
	Out.At = FVector(P.X, P.Y, Low);
	Out.Yaw = Land->YardTurn(Patch);
	Out.Scale = M.Scale;
	return true;
}

bool FLandScenery::Giant(FIntPoint Cell, FLandThing& Out) const
{
	// Of the places around the four corners in the square the one farthest from a road.
	FVector2D P(0., 0.);
	double Best = -1.;
	for (int32 i = 0; i < 20; ++i)
	{
		const int32 Step = i / 4;
		const FVector2D At((Cell.X * 2 + (i & 1) + .5) * FEndlessLand::ZoneSize + (Step == 1 ? 70. : Step == 2 ? -70. : 0.), (Cell.Y * 2 + (i >> 1 & 1) + .5) * FEndlessLand::ZoneSize + (Step == 3 ? 70. : Step == 4 ? -70. : 0.));
		const double Far = FMath::Min(FMath::Abs(Land->PisteAt(At.X, At.Y)), 85.) + Land->Chance(Cell.X * 20 + i, Cell.Y, 31) * 8.;
		if (Far > Best) { Best = Far; P = FVector2D(Land->Snap(At.X), Land->Snap(At.Y)) * 100.; }
	}
	const TArray<int32>& Choice = Of[int32(FLandModel::EKind::Giant)][Land->MixAt(P).Main];
	if (Choice.IsEmpty()) return false;
	const int32 Turn = Cell.X + Cell.Y + int32(Land->Chance(0, 0, 32) * 60.f);
	Out.Model = Choice[((Turn % Choice.Num()) + Choice.Num()) % Choice.Num()];
	const FLandModel& M = All[Out.Model];
	float Low = Land->Height(P);
	for (int32 i = 0; i < 12; ++i) Low = FMath::Min(Low, Land->Height(P + FVector2D(FMath::Cos(i * UE_PI / 6.), FMath::Sin(i * UE_PI / 6.)) * FMath::Max(M.Solid, 6.f) * 100.));
	Out.At = FVector(P.X, P.Y, Low);
	Out.Yaw = Land->Chance(Cell.X, Cell.Y, 33) * 360.f;
	Out.Scale = M.Scale;
	return true;
}

void FLandScenery::OnTile(FIntPoint K, float More, TArray<FLandThing>& Out) const
{
	const FVector2D Base(K.X * Tile, K.Y * Tile);
	// Nothing grows through a giant.
	constexpr double Wide = GiantStep * 100.;
	TArray<FVector> Huge;
	const FIntPoint First(FMath::FloorToInt32((Base.X - 8000.) / Wide), FMath::FloorToInt32((Base.Y - 8000.) / Wide)), Last(FMath::FloorToInt32((Base.X + Tile + 8000.) / Wide), FMath::FloorToInt32((Base.Y + Tile + 8000.) / Wide));
	for (int32 Y = First.Y; Y <= Last.Y; ++Y) for (int32 X = First.X; X <= Last.X; ++X)
		if (FLandThing G; Giant({ X, Y }, G)) Huge.Add(FVector(G.At.X, G.At.Y, All[G.Model].Solid * 100. + 400.));
	// A house stays off the road, whatever belongs to it. Gates on two posts are driven through.
	const auto Blocks = [&](const FVector2D& P, int32 Index) { const FLandModel& M = All[Index]; return M.Solid > 0.f && M.PostX == 0.f && M.PostY == 0.f && FMath::Abs(Land->RoadAt(P)) < M.Solid + 6.; };
	// What is wide stands on the lowest ground under it, so that no side of it hangs in the air.
	const auto Foot = [&](const FVector2D& P, int32 Index)
	{
		const float Body = All[Index].Solid; float Low = Land->Height(P);
		if (Body > 1.5f) for (int32 i = 0; i < 8; ++i) Low = FMath::Min(Low, Land->Height(P + FVector2D(FMath::Cos(i * UE_PI / 4.), FMath::Sin(i * UE_PI / 4.)) * Body * 70.));
		return Low;
	};
	const auto Under = [&](const FVector2D& P, double Clear)
	{
		for (const FVector& G : Huge) if (FVector2D::DistSquared(P, FVector2D(G.X, G.Y)) < FMath::Square(G.Z + Clear)) return true;
		return false;
	};
	const auto Try = [&](int32 Index, const FVector2D& P, float Yaw, float Size, bool bAlone)
	{
		const FLandMix Mix = Land->MixAt(P);
		const FLandModel& M = All[Index];
		if (Mix.Main != M.Zone || Under(P, bAlone ? 1500. : 0.)) return false;
		// Clear of the start, and room for laps around every sight.
		if (P.SizeSquared() < StartFree * StartFree) return false;
		if (bAlone && (P.SizeSquared() < 6500. * 6500. || Mix.ToMiddle < Land->YardWide(Mix.Patch) - 22.f || (P - Land->Middle(FIntPoint(0, 0))).Size() < 5500.)) return false;
		if (Mix.ToMiddle < 37.f || (P - Land->Middle(FIntPoint(0, 0))).Size() < 2600.) return false;
		const float H = Land->Height(P);
		if (!Suits(M.Where, P, Mix, H)) return false;
		// The roads stay free. Flowers may grow at their edge.
		if (M.Where != FLandModel::EWhere::Road && Mix.Main == M.Zone && FEndlessLand::HasRoad(Land->AllZones()[Mix.Main]) && FMath::Abs(Land->RoadLine(Mix, P.X / 100., P.Y / 100.)) - (FEndlessLand::Kerb(Land->AllZones()[Mix.Main]) > 10. ? 2.2 : 0.) < (M.Kind == FLandModel::EKind::Big ? 16. : M.Kind == FLandModel::EKind::Tuft || M.Kind == FLandModel::EKind::Bed ? 7. : 9.)) return false;
		FLandThing& T = Out.AddDefaulted_GetRef();
		T.Model = Index; T.At = FVector(P.X, P.Y, Foot(P, Index)); T.Yaw = Yaw; T.Scale = M.Scale * Size;
		return true;
	};
	// Which zones reach into this tile. A tile on a border holds things of both, each on its own side.
	TArray<int32> Here;
	for (int32 i = 0; i < 9; ++i) Here.AddUnique(Land->MixAt(Base + FVector2D((i % 3) * Tile * .5, (i / 3) * Tile * .5)).Main);
	Here.Sort();

	// What belongs to the sights around.
	const auto PatchAt = [](double At) { return FMath::FloorToInt32(At / (FEndlessLand::ZoneSize * 100.) + .5); };
	for (int32 Y = PatchAt(Base.Y) - 1; Y <= PatchAt(Base.Y + Tile) + 1; ++Y) for (int32 X = PatchAt(Base.X) - 1; X <= PatchAt(Base.X + Tile) + 1; ++X)
	{
		const FLandPlace* Set = Around({ X, Y });
		if (!Set) continue;
		const FVector2D Mid = Land->Middle({ X, Y });
		if (Mid.X < Base.X - 16000. || Mid.Y < Base.Y - 16000. || Mid.X > Base.X + Tile + 16000. || Mid.Y > Base.Y + Tile + 16000.) continue;
		const float Turn = Land->YardTurn({ X, Y });
		for (const FLandPlace::FPart& One : Set->Parts)
		{
			const FVector2D P = Mid + One.At.GetRotated(Turn) * 100.;
			if (P.X < Base.X || P.Y < Base.Y || P.X >= Base.X + Tile || P.Y >= Base.Y + Tile || Under(P, 300.)) continue;
			const FLandMix Mix = Land->MixAt(P);
			if (Mix.Patch != FIntPoint(X, Y) || Mix.ToEdge < 16.f || Blocks(P, One.Model)) continue;
			FLandThing& T = Out.AddDefaulted_GetRef();
			T.Model = One.Model; T.At = FVector(P.X, P.Y, Foot(P, One.Model)); T.Yaw = Turn + One.Yaw; T.Scale = All[One.Model].Scale;
		}
	}

	TArray<FVector2D> Taken;
	int32 Set = 0;
	FVector2D Middle(0., 0.);
	float Turned = 0.f;
	const bool bPlace = PickPlace(K, More, Set, Middle, Turned) && !Under(Middle, 2200.);
	if (bPlace) for (const FLandPlace::FPart& Part : Sets[Set].Parts)
	{
		const FVector2D P = Middle + Part.At.GetRotated(Turned) * 100.;
		if (Blocks(P, Part.Model)) continue;
		FLandThing& T = Out.AddDefaulted_GetRef();
		T.Model = Part.Model; T.At = FVector(P.X, P.Y, Foot(P, Part.Model)); T.Yaw = Turned + Part.Yaw; T.Scale = All[Part.Model].Scale;
	}
	const int32 Side = int32(Tile / BigSquare);
	for (int32 J = 0; J < Side; ++J) for (int32 I = 0; I < Side; ++I)
	{
		const int32 X = K.X * Side + I, Y = K.Y * Side + J;
		const FVector2D P = Base + FVector2D((I + .28 + .44 * Land->Chance(X, Y, 11)) * BigSquare, (J + .28 + .44 * Land->Chance(X, Y, 12)) * BigSquare);
		float Roll = Land->Chance(X, Y, 13);
		for (const int32 Zone : Here) if (Land->MixAt(P).Main == Zone) for (const int32 Index : Of[1][Zone])
		{
			const float Share = FMath::Min(All[Index].PerTile * More, 3.f) / float(Side * Side);
			if (Roll < Share) { if ((!bPlace || (P - Middle).SizeSquared() > 3000. * 3000.) && Try(Index, P, Land->Chance(X, Y, 14) * 360.f, 1.f, true)) Taken.Add(P); break; }
			Roll -= Share;
		}
	}
	const auto Free = [&](const FVector2D& P) { if (bPlace && (P - Middle).SizeSquared() < 1700. * 1700.) return false; for (const FVector2D& T : Taken) if ((P - T).SizeSquared() < 1300. * 1300.) return false; return true; };
	for (const int32 Zone : Here)
	{
		for (const int32 Index : Of[2][Zone])
		{
			const uint32 Own = 1000u + uint32(Index) * 128u;
			const float Wanted = All[Index].PerTile * More;
			const int32 Count = FMath::Min(int32(Wanted) + (Land->Chance(K.X, K.Y, Own) < Wanted - int32(Wanted) ? 1 : 0), 30);
			for (int32 i = 0; i < Count; ++i)
			{
				// What needs a special place looks for one a few times.
				for (int32 Again = 0; Again < (All[Index].Where == FLandModel::EWhere::Any ? 1 : 5); ++Again)
				{
					const uint32 Salt = Own + 1u + uint32(i) * 4u;
					const int32 A = K.X * 7 + Again;
					FVector2D P = Base + FVector2D(Land->Chance(A, K.Y, Salt), Land->Chance(A, K.Y, Salt + 1)) * Tile;
					float Yaw = Land->Chance(A, K.Y, Salt + 2) * 360.f;
					if (All[Index].Where == FLandModel::EWhere::Road)
					{
						const double Edge = FEndlessLand::Kerb(Land->AllZones()[Zone]);
						const bool bBack = Yaw < 180.f && Land->IsCity();
						if (!Land->ToRoad(P, Yaw < 180.f ? -Edge : Edge, Yaw)) continue;
						if (bBack) Yaw += 180.f; // everything on a pavement looks at the street
						const FVector2D In = (P - Base) / Tile;
						if (In.X < .01 || In.X > .99 || In.Y < .01 || In.Y > .99) continue;
					}
					if (Free(P) && Try(Index, P, Yaw, .8f + .4f * Land->Chance(A, K.Y, Salt + 3), false)) break;
				}
			}
		}
		for (const int32 Index : Of[4][Zone])
		{
			const uint32 Own = 500000u + uint32(Index) * 512u;
			const int32 Count = FMath::Min(FMath::RoundToInt32(All[Index].PerTile * More), 40);
			for (int32 i = 0; i < Count; ++i)
			{
				const uint32 Salt = Own + uint32(i) * 12u;
				const FVector2D Clump = Base + FVector2D(Land->Chance(K.X, K.Y, Salt), Land->Chance(K.X, K.Y, Salt + 1)) * Tile;
				if (!Free(Clump)) continue;
				const int32 Group = 2 + int32(Land->Chance(K.X, K.Y, Salt + 2) * 4.f);
				for (int32 n = 0; n < Group; ++n)
				{
					const double Turn = n * 2.4 + Land->Chance(K.X, K.Y, Salt + 3) * 6.28, Far = 110. * FMath::Sqrt(double(n)) * (.8 + .5 * Land->Chance(K.X, K.Y, Salt + 4 + n));
					Try(Index, Clump + FVector2D(FMath::Cos(Turn), FMath::Sin(Turn)) * Far, Land->Chance(K.X, K.Y, Salt + 5 + n) * 360.f, .75f + .5f * Land->Chance(K.X, K.Y, Salt + 6 + n), false);
				}
			}
		}
		// A row follows its road, always on one side of it.
		for (const int32 Index : RowsOf[Zone])
		{
			const FLandModel& M = All[Index];
			const uint32 RowSalt = 900000u + uint32(Index) * 16u;
			if (Land->Chance(K.X, K.Y, RowSalt) >= M.PerTile * More) continue;
			FVector2D P = Base + FVector2D(.1 + .8 * Land->Chance(K.X, K.Y, RowSalt + 1), .1 + .8 * Land->Chance(K.X, K.Y, RowSalt + 2)) * Tile;
			const double Beside = Land->Chance(K.X, K.Y, RowSalt + 3) < .5f ? -10.2 : 10.2;
			const int32 Posts = FMath::Max(3, int32((24. + 30. * Land->Chance(K.X, K.Y, RowSalt + 4)) / M.RowStep));
			float Way = 0.f;
			for (int32 n = 0; n < Posts; ++n)
			{
				if (!Land->ToRoad(P, Beside, Way)) break;
				if (P.X < Base.X || P.Y < Base.Y || P.X >= Base.X + Tile || P.Y >= Base.Y + Tile) break;
				if (Free(P)) Try(Index, P, Way + M.RowTurn, 1.f, false);
				P += FVector2D(M.RowStep * 100., 0.).GetRotated(Way);
			}
		}
		if (const TArray<int32>& Kinds = Of[int32(FLandModel::EKind::Bed)][Zone]; !Kinds.IsEmpty())
		{
			const float Wanted = All[Kinds[0]].PerTile * More;
			for (int32 i = 0; i < 6; ++i)
			{
				const uint32 Salt = 700000u + uint32(i) * 400u;
				if (Land->Chance(K.X, K.Y, Salt) >= Wanted - i) break;
				FVector2D Mid = Base + FVector2D(.12 + .76 * Land->Chance(K.X, K.Y, Salt + 1), .12 + .76 * Land->Chance(K.X, K.Y, Salt + 2)) * Tile;
				float Yaw = Land->Chance(K.X, K.Y, Salt + 3) * 360.f;
				// Along a road where there is one, close enough to brush past.
				FVector2D Edge = Mid;
				float Way = 0.f;
				if (Land->ToRoad(Edge, Yaw < 180.f ? -11.5 : 11.5, Way)) { Mid = Edge; Yaw = Way; }
				if (!Free(Mid)) continue;
				const double Long = 9. + 9. * Land->Chance(K.X, K.Y, Salt + 4), Deep = 2.6 + 1.6 * Land->Chance(K.X, K.Y, Salt + 5);
				const int32 Many = int32(Long * Deep * 1.5);
				for (int32 n = 0; n < Many; ++n)
				{
					// Spread evenly, with a round and ragged edge.
					const double R = FMath::Sqrt((n + .5) / Many), A = n * 2.39996;
					const FVector2D In(FMath::Cos(A) * R * Long + .6 * Land->Chance(K.X, K.Y, Salt + 10 + n * 3), FMath::Sin(A) * R * Deep + .6 * Land->Chance(K.X, K.Y, Salt + 11 + n * 3));
					const FVector2D P = Mid + In.GetRotated(Yaw) * 100.;
					if (P.X < Base.X || P.Y < Base.Y || P.X >= Base.X + Tile || P.Y >= Base.Y + Tile) continue;
					const float Dice = Land->Chance(K.X, K.Y, Salt + 12 + n * 3);
					// One kind after the other along the bed, and they mix where they meet.
					const int32 Kind = FMath::Clamp(int32((In.X / Long * .5 + .5 + (Dice - .5) * .5) * Kinds.Num()), 0, Kinds.Num() - 1);
					Try(Kinds[(Kind + i) % Kinds.Num()], P, Dice * 3600.f, .8f + .5f * Dice, false);
				}
			}
		}
		for (const int32 Index : Of[3][Zone])
		{
			const int32 Rows = int32(Tile / FieldStep);
			for (int32 J = 0; J < Rows; ++J) for (int32 I = 0; I < Rows; ++I)
			{
				const int32 X = K.X * Rows + I, Y = K.Y * Rows + J;
				if (More < 1.f && Land->Chance(X, Y, 21) > More) continue;
				const FVector2D P = Base + FVector2D(I + .5 + .3 * (Land->Chance(X, Y, 22) - .5), J + .5 + .3 * (Land->Chance(X, Y, 23) - .5)) * FieldStep;
				if (Free(P)) Try(Index, P, Land->Chance(X, Y, 24) * 360.f, .85f + .3f * Land->Chance(X, Y, 25), false);
			}
		}
	}
}
