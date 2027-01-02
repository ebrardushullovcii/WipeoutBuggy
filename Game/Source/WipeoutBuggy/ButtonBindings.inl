// Included by GameSettings.cpp. The first sixteen IDs are also read by 13.6 and 13.7.
namespace ButtonBindings
{
	enum : uint8 { Round = 1, Race = 2, Menus = 4, Towers = 8, Chests = 16, Results = 32, Drive = Round | Race, Pages = Menus | Towers | Chests | Results };
	struct FAction
	{
		const TCHAR* Id;
		uint8 Context;
		FKey Key, Pad, Mouse;
		FAction(const TCHAR* InId, uint8 Mask, FKey K, FKey P = {}, FKey M = {}) : Id(InId), Context(Mask), Key(K), Pad(P), Mouse(M) {}
	};
	const FAction& Info(EAct A)
	{
		static const FAction All[] = {
			{ TEXT("Go"), Drive, EKeys::W, EKeys::Gamepad_RightTrigger },
			{ TEXT("Brake and reverse"), Drive, EKeys::S, EKeys::Gamepad_LeftTrigger },
			{ TEXT("Steer left"), Drive, EKeys::A, EKeys::Gamepad_LeftX },
			{ TEXT("Steer right"), Drive, EKeys::D, EKeys::Gamepad_LeftX },
			{ TEXT("Boost"), Drive, EKeys::LeftShift, EKeys::Gamepad_FaceButton_Bottom },
			{ TEXT("Drift"), Drive, EKeys::SpaceBar, EKeys::Gamepad_FaceButton_Right },
			{ TEXT("Trick"), Round, EKeys::F, EKeys::Gamepad_RightThumbstick },
			{ TEXT("Item 1"), Round, EKeys::Q, EKeys::Gamepad_LeftShoulder, EKeys::LeftMouseButton },
			{ TEXT("Item 2"), Round, EKeys::E, EKeys::Gamepad_RightShoulder, EKeys::RightMouseButton },
			{ TEXT("Build towers"), Round, EKeys::B, EKeys::Gamepad_FaceButton_Top },
			{ TEXT("Start the next wave"), Round, EKeys::Enter, EKeys::Gamepad_Special_Left },
			{ TEXT("Change the camera"), Drive, EKeys::C, EKeys::Gamepad_DPad_Down },
			{ TEXT("Watch the crowd"), Round, EKeys::V, EKeys::Gamepad_LeftThumbstick },
			{ TEXT("Look behind"), Drive, EKeys::X, EKeys::Gamepad_FaceButton_Left, EKeys::MiddleMouseButton },
			{ TEXT("Back on track"), Drive, EKeys::R, EKeys::Gamepad_DPad_Up },
			{ TEXT("Pause menu"), Drive, EKeys::Escape, EKeys::Gamepad_Special_Right },
			{ TEXT("Show every sign"), Drive, EKeys::Tab, EKeys::Gamepad_DPad_Left },
			{ TEXT("Show controls"), Round, EKeys::H },
			{ TEXT("Use race item"), Race, EKeys::E, EKeys::Gamepad_FaceButton_Top, EKeys::LeftMouseButton },
			{ TEXT("Race again"), Race, EKeys::BackSpace, EKeys::Gamepad_Special_Left },
			{ TEXT("Alternate item"), Race, {}, EKeys::Gamepad_LeftShoulder, EKeys::RightMouseButton },
			{ TEXT("Move up"), Pages, EKeys::Up, EKeys::Gamepad_DPad_Up },
			{ TEXT("Move down"), Pages, EKeys::Down, EKeys::Gamepad_DPad_Down },
			{ TEXT("Move left"), Pages, EKeys::Left, EKeys::Gamepad_DPad_Left },
			{ TEXT("Move right"), Pages, EKeys::Right, EKeys::Gamepad_DPad_Right },
			{ TEXT("Choose"), Pages, EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom },
			{ TEXT("Back"), Pages, EKeys::Escape, EKeys::Gamepad_FaceButton_Right },
			{ TEXT("Previous page"), Menus, EKeys::Q, EKeys::Gamepad_LeftShoulder },
			{ TEXT("Next page"), Menus, EKeys::E, EKeys::Gamepad_RightShoulder },
			{ TEXT("Reset settings"), Menus, EKeys::R, EKeys::Gamepad_FaceButton_Left },
			{ TEXT("Honk"), Menus, EKeys::H, EKeys::Gamepad_FaceButton_Top },
			{ TEXT("First upgrade"), Towers, EKeys::Q, EKeys::Gamepad_LeftShoulder },
			{ TEXT("Second upgrade"), Towers, EKeys::E, EKeys::Gamepad_RightShoulder },
			{ TEXT("Set goal or repeat"), Towers, EKeys::G, EKeys::Gamepad_FaceButton_Left },
			{ TEXT("Goal spending"), Towers, EKeys::P, EKeys::Gamepad_LeftThumbstick },
			{ TEXT("Sell tower"), Towers, EKeys::Delete, EKeys::Gamepad_RightThumbstick },
			{ TEXT("Select together"), Towers, EKeys::LeftShift, EKeys::Gamepad_Special_Left },
			{ TEXT("Undo placement"), Towers, EKeys::Z },
			{ TEXT("Next alert"), Towers, EKeys::Tab },
			{ TEXT("Find merge"), Towers, EKeys::M },
			{ TEXT("Tower 1"), Towers, EKeys::One }, { TEXT("Tower 2"), Towers, EKeys::Two },
			{ TEXT("Tower 3"), Towers, EKeys::Three }, { TEXT("Tower 4"), Towers, EKeys::Four },
			{ TEXT("Tower 5"), Towers, EKeys::Five }, { TEXT("Tower 6"), Towers, EKeys::Six },
			{ TEXT("Tower 7"), Towers, EKeys::Seven }, { TEXT("Tower 8"), Towers, EKeys::Eight },
			{ TEXT("Tower 9"), Towers, EKeys::Nine }, { TEXT("Tower 10"), Towers, EKeys::Zero },
			{ TEXT("Roll again"), Chests, EKeys::R, EKeys::Gamepad_FaceButton_Left },
			{ TEXT("Throw out"), Chests, EKeys::X, EKeys::Gamepad_FaceButton_Top },
			{ TEXT("Card 1"), Chests, EKeys::One }, { TEXT("Card 2"), Chests, EKeys::Two },
			{ TEXT("Card 3"), Chests, EKeys::Three }, { TEXT("Card 4"), Chests, EKeys::Four },
			{ TEXT("Race at gate"), Round, {} }, { TEXT("Endless swap"), Round, {} },
			{ TEXT("Show all tiers"), Towers, EKeys::I },
			{ TEXT("Horn"), Drive, EKeys::T, EKeys::Gamepad_DPad_Right },
			{ TEXT("First result action"), Results, EKeys::One },
			{ TEXT("Second result action"), Results, EKeys::Two, EKeys::Gamepad_FaceButton_Left },
			{ TEXT("Third result action"), Results, EKeys::Three, EKeys::Gamepad_FaceButton_Top }
		};
		static_assert(sizeof(All)/sizeof(All[0]) == (int32)EAct::Count);
		return All[(int32)A];
	}
	bool Steer(EAct A) { return A == EAct::Left || A == EAct::Right; }
	bool StickAxis(const FKey& K) { return K == EKeys::Gamepad_LeftX || K == EKeys::Gamepad_RightX; }
	bool Accepts(EAct A, int32 Device, const FKey& K)
	{
		if (!K.IsValid() || FGameSettings::DeviceOf(K) != Device || FGameSettings::Reserved(K) || K == EKeys::AnyKey || FGameSettings::IsStick(K)) return false;
		if (StickAxis(K)) return Steer(A);
		if (K.IsAxis1D() || K.IsAxis2D()) return false;
		if (A == EAct::SwapKit && (K == EKeys::LeftControl || K == EKeys::RightControl || K == EKeys::LeftAlt || K == EKeys::RightAlt)) return false;
		if (Info(A).Context & Pages)
		{
			// Keep pointer gestures, pan, zoom and a keyboard recovery route.
			if (K == EKeys::LeftMouseButton || K == EKeys::MiddleMouseButton || K == EKeys::RightMouseButton ||
				K == EKeys::SpaceBar || K == EKeys::W || K == EKeys::A || K == EKeys::S || K == EKeys::D) return false;
			if ((Info(A).Context & Towers) && (K == EKeys::Gamepad_RightTrigger || K == EKeys::Gamepad_LeftTrigger || K == EKeys::RightShift)) return false;
		}
		return true;
	}
}

