using System.IO;
using UnrealBuildTool;

public class WildPicture : ModuleRules
{
	public WildPicture(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.NoPCHs;
		bUseUnity = false;
		PrivateDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "ApplicationCore", "Slate", "SlateCore", "RenderCore", "RHI", "Renderer", "Projects", "ImageCore" });
		// Only for the list of pictures the phone's renderer hands to a view extension (FMobilePostProcessingInputs)
		// and ISpatialUpscaler (PostProcess/PostProcessUpscale.h) for the single-pass mobile spatial upscaler.
		PrivateIncludePaths.Add(ModuleDirectory);
		PrivateIncludePaths.Add(Path.Combine(EngineDirectory, "Source/Runtime/Renderer/Internal"));
		PrivateIncludePaths.Add(Path.Combine(EngineDirectory, "Source/Runtime/Renderer/Private"));
	}
}
