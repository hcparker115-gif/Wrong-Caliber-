#include "Game/WCHud.h"
#include "Misc/ConfigCacheIni.h"
#include "Game/WCAssets.h"
#include "Game/WCFx.h"
#include "Game/WCGameMode.h"
#include "Game/WCPlayer.h"
#include "Camera/CameraComponent.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/GameUserSettings.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Rendering/DrawElements.h"
#include "Rendering/SlateRenderer.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Layout/SScaleBox.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Input/SSlider.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SDPIScaler.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/Layout/SSpacer.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

using namespace wc;
#define WCTEXT(S) FText::FromString(S)

namespace
{
	const FLinearColor Paper(.83f, .77f, .66f), Dim(.44f, .49f, .50f), Ink(.0085f, .0125f, .0143f, .90f), InkSolid(.0085f, .0125f, .0143f, .97f), Focus(.91f, .56f, .11f), Fault(1.f, .245f, .165f), Green(.40f, .74f, .32f), Faint(.10f, .115f, .12f, 1);
	const FLinearColor HeatCol[] = {FLinearColor(.22f, .30f, .33f), FLinearColor(.68f, .51f, .22f), FLinearColor(.85f, .28f, .075f), FLinearColor(.87f, .127f, .067f)};
	FSlateFontInfo Font(int32 Size, bool bBold = false) { return FCoreStyle::GetDefaultFontStyle(bBold ? "Bold" : "Regular", Size); }
	const FSlateBrush* White() { return FCoreStyle::Get().GetBrush("WhiteBrush"); }
	FString N(int64 V) { return FText::AsNumber(V).ToString(); }
	FString U(const char* S) { return FString(UTF8_TO_TCHAR(S)); }
	TSharedRef<STextBlock> Label(const FString& S, int32 Size, bool bBold, const FLinearColor& C) { return SNew(STextBlock).Text(WCTEXT(S)).Font(Font(Size, bBold)).ColorAndOpacity(C).AutoWrapText(true); }
	// What goes on the planning strip, in the order a yard gets built. The first nine have number keys.
	const Kind Palette[] = {Kind::Wall, Kind::T556, Kind::T9, Kind::TSlug, Kind::TMG, Kind::THeavy, Kind::TGL, Kind::Hopper, Kind::Bay, Kind::Belt, Kind::Gate, Kind::Splitter, Kind::Digger, Kind::Scrap};
}

AWCPlayer* SWCHud::Player() const { return GM.IsValid() ? Cast<AWCPlayer>(UGameplayStatics::GetPlayerPawn(GM.Get(), 0)) : nullptr; }

void SWCHud::Construct(const FArguments& A)
{
	GM = A._Game; SetVisibility(EVisibility::SelfHitTestInvisible);
	auto On = [this](EWCPage P) { return [this, P] { return GM.IsValid() && GM->Page == P ? EVisibility::SelfHitTestInvisible : EVisibility::Collapsed; }; };
	auto Play = [this](TFunction<bool(AWCPlayer*)> F) { return [this, F] { auto* P = Player(); return P && GM->Page == EWCPage::None && F(P) ? EVisibility::SelfHitTestInvisible : EVisibility::Collapsed; }; };
	ChildSlot[SNew(SOverlay).Visibility(EVisibility::SelfHitTestInvisible)
		+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Fill)[SNew(SBox).Visibility_Lambda(On(EWCPage::Title))[SNew(SDPIScaler).DPIScale(1.22f)[TitlePanel()]]]
		+ SOverlay::Slot().HAlign(HAlign_Fill).VAlign(VAlign_Fill)[SNew(SBox).Visibility_Lambda(On(EWCPage::Choose))[SNew(SDPIScaler).DPIScale(1.22f)[ChoosePanel()]]]
		+ SOverlay::Slot().HAlign(HAlign_Fill).VAlign(VAlign_Bottom)[SNew(SBox).Visibility_Lambda(Play([](AWCPlayer* P) { return P->bPlan; }))[SNew(SDPIScaler).DPIScale(1.22f)[BuildPanel()]]]
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)[SNew(SBox).Visibility_Lambda(Play([](AWCPlayer* P) { return P->bShopOpen; }))[SNew(SDPIScaler).DPIScale(1.22f)[ShopPanel()]]]
		+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Fill)[SNew(SBox).Visibility_Lambda(On(EWCPage::Pause))[SNew(SDPIScaler).DPIScale(1.22f)[PausePanel()]]]
		+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Fill)[SNew(SBox).Visibility_Lambda(On(EWCPage::Settings))[SNew(SDPIScaler).DPIScale(1.22f)[SettingsPanel()]]]
		+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Fill)[SNew(SBox).Visibility_Lambda(On(EWCPage::Report))[SNew(SDPIScaler).DPIScale(1.22f)[ReportPanel()]]]];
}

TSharedRef<SWidget> SWCHud::Button(TFunction<FString()> Text, TFunction<void()> Do, TFunction<bool()> Can, float Width, TFunction<FString()> Sub)
{
	TSharedPtr<SButton> B; auto Ok = [Can] { return !Can || Can(); };
	TSharedRef<SVerticalBox> V = SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight()[SNew(STextBlock).Text_Lambda([Text] { return WCTEXT(Text()); }).Font(Font(15, true)).ColorAndOpacity_Lambda([Ok] { return FSlateColor(Ok() ? Paper : Dim); })];
	if (Sub) V->AddSlot().AutoHeight().Padding(0, 2, 0, 0)[SNew(STextBlock).Text_Lambda([Sub] { return WCTEXT(Sub()); }).Font(Font(10)).AutoWrapText(true).ColorAndOpacity(Dim)];
	SAssignNew(B, SButton).ButtonStyle(FCoreStyle::Get(), "NoBorder").ContentPadding(0).IsFocusable(false).OnHovered_Lambda([this, Ok] { if (GM.IsValid() && GM->Fx && Ok()) GM->Fx->PlayUI(TEXT("XP_Tick"), .06f); })
		.OnClicked_Lambda([Do, Ok, this] { if (Ok()) { if (GM.IsValid() && GM->Fx) GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .16f); Do(); } return FReply::Handled(); });
	TWeakPtr<SButton> W = B; B->SetContent(SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().AutoWidth()[SNew(SBorder).BorderImage(White()).Padding(FMargin(2, 0)).BorderBackgroundColor_Lambda([W, Ok] { return FSlateColor(W.IsValid() && W.Pin()->IsHovered() && Ok() ? Focus : Faint); })[SNew(SSpacer).Size(FVector2D(2, 46))]]
		+ SHorizontalBox::Slot().FillWidth(1)[SNew(SBorder).BorderImage(White()).Padding(FMargin(16, 11)).VAlign(VAlign_Center).BorderBackgroundColor_Lambda([W, Ok] { return FSlateColor(W.IsValid() && W.Pin()->IsHovered() && Ok() ? FLinearColor(.075f, .078f, .072f, .98f) : FLinearColor(.022f, .028f, .031f, .94f)); })[V]]);
	return SNew(SBox).WidthOverride(Width).Padding(FMargin(0, 3))[B.ToSharedRef()];
}

