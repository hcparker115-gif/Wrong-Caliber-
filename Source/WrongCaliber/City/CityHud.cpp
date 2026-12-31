#include "City/CityHud.h"
#include "City/CityMap.h"
#include "City/CityMenu.h"
#include "City/CityMobs.h"
#include "City/CityMode.h"
#include "City/CityPlayer.h"
#include "City/CityRigs.h"
#include "Game/WCFx.h"
#include "Game/WCPlayer.h"
#include "Camera/CameraComponent.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/GameUserSettings.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/CommandLine.h"
#include "Rendering/DrawElements.h"
#include "Rendering/SlateRenderer.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Input/SSlider.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SDPIScaler.h"
#include "Widgets/Layout/SScaleBox.h"
#include "Widgets/Layout/SSpacer.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"
using namespace wc;

namespace CityUi
{
	const FLinearColor Paper(.83f, .77f, .66f), Dim(.44f, .49f, .50f), Ink(.0085f, .0125f, .0143f, .90f), InkSolid(.0085f, .0125f, .0143f, .97f), Focus(.91f, .56f, .11f), Fault(1.f, .245f, .165f), Green(.40f, .74f, .32f), Faint(.10f, .115f, .12f, 1), Blue(.35f, .62f, 1.f);
	FSlateFontInfo Font(int32 Size, bool bBold = false) { return FCoreStyle::GetDefaultFontStyle(bBold ? "Bold" : "Regular", Size); }
	const FSlateBrush* White() { return FCoreStyle::Get().GetBrush("WhiteBrush"); }
	FString N(double V) { return FText::AsNumber(int64(V)).ToString(); }
	FText T(const FString& S) { return FText::FromString(S); }
	TSharedRef<STextBlock> Label(const FString& S, int32 Size, bool bBold, const FLinearColor& C) { return SNew(STextBlock).Text(T(S)).Font(Font(Size, bBold)).ColorAndOpacity(C).AutoWrapText(true); }
}
using namespace CityUi;

