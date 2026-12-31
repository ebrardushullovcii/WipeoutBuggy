#include "MapKeep.h"

namespace
{
	/** Whatever a save says, a number stays a number. */
	double Sane(double V, double Least, double Most) { return FMath::IsFinite(V) ? FMath::Clamp(V, Least, Most) : FMath::Clamp(0.0, Least, Most); }
	constexpr double Far = 1e7;
}

void FMapKeep::Row(const TCHAR* Name, TArray<double>& Numbers, int32 Most)
{
	if (bReads)
	{
		const TArray<TSharedPtr<FJsonValue>>* Is = nullptr;
		Numbers.Reset();
		if (!To->TryGetArrayField(Name, Is)) return;
		for (const TSharedPtr<FJsonValue>& V : *Is)
		{
			double N = 0.0;
			if (Numbers.Num() >= Most) break;
			Numbers.Add(V.IsValid() && V->TryGetNumber(N) ? Sane(N, -1e9, 1e9) : 0.0);
		}
		return;
	}
	TArray<TSharedPtr<FJsonValue>> Out;
	Out.Reserve(Numbers.Num());
	for (const double N : Numbers) Out.Add(MakeShared<FJsonValueNumber>(FMath::IsFinite(N) ? N : 0.0));
	To->SetArrayField(Name, Out);
}

void FMapKeep::operator()(const TCHAR* Name, bool& V)
{
	if (!bReads) { To->SetBoolField(Name, V); return; }
	bool Is = false;
	if (To->TryGetBoolField(Name, Is)) V = Is;
}

void FMapKeep::operator()(const TCHAR* Name, double& V, double Least, double Most)
{
	if (!bReads) { To->SetNumberField(Name, FMath::IsFinite(V) ? V : 0.0); return; }
	double Is = 0.0;
	if (To->TryGetNumberField(Name, Is)) V = Sane(Is, Least, Most);
}

void FMapKeep::operator()(const TCHAR* Name, float& V, float Least, float Most)
{
	double Is = V;
	if (bReads && !To->HasField(Name)) return;
	(*this)(Name, Is, Least, Most);
	if (bReads) V = float(Is);
}

void FMapKeep::operator()(const TCHAR* Name, int32& V, int32 Least, int32 Most)
{
	double Is = V;
	if (bReads && !To->HasField(Name)) return;
	(*this)(Name, Is, Least, Most);
	if (bReads) V = int32(FMath::RoundToInt64(Is));
}

void FMapKeep::operator()(const TCHAR* Name, FName& V)
{
	if (!bReads) { To->SetStringField(Name, V.ToString()); return; }
	FString Is;
	if (To->TryGetStringField(Name, Is) && Is.Len() <= 64) V = FName(*Is);
}

void FMapKeep::operator()(const TCHAR* Name, FVector2f& V)
{
	TArray<double> N = { V.X, V.Y };
	if (bReads && !To->HasField(Name)) return;
	Row(Name, N, 2);
	if (bReads && N.Num() == 2) V = FVector2f(float(Sane(N[0], -Far, Far)), float(Sane(N[1], -Far, Far)));
}

void FMapKeep::operator()(const TCHAR* Name, FVector& V)
{
	TArray<double> N = { V.X, V.Y, V.Z };
	if (bReads && !To->HasField(Name)) return;
	Row(Name, N, 3);
	if (bReads && N.Num() == 3) V = FVector(Sane(N[0], -Far, Far), Sane(N[1], -Far, Far), Sane(N[2], -Far, Far));
}

void FMapKeep::operator()(const TCHAR* Name, FQuat& V)
{
	TArray<double> N = { V.X, V.Y, V.Z, V.W };
	if (bReads && !To->HasField(Name)) return;
	Row(Name, N, 4);
	if (!bReads || N.Num() != 4) return;
	const FQuat Is(N[0], N[1], N[2], N[3]);
	// Normalizing a unit rotation again can change the last bit and make F1 report a changed boat.
	if (FMath::Abs(Is.SizeSquared() - 1.) < 1e-12) { V = Is; return; }
	// A turn of no length turns nothing.
	V = Is.SizeSquared() > 1e-6 && Is.SizeSquared() < 1e6 ? Is.GetNormalized() : FQuat::Identity;
}

void FMapKeep::operator()(const TCHAR* Name, TArray<int32>& V, int32 Most)
{
	TArray<double> N;
	if (bReads && !To->HasField(Name)) return;
	for (const int32 Is : V) N.Add(Is);
	Row(Name, N, Most);
	if (!bReads) return;
	V.Reset();
	for (const double Is : N) V.Add(int32(FMath::RoundToInt64(Sane(Is, MIN_int32, MAX_int32))));
}

void FMapKeep::operator()(const TCHAR* Name, TSet<int32>& V, int32 Most)
{
	TArray<int32> List = V.Array();
	if (bReads && !To->HasField(Name)) return;
	List.Sort();
	(*this)(Name, List, Most);
	if (bReads) V = TSet<int32>(List);
}

