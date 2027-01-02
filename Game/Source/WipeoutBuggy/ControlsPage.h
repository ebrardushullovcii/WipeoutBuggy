#pragma once

#include "GameSettings.h"

// Both ways into Settings use exactly the same cells, validation and capture rules.
namespace ControlsPage
{
	using namespace Sign;
	inline FString Name(FKey K)
	{
		return K.IsGamepadKey() ? FGameSettings::PadLabel(FGameSettings::Label(K)) : FGameSettings::Label(K);
	}

	inline void PreviewSelection(const FString& Id, EButtonGroup Group, bool bPad, int32& Act, int32& Device)
	{
		Device = bPad ? 1 : 0;
		if (Id.StartsWith(TEXT("Key_")))
		{
			Act = FMath::Clamp(FCString::Atoi(*Id.Mid(4)), 0, (int32)EAct::Count - 1);
			Device = Id.EndsWith(TEXT("_2")) ? 2 : Id.EndsWith(TEXT("_1")) ? 1 : 0;
		}
		else
		{
			for (int32 I = 0; I < (int32)EAct::Count; ++I)
				if (FGameSettings::GroupOf((EAct)I) == Group) { Act = I; break; }
		}
	}

	inline FName FirstKey(EButtonGroup Group, bool bRace)
	{
		const int32 Columns[] = { FGameSettings::Keyboard, FGameSettings::Mouse, FGameSettings::Pad };
		for (int32 I = 0; I < (int32)EAct::Count; ++I)
		{
			const EAct A = (EAct)I;
			if (FGameSettings::GroupOf(A) != Group || (bRace && A == EAct::Honk)) continue;
			for (const int32 D : Columns)
				if (!FGameSettings::IsFixed(A, D)) return FName(*FString::Printf(TEXT("Key_%d_%d"), I, D));
		}
		return NAME_None;
	}

	inline FString Shared(EAct A, int32 Device)
	{
		const FGameSettings& S = FGameSettings::Get();
		const FKey K = S.KeyOf(A, Device);
		if (!K.IsValid()) return FString();
		TArray<FString> Others;
		for (int32 I = 0; I < (int32)EAct::Count; ++I)
		{
			const EAct Other = (EAct)I;
			if (Other == A || S.KeyOf(Other, Device) != K) continue;
			if ((A == EAct::Left && Other == EAct::Right) || (A == EAct::Right && Other == EAct::Left)) continue;
			Others.Add(FGameSettings::NameOf(Other));
		}
		if (Others.IsEmpty()) return FString();
		return FString::Printf(TEXT("Also on %s: %s."), *Name(K), *FString::Join(Others, TEXT(", ")));
	}

	inline FString Note(EAct A, int32 Device)
	{
		const FString Also = Shared(A, Device);
		if (!Also.IsEmpty())
		{
			if (Device == FGameSettings::Mouse) return Also + TEXT(" Delete clears a mouse shortcut.");
			return Also;
		}
		if ((A == EAct::Gate || A == EAct::SwapKit) && Device != FGameSettings::Mouse) return Device == FGameSettings::Pad ? TEXT("Auto picks a shortcut for you. Press the same button again while assigning to return to Auto.") : TEXT("Auto picks a shortcut for you. Press Delete while assigning to return to Auto.");
		if (Device == FGameSettings::Mouse) return TEXT("Delete clears a mouse shortcut. Clicking and dragging still work in menus.");
		if (A == EAct::Left || A == EAct::Right) return TEXT("Move a stick sideways to steer with it. The other stick turns the view.");
		if (A == EAct::Undo || A == EAct::Merge || A == EAct::Attention)
			return TEXT("Gamepad shortcut   ") + FGameSettings::Get().Shortcut(A,true);
		return TEXT("Esc and the menu button always work. Changes apply straight away.");
	}

	template<class Register>
	void StyleButton(FPainter& P, const FSpots& Spots, float Width, Register Add, TFunction<void()> Change)
	{
		FGameSettings& S = FGameSettings::Get();
		const FVector2f A(Width - 774, 907), Size(744, 96);
		if (Spots.Is("PadStyle")) P.FocusRing(A, Size);
		P.Plate(EPlate::Teal, A, Size);
		P.Text(TEXT("Gamepad symbols"), A + FVector2f(34, 26), EFont::Black, 30);
		const auto* Row = S.Row("sym");
		P.Text(Row->Options[FMath::Clamp(S.Num("sym"),0,Row->Options.Num()-1)].Value, A + FVector2f(336, 27), EFont::ExtraBold, 29, Cream);
		FPainter Q = P; Q.bPad = true;
		int32 I = 0;
		for (const TCHAR* Label : { TEXT("A"), TEXT("B"), TEXT("X"), TEXT("Y") })
			Q.Key({ Label, Label }, A + FVector2f(508 + (I++) * 52, 27), .96f);
		P.Layer = Q.Layer;
		Add("PadStyle", A, Size, MoveTemp(Change));
	}