AWCCityPlayer* SWCCityHud::Player() const { return GM.IsValid() ? GM->Player() : nullptr; }
void SWCCityHud::Construct(const FArguments& A)
{
	GM = A._Game; SetVisibility(EVisibility::SelfHitTestInvisible);
	ChildSlot[SNew(SWCCityMenu).Game(GM)];
}
TSharedRef<SWidget> SWCCityHud::Button(TFunction<FString()> Text, TFunction<void()> Do, TFunction<bool()> Can, float Width, TFunction<FString()> Sub)
{
	TSharedPtr<SButton> B; auto Ok = [Can] { return !Can || Can(); }; TSharedRef<SVerticalBox> V = SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight()[SNew(STextBlock).Text_Lambda([Text] { return T(Text()); }).Font(Font(15, true)).ColorAndOpacity_Lambda([Ok] { return FSlateColor(Ok() ? Paper : Dim); })];
	if (Sub) V->AddSlot().AutoHeight().Padding(0, 2, 0, 0)[SNew(STextBlock).Text_Lambda([Sub] { return T(Sub()); }).Font(Font(10)).AutoWrapText(true).ColorAndOpacity(Dim)];
	SAssignNew(B, SButton).ButtonStyle(FCoreStyle::Get(), "NoBorder").ContentPadding(0).IsFocusable(false).OnClicked_Lambda([Do, Ok, this] { if (Ok()) { if (GM.IsValid() && GM->Fx) GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .16f); Do(); } return FReply::Handled(); }); TWeakPtr<SButton> W = B;
	B->SetContent(SNew(SHorizontalBox) + SHorizontalBox::Slot().AutoWidth()[SNew(SBorder).BorderImage(White()).Padding(FMargin(2, 0)).BorderBackgroundColor_Lambda([W, Ok] { return FSlateColor(W.IsValid() && W.Pin()->IsHovered() && Ok() ? Focus : Faint); })[SNew(SSpacer).Size(FVector2D(2, 46))]]
		+ SHorizontalBox::Slot().FillWidth(1)[SNew(SBorder).BorderImage(White()).Padding(FMargin(16, 11)).VAlign(VAlign_Center).BorderBackgroundColor_Lambda([W, Ok] { return FSlateColor(W.IsValid() && W.Pin()->IsHovered() && Ok() ? FLinearColor(.075f, .078f, .072f, .98f) : FLinearColor(.022f, .028f, .031f, .94f)); })[V]]); return SNew(SBox).WidthOverride(Width).Padding(FMargin(0, 3))[B.ToSharedRef()];
}
TSharedRef<SWidget> SWCCityHud::TitlePanel()
{
	return SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(.0085f, .0125f, .0143f, .80f)).Padding(FMargin(76, 0, 60, 0)).VAlign(VAlign_Center)[SNew(SBox).WidthOverride(430)[SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()[Label(TEXT("WRONG\nCALIBER"), 62, true, Paper)] + SVerticalBox::Slot().AutoHeight().Padding(2, 10, 0, 0)[SNew(SBox).WidthOverride(120).HeightOverride(4).HAlign(HAlign_Left)[SNew(SBorder).BorderImage(White()).BorderBackgroundColor(Focus)[SNew(SSpacer).Size(FVector2D(120, 4))]]]
		+ SVerticalBox::Slot().AutoHeight().Padding(2, 14, 0, 0)[Label(TEXT("MOVING CITY / PROOF OF CONCEPT"), 13, true, Dim)] + SVerticalBox::Slot().AutoHeight().Padding(2, 4, 0, 40)[Label(TEXT("Population: you."), 13, false, Dim)]
		+ SVerticalBox::Slot().AutoHeight()[Button([] { return FString(TEXT("Start the city")); }, [this] { GM->OpenPage(ECityPage::Pick); })] + SVerticalBox::Slot().AutoHeight()[Button([] { return FString(TEXT("Settings")); }, [this] { GM->OpenPage(ECityPage::Settings); })]
		+ SVerticalBox::Slot().AutoHeight()[Button([] { return FString(TEXT("Quit")); }, [this] { UKismetSystemLibrary::QuitGame(GM.Get(), nullptr, EQuitPreference::Quit, false); })]]];
}
TSharedRef<SWidget> SWCCityHud::PickPanel()
{
	static const TCHAR* Name[] = {TEXT("5.56"), TEXT("9 mm"), TEXT("12 GA SLUG")}; static const TCHAR* What[] = {TEXT("Surplus rifle, two long turrets"), TEXT("Service pistol, two fast turrets"), TEXT("Break-action, two blunt turrets")}; static const TCHAR* Line[] = {TEXT("Reach the far end of the street. Save the walk."), TEXT("Less noise. More paperwork per magazine."), TEXT("Best served in a straight line.")}; TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox);
	for (int32 k = 0; k < 3; ++k)
	{
		TSharedPtr<SButton> B; const FLinearColor C = WCA::RoundColor(Round(k)); auto Hot = [this, k] { return GM.IsValid() && GM->PickHover == k; };
		SAssignNew(B, SButton).ButtonStyle(FCoreStyle::Get(), "NoBorder").ContentPadding(0).IsFocusable(false).OnHovered_Lambda([this, k] { if (GM.IsValid()) GM->PickHover = k; }).OnClicked_Lambda([this, k] { if (GM.IsValid()) { GM->Pick(k); GM->Resume(); } return FReply::Handled(); })
		[SNew(SBorder).BorderImage(White()).Padding(0).BorderBackgroundColor_Lambda([Hot] { return FSlateColor(Hot() ? FLinearColor(.055f, .058f, .054f, .97f) : Ink); })[SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight()[SNew(SBorder).BorderImage(White()).BorderBackgroundColor_Lambda([Hot, C] { return FSlateColor(Hot() ? C : C * .35f); })[SNew(SSpacer).Size(FVector2D(10, 5))]]
			+ SVerticalBox::Slot().AutoHeight().Padding(20, 14, 20, 0)[Label(Name[k], 28, true, Paper)] + SVerticalBox::Slot().AutoHeight().Padding(20, 2, 20, 0)[Label(What[k], 13, true, C * .75f + FLinearColor(.1f, .1f, .1f))] + SVerticalBox::Slot().AutoHeight().Padding(20, 10, 20, 20)[Label(Line[k], 12, false, Paper)]]]; Row->AddSlot().AutoWidth().Padding(9, 0)[SNew(SBox).WidthOverride(330)[B.ToSharedRef()]];
	}
	return SNew(SOverlay).Visibility(EVisibility::SelfHitTestInvisible) + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Top).Padding(0, 54, 0, 0)[SNew(SBorder).BorderImage(White()).BorderBackgroundColor(Ink).Padding(FMargin(34, 16))[SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[SNew(STextBlock).Text(T(TEXT("SELECT STANDARD ISSUE"))).Font(Font(28, true)).ColorAndOpacity(Paper)] + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0, 4, 0, 0)[SNew(STextBlock).Text(T(TEXT("The road is made of all three. You are only issued one."))).Font(Font(13)).ColorAndOpacity(Dim)]]]
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0, 0, 0, 60)[Row];
}
TSharedRef<SWidget> SWCCityHud::ShopPanel()
{
	static const TCHAR* Heads[] = {TEXT("THE CITY"), TEXT("TURRETS"), TEXT("THE DECK"), TEXT("SALVAGED PARTS")}; TSharedRef<SHorizontalBox> Cols = SNew(SHorizontalBox);
	for (int32 c = 0; c < 4; ++c)
	{
		TSharedRef<SVerticalBox> V = SNew(SVerticalBox); V->AddSlot().AutoHeight().Padding(4, 0, 4, 10)[Label(Heads[c], 13, true, Focus)];
		if (c == 3) V->AddSlot().AutoHeight().Padding(4, 0, 4, 10)[SNew(SBox).WidthOverride(300).Visibility_Lambda([this] { return GM.IsValid() && GM->City && !GM->City->Found ? EVisibility::Visible : EVisibility::Collapsed; })[Label(TEXT("Nothing yet. Bring a crate of parts home in the truck and the bench can copy it."), 11, false, Dim * 1.25f)]];
		for (int32 i = 0; i < GM->City->Shop.Num(); ++i)
		{
			if (GM->City->Shop[i].Column != c) continue; auto Item = [this, i]() -> const FCityShopItem* { return GM.IsValid() && GM->City && GM->City->Shop.IsValidIndex(i) ? &GM->City->Shop[i] : nullptr; }; auto Can = [Item] { auto* S = Item(); return S && S->Can(); };
			TSharedPtr<SButton> B; SAssignNew(B, SButton).ButtonStyle(FCoreStyle::Get(), "NoBorder").ContentPadding(0).IsFocusable(false).OnClicked_Lambda([this, i] { if (GM.IsValid() && GM->City->Buy(i)) if (auto* P = Player()) P->ListKit(); return FReply::Handled(); }); TWeakPtr<SButton> W = B;
			B->SetContent(SNew(SHorizontalBox) + SHorizontalBox::Slot().AutoWidth()[SNew(SBorder).BorderImage(White()).Padding(0).BorderBackgroundColor_Lambda([Can] { return FSlateColor(Can() ? Green : Faint); })[SNew(SSpacer).Size(FVector2D(3, 10))]]
				+ SHorizontalBox::Slot().FillWidth(1)[SNew(SBorder).BorderImage(White()).Padding(FMargin(11, 8)).BorderBackgroundColor_Lambda([W, Can] { return FSlateColor(Can() ? W.IsValid() && W.Pin()->IsHovered() ? FLinearColor(.095f, .10f, .085f, 1) : FLinearColor(.055f, .060f, .055f, 1) : FLinearColor(.020f, .025f, .028f, 1)); })[SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().FillWidth(1)[SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight()[SNew(STextBlock).Font(Font(14, true)).AutoWrapText(true).Text_Lambda([Item] { auto* S = Item(); return S ? T(S->Name()) : FText(); }).ColorAndOpacity_Lambda([Can] { return FSlateColor(Can() ? Paper : Dim); })] + SVerticalBox::Slot().AutoHeight()[SNew(STextBlock).Font(Font(11)).AutoWrapText(true).ColorAndOpacity(Dim * 1.25f).Text_Lambda([Item] { auto* S = Item(); return S ? T(S->Note()) : FText(); })]]
					+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(8, 0, 0, 0)[SNew(STextBlock).Font(Font(14, true)).Text_Lambda([Item] { auto* S = Item(); return S ? T(S->Price()) : FText(); }).ColorAndOpacity_Lambda([Can] { return FSlateColor(Can() ? Green : Dim); })]]]);
			V->AddSlot().AutoHeight().Padding(0, 0, 0, 5)[SNew(SBox).WidthOverride(320).Visibility_Lambda([Item] { auto* S = Item(); return S && S->Shown() ? EVisibility::Visible : EVisibility::Collapsed; })[B.ToSharedRef()]];
		}
		Cols->AddSlot().AutoWidth().Padding(8, 0)[V];
	}
	return SNew(SBorder).BorderImage(White()).BorderBackgroundColor(InkSolid).Padding(26)[SNew(SScaleBox).Stretch(EStretch::ScaleToFit).StretchDirection(EStretchDirection::DownOnly)[SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().Padding(8, 0, 8, 16)[SNew(SHorizontalBox) + SHorizontalBox::Slot().FillWidth(1)[SNew(STextBlock).Text(T(TEXT("REQUISITIONS"))).Font(Font(24, true)).ColorAndOpacity(Paper)] + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(STextBlock).Font(Font(18, true)).ColorAndOpacity(Green).Text_Lambda([this] { return GM.IsValid() && GM->City ? T(TEXT("$") + N(GM->City->Money)) : FText(); })] + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(26, 0, 0, 0)[SNew(STextBlock).Font(Font(18, true)).ColorAndOpacity(Focus).Text_Lambda([this] { return GM.IsValid() && GM->City ? T(N(GM->City->Xp) + TEXT(" XP")) : FText(); })]]
		+ SVerticalBox::Slot().AutoHeight()[Cols] + SVerticalBox::Slot().AutoHeight().Padding(8, 12, 8, 0)[Label(TEXT("Sorting earns XP. Visitors and couriers pay cash. Turrets, panels and hoppers go into your kit: press [B] to place them.     [Tab] Close"), 11, false, Dim)]]];
}
TSharedRef<SWidget> SWCCityHud::PausePanel()
{
	return SNew(SBorder).BorderImage(White()).BorderBackgroundColor(Ink).Padding(FMargin(76, 0, 60, 0)).VAlign(VAlign_Center)[SNew(SBox).WidthOverride(360)[SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight()[Label(TEXT("ON BREAK"), 38, true, Paper)] + SVerticalBox::Slot().AutoHeight().Padding(2, 4, 0, 26)[Label(TEXT("The city is holding its breath. This demo does not save."), 13, false, Dim)]
		+ SVerticalBox::Slot().AutoHeight()[Button([] { return FString(TEXT("Resume")); }, [this] { GM->Resume(); })] + SVerticalBox::Slot().AutoHeight()[Button([] { return FString(TEXT("Settings")); }, [this] { GM->OpenPage(ECityPage::Settings); })] + SVerticalBox::Slot().AutoHeight()[Button([] { return FString(TEXT("Start again")); }, [this] { GM->Restart(); })] + SVerticalBox::Slot().AutoHeight()[Button([] { return FString(TEXT("Quit")); }, [this] { UKismetSystemLibrary::QuitGame(GM.Get(), nullptr, EQuitPreference::Quit, false); })]]];
}
TSharedRef<SWidget> SWCCityHud::SettingsPanel()
{
	auto Head = [](const TCHAR* S) { return SNew(SBox).Padding(FMargin(0, 16, 0, 4))[Label(S, 12, true, Focus)]; }; auto Slide = [](const TCHAR* Name, float Start, TFunction<void(float)> Set, TFunction<FString()> Show) -> TSharedRef<SWidget> { return SNew(SHorizontalBox) + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SBox).WidthOverride(150)[Label(Name, 13, false, Paper)]] + SHorizontalBox::Slot().FillWidth(1).Padding(0, 11).VAlign(VAlign_Center)[SNew(SSlider).IsFocusable(false).Value(Start).SliderBarColor(Dim).SliderHandleColor(Focus).OnValueChanged_Lambda([Set](float V) { Set(V); })] + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SBox).WidthOverride(64).HAlign(HAlign_Right)[SNew(STextBlock).Font(Font(13, true)).ColorAndOpacity(Paper).Text_Lambda([Show] { return T(Show()); })]]; };
	auto Keep = [](const TCHAR* K, float V) { GConfig->SetFloat(TEXT("WrongCaliber"), K, V, GGameUserSettingsIni); }; auto Us = [] { return UGameUserSettings::GetGameUserSettings(); }; float Sens = 1, FovV = 85; GConfig->GetFloat(TEXT("WrongCaliber"), TEXT("MouseSpeed"), Sens, GGameUserSettingsIni); GConfig->GetFloat(TEXT("WrongCaliber"), TEXT("Fov"), FovV, GGameUserSettingsIni);
	return SNew(SBorder).BorderImage(White()).BorderBackgroundColor(InkSolid).Padding(FMargin(76, 0, 60, 0)).VAlign(VAlign_Center)[SNew(SBox).WidthOverride(500)[SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight()[Label(TEXT("SETTINGS"), 38, true, Paper)] + SVerticalBox::Slot().AutoHeight()[Head(TEXT("DISPLAY"))]
		+ SVerticalBox::Slot().AutoHeight()[Button([Us] { static const TCHAR* Q[] = {TEXT("Low"), TEXT("Medium"), TEXT("High"), TEXT("Epic"), TEXT("Cinematic")}; return FString(TEXT("Quality: ")) + Q[FMath::Clamp(Us()->GetShadowQuality(), 0, 4)]; }, [Us] { auto* S = Us(); const float Res = S->GetResolutionScaleNormalized(); S->SetOverallScalabilityLevel((FMath::Clamp(S->GetShadowQuality(), 0, 3) + 1) % 4); S->SetResolutionScaleNormalized(Res); S->ApplySettings(false); }, {}, 500)]
		+ SVerticalBox::Slot().AutoHeight()[Button([Us] { return FString(TEXT("Window: ")) + (Us()->GetFullscreenMode() == EWindowMode::Windowed ? TEXT("Windowed") : TEXT("Full screen")); }, [Us] { auto* S = Us(); const bool bWin = S->GetFullscreenMode() == EWindowMode::Windowed; S->SetFullscreenMode(bWin ? EWindowMode::WindowedFullscreen : EWindowMode::Windowed); S->SetScreenResolution(bWin ? S->GetDesktopResolution() : FIntPoint(1600, 900)); S->ApplySettings(false); }, {}, 500)]
		+ SVerticalBox::Slot().AutoHeight()[Button([Us] { return FString(TEXT("Vertical sync: ")) + (Us()->IsVSyncEnabled() ? TEXT("On") : TEXT("Off")); }, [Us] { auto* S = Us(); S->SetVSyncEnabled(!S->IsVSyncEnabled()); S->ApplySettings(false); }, {}, 500)]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 8, 0, 0)[Slide(TEXT("Field of view"), (FovV - 70) / 40, [Keep](float V) { AWCPlayer::Fov = 70 + FMath::RoundToFloat(V * 40); Keep(TEXT("Fov"), AWCPlayer::Fov); }, [] { return FString::Printf(TEXT("%.0f"), AWCPlayer::Fov); })] + SVerticalBox::Slot().AutoHeight()[Head(TEXT("SOUND"))]
		+ SVerticalBox::Slot().AutoHeight()[Slide(TEXT("Volume"), AWCFx::MasterVolume, [Keep](float V) { AWCFx::MasterVolume = V; Keep(TEXT("Volume"), V); }, [] { return FString::Printf(TEXT("%.0f%%"), AWCFx::MasterVolume * 100); })] + SVerticalBox::Slot().AutoHeight()[Head(TEXT("CONTROLS"))]
		+ SVerticalBox::Slot().AutoHeight()[Slide(TEXT("Mouse speed"), (Sens - .2f) / 2, [Keep](float V) { AWCPlayer::Sensitivity = .2f + V * 2; Keep(TEXT("MouseSpeed"), .2f + V * 2); }, [] { return FString::Printf(TEXT("%.1f"), AWCPlayer::Sensitivity); })]
		+ SVerticalBox::Slot().AutoHeight()[Button([] { return FString(TEXT("Invert look: ")) + (AWCPlayer::bInvert ? TEXT("On") : TEXT("Off")); }, [] { AWCPlayer::bInvert = !AWCPlayer::bInvert; GConfig->SetBool(TEXT("WrongCaliber"), TEXT("Invert"), AWCPlayer::bInvert, GGameUserSettingsIni); }, {}, 500)]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 12, 0, 12)[Label(TEXT("WASD walk or drive   Shift run   Space jump or brake   E use   Q plan the route   M map   F roll or hold   V reverse   B build   K wardrobe   C courier   Tab requisitions   R reload, hold to be winched home   T and G swap turret parts"), 11, false, Dim)] + SVerticalBox::Slot().AutoHeight()[Button([] { return FString(TEXT("Back")); }, [this] { GM->Back(); }, {}, 500)]]];
}
TSharedRef<SWidget> SWCCityHud::ReportPanel()
{
	TSharedRef<SVerticalBox> V = SNew(SVerticalBox); const FLinearColor InkOn(.012f, .017f, .02f), Soft(.12f, .13f, .13f); auto Row = [&](const TCHAR* Name, TFunction<FString()> F) { V->AddSlot().AutoHeight().Padding(0, 5)[SNew(SHorizontalBox) + SHorizontalBox::Slot().FillWidth(1)[SNew(STextBlock).Text(T(Name)).Font(Font(14)).ColorAndOpacity(Soft)] + SHorizontalBox::Slot().AutoWidth()[SNew(STextBlock).Font(Font(14, true)).ColorAndOpacity(InkOn).Text_Lambda([this, F] { return GM.IsValid() && GM->City ? T(F()) : FText(); })]]; };
	V->AddSlot().AutoHeight()[Label(TEXT("CITY 9 / FUEL RECEIPT"), 11, true, Soft)]; V->AddSlot().AutoHeight().Padding(0, 4, 0, 2)[Label(TEXT("FULL TANK"), 32, true, InkOn)]; V->AddSlot().AutoHeight().Padding(0, 0, 0, 18)[Label(TEXT("End of the proof of concept. The road goes on."), 13, false, Soft)];
	Row(TEXT("Distance driven"), [this] { return N(GM->City->Drive.Gone / 100) + TEXT(" m"); }); Row(TEXT("Rounds sorted"), [this] { return N(GM->City->Sorted); }); Row(TEXT("Sold to couriers"), [this] { return N(GM->City->Sold); }); Row(TEXT("Pushed aside for later"), [this] { return N(GM->City->Overboard); }); Row(TEXT("Visitors processed"), [this] { return N(GM->Kills); }); Row(TEXT("Of those, driven over"), [this] { return N(GM->Mobs->Crushed); }); Row(TEXT("Shots fired"), [this] { return N(double(GM->City->ShotsFired)); }); Row(TEXT("Time"), [this] { return FString::Printf(TEXT("%d:%02d"), int32(GM->Played / 60), int32(GM->Played) % 60); });
	V->AddSlot().AutoHeight().Padding(0, 24, 0, 0)[Button([] { return FString(TEXT("Keep driving")); }, [this] { GM->Resume(); }, {}, 400)]; V->AddSlot().AutoHeight()[Button([] { return FString(TEXT("Start again")); }, [this] { GM->Restart(); }, {}, 400)]; V->AddSlot().AutoHeight()[Button([] { return FString(TEXT("Return to title")); }, [this] { GM->ToTitle(); }, {}, 400)];
	return SNew(SBox).Padding(FMargin(0, 40, 80, 40)).VAlign(VAlign_Center)[SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(.80f, .75f, .64f, 1)).Padding(FMargin(34, 30))[SNew(SBox).WidthOverride(400)[V]]];
}

// A single batch for the instrument faces, with Slate type over the top.
// Keep the working buffers across paints. Counters only reformat on a change.
namespace DeckHud
{
using V = FVector2f;
using Dye = FColor;
constexpr Dye Black(9,20,23), Enamel(16,30,33,239), Metal(33,52,54), Rule(68,89,88);
constexpr Dye Cream(242,235,210), Soft(184,200,190), Amber(255,187,47), Mint(124,221,183), Red(255,121,83);
constexpr float Margin = 22;

struct FCache
{
	TArray<FSlateVertex> Verts;
	TArray<SlateIndex> Indices;
	TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	FString Names[kRounds];
	struct FReading { int64 Last = MIN_int64; FString Value; } Readings[3 + kRounds];
	bool bResume = true, bReduced = false, bTime = FParse::Param(FCommandLine::Get(), TEXT("wchudperf"));
	double Previous = -1, TotalMs = 0, PeakMs = 0;
	int32 Samples = 0;
	float Needle = 0;