const TCHAR* FGameSettings::IdOf(EAct A) { return A < EAct::Count ? ButtonBindings::Info(A).Id : TEXT(""); }
const TCHAR* FGameSettings::NameOf(EAct A)
{
	switch (A)
	{
	case EAct::Drift: return TEXT("Brake and drift");
	case EAct::Item1: return TEXT("Throw item 1");
	case EAct::Item2: return TEXT("Throw item 2");
	case EAct::Watch: return TEXT("Watch the surfers");
	case EAct::Horn: return TEXT("Honk while driving");
	default: return IdOf(A);
	}
}
bool FGameSettings::InRace(EAct A) { return A < EAct::Count && (ButtonBindings::Info(A).Context & ButtonBindings::Race); }
EButtonGroup FGameSettings::GroupOf(EAct A)
{
	if (A >= EAct::Result1) return EButtonGroup::Results;
	if (A == EAct::Gate || A == EAct::SwapKit) return EButtonGroup::Round;
	if (A == EAct::Details) return EButtonGroup::Towers;
	if (A == EAct::Horn) return EButtonGroup::Drive;
	if (A >= EAct::Reroll) return EButtonGroup::Chests;
	if (A >= EAct::Slot1) return EButtonGroup::Tray;
	if (A >= EAct::Path1) return EButtonGroup::Towers;
	if (A >= EAct::NavUp) return EButtonGroup::Menus;
	if (A >= EAct::RaceItem) return EButtonGroup::Race;
	return InRace(A) ? EButtonGroup::Drive : EButtonGroup::Round;
}

