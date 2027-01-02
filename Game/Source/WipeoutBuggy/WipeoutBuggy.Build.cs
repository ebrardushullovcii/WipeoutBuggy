using System.Collections.Generic;
using System.IO;
using EpicGames.Core;
using UnrealBuildTool;

public class WipeoutBuggy : ModuleRules
{
	public WipeoutBuggy(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.NoSharedPCHs; // the shared one brings the whole editor along
		PrivatePCHHeaderFile = "WipeoutBuggyPCH.h";
		PrivateIncludePaths.Add(ModuleDirectory);
		if (Target.Platform == UnrealTargetPlatform.Win64) PublicSystemLibraries.AddRange(new[] { "dinput8.lib", "dxguid.lib", "hid.lib" });
		if (Target.Platform == UnrealTargetPlatform.IOS) PublicFrameworks.AddRange(new[] { "UIKit", "CoreHaptics", "AVFoundation", "GameController" }); // Phone.cpp, PhoneApp.cpp, PhoneCores.cpp, PhoneDisplay.cpp
		if (Target.bBuildEditor) PrivateDependencyModuleNames.AddRange(new[] { "MeshReductionInterface", "SkeletalMeshDescription", "AnimationCore", "TargetPlatform" }); // TowerSkinTools, LighterTools, PhoneMeshes
		bUseUnity = false; // small pieces: less memory each, and only what changed is compiled again
		PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput", "PhysicsCore", "Chaos" });
		PrivateDependencyModuleNames.AddRange(new[] { "ProceduralMeshComponent", "ApplicationCore", "AssetRegistry", "Slate", "SlateCore", "AudioMixer", "Json", "Sockets", "RenderCore", "RHI", "MeshDescription", "StaticMeshDescription" });
		Epic();

		// The stores, see docs/store-features.md. Without an app number the game is built without Steam, and everything still works.
		int SteamAppId = 0;
		ConfigCache.ReadHierarchy(ConfigHierarchyType.Game, Target.ProjectFile?.Directory, Target.Platform).GetInt32("Stores", "SteamAppId", out SteamAppId);
		bool bSteam = SteamAppId > 0 && Target.Platform == UnrealTargetPlatform.Win64 && !Target.bBuildEditor;
		PrivateDefinitions.Add("WB_STEAM=" + (bSteam ? 1 : 0));
		if (bSteam) AddEngineThirdPartyPrivateStaticDependencies(Target, "Steamworks");
		if (Target.Platform == UnrealTargetPlatform.IOS) PublicFrameworks.Add("GameKit");
	}

	/**
	 * Races over the internet with Epic Online Services, see RaceEpicLink.h. Only if the file Game/Online/epic.txt is there, with the game's keys from Epic's developer portal:
	 *   Product=...  Sandbox=...  Deployment=...  Client=...  Secret=...    each on a line of its own
	 * Git ignores that folder, because this repo is public. Without the file the game builds as before and races at home.
	 * It also needs the plugin EOSShared in WipeoutBuggy.uproject.
	 */
	private void Epic()
	{
		string Keys = Path.GetFullPath(Path.Combine(ModuleDirectory, "..", "..", "Online", "epic.txt"));
		ExternalDependencies.Add(Keys);
		if (!File.Exists(Keys)) return;
		Dictionary<string, string> Has = new Dictionary<string, string>();
		foreach (string Line in File.ReadAllLines(Keys))
		{
			int At = Line.IndexOf('=');
			if (At > 0) Has[Line.Substring(0, At).Trim()] = Line.Substring(At + 1).Trim();
		}
		foreach (string Name in new[] { "Product", "Sandbox", "Deployment", "Client", "Secret" })
		{
			if (!Has.ContainsKey(Name)) throw new BuildException("Game/Online/epic.txt has no line for " + Name);
			PrivateDefinitions.Add("WB_EPIC_" + Name.ToUpperInvariant() + "=\"" + Has[Name] + "\"");
		}
		PrivateDefinitions.Add("WB_EPIC=1");
		PrivateDependencyModuleNames.AddRange(new[] { "EOSSDK", "EOSShared" });
	}
}
