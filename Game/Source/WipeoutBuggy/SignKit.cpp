#include "SignKit.h"
#include "PhoneQuickStart.h"
#include "AssetRegistry/AssetData.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "AssetRegistry/IAssetRegistry.h"
#include "Brushes/SlateImageBrush.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "Engine/Texture2D.h"
#include "Fonts/CompositeFont.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Fingers.h"
#include "GameSettings.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "Modules/ModuleManager.h"
#include "RoundPreload.h"

namespace Sign
{
	FLinearColor Hex(uint32 Rgb, float Alpha)
	{
		FLinearColor C = FLinearColor::FromSRGBColor(FColor((Rgb >> 16) & 255, (Rgb >> 8) & 255, Rgb & 255));
		C.A = Alpha;
		return C;
	}

	FSlateFontInfo Font(EFont Face, float Px, float OutlinePx)
	{
		static TMap<uint64, FSlateFontInfo> CachedFonts;
		const uint64 FontKey = (uint64(uint8(Face)) << 48)
			| (uint64(FMath::Clamp(FMath::RoundToInt(Px * 4.f), 0, 65535)) << 24)
			| uint64(FMath::Clamp(FMath::RoundToInt(OutlinePx * 4.f), 0, 65535));
		if (bMeasureCache)
		{
			if (const FSlateFontInfo* Cached = CachedFonts.Find(FontKey)) return *Cached;
		}
		static TSharedPtr<const FCompositeFont> Fonts[4];
		TSharedPtr<const FCompositeFont>& F = Fonts[(int32)Face];
		if (!F)
		{
			static const TCHAR* Files[] = { TEXT("BowlbyOne-Regular"), TEXT("BarlowSemiCondensed-Bold"), TEXT("BarlowSemiCondensed-ExtraBold"), TEXT("BarlowSemiCondensed-Black") };
			const FString Path = FPaths::ProjectContentDir() / TEXT("UI/Fonts") / Files[(int32)Face] + TEXT(".ttf");
			if (FPaths::FileExists(Path)) F = MakeShared<FStandaloneCompositeFont>(NAME_None, Path, EFontHinting::None, EFontLoadingPolicy::LazyLoad);
		}
		FSlateFontInfo Info = F ? FSlateFontInfo(F, FMath::Max(Px * 0.75f, 1.f)) : FCoreStyle::GetDefaultFontStyle(Face == EFont::Bold ? "Bold" : "Black", FMath::Max(Px * 0.72f, 1.f));
		if (OutlinePx > 0.f)
		{
			Info.OutlineSettings = FFontOutlineSettings(FMath::Max(FMath::RoundToInt(OutlinePx), 1), Ink);
			Info.OutlineSettings.bMiteredCorners = false;
		}
		if (Face == EFont::Sign && OutlinePx > 9.f) Info.LetterSpacing = 35;
		if (bMeasureCache)
		{
			if (CachedFonts.Num() >= 512) CachedFonts.Reset();
			CachedFonts.Add(FontKey, Info);
		}
		return Info;
	}

	/** One picture. The brush stays the same for the whole game, whether its picture is here or not, so whoever holds it sees the picture as soon as it comes. */
	struct FLoaded
	{
		TStrongObjectPtr<UTexture2D> Texture;
		TSharedPtr<FSlateBrush> Brush = MakeShared<FSlateBrush>();
		TSharedPtr<FStreamableHandle> Coming;
		FSoftObjectPath Path;
		FVector2f Size = FVector2f(64, 64), FirstUV = FVector2f::ZeroVector;
		bool bExists = false, bSized = false, bKeep = false;
	};
	static TMap<FString, FLoaded> Pictures;
	static bool bPreloadedAll = false;

	/** The importer adds up to three columns on the left and rows at the top for BC7.
	 * Layout, nine-slice cuts and map coordinates all refer to the original picture. */
	static void SetPictureSize(FLoaded& L, const FString& Name, int32 Width, int32 Height)
	{
		static const TMap<FString, FIntPoint> Originals = []
		{
			TMap<FString, FIntPoint> Sizes;
			const FString File = FPaths::ProjectContentDir() / TEXT("Data/screen-sizes.csv");
			TArray<FString> Rows;
			if (FPaths::FileExists(File) && FFileHelper::LoadFileToStringArray(Rows, *File))
				for (const FString& Row : Rows)
				{
					TArray<FString> Fields;
					if (Row.ParseIntoArray(Fields, TEXT(","), false) == 3)
						Sizes.Add(Fields[0], FIntPoint(FCString::Atoi(*Fields[1]), FCString::Atoi(*Fields[2])));
				}
			return Sizes;
		}();
		L.bSized = true;
		L.Size = FVector2f(Width, Height);
		L.FirstUV = FVector2f::ZeroVector;
		const FIntPoint* Src = Originals.Find(Name);
		if (!Src || Src->X <= 0 || Src->Y <= 0 || Width % 4 || Height % 4) return;
		const int32 Left = Width - Src->X, Top = Height - Src->Y;
		if (Left < 0 || Left > 3 || Top < 0 || Top > 3) return; // older or replaced texture
		L.Size = FVector2f(Src->X, Src->Y);
		L.FirstUV = FVector2f(float(Left) / Width, float(Top) / Height);
	}

	static FLoaded& Entry(const FString& Name, bool bQuiet)
	{
		if (FLoaded* L = Pictures.Find(Name)) return *L;
		FLoaded& L = Pictures.Add(Name);
		const FString Pkg = TEXT("/Game/Art/Screens/") + Name;
		L.bExists = !Name.IsEmpty() && FPackageName::DoesPackageExist(Pkg);
		if (L.bExists) { L.Path = FSoftObjectPath(Pkg + TEXT(".") + Name); L.Brush->DrawAs = ESlateBrushDrawType::NoDrawType; return L; }
		if (!bQuiet) UE_LOG(LogTemp, Warning, TEXT("Screens: no picture %s"), *Name);
		*L.Brush = FSlateRoundedBoxBrush(FLinearColor(1, 0, 1, .25f), 6.f);
		return L;
	}

