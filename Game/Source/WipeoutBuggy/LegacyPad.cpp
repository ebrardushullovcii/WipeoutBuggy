#include "LegacyPad.h"

#if PLATFORM_WINDOWS && !defined(WB_HARNESS)
#include "Framework/Application/SlateApplication.h"
#include "GenericPlatform/GenericPlatformInputDeviceMapper.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Windows/WindowsApplication.h"
#include "Windows/AllowWindowsPlatformTypes.h"
#include "Windows/WindowsHWrapper.h"
THIRD_PARTY_INCLUDES_START
#ifndef DIRECTINPUT_VERSION
#define DIRECTINPUT_VERSION 0x0800
#endif
#include <dinput.h>
#include <hidsdi.h>
#include <hidpi.h>
THIRD_PARTY_INCLUDES_END

namespace LegacyPad
{
	// Unreal owns XInput. Only open a legacy device when there is no native pad, including a
	// virtual Xbox pad from Steam or another adapter. One local player, one input stream.
	class FReader final : public IWindowsMessageHandler
	{
		IDirectInput8W* Api = nullptr;
		IDirectInputDevice8W* Device = nullptr;
		HANDLE Hid = INVALID_HANDLE_VALUE;
		int32 HidOutLen = 0;
		double RumbleUntil = 0.0;
		bool bMotorsOn = false;
		TWeakPtr<FWindowsApplication> Windows;
		HWND Window = nullptr;
		FInputDeviceId Id;
		FPlatformUserId User;
		EPadStyle Kind = EPadStyle::Positions;
		FState Previous;
		double Repeat[FState::Count] = {};
		bool bZ = false, bRz = false, bRx = false, bRy = false;
		bool bDeviceChanged = true, bFocused = false, bNative = false, bAnnounced = false;
		FScanRetry Retry;

		virtual bool ProcessMessage(HWND, uint32 Msg, WPARAM, LPARAM, int32&) override
		{
			if (Msg == WM_DEVICECHANGE) bDeviceChanged = true;
			return false;
		}

		static BOOL CALLBACK Found(const DIDEVICEINSTANCEW* Item, void* Context)
		{
			FReader& Self = *static_cast<FReader*>(Context);
			const DWORD Type = GET_DIDEVICE_TYPE(Item->dwDevType);
			if (Type != DI8DEVTYPE_GAMEPAD && Type != DI8DEVTYPE_JOYSTICK && Type != DI8DEVTYPE_1STPERSON) return DIENUM_CONTINUE;
			IDirectInputDevice8W* Candidate = nullptr;
			if (FAILED(Self.Api->CreateDevice(Item->guidInstance, &Candidate, nullptr))) return DIENUM_CONTINUE;
			DIPROPGUIDANDPATH Path{};
			Path.diph.dwSize = sizeof(Path);
			Path.diph.dwHeaderSize = sizeof(Path.diph);
			Path.diph.dwHow = DIPH_DEVICE;
			const bool XInput = SUCCEEDED(Candidate->GetProperty(DIPROP_GUIDANDPATH, &Path.diph)) && FCString::Stristr(Path.wszPath, TEXT("IG_"));
			if (XInput || FAILED(Candidate->SetDataFormat(&c_dfDIJoystick2)) ||
				FAILED(Candidate->SetCooperativeLevel(Self.Window, DISCL_FOREGROUND | DISCL_NONEXCLUSIVE)))
			{
				Candidate->Release();
				return DIENUM_CONTINUE;
			}
			DIPROPRANGE Range{};
			Range.diph.dwSize = sizeof(Range);
			Range.diph.dwHeaderSize = sizeof(Range.diph);
			Range.diph.dwHow = DIPH_DEVICE;
			Range.lMin = 0;
			Range.lMax = 65535;
			Candidate->SetProperty(DIPROP_RANGE, &Range.diph);
			if (FAILED(Candidate->Acquire()))
			{
				Candidate->Release();
				return DIENUM_CONTINUE;
			}
			Self.Device = Candidate;
			const auto HasAxis = [Candidate](DWORD Offset)
			{
				DIDEVICEOBJECTINSTANCEW Object{};
				Object.dwSize = sizeof(Object);
				return SUCCEEDED(Candidate->GetObjectInfo(&Object, Offset, DIPH_BYOFFSET));
			};
			Self.bZ = HasAxis(DIJOFS_Z); Self.bRz = HasAxis(DIJOFS_RZ);
			Self.bRx = HasAxis(DIJOFS_RX); Self.bRy = HasAxis(DIJOFS_RY);
			const uint32 Vendor = LOWORD(Item->guidProduct.Data1), Product = HIWORD(Item->guidProduct.Data1);
			Self.Kind = Detect(Vendor, Product);
			if (IsDualSense(Vendor, Product))
			{
				if (IsBluetoothHidPath(Path.wszPath))
				{
					bBluetoothDualSense = true;
					bUsbDualSenseRumble = false;
				}
				else
				{
					Self.OpenHid(Path.wszPath);
				}
			}
			return DIENUM_STOP;
		}