	inline FString Prompt(EAct A, int32 Device)
	{
		if (Device == FGameSettings::Mouse) return TEXT("Press a mouse button. Delete clears it.");
		if (FGameSettings::Optional(A,Device) && Device == FGameSettings::Pad) return TEXT("Press a new button. The same one again clears it.");
		if (FGameSettings::Optional(A,Device)) return TEXT("Press a new button. Delete clears the shortcut.");
		if (Device == FGameSettings::Keyboard) return TEXT("Press a key.");
		if (A == EAct::Left || A == EAct::Right) return TEXT("Move a stick sideways for both directions, or press a button.");
		return TEXT("Press a button on your gamepad.");
	}

	inline FKey Capture(EAct A, FKey K)
	{
		if (A == EAct::Left || A == EAct::Right)
		{
			if (K == EKeys::Gamepad_LeftStick_Left || K == EKeys::Gamepad_LeftStick_Right) return EKeys::Gamepad_LeftX;
			if (K == EKeys::Gamepad_RightStick_Left || K == EKeys::Gamepad_RightStick_Right) return EKeys::Gamepad_RightX;
		}
		return K;
	}

	inline FString Swap(EAct A, int32 Device, EAct Other)
	{
		const FKey Old = FGameSettings::Get().KeyOf(A, Device);
		if (!Old.IsValid()) return FString::Printf(TEXT("Move this shortcut from %s to %s?"), FGameSettings::NameOf(Other), FGameSettings::NameOf(A));
		return FString::Printf(TEXT("Swap with %s? It will use %s instead."), FGameSettings::NameOf(Other), *Name(Old));
	}

	inline void MousePicture(const FPainter& P, FVector2f Centre, FKey Key)
	{
		const FVector2f A = Centre - FVector2f(91, 132);
		P.Outlined(A, { 182, 264 }, Navy, 78, 6);
		const auto Cap = [&](FKey K, FVector2f At, FVector2f Size)
		{
			P.Outlined(A + At, Size, K == Key ? Mustard : NavyLight, 24);
		};
		Cap(EKeys::LeftMouseButton, { 10, 12 }, { 78, 112 });
		Cap(EKeys::RightMouseButton, { 94, 12 }, { 78, 112 });
		Cap(EKeys::MiddleMouseButton, { 76, 36 }, { 30, 64 });
		Cap(EKeys::ThumbMouseButton, { -8, 108 }, { 20, 48 });
		Cap(FKey(FName("ThumbMouseButton2")), { -8, 158 }, { 20, 48 });
	}