FKey FGameSettings::Standard(EAct A, int32 Device)
{
	const auto& Row = ButtonBindings::Info(A);
	return Device == Mouse ? Row.Mouse : Device == Pad ? Row.Pad : Row.Key;
}

bool FGameSettings::IsFixed(EAct A, int32 Device)
{
	return A >= EAct::Count || A == EAct::Menu || (A == EAct::Back && Device == Keyboard);
}

void FGameSettings::DefaultKeys()
{
	for (int32 I = 0; I < (int32)EAct::Count; ++I)
		for (int32 P = 0; P < Devices; ++P) Keys[I][P] = Standard((EAct)I, P);
}

EAct FGameSettings::Holder(const FKey& K, bool bPad, bool bRace) const
{
	if (!K.IsValid()) return EAct::Count;
	const int32 P = bPad ? Pad : DeviceOf(K);
	for (int32 I = 0; I < (int32)EAct::Count; ++I)
		// The gamepad has no button left. The gate's race and the endless swap may take the horn's for the moment they are there.
		if (Keys[I][P] == K && !(P == Pad && (EAct)I == EAct::Horn) && (ButtonBindings::Info((EAct)I).Context & (bRace ? ButtonBindings::Race : ButtonBindings::Round))) return (EAct)I;
	return EAct::Count;
}