	static void EnsureLetGoReleaser();

	/** bNow: load it on the spot if it isn't here. Otherwise it comes in the background, and until then nothing is drawn, for a few pictures at most. */
	static FLoaded& Find(const FString& Name, bool bQuiet = false, bool bNow = false)
	{
		EnsureLetGoReleaser();
		FLoaded& L = Entry(Name, bQuiet);
		if (!L.bExists || L.Texture.IsValid()) return L;
		UTexture2D* T = Cast<UTexture2D>(L.Path.ResolveObject());
		if (!T || T->HasAnyFlags(RF_NeedLoad | RF_NeedPostLoad))
		{
			if (!bNow && RoundPreload::How == RoundPreload::EHow::Round)
			{
				// Somebody looks at this empty spot right now, so it goes before everything that is only loaded ahead.
				if (!L.Coming) L.Coming = UAssetManager::GetStreamableManager().RequestAsyncLoad(L.Path, FStreamableDelegate(), FStreamableManager::AsyncLoadHighPriority + 50);
				return L;
			}
			if (bPreloadedAll) UE_LOG(LogTemp, Display, TEXT("SignKit: late load %s"), *Name);
			T = Cast<UTexture2D>(L.Path.TryLoad());
			if (!T) return L;
		}
		L.Texture.Reset(T); L.Coming.Reset();
		// The size of the file. The texture itself may still be getting ready and say something else.
		const FIntPoint Real = T->GetImportedSize();
		SetPictureSize(L, Name, Real.X > 0 ? Real.X : T->GetSizeX(), Real.Y > 0 ? Real.Y : T->GetSizeY());
		*L.Brush = FSlateImageBrush(T, FVector2f(L.Size));
		if (L.FirstUV != FVector2f::ZeroVector) L.Brush->SetUVRegion(FBox2f(L.FirstUV, FVector2f(1, 1)));
		return L;
	}

	static void LetGoNow()
	{
		for (TPair<FString, FLoaded>& P : Pictures)
		{
			FLoaded& L = P.Value;
			if (L.bKeep) continue;
			// A menu can close between requesting the picture and drawing it.
			// In that case Find never moved the loaded asset from Coming to Texture.
			L.Coming.Reset();
			if (!L.Texture.IsValid()) continue;
			L.Brush->SetResourceObject(nullptr); L.Brush->DrawAs = ESlateBrushDrawType::NoDrawType;
			L.Texture.Reset();
		}
		bPreloadedAll = false;
	}

	static void EnsureLetGoReleaser()
	{
		static bool bReleaser = false;
		if (!bReleaser)
		{
			bReleaser = true;
			FPhoneQuickStart::RegisterMemoryReleaser(&LetGoNow);
		}
	}

	void LetGo()
	{
		EnsureLetGoReleaser();
		if (FPhoneQuickStart::KeepMemory()) return;
		LetGoNow();
	}

	void PreloadBasics()
	{
		static bool bDone = false;
		if (bDone) return;
		bDone = true;
		PreloadFonts();
		for (const TCHAR* Name : { TEXT("plate-navy"), TEXT("plate-navy-rivets"), TEXT("plate-red"), TEXT("plate-teal"), TEXT("plate-mustard"), TEXT("plate-cream"), TEXT("plate-off"), TEXT("plate-focus"), TEXT("hazard-stripes"), TEXT("boost-full") })
			PictureToKeep(Name);
	}

	void PreloadFonts()
	{
		if (!FSlateApplication::IsInitialized() || !FSlateApplication::Get().GetRenderer()) return;
		for (int32 i = 0; i < 4; ++i) FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(TEXT("A"), Font((EFont)i, 32.f));
	}

	void PreloadAll()
	{
		if (bPreloadedAll) return;
		PreloadFonts();
		// Preload every screen texture in /Game/Art/Screens so OnPaint never stalls on TryLoad.
		IAssetRegistry* AssetReg = (FModuleManager::Get().IsModuleLoaded(TEXT("AssetRegistry")) || FModuleManager::Get().LoadModule(TEXT("AssetRegistry")) != nullptr)
			? &FModuleManager::GetModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry")).Get()
			: nullptr;
		if (AssetReg && AssetReg->IsLoadingAssets())
		{
			AssetReg->ScanPathsSynchronous({ TEXT("/Game/Art/Screens") }, false);
		}
		TArray<FAssetData> ScreenAssets;
		if (AssetReg) AssetReg->GetAssetsByPath(FName(TEXT("/Game/Art/Screens")), ScreenAssets, false);
		if (ScreenAssets.Num() > 0)
		{
			for (const FAssetData& Asset : ScreenAssets) Find(Asset.AssetName.ToString(), true);
			bPreloadedAll = true;
			return;
		}
		const FString Dir = FPaths::ProjectContentDir() / TEXT("Art/Screens");
		TArray<FString> Files;
		IFileManager::Get().FindFiles(Files, *(Dir / TEXT("*.uasset")), true, false);
		for (const FString& File : Files) Find(FPaths::GetBaseFilename(File), true);
		bPreloadedAll = true;
	}
	bool HasPicture(const FString& Name) { return !Name.IsEmpty() && Entry(Name, true).bExists; }
	const FSlateBrush* Picture(const FString& Name) { return Find(Name).Brush.Get(); }
	const FSlateBrush& PictureToKeep(const FString& Name) { FLoaded& L = Find(Name, false, true); L.bKeep = true; return *L.Brush; }
	FVector2f PictureStart(const FString& Name) { return Find(Name, false, true).FirstUV; }
	FVector2f PictureSize(const FString& Name)
	{
		FLoaded& L = Find(Name);
		if (L.bSized || !L.bExists) return L.Size;
		// Not here yet, but the list of all files knows how big it is.
		RoundPreload::NamesIn(TEXT("Screens"));
		FString Text, X, Y;
		if (const IAssetRegistry* Registry = IAssetRegistry::Get())
			if (Registry->GetAssetByObjectPath(L.Path).GetTagValue(TEXT("Dimensions"), Text) && Text.Split(TEXT("x"), &X, &Y) && FCString::Atoi(*X) > 0 && FCString::Atoi(*Y) > 0)
			{
				SetPictureSize(L, Name, FCString::Atoi(*X), FCString::Atoi(*Y));
				return L.Size;
			}
		return Find(Name, false, true).Size;
	}

