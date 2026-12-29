#include "City/CityHud.h"
#include "City/CityMobs.h"
#include "City/CityMode.h"
#include "City/CityPlayer.h"
#include "Game/WCFx.h"
#include "Game/WCPlayer.h"
#include "Camera/CameraComponent.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/GameUserSettings.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/ConfigCacheIni.h"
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
	GM = A._Game; SetVisibility(EVisibility::SelfHitTestInvisible); auto On = [this](ECityPage P) { return [this, P] { return GM.IsValid() && GM->Page == P ? EVisibility::SelfHitTestInvisible : EVisibility::Collapsed; }; }; auto Wrap = [](TSharedRef<SWidget> W) { return SNew(SDPIScaler).DPIScale(1.22f)[W]; };
	ChildSlot[SNew(SOverlay).Visibility(EVisibility::SelfHitTestInvisible)
		+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Fill)[SNew(SBox).Visibility_Lambda(On(ECityPage::Title))[Wrap(TitlePanel())]] + SOverlay::Slot().HAlign(HAlign_Fill).VAlign(VAlign_Fill)[SNew(SBox).Visibility_Lambda(On(ECityPage::Pick))[Wrap(PickPanel())]]
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)[SNew(SBox).Visibility_Lambda([this] { auto* P = Player(); return P && GM->Page == ECityPage::None && P->bShop ? EVisibility::SelfHitTestInvisible : EVisibility::Collapsed; })[Wrap(ShopPanel())]]
		+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Fill)[SNew(SBox).Visibility_Lambda(On(ECityPage::Pause))[Wrap(PausePanel())]] + SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Fill)[SNew(SBox).Visibility_Lambda(On(ECityPage::Settings))[Wrap(SettingsPanel())]] + SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Fill)[SNew(SBox).Visibility_Lambda(On(ECityPage::Report))[Wrap(ReportPanel())]]];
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
		if (c == 3) V->AddSlot().AutoHeight().Padding(4, 0, 4, 10)[SNew(SBox).WidthOverride(300).Visibility_Lambda([this] { return GM.IsValid() && GM->City && !GM->City->Found ? EVisibility::Visible : EVisibility::Collapsed; })[Label(TEXT("Nothing yet. Bring a crate of parts home in the cart and the bench can copy it."), 11, false, Dim * 1.25f)]];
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
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 12, 0, 12)[Label(TEXT("WASD walk or drive   Shift run   Space jump or brake   E use   Q plan the route   F roll or hold   V reverse   B build   C courier   Tab requisitions   R reload, hold to be winched home   T and G swap turret parts"), 11, false, Dim)] + SVerticalBox::Slot().AutoHeight()[Button([] { return FString(TEXT("Back")); }, [this] { GM->Back(); }, {}, 500)]]];
}
TSharedRef<SWidget> SWCCityHud::ReportPanel()
{
	TSharedRef<SVerticalBox> V = SNew(SVerticalBox); const FLinearColor InkOn(.012f, .017f, .02f), Soft(.12f, .13f, .13f); auto Row = [&](const TCHAR* Name, TFunction<FString()> F) { V->AddSlot().AutoHeight().Padding(0, 5)[SNew(SHorizontalBox) + SHorizontalBox::Slot().FillWidth(1)[SNew(STextBlock).Text(T(Name)).Font(Font(14)).ColorAndOpacity(Soft)] + SHorizontalBox::Slot().AutoWidth()[SNew(STextBlock).Font(Font(14, true)).ColorAndOpacity(InkOn).Text_Lambda([this, F] { return GM.IsValid() && GM->City ? T(F()) : FText(); })]]; };
	V->AddSlot().AutoHeight()[Label(TEXT("CITY 9 / FUEL RECEIPT"), 11, true, Soft)]; V->AddSlot().AutoHeight().Padding(0, 4, 0, 2)[Label(TEXT("FULL TANK"), 32, true, InkOn)]; V->AddSlot().AutoHeight().Padding(0, 0, 0, 18)[Label(TEXT("End of the proof of concept. The road goes on."), 13, false, Soft)];
	Row(TEXT("Distance driven"), [this] { return N(GM->City->Drive.Gone / 100) + TEXT(" m"); }); Row(TEXT("Rounds sorted"), [this] { return N(GM->City->Sorted); }); Row(TEXT("Sold to couriers"), [this] { return N(GM->City->Sold); }); Row(TEXT("Pushed aside for later"), [this] { return N(GM->City->Overboard); }); Row(TEXT("Visitors processed"), [this] { return N(GM->Kills); }); Row(TEXT("Of those, driven over"), [this] { return N(GM->Mobs->Crushed); }); Row(TEXT("Shots fired"), [this] { return N(double(GM->City->ShotsFired)); }); Row(TEXT("Time"), [this] { return FString::Printf(TEXT("%d:%02d"), int32(GM->Played / 60), int32(GM->Played) % 60); });
	V->AddSlot().AutoHeight().Padding(0, 24, 0, 0)[Button([] { return FString(TEXT("Keep driving")); }, [this] { GM->Resume(); }, {}, 400)]; V->AddSlot().AutoHeight()[Button([] { return FString(TEXT("Start again")); }, [this] { GM->Restart(); }, {}, 400)]; V->AddSlot().AutoHeight()[Button([] { return FString(TEXT("Return to title")); }, [this] { GM->ToTitle(); }, {}, 400)];
	return SNew(SBox).Padding(FMargin(0, 40, 80, 40)).VAlign(VAlign_Center)[SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(.80f, .75f, .64f, 1)).Padding(FMargin(34, 30))[SNew(SBox).WidthOverride(400)[V]]];
}