bool FGameSettings::CanBind(EAct A, int32 Device, const FKey& K, EAct& Had, FString& Why) const
{
	using namespace ButtonBindings;
	Had = EAct::Count;
	if (Device < 0 || Device >= Devices || A >= EAct::Count) return false;
	if (Optional(A,Device) && !K.IsValid() && !IsFixed(A, Device)) return true;
	if (IsFixed(A, Device) || !Accepts(A, Device, K))
	{
		Why = TEXT("That control is reserved. Try another one.");
		return false;
	}
	const FKey Old = KeyOf(A, Device);
	if (Old == K || StickAxis(K)) return true;
	for (int32 I = 0; I < (int32)EAct::Count; ++I)
	{
		const EAct Other = (EAct)I;
		if (Other == A || Keys[I][Device] != K || !(Info(Other).Context & Info(A).Context)) continue;
		if (Had != EAct::Count)
		{
			Why = FString::Printf(TEXT("Used by %s and %s. Move one first."), NameOf(Had), NameOf(Other));
			return false;
		}
		Had = Other;
	}
	if (Had == EAct::Count) return true;
	if (IsFixed(Had, Device) || (Old.IsValid() && !Accepts(Had, Device, Old)) ||
		(!Old.IsValid() && Device != Mouse && Standard(Had, Device).IsValid()))
	{
		Why = FString::Printf(TEXT("Move %s to a free button first."), NameOf(Had));
		return false;
	}
	if (Old.IsValid()) for (int32 I = 0; I < (int32)EAct::Count; ++I)
	{
		const EAct Other = (EAct)I;
		if (Other != A && Other != Had && Keys[I][Device] == Old && (Info(Other).Context & Info(Had).Context) && !StickAxis(Old))
		{
			Why = FString::Printf(TEXT("%s already uses the other button. Move it first."), NameOf(Other));
			return false;
		}
	}
	return true;
}

void FGameSettings::Bind(EAct A, int32 Device, const FKey& K)
{
	EAct Had;
	FString Why;
	if (!CanBind(A, Device, K, Had, Why)) return;
	if (Had != EAct::Count) Keys[(int32)Had][Device] = KeyOf(A, Device);
	if (ButtonBindings::StickAxis(K))
	{
		Keys[(int32)EAct::Left][Pad] = K;
		Keys[(int32)EAct::Right][Pad] = K;
	}
	Keys[(int32)A][Device] = K;
	Labels();
	++KeyChanges;
	Save();
}

FKey FGameSettings::PageKey(const FKey& K, EButtonGroup Context) const
{
	using namespace ButtonBindings;
	const int32 Mask = Context == EButtonGroup::Towers ? Towers : Context == EButtonGroup::Chests ? Chests : Context == EButtonGroup::Results ? Results : Menus;
	const int32 P = DeviceOf(K);
	bool bOld = false;
	for (int32 I = (int32)EAct::NavUp; I < (int32)EAct::Count; ++I)
	{
		const EAct A = (EAct)I;
		if (!(Info(A).Context & Mask)) continue;
		const FKey Usual = Standard(A, P);
		if (K.IsValid() && Keys[I][P] == K) return P == Mouse || !Usual.IsValid() ? Standard(A, Keyboard) : Usual;
		bOld |= Usual == K;
	}
	return bOld ? FKey() : K;
}