	FCache()
	{
		Verts.Reserve(1400);
		Indices.Reserve(2100);
		for (int32 I = 0; I < kRounds; ++I) Names[I] = WCA::RoundName(Round(I)).ToString();
	}
	const FString& Count(int32 I, double Value)
	{
		FReading& R = Readings[I];
		if (R.Last != int64(Value))
		{
			R.Last = int64(Value);
			R.Value = N(Value);
			if (I == 1) R.Value.InsertAt(0, TCHAR('$'));
			if (I == 2) R.Value += TEXT(" XP");
		}
		return R.Value;
	}
	void Begin(double Now, float Tray)
	{
		Verts.Reset();
		Indices.Reset();
		if (bResume) GConfig->GetBool(TEXT("WrongCaliber"), TEXT("ReduceMotion"), bReduced, GGameUserSettingsIni);
		const float Dt = float(Now - Previous);
		Needle = bReduced || bResume || Dt < 0 || Dt > .25f ? Tray : FMath::FInterpTo(Needle, Tray, Dt, 14.f);
		Previous = Now;
		bResume = false;
	}
};

struct FDials
{
	FCache& Cache;
	const FGeometry& G;
	FSlateWindowElementList& Out;
	int32 Layer;
	float Width, Height, Mid, Horizon;
	const AWCCity& City;
	const AWCCityPlayer& Pawn;
	const AWCCityMode& Mode;

	void Quad(V A, V B, V C, V D, Dye Pigment)
	{
		const SlateIndex I = SlateIndex(Cache.Verts.Num());
		const auto& Transform = G.GetAccumulatedRenderTransform();
		for (V Pt : {A,B,C,D})
			Cache.Verts.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(Transform, Pt, V(.5f,.5f), Pigment));
		Cache.Indices.Append({I, SlateIndex(I+1), SlateIndex(I+2), I, SlateIndex(I+2), SlateIndex(I+3)});
	}
	void Box(float X, float Y, float W, float H, Dye Pigment)
	{
		Quad({X,Y}, {X+W,Y}, {X+W,Y+H}, {X,Y+H}, Pigment);
	}
	void Sheet(float X, float Y, float W, float H, Dye Pigment = Enamel, float Cut = 9)
	{
		Box(X,Y,W-Cut,H,Pigment);
		Quad({X+W-Cut,Y}, {X+W,Y+Cut}, {X+W,Y+H}, {X+W-Cut,Y+H}, Pigment);
	}
	void Slash(float X, float Y, Dye Pigment, int32 Count = 3)
	{
		for (int32 I=0; I<Count; ++I, X+=8)
			Quad({X,Y+8}, {X+4,Y}, {X+9,Y}, {X+5,Y+8}, Pigment);
	}
	void Mark(float X, float Y, Dye Pigment)
	{
		for (int32 I=0; I<3; ++I)
		{
			const float U = X + 7*I;
			Quad({U,Y}, {U+5,Y}, {U+9,Y+11}, {U+4,Y+11}, Pigment);
		}
		Box(X+4,Y+13,19,2,Pigment);
	}
	void Gauge(float X, float Y, float W, float H, double Fraction, Dye Pigment)
	{
		Box(X,Y,W,H,Rule);
		if (Fraction > 0) Box(X,Y,W*float(FMath::Min(Fraction,1.)),H,Pigment);
	}
	float Span(const FString& S, int32 Size) const { return float(Cache.Measure->Measure(S, Font(Size,true)).X); }