		void OpenHid(const TCHAR* HidPath)
		{
			CloseHid();
			HANDLE H = ::CreateFileW(HidPath, GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE, nullptr, OPEN_EXISTING, 0, nullptr);
			if (H == INVALID_HANDLE_VALUE) return;
			PHIDP_PREPARSED_DATA Preparsed = nullptr;
			HIDP_CAPS Caps{};
			const bool bOk = HidD_GetPreparsedData(H, &Preparsed) && HidP_GetCaps(Preparsed, &Caps) == HIDP_STATUS_SUCCESS
				&& Caps.OutputReportByteLength >= 48 && Caps.OutputReportByteLength <= 64;
			if (Preparsed) HidD_FreePreparsedData(Preparsed);
			if (!bOk) { ::CloseHandle(H); return; }
			Hid = H;
			HidOutLen = int32(Caps.OutputReportByteLength);
			bUsbDualSenseRumble = true;
			bBluetoothDualSense = false;
		}

		void WriteMotors(float Left, float Right)
		{
			if (Hid == INVALID_HANDLE_VALUE || HidOutLen < 48 || HidOutLen > 64) return;
			uint8 Report[64];
			const int32 Len = BuildDualSenseUsbRumble(Report, HidOutLen, Left, Right);
			if (Len <= 0) return;
			DWORD Written = 0;
			if (!::WriteFile(Hid, Report, DWORD(Len), &Written, nullptr))
			{
				bMotorsOn = false;
				CloseHid();
				return;
			}
			bMotorsOn = Left > 0.f || Right > 0.f;
		}

		void StopMotors()
		{
			RumbleUntil = 0.0;
			if (bMotorsOn) WriteMotors(0.f, 0.f);
		}

		void CloseHid()
		{
			StopMotors();
			if (Hid != INVALID_HANDLE_VALUE) { ::CloseHandle(Hid); Hid = INVALID_HANDLE_VALUE; }
			HidOutLen = 0;
			bUsbDualSenseRumble = false;
			bBluetoothDualSense = false;
		}

		// When Windows or Steam exposes a PlayStation or Switch pad as XInput, we must not read
		// DirectInput (avoid double input), but we can still show matching button symbols on Auto.
		static BOOL CALLBACK PeekStyle(const DIDEVICEINSTANCEW* Item, void* Context)
		{
			const DWORD Type = GET_DIDEVICE_TYPE(Item->dwDevType);
			if (Type != DI8DEVTYPE_GAMEPAD && Type != DI8DEVTYPE_JOYSTICK && Type != DI8DEVTYPE_1STPERSON) return DIENUM_CONTINUE;
			const EPadStyle FoundStyle = Detect(LOWORD(Item->guidProduct.Data1), HIWORD(Item->guidProduct.Data1));
			if (FoundStyle == EPadStyle::PlayStation || FoundStyle == EPadStyle::Switch)
			{
				*static_cast<EPadStyle*>(Context) = FoundStyle;
				return DIENUM_STOP;
			}
			return DIENUM_CONTINUE;
		}

