#pragma once

#include "CoreMinimal.h"
#include "Fonts/SlateFontInfo.h"
#include "InputCoreTypes.h"
#include "Layout/Geometry.h"
#include "Misc/App.h"
#include "Rendering/DrawElements.h"
#include "Styling/SlateBrush.h"
#include "UObject/StrongObjectPtr.h"

/** The enamel-sign look from the art/screens folder. Every screen of the game is painted with these few brushes. */
namespace Sign
{
	/** Time for everything that moves on screen. While filming it counts film time, because a frame then takes longer than it lasts. */
	inline double FilmTime = -1;
	inline double Clock(double Time) { return FilmTime >= 0 ? FilmTime : Time; }
	inline float FrameStep(float Dt) { return FMath::Min(FilmTime >= 0 ? (float)FApp::GetDeltaTime() : Dt, .1f); }

	/** sRGB hex, as written in the screens README. */
	FLinearColor Hex(uint32 Rgb, float Alpha = 1.f);
	inline const FLinearColor Ink = Hex(0x0E1B28), Navy = Hex(0x1D3349), NavyLight = Hex(0x2A4967), Cream = Hex(0xFBF0D0), Red = Hex(0xF24A22), DarkRed = Hex(0xB92F10), Mustard = Hex(0xFDB92A),
		Teal = Hex(0x0C8784), Orange = Hex(0xE08A2C), Water = Hex(0x2B86DC), WaterLight = Hex(0x57B4F5), Foam = Hex(0xCFF1FF), Purple = Hex(0xA95CF2), Green = Hex(0x6CC24A), Empty = Hex(0x22384C);
	inline const FLinearColor RoadTints[4] = { Hex(0xF24A22), Hex(0x35BDE0), Hex(0xF9CF3B), Hex(0x9B6BEB) };

	enum class EFont : uint8 { Sign, Bold, ExtraBold, Black };
	enum class EPlate : uint8 { Navy, Rivets, Red, Teal, Mustard, Cream, Off, Focus };
	enum class EAlign : uint8 { Left, Center, Right };

	FSlateFontInfo Font(EFont Face, float Px, float OutlinePx = 0.f);
	/** Imported pictures from /Game/Art/Screens, by file name. */
	void PreloadAll();
	bool HasPicture(const FString& Name);
	/** Its picture may still be on the way. */
	const FSlateBrush* Picture(const FString& Name);
	/** The same, but loaded on the spot if it has to be, and never let go. For whoever makes a copy of it. */
	const FSlateBrush& PictureToKeep(const FString& Name);
	/** From one level to the next: lets go of all pictures that nobody else holds. Those that are shown again come back by themselves. */
	void LetGo();
	/** Reads the four fonts, so the first sign doesn't have to. */
	void PreloadFonts();
	/** The fonts and the few pictures that every sign is made of. Once, before the first level shows. */
	void PreloadBasics();
	/** First UV after compression padding, for brushes that cut out part of the original. */
	FVector2f PictureStart(const FString& Name);
	FVector2f PictureSize(const FString& Name);
	FVector2f Measure(const FString& Text, const FSlateFontInfo& Font);
	FString Number(int32 N);
	/** How many lines FPainter::Wrapped makes of it. */
	int32 LineCount(const FString& Text, float Width, const FSlateFontInfo& Font);

	/** Overshooting and settling curves from the Motion table. */
	float Pop(float T);
	float EaseOut(float T);
	/** Falling sign: offset in px and angle for 0..1 of its 0.75 s. */
	void Drop(float T, float& Y, float& Angle);
	float Slam(float T, float& Angle);

	/** On a phone the pages keep clear of the round corners and the camera, but what fills the whole page still reaches the edges. SheetSize: the size of the page. SheetRim: how much is left around it. Nothing on a PC. */
	inline FVector2f SheetSize = FVector2f::ZeroVector;
	inline FMargin SheetRim = FMargin(0.f);

	struct FKeyName { const TCHAR* Key; const TCHAR* Pad; };

	/** Enables Slate draw-call batching for HUD elements (toggleable in F1 "What costs speed"). */
	inline bool bBatch = true;
	/** Caches FSlateFontInfo lookups and Slate text-width measurements across frames (toggleable in F1). */
	inline bool bMeasureCache = true;

	/** Paints in design pixels: 1920 × 1080, scaled for the window by whoever makes it. */
	class FPainter
	{
	public:
		FPainter(FSlateWindowElementList& InOut, const FGeometry& InGeo, int32 InLayer, bool bInPad) : Out(InOut), Geo(InGeo), Layer(InLayer), bPad(bInPad) {}

		FPainter Group(FVector2f At, FVector2f Size, float Scale = 1.f, float Degrees = 0.f, FVector2f Pivot = FVector2f(.5f, .5f)) const;
		FPainter Faded(float Alpha) const { FPainter P = *this; P.Fade *= Alpha; return P; }