TSharedRef<SWidget> SWCHud::TitlePanel()
{
	auto Sure = [this] { return FPlatformTime::Seconds() < SureUntil; };
	return SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(.0085f, .0125f, .0143f, .80f)).Padding(FMargin(76, 0, 60, 0)).VAlign(VAlign_Center)[SNew(SBox).WidthOverride(500)[SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()[Label(TEXT("WRONG\nCALIBER"), 62, true, Paper)]
		+ SVerticalBox::Slot().AutoHeight().Padding(2, 10, 0, 0)[SNew(SBox).WidthOverride(120).HeightOverride(4).HAlign(HAlign_Left)[SNew(SBorder).BorderImage(White()).BorderBackgroundColor(Focus)[SNew(SSpacer).Size(FVector2D(120, 4))]]]
		+ SVerticalBox::Slot().AutoHeight().Padding(2, 14, 0, 0)[Label(TEXT("DEPOT 9 / AMMUNITION RECOVERY"), 13, true, Dim)]
		+ SVerticalBox::Slot().AutoHeight().Padding(2, 4, 0, 40)[Label(TEXT("One vacancy. Filled."), 13, false, Dim)]
		+ SVerticalBox::Slot().AutoHeight()[SNew(SBox).Visibility_Lambda([this] { return GM.IsValid() && GM->HasSave() ? EVisibility::SelfHitTestInvisible : EVisibility::Collapsed; })[Button([] { return FString(TEXT("Continue shift")); }, [this] { GM->Resume(); }, {}, 340,
			[this] { return GM.IsValid() ? FString::Printf(TEXT("%s of %s sorted, %d minutes in"), *N(GM->Rules.Get().sorted), *N(kPile), int32(GM->Rules.Get().time / 60)) : FString(); })]]
		+ SVerticalBox::Slot().AutoHeight()[Button([this, Sure] { return FString(Sure() ? TEXT("This replaces your shift. Click again") : TEXT("New shift")); }, [this, Sure] { if (GM->HasSave() && !Sure()) SureUntil = FPlatformTime::Seconds() + 4; else { SureUntil = 0; GM->NewShift(); } })]
		+ SVerticalBox::Slot().AutoHeight()[Button([] { return FString(TEXT("Settings")); }, [this] { GM->OpenPage(EWCPage::Settings); })]
		+ SVerticalBox::Slot().AutoHeight()[Button([] { return FString(TEXT("Quit")); }, [this] { UKismetSystemLibrary::QuitGame(GM.Get(), nullptr, EQuitPreference::Quit, false); })]]];
}

TSharedRef<SWidget> SWCHud::ChoosePanel()
{
	static const TCHAR* Name[] = {TEXT("5.56"), TEXT("9 mm"), TEXT("12 GA SLUG")}; static const TCHAR* What[] = {TEXT("Surplus rifle"), TEXT("Service pistol"), TEXT("Break-action")};
	static const TCHAR* Line[] = {TEXT("Reach the far fence. Save the walk."), TEXT("Less noise. More paperwork per magazine."), TEXT("Best served in a straight line.")}; static const TCHAR* End[] = {TEXT("Ends in a light machine gun"), TEXT("Ends in an MP5"), TEXT("Ends in a drum-fed automatic")};
	TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox);
	for (int32 k = 0; k < 3; ++k)
	{
		TSharedPtr<SButton> B; const FLinearColor C = WCA::RoundColor(Round(k));
		SAssignNew(B, SButton).ButtonStyle(FCoreStyle::Get(), "NoBorder").ContentPadding(0).IsFocusable(false).OnHovered_Lambda([this, k] { if (GM.IsValid()) { GM->PickHover = k; GM->Fx->PlayUI(TEXT("XP_Tick"), .08f); } }).OnClicked_Lambda([this, k] { if (GM.IsValid()) GM->Pick(k); return FReply::Handled(); })
		[SNew(SBorder).BorderImage(White()).Padding(FMargin(0)).BorderBackgroundColor_Lambda([this, k] { return FSlateColor(GM.IsValid() && GM->PickHover == k ? FLinearColor(.055f, .058f, .054f, .97f) : Ink); })[SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight()[SNew(SBorder).BorderImage(White()).BorderBackgroundColor_Lambda([this, k, C] { return FSlateColor(GM.IsValid() && GM->PickHover == k ? C : C * .35f); })[SNew(SSpacer).Size(FVector2D(10, 5))]]
			+ SVerticalBox::Slot().AutoHeight().Padding(20, 14, 20, 0)[Label(Name[k], 28, true, Paper)] + SVerticalBox::Slot().AutoHeight().Padding(20, 2, 20, 0)[Label(What[k], 14, true, C * .75f + FLinearColor(.1f, .1f, .1f))]
			+ SVerticalBox::Slot().AutoHeight().Padding(20, 10, 20, 0)[Label(Line[k], 12, false, Paper)] + SVerticalBox::Slot().AutoHeight().Padding(20, 4, 20, 18)[Label(End[k], 11, false, Dim)]]];
		Row->AddSlot().AutoWidth().Padding(9, 0)[SNew(SBox).WidthOverride(330)[B.ToSharedRef()]];
	}
	return SNew(SOverlay).Visibility(EVisibility::SelfHitTestInvisible)
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Top).Padding(0, 54, 0, 0)[SNew(SBorder).BorderImage(White()).BorderBackgroundColor(Ink).Padding(FMargin(34, 16))[SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[SNew(STextBlock).Text(WCTEXT(TEXT("SELECT STANDARD ISSUE"))).Font(Font(28, true)).ColorAndOpacity(Paper)] + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0, 4, 0, 0)[SNew(STextBlock).Text(WCTEXT(TEXT("One of each would be excessive."))).Font(Font(13)).ColorAndOpacity(Dim)]]]
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0, 0, 0, 40)[SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight()[Row]
			+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0, 14, 0, 0)[SNew(SBorder).BorderImage(White()).BorderBackgroundColor(Ink).Padding(FMargin(16, 7))[SNew(STextBlock).Text(WCTEXT(TEXT("Includes one matching turret, one hopper, three sections of wall and one bucket.     [Esc] Back"))).Font(Font(11)).ColorAndOpacity(Dim)]]];
}

