using UnrealBuildTool;
public class WrongCaliber : ModuleRules
{
	public WrongCaliber(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		CppStandard = CppStandardVersion.Cpp20;
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "InputCore" });
		PrivateDependencyModuleNames.AddRange(new string[] { "Slate", "SlateCore", "ProceduralMeshComponent", "Json", "RenderCore", "RHI" });
		PublicIncludePaths.Add(ModuleDirectory);
	}
}