void FMapKeep::operator()(const TCHAR* Name, TArray<FVector2f>& V, int32 Most)
{
	TArray<double> N;
	if (bReads && !To->HasField(Name)) return;
	for (const FVector2f& Is : V) { N.Add(Is.X); N.Add(Is.Y); }
	Row(Name, N, Most * 2);
	if (!bReads) return;
	V.Reset();
	for (int32 i = 0; i + 1 < N.Num(); i += 2) V.Add(FVector2f(float(Sane(N[i], -Far, Far)), float(Sane(N[i + 1], -Far, Far))));
}

void FMapKeep::operator()(const TCHAR* Name, TArray<FVector>& V, int32 Most)
{
	TArray<double> N;
	if (bReads && !To->HasField(Name)) return;
	for (const FVector& Is : V) { N.Add(Is.X); N.Add(Is.Y); N.Add(Is.Z); }
	Row(Name, N, Most * 3);
	if (!bReads) return;
	V.Reset();
	for (int32 i = 0; i + 2 < N.Num(); i += 3) V.Add(FVector(Sane(N[i], -Far, Far), Sane(N[i + 1], -Far, Far), Sane(N[i + 2], -Far, Far)));
}

void FMapKeep::operator()(const TCHAR* Name, TMap<int32, FVector>& V, int32 Most)
{
	TArray<double> N;
	if (bReads && !To->HasField(Name)) return;
	// In the order of their numbers, so the same round writes the same save.
	TArray<int32> Keys;
	V.GetKeys(Keys);
	Keys.Sort();
	for (const int32 Key : Keys) { const FVector& Is = V[Key]; N.Add(Key); N.Add(Is.X); N.Add(Is.Y); N.Add(Is.Z); }
	Row(Name, N, Most * 4);
	if (!bReads) return;
	V.Reset();
	for (int32 i = 0; i + 3 < N.Num(); i += 4) V.Add(int32(FMath::RoundToInt64(Sane(N[i], MIN_int32, MAX_int32))), FVector(Sane(N[i + 1], -Far, Far), Sane(N[i + 2], -Far, Far), Sane(N[i + 3], -Far, Far)));
}

void FMapKeep::operator()(const TCHAR* Name, TMap<int32, double>& V, int32 Most)
{
	TArray<double> N;
	if (bReads && !To->HasField(Name)) return;
	TArray<int32> Keys;
	V.GetKeys(Keys);
	Keys.Sort();
	for (const int32 Key : Keys) { N.Add(Key); N.Add(V[Key]); }
	Row(Name, N, Most * 2);
	if (!bReads) return;
	V.Reset();
	for (int32 i = 0; i + 1 < N.Num(); i += 2) V.Add(int32(FMath::RoundToInt64(Sane(N[i], MIN_int32, MAX_int32))), N[i + 1]);
}

// ---- somebody in the crowd. Written as their place in the moment's list, read back as the number they have now.

void FMapKeep::Who(const TCHAR* Name, int32& Id)
{
	if (bReads && !To->HasField(Name)) return;
	int32 Is = Id;
	if (!bReads && !Other(Is)) Is = INDEX_NONE;
	(*this)(Name, Is, INDEX_NONE, MAX_int32);
	if (bReads) Id = Other(Is) ? Is : INDEX_NONE;
}

void FMapKeep::Who(const TCHAR* Name, TArray<int32>& Ids, int32 Most)
{
	if (bReads && !To->HasField(Name)) return;
	TArray<int32> List;
	if (!bReads) for (int32 Id : Ids) if (Other(Id)) List.Add(Id);
	(*this)(Name, List, Most);
	if (!bReads) return;
	Ids.Reset();
	for (int32 Id : List) if (Other(Id)) Ids.Add(Id);
}

void FMapKeep::Who(const TCHAR* Name, TSet<int32>& Ids, int32 Most)
{
	if (bReads && !To->HasField(Name)) return;
	TArray<int32> List = Ids.Array();
	Who(Name, List, Most);
	if (bReads) Ids = TSet<int32>(List);
}

void FMapKeep::Who(const TCHAR* Name, TMap<int32, FVector>& V, int32 Most)
{
	if (bReads && !To->HasField(Name)) return;
	TMap<int32, FVector> List;
	if (!bReads) for (const TPair<int32, FVector>& Is : V) if (int32 Id = Is.Key; Other(Id)) List.Add(Id, Is.Value);
	(*this)(Name, List, Most);
	if (!bReads) return;
	V.Reset();
	for (const TPair<int32, FVector>& Is : List) if (int32 Id = Is.Key; Other(Id)) V.Add(Id, Is.Value);
}

void FMapKeep::Who(const TCHAR* Name, TMap<int32, double>& V, int32 Most)
{
	if (bReads && !To->HasField(Name)) return;
	TMap<int32, double> List;
	if (!bReads) for (const TPair<int32, double>& Is : V) if (int32 Id = Is.Key; Other(Id)) List.Add(Id, Is.Value);
	(*this)(Name, List, Most);
	if (!bReads) return;
	V.Reset();
	for (const TPair<int32, double>& Is : List) if (int32 Id = Is.Key; Other(Id)) V.Add(Id, Is.Value);
}