TSharedRef<SWidget> SWCHud::BuildPanel()
{
	TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox); int32 Index = 0;
	for (const Kind K : Palette)
	{
		const int32 i = Index++; TSharedPtr<SButton> B; auto Ok = [this, K] { return GM.IsValid() && GM->Rules.CanAfford(K) == Result::Ok; }; auto Show = [this, K] { if (!GM.IsValid()) return false; const auto& R = GM->Rules; return R.Get().phase == Phase::Build ? R.Get().spare[int(K)] > 0 || R.Get().owned[int(K)] > 0 : true; };
		SAssignNew(B, SButton).ButtonStyle(FCoreStyle::Get(), "NoBorder").ContentPadding(0).IsFocusable(false).OnClicked_Lambda([this, K, Ok] { if (auto* P = Player()) { if (Ok()) P->SetTool(P->Tool == K && P->Held < 0 ? Kind::None : K); else GM->Fx->PlayUI(TEXT("Error_Buzz"), .2f); } return FReply::Handled(); });
		TWeakPtr<SButton> W = B; auto Sel = [this, K] { auto* P = Player(); return P && P->Tool == K && P->Held < 0; }; const bool bTurret = IsTurret(K); const FLinearColor Tab = bTurret ? WCA::RoundColor(TurretDef(K).round) : FLinearColor(.2f, .2f, .19f);
		B->SetContent(SNew(SBorder).BorderImage(White()).Padding(0).BorderBackgroundColor_Lambda([W, Sel, Ok] { return FSlateColor(Sel() ? FLinearColor(.20f, .135f, .035f, .98f) : W.IsValid() && W.Pin()->IsHovered() && Ok() ? FLinearColor(.075f, .078f, .072f, .98f) : FLinearColor(.020f, .025f, .028f, .96f)); })[SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight()[SNew(SBorder).BorderImage(White()).BorderBackgroundColor_Lambda([Tab, Ok, Sel] { return FSlateColor(Sel() ? Focus : Ok() ? Tab : Tab * .3f); })[SNew(SSpacer).Size(FVector2D(10, 3))]]
			+ SVerticalBox::Slot().AutoHeight().Padding(9, 7, 6, 0)[SNew(STextBlock).Text(WCTEXT(U(kKindDefs[int(K)].name))).Font(Font(10, true)).ColorAndOpacity_Lambda([Ok] { return FSlateColor(Ok() ? Paper : Dim); })]
			+ SVerticalBox::Slot().AutoHeight().Padding(9, 2, 6, 8)[SNew(STextBlock).Font(Font(10, true)).ColorAndOpacity_Lambda([Ok] { return FSlateColor(Ok() ? Green : Dim); }).Text_Lambda([this, K] { if (!GM.IsValid()) return FText(); const auto& R = GM->Rules; const int32 n = R.Get().spare[int(K)]; if (n > 0) return WCTEXT(FString::Printf(TEXT("%d to place"), n)); if (R.Get().phase == Phase::Build) return WCTEXT(TEXT("Placed")); return WCTEXT(!R.Unlocked(K) ? (K == Kind::Wall ? FString(TEXT("All standing")) : N(R.UnlockXp(K)) + TEXT(" XP")) : TEXT("$") + N(FMath::CeilToInt64(R.Cost(K)))); })]]);
		Row->AddSlot().AutoWidth().Padding(2, 0)[SNew(SBox).WidthOverride(100).Visibility_Lambda([Show] { return Show() ? EVisibility::Visible : EVisibility::Collapsed; })[B.ToSharedRef()]]; (void)i;
	}
	return SNew(SVerticalBox).Visibility(EVisibility::SelfHitTestInvisible)
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0, 0, 0, 12)[SNew(SBox).Visibility_Lambda([this] { return GM.IsValid() && GM->Rules.ReadyToWork() ? EVisibility::Visible : EVisibility::Collapsed; })[Button([] { return FString(TEXT("CLOCK IN")); }, [this] { GM->ClockIn(); }, {}, 330, [] { return FString(TEXT("Further planning will occur on company time.")); })]]
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[SNew(SBorder).BorderImage(White()).BorderBackgroundColor(Ink).Padding(FMargin(10, 9))[SNew(SScaleBox).Stretch(EStretch::ScaleToFitX).StretchDirection(EStretchDirection::DownOnly)[Row]]]
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[SNew(SBorder).BorderImage(White()).BorderBackgroundColor(Ink).Padding(FMargin(16, 2, 16, 12))[SNew(STextBlock).Font(Font(10)).ColorAndOpacity(Dim).Text_Lambda([this]
			{
				auto* P = Player(); if (!P) return FText(); const bool bWork = GM->Rules.Get().phase == Phase::Work; FString S = P->Tool == Kind::Belt && P->Held < 0 ? TEXT("[Left mouse] Drag to draw     [R] Turn the corner the other way     [Right mouse] Done") : P->Tool == Kind::Gate || P->Tool == Kind::Bay ? TEXT("[Left mouse] Place     [Q] Change caliber     [R] Turn     [Right mouse] Done") : P->Tool != Kind::None ? TEXT("[Left mouse] Place     [R] Turn     [Right mouse] Done") : TEXT("Click anything to move it     [X] Pack it away     [R] Turn     [Q] Change caliber     [WASD] Look around     [Wheel] Zoom");
				if (bWork) S += TEXT("     [B] Back to work"); return WCTEXT(S);
			})]];
}