	// Each readout has a physical stop, including changing amounts and long prompts.
	void Print(const FString& S, float X, float Y, int32 Size, Dye Pigment, float Limit, float Align = 0, bool Bold = true)
	{
		if (S.IsEmpty()) return;
		const FSlateFontInfo Face = Font(Size,Bold);
		const V Extent(Cache.Measure->Measure(S,Face));
		const float Scale = FMath::Min(1.f, Limit / FMath::Max(Extent.X,1.f));
		const V At(X - Extent.X*Align*Scale, Y - Extent.Y*.5f*Scale);
		FSlateDrawElement::MakeText(Out,Layer+1,G.ToPaintGeometry(Extent,FSlateLayoutTransform(Scale,At)),S,Face,
			ESlateDrawEffect::None,FLinearColor::FromSRGBColor(Pigment));
	}
	void Strip(const FString& S, float X, float Y, float Max, Dye Pigment, Dye Edge, int32 Size = 13, bool Center = true)
	{
		if (S.IsEmpty()) return;
		const float W = FMath::Min(Max,Span(S,Size)+32), Left = Center ? X-W*.5f : X;
		Sheet(Left,Y-15,W,30,Enamel,7);
		Box(Left,Y-15,4,30,Edge);
		Print(S,Left+16,Y,Size,Pigment,W-30);
	}
	void Tally()
	{
		const float X = Margin, Y = Margin;
		Sheet(X,Y,276,108);
		Mark(X+12,Y+10,Amber);
		Print(TEXT("SORTED"),X+44,Y+17,12,Soft,65);
		Print(FString::Printf(TEXT("L%d/6"),City.Level[0]),X+112,Y+17,11,Soft,35);
		Print(Cache.Count(0,City.Sorted),X+12,Y+42,22,Cream,145);
		Print(Cache.Count(1,City.Money),X+262,Y+18,16,Mint,108,1);
		Print(Cache.Count(2,City.Xp),X+262,Y+42,13,Cream,100,1);
		Box(X+12,Y+60,250,1.5f,Rule);

		const Dye Fuel = City.Fuel < 3500 ? Red : Amber;
		Print(City.bCore ? FString::Printf(TEXT("Core  %.0f%%"),City.CoreLoad*100) : FString::Printf(TEXT("Fuel  %.0f m"),City.Fuel/100),X+12,Y+74,12,City.Fuel < 3500 && !City.bCore ? Red : Cream,107);
		static const TCHAR* const States[] = { TEXT("Rolling"), TEXT("No route"), TEXT("Holding"), TEXT("Waiting for you"),
			TEXT("Blocked"), TEXT("Out of fuel"), TEXT("Locked down"), TEXT("Reversing"), TEXT("Crane is out") };
		static_assert(UE_ARRAY_COUNT(States) == int32(ECityHold::Crane)+1);
		const bool Moving = City.Hold == ECityHold::None;
		Print(Moving ? FString::Printf(TEXT("%.1f m/s"),City.Drive.V/100) : FString(States[int32(City.Hold)]),
			X+262,Y+74,12,Moving ? Cream : Amber,131,1);
		const int32 Legs = FMath::Max(1,FMath::RoundToInt32(City.FuelMax/AWCCity::FuelLeg));
		const float Pitch = 114.f/Legs;
		for (int32 I=0; I<Legs; ++I)
			Gauge(X+12+I*Pitch,Y+90,Pitch-3,6,City.bCore ? City.CoreLoad*Legs-I : City.Fuel/AWCCity::FuelLeg-I,City.bCore ? Mint : Fuel);
		Print(TEXT("Tray"),X+135,Y+93,12,Soft,38);
		const float T = Cache.Needle, Start = X+178;
		Gauge(Start,Y+92,83,3,T,City.bShoesUp ? Red : T>.6f ? Amber : Mint);
		for (int32 I=0; I<=10; ++I) Box(Start+8.3f*I,Y+88,1.3f,I%5 ? 3 : 9,Soft);
		const float Pin = Start+83*T;
		Quad({Pin-4,Y+85}, {Pin+4,Y+85}, {Pin+1,Y+93}, {Pin-1,Y+93}, City.bShoesUp ? Red : Cream);
	}
	void Watch()
	{
		const float X = Mid-147, Y = Margin;
		const Dye Alarm = City.Heat < 25 ? Mint : City.Heat < 55 ? Amber : Red;
		const int32 Boarders = Mode.Mobs->Aboard();
		Sheet(X,Y,294,55);
		Slash(X+11,Y+11,Alarm);
		Print(AWCCityMode::HeatName(City.Heat),X+44,Y+15,13,Alarm,Boarders ? 141 : 236);
		if (Boarders) Print(FString::Printf(TEXT("%d aboard"),Boarders),X+282,Y+15,12,Red,88,1);
		Gauge(X+12,Y+27,270,5,City.Heat/100,Alarm);
		for (int32 I=1; I<10; ++I) Box(X+11+27*I,Y+27,2,5,Black);
		Print(TEXT("Control house"),X+12,Y+43,11,Soft,108);
		Gauge(X+128,Y+41,154,4,City.HouseHP/City.HouseMax(),City.HouseHP < City.HouseMax()*.35f ? Red : Cream);
	}
	void Neighbour()
	{
		if (!Mode.Rigs) return;
		const FCityRig& Rig = Mode.Rigs->R[AWCRigs::Pirate];
		const bool bFight = Rig.Mood == ERigMood::Fight;
		if (!bFight && Rig.Mood != ERigMood::Toll) return;
		const float X = Margin, Y = Margin+116;
		Sheet(X,Y,276,44);
		Slash(X+11,Y+10,Red);
		Print(TEXT("FREE DELIVERY"),X+44,Y+14,13,Red,130);
		Print(bFight ? FString::Printf(TEXT("%.0f m"),Mode.Rigs->Gap(AWCRigs::Pirate)/100) : FString(TEXT("Waiting")),X+262,Y+14,12,Cream,76,1);
		Gauge(X+12,Y+29,250,6,Rig.HP/AWCRigs::MaxHP,Red);
	}
	void Bins()
	{
		int32 Rows = 0;
		for (int32 K=0; K<6; ++K) Rows += City.Known[int32(AWCCity::PickRound(K))];
		const float X = Width-Margin-190;
		Sheet(X,Margin,190,77+Rows*20);
		Print(TEXT("IN THE BINS"),X+12,Margin+13,11,Soft,128);
		Slash(X+150,Margin+9,Rule);
		float Y = Margin+34;
		for (int32 K=0; K<6; ++K)
		{
			const Round R = AWCCity::PickRound(K);
			const int32 I = int32(R);
			if (!City.Known[I]) continue;
			const Dye Tint = WCA::RoundColor(R).ToFColorSRGB();
			Box(X+12,Y-4,5,9,Tint);
			Box(X+12,Y+6,5,1.5f,Tint);
			Box(X+13,Y-7,3,3,Tint);
			Print(Cache.Names[I],X+25,Y,12,Cream,83,0,false);
			Print(Cache.Count(3+I,City.Bins[I]),X+178,Y,12,Cream,68,1);
			Y += 20;
		}
		// What the road gave up besides ammunition.
		Box(X+12,Y-9,166,1,Rule); Y += 4; Print(TEXT("Steel"),X+12,Y,12,Soft,60); Print(N(City.Salv.Steel),X+92,Y,12,Cream,40,1); Print(TEXT("Drives"),X+104,Y,12,Soft,60); Print(N(City.Salv.Drives),X+178,Y,12,Cream,34,1); Y += 20;
		static const TCHAR* const Skiff[] = { TEXT(""), TEXT("Courier inbound"), TEXT("Courier loading"), TEXT("Courier away") };
		double Worth = 0;
		const double Spare = City.Surplus(&Worth);
		const bool Busy = City.Skiff != ECitySkiff::Away;
		Box(X,Y-9,190,28,Metal);
		Print(Busy ? FString(Skiff[int32(City.Skiff)]) : Spare < 200 ? FString(TEXT("Nothing spare to sell")) :
			FString::Printf(TEXT("[C] Sell %s for $%s"),*N(Spare),*N(Worth)),X+12,Y+5,12,Busy ? Amber : Spare < 200 ? Soft : Mint,166);
	}
	void Sight(float X, float Y, float W, float H, Dye Color)
	{
		Box(X-1,Y-1,W+2,H+2,Black);
		Box(X,Y,W,H,Color);
	}
	void Road()
	{
		const FCityPreview& Roadway = Mode.Way;
		const float X = Mid-241, Y = Height-Margin-121;
		const bool Blocked = Roadway.Blocked >= 0;
		const Dye Status = Blocked || Roadway.bDry ? Red : Amber;
		Sheet(X,Y,482,84);
		Box(X,Y,4,84,Status);
		Print(Blocked ? TEXT("A CORNER WILL NOT CLEAR") : Roadway.bDry ? TEXT("NOT ENOUGH FUEL FOR ALL OF IT") :
			TEXT("THE ROAD AHEAD"),X+15,Y+16,13,Status,355);
		Print(FString::Printf(TEXT("%.0f m"),Roadway.Length/100),X+466,Y+16,13,Cream,90,1);
		Box(X+15,Y+30,451,1.5f,Rule);
		Print(FString::Printf(TEXT("About %s rounds"),*N(FMath::RoundToDouble(Roadway.Rounds/100)*100)),X+15,Y+46,12,Cream,179);
		Print(Roadway.Heavy > 50 ? FString::Printf(TEXT("%s of them heavy"),*N(Roadway.Heavy)) :
			FString(TEXT("Nothing heavy. Look for deeper ground.")),X+466,Y+46,12,
			Roadway.Heavy > 50 ? WCA::RoundColor(Round::R762).ToFColorSRGB() : Soft,262,1,false);
		Print(City.bCore ? FString(TEXT("No fuel needed")) : FString::Printf(TEXT("Fuel left after: %.0f m"),FMath::Max(0.,City.Fuel-Roadway.Length)/100),
			X+15,Y+68,12,Roadway.bDry ? Red : Soft,218);
		Print(FString::Printf(TEXT("%d of %d beacons set"),FMath::Max(0,City.Beacons()),City.BeaconMax()),X+466,Y+68,12,Soft,218,1);
		Strip(TEXT("[Mouse] Move     [Wheel] Turn     [Shift + Wheel] Height     [Left mouse] Set beacon     [X] Remove last     [F] Roll out     [Right mouse] Done"),
			Mid,Height-Margin-15,Width-2*Margin,Cream,Rule,12);
		Sight(Mid-1,Horizon-9,2,18,Cream);
		Sight(Mid-9,Horizon-1,18,2,Cream);
	}
	void Rack()
	{
		const int32 Slots = Pawn.Kit.Num();
		const float Pitch = FMath::Min(139.f,(Width-2*Margin)/FMath::Max(Slots,1));
		const float Start = Mid-Pitch*Slots*.5f, Y = Height-Margin-91;
		ECityThing Chosen = ECityThing::Count;
		for (int32 I=0; I<Slots; ++I)
		{
			const FCityPick& Part = Pawn.Kit[I];
			const bool Active = I == Pawn.Slot && Pawn.Held < 0;
			if (Active) Chosen = Part.Kind;
			const float X = Start+Pitch*I+2, W = Pitch-4;
			const Dye Tint = Part.R == Round::Count ? Rule : WCA::RoundColor(Part.R).ToFColorSRGB();
			Sheet(X,Y,W,54,Active ? Amber : Enamel);
			if (I < 10) Box(X+9,Y+6,22,19,Active ? Black : Metal);
			if (I < 10) Print(FString::FromInt((I+1)%10),X+20,Y+15,11,Active ? Amber : Cream,21,.5f);
			Box(X+37,Y+13,18,4,Active ? Black : Tint);
			Print(Part.Kind == ECityThing::Belt || Part.Kind == ECityThing::Edge ? FString::Printf(TEXT("%d m"),Part.N) : FString::Printf(TEXT("x %d"),Part.N),
				X+W-11,Y+15,13,Active ? Black : Mint,W-71,1);
			Print(Part.R == Round::Count ? FString(kCityThings[int32(Part.Kind)].Name) : Part.Built >= 0 && City.Rack.IsValidIndex(Part.Built) ? City.Rack[Part.Built].Name()+TEXT(", built") : Cache.Names[int32(Part.R)],
				X+9,Y+39,13,Active ? Black : Cream,W-18);
		}
		const TCHAR* Keys = Chosen == ECityThing::Belt || Chosen == ECityThing::Edge ?
			TEXT("[1-9, 0] Choose     [Left mouse] Hold and drag     [R] Flip bend     [X] Take up     [Shift + X] Whole run     [Wheel] Turn     [B] Done") :
			Chosen == ECityThing::Picker ?
			TEXT("[1-9, 0] Choose     [Wheel] Drop side     [Left mouse] Place     [X] Take up     [B] Done") :
			TEXT("[1-9, 0] Choose     [Wheel] Turn     [Left mouse] Place     [Shift] Finer steps     [B] Done");
		Strip(Keys,Mid,Height-Margin-15,Width-2*Margin,Cream,Amber,12);
		Sight(Mid-2,Horizon-2,4,4,Pawn.bPutOk ? Mint : Red);
	}
	void Forge()
	{
		// The gun in the middle, what is bolted to it on the left, what that comes to on the right.
		using FM = FCityMake; const FCityThing* T = nullptr; for (auto* L : {&City.Things,&City.Upper}) for (auto& Q : *L) if (Q.Make.Id == Pawn.Open) T = &Q; if (!T) return;
		const FM& Now = T->Make; const FM& New = Pawn.Want; const float X = Margin, Y = Margin+116, W = 392, H = 33; double S = 0, D = 0; City.MakeCost(Now,New,S,D); const bool Same = New.Same(Now);
		Sheet(X,Y,W,54+H*FM::Rows+76); Mark(X+12,Y+10,Amber); Print(New.Name().ToUpper(),X+46,Y+18,16,Cream,210); Print(FString::Printf(TEXT("%d down"),Now.Hits),X+W-14,Y+18,12,Soft,110,1); Box(X+12,Y+38,W-24,1.5f,Rule);
		float Ry = Y+46;
		for (int32 R = 0; R < FM::Rows; ++R, Ry += H)
		{
			const bool On = R == Pawn.OpenRow, Fixed = R == FM::Length && New.Ports() > 1, Diff = R < FM::Socks ? New.K[R] != Now.K[R] : New.Tune[R-FM::Socks] != Now.Tune[R-FM::Socks]; if (On) Box(X+6,Ry,W-12,H-3,Metal); if (On) Box(X+6,Ry,4,H-3,Amber);
			const float C = Ry+(H-3)*.5f; Print(FM::RowName(R),X+18,C,12,Soft,84); Print(Fixed ? TEXT("Matched to the action") : R < FM::Socks ? FM::Part(R,New.K[R]).Name : FM::TuneName(R-FM::Socks,New.Tune[R-FM::Socks]),X+126,C,14,Diff ? Amber : Cream,128);
			if (On && !Fixed) { Quad({X+114,C-6},{X+114,C+6},{X+106,C},{X+114,C-6},Amber); Quad({X+262,C-6},{X+270,C},{X+262,C+6},{X+262,C-6},Amber); }
			FString Tag; if (R < FM::Socks && !Fixed && R != FM::Length) { const auto& Q = FM::Part(R,New.K[R]); Tag = !Diff ? FString() : City.Loose[R][New.K[R]] > 0 ? FString(TEXT("on the shelf")) : Q.D > 0 ? FString::Printf(TEXT("%.0f steel, %.0f dr."),Q.S,Q.D) : FString::Printf(TEXT("%.0f steel"),Q.S); } else if (Diff) { const int32 n = R < FM::Socks ? 0 : FMath::Abs(int32(New.Tune[R-FM::Socks]))-FMath::Abs(int32(Now.Tune[R-FM::Socks])); Tag = n > 0 ? FString::Printf(TEXT("%d steel"),n) : FString(TEXT("free")); }
			Print(Tag,X+W-16,C,12,Tag.EndsWith(TEXT("shelf")) || Tag == TEXT("free") ? Mint : Amber,102,1);
		}
		static const TCHAR* const Tuned[] = {TEXT("Loose turns faster and wobbles longer. Tight does neither"),TEXT("Thick cools better and fires slower. Thin is the other way about"),TEXT("Long reaches further and fires slower. Quick gives some reach back")};
		const int32 Row = Pawn.OpenRow; Print(Row == FM::Length && New.Ports() > 1 ? TEXT("More than one bore. There is one length and it is this one") : Row < FM::Socks ? FM::Part(Row,New.K[Row]).Does : Tuned[Row-FM::Socks],X+16,Ry+12,12,Cream,W-48,0,false);
		if (Row >= FM::Socks) Print(FString::Printf(TEXT("%d of %d notches used. A hundred down earns another"),New.Turned(),Now.Notches()),X+16,Ry+34,12,New.Turned() > Now.Notches() ? Red : Soft,W-32,0,false);
		const bool Can = City.Salv.Steel >= S && City.Salv.Drives >= D; Print(!Pawn.OpenWhy.IsEmpty() ? Pawn.OpenWhy : Same ? FString(TEXT("Nothing changed")) : S+D < 1 ? FString(TEXT("Costs nothing. It is all here")) : FString::Printf(TEXT("%.0f steel, %.0f drives.   You have %.0f and %.0f"),S,D,FMath::FloorToDouble(City.Salv.Steel),FMath::FloorToDouble(City.Salv.Drives)),X+16,Ry+56,12,!Pawn.OpenWhy.IsEmpty() || !Can ? Red : Same ? Soft : Mint,W-32);

		const FCityWork A(Now), B(New); const auto& G0 = kTurretDefs[int32(T->R)]; const double PerSec = G0.shotsPerSec*(1+.12*City.Level[2]); const float Vx = Width-Margin-300, Vy = Y; Sheet(Vx,Vy,300,322); Print(TEXT("AGAINST AN ORDINARY ONE"),Vx+14,Vy+18,12,Soft,250); Box(Vx+12,Vy+36,276,1.5f,Rule);
		float Sy = Vy+54; auto Line = [&](const TCHAR* N, const FString& V, double Was, double Is, double Plain, bool Less = false)
		{
			const double w = Less ? Plain/FMath::Max(Was,.001) : Was/Plain, n = Less ? Plain/FMath::Max(Is,.001) : Is/Plain; const Dye Tint = n > w*1.005 ? Mint : n < w*.995 ? Red : Cream; Print(N,Vx+14,Sy,12,Soft,140); Print(V,Vx+286,Sy,13,Tint,120,1);
			const float F = 272*float(FMath::Clamp(n*.5,0.,1.)), F0 = 272*float(FMath::Clamp(w*.5,0.,1.)); Box(Vx+14,Sy+11,272,4,Rule); Box(Vx+14,Sy+11,FMath::Min(F,F0),4,Cream); if (F > F0) Box(Vx+14+F0,Sy+11,F-F0,4,Mint); if (F < F0) Box(Vx+14+F,Sy+11,F0-F,4,Red); Box(Vx+14+135,Sy+8,2,10,Soft); Sy += 38;
		};
		Line(TEXT("Reach"),FString::Printf(TEXT("%.0f m"),G0.range*B.Range/100),A.Range,B.Range,1); Line(TEXT("Shots a second"),FString::Printf(TEXT("%.1f"),PerSec*B.Rate),A.Rate,B.Rate,1); Line(TEXT("Can keep up"),FString::Printf(TEXT("%.1f a second"),B.Keeps(PerSec)),A.Keeps(PerSec),B.Keeps(PerSec),PerSec); Line(TEXT("Turns"),FString::Printf(TEXT("%.0f deg a second"),B.Turn),A.Turn,B.Turn,260);
		Line(TEXT("Settles in"),FString::Printf(TEXT("%.2f s"),B.Settle),A.Settle,B.Settle,.1,true); Line(TEXT("Loaded"),FString::Printf(TEXT("%d rounds"),B.Mag),A.Mag,B.Mag,G0.magazine); Line(New.Hits >= 13 ? TEXT("Hits, with practice") : TEXT("Hits"),FString::Printf(TEXT("+%.0f%%"),100*(B.Hit*New.Proof()-1)),A.Hit*Now.Proof(),B.Hit*New.Proof(),1);
		Strip(TEXT("[W S] Part     [A D] Try another     [E] Bolt it on     [X] Put it back     [Mouse] Look round it     [Right mouse] Done"),Mid,Height-Margin-15,Width-2*Margin,Cream,Amber,12);
	}
	void Paint()
	{
		// Three tins, each with its hue, strength and light, over the ship herself.
		using FP = FCityPaint; const FP& Q = City.Paint; const float X = Margin, Y = Margin+116, W = 352, H = 29; const int32 Now = Q.Which(), Sel = Pawn.PaintRow; Sheet(X,Y,W,482); Mark(X+12,Y+10,Amber); Print(TEXT("PAINT SHOP"),X+46,Y+18,16,Cream,200); Print(TEXT("no charge"),X+W-14,Y+18,12,Soft,100,1); Box(X+12,Y+38,W-24,1.5f,Rule);
		auto Pick = [&](int32 R, float Ry, const TCHAR* N, const FString& V) { const bool On = R == Sel; if (On) { Box(X+6,Ry,W-12,H-3,Metal); Box(X+6,Ry,4,H-3,Amber); } const float C = Ry+(H-3)*.5f; Print(N,X+18,C,12,Soft,84); if (!V.IsEmpty()) Print(V,X+126,C,14,Cream,190); if (On && !V.IsEmpty()) { Quad({X+114,C-6},{X+114,C+6},{X+106,C},{X+114,C-6},Amber); Quad({X+W-24,C-6},{X+W-16,C},{X+W-24,C+6},{X+W-24,C-6},Amber); } };
		float Ry = Y+46; Pick(0,Ry,TEXT("Livery"),FP::LiveryName(Now)); Ry += H+2; Print(FP::LiveryNote(Now),X+18,Ry+8,11,Soft,W-32,0,false); Ry += 24;
		static const TCHAR* const Part[] = {TEXT("Hue"),TEXT("Strength"),TEXT("Light")};
		for (int32 k = 0; k < FP::Coats; ++k)
		{
			Box(X+18,Ry+3,W-36,18,Q.Color(k)); const FColor K = Q.Color(k); Print(FP::CoatName(k),X+26,Ry+12,12,K.R*2+K.G*5+K.B > 1000 ? Dye(20,30,30) : Cream,120); Ry += 24;
			for (int32 a = 0; a < 3; ++a, Ry += H-3)
			{
				Pick(1+k*3+a,Ry,Part[a],FString()); constexpr int32 Bits = 30; const float Bx = X+106, Bw = (W-128)/Bits, C = Ry+(H-3)*.5f;
				for (int32 i = 0; i < Bits; ++i) { const float v = (i+.5f)/Bits; Box(Bx+i*Bw,C-5,Bw+.5f,10,a == 0 ? FP::Mix(v,.75f,.75f) : a == 1 ? FP::Mix(Q.C[k][0],v,FMath::Max(Q.C[k][2],.35f)) : FP::Mix(Q.C[k][0],Q.C[k][1],v)); }
				const float At = Bx+Bits*Bw*Q.C[k][a]; Box(At-3,C-9,6,18,Dye(20,30,30)); Box(At-1.5f,C-8,3,16,1+k*3+a == Sel ? Amber : Cream);
			}
			Ry += 3;
		}
		Pick(FP::Rows-1,Ry,TEXT("Finish"),FP::FinishName(Q.Finish));
		Strip(TEXT("[W S] Row     [A D] Change, hold to run     [Mouse] Walk round her     [Wheel] Closer     [X] As it was     [E] Done"),Mid,Height-Margin-15,Width-2*Margin,Cream,Amber,12);
	}
	void Yard()
	{
		// The truck, part by part, with what each one costs and what it does to the rest.
		using FT = FCityTruck; const FT& Q = Pawn.Truck; const FT& Was = Pawn.Try; const float X = Margin, Y = Margin+118, W = 372, H = 27; const int32 Sel = Pawn.PanelRow; Sheet(X,Y,W,540); Mark(X+12,Y+10,Amber); Print(TEXT("THE TRUCK"),X+46,Y+18,16,Cream,200); Print(FString::Printf(TEXT("%.0f steel   $%.0f"),FMath::FloorToDouble(City.Salv.Steel),City.Money),X+W-14,Y+18,12,Soft,170,1); Box(X+12,Y+38,W-24,1.5f,Rule);
		auto Tag = [&](int32 k, bool bOn) { const auto& P = FT::Find(k); return Q.Knows(k) ? FString(TEXT("yours")) : P.bFound ? FString(TEXT("has to be found")) : FString::Printf(TEXT("%.0f st.  $%.0f"),P.Steel,P.Cash); };
		float Ry = Y+46; for (int32 R = 0; R < FT::Shelves+FT::Extras; ++R, Ry += H)
		{
			if (R == FT::Shelves) { Box(X+18,Ry+2,W-36,1,Rule); Ry += 6; } const bool On = R == Sel, bX = R >= FT::Shelves; const int32 x = R-FT::Shelves, k = bX ? 64+x : R*8+Q.On(R); const bool Fit = !bX || (Q.Fit>>x&1), Diff = bX ? (Q.Fit>>x&1) != (Was.Fit>>x&1) : Q.On(R) != Was.On(R); if (On) { Box(X+6,Ry,W-12,H-2,Metal); Box(X+6,Ry,4,H-2,Amber); } const float C = Ry+(H-2)*.5f;
			if (bX) { Box(X+20,C-5,10,10,Rule); if (Fit) Box(X+22,C-3,6,6,Mint); } else Print(FT::ShelfName(R),X+18,C,12,Soft,70); Print(FT::Find(k).Name,X+(bX ? 42 : 104),C,14,Diff ? Amber : Fit ? Cream : Soft,150); if (On && !bX) { Quad({X+92,C-6},{X+92,C+6},{X+84,C},{X+92,C-6},Amber); Quad({X+W-128,C-6},{X+W-120,C},{X+W-128,C+6},{X+W-128,C-6},Amber); }
			const FString T = Tag(k,Fit); Print(T,X+W-16,C,11,Q.Knows(k) ? Soft : FT::Find(k).bFound ? Red : Amber,102,1);
		}
		const int32 k = Sel >= FT::Shelves ? 64+Sel-FT::Shelves : Sel*8+Q.On(Sel); Print(FT::Find(k).Does,X+16,Ry+16,12,Cream,W-32,0,false); double S, M; bool Can; Pawn.YardCost(S,M,Can); const bool Same = Q.Fit == Was.Fit && [&] { for (int32 s = 0; s < FT::Shelves; ++s) if (Q.On(s) != Was.On(s)) return false; return true; }();
		Print(!Pawn.PanelWhy.IsEmpty() ? Pawn.PanelWhy : Same ? FString(TEXT("Nothing changed")) : S+M < 1 ? FString(Can ? TEXT("It is all yours already") : TEXT("Some of that has to be found")) : FString::Printf(TEXT("%.0f steel and $%.0f"),S,M),X+16,Ry+58,13,!Pawn.PanelWhy.IsEmpty() ? Amber : Same ? Soft : Can ? Mint : Red,W-32);
		const float Vx = Width-Margin-300, Vy = Y; Sheet(Vx,Vy,300,322); Print(TEXT("AS IT WOULD BE"),Vx+14,Vy+18,12,Soft,250); Box(Vx+12,Vy+36,276,1.5f,Rule); float Sy = Vy+54;
		auto Line = [&](const TCHAR* N, const FString& T, double w, double n, double Full) { const Dye Tint = n > w*1.005 ? Mint : n < w*.995 ? Red : Cream; Print(N,Vx+14,Sy,12,Soft,140); Print(T,Vx+286,Sy,13,Tint,130,1); const float F = 272*float(FMath::Clamp(n/Full,0.,1.)), F0 = 272*float(FMath::Clamp(w/Full,0.,1.)); Box(Vx+14,Sy+11,272,4,Rule); Box(Vx+14,Sy+11,FMath::Min(F,F0),4,Cream); if (F > F0) Box(Vx+14+F0,Sy+11,F-F0,4,Mint); if (F < F0) Box(Vx+14+F,Sy+11,F0-F,4,Red); Sy += 38; };
		Line(TEXT("Top speed"),FString::Printf(TEXT("%.0f km/h"),Q.Fast()*.036),Was.Fast(),Q.Fast(),2800); Line(TEXT("In deep ammunition"),FString::Printf(TEXT("%.0f km/h"),Q.Fast()*Q.Soft()*.036),Was.Fast()*Was.Soft(),Q.Fast()*Q.Soft(),2800); Line(TEXT("Turns"),FString::Printf(TEXT("%.0f%%"),Q.Turn()*100),Was.Turn(),Q.Turn(),1.4); Line(TEXT("Takes"),FString::Printf(TEXT("%.0f%% of a knock"),Q.Guard()*100),1/Was.Guard(),1/Q.Guard(),3.2); Line(TEXT("Rounds"),FString::Printf(TEXT("%.0f"),Q.Most()),Was.Most(),Q.Most(),4500); Line(TEXT("Salvage"),FString::Printf(TEXT("%.0f"),Q.HoldMax()),Was.HoldMax(),Q.HoldMax(),350); Line(TEXT("Weight"),FString::Printf(TEXT("%.1f t"),Q.Mass()/1000),Q.Mass(),Was.Mass(),2800);
		Strip(TEXT("[W S] Part     [A D] Try another     [E] Bolt it on     [X] As it was     [Mouse] Look round it     [Wheel] Closer     [Right mouse] Done"),Mid,Height-Margin-15,Width-2*Margin,Cream,Amber,12);
	}
	void Wardrobe()
	{
		using FK = FCityKit; const FK& Q = Pawn.Wear; const float X = Margin, Y = Margin+118, W = 372, H = 34; const int32 Sel = Pawn.PanelRow, Set = Q.On[Sel]; Sheet(X,Y,W,392); Mark(X+12,Y+10,Amber); Print(TEXT("WARDROBE"),X+46,Y+18,16,Cream,200); Print(FString::Printf(TEXT("%d of %d found"),Q.Owned()-FK::Slots,FK::Slots*(FK::Sets-1)),X+W-14,Y+18,12,Soft,170,1); Box(X+12,Y+38,W-24,1.5f,Rule);
		float Ry = Y+46; for (int32 R = 0; R < FK::Slots; ++R, Ry += H) { const bool On = R == Sel; if (On) { Box(X+6,Ry,W-12,H-3,Metal); Box(X+6,Ry,4,H-3,Amber); } const float C = Ry+(H-3)*.5f; Print(FK::SlotName(R),X+18,C,12,Soft,60); Print(FK::Of(R,Q.On[R]).Name,X+104,C,14,Q.On[R] ? Cream : Soft,176); if (On) { Quad({X+92,C-6},{X+92,C+6},{X+84,C},{X+92,C-6},Amber); Quad({X+W-86,C-6},{X+W-78,C},{X+W-86,C+6},{X+W-86,C-6},Amber); } for (int32 k = 0; k < FK::Sets; ++k) { const float Bx = X+W-68+k*11; Box(Bx,C-4,8,8,Q.On[R] == k ? Amber : Q.Has(R,k) ? Soft : Rule); } }
		Print(FK::Of(Sel,Set).Does,X+16,Ry+16,12,Cream,W-32,0,false); Box(X+12,Ry+38,W-24,1,Rule); Print(FK::SetName(Set),X+16,Ry+54,13,Q.Whole(Set) ? Mint : Amber,240); Print(FString::Printf(TEXT("%d of 5 on"),FMath::Min(5,Q.Worn(Set))),X+W-16,Ry+54,12,Q.Whole(Set) ? Mint : Soft,90,1); Print(FK::SetDoes(Set),X+16,Ry+76,11,Soft,W-32,0,false);
		int32 n = 0; for (int32 k = 1; k < FK::Stats; ++k) n += Q.Sum(k) > 0; const float Vx = Width-Margin-280, Vy = Y; Sheet(Vx,Vy,280,60+FMath::Max(1,n)*26); Print(TEXT("WHAT IT ALL DOES"),Vx+14,Vy+18,12,Soft,250); Box(Vx+12,Vy+36,256,1.5f,Rule); float Sy = Vy+54; if (!n) Print(TEXT("Keeps you decent"),Vx+14,Sy,13,Cream,250);
		for (int32 k = 1; k < FK::Stats; ++k) if (const float v = Q.Sum(k); v > 0) { Print(FK::StatName(k),Vx+14,Sy,13,Cream,180); Print(FString::Printf(TEXT("%.0f%%"),v*100),Vx+266,Sy,14,Mint,60,1); Sy += 26; }
		Strip(TEXT("[W S] Where     [A D] What     [X] As much of this set as you have     [Mouse] Turn round     [Wheel] Closer     [E] Done"),Mid,Height-Margin-15,Width-2*Margin,Cream,Amber,12);
	}
	void Stroke(V A, V B, float Wide, Dye Pigment) { V D = B-A; const float L = D.Size(); if (L < .01f) return; D *= Wide*.5f/L; const V S(-D.Y,D.X); Quad(A+S,B+S,B-S,A-S,Pigment); }
	void Chart()
	{
		// The whole country on one sheet. Paper first, ink on top, and the things that are true today last.
		const FCityMap& M = Mode.Map; const float X0 = 40, Y0 = 34, W = Width-80, H = Height-92, X1 = X0+W, Y1 = Y0+H, Cx = X0+W*.5f, Cy = Y0+H*.5f; const double Z = M.Zoom; const Dye Pen(58,37,24), Pale(58,37,24,120), Rust(150,44,20), Sea(20,62,66);
		auto To = [&](const FVector2D& P) { return V(Cx+float((P.X-M.At.X)/Z), Cy+float((P.Y-M.At.Y)/Z)); }; auto Inside = [&](const V& P, float Pad = 0) { return P.X > X0+Pad && P.X < X1-Pad && P.Y > Y0+Pad && P.Y < Y1-Pad; };
		// Pen never leaves the sheet: a line is cut at the edge.
		auto Line = [&](V A, V B, float Wide, Dye C) { float t0 = 0, t1 = 1; const V D = B-A; for (auto [p,q] : {TPair<float,float>(-D.X,A.X-X0),{D.X,X1-A.X},{-D.Y,A.Y-Y0},{D.Y,Y1-A.Y}}) { if (FMath::Abs(p) < 1e-5f) { if (q < 0) return; continue; } const float r = q/p; if (p < 0) t0 = FMath::Max(t0,r); else t1 = FMath::Min(t1,r); } if (t0 < t1) Stroke(A+D*t0,A+D*t1,Wide,C); };
		auto Dashes = [&](const FVector2D& C, double R, float Wide, Dye Col, float On = 9, float Off = 7) { const double Px = R/Z; if (Px < 6) return; const int32 n = FMath::Clamp(int32(6.2832*Px/(On+Off)),12,900); for (int32 i = 0; i < n; ++i) { const double a = 6.2832*i/n, b = a+6.2832/n*On/(On+Off); const V p = To(C+FVector2D(FMath::Cos(a),FMath::Sin(a))*R), q = To(C+FVector2D(FMath::Cos(b),FMath::Sin(b))*R); if (Inside(p) || Inside(q)) Line(p,q,Wide,Col); } };
		Box(0,0,Width,Height,Dye(6,12,14,200)); Box(X0-8,Y0-8,W+16,H+16,Dye(33,30,24)); Box(X0,Y0,W,H,Dye(116,103,78));
		const V A = To(FVector2D(CityLand::X0,CityLand::Y0)), B = To(FVector2D(CityLand::X0+CityLand::Side,CityLand::Y0+CityLand::Side)); const V P0(FMath::Max(A.X,X0),FMath::Max(A.Y,Y0)), P1(FMath::Min(B.X,X1),FMath::Min(B.Y,Y1));
		if (P1.X > P0.X && P1.Y > P0.Y)
		{
			if (M.Paper) { M.Brush.SetUVRegion(FBox2f((P0-A)/(B-A),(P1-A)/(B-A))); Paper = FSlateRect(P0.X,P0.Y,P1.X,P1.Y); bPaper = true; } else { Box(P0.X,P0.Y,P1.X-P0.X,P1.Y-P0.Y,Dye(204,187,149)); Print(TEXT("Unfolding"),Cx,Cy-40,16,Pen,300,.5f); }
		}
		if (bPaper) { FSlateDrawElement::MakeCustomVerts(Out,Layer,FSlateResourceHandle(),Cache.Verts,Cache.Indices,nullptr,0,0); Cache.Verts.Reset(); Cache.Indices.Reset(); FSlateDrawElement::MakeBox(Out,Layer+1,G.ToPaintGeometry(V(Paper.Right-Paper.Left,Paper.Bottom-Paper.Top),FSlateLayoutTransform(V(Paper.Left,Paper.Top))),&M.Brush); Layer += 2; }
		// Kilometre squares.
		const double Sq = Z > 1300 ? 200000 : Z > 500 ? 100000 : 50000; for (double x = FMath::CeilToDouble(CityLand::X0/Sq)*Sq; x < CityLand::X0+CityLand::Side; x += Sq) Line(To(FVector2D(x,CityLand::Y0)),To(FVector2D(x,CityLand::Y0+CityLand::Side)),1,Dye(58,37,24,34)); for (double y = CityLand::Y0; y <= CityLand::Y0+CityLand::Side; y += Sq) Line(To(FVector2D(CityLand::X0,y)),To(FVector2D(CityLand::X0+CityLand::Side,y)),1,Dye(58,37,24,34));
		// Where you have already eaten.
		TArray<FVector2D> Ate; Mode.Field->Eaten(Ate); const float Bit = FMath::Max(2.2f,float(2500/Z)); for (auto& Q : Ate) { const V p = To(Q); if (Inside(p,Bit)) Box(p.X-Bit*.5f,p.Y-Bit*.5f,Bit,Bit,Dye(236,226,196,150)); }
		for (int32 r = 1; r < 4; ++r) { const double R = r == 1 ? 600000 : r == 2 ? 400000 : 200000; Dashes(CityLand::Source(),R,1.6f,Dye(150,44,20,150),14,10); const V p = To(CityLand::Source()+CityTurn(FVector2D(R-Z*22,0),180-24)); if (Inside(p,70)) Print(FCityMap::RingName(r),p.X,p.Y,12,Rust,200,.5f); }
		for (int32 k = 0; k < 2; ++k) for (const auto& Rd : CityLand::Roads()) if (Rd.bMain == (k == 1)) for (int32 i = 1; i < Rd.P.Num(); ++i) { const V a = To(Rd.P[i-1]), b = To(Rd.P[i]); if (!Rd.bMain) { if (Z < 1900) Line(a,b,1.3f,Pale); } else { Line(a,b,4.6f,Pen); Line(a,b,2.4f,Dye(226,178,92)); } }
		// Places. The small ones are a box until somebody has been to look.
		TArray<FVector4f,TInlineAllocator<64>> Taken; auto Name = [&](const FString& S, V p, int32 Size, Dye C, bool bMust) { const float w = Span(S,Size); for (V o : {V(10,0),V(-10-w,0),V(-w*.5f,-15),V(-w*.5f,15),V(-4,-29),V(-4,29),V(-w,-29),V(-w,29),V(14,-44),V(14,44),V(-14-w,-44),V(-14-w,44),V(18,-60),V(18,60)}) { const V q = p+o; bool b = q.X > X0+6 && q.X+w < X1-6 && q.Y > Y0+10 && q.Y < Y1-10; for (auto& t : Taken) b &= q.X+w < t.X-3 || q.X > t.X+t.Z+3 || FMath::Abs(q.Y-t.Y) > 15; if (!b) continue; Taken.Add(FVector4f(q.X,q.Y,w,0)); Print(S,q.X,q.Y,Size,C,w+4); return; } if (bMust && Inside(p,20)) Print(S,p.X+10,p.Y,Size,C,w+4); };
		const auto& L = CityLand::Places(); for (const auto& Q : L) if (Q.Kind > EPlace::Outpost) { const V p = To(Q.P); Taken.Add(FVector4f(p.X-6,p.Y,11,0)); } for (int32 Pass = 0; Pass < 2; ++Pass) for (int32 i = 0; i < L.Num(); ++i)
		{
			const auto& Q = L[i]; const bool Big = Q.Kind > EPlace::Outpost; if (Big == (Pass == 1)) continue; const V p = To(Q.P); if (!Inside(p,8)) continue; const bool bKnown = M.Knows(i);
			if (Q.Kind == EPlace::Source) { for (int32 k = 0; k < 3; ++k) Dashes(Q.P,(26+k*2.2)*Z,1.8f,Rust,60,2); Print(TEXT("?"),p.X,p.Y,26,Rust,40,.5f); Name(TEXT("not surveyed"),p+V(24,16),12,Rust,true); continue; }
			if (Big) { Box(p.X-6,p.Y-6,12,12,Pen); Box(p.X-3.5f,p.Y-3.5f,7,7,Q.Kind == EPlace::Street ? Dye(226,178,92) : Dye(214,96,52)); Name(Q.Name,p,Z > 1500 ? 12 : 14,Pen,true); if (const int32 n = Mode.Shut(i); n >= 0 && Z < 1500) Name(n ? FString::Printf(TEXT("%d locked up"),n) : FString(TEXT("emptied")),p,11,n ? Rust : Pen,false); }
			else { const float s = bKnown ? 4 : 3; Box(p.X-s,p.Y-s,s*2,s*2,bKnown ? Pen : Pale); if (!bKnown) Box(p.X-1.5f,p.Y-1.5f,3,3,Dye(214,200,164)); if (bKnown && Z < 1500) Name(Q.Name,p,11,Pen,false); if (bKnown && Q.Kind == EPlace::Outpost) { Box(p.X-2,p.Y-2,4,4,Dye(30,96,58)); if (Z < 1500) if (const FString S = Mode.Posts.Note(i); S.Len()) Name(S,p,11,Dye(30,96,58),false); } }
		}
		// Bearings, for whoever has read the warm rounds.
		for (const auto& Q : City.Bearings) { const FVector2D D = CityTurn(FVector2D(1,0),Q.Yaw); for (double s = 0; s < 1500000; s += Z*17) Line(To(Q.From+D*s),To(Q.From+D*(s+Z*10)),2,Dye(20,110,92)); }
		// The ship, how far it gets on what is in the tank, and the beacons in front of it.
		const auto& F = City.Frame(); const V Sh = To(F.P); if (City.Fuel > 2000 && !City.bCore) Dashes(F.P,City.Fuel,2,Dye(20,62,66,190),7,6); { V Was = Sh; for (int32 i = City.Drive.Leg; i < City.Route.Num(); ++i) { const V q = To(City.Route[i].P); Line(Was,q,2.4f,Rust); Was = q; if (Inside(q,4)) Box(q.X-3,q.Y-3,6,6,Rust); } }
		auto Arrow = [&](V p, float Yaw, float S, Dye C) { if (!Inside(p,S)) return; const FVector2D f = CityTurn(FVector2D(S,0),Yaw), s = CityTurn(FVector2D(0,S*.7),Yaw); const V a(f), b(s); Quad(p+a,p-a*.8f+b,p-a*.45f,p-a*.8f-b,C); };
		for (int32 k = 0; k < 2; ++k) if (const auto& R = Mode.Rigs->R[k]; R.Lives() && FVector2D::Distance(R.P,F.P) < 60000) { const V p = To(R.P); Arrow(p,R.Yaw,9,k ? Rust : Dye(30,96,58)); if (Inside(p,30)) Name(k ? TEXT("Free Delivery") : TEXT("Honest Weight"),p,11,k ? Rust : Dye(30,96,58),false); }
		Arrow(Sh,F.Yaw,15,Dye(246,236,208)); Arrow(Sh,F.Yaw,12,Sea); const FVector2D Me(Pawn.Feet()); if (!Pawn.Rides()) { const V p = To(Me); if (Inside(p,6)) { Dashes(Me,8*Z,2,Rust,60,1); Name(Pawn.Where == ECityWhere::Cart ? TEXT("you, in the truck") : TEXT("you"),p,12,Rust,true); } }
		if (M.bPin) { const V p = To(M.Pin); Line(Sh,p,1.4f,Dye(150,44,20,120)); if (Inside(p,10)) { Stroke(p,p+V(7,-24),2.4f,Pen); Box(p.X+1,p.Y-33,12,12,Rust); Box(p.X+3,p.Y-31,4,4,Dye(255,190,150)); } }
		// What is under the middle of the sheet.
		const int32 U = M.Under(M.Zoom*14); const int32 R = CityLand::Ring(M.At); const float Deep = CityLand::Height(M.At.X,M.At.Y); const double Away = FVector2D::Distance(M.At,F.P)/100; const float Bx = X0+14, By = Y1-112; Sheet(Bx,By,430,98,Dye(16,30,33,244));
		Print(U >= 0 ? (M.Knows(U) ? L[U].Name : FString(TEXT("Something is there"))) : FString(TEXT("Open country")),Bx+16,By+20,17,Cream,286); Print(U >= 0 && M.Knows(U) ? FCityMap::Kind(L[U].Kind) : TEXT(""),Bx+414,By+20,12,Amber,120,1); Box(Bx+16,By+36,398,1.5f,Rule);
		Print(FString::Printf(TEXT("%s from the ship, %s at a steady roll"),*(Away < 1000 ? FString::Printf(TEXT("%.0f m"),Away) : FString::Printf(TEXT("%.1f km"),Away/1000)),*(Away/1.5 < 3600 ? FString::Printf(TEXT("%.0f min"),Away/90) : FString::Printf(TEXT("%.1f hours"),Away/5400))),Bx+16,By+52,12,Away*100 > City.Fuel ? Amber : Cream,398);
		Print(Deep > 90 ? FString::Printf(TEXT("%.1f m of ammunition"),Deep/100) : FString::Printf(TEXT("%.0f cm of ammunition"),Deep),Bx+16,By+70,12,Soft,200); Print(Away*100 > City.Fuel && !City.bCore ? TEXT("further than this tank") : TEXT("in reach of this tank"),Bx+414,By+70,12,Away*100 > City.Fuel ? Red : Mint,200,1); FString Note = FCityMap::RingNote(R); if (U >= 0 && M.Knows(U)) { static int32 Was = -1, Of = 0, Done = 0; static double At = 0; if (const double T = Mode.GetWorld()->GetTimeSeconds(); Was != U || T-At > 1 || T < At) { Was = U; At = T; TArray<int32> Rm; Mode.RoomsNear(L[U].P,L[U].R+3000,Rm); Of = Rm.Num(); Done = 0; for (int32 r : Rm) Done += Mode.Searched.Contains(r); } if (Of) Note = Done >= Of ? FString(TEXT("Searched, all of it")) : FString::Printf(TEXT("%d of %d places searched"),Done,Of); } Print(Note,Bx+16,By+87,11,Soft,398,0,false);
		// Title block and scale.
		const float Tx = X1-342, Ty = Y0+14; Sheet(Tx,Ty,328,58,Dye(16,30,33,244)); Print(TEXT("SURVEY SHEET 9"),Tx+16,Ty+19,16,Cream,220); Print(TEXT("Revised once. Everything since is your problem."),Tx+16,Ty+41,11,Soft,300,0,false);
		const double Bar = Z > 1300 ? 200000 : Z > 500 ? 100000 : Z > 220 ? 50000 : 20000; const float Bl = float(Bar/Z), Sx = X1-24-Bl, Sy = Y1-22; Box(Sx-10,Sy-20,Bl+20,32,Dye(226,212,176,215)); Box(Sx,Sy,Bl*.5f,5,Pen); Box(Sx+Bl*.5f,Sy,Bl*.5f,5,Rust); Print(FString::Printf(TEXT("%g km"),Bar/100000),Sx+Bl*.5f,Sy-9,12,Pen,90,.5f);
		for (float s : {-1.f,1.f}) { Box(Cx+(s > 0 ? 7 : -19),Cy-1,12,2,Pen); Box(Cx-1,Cy+(s > 0 ? 7 : -19),2,12,Pen); }
		Strip(TEXT("[Mouse] Move     [Wheel] Closer or further     [Left mouse] Pin     [X] Take the pin out     [Space] Back to you     [M] Fold it away"),Mid,Height-26,Width-2*Margin,Cream,Rule,12);
	}
	void Pinned()
	{
		if (!Mode.Map.bPin) return; const auto* PC = Cast<APlayerController>(Pawn.GetController()); int32 VX = 0, VY = 0; if (PC) PC->GetViewportSize(VX,VY); if (!VX || !VY) return; const FVector2D P = Mode.Map.Pin; const double Far = FVector2D::Distance(P,FVector2D(Pawn.Feet())); FVector Look(P,900); if (Far > 60000) { const FVector2D Q = FVector2D(Pawn.Feet())+(P-FVector2D(Pawn.Feet()))*(60000/Far); Look = FVector(Q,1500); }
		FVector2D S; const bool bOn = PC->ProjectWorldLocationToScreen(Look,S) && S.X > 0 && S.X < VX; const float X = bOn ? FMath::Clamp(float(S.X/VX)*Width,70.f,Width-70) : FRotator::NormalizeAxis((Look-Pawn.Feet()).Rotation().Yaw-PC->GetControlRotation().Yaw) > 0 ? Width-64 : 64, Y = bOn ? FMath::Clamp(float(S.Y/VY)*Height-34,152.f,Height-230) : Horizon-60;
		const FString T = Far < 100000 ? FString::Printf(TEXT("Pin  %.0f m"),Far/100) : FString::Printf(TEXT("Pin  %.1f km"),Far/100000); const float W = Span(T,12)+20; Sheet(X-W*.5f,Y-12,W,24,Enamel,6); Box(X-W*.5f,Y-12,3,24,Dye(222,92,48)); Print(T,X+2,Y,12,Cream,W-10,.5f); if (bOn) Quad({X-7,Y+12},{X+7,Y+12},{X,Y+21},{X,Y+21},Dye(222,92,48));
	}
	FSlateRect Paper{0,0,0,0}; bool bPaper = false;
	void Station()
	{
		const bool Cart = Pawn.Where == ECityWhere::Cart, Helm = Pawn.Where == ECityWhere::Helm, Gun = Pawn.Where == ECityWhere::Gun, Hook = Pawn.Where == ECityWhere::Crane;
		const float X = Width-Margin-218, Y = Height-Margin-70;
		Sheet(X,Y,218,70);
		if (Pawn.bFly)
		{
			const FCityDrone& Q = City.Drone; Print(FCityDrone::Name(Q.Head),X+12,Y+15,12,Cream,140); Print(FString::Printf(TEXT("%.0f%%"),Q.Charge*100),X+206,Y+15,12,Q.Charge < .3f ? Amber : Mint,60,1); Box(X+12,Y+28,194,1.5f,Rule); Box(X+12,Y+28,194*FMath::Clamp(Q.Charge,0.f,1.f),1.5f,Q.Charge < .3f ? Amber : Mint);
			Print(FString::Printf(TEXT("%.0f"),FMath::Max(0.f,Q.High())/100),X+12,Y+48,20,Cream,48); Print(TEXT("m up"),X+56,Y+50,11,Soft,58); Print(Q.Carry == 0 ? FString(TEXT("Fuel drum")) : Q.Carry > 0 ? FString(TEXT("Crate of parts")) : Q.Rounds > 0 ? FString::Printf(TEXT("%d rounds"),Q.Rounds) : FString::Printf(TEXT("%.0f m from you"),FVector::Dist2D(Q.P,Pawn.Feet())/100),X+206,Y+50,11,Q.Loaded() ? Amber : Soft,110,1);
		}
		else if (Cart || Helm)
		{
			const int32 Beacons = FMath::Max(0,City.Beacons());
			const int32 Drums = Cart ? Pawn.Drums() : 0;
			Print(Cart ? TEXT("TRUCK") : City.bHand ? TEXT("BY HAND") : City.bGo ? TEXT("AUTOPILOT") : TEXT("AUTOPILOT, HOLDING"),
				X+12,Y+15,12,Cart ? Cream : City.bHand ? Amber : Mint,190);
			Box(X+12,Y+28,194,1.5f,Rule);
			Print(Cart ? FString::Printf(TEXT("%.0f"),FMath::Abs(Pawn.CartV)*.036) : FString::Printf(TEXT("%.1f"),FMath::Abs(City.Drive.V)/100),
				X+12,Y+48,20,Cream,48);
			Print(Cart ? TEXT("km/h") : City.Drive.V < -5 ? TEXT("m/s back") : TEXT("m/s"),X+64,Y+50,11,Soft,58);
			if (Cart)
				{
				const double Has = Pawn.Truck.In(); const bool bNone = Pawn.Cargo.IsEmpty() && Has < 1;
				if (!Pawn.Cargo.IsEmpty()) Print(FString::Printf(TEXT("%d drum, %d crates"),Drums,Pawn.Cargo.Num()-Drums),X+206,Y+15,11,Amber,120,1);
				Box(X+12,Y+28,194*FMath::Clamp(Pawn.Truck.HP/100,0.f,1.f),1.5f,Pawn.Truck.HP < 35 ? Red : Mint); if (Pawn.Cargo.IsEmpty() && Pawn.Truck.Weighs() > .5) Print(FString::Printf(TEXT("Salvage %.0f of %.0f"),Pawn.Truck.Weighs(),Pawn.Truck.HoldMax()),X+206,Y+15,11,Amber,130,1);
				Print(bNone ? FString(TEXT("Empty")) : FString::Printf(TEXT("%.0f of %.0f"),Has,Pawn.Truck.Most()),X+206,Y+50,11,bNone ? Soft : Has >= Pawn.Truck.Most() - 1 ? Amber : Cream,110,1);
			}
			else
				Print(Beacons ? FString::Printf(TEXT("%d beacon%s"),Beacons,Beacons == 1 ? TEXT("") : TEXT("s")) : FString(TEXT("No beacons")),
					X+206,Y+50,11,Beacons ? Cream : Soft,80,1);
		}
		else if (Hook)
		{
			const FCityCrane& Q = City.Crane; const float Clear = FMath::Max(0.f,Q.Bottom()-Q.Floor(Q.Under()))/100;
			Print(Q.Load >= 0 ? FString(kCityThings[int32(Q.Finds[Q.Load].Kind)].Name) : Q.bGrab ? FString::Printf(TEXT("Bucket  %.0f of %.0f"),Q.InGrab(),Q.GrabMax()) : FString(TEXT("Salvage crane")),X+12,Y+15,13,Cream,194);
			Box(X+12,Y+28,194,1.5f,Rule);
			Print(FString::Printf(TEXT("%.1f"),Clear),X+12,Y+48,20,Cream,52);
			Print(Q.bGrab && Q.InBunk() >= 1 ? FString::Printf(TEXT("m clear, hopper %.0f"),Q.InBunk()) : FString(TEXT("m clear below")),X+66,Y+50,11,Soft,140);
		}
		else
		{
			const int32 Heavy = Gun ? City.HeavyThing() : -1;
			const int32 Ammo = Gun ? (Heavy >= 0 ? City.Things[Heavy].Mag : 0) : Pawn.Mag;
			const Round Caliber = Gun ? Round::R762 : Pawn.Mine();
			const Dye Brass = WCA::RoundColor(Caliber).ToFColorSRGB();
			const bool Low = Ammo <= (Gun ? 19 : Pawn.Hand().magazine/5);
			Print(Gun ? TEXT("Water-cooled gun, 1917") : UTF8_TO_TCHAR(Pawn.Hand().name),X+12,Y+15,13,Cream,194);
			Box(X+12,Y+28,194,1.5f,Rule);
			Box(X+12,Y+40,7,14,Brass);
			Box(X+12,Y+56,7,2,Brass);
			Quad({X+12,Y+40}, {X+14,Y+35}, {X+17,Y+35}, {X+19,Y+40},Brass);
			Print(!Gun && Pawn.Reload > 0 ? FString(TEXT("...")) : FString::FromInt(Ammo),X+27,Y+47,22,Low ? Red : Cream,Gun ? 80 : 48);
			if (Gun)
			{
				Gauge(X+12,Y+62,194,4,Pawn.Heat,Pawn.bHot ? Red : Amber);
				if (Pawn.bHot) Print(TEXT("COOLING"),X+206,Y+47,12,Red,90,1);
			}
			else
			{
				Print(FString::Printf(TEXT("/ %d"),Pawn.Pocket),X+78,Y+50,13,Soft,48);
				Print(Pawn.BoxN ? FString::Printf(TEXT("Bucket: %d"),Pawn.BoxN) : Cache.Names[int32(Caliber)],
					X+206,Y+50,12,Pawn.BoxN ? WCA::RoundColor(Pawn.Box).ToFColorSRGB() : Soft,76,1);
			}
			const Dye Hit = Pawn.KillMark > 0 ? Red : Cream;
			const float Gap = Gun ? 7+Pawn.Heat*8 : 5+Pawn.Spread*9;
			if (!Pawn.Aiming())
			{
				Sight(Mid-Gap-7,Horizon-1,7,2,Hit);
				Sight(Mid+Gap,Horizon-1,7,2,Hit);
				Sight(Mid-1,Horizon+Gap,2,7,Hit);
			}
			if (Pawn.HitMark > 0)
				for (float A : {-1.f,1.f}) for (float B : {-1.f,1.f})
					Quad({Mid+A*4,Horizon+B*6},{Mid+A*6,Horizon+B*4},{Mid+A*14,Horizon+B*12},{Mid+A*12,Horizon+B*14},Hit);
		}
		const float Room = X-Margin-12;
		if (Pawn.bFly) Strip(TEXT("[W A S D] Fly     [Space] Up     [C] Down     [E] Pick up or let go     [V] Nose camera     [N] Send it home"),Margin,Height-Margin-15,Room,Cream,Rule,12,false);
		else if (Helm) Strip(TEXT("[W S] Drive     [A D] Turn     [F] Autopilot     [Q] Set beacons     [Scroll] Bridge or outside view     [E] Leave the wheel"),
			Margin,Height-Margin-15,Room,Cream,Rule,12,false);
		else if (Hook) Strip(City.Crane.bGrab ? TEXT("[W A S D] Travel     [Space] Up     [Left mouse or C] Down     [E] Jaws     [R] Home and back     [Q] Change head     [Scroll] Zoom     [X] Leave") : City.Crane.Load < 0 ? TEXT("[W A S D] Travel     [Space] Up     [Left mouse or C] Down     [E] Hook on     [Q] Change head     [Scroll] Zoom     [X] Leave") : TEXT("[W A S D] Travel     [Space] Up     [Left mouse or C] Down     [Q R] Turn the load     [Scroll] Zoom     [E] Let go     [X] Leave"),
			Margin,Height-Margin-15,Room,Cream,Rule,12,false);
		else if (Pawn.Where == ECityWhere::Aboard)
			Strip(FString::Printf(TEXT("[Q] Route     [F] %s     [V] Reverse     [B] Build     [M] Map     [Tab] Requisitions"),City.bGo ? TEXT("Hold") : TEXT("Roll out")),
				Margin,Height-Margin-15,Room,Cream,Rule,12,false);
		else if (Cart) Strip(TEXT("[W A S D] Drive     [Shift] Faster     [Space] Brake     [Left mouse] Shovel     [E] Get out     [N] Drone     [M] Map     [Hold R] Winch home, without the cargo"),Margin,Height-Margin-15,Room,Cream,Rule,12,false);
		else if (!Gun) Strip(TEXT("[N] Drone     [M] Map     [Hold R] Winch home, without the cargo"),Margin,Height-Margin-15,Room,Cream,Rule,12,false);
	}
	void Sights()
	{
		// Name tags on what the lookout has found. Later ones step up out of the way of earlier ones.
		const auto* PC = Cast<APlayerController>(Pawn.GetController()); if (!PC || !(Mode.Sights.Num()+Mode.Spots.Num())) return;
		int32 VX = 0, VY = 0; PC->GetViewportSize(VX,VY); if (!VX || !VY) return;
		TArray<FVector4f,TInlineAllocator<20>> Taken;
		for (const auto* L : {&Mode.Sights,&Mode.Spots}) for (const auto& S : *L)
		{
			FVector2D At; if (!PC->ProjectWorldLocationToScreen(S.At,At)) continue;
			const float X = float(At.X/VX)*Width, Foot = float(At.Y/VY)*Height; const FString T = FString::Printf(TEXT("%s  %.0f m"),*S.Name,FVector2D::Distance(FVector2D(S.At),L == &Mode.Spots ? FVector2D(Pawn.Feet()) : City.Frame().P)/100);
			const float W = Span(T,11)+18; float Y = Foot-30; if (X < W*.5f+20 || X > Width-W*.5f-20 || Foot < 150 || Foot > Height-150) continue;
			for (int32 Try = 0; Try < 6; ++Try) { bool Clash = false; for (const auto& B : Taken) if (FMath::Abs(B.X-X) < (B.Z+W)*.5f+4 && FMath::Abs(B.Y-Y) < 23) { Clash = true; Y = B.Y-23; } if (!Clash) break; }
			if (Y < 140) continue; Taken.Add(FVector4f(X,Y,W,0)); Box(X-.75f,Y+10,1.5f,FMath::Max(2.f,Foot-Y-10),S.Tint); Sheet(X-W*.5f,Y-10,W,20,Enamel,5); Print(T,X,Y,11,S.Tint,W-8,.5f);
		}
	}
	void Finder()
	{
		const auto* PC = Cast<APlayerController>(Pawn.GetController());
		if (!Mode.bGoalMark || !PC) return;
		const FVector Delta = Mode.GoalAt-Pawn.Feet();
		const double Distance = Delta.Size()/100;
		if (Distance <= 3) return;
		int32 VX = 0, VY = 0;
		PC->GetViewportSize(VX,VY);
		if (!VX || !VY) return;
		FVector2D At;
		const bool Front = PC->ProjectWorldLocationToScreen(Mode.GoalAt,At);
		const bool Side = !Front || At.X < 0 || At.X > VX;
		const bool Right = Front ? At.X > VX : FRotator::NormalizeAxis(Delta.Rotation().Yaw-PC->GetControlRotation().Yaw) > 0;
		const float X = Side ? (Right ? Width-61 : 61) : FMath::Clamp(float(At.X/VX)*Width,61.f,Width-61);
		float Y = Side ? Horizon : FMath::Clamp(float(At.Y/VY)*Height-24,200.f,Height-207);
		// Reserve the sight, prompt stack, and the area occupied by a fresh docket.
		const bool InSight = FMath::Abs(X-Mid) < 76 && FMath::Abs(Y-Horizon) < 53;
		const bool InText = (!Pawn.Prompt.IsEmpty() || Mode.ToastAge < 3.4f || City.Hold == ECityHold::LastBite) &&
			FMath::Abs(X-Mid) < 606 && Y > Horizon+17 && Y < Horizon+190;
		if (InSight || InText)
			Y = Y < Horizon+64 ? Horizon-53 : Horizon+190;
		if (Mode.BannerAge < 3.2f && FMath::Abs(X-Mid) < 450) Y = FMath::Max(Y,251.f);
		Sheet(X-35,Y-13,70,26,Enamel,6);
		Print(FString::Printf(TEXT("%.0f m"),Distance),X,Y,12,Cream,58,.5f);
		if (Side)
		{
			const float Sign = Right ? 1.f : -1.f;
			Quad({X+Sign*36,Y-10},{X+Sign*47,Y},{X+Sign*36,Y+10},{X+Sign*36,Y},Amber);
		}
		else
		{
			Quad({X-12,Y+13},{X+12,Y+13},{X,Y+27},{X,Y+27},Black);
			Quad({X-9,Y+14},{X+9,Y+14},{X,Y+24},{X,Y+24},Amber);
		}
	}
	void Dispatch()
	{
		Strip(Mode.Goal,Mid,100,Width-644,Cream,Amber);
		const bool Warning = Pawn.PromptColor.G < .7f;
		Strip(Pawn.Prompt,Mid,Pawn.Where == ECityWhere::Crane ? Height-Margin-62 : Horizon+62,1100,Warning ? Red : Cream,Warning ? Red : Mint,14);
		if (Mode.ToastAge < 3.4f) Strip(Mode.ToastText,Mid,Pawn.Where == ECityWhere::Crane ? Height-Margin-100 : Horizon+100,1060,Amber,Amber);
		if (City.Hold == ECityHold::LastBite) Strip(TEXT("[F] BREAK THROUGH"),Mid,Horizon+138,400,Amber,Red,15);
		if (Mode.BannerAge < 3.2f && !Mode.Banner.IsEmpty())
		{
			const float Fall = Cache.bReduced ? 0 : FMath::Clamp(1.f-Mode.BannerAge/.14f,0.f,1.f);
			const float W = FMath::Min(736.f,FMath::Max(Span(Mode.Banner,21),Span(Mode.BannerNote,13))+64);
			const float X = Mid-W*.5f, Y = 145-15*Fall*Fall;
			Sheet(X+3,Y+4,W,68,Black);
			Sheet(X,Y,W,68,Cream);
			Box(X,Y,6,68,Amber);
			Slash(X+13,Y+13,Metal,2);
			Print(Mode.Banner,Mid,Y+20,21,Black,W-64,.5f);
			Print(Mode.BannerNote,Mid,Y+48,13,Metal,W-36,.5f);
		}
	}
	void Condition(double Now)
	{
		if (Pawn.Fade > 0) Box(0,0,Width,Height,Dye(0,0,0,uint8(255*FMath::Min(1.f,Pawn.Fade))));
		const float Hurt = FMath::Clamp(1.f-float(Now-Pawn.HurtAt)*1.4f,0.f,1.f);
		if (Hurt > 0 || Pawn.HP < 35)
		{
			const float Band = Hurt > 0 ? 15 : 5;
			const Dye Signal(209,46,18,uint8(154*Hurt+(Pawn.HP < 35 ? 88 : 0)));
			Box(0,0,Width,Band,Signal);
			Box(0,Height-Band,Width,Band,Signal);
			Box(0,Band,Band,Height-2*Band,Signal);
			Box(Width-Band,Band,Band,Height-2*Band,Signal);
		}
		if (Pawn.HP < 99)
		{
			const float X = Width-Margin-218, Y = Height-Margin-(Pawn.bBuild || Pawn.bPlan ? 152 : 99);
			const Dye Color = Pawn.HP < 35 ? Red : Cream;
			Sheet(X,Y,218,24);
			Box(X+10,Y+10,12,4,Color);
			Box(X+14,Y+6,4,12,Color);
			Gauge(X+31,Y+9,174,6,Pawn.HP/100,Color);
		}
	}
};
}