int32 SWCCityHud::OnPaint(const FPaintArgs& Args, const FGeometry& Whole, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 L, const FWidgetStyle& Style, bool bEnabled) const
{
	auto* P = Player(); if (!P || !GM.IsValid() || !GM->City || GM->Page != ECityPage::None || GM->bCam) return SCompoundWidget::OnPaint(Args, Whole, Cull, Out, L, Style, bEnabled);
	constexpr float Big = 1.25f; const FGeometry G = Whole.MakeChild(Whole.GetLocalSize() / Big, FSlateLayoutTransform(Big)); const AWCCity* C = GM->City; const FVector2D Z = FVector2D(G.GetLocalSize()); const TSharedRef<FSlateFontMeasure> Meas = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	auto Rect = [&](double X, double Y, double W, double H, const FLinearColor& Cl) { FSlateDrawElement::MakeBox(Out, L, G.ToPaintGeometry(FVector2f(float(W), float(H)), FSlateLayoutTransform(FVector2f(float(X), float(Y)))), White(), ESlateDrawEffect::None, Cl); }; auto Wide = [&](const FString& S, int32 Size, bool bBold) { return FVector2D(Meas->Measure(S, Font(Size, bBold))); };
	auto Text = [&](const FString& S, double X, double Y, int32 Size, bool bBold, const FLinearColor& Cl, double Al = 0) { const FSlateFontInfo F = Font(Size, bBold); const FVector2D M = Wide(S, Size, bBold); const FVector2f At(float(X - M.X * Al), float(Y)); FSlateDrawElement::MakeText(Out, L + 1, G.ToPaintGeometry(FVector2f(M), FSlateLayoutTransform(At + FVector2f(1, 1))), S, F, ESlateDrawEffect::None, FLinearColor(0, 0, 0, .7f * Cl.A)); FSlateDrawElement::MakeText(Out, L + 2, G.ToPaintGeometry(FVector2f(M), FSlateLayoutTransform(At)), S, F, ESlateDrawEffect::None, Cl); };
	auto Bar = [&](double X, double Y, double W, double H, double F, const FLinearColor& Cl) { Rect(X, Y, W, H, FLinearColor(0, 0, 0, .65f)); Rect(X, Y, W * FMath::Clamp(F, 0., 1.), H, Cl); }; auto Plate = [&](const FString& S, double X, double Y, int32 Size, bool bBold, const FLinearColor& Cl, double Al = 0) { const FVector2D M = Wide(S, Size, bBold); Rect(X - M.X * Al - 10, Y - 5, M.X + 20, M.Y + 10, FLinearColor(.0085f, .0125f, .0143f, .80f)); Text(S, X, Y, Size, bBold, Cl, Al); };
	const double Now = GM->GetWorld()->GetTimeSeconds(), CX = Z.X * .5, CY = Z.Y * .5, ML = Z.X * .022, MT = Z.Y * .034; auto* PC = Cast<APlayerController>(P->GetController()); if (P->Fade > 0) Rect(0, 0, Z.X, Z.Y, FLinearColor(0, 0, 0, FMath::Min(1.f, P->Fade))); const float Hurt = float(FMath::Clamp(1 - (Now - P->HurtAt) * 1.4, 0., 1.)); if (Hurt > 0) { const FLinearColor R(.6f, .02f, .01f, Hurt * .35f); Rect(0, 0, Z.X, 46, R); Rect(0, Z.Y - 46, Z.X, 46, R); Rect(0, 0, 46, Z.Y, R); Rect(Z.X - 46, 0, 46, Z.Y, R); }

	if (!P->bShop)
	{
		// Top left: what the city has done, what it has, how far it can go.
		Rect(ML, MT, 292, 118, Ink); Text(TEXT("SORTED"), ML + 14, MT + 9, 10, true, Dim); Text(N(C->Sorted), ML + 14, MT + 22, 25, true, Paper); Text(TEXT("$") + N(C->Money), ML + 278, MT + 12, 15, true, FMath::Lerp(Green, Paper, float(FMath::Clamp(1 - (Now - C->MoneyFlash) * 4, 0., 1.))), 1); Text(N(C->Xp) + TEXT(" XP"), ML + 278, MT + 35, 12, true, Paper, 1);
		const int32 Legs = FMath::RoundToInt32(C->FuelMax / AWCCity::FuelLeg); const double Wl = (264. - 4 * (Legs - 1)) / Legs; for (int32 i = 0; i < Legs; ++i) Bar(ML + 14 + i * (Wl + 4), MT + 64, Wl, 8, C->Fuel / AWCCity::FuelLeg - i, C->Fuel < 3500 ? Fault : Focus); Text(FString::Printf(TEXT("Fuel  %.0f m"), C->Fuel / 100), ML + 14, MT + 77, 11, false, C->Fuel < 3500 ? Fault : Paper);
		static const TCHAR* Hd[] = {TEXT("Rolling"), TEXT("No route"), TEXT("Holding"), TEXT("Waiting for you"), TEXT("Blocked"), TEXT("Out of fuel"), TEXT("Locked down"), TEXT("Reversing")}; Text(C->Hold == ECityHold::None ? FString::Printf(TEXT("%.1f m/s"), C->Drive.V / 100) : FString(Hd[int(C->Hold)]), ML + 278, MT + 77, 11, true, C->Hold == ECityHold::None ? Paper : Focus, 1); const double Tr = C->InTray() / C->TrayMax(); Text(TEXT("Tray"), ML + 14, MT + 95, 10, false, Dim); Bar(ML + 48, MT + 100, 230, 6, Tr, C->bShoesUp ? Fault : Tr > .6 ? Focus : Dim);
		// Top centre: who has noticed.
		const double HW = 330, HX = CX - HW / 2; Rect(HX, MT, HW, 58, Ink); const FLinearColor HC = C->Heat < 25 ? FLinearColor(.42f, .56f, .6f) : C->Heat < 55 ? Focus : Fault; Text(AWCCityMode::HeatName(C->Heat), HX + 14, MT + 7, 13, true, HC); if (GM->Mobs->Aboard()) Text(FString::Printf(TEXT("%d aboard"), GM->Mobs->Aboard()), HX + HW - 14, MT + 9, 12, true, Fault, 1); Bar(HX + 14, MT + 29, HW - 28, 7, C->Heat / 100, HC); Text(TEXT("Control house"), HX + 14, MT + 39, 9, false, Dim); Bar(HX + 100, MT + 43, HW - 114, 5, C->HouseHP / C->HouseMax(), C->HouseHP < C->HouseMax() * .35f ? Fault : Paper * .7f);
		if (!GM->Goal.IsEmpty()) { Plate(GM->Goal, ML + 14, MT + 132, 13, true, Paper); Rect(ML, MT + 127, 3, 30, Focus); }
		if (GM->bGoalMark && PC) { FVector2D At; int32 VX = 1, VY = 1; PC->GetViewportSize(VX, VY); const float D = float(FVector::Dist(GM->GoalAt, P->Feet()) / 100); if (D > 3) { if (PC->ProjectWorldLocationToScreen(GM->GoalAt, At)) { const double X = FMath::Clamp(At.X / VX, .04, .96) * Z.X, Y = FMath::Clamp(At.Y / VY, X < ML + 560 ? .30 : .16, .80) * Z.Y; for (int32 i = 0; i < 9; ++i) Rect(X - 9 + i, Y + i * 1.4, 18 - i * 2, 2, Focus); Plate(FString::Printf(TEXT("%.0f m"), D), X, Y - 28, 11, true, Paper, .5); } else { const bool bR = FRotator::NormalizeAxis((GM->GoalAt - P->Feet()).Rotation().Yaw - PC->GetControlRotation().Yaw) > 0; const double X = bR ? Z.X - 40 : 40; for (int32 i = 0; i < 11; ++i) Rect(bR ? X + i * 1.5 : X - i * 1.5, CY - 11 + i, 2, 22 - i * 2, Focus); } } }

		// Right: the bins, while aboard.
		if (P->Where != ECityWhere::Ground && P->Where != ECityWhere::Cart && !P->bPlan)
		{
			int32 Rows = 0; for (int32 k = 0; k < 5; ++k) Rows += C->Known[int(AWCCity::BinRound(k))]; const double RX = Z.X - ML - 196; double Wo = 0; const double Sp = C->Surplus(&Wo); Rect(RX, MT, 196, 34 + Rows * 21 + 22, Ink); Text(TEXT("IN THE BINS"), RX + 12, MT + 8, 9, true, Dim); double Y = MT + 26; for (int32 k = 0; k < 5; ++k) { const Round R = AWCCity::BinRound(k); if (!C->Known[int(R)]) continue; Rect(RX + 12, Y + 3, 4, 12, WCA::RoundColor(R)); Text(WCA::RoundName(R).ToString(), RX + 24, Y, 11, false, Paper); Text(N(C->Bins[int(R)]), RX + 184, Y, 11, true, Paper, 1); Y += 21; }
			static const TCHAR* Sk[] = {TEXT(""), TEXT("Courier inbound"), TEXT("Courier loading"), TEXT("Courier away")}; Text(C->Skiff != ECitySkiff::Away ? FString(Sk[int(C->Skiff)]) : Sp < 200 ? FString(TEXT("Nothing spare to sell")) : FString::Printf(TEXT("[C] Sell %s for $%s"), *N(Sp), *N(Wo)), RX + 12, Y + 4, 11, true, C->Skiff != ECitySkiff::Away ? Focus : Sp < 200 ? Dim : Green);
		}
		if (P->bPlan)
		{
			// What this road is worth.
			const FCityPreview& V = GM->Way; const double W2 = 470, X = CX - W2 / 2, Y = Z.Y - MT - 118; Rect(X, Y, W2, 92, Ink); const bool bBad = V.Blocked >= 0; Text(bBad ? TEXT("A CORNER WILL NOT CLEAR") : V.bDry ? TEXT("NOT ENOUGH FUEL FOR ALL OF IT") : TEXT("THE ROAD AHEAD"), X + 14, Y + 9, 13, true, bBad ? Fault : V.bDry ? Blue : Focus); Text(FString::Printf(TEXT("%.0f m"), V.Length / 100), X + W2 - 14, Y + 9, 13, true, Paper, 1); Text(FString::Printf(TEXT("About %s rounds"), *N(FMath::RoundToDouble(V.Rounds / 100) * 100)), X + 14, Y + 35, 12, true, Paper); Text(V.Heavy > 50 ? FString::Printf(TEXT("%s of them heavy"), *N(V.Heavy)) : FString(TEXT("Nothing heavy. Look for deeper ground.")), X + W2 - 14, Y + 35, 12, false, V.Heavy > 50 ? WCA::RoundColor(Round::R762) : Dim, 1); Text(FString::Printf(TEXT("Fuel left after: %.0f m"), FMath::Max(0., C->Fuel - V.Length) / 100), X + 14, Y + 61, 11, false, V.bDry ? Blue : Dim); Text(FString::Printf(TEXT("%d of 4 beacons set"), FMath::Max(0, C->Route.Num() - C->Drive.Leg)), X + W2 - 14, Y + 61, 11, false, Dim, 1);
			Plate(TEXT("[Mouse] Move     [Wheel] Turn     [Shift + Wheel] Height     [Left mouse] Set beacon     [X] Remove last     [F] Roll out     [Right mouse] Done"), CX, Z.Y - MT - 14, 11, false, Dim, .5); Rect(CX - 1, CY - 9, 2, 18, Paper); Rect(CX - 9, CY - 1, 18, 2, Paper);
		}
		else if (P->bBuild)
		{
			const int32 n = P->Kit.Num(); const double W2 = 118, X = CX - n * (W2 + 4) / 2, Y = Z.Y - MT - 82; for (int32 i = 0; i < n; ++i) { const FCityPick& K = P->Kit[i]; const bool bS = i == P->Slot && P->Held < 0; const double x = X + i * (W2 + 4); Rect(x, Y, W2, 48, bS ? FLinearColor(.20f, .135f, .035f, .98f) : Ink); Rect(x, Y, W2, 3, bS ? Focus : K.R == Round::Count ? Faint : WCA::RoundColor(K.R)); Text(FString::Printf(TEXT("%d"), i + 1), x + 8, Y + 9, 10, false, Dim); FString Nm = K.R == Round::Count ? FString(kCityThings[int(K.Kind)].Name) : WCA::RoundName(K.R).ToString(); Text(Nm, x + 22, Y + 8, 10, true, Paper); Text(FString::Printf(TEXT("%d to place"), K.N), x + 22, Y + 26, 10, false, Green); }
			Plate(TEXT("[1-9] Choose     [Wheel] Turn     [Left mouse] Place     [Shift] Finer steps     [B] Done"), CX, Z.Y - MT - 14, 11, false, Dim, .5); Rect(CX - 2, CY - 2, 4, 4, P->bPutOk ? Green : Fault);
		}
		else
		{
			const bool bGun = P->Where == ECityWhere::Gun; const double BX = Z.X - ML - 226, BY = Z.Y - MT - 82;
			if (P->Where == ECityWhere::Cart) { Rect(BX, BY, 226, 82, Ink); Text(TEXT("Cart"), BX + 12, BY + 8, 12, true, Paper); Text(FString::Printf(TEXT("%.0f"), FMath::Abs(P->CartV) * .036), BX + 12, BY + 28, 26, true, Paper); Text(TEXT("km/h"), BX + 62, BY + 43, 11, false, Dim); Text(P->Cargo.IsEmpty() ? FString(TEXT("Empty")) : FString::Printf(TEXT("%d drum, %d crates"), P->Drums(), P->Cargo.Num() - P->Drums()), BX + 214, BY + 43, 11, true, P->Cargo.IsEmpty() ? Dim : Focus, 1); }
			else if (P->Where == ECityWhere::Helm) { Rect(BX, BY, 226, 82, Ink); Text(C->bHand ? TEXT("By hand") : C->bGo ? TEXT("Autopilot") : TEXT("Autopilot, holding"), BX + 12, BY + 8, 12, true, C->bHand ? Focus : Green); Text(FString::Printf(TEXT("%.1f"), FMath::Abs(C->Drive.V) / 100), BX + 12, BY + 28, 26, true, Paper); Text(C->Drive.V < -5 ? TEXT("m/s back") : TEXT("m/s"), BX + 72, BY + 43, 11, false, Dim); const int32 Lf = FMath::Max(0, C->Route.Num() - C->Drive.Leg); Text(Lf ? FString::Printf(TEXT("%d beacon%s"), Lf, Lf == 1 ? TEXT("") : TEXT("s")) : FString(TEXT("No beacons")), BX + 214, BY + 43, 11, true, Lf ? Paper : Dim, 1); }
			else if (bGun) { const int32 h = C->HeavyThing(), n = h >= 0 ? C->Things[h].Mag : 0; Rect(BX, BY, 226, 82, Ink); Text(TEXT("Water-cooled gun, 1917"), BX + 12, BY + 8, 12, true, Paper); Rect(BX + 12, BY + 34, 4, 26, WCA::RoundColor(Round::R762)); Text(N(n), BX + 24, BY + 28, 22, true, n < 20 ? Fault : Paper); Bar(BX + 12, BY + 67, 202, 6, P->Heat, P->bHot ? Fault : FMath::Lerp(Dim, Fault, P->Heat)); if (P->bHot) Text(TEXT("COOLING"), BX + 214, BY + 40, 10, true, Fault, 1); }
			else { const auto& D = P->Hand(); Rect(BX, BY, 226, 82, Ink); Text(UTF8_TO_TCHAR(D.name), BX + 12, BY + 8, 12, true, Paper); Rect(BX + 12, BY + 38, 4, 30, WCA::RoundColor(P->Mine())); Text(P->Reload > 0 ? FString(TEXT("...")) : N(P->Mag), BX + 24, BY + 31, 26, true, P->Mag <= D.magazine / 5 ? Fault : Paper); Text(FString::Printf(TEXT("/ %d"), P->Pocket), BX + 74, BY + 45, 13, false, Dim); Text(P->BoxN ? FString::Printf(TEXT("Bucket: %d"), P->BoxN) : WCA::RoundName(P->Mine()).ToString(), BX + 214, BY + 46, 11, P->BoxN > 0, P->BoxN ? WCA::RoundColor(P->Box) : Dim, 1); }
			if (P->HP < 99) { Rect(BX, BY - 18, 226, 12, Ink); Bar(BX + 3, BY - 15, 220, 6, P->HP / 100, P->HP < 35 ? Fault : Paper); } if (P->Where != ECityWhere::Cart && P->Where != ECityWhere::Helm) { const FLinearColor K = P->KillMark > 0 ? Fault : Paper; const double q = bGun ? 7 + P->Heat * 8 : 5 + P->Spread * 9; if (!P->Aiming()) { Rect(CX - q - 7, CY - 1, 7, 2, K); Rect(CX + q, CY - 1, 7, 2, K); Rect(CX - 1, CY + q, 2, 7, K); } if (P->HitMark > 0) for (int32 a = 0; a < 4; ++a) { const double sx = a & 1 ? 1 : -1, sy = a & 2 ? 1 : -1; for (int32 k = 0; k < 5; ++k) Rect(CX + sx * (5 + k * 2) - 1, CY + sy * (5 + k * 2) - 1, 2, 2, K); } }
			if (P->Where == ECityWhere::Helm) Plate(TEXT("[W S] Drive     [A D] Turn     [F] Autopilot     [Q] Set beacons     [Scroll] Bridge or outside view     [E] Leave the wheel"), ML + 10, Z.Y - MT - 14, 11, false, Dim); else if (P->Where == ECityWhere::Aboard) Plate(FString::Printf(TEXT("[Q] Route     [F] %s     [V] Reverse     [B] Build     [Tab] Requisitions"), C->bGo ? TEXT("Hold") : TEXT("Roll out")), ML + 10, Z.Y - MT - 14, 11, false, Dim); else if (P->Where != ECityWhere::Gun) Plate(TEXT("[Hold R] Winch home, without the cargo"), ML + 10, Z.Y - MT - 14, 11, false, Dim);
		}
		if (!P->Prompt.IsEmpty()) Plate(P->Prompt, CX, P->Where == ECityWhere::Gun ? Z.Y - MT - 50 : CY + 52, 13, true, P->PromptColor, .5); if (C->Hold == ECityHold::LastBite && int32(Now * 2) % 3) Plate(TEXT("[F] BREAK THROUGH"), CX, Z.Y * .72, 18, true, Focus, .5);
		if (GM->ToastAge < 3.4f) { const float A = FMath::Clamp((3.4f - GM->ToastAge) * 2, 0.f, 1.f); Plate(GM->ToastText, CX, Z.Y * .66, 13, true, FLinearColor(1.f, .72f, .35f, A), .5); }
		if (GM->BannerAge < 3.2f) { const float A = FMath::Clamp(FMath::Min(GM->BannerAge * 4, (3.2f - GM->BannerAge) * 2), 0.f, 1.f); const double W = FMath::Max(Wide(GM->Banner, 27, true).X, Wide(GM->BannerNote, 13, false).X) + 50, Y = Z.Y * .185; Rect(CX - W / 2, Y - 8, W, 76, FLinearColor(.0085f, .0125f, .0143f, .78f * A)); Rect(CX - W / 2, Y - 8, W, 2, FLinearColor(Focus.R, Focus.G, Focus.B, A)); Text(GM->Banner, CX, Y, 27, true, FLinearColor(Paper.R, Paper.G, Paper.B, A), .5); Text(GM->BannerNote, CX, Y + 42, 13, false, FLinearColor(Focus.R, Focus.G, Focus.B, A), .5); }
	}
	return SCompoundWidget::OnPaint(Args, Whole, Cull, Out, L + 4, Style, bEnabled);
}