TSharedRef<SWidget> SWCHud::ShopPanel()
{
	static const TCHAR* Heads[] = {TEXT("IN YOUR HANDS"), TEXT("ON THE RAIL"), TEXT("ON THE WALL"), TEXT("AROUND THE YARD")};
	TSharedRef<SHorizontalBox> Cols = SNew(SHorizontalBox);
	for (int32 c = 0; c < 4; ++c)
	{
		TSharedRef<SVerticalBox> V = SNew(SVerticalBox); V->AddSlot().AutoHeight().Padding(4, 0, 4, 10)[Label(Heads[c], 13, true, Focus)];
		for (int32 i = 0; i < GM->Shop.Num(); ++i)
		{
			if (GM->Shop[i].Column != c) continue; auto Item = [this, i]() -> const FWCShopItem* { return GM.IsValid() && GM->Shop.IsValidIndex(i) ? &GM->Shop[i] : nullptr; }; auto Can = [Item] { auto* S = Item(); return S && S->Can(); }; auto Done = [Item] { auto* S = Item(); return S && S->Done(); };
			TSharedPtr<SButton> B; SAssignNew(B, SButton).ButtonStyle(FCoreStyle::Get(), "NoBorder").ContentPadding(0).IsFocusable(false).OnClicked_Lambda([this, i, Done] { if (GM.IsValid() && !Done()) GM->Buy(i); return FReply::Handled(); }); TWeakPtr<SButton> W = B;
			B->SetContent(SNew(SHorizontalBox)
				+ SHorizontalBox::Slot().AutoWidth()[SNew(SBorder).BorderImage(White()).Padding(0).BorderBackgroundColor_Lambda([Can, Done] { return FSlateColor(Can() ? Green : Done() ? Paper * .5f : Faint); })[SNew(SSpacer).Size(FVector2D(3, 10))]]
				+ SHorizontalBox::Slot().FillWidth(1)[SNew(SBorder).BorderImage(White()).Padding(FMargin(11, 8)).BorderBackgroundColor_Lambda([W, Can] { return FSlateColor(Can() ? W.IsValid() && W.Pin()->IsHovered() ? FLinearColor(.095f, .10f, .085f, 1) : FLinearColor(.055f, .060f, .055f, 1) : FLinearColor(.020f, .025f, .028f, 1)); })[SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().FillWidth(1)[SNew(SVerticalBox)
						+ SVerticalBox::Slot().AutoHeight()[SNew(STextBlock).Font(Font(14, true)).AutoWrapText(true).Text_Lambda([Item] { auto* S = Item(); return S ? WCTEXT(S->Name()) : FText(); }).ColorAndOpacity_Lambda([Can, Done] { return FSlateColor(Can() || Done() ? Paper : Dim); })]
						+ SVerticalBox::Slot().AutoHeight()[SNew(STextBlock).Font(Font(11)).AutoWrapText(true).ColorAndOpacity(Dim * 1.25f).Text_Lambda([Item] { auto* S = Item(); return S ? WCTEXT(S->Note()) : FText(); })]]
					+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(8, 0, 0, 0)[SNew(STextBlock).Font(Font(14, true)).Text_Lambda([Item] { auto* S = Item(); return S ? WCTEXT(S->Price()) : FText(); }).ColorAndOpacity_Lambda([Can] { return FSlateColor(Can() ? Green : Dim); })]]]);
			V->AddSlot().AutoHeight().Padding(0, 0, 0, 5)[SNew(SBox).WidthOverride(335).Visibility_Lambda([Item] { auto* S = Item(); return S && S->Shown() ? EVisibility::Visible : EVisibility::Collapsed; })[B.ToSharedRef()]];
		}
		Cols->AddSlot().AutoWidth().Padding(8, 0)[V];
	}
	return SNew(SBorder).BorderImage(White()).BorderBackgroundColor(InkSolid).Padding(26)[SNew(SScaleBox).Stretch(EStretch::ScaleToFit).StretchDirection(EStretchDirection::DownOnly)[SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().Padding(8, 0, 8, 16)[SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().FillWidth(1)[SNew(STextBlock).Text(WCTEXT(TEXT("REQUISITIONS"))).Font(Font(24, true)).ColorAndOpacity(Paper)]
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(STextBlock).Font(Font(18, true)).ColorAndOpacity(Green).Text_Lambda([this] { return GM.IsValid() ? WCTEXT(TEXT("$") + N(int64(GM->Rules.Get().money))) : FText(); })]
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(26, 0, 0, 0)[SNew(STextBlock).Font(Font(18, true)).ColorAndOpacity(Focus).Text_Lambda([this] { return GM.IsValid() ? WCTEXT(N(GM->Rules.Get().xp) + TEXT(" XP")) : FText(); })]]
		+ SVerticalBox::Slot().AutoHeight()[SNew(SBox).MaxDesiredHeight(720)[SNew(SScrollBox) + SScrollBox::Slot()[Cols]]]
		+ SVerticalBox::Slot().AutoHeight().Padding(8, 12, 8, 0)[Label(TEXT("Sorting earns clearance. Accounts prefers cash. Turrets, hoppers, belts and wall are bought by placing them [B].     [Tab] Close"), 11, false, Dim)]]];
}

TSharedRef<SWidget> SWCHud::PausePanel()
{
	return SNew(SBorder).BorderImage(White()).BorderBackgroundColor(Ink).Padding(FMargin(76, 0, 60, 0)).VAlign(VAlign_Center)[SNew(SBox).WidthOverride(360)[SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()[Label(TEXT("ON BREAK"), 38, true, Paper)] + SVerticalBox::Slot().AutoHeight().Padding(2, 4, 0, 26)[Label(TEXT("Your absence has been noted."), 13, false, Dim)]
		+ SVerticalBox::Slot().AutoHeight()[Button([] { return FString(TEXT("Resume")); }, [this] { GM->Resume(); })] + SVerticalBox::Slot().AutoHeight()[Button([] { return FString(TEXT("Settings")); }, [this] { GM->OpenPage(EWCPage::Settings); })]
		+ SVerticalBox::Slot().AutoHeight()[Button([] { return FString(TEXT("Save and return to title")); }, [this] { GM->ToTitle(); })] + SVerticalBox::Slot().AutoHeight()[Button([] { return FString(TEXT("Save and quit")); }, [this] { GM->SaveNow(); UKismetSystemLibrary::QuitGame(GM.Get(), nullptr, EQuitPreference::Quit, false); })]]];
}