int32 SWCCityHud::OnPaint(const FPaintArgs& Args, const FGeometry& Whole, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 L, const FWidgetStyle& Style, bool bEnabled) const
{
	auto* P = Player();
	if (!P || !GM.IsValid() || !GM->City || !GM->Mobs || GM->Page != ECityPage::None || GM->bCam || P->bShop)
	{
		if (Instruments) Instruments->bResume = true;
		return SCompoundWidget::OnPaint(Args,Whole,Cull,Out,L,Style,bEnabled);
	}
	if (!Instruments) Instruments = MakeShared<DeckHud::FCache>();
	DeckHud::FCache& Cache = *Instruments;
	const double Start = Cache.bTime ? FPlatformTime::Seconds() : 0;
	const double Now = GM->GetWorld()->GetTimeSeconds();
	const AWCCity& City = *GM->City;
	Cache.Begin(Now,FMath::Clamp(float(City.InTray()/City.TrayMax()),0.f,1.f));
	const FVector2f Extent(Whole.GetLocalSize());
	const float Scale = FMath::Max(.01f,FMath::Min(Extent.X/1600,Extent.Y/900));
	const FVector2f Size = Extent/Scale;
	const FGeometry G = Whole.MakeChild(Size,FSlateLayoutTransform(Scale));
	DeckHud::FDials D{Cache,G,Out,L,Size.X,Size.Y,Size.X*.5f,Size.Y*.5f,City,*P,*GM.Get()};
	if (P->bMap)
	{
		D.Chart(); if (GM->ToastAge < 3.4f) D.Strip(GM->ToastText,D.Mid,64,900,DeckHud::Amber,DeckHud::Amber);
		if (P->HP < 99 || GM->GetWorld()->GetTimeSeconds()-P->HurtAt < .8) D.Condition(Now);
		FSlateDrawElement::MakeCustomVerts(Out,D.Layer,FSlateResourceHandle(),Cache.Verts,Cache.Indices,nullptr,0,0); return SCompoundWidget::OnPaint(Args,Whole,Cull,Out,D.Layer+2,Style,bEnabled);
	}
	D.Condition(Now);
	D.Tally();
	D.Watch();
	D.Neighbour();
	if (P->Where != ECityWhere::Ground && P->Where != ECityWhere::Cart && !P->bPlan && !P->Busy()) D.Bins();
	if (P->Open) D.Forge();
	else if (P->Panel == 1) D.Yard();
	else if (P->Panel == 2) D.Wardrobe();
	else if (P->bPaint) D.Paint();
	else if (P->bPlan) D.Road();
	else if (P->bBuild) D.Rack();
	else D.Station();
	if (!P->Busy()) { D.Sights(); D.Pinned(); D.Finder(); }
	D.Dispatch();
	FSlateDrawElement::MakeCustomVerts(Out,L,FSlateResourceHandle(),Cache.Verts,Cache.Indices,nullptr,0,0);
	const int32 Last = SCompoundWidget::OnPaint(Args,Whole,Cull,Out,L+2,Style,bEnabled);
	if (Cache.bTime)
	{
		const double Ms = 1000*(FPlatformTime::Seconds()-Start);
		Cache.TotalMs += Ms;
		Cache.PeakMs = FMath::Max(Cache.PeakMs,Ms);
		if (++Cache.Samples == 120)
		{
			UE_LOG(LogTemp,Display,TEXT("HUD PAINT 120 avg %.5f ms peak %.5f ms"),Cache.TotalMs/Cache.Samples,Cache.PeakMs);
			Cache.Samples = 0;
			Cache.TotalMs = Cache.PeakMs = 0;
		}
	}
	return Last;
}