		void Send(FSlateApplication& App, const FState& State)
		{
			static const FKey Buttons[] = {
				EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Right, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Top,
				EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_RightShoulder, EKeys::Gamepad_LeftTrigger, EKeys::Gamepad_RightTrigger,
				EKeys::Gamepad_Special_Left, EKeys::Gamepad_Special_Right, EKeys::Gamepad_LeftThumbstick, EKeys::Gamepad_RightThumbstick,
				EKeys::Gamepad_DPad_Up, EKeys::Gamepad_DPad_Right, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_DPad_Left,
				EKeys::Gamepad_LeftStick_Left, EKeys::Gamepad_LeftStick_Right, EKeys::Gamepad_LeftStick_Up, EKeys::Gamepad_LeftStick_Down,
				EKeys::Gamepad_RightStick_Left, EKeys::Gamepad_RightStick_Right, EKeys::Gamepad_RightStick_Up, EKeys::Gamepad_RightStick_Down };
			static_assert(UE_ARRAY_COUNT(Buttons) == FState::Count);
			static const FKey Axes[] = { EKeys::Gamepad_LeftX, EKeys::Gamepad_LeftY, EKeys::Gamepad_RightX, EKeys::Gamepad_RightY,
				EKeys::Gamepad_LeftTriggerAxis, EKeys::Gamepad_RightTriggerAxis };
			for (int32 I = 0; I < 6; ++I)
				if (State.Axes[I] != 0.f || Previous.Axes[I] != 0.f)
					App.OnControllerAnalog(Axes[I].GetFName(), User, Id, State.Axes[I]);
			const double Now = FPlatformTime::Seconds();
			for (int32 I = 0; I < FState::Count; ++I)
			{
				const bool Was = Previous.DownNow[I];
				if (State.DownNow[I] && (!Was || Now >= Repeat[I]))
				{
					App.OnControllerButtonPressed(Buttons[I].GetFName(), User, Id, Was);
					Repeat[I] = Now + (Was ? .09 : .35);
				}
				else if (!State.DownNow[I] && Was) App.OnControllerButtonReleased(Buttons[I].GetFName(), User, Id, false);
			}
			Previous = State;
		}

		void Close(FSlateApplication* App)
		{
			CloseHid();
			if (!Device) return;
			if (App && bAnnounced)
			{
				Send(*App, {});
				IPlatformInputDeviceMapper::Get().Internal_SetInputDeviceConnectionState(Id, EInputDeviceConnectionState::Disconnected);
			}
			bAnnounced = false;
			Device->Unacquire();
			Device->Release();
			Device = nullptr;
			// Keep ActiveStyle so the disconnect prompt keeps showing PlayStation or Switch symbols;
			// attaching any XInput or DirectInput pad overwrites ActiveStyle in Read().
		}

	public:
		explicit FReader(const TSharedPtr<FWindowsApplication>& Platform) : Windows(Platform)
		{
			if (SUCCEEDED(DirectInput8Create(GetModuleHandleW(nullptr), DIRECTINPUT_VERSION, IID_IDirectInput8W, reinterpret_cast<void**>(&Api), nullptr)))
				Platform->AddMessageHandler(*this);
		}
		~FReader()
		{
			if (Api)
			{
				if (const auto Platform = Windows.Pin()) Platform->RemoveMessageHandler(*this);
				Close(nullptr);
				Api->Release();
			}
		}