	template<class Register>
	void Draw(FPainter& P, FSpots& Spots, EButtonGroup& Selected, bool bRace, Register Add, TFunction<void(EAct,int32)> Listen)
	{
		const FGameSettings& S = FGameSettings::Get();
		const TCHAR* Titles[] = { TEXT("Drive"), TEXT("Round"), TEXT("Race"), TEXT("Menus"), TEXT("Towers"), TEXT("Tray"), TEXT("Chests"), TEXT("Results") };
		const float Span = 966.f / (bRace ? 3 : (int32)EButtonGroup::Count);
		int32 Tab = 0;
		for (int32 I = 0; I < (int32)EButtonGroup::Count; ++I)
		{
			const EButtonGroup G = (EButtonGroup)I;
			if (bRace && G != EButtonGroup::Drive && G != EButtonGroup::Race && G != EButtonGroup::Menus) continue;
			const FName Id(*FString::Printf(TEXT("Controls_%d"), I));
			const FVector2f At(124 + Span * Tab++, 157), Size(Span - 8, 54);
			if (Spots.Is(Id)) P.FocusRing(At, Size, 12);
			P.Outlined(At, Size, Selected == G ? Mustard : NavyLight, 12);
			P.Text(Titles[I], At + FVector2f(Size.X * .5f, 10), EFont::Black, 23, Selected == G ? Ink : Cream, EAlign::Center);
			Add(Id, At, Size, [&Selected,G,&Spots] { Selected = G; Spots.ForgetButtons(); });
		}

		const auto Visible = [&](EAct A) { return FGameSettings::GroupOf(A) == Selected && (!bRace || A != EAct::Honk); };
		const int32 Columns[] = { FGameSettings::Keyboard, FGameSettings::Mouse, FGameSettings::Pad };
		const TCHAR* Labels[] = { TEXT("KEYBOARD"), TEXT("MOUSE"), TEXT("GAMEPAD") };
		for (int32 I = 0; I < 3; ++I) P.Text(Labels[I], { 615.f + I * 188.f, 227 }, EFont::ExtraBold, 24, Cream, EAlign::Center);
		int32 Count = 0, Line = 0;
		for (int32 I = 0; I < (int32)EAct::Count; ++I) if (Visible((EAct)I)) ++Count;
		const float Step = FMath::Min(77.f, 665.f / FMath::Max(Count, 1));
		for (int32 I = 0; I < (int32)EAct::Count; ++I)
		{
			const EAct A = (EAct)I;
			if (!Visible(A)) continue;
			const FVector2f At(124, 268 + Line * Step);
			if (Line++ % 2 == 0) P.Fill(At, { 964, Step }, Hex(0x0E1B28, .34f), 12);
			P.Text(FGameSettings::NameOf(A), At + FVector2f(16, Step * .5f - 19), EFont::Bold, 29);
			for (int32 C = 0; C < 3; ++C)
			{
				const int32 D = Columns[C];
				const FVector2f Box = At + FVector2f(406 + 188*C, 6), Size(170, Step - 12);
				const FName Id(*FString::Printf(TEXT("Key_%d_%d"), I, D));
				const bool bFixed = FGameSettings::IsFixed(A,D);
				const bool bOn = Spots.Is(Id);
				if (!bFixed)
				{
					if (bOn) P.FocusRing(Box, Size, 12);
					P.Outlined(Box, Size, bOn ? Mustard : NavyLight, 12);
					Add(Id, Box, Size, [Listen,A,D] { Listen(A,D); });
				}
				const FKey Key = S.KeyOf(A,D);
				if (!Key.IsValid())
				{
					const bool Auto = (A == EAct::Gate || A == EAct::SwapKit) && D != FGameSettings::Mouse;
					P.Text(bFixed ? TEXT("-") : Auto ? TEXT("Auto") : TEXT("+"), Box + FVector2f(85, Size.Y*.5f-18), EFont::Black, 27, bOn ? Ink : Cream, EAlign::Center);
					continue;
				}
				const FString Label = S.Label(Key);
				const FKeyName Cap{ *Label, *Label };
				FPainter Q = P; Q.bPad = D == FGameSettings::Pad;
				const float Wide = FPainter::KeyWidth(Cap, Q.bPad);
				const float Scale = FMath::Min(1.f, FMath::Min((Size.Y - 6)/42.f, (bFixed ? 122.f : 154.f)/Wide));
				Q.Key(Cap, Box + FVector2f(85 - (bFixed ? 16 : 0) - Wide * Scale * .5f, Size.Y*.5f - 21*Scale), Scale);
				if (bFixed) Q.Image(TEXT("lock"), Box + FVector2f(132, Size.Y*.5f - 17), { 34, 34 });
				P.Layer = Q.Layer;
			}
		}
	}

	inline void Listening(const FPainter& P, FVector2f A, EAct Act, int32 Device, const FString& Note, double Age)
	{
		const FString Title = FGameSettings::NameOf(Act);
		const float Px = FMath::Min(54.f, 54.f * 820.f / FMath::Max(1.f, Measure(Title, Font(EFont::Sign,54)).X));
		P.Text(Title, A + FVector2f(460, 326), EFont::Sign, Px, Mustard, EAlign::Center);
		P.Wrapped(Note.IsEmpty() ? Prompt(Act, Device) : Note, A + FVector2f(50, 404), 820, EFont::Bold, 30, Cream, 1.2f, EAlign::Center);
		P.Bar(A + FVector2f(52, 500), { 816, 22 }, FMath::Clamp(1.f - Age/5.0, 0.0, 1.0), Mustard, 8);
		P.Text(TEXT("Esc or ") + FGameSettings::PadLabel(TEXT("Menu")) + TEXT(" to cancel"), A + FVector2f(460, 542), EFont::ExtraBold, 28, Cream, EAlign::Center);
	}
}