	namespace MeasureDetail
	{
		struct FKey
		{
			FString Str;
			const void* CompositePtr = nullptr;
			const void* ObjectPtr = nullptr;
			FName Typeface;
			int32 Size4 = 0;
			int32 OutlinePx = 0;
			int32 Spacing = 0;

			bool operator==(const FKey& Other) const
			{
				return CompositePtr == Other.CompositePtr
					&& ObjectPtr == Other.ObjectPtr
					&& Size4 == Other.Size4
					&& OutlinePx == Other.OutlinePx
					&& Spacing == Other.Spacing
					&& Typeface == Other.Typeface
					&& Str.Equals(Other.Str, ESearchCase::CaseSensitive);
			}

			friend uint32 GetTypeHash(const FKey& K)
			{
				uint32 H = GetTypeHash(K.Str);
				H = HashCombineFast(H, PointerHash(K.CompositePtr));
				H = HashCombineFast(H, PointerHash(K.ObjectPtr));
				H = HashCombineFast(H, GetTypeHash(K.Typeface));
				H = HashCombineFast(H, GetTypeHash(K.Size4));
				H = HashCombineFast(H, GetTypeHash(K.OutlinePx));
				H = HashCombineFast(H, GetTypeHash(K.Spacing));
				return H;
			}
		};
	}

	FVector2f Measure(const FString& Text, const FSlateFontInfo& F)
	{
		if (!bMeasureCache)
			return FVector2f(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(Text, F));

		static TMap<MeasureDetail::FKey, FVector2f> MeasureCache;
		MeasureDetail::FKey Lookup;
		Lookup.Str = Text;
		Lookup.CompositePtr = F.CompositeFont.Get();
		Lookup.ObjectPtr = F.FontObject.Get();
		Lookup.Typeface = F.TypefaceFontName;
		Lookup.Size4 = FMath::RoundToInt(F.Size * 4.f);
		Lookup.OutlinePx = F.OutlineSettings.OutlineSize;
		Lookup.Spacing = F.LetterSpacing;

		if (const FVector2f* Hit = MeasureCache.Find(Lookup)) return *Hit;
		const FVector2f Measured(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(Text, F));
		if (MeasureCache.Num() >= 2048) MeasureCache.Reset();
		MeasureCache.Add(MoveTemp(Lookup), Measured);
		return Measured;
	}

	FString Number(int32 N)
	{
		FString S = FString::FromInt(FMath::Abs(N));
		for (int32 i = S.Len() - 3; i > 0; i -= 3) S.InsertAt(i, ',');
		return N < 0 ? TEXT("-") + S : S;
	}

	float EaseOut(float T) { T = FMath::Clamp(T, 0.f, 1.f); return 1.f - FMath::Pow(1.f - T, 3.f); }
	float Pop(float T) { T = FMath::Clamp(T, 0.f, 1.f); const float C = 1.9f, U = T - 1.f; return 1.f + (C + 1.f) * U * U * U + C * U * U; }

	void Drop(float T, float& Y, float& Angle)
	{
		T = FMath::Clamp(T, 0.f, 1.f);
		if (T < .6f) { const float A = T / .6f; Y = FMath::Lerp(-560.f, 18.f, A * A * (2.f - A)); Angle = FMath::Lerp(-2.f, 1.4f, A); }
		else if (T < .8f) { const float A = (T - .6f) / .2f; Y = FMath::Lerp(18.f, -7.f, A); Angle = FMath::Lerp(1.4f, -.8f, A); }
		else { const float A = (T - .8f) / .2f; Y = FMath::Lerp(-7.f, 0.f, A); Angle = FMath::Lerp(-.8f, 0.f, A); }
	}

	float Slam(float T, float& Angle)
	{
		T = FMath::Clamp(T, 0.f, 1.f);
		if (T < .55f) { const float A = T / .55f; Angle = FMath::Lerp(-9.f, 1.f, A); return FMath::Lerp(2.6f, .94f, EaseOut(A)); }
		Angle = FMath::Lerp(1.f, 0.f, (T - .55f) / .45f);
		return T < .75f ? FMath::Lerp(.94f, 1.04f, (T - .55f) / .2f) : FMath::Lerp(1.04f, 1.f, (T - .75f) / .25f);
	}

	// ---------------------------------------------------------------- painting

	FPainter FPainter::Group(FVector2f At, FVector2f Size, float Scale, float Degrees, FVector2f Pivot) const
	{
		FPainter P = *this;
		P.Geo = Geo.MakeChild(Size, FSlateLayoutTransform(At), FSlateRenderTransform(Concatenate(FScale2f(Scale), FQuat2f(FMath::DegreesToRadians(Degrees)))), Pivot);
		return P;
	}

	static const FSlateBrush* Rounded(float Round, float Line, const FLinearColor& LineColor)
	{
		static TMap<uint64, TSharedPtr<FSlateRoundedBoxBrush>> All;
		const uint64 Id = uint64(FMath::RoundToInt(Round * 2)) | uint64(FMath::RoundToInt(Line * 4)) << 16 | uint64(LineColor.ToFColorSRGB().ToPackedARGB()) << 32;
		TSharedPtr<FSlateRoundedBoxBrush>& B = All.FindOrAdd(Id);
		if (!B) B = Line > 0.f ? MakeShared<FSlateRoundedBoxBrush>(FLinearColor::White, Round, LineColor, Line) : MakeShared<FSlateRoundedBoxBrush>(FLinearColor::White, Round);
		return B.Get();
	}

