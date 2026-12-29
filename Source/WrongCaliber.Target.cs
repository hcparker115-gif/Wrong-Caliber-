using UnrealBuildTool;
public class WrongCaliberTarget : TargetRules
{
	public WrongCaliberTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("WrongCaliber");
	}
}
