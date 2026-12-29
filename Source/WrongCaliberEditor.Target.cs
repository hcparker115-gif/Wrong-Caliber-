using UnrealBuildTool;
public class WrongCaliberEditorTarget : TargetRules
{
	public WrongCaliberEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("WrongCaliber");
	}
}