	void FPainter::Fill(FVector2f At, FVector2f Size, const FLinearColor& Color, float Round) const
	{
		if (Size.X <= 0.f || Size.Y <= 0.f) return;
		++Layer;
		if (At.IsZero() && Size == SheetSize && Round <= 0.f) { FillSame({ -SheetRim.Left, -SheetRim.Top }, Size + FVector2f(SheetRim.Left + SheetRim.Right, SheetRim.Top + SheetRim.Bottom), Color); return; }
		FillSame(At, Size, Color, Round);
	}

	void FPainter::FillSame(FVector2f At, FVector2f Size, const FLinearColor& Color, float Round) const
	{
		if (Size.X <= 0.f || Size.Y <= 0.f) return;
		FLinearColor C = Color; C.A *= Fade;
		const FSlateBrush* Brush = (bBatch && Round <= 0.f)
			? FCoreStyle::Get().GetBrush("WhiteBrush")
			: Rounded(FMath::Min(Round, FMath::Min(Size.X, Size.Y) * .5f), 0.f, Ink);
		FSlateDrawElement::MakeBox(Out, Layer, Geo.ToPaintGeometry(Size, FSlateLayoutTransform(At)), Brush, ESlateDrawEffect::None, C);
	}

	void FPainter::Outlined(FVector2f At, FVector2f Size, const FLinearColor& Color, float Round, float L, const FLinearColor& LineColor) const
	{
		Fill(At - FVector2f(L, L), Size + FVector2f(L, L) * 2.f, LineColor, Round + L);
		Fill(At, Size, Color, Round);
	}

	void FPainter::Plate(EPlate Kind, FVector2f At, FVector2f Size) const
	{
		static const TCHAR* Names[] = { TEXT("plate-navy"), TEXT("plate-navy-rivets"), TEXT("plate-red"), TEXT("plate-teal"), TEXT("plate-mustard"), TEXT("plate-cream"), TEXT("plate-off"), TEXT("plate-focus") };
		// The picture is cut into nine parts, so the corners never stretch: 26% on every side, drawn at half size like the design.
		// (Unreal's own Box brush sizes corners by what it thinks the texture measures, and gets that wrong for these.)
		// A strip much thinner than its piece of the picture would blur, so it takes only a sliver from the middle.
		static TSharedPtr<FSlateBrush> Parts[8][4][9];
		const bool bLow = Size.Y < 130.f, bSlim = Size.X < 130.f;
		TSharedPtr<FSlateBrush>* P = Parts[(int32)Kind][(bLow ? 1 : 0) + (bSlim ? 2 : 0)];
		constexpr float Cut = 0.26f;
		if (!P[0])
		{
			const FVector2f Origin = PictureStart(Names[(int32)Kind]), Span = FVector2f(1, 1) - Origin;
			const float U[4] = { 0.f, Cut, 1.f - Cut, 1.f };
			for (int32 i = 0; i < 9; ++i)
			{
				P[i] = MakeShared<FSlateBrush>(PictureToKeep(Names[(int32)Kind]));
				P[i]->DrawAs = ESlateBrushDrawType::Image;
				FVector2f A(U[i % 3], U[i / 3]), B(U[i % 3 + 1], U[i / 3 + 1]);
				if (bSlim && i % 3 == 1) { A.X = 0.495f; B.X = 0.505f; }
				if (bLow && i / 3 == 1) { A.Y = 0.495f; B.Y = 0.505f; }
				P[i]->SetUVRegion(FBox2f(Origin + A * Span, Origin + B * Span));
			}
		}
		const FVector2f Whole = PictureSize(Names[(int32)Kind]) * 0.5f, Corner = Whole * Cut;
		const FVector2f From = At - FVector2f(26, 26), Full = Size + FVector2f(52, 53);
		const float X[4] = { 0.f, Corner.X, Full.X - Corner.X, Full.X }, Y[4] = { 0.f, Corner.Y, Full.Y - Corner.Y, Full.Y };
		++Layer;
		for (int32 i = 0; i < 9; ++i)
		{
			const FVector2f A(X[i % 3], Y[i / 3]), B(X[i % 3 + 1], Y[i / 3 + 1]);
			if (B.X - A.X > 0.f && B.Y - A.Y > 0.f) FSlateDrawElement::MakeBox(Out, Layer, Geo.ToPaintGeometry(B - A, FSlateLayoutTransform(From + A)), P[i].Get(), ESlateDrawEffect::None, FLinearColor(1, 1, 1, Fade));
		}
	}

	void FPainter::FocusRing(FVector2f At, FVector2f Size, float Round, const FLinearColor& Color) const
	{
		for (const auto& [W, C] : { TPair<float, FLinearColor>(16.f, Ink), TPair<float, FLinearColor>(12.f, Color), TPair<float, FLinearColor>(4.f, Ink) })
			Fill(At - FVector2f(W, W), Size + FVector2f(W, W) * 2.f, C, Round + W);
	}

	void FPainter::Image(const FString& Name, FVector2f At, FVector2f Size, const FLinearColor& Tint, float Degrees) const
	{
		if (Name.IsEmpty()) return;
		FLinearColor C = Tint; C.A *= Fade;
		if (Degrees == 0.f) { FSlateDrawElement::MakeBox(Out, ++Layer, Geo.ToPaintGeometry(Size, FSlateLayoutTransform(At)), Picture(Name), ESlateDrawEffect::None, C); return; }
		const FGeometry G = Geo.MakeChild(Size, FSlateLayoutTransform(At), FSlateRenderTransform(FQuat2f(FMath::DegreesToRadians(Degrees))), FVector2f(.5f, .5f));
		FSlateDrawElement::MakeBox(Out, ++Layer, G.ToPaintGeometry(), Picture(Name), ESlateDrawEffect::None, C);
	}