TSharedRef<SWidget> SWCHud::SettingsPanel()
{
	auto Head = [](const TCHAR* T) { return SNew(SBox).Padding(FMargin(0, 16, 0, 4))[Label(T, 12, true, Focus)]; };
	auto Slide = [](const TCHAR* Name, float Start, TFunction<void(float)> Set, TFunction<FString()> Show) -> TSharedRef<SWidget>
	{
		return SNew(SHorizontalBox) + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SBox).WidthOverride(150)[Label(Name, 13, false, Paper)]] + SHorizontalBox::Slot().FillWidth(1).Padding(0, 11).VAlign(VAlign_Center)[SNew(SSlider).IsFocusable(false).Value(Start).SliderBarColor(Dim).SliderHandleColor(Focus).OnValueChanged_Lambda([Set](float V) { Set(V); })]
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SBox).WidthOverride(64).HAlign(HAlign_Right)[SNew(STextBlock).Font(Font(13, true)).ColorAndOpacity(Paper).Text_Lambda([Show] { return WCTEXT(Show()); })]];
	};
	auto Keep = [](const TCHAR* K, float V) { GConfig->SetFloat(TEXT("WrongCaliber"), K, V, GGameUserSettingsIni); }; auto Us = [] { return UGameUserSettings::GetGameUserSettings(); };
	float Sens = 1, FovV = 85; GConfig->GetFloat(TEXT("WrongCaliber"), TEXT("MouseSpeed"), Sens, GGameUserSettingsIni); GConfig->GetFloat(TEXT("WrongCaliber"), TEXT("Fov"), FovV, GGameUserSettingsIni);
	return SNew(SBorder).BorderImage(White()).BorderBackgroundColor(InkSolid).Padding(FMargin(76, 0, 60, 0)).VAlign(VAlign_Center)[SNew(SBox).WidthOverride(500)[SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()[Label(TEXT("SETTINGS"), 38, true, Paper)]
		+ SVerticalBox::Slot().AutoHeight()[Head(TEXT("DISPLAY"))]
		+ SVerticalBox::Slot().AutoHeight()[Button([Us] { static const TCHAR* Q[] = {TEXT("Low"), TEXT("Medium"), TEXT("High"), TEXT("Epic"), TEXT("Cinematic")}; return FString(TEXT("Quality: ")) + Q[FMath::Clamp(Us()->GetShadowQuality(), 0, 4)]; },
			[Us] { auto* S = Us(); const float Res = S->GetResolutionScaleNormalized(); S->SetOverallScalabilityLevel((FMath::Clamp(S->GetShadowQuality(), 0, 3) + 1) % 4); S->SetResolutionScaleNormalized(Res); S->ApplySettings(false); }, {}, 500)]
		+ SVerticalBox::Slot().AutoHeight()[Button([Us] { return FString(TEXT("Window: ")) + (Us()->GetFullscreenMode() == EWindowMode::Windowed ? TEXT("Windowed") : TEXT("Full screen")); },
			[Us] { auto* S = Us(); const bool bWin = S->GetFullscreenMode() == EWindowMode::Windowed; S->SetFullscreenMode(bWin ? EWindowMode::WindowedFullscreen : EWindowMode::Windowed); S->SetScreenResolution(bWin ? S->GetDesktopResolution() : FIntPoint(1600, 900)); S->ApplySettings(false); }, {}, 500)]
		+ SVerticalBox::Slot().AutoHeight()[Button([Us] { return FString(TEXT("Vertical sync: ")) + (Us()->IsVSyncEnabled() ? TEXT("On") : TEXT("Off")); }, [Us] { auto* S = Us(); S->SetVSyncEnabled(!S->IsVSyncEnabled()); S->ApplySettings(false); }, {}, 500)]
		+ SVerticalBox::Slot().AutoHeight()[Slide(TEXT("Field of view"), (FovV - 70) / 40, [Keep](float V) { AWCPlayer::Fov = 70 + FMath::RoundToFloat(V * 40); Keep(TEXT("Fov"), AWCPlayer::Fov); }, [] { return FString::Printf(TEXT("%.0f"), AWCPlayer::Fov); })]
		+ SVerticalBox::Slot().AutoHeight()[Head(TEXT("SOUND"))]
		+ SVerticalBox::Slot().AutoHeight()[Slide(TEXT("Volume"), AWCFx::MasterVolume, [Keep](float V) { AWCFx::MasterVolume = V; Keep(TEXT("Volume"), V); }, [] { return FString::Printf(TEXT("%.0f%%"), AWCFx::MasterVolume * 100); })]
		+ SVerticalBox::Slot().AutoHeight()[Head(TEXT("CONTROLS"))]
		+ SVerticalBox::Slot().AutoHeight()[Slide(TEXT("Mouse speed"), (Sens - .2f) / 2, [Keep](float V) { AWCPlayer::Sensitivity = .2f + V * 2; Keep(TEXT("MouseSpeed"), .2f + V * 2); }, [] { return FString::Printf(TEXT("%.1f"), AWCPlayer::Sensitivity); })]
		+ SVerticalBox::Slot().AutoHeight()[Button([] { return FString(TEXT("Invert look: ")) + (AWCPlayer::bInvert ? TEXT("On") : TEXT("Off")); }, [] { AWCPlayer::bInvert = !AWCPlayer::bInvert; GConfig->SetBool(TEXT("WrongCaliber"), TEXT("Invert"), AWCPlayer::bInvert, GGameUserSettingsIni); }, {}, 500)]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 12, 0, 12)[Label(TEXT("WASD walk   Shift run   Space jump   Left mouse scoop or fire   Right mouse aim   R reload or turn   E use, take, carry   B build   Tab requisitions   Esc break"), 11, false, Dim)]
		+ SVerticalBox::Slot().AutoHeight()[Button([] { return FString(TEXT("Back")); }, [this] { GM->Back(); }, {}, 500)]]];
}

TSharedRef<SWidget> SWCHud::ReportPanel()
{
	TSharedRef<SVerticalBox> V = SNew(SVerticalBox); const FLinearColor InkOn(.012f, .017f, .02f), Soft(.12f, .13f, .13f);
	auto Row = [&](const TCHAR* Name, TFunction<FString(const State&)> F) { V->AddSlot().AutoHeight().Padding(0, 5)[SNew(SHorizontalBox) + SHorizontalBox::Slot().FillWidth(1)[SNew(STextBlock).Text(WCTEXT(Name)).Font(Font(14)).ColorAndOpacity(Soft)] + SHorizontalBox::Slot().AutoWidth()[SNew(STextBlock).Font(Font(14, true)).ColorAndOpacity(InkOn).Text_Lambda([this, F] { return GM.IsValid() ? WCTEXT(F(GM->Rules.Get())) : FText(); })]]; };
	V->AddSlot().AutoHeight()[Label(TEXT("DEPOT 9 / CLOSING RECEIPT"), 11, true, Soft)]; V->AddSlot().AutoHeight().Padding(0, 4, 0, 2)[Label(TEXT("SHIFT COMPLETE"), 32, true, InkOn)]; V->AddSlot().AutoHeight().Padding(0, 0, 0, 18)[Label(TEXT("The floor has been located."), 13, false, Soft)];
	Row(TEXT("Unsorted"), [](const State& S) { return N(FMath::Max<int64>(0, kPile - S.sorted)); }); for (int32 r = 0; r < 7; ++r) Row(*(TEXT("Filed, ") + WCA::RoundName(Round(r)).ToString()), [r](const State& S) { return N(S.byRound[r]); });
	Row(TEXT("Scrap cleared"), [](const State& S) { return N(S.byRound[int(Round::Junk)]); }); Row(TEXT("Visitors processed"), [](const State& S) { return N(S.kills); }); Row(TEXT("Breaches"), [](const State& S) { return N(S.breaches); }); Row(TEXT("Loudest"), [](const State& S) { return FString(AWCGameMode::HeatName(S.heatPeak)); });
	Row(TEXT("Time"), [](const State& S) { return FString::Printf(TEXT("%d:%02d"), int32(S.time / 60), int32(S.time) % 60); });
	V->AddSlot().AutoHeight().Padding(0, 24, 0, 0)[Button([] { return FString(TEXT("New shift")); }, [this] { GM->NewShift(); }, {}, 400)]; V->AddSlot().AutoHeight()[Button([] { return FString(TEXT("Return to title")); }, [this] { GM->ToTitle(); }, {}, 400)];
	return SNew(SBox).Padding(FMargin(0, 40, 80, 40)).VAlign(VAlign_Center)[SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(.80f, .75f, .64f, 1)).Padding(FMargin(34, 30))[SNew(SBox).WidthOverride(400)[V]]];
}