		void Fill(FVector2f At, FVector2f Size, const FLinearColor& Color, float Round = 0.f) const;
		void FillSame(FVector2f At, FVector2f Size, const FLinearColor& Color, float Round = 0.f) const;
		/** A solid shape with an ink outline around it. */
		void Outlined(FVector2f At, FVector2f Size, const FLinearColor& Color, float Round, float Line = 4.f, const FLinearColor& LineColor = Ink) const;
		void Plate(EPlate Kind, FVector2f At, FVector2f Size) const;
		/** Mustard ring for whatever is selected. */
		void FocusRing(FVector2f At, FVector2f Size, float Round = 18.f, const FLinearColor& Color = Mustard) const;
		/** Pictures made for Unreal carry 52 px of empty space at double size. This places what's inside it. */
		void Piece(const FString& Name, FVector2f At, FVector2f Size, const FLinearColor& Tint = FLinearColor::White, float Degrees = 0.f) const;
		void Image(const FString& Name, FVector2f At, FVector2f Size, const FLinearColor& Tint = FLinearColor::White, float Degrees = 0.f) const;
		/** Fits inside the box, standing on its bottom edge. */
		void Standing(const FString& Name, FVector2f At, FVector2f Box, const FLinearColor& Tint = FLinearColor::White) const;
		float Text(const FString& S, FVector2f At, EFont Face, float Px, const FLinearColor& Color = Cream, EAlign Align = EAlign::Left, float Outline = 0.f, float ShadowDown = 0.f) const;
		float TextSame(const FString& S, FVector2f At, EFont Face, float Px, const FLinearColor& Color = Cream, EAlign Align = EAlign::Left, float Outline = 0.f, float ShadowDown = 0.f) const;
		/** Breaks lines at spaces. Returns the height used. */
		float Wrapped(const FString& S, FVector2f At, float Width, EFont Face, float Px, const FLinearColor& Color = Cream, float LineHeight = 1.18f, EAlign Align = EAlign::Left) const;
		/** Key cap or gamepad button. Returns its width. */
		float Key(FKeyName K, FVector2f At, float Scale = 1.f) const;
		static float KeyWidth(FKeyName K, bool bPad, float Scale = 1.f);
		void Bar(FVector2f At, FVector2f Size, float Share, const FLinearColor& Color, float Round = 6.f, bool bShine = false) const;
		void Hazard(FVector2f At, FVector2f Size) const;
		void Rope(float X, float Bottom) const;
		void Line(TConstArrayView<FVector2f> Points, const FLinearColor& Color, float Thick) const;
		void LineSame(TConstArrayView<FVector2f> Points, const FLinearColor& Color, float Thick) const;
		/** Rays of light around a point: this many wedges, each half as wide as its share. Fades out towards the rim when Rim is 0. */
		/** A five-pointed star with an outline. */
		/** A filled shape without dents, by its corners. */
		void Shape(TConstArrayView<FVector2f> Corners, const FLinearColor& Color) const;
		void Star(FVector2f Center, float Radius, const FLinearColor& Color, float Degrees = 0.f) const;
		void Fan(FVector2f Center, float Radius, int32 Wedges, float Degrees, const FLinearColor& Color, float Rim = 1.f) const;
		void Circle(FVector2f Center, float Radius, const FLinearColor& Color, float Line = 0.f, const FLinearColor& LineColor = Cream) const;
		/** Draws many filled circles (x, y, radius) with optional outline in a single Slate draw call. */
		void Discs(TConstArrayView<FVector3f> Circles, const FLinearColor& Color, float Line = 0.f, const FLinearColor& LineColor = Cream, int32 Sides = 18) const;
		/** Soft vignette frame around the screen edges in a single Slate draw call. */
		void EdgeGlow(FVector2f Size, float Depth, const FLinearColor& Color) const;

		FSlateWindowElementList& Out;
		FGeometry Geo;
		mutable int32 Layer;
		bool bPad;
		float Fade = 1.f;
		/** Lines don't shrink with a group, so signs that are painted smaller say here how thin theirs get. */
		float Thin = 1.f;
	};

	/** Something the duck can sit on. */
	struct FSpot
	{
		FName Id;
		FVector2f At, Size;
		TFunction<void()> Act;
		bool bNoDuck = false;
		/** For picking with keys: where it is for that purpose, when the screen position is no use. */
		TOptional<FVector2f> Virtual;
		/** Where the duck sits on it, from left to right. */
		float Perch = .5f;
		/** Where the duck sits when the top edge is no good: its upper left corner, from At. And how big it is. */
		TOptional<FVector2f> DuckAt;
		float DuckSize = 1.f;
		FVector2f Middle() const { return Virtual.IsSet() ? Virtual.GetValue() : At + Size * .5f; }
	};

	/** The selectable things of the current screen, and the duck on one of them. */
	class FSpots
	{
	public:
		void Begin() { Next.Reset(); }
		void Add(FSpot Spot) { Next.Add(MoveTemp(Spot)); }
		/** Where the duck sits on the one added last, from left to right, when words above it need the room. */
		void Perch(float Across) { if (Next.Num()) Next.Last().Perch = Across; }
		void End();
		/** Retire the last picture's actions without disturbing the duck or a page being painted. */
		void ForgetButtons() { All.Reset(); }
		bool Is(FName Id) const { return Current == Id; }
		const FSpot* Get() const { return All.FindByPredicate([this](const FSpot& S) { return S.Id == Current; }); }
		void Focus(FName Id) { Current = Id; }
		void Step(FVector2f Direction);
		/** Mouse position in design pixels. True when it is over something. */
		bool Hover(FVector2f At);
		void Act();
		/** Where something is on the screen, in design pixels. For tests with the mouse. */
		FVector2f MiddleOf(FName Id) const { const FSpot* S = All.FindByPredicate([Id](const FSpot& X) { return X.Id == Id; }); return S ? S->At + S->Size * .5f : FVector2f(-1.f, -1.f); }
		void DrawDuck(const FPainter& P, float Dt, double Time);
		FName Current;

	private:
		TArray<FSpot> All, Next;
		FVector2f Duck = FVector2f(-1000, -1000);
		float DuckBig = 1.f;
	};
}