	void FPainter::Piece(const FString& Name, FVector2f At, FVector2f Size, const FLinearColor& Tint, float Degrees) const
	{
		if (Name.IsEmpty()) return;
		const FVector2f Whole = PictureSize(Name), Inside = Whole - FVector2f(104, 104);
		if (Inside.X <= 4.f || Inside.Y <= 4.f) { Image(Name, At, Size, Tint, Degrees); return; }
		const FVector2f K = Size / Inside;
		Image(Name, At - K * 52.f, Whole * K, Tint, Degrees);
	}

	void FPainter::Standing(const FString& Name, FVector2f At, FVector2f Box, const FLinearColor& Tint) const
	{
		if (Name.IsEmpty()) return;
		const FVector2f S = PictureSize(Name);
		const float K = FMath::Min(Box.X / S.X, Box.Y / S.Y);
		Image(Name, FVector2f(At.X + (Box.X - S.X * K) * .5f, At.Y + Box.Y - S.Y * K), S * K, Tint);
	}

	float FPainter::Text(const FString& S, FVector2f At, EFont Face, float Px, const FLinearColor& Color, EAlign Align, float Outline, float ShadowDown) const
	{
		if (S.IsEmpty() || Px < 1.f) return 0.f;
		if (ShadowDown > 0.f) ++Layer;
		++Layer;
		return TextSame(S, At, Face, Px, Color, Align, Outline, ShadowDown);
	}

	float FPainter::TextSame(const FString& S, FVector2f At, EFont Face, float Px, const FLinearColor& Color, EAlign Align, float Outline, float ShadowDown) const
	{
		if (S.IsEmpty() || Px < 1.f) return 0.f;
		FSlateFontInfo F = Font(Face, Px, Outline);
		const FVector2f Size = Measure(S, F);
		if (Align == EAlign::Center) At.X -= Size.X * .5f; else if (Align == EAlign::Right) At.X -= Size.X;
		FLinearColor C = Color; C.A *= Fade;
		F.OutlineSettings.OutlineColor.A = C.A;
		if (ShadowDown > 0.f)
		{
			FLinearColor Dark = Ink; Dark.A = C.A;
			FSlateDrawElement::MakeText(Out, Layer - 1, Geo.ToPaintGeometry(Size, FSlateLayoutTransform(At + FVector2f(0, ShadowDown))), S, F, ESlateDrawEffect::None, Dark);
		}
		FSlateDrawElement::MakeText(Out, Layer, Geo.ToPaintGeometry(Size, FSlateLayoutTransform(At)), S, F, ESlateDrawEffect::None, C);
		return Size.X;
	}

	int32 LineCount(const FString& Text, float Width, const FSlateFontInfo& Font)
	{
		TArray<FString> Words;
		Text.ParseIntoArray(Words, TEXT(" "));
		FString Row;
		int32 Many = 0;
		for (const FString& Word : Words)
		{
			const FString Try = Row.IsEmpty() ? Word : Row + TEXT(" ") + Word;
			if (!Row.IsEmpty() && Measure(Try, Font).X > Width) { ++Many; Row = Word; } else Row = Try;
		}
		return Many + !Row.IsEmpty();
	}

	float FPainter::Wrapped(const FString& S, FVector2f At, float Width, EFont Face, float Px, const FLinearColor& Color, float LineHeight, EAlign Align) const
	{
		TArray<FString> Words;
		S.ParseIntoArray(Words, TEXT(" "));
		const FSlateFontInfo F = Font(Face, Px);
		FString Row;
		float Y = 0.f;
		const auto Put = [&] { Text(Row, FVector2f(At.X + (Align == EAlign::Center ? Width * .5f : 0.f), At.Y + Y), Face, Px, Color, Align); Y += Px * LineHeight; };
		for (const FString& W : Words)
		{
			const FString Try = Row.IsEmpty() ? W : Row + TEXT(" ") + W;
			if (!Row.IsEmpty() && Measure(Try, F).X > Width) { Put(); Row = W; } else Row = Try;
		}
		if (!Row.IsEmpty()) Put();
		return Y;
	}

	float FPainter::KeyWidth(FKeyName K, bool bPad, float Scale)
	{
		if (Fingers::Used()) return 0.f; // fingers have no keys
		if (bPad && K.Pad && FGameSettings::Style() == EPadStyle::PlayStation && FCString::Strlen(K.Pad) == 1 && FString(TEXT("ABXY")).Contains(K.Pad)) return 42.f * Scale;
		const FString S = bPad ? FGameSettings::PadLabel(K.Pad ? K.Pad : TEXT("")) : FString(K.Key ? K.Key : TEXT(""));
		return FMath::Max(Measure(S, Font(EFont::ExtraBold, 26.f)).X + (S.Len() > 1 ? 22.f : 0.f), 42.f) * Scale;
	}