// Explicit saved choices win over defaults added later. Keep disjoint race and round assignments.
void FGameSettings::LoadButtons()
{
	using namespace ButtonBindings;
	const TSharedPtr<FJsonObject>* Saved = nullptr;
	if (!Raw->TryGetObjectField(TEXT("buttons"), Saved)) return;
	const TSharedPtr<FJsonObject>* Extra = nullptr;
	Raw->TryGetObjectField(TEXT("shortcuts"), Extra);
	const FKey Spares[] = { EKeys::F, EKeys::G, EKeys::T, EKeys::V, EKeys::C, EKeys::X, EKeys::Z, EKeys::LeftShift, EKeys::SpaceBar, EKeys::J, EKeys::K, EKeys::L,
		EKeys::U, EKeys::Y, EKeys::I, EKeys::O, EKeys::P, EKeys::H, EKeys::N, EKeys::M, EKeys::Q, EKeys::E, EKeys::R, EKeys::B,
		EKeys::Enter, EKeys::BackSpace, EKeys::Tab, EKeys::Delete, EKeys::Home, EKeys::End, EKeys::PageUp, EKeys::PageDown,
		EKeys::Gamepad_LeftThumbstick, EKeys::Gamepad_RightThumbstick, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_DPad_Right, EKeys::Gamepad_DPad_Left,
		EKeys::Gamepad_DPad_Up, EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_RightShoulder, EKeys::Gamepad_FaceButton_Top, EKeys::Gamepad_FaceButton_Right, EKeys::Gamepad_FaceButton_Bottom,
		EKeys::Gamepad_LeftTrigger, EKeys::Gamepad_RightTrigger, EKeys::Gamepad_Special_Left };
	for (int32 P = 0; P < Devices; ++P)
	{
		TArray<int32> Missing;
		const auto Free = [this,P](EAct Act, const FKey& K)
		{
			for (int32 I = 0; I < (int32)EAct::Count; ++I)
				if (Keys[I][P] == K && (Info((EAct)I).Context & Info(Act).Context) && !StickAxis(K)) return false;
			return true;
		};
		for (int32 I = 0; I < (int32)EAct::Count; ++I) if (!IsFixed((EAct)I,P)) Keys[I][P] = FKey();
		for (int32 I = 0; I < (int32)EAct::Count; ++I)
		{
			const EAct A = (EAct)I;
			if (IsFixed(A,P)) continue;
			FString S;
			const FString Field = FString::Printf(TEXT("%s, %s"), IdOf(A), P == Mouse ? TEXT("mouse") : P == Pad ? TEXT("gamepad") : TEXT("keyboard"));
			if (((Extra && (*Extra)->TryGetStringField(Field, S)) || (*Saved)->TryGetStringField(Field, S)) && S.Len() < NAME_SIZE)
			{
				if (S.IsEmpty() && Optional(A,P)) continue;
				const FKey K{ FName(*S) };
				if (Accepts(A,P,K) && Free(A,K)) { Keys[I][P] = K; continue; }
			}
			Missing.Add(I);
		}
		// Give Accept and Back first pick of spares so a hand-edited save can never lock out menus.
		Missing.StableSort([](int32 A, int32 B)
		{
			const auto Rank = [](int32 X) { return X == (int32)EAct::Accept || X == (int32)EAct::Back ? 0 : 1; };
			return Rank(A) < Rank(B);
		});
		for (int32 I : Missing)
		{
			const EAct A = (EAct)I;
			const FKey K = Standard(A,P);
			if (!K.IsValid() || Free(A,K)) Keys[I][P] = K;
			else for (const FKey& Spare : Spares)
				if (Accepts(A,P,Spare) && Free(A,Spare)) { Keys[I][P] = Spare; break; }
		}
	}
}

EPadStyle FGameSettings::Style() { return PadChoice == EPadStyle::Auto ? ActiveStyle : PadChoice; }
FString FGameSettings::PadLabel(const FString& Name)
{
	static const TCHAR* const Names[][3] = {
		{ TEXT("A"), TEXT("Cross"), TEXT("B") }, { TEXT("B"), TEXT("Circle"), TEXT("A") },
		{ TEXT("X"), TEXT("Square"), TEXT("Y") }, { TEXT("Y"), TEXT("Triangle"), TEXT("X") },
		{ TEXT("LB"), TEXT("L1"), TEXT("L") }, { TEXT("RB"), TEXT("R1"), TEXT("R") },
		{ TEXT("LT"), TEXT("L2"), TEXT("ZL") }, { TEXT("RT"), TEXT("R2"), TEXT("ZR") },
		{ TEXT("View"), TEXT("Share"), TEXT("-") }, { TEXT("Menu"), TEXT("Options"), TEXT("+") }
	};
	const EPadStyle Mode = Style();
	if (Mode == EPadStyle::PlayStation || Mode == EPadStyle::Switch)
		for (const auto& Row : Names) if (Name == Row[0]) return Row[Mode == EPadStyle::PlayStation ? 1 : 2];
	return Name;
}

FString FGameSettings::Shortcut(EAct A, bool bPad) const
{
	if (!bPad || KeyOf(A,Pad).IsValid()) return Caption(A,bPad);
	return Caption(EAct::Group,true) + TEXT(" + ") + (A == EAct::Undo ? Caption(EAct::Goal,true) :
		A == EAct::Merge ? Caption(EAct::Path2,true) : PadLabel(TEXT("Y")));
}

Sign::FKeyName FGameSettings::PickHint(int32 Index) const
{
	return { Hint((EAct)((int32)EAct::Pick1 + FMath::Clamp(Index,0,3))).Key, Hint(EAct::Accept).Pad };
}