		void Read(FSlateApplication& App)
		{
			if (!Api) return;
			const auto Platform = Windows.Pin();
			if (!Platform) return;
			if (!App.IsActive())
			{
				StopMotors();
				if (bFocused && Device) { Send(App, {}); Device->Unacquire(); }
				bFocused = false;
				return;
			}
			const double Now = FPlatformTime::Seconds();
			const bool Native = Platform->IsGamepadAttached();
			if (bDeviceChanged || !bFocused || bNative != Native)
			{
				bDeviceChanged = false;
				Retry.Arm(Now);
			}
			bFocused = true;
			bNative = Native;
			if (Native)
			{
				Close(&App);
				if (Retry.Consume(Now))
				{
					EPadStyle Style = EPadStyle::Xbox;
					Api->EnumDevices(DI8DEVCLASS_GAMECTRL, PeekStyle, &Style, DIEDFL_ATTACHEDONLY);
					FGameSettings::ActiveStyle = Style;
					if (Style != EPadStyle::Xbox) Retry.Clear();
				}
				return;
			}
			if (!Device && Retry.Pending())
			{
				Window = ::GetActiveWindow();
				if (!Window) return;
				if (Retry.Consume(Now))
				{
					Api->EnumDevices(DI8DEVCLASS_GAMECTRL, Found, this, DIEDFL_ATTACHEDONLY);
					if (Device) Retry.Clear();
				}
			}
			if (!Device) return;
			if (FAILED(Device->Poll()) && (FAILED(Device->Acquire()) || FAILED(Device->Poll()))) { Close(&App); Retry.Arm(Now); return; }
			DIJOYSTATE2 Joystick{};
			// The default DirectInput range is 0..65535. Only use axes reported by the device.
			Joystick.lX = Joystick.lY = 32768;
			Joystick.lZ = Joystick.lRz = Joystick.lRx = Joystick.lRy = -1;
			Joystick.rgdwPOV[0] = 0xffffffff;
			if (FAILED(Device->GetDeviceState(sizeof(Joystick), &Joystick))) { Close(&App); Retry.Arm(Now); return; }
			if (!bAnnounced)
			{
				auto& Mapper = IPlatformInputDeviceMapper::Get();
				if (!Id.IsValid()) Id = Mapper.AllocateNewInputDeviceId();
				User = Mapper.GetPrimaryPlatformUser();
				// UE 5.9's GenericPlatformInputDeviceMapper returns true when re-mapping an existing Id,
				// but fall back to updating/verifying connection state so a reconnect can never wedge input.
				const bool bMapped = Mapper.Internal_MapInputDeviceToUser(Id, User, EInputDeviceConnectionState::Connected)
					|| Mapper.Internal_SetInputDeviceConnectionState(Id, EInputDeviceConnectionState::Connected)
					|| (Mapper.GetUserForInputDevice(Id) == User && Mapper.GetInputDeviceConnectionState(Id) == EInputDeviceConnectionState::Connected);
				if (!bMapped) return;
				bAnnounced = true;
				FGameSettings::ActiveStyle = Kind;
			}
			FReading R;
			for (int32 I = 0; I < 12; ++I) if (Joystick.rgbButtons[I] & 0x80) R.Buttons |= 1u << I;
			R.Hat = int32(LOWORD(Joystick.rgdwPOV[0]));
			const auto Value = [](LONG N) { return N < 0 ? 0.f : FMath::Clamp(float(N)/32767.5f - 1.f, -1.f, 1.f); };
			R.X = Value(Joystick.lX); R.Y = Value(Joystick.lY);
			R.Z = Value(Joystick.lZ); R.Rz = Value(Joystick.lRz);
			R.Rx = Value(Joystick.lRx); R.Ry = Value(Joystick.lRy);
			R.bHasZ = bZ && Joystick.lZ >= 0; R.bHasRz = bRz && Joystick.lRz >= 0;
			R.bHasRx = bRx && Joystick.lRx >= 0; R.bHasRy = bRy && Joystick.lRy >= 0;
			if (bMotorsOn && FPlatformTime::Seconds() >= RumbleUntil) StopMotors();
			Send(App, Translate(R, Kind));
		}

		void Rumble(float Left, float Right, float Seconds)
		{
			if (Hid == INVALID_HANDLE_VALUE || Seconds <= 0.f || (Left <= 0.f && Right <= 0.f)) { StopMotors(); return; }
			RumbleUntil = FPlatformTime::Seconds() + double(Seconds);
			WriteMotors(Left, Right);
		}

		void StopRumble() { StopMotors(); }
	};

	static TUniquePtr<FReader> Reader;
	void Tick()
	{
		static const bool Enabled = FApp::IsGame() && !FApp::IsUnattended() && !FParse::Param(FCommandLine::Get(), TEXT("NoDirectInput")) &&
			!FParse::Param(FCommandLine::Get(), TEXT("NoGamepad")) && !FParse::Param(FCommandLine::Get(), TEXT("nullrhi"));
		if (!Enabled || !FSlateApplication::IsInitialized()) return;
		FSlateApplication& App = FSlateApplication::Get();
		if (!Reader && App.GetPlatformApplication()) Reader = MakeUnique<FReader>(StaticCastSharedPtr<FWindowsApplication>(App.GetPlatformApplication()));
		if (Reader) Reader->Read(App);
	}

	void Rumble(float Left, float Right, float Seconds) { if (Reader) Reader->Rumble(Left, Right, Seconds); }
	void StopRumble() { if (Reader) Reader->StopRumble(); }
	void Shutdown() { if (Reader) Reader->StopRumble(); Reader.Reset(); }
}
#include "Windows/HideWindowsPlatformTypes.h"
#endif