	float FPainter::Key(FKeyName K, FVector2f At, float Scale) const
	{
		if (Fingers::Used()) return 0.f;
		const FString S = bPad ? FGameSettings::PadLabel(K.Pad ? K.Pad : TEXT("")) : FString(K.Key ? K.Key : TEXT(""));
		const float W = KeyWidth(K, bPad, Scale), H = 42.f * Scale;
		if (bPad && K.Pad && FGameSettings::Style() == EPadStyle::PlayStation && FCString::Strlen(K.Pad) == 1 && FString(TEXT("ABXY")).Contains(K.Pad))
		{
			const FVector2f Mid = At + FVector2f(W,H)*.5f;
			const auto Point = [&](float X, float Y) { return Mid + FVector2f(X,Y)*Scale; };
			Circle(Mid, 23.f*Scale, Ink, 2.f*Scale, Cream);
			const float Stroke = 4.f*Scale;
			if (S == TEXT("Circle")) Circle(Mid, 12*Scale, Ink, Stroke, Hex(0xFF897F));
			else if (S == TEXT("Triangle")) Line({ Point(0,-13), Point(13,10), Point(-13,10), Point(0,-13) }, Hex(0x60E4C3), Stroke);
			else if (S == TEXT("Square")) Line({ Point(-10,-10), Point(10,-10), Point(10,10), Point(-10,10), Point(-10,-10) }, Hex(0xFFA2D6), Stroke);
			else { Line({ Point(-10,-10), Point(10,10) }, Hex(0x78C6FF), Stroke); Line({ Point(10,-10), Point(-10,10) }, Hex(0x78C6FF), Stroke); }
			return W;
		}
		if (bPad && FGameSettings::Style() == EPadStyle::Positions && S.Len() == 1 && FString(TEXT("ABXY")).Contains(S))
		{
			// Where the button sits, right on every gamepad. These pictures have no empty space around them, so they go in whole.
			// On a dark disc like the letters, or the yellow dot would be gone on a yellow sign.
			Fill(At - FVector2f(3, 3), FVector2f(W + 6, H + 6), Ink, H);
			Image(TEXT("button-spot-") + S.ToLower(), At + FVector2f(2, 2) * Scale, FVector2f(W, H) - FVector2f(4, 4) * Scale);
			return W;
		}
		if (bPad)
		{
			const FLinearColor C = S == TEXT("A") ? Hex(0x7ED957) : S == TEXT("B") ? Hex(0xFF6A55) : S == TEXT("X") ? Hex(0x58B8FF) : S == TEXT("Y") ? Hex(0xFFD23F) : FLinearColor::White;
			Fill(At - FVector2f(3, 3), FVector2f(W + 6, H + 6), Ink, H);
			Fill(At, FVector2f(W, H), C, H);
			Fill(At + FVector2f(4, 4), FVector2f(W - 8, H - 8), Ink, H);
			Text(S, At + FVector2f(W * .5f, H * .5f - 16.f * Scale), EFont::ExtraBold, 26.f * Scale, C, EAlign::Center);
		}
		else
		{
			Fill(At + FVector2f(-3, 2), FVector2f(W + 6, H + 6), Ink, 12.f);
			Fill(At - FVector2f(3, 3), FVector2f(W + 6, H + 6), Ink, 12.f);
			Fill(At, FVector2f(W, H), Cream, 9.f);
			Text(S, At + FVector2f(W * .5f, H * .5f - 16.f * Scale), EFont::ExtraBold, 26.f * Scale, Ink, EAlign::Center);
		}
		return W;
	}

	void FPainter::Bar(FVector2f At, FVector2f Size, float Share, const FLinearColor& Color, float Round, bool bShine) const
	{
		Fill(At, Size, Ink, Round);
		const float W = Size.X * FMath::Clamp(Share, 0.f, 1.f);
		if (W < 2.f) return;
		Fill(At, FVector2f(W, Size.Y), Color, Round);
		if (bShine) Fill(At + FVector2f(3, 2), FVector2f(W - 6.f, FMath::Min(8.f, Size.Y * .3f)), FLinearColor(1, 1, 1, .25f), 3.f);
	}

	void FPainter::Hazard(FVector2f At, FVector2f Size) const
	{
		static TSharedPtr<FSlateBrush> B;
		if (!B) { B = MakeShared<FSlateBrush>(PictureToKeep(TEXT("hazard-stripes"))); B->Tiling = ESlateBrushTileType::Horizontal; B->ImageSize = FVector2f(432, 21); }
		FSlateDrawElement::MakeBox(Out, ++Layer, Geo.ToPaintGeometry(Size, FSlateLayoutTransform(At)), B.Get(), ESlateDrawEffect::None, FLinearColor(1, 1, 1, Fade));
	}

	void FPainter::Rope(float X, float Bottom) const { Piece(TEXT("rope"), FVector2f(X, Bottom - 300.f), FVector2f(18, 300)); }

	void FPainter::Line(TConstArrayView<FVector2f> Points, const FLinearColor& Color, float Thick) const
	{
		if (Points.Num() < 2) return;
		++Layer;
		LineSame(Points, Color, Thick);
	}

	void FPainter::LineSame(TConstArrayView<FVector2f> Points, const FLinearColor& Color, float Thick) const
	{
		if (Points.Num() < 2) return;
		FLinearColor C = Color; C.A *= Fade;
		FSlateDrawElement::MakeLines(Out, Layer, Geo.ToPaintGeometry(), TArray<FVector2f>(Points), ESlateDrawEffect::None, C, true, Thick * Thin);
	}