int32 SWCHud::OnPaint(const FPaintArgs& Args, const FGeometry& Whole, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 L, const FWidgetStyle& Style, bool bEnabled) const
{
	auto* P = Player(); if (!P || !GM.IsValid() || GM->Page != EWCPage::None || GM->CineOn()) return SCompoundWidget::OnPaint(Args, Whole, Cull, Out, L, Style, bEnabled);
	constexpr float Big = 1.25f; const FGeometry G = Whole.MakeChild(Whole.GetLocalSize() / Big, FSlateLayoutTransform(Big));
	const Rules& Ru = GM->Rules; const State& S = Ru.Get(); const FVector2D Z = FVector2D(G.GetLocalSize()); const TSharedRef<FSlateFontMeasure> Meas = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	auto Rect = [&](double X, double Y, double W, double H, const FLinearColor& C) { FSlateDrawElement::MakeBox(Out, L, G.ToPaintGeometry(FVector2f(float(W), float(H)), FSlateLayoutTransform(FVector2f(float(X), float(Y)))), White(), ESlateDrawEffect::None, C); };
	auto Wide = [&](const FString& T, int32 Size, bool bBold) { return FVector2D(Meas->Measure(T, Font(Size, bBold))); };
	// Align: 0 left, .5 centre, 1 right.
	auto Text = [&](const FString& T, double X, double Y, int32 Size, bool bBold, const FLinearColor& C, double Align = 0)
	{
		const FSlateFontInfo F = Font(Size, bBold); const FVector2D M = Wide(T, Size, bBold); const FVector2f At(float(X - M.X * Align), float(Y));
		FSlateDrawElement::MakeText(Out, L + 1, G.ToPaintGeometry(FVector2f(M), FSlateLayoutTransform(At + FVector2f(1, 1))), T, F, ESlateDrawEffect::None, FLinearColor(0, 0, 0, .7f * C.A)); FSlateDrawElement::MakeText(Out, L + 2, G.ToPaintGeometry(FVector2f(M), FSlateLayoutTransform(At)), T, F, ESlateDrawEffect::None, C);
	};
	auto Bar = [&](double X, double Y, double W, double H, double F, const FLinearColor& C) { Rect(X, Y, W, H, FLinearColor(0, 0, 0, .65f)); Rect(X, Y, W * FMath::Clamp(F, 0., 1.), H, C); };
	auto Plate = [&](const FString& T, double X, double Y, int32 Size, bool bBold, const FLinearColor& C, double Align = 0) { const FVector2D M = Wide(T, Size, bBold); Rect(X - M.X * Align - 10, Y - 5, M.X + 20, M.Y + 10, FLinearColor(.0085f, .0125f, .0143f, .80f)); Text(T, X, Y, Size, bBold, C, Align); };
	const double Now = GM->GetWorld()->GetTimeSeconds(), CX = Z.X * .5, CY = Z.Y * .5, ML = Z.X * .022, MT = Z.Y * .034; const bool bWork = S.phase != Phase::Build, bClear = !P->bShopOpen; auto* PC = Cast<APlayerController>(P->GetController());
	auto Mark = [&](const FVector& At, const FString& T, const FLinearColor& C, int32 Size = 10) { FVector2D Q; int32 VX = 1, VY = 1; if (!PC) return; PC->GetViewportSize(VX, VY); if (PC->ProjectWorldLocationToScreen(At, Q)) { const double X = Q.X / VX * Z.X, Y = Q.Y / VY * Z.Y; if (X > 0 && X < Z.X && Y > 100 && Y < Z.Y - 130) Plate(T, X, Y, Size, true, C, .5); } };

	if (bWork && bClear)
	{
		// Top left: the job. Everything else is smaller than this.
		const float Glow = float(FMath::Clamp(1 - (Now - GM->XpFlash) * 3, 0., 1.)); Rect(ML, MT, 292, 96, Ink); Text(TEXT("SORTED"), ML + 14, MT + 9, 10, true, Dim); const FString Sn = N(S.sorted); Text(Sn, ML + 14, MT + 22, 25, true, FMath::Lerp(Paper, Focus, Glow * .6f)); Text(TEXT("/ ") + N(kPile), ML + 20 + Wide(Sn, 25, true).X, MT + 37, 12, false, Dim);
		Bar(ML + 14, MT + 62, 264, 6, double(S.sorted) / kPile, Focus); double Acc = 0; for (int32 l = 0; l < 2; ++l) { Acc += double(kLayerSize[l]); Rect(ML + 14 + 264 * Acc / kPile, MT + 60, 2, 10, Dim); }
		Text(TEXT("$") + N(int64(S.money)), ML + 14, MT + 73, 13, true, FMath::Lerp(Green, Paper, float(FMath::Clamp(1 - (Now - GM->MoneyFlash) * 4, 0., 1.)))); Text(N(S.xp) + TEXT(" XP"), ML + 278, MT + 74, 12, true, Paper, 1);

		// Top centre: who can hear you, one cell for each four metres of wall, left to right as you face the field.
		const double HW = 372, HX = CX - HW / 2; Rect(HX, MT, HW, 70, Ink); const FLinearColor HC = HeatCol[S.heatLevel <= 0 ? 0 : S.heatLevel <= 2 ? 1 : S.heatLevel <= 4 ? 2 : 3]; const FString HN = AWCGameMode::HeatName(S.heatLevel); if (const double Since = Now - GM->HeatFlash; Since < 4) { const float A = float(FMath::Min(1., 4 - Since) * (.55 + .45 * FMath::Sin(Since * 7))); const FLinearColor F(HC.R, HC.G, HC.B, A); Rect(HX, MT - 3, HW, 3, F); Rect(HX, MT + 70, HW, 3, F); Rect(HX - 3, MT - 3, 3, 76, F); Rect(HX + HW, MT - 3, 3, 76, F); } Text(HN, HX + 14, MT + 8, 14, true, S.heatLevel ? HC * 1.15f : Paper); if (S.heatLevel < 6) Text(AWCGameMode::HeatNote(S.heatLevel), HX + HW - 14, MT + 11, 10, false, Dim, 1);
		const double CW = (HW - 28 - 11 * 3) / 12; for (int32 i = 0; i < kSections; ++i)
		{
			const double X = HX + 14 + i * (CW + 3); const bool bWall = Ru.HasWall(i); const float V = FMath::Clamp(FMath::Log2(1 + S.heat[i] / 4) / 5.5f, 0.f, 1.f); Rect(X, MT + 32, CW, 24, bWall ? FLinearColor(.035f, .042f, .046f, 1) : FLinearColor(.02f, .024f, .026f, .6f)); if (!bWall) continue;
			Rect(X, MT + 32 + 24 * (1 - V), CW, 24 * V, V < .25f ? HeatCol[0] : V < .5f ? HeatCol[1] : V < .75f ? HeatCol[2] : HeatCol[3]); const double W = S.hp[i] / Ru.WallMax(); Rect(X, MT + 58, CW, 4, FLinearColor(0, 0, 0, .6f)); Rect(X, MT + 58, CW * W, 4, W < .35 ? Fault : W < .7 ? Focus : Dim);
		}
		{ const double X = HX + 14 + FMath::Clamp((P->GetActorLocation().Y + 2400) / 4800, 0., 1.) * (HW - 28); Rect(X - 1, MT + 29, 2, 30, Paper); }
		if (Ru.Rushing()) Plate(TEXT("They heard that"), CX, MT + 82, 11, true, HC * 1.15f, .5); else if (Ru.WallLow() < .35) Plate(TEXT("The wall is giving way"), CX, MT + 82, 12, true, Fault, .5);
		if (bClear && !P->bPlan) { const bool bBuy = GM->AnyToBuy(); Plate(TEXT("[B] Build"), ML + 10, MT + 109, 11, false, Dim); Plate(TEXT("[Tab] Requisitions"), ML + 100, MT + 109, 11, bBuy, bBuy ? Green : Dim); }
	}
	else if (!bWork) { Rect(CX - 250, MT, 500, 62, Ink); Text(TEXT("PLAN YOUR YARD"), CX, MT + 9, 19, true, Paper, .5); Text(TEXT("The clock has not started. Nor have they."), CX, MT + 38, 11, false, Dim, .5); }

	if (bClear && !GM->Goal.IsEmpty()) { if (bWork) { Plate(GM->Goal, ML + 14, MT + 138, 13, true, Paper); Rect(ML, MT + 133, 3, 30, Focus); } else Plate(GM->Goal, CX, MT + 74, 14, true, Focus, .5); }
	if (GM->bGoalMark && bClear && PC && !P->bOnGun)
	{
		FVector2D At; int32 VX = 1, VY = 1; PC->GetViewportSize(VX, VY);
		if (PC->ProjectWorldLocationToScreen(GM->GoalAt, At)) { const double X = FMath::Clamp(At.X / VX, .04, .96) * Z.X, Top = X < ML + 520 ? MT + 210 : 0, MY = FMath::Max(Top, FMath::Clamp(At.Y / VY, .24, .80) * Z.Y) + FMath::Sin(Now * 3) * 3; for (int32 i = 0; i < 9; ++i) Rect(X - 9 + i, MY + i * 1.4, 18 - i * 2, 2, Focus); Plate(FString::Printf(TEXT("%.0f m"), FVector::Dist(GM->GoalAt, P->GetActorLocation()) / 100), X, MY - 28, 11, true, Paper, .5); }
		else { const bool bRight = FRotator::NormalizeAxis((GM->GoalAt - P->GetActorLocation()).Rotation().Yaw - PC->GetControlRotation().Yaw) > 0; const double X = bRight ? Z.X - 40 : 40; for (int32 i = 0; i < 11; ++i) Rect(bRight ? X + i * 1.5 : X - i * 1.5, CY - 11 + i, 2, 22 - i * 2, Focus); }
	}

	// Planning: name what the pointer is on, and what is wrong with the yard.
	if (P->bPlan)
	{
		for (int32 i = 0; i < S.nThings; ++i)
		{
			const Thing& T = S.things[i]; const FVector At = T.kind == Kind::None ? FVector::ZeroVector : FVector(IsTurret(T.kind) ? 16 : Ru.CentreX(T), Ru.CentreY(T), IsTurret(T.kind) ? 330 : IsLane(T.kind) ? 60 : 150); const FString Rn = T.round == Round::Count ? FString() : WCA::RoundName(T.round).ToString();
			if (const int32 W = IsLane(T.kind) ? Ru.StuckWhy(i) : 0; W == 1 || W == 2) Mark(At + FVector(0, 0, 40), W == 1 ? TEXT("Goes nowhere") : TEXT("Jam: ") + WCA::RoundName(Ru.lanes[i].it[0].round).ToString(), Fault);
			else if (IsTurret(T.kind) && Ru.HopperFor(TurretDef(T.kind).round, MountY(T.x)) < 0 && (bWork || (!S.spare[int(Kind::Hopper)] && P->Held < 0 && Ru.HopperFor(Round::Count, MountY(T.x)) < 0))) Mark(At, TEXT("No ") + WCA::RoundName(TurretDef(T.kind).round).ToString() + TEXT(" hopper in reach"), Fault);
			else if (i == P->Hover && P->Tool == Kind::None) Mark(At, U(kKindDefs[int(T.kind)].name) + (Rn.IsEmpty() ? TEXT("") : TEXT("  ") + Rn) + (T.kind == Kind::Bay ? TEXT("  ") + N(T.n) : T.kind == Kind::Hopper ? FString::Printf(TEXT("  %d / %d"), T.n, kHopperCap) : FString()), Focus, 11);
			else if (T.kind == Kind::Bay) Mark(At, Rn.IsEmpty() ? FString(TEXT("Empty bay")) : Rn + TEXT("  ") + N(T.n), WCA::RoundColor(T.round == Round::Count ? Round::Junk : T.round)); else if (T.kind == Kind::Gate && T.round != Round::Count) Mark(At, Rn, WCA::RoundColor(T.round), 8);
			else if (T.kind == Kind::Hopper) Mark(At, Rn.IsEmpty() ? FString(TEXT("Hopper")) : Rn, WCA::RoundColor(T.round == Round::Count ? Round::Junk : T.round));
		}
		if (!P->PlanNote.IsEmpty() && P->Tool != Kind::None && PC) { float X = 0, Y = 0; int32 VX = 1, VY = 1; PC->GetViewportSize(VX, VY); if (PC->GetMousePosition(X, Y)) Plate(P->PlanNote, X / VX * Z.X + 22, Y / VY * Z.Y + 16, 11, true, P->bPlanOk ? Paper : Fault); }
	}
	else if (bClear)
	{
		// Right: stock, while standing at something that holds it. Otherwise only what is running out.
		const bool bAll = P->bNearStore || P->bOnGun; auto Live = [&](int32 r) { bool bHop = false; for (int32 i = 0; i < S.nThings && !bHop; ++i) bHop = S.things[i].kind == Kind::Hopper && S.things[i].round == Round(r); return bAll ? bHop || Ru.FindBay(Round(r)) >= 0 : bHop && Ru.InHoppers(Round(r)) < 15; }; int32 Rows = 0; for (int32 r = 0; r < 7; ++r) Rows += Live(r); const double RX = Z.X - ML - 226; if (Rows) { Rect(RX, MT, 226, 30 + Rows * 22, Ink); Text(TEXT("BAY"), RX + 152, MT + 8, 9, true, Dim, 1); Text(TEXT("HOPPER"), RX + 214, MT + 8, 9, true, Dim, 1); } double Y = MT + 25;
		for (int32 r = 0; r < 7; ++r) if (Live(r)) { const int64 H = Ru.InHoppers(Round(r)); Rect(RX + 12, Y + 3, 4, 12, WCA::RoundColor(Round(r))); Text(WCA::RoundName(Round(r)).ToString(), RX + 24, Y, 11, false, Paper); Text(N(Ru.InBays(Round(r))), RX + 152, Y, 11, true, Paper, 1); Text(N(H), RX + 214, Y, 11, true, H < 15 ? Fault : Paper, 1); Y += 22; }

		// Lower right: what you are holding.
		const double BX = Z.X - ML - 226, BY = Z.Y - MT - 82; Rect(BX, BY, 226, 82, Ink);
		if (P->bOnGun && S.emplacement >= 0) { const auto& D = kEmplacementDefs[S.emplacement]; const int32 h = Ru.HopperFor(D.round, S.emplacementY), n = h >= 0 ? S.things[h].n : 0; Text(U(D.name), BX + 12, BY + 8, 12, true, Paper); Rect(BX + 12, BY + 34, 4, 26, WCA::RoundColor(D.round)); Text(N(P->EmpBox), BX + 24, BY + 28, 22, true, P->EmpBox < 10 && !n ? Fault : Paper); Text(FString::Printf(TEXT("%d in the hopper"), n), BX + 214, BY + 41, 10, false, Dim, 1); Bar(BX + 12, BY + 67, 202, 6, P->Heat, P->bHot ? Fault : FMath::Lerp(Dim, Fault, P->Heat)); if (P->bHot) Text(TEXT("COOLING"), BX + 214, BY + 10, 10, true, Fault, 1); }
		else { const auto& D = Ru.Hand(); const Round Q = HandRound(S.start); Text(U(D.name), BX + 12, BY + 8, 12, true, Paper); Rect(BX + 12, BY + 38, 4, 30, WCA::RoundColor(Q)); Text(P->Reload > 0 ? FString(TEXT("...")) : N(P->Mag), BX + 24, BY + 31, 26, true, P->Mag <= D.magazine / 5 ? Fault : Paper); Text(FString::Printf(TEXT("/ %d"), P->Pocket), BX + 74, BY + 45, 13, false, Dim); Text(WCA::RoundName(Q).ToString(), BX + 214, BY + 46, 11, false, Dim, 1); }

		// Bucket.
		const int32 n = P->InBucket(), Cap = Ru.BucketSize(); if (n > 0 || P->bCanDig) { const double W = 340, X0 = CX - W / 2, Y0 = Z.Y - MT - 46; Rect(X0, Y0, W, 46, Ink); Text(P->bSortedLoad ? TEXT("Sorted, for a hopper") : TEXT("Bucket"), X0 + 12, Y0 + 5, 10, false, Dim); Text(FString::Printf(TEXT("%d / %d"), n, Cap), X0 + W - 12, Y0 + 4, 11, true, n >= Cap ? Focus : Paper, 1); Rect(X0 + 12, Y0 + 27, W - 24, 9, FLinearColor(0, 0, 0, .65f)); double X = X0 + 12; for (int32 r = 0; r < kRounds; ++r) { const double w = (W - 24) * P->Bucket[r] / Cap; if (w > 0) { Rect(X, Y0 + 27, FMath::Max(1., w - 1), 9, WCA::RoundColor(Round(r))); X += w; } } }

		// Sight.
		const FLinearColor C = P->KillMark > 0 ? Fault : Paper; const double q = P->bOnGun ? 7 + P->Heat * 8 : 5 + P->Spread * 9; if (P->bCanDig || P->Held >= 0) Rect(CX - 2, CY - 2, 4, 4, Focus); else if (P->bOnGun || P->Camera->FieldOfView > AWCPlayer::Fov - 8) { Rect(CX - q - 7, CY - 1, 7, 2, C); Rect(CX + q, CY - 1, 7, 2, C); Rect(CX - 1, CY + q, 2, 7, C); }
		if (P->HitMark > 0) for (int32 a = 0; a < 4; ++a) { const double sx = a & 1 ? 1 : -1, sy = a & 2 ? 1 : -1; for (int32 k = 0; k < 5; ++k) Rect(CX + sx * (5 + k * 2) - 1, CY + sy * (5 + k * 2) - 1, 2, 2, C); }
		if (!P->Prompt.IsEmpty()) Plate(P->Prompt, CX, P->bOnGun ? Z.Y - MT - 30 : CY + 52, 13, true, P->PromptColor, .5);
	}

	// Notices.
	if (GM->ToastAge < 3 && bClear) { const float A = FMath::Clamp((3 - GM->ToastAge) * 2, 0.f, 1.f); Plate(GM->ToastText, CX, Z.Y * .66, 13, true, FLinearColor(1.f, .45f, .25f, A), .5); }
	if (GM->BannerAge < 2.8f && bClear && bWork) { const float A = FMath::Clamp(FMath::Min(GM->BannerAge * 4, (2.8f - GM->BannerAge) * 2), 0.f, 1.f); const double W = FMath::Max(Wide(GM->Banner, 27, true).X, Wide(GM->BannerNote, 13, false).X) + 50, Y = Z.Y * .185; Rect(CX - W / 2, Y - 8, W, 76, FLinearColor(.0085f, .0125f, .0143f, .78f * A)); Rect(CX - W / 2, Y - 8, W, 2, FLinearColor(Focus.R, Focus.G, Focus.B, A)); Text(GM->Banner, CX, Y, 27, true, FLinearColor(Paper.R, Paper.G, Paper.B, A), .5); Text(GM->BannerNote, CX, Y + 42, 13, false, FLinearColor(Focus.R, Focus.G, Focus.B, A), .5); }
	if (GM->CaptionAge < 7 && bClear && bWork && !P->bPlan) { const FString Said = GM->Caption.Left(int32(GM->CaptionAge * 45)); const float A = FMath::Clamp((7 - GM->CaptionAge) * 1.5f, 0.f, 1.f); const double W = Wide(GM->Caption, 13, false).X, X = CX - W * .5, YY = Z.Y - MT - 96; Rect(X - 16, YY - 7, W + 32, 34, FLinearColor(.0085f, .0125f, .0143f, .76f * A)); Rect(X - 16, YY - 7, 3, 34, FLinearColor(Dim.R, Dim.G, Dim.B, A)); Text(Said, X, YY, 13, false, FLinearColor(Paper.R, Paper.G, Paper.B, A)); }
	return SCompoundWidget::OnPaint(Args, Whole, Cull, Out, L + 4, Style, bEnabled);
}