	void FPainter::Shape(TConstArrayView<FVector2f> Corners, const FLinearColor& Color) const
	{
		if (Corners.Num() < 3) return;
		const FSlateResourceHandle White = FSlateApplication::Get().GetRenderer()->GetResourceHandle(*FCoreStyle::Get().GetBrush("WhiteBrush"));
		const FSlateRenderTransform& T = Geo.GetAccumulatedRenderTransform();
		const FColor A = Color.CopyWithNewOpacity(Color.A * Fade).ToFColor(true);
		TArray<FSlateVertex> V; TArray<SlateIndex> I;
		for (const FVector2f& C : Corners) V.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(T, C, FVector2f(.5f, .5f), A));
		for (int32 k = 2; k < Corners.Num(); ++k) I.Append({ (SlateIndex)0, (SlateIndex)(k - 1), (SlateIndex)k });
		if (I.Num()) FSlateDrawElement::MakeCustomVerts(Out, ++Layer, White, V, I, nullptr, 0, 0);
	}

	void FPainter::Star(FVector2f Center, float Radius, const FLinearColor& Color, float Degrees) const
	{
		const FSlateResourceHandle White = FSlateApplication::Get().GetRenderer()->GetResourceHandle(*FCoreStyle::Get().GetBrush("WhiteBrush"));
		const FSlateRenderTransform& T = Geo.GetAccumulatedRenderTransform();
		// First the outline, then the star on top of it.
		for (int32 Pass = 0; Pass < 2; ++Pass)
		{
			FLinearColor C = Pass ? Color : Ink; C.A *= Fade * (Pass ? 1.f : Color.A);
			const FColor A = C.ToFColor(true);
			const float Out2 = Radius * (Pass ? 1.f : 1.24f), In = Out2 * .52f;
			TArray<FSlateVertex> V; TArray<SlateIndex> I;
			V.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(T, Center, FVector2f(.5f, .5f), A));
			for (int32 k = 0; k < 10; ++k)
			{
				const float Angle = FMath::DegreesToRadians(Degrees - 90.f + k * 36.f), Far = k % 2 ? In : Out2;
				V.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(T, Center + FVector2f(FMath::Cos(Angle), FMath::Sin(Angle)) * Far, FVector2f(.5f, .5f), A));
				I.Append({ (SlateIndex)0, (SlateIndex)(k + 1), (SlateIndex)((k + 1) % 10 + 1) });
			}
			FSlateDrawElement::MakeCustomVerts(Out, ++Layer, White, V, I, nullptr, 0, 0);
		}
	}

	void FPainter::Fan(FVector2f Center, float Radius, int32 Wedges, float Degrees, const FLinearColor& Color, float Rim) const
	{
		const FSlateResourceHandle White = FSlateApplication::Get().GetRenderer()->GetResourceHandle(*FCoreStyle::Get().GetBrush("WhiteBrush"));
		TArray<FSlateVertex> V; TArray<SlateIndex> I;
		const FSlateRenderTransform& T = Geo.GetAccumulatedRenderTransform();
		FLinearColor In = Color, Out2 = Color; In.A *= Fade; Out2.A *= Fade * Rim;
		const FColor A = In.QuantizeRound(), B = Out2.QuantizeRound(); // Slate wants linear colours in its corners
		const float Step = 2.f * PI / Wedges;
		for (int32 k = 0; k < Wedges; ++k)
		{
			const float From = FMath::DegreesToRadians(Degrees) + k * Step, To = From + Step * .5f;
			const SlateIndex N = V.Num();
			V.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(T, Center, FVector2f(.5f, .5f), A));
			V.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(T, Center + FVector2f(FMath::Cos(From), FMath::Sin(From)) * Radius, FVector2f(.5f, .5f), B));
			V.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(T, Center + FVector2f(FMath::Cos(To), FMath::Sin(To)) * Radius, FVector2f(.5f, .5f), B));
			I.Append({ N, (SlateIndex)(N + 1), (SlateIndex)(N + 2) });
		}
		FSlateDrawElement::MakeCustomVerts(Out, ++Layer, White, V, I, nullptr, 0, 0);
	}

	void FPainter::Circle(FVector2f Center, float R, const FLinearColor& Color, float L, const FLinearColor& LineColor) const
	{
		if (L > 0.f) Fill(Center - FVector2f(R + L, R + L), FVector2f(R + L, R + L) * 2.f, LineColor, R + L);
		Fill(Center - FVector2f(R, R), FVector2f(R, R) * 2.f, Color, R);
	}

	void FPainter::Discs(TConstArrayView<FVector3f> Circles, const FLinearColor& Color, float L, const FLinearColor& LineColor, int32 Sides) const
	{
		if (Circles.IsEmpty()) return;
		if (!bBatch)
		{
			for (const FVector3f& D : Circles) Circle({ D.X, D.Y }, D.Z, Color, L, LineColor);
			return;
		}
		Sides = FMath::Clamp(Sides, 8, 32);
		const FSlateResourceHandle White = FSlateApplication::Get().GetRenderer()->GetResourceHandle(*FCoreStyle::Get().GetBrush("WhiteBrush"));
		const FSlateRenderTransform& T = Geo.GetAccumulatedRenderTransform();
		const int32 Passes = L > 0.f ? 2 : 1;
		TArray<FSlateVertex> V; TArray<SlateIndex> I;
		V.Reserve(Circles.Num() * Passes * (Sides + 1));
		I.Reserve(Circles.Num() * Passes * Sides * 3);
		TArray<FVector2f, TInlineAllocator<32>> Unit;
		Unit.SetNumUninitialized(Sides);
		const float Step = 2.f * PI / Sides;
		for (int32 k = 0; k < Sides; ++k) Unit[k] = FVector2f(FMath::Cos(k * Step), FMath::Sin(k * Step));
		const auto Emit = [&](float Extra, const FLinearColor& Col)
		{
			const FColor A = Col.CopyWithNewOpacity(Col.A * Fade).ToFColor(true);
			for (const FVector3f& D : Circles)
			{
				const float R = D.Z + Extra;
				if (R <= 0.f) continue;
				const FVector2f C(D.X, D.Y);
				const SlateIndex Base = (SlateIndex)V.Num();
				V.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(T, C, FVector2f(.5f, .5f), A));
				for (int32 k = 0; k < Sides; ++k) V.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(T, C + Unit[k] * R, FVector2f(.5f, .5f), A));
				for (int32 k = 0; k < Sides; ++k) I.Append({ Base, (SlateIndex)(Base + 1 + k), (SlateIndex)(Base + 1 + (k + 1) % Sides) });
			}
		};
		if (L > 0.f) Emit(L, LineColor);
		Emit(0.f, Color);
		if (I.Num()) FSlateDrawElement::MakeCustomVerts(Out, ++Layer, White, V, I, nullptr, 0, 0);
	}

	void FPainter::EdgeGlow(FVector2f Size, float Depth, const FLinearColor& Color) const
	{
		if (Size.X <= 0.f || Size.Y <= 0.f || Depth <= 0.f) return;
		const FSlateResourceHandle White = FSlateApplication::Get().GetRenderer()->GetResourceHandle(*FCoreStyle::Get().GetBrush("WhiteBrush"));
		const FSlateRenderTransform& T = Geo.GetAccumulatedRenderTransform();
		const float OuterA = FMath::Clamp(1.f - FMath::Pow(1.f - FMath::Clamp(Color.A * 0.5f, 0.f, 0.9f), 3.6f), 0.f, 0.92f) * Fade;
		const FColor OutC = Color.CopyWithNewOpacity(OuterA).ToFColor(true);
		const FColor InC = Color.CopyWithNewOpacity(0.f).ToFColor(true);
		const float D = FMath::Min3(Depth, Size.X * .5f, Size.Y * .5f);
		const FVector2f P[8] = {
			{ 0.f, 0.f }, { Size.X, 0.f }, { Size.X, Size.Y }, { 0.f, Size.Y },
			{ D, D }, { Size.X - D, D }, { Size.X - D, Size.Y - D }, { D, Size.Y - D }
		};
		TArray<FSlateVertex> V; V.Reserve(8);
		for (int32 i = 0; i < 8; ++i) V.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(T, P[i], FVector2f(.5f, .5f), i < 4 ? OutC : InC));
		static const SlateIndex Idx[] = {
			0, 1, 5,  0, 5, 4,
			1, 2, 6,  1, 6, 5,
			2, 3, 7,  2, 7, 6,
			3, 0, 4,  3, 4, 7
		};
		TArray<SlateIndex> I(Idx, UE_ARRAY_COUNT(Idx));
		FSlateDrawElement::MakeCustomVerts(Out, ++Layer, White, V, I, nullptr, 0, 0);
	}

	// ---------------------------------------------------------------- the duck

	void FSpots::End()
	{
		All = MoveTemp(Next);
		if (All.Num() && !Get()) Current = All[0].Id;
	}

	void FSpots::Step(FVector2f D)
	{
		const FSpot* From = Get();
		if (!From) { if (All.Num()) Current = All[0].Id; return; }
		const FVector2f A = From->Middle();
		const FVector2f A0 = From->Virtual.IsSet() ? A : From->At;
		const FVector2f A1 = From->Virtual.IsSet() ? A : From->At + From->Size;
		float Best = TNumericLimits<float>::Max();
		FName To = Current;
		for (const FSpot& S : All)
		{
			if (S.Id == Current) continue;
			const FVector2f B = S.Middle(), V = B - A;
			const float Along = V.X * D.X + V.Y * D.Y, Aside = FMath::Abs(V.X * D.Y) + FMath::Abs(V.Y * D.X);
			if (Along <= 4.f) continue;
			// Measure edge-to-edge continuously, so a wide button stepping to a narrower aligned neighbor
			// never skips past it, and slightly overlapping boxes never hit a scoring cliff at EdgeAlong == -4.
			// For Virtual point spots (A0 == A1 == A, B0 == B1 == B), EdgeAlong == Along > 4 and Gap == Aside,
			// which reduces to the exact original Along + Aside * 2.6f.
			const FVector2f B0 = S.Virtual.IsSet() ? B : S.At;
			const FVector2f B1 = S.Virtual.IsSet() ? B : S.At + S.Size;
			const float EdgeAlong = FMath::Abs(D.X) > FMath::Abs(D.Y)
				? (D.X > 0.f ? B0.X - A1.X : A0.X - B1.X)
				: (D.Y > 0.f ? B0.Y - A1.Y : A0.Y - B1.Y);
			const float Gap = FMath::Abs(D.X) > FMath::Abs(D.Y)
				? FMath::Max(0.f, FMath::Max(A0.Y, B0.Y) - FMath::Min(A1.Y, B1.Y))
				: FMath::Max(0.f, FMath::Max(A0.X, B0.X) - FMath::Min(A1.X, B1.X));
			const float Score = FMath::Abs(EdgeAlong) + Gap * 2.35f + Aside * .25f;
			if (Score < Best) { Best = Score; To = S.Id; }
		}
		Current = To;
	}

	bool FSpots::Hover(FVector2f P)
	{
		// The last one drawn is on top.
		for (int32 i = All.Num() - 1; i >= 0; --i)
		{
			const FSpot& S = All[i];
			if (P.X < S.At.X || P.Y < S.At.Y || P.X > S.At.X + S.Size.X || P.Y > S.At.Y + S.Size.Y) continue;
			Current = S.Id;
			return true;
		}
		if (!Fingers::Used()) return false;
		// A finger that lands just beside something means it.
		float Best = 26.f; const FSpot* Near = nullptr;
		for (const FSpot& S : All)
		{
			const FVector2f In(FMath::Clamp(P.X, S.At.X, S.At.X + S.Size.X), FMath::Clamp(P.Y, S.At.Y, S.At.Y + S.Size.Y));
			if (const float D = FVector2f::Distance(In, P); D < Best) { Best = D; Near = &S; }
		}
		if (Near) Current = Near->Id;
		return Near != nullptr;
	}

	void FSpots::Act()
	{
		if (const FSpot* S = Get()) if (const TFunction<void()> Do = S->Act) Do(); // a copy, since acting may change the screen
	}

	void FSpots::DrawDuck(const FPainter& P, float Dt, double Time)
	{
		const FSpot* S = Get();
		if (!S || S->bNoDuck) return;
		const FVector2f Want = S->DuckAt.IsSet() ? S->At + S->DuckAt.GetValue() : FVector2f(S->At.X + S->Size.X * S->Perch - 37.f, S->At.Y - 63.f);
		if (FVector2f::Distance(Want, Duck) > 2500.f) { Duck = Want; DuckBig = S->DuckSize; }
		const float Step = 1.f - FMath::Exp(-22.f * Dt);
		Duck += (Want - Duck) * Step;
		DuckBig += (S->DuckSize - DuckBig) * Step;
		const FVector2f Body = FVector2f(74, 69) * DuckBig;
		const float Bob = FMath::Sin(Time * 5.7);
		P.Group(Duck + FVector2f(0, (-3.f - 3.f * Bob) * DuckBig), Body, 1.f, -2.5f - 2.5f * Bob).Image(TEXT("duck"), FVector2f::ZeroVector, Body);
	}
}
