#include "Game/WCHud.h"
#include "Misc/ConfigCacheIni.h"
#include "Game/WCAssets.h"
#include "Game/WCFx.h"
#include "Game/WCGameMode.h"
#include "Game/WCPlayer.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/GameUserSettings.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Rendering/DrawElements.h"
#include "Rendering/SlateRenderer.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Input/SSlider.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

using namespace wc;
#define WCTEXT(S) FText::FromString(S)

namespace
{
	const FLinearColor Paper(.86f, .82f, .72f), Dim(.50f, .48f, .43f), Panel(.018f, .019f, .020f, .82f), Amber(1.f, .60f, .13f), Red(.90f, .14f, .07f), Green(.42f, .72f, .30f), Faint(.16f, .155f, .14f, 1);
	FSlateFontInfo Font(int32 Size, bool bBold = false) { return FCoreStyle::GetDefaultFontStyle(bBold ? "Bold" : "Regular", Size); }
	const FSlateBrush* White() { return FCoreStyle::Get().GetBrush("WhiteBrush"); }
	FString N(int64 V) { return FText::AsNumber(V).ToString(); }
}

AWCPlayer* SWCHud::Player() const { return GM.IsValid() ? Cast<AWCPlayer>(UGameplayStatics::GetPlayerPawn(GM.Get(), 0)) : nullptr; }

void SWCHud::Construct(const FArguments& A)
{
	GM = A._Game; SetVisibility(EVisibility::SelfHitTestInvisible);
	ChildSlot[SNew(SOverlay).Visibility(EVisibility::SelfHitTestInvisible)
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)[SNew(SBox).Visibility_Lambda([this] { auto* P = Player(); return P && P->bShopOpen ? EVisibility::Visible : EVisibility::Collapsed; })[ShopPanel()]]
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)[SNew(SBox).Visibility_Lambda([this] { auto* P = Player(); return P && P->bMenuOpen ? EVisibility::Visible : EVisibility::Collapsed; })[MenuPanel()]]];
}

TSharedRef<SWidget> SWCHud::ShopPanel()
{
	static const TCHAR* Heads[] = {TEXT("STAFF AND GUNS"), TEXT("REFITS"), TEXT("SORTING LINE"), TEXT("WALL AND TURRET")};
	TSharedRef<SHorizontalBox> Cols = SNew(SHorizontalBox);
	for (int32 c = 0; c < 4; ++c)
	{
		TSharedRef<SVerticalBox> V = SNew(SVerticalBox);
		V->AddSlot().AutoHeight().Padding(4, 0, 4, 10)[SNew(STextBlock).Text(WCTEXT(Heads[c])).Font(Font(13, true)).ColorAndOpacity(Amber)];
		for (int32 i = 0; i < GM->Shop.Num(); ++i)
		{
			if (GM->Shop[i].Column != c) continue;
			auto Item = [this, i]() -> const FWCShopItem* { return GM.IsValid() && GM->Shop.IsValidIndex(i) ? &GM->Shop[i] : nullptr; };
			V->AddSlot().AutoHeight().Padding(0, 0, 0, 5)
			[SNew(SBox).WidthOverride(286).Visibility_Lambda([Item] { auto* S = Item(); return S && S->Shown() ? EVisibility::Visible : EVisibility::Collapsed; })
				[SNew(SButton).ButtonStyle(FCoreStyle::Get(), "NoBorder").ContentPadding(0).OnClicked_Lambda([this, i] { if (GM.IsValid()) GM->Buy(i); return FReply::Handled(); })
					[SNew(SBorder).BorderImage(White()).Padding(FMargin(10, 7)).BorderBackgroundColor_Lambda([Item] { auto* S = Item(); return FSlateColor(S && S->Can() ? FLinearColor(.075f, .080f, .070f, 1) : FLinearColor(.030f, .031f, .032f, 1)); })
						[SNew(SHorizontalBox)
							+ SHorizontalBox::Slot().FillWidth(1)[SNew(SVerticalBox)
								+ SVerticalBox::Slot().AutoHeight()[SNew(STextBlock).Font(Font(12, true)).Text_Lambda([Item] { auto* S = Item(); return S ? WCTEXT(S->Name()) : FText(); }).ColorAndOpacity_Lambda([Item] { auto* S = Item(); return FSlateColor(S && S->Can() ? Paper : Dim); })]
								+ SVerticalBox::Slot().AutoHeight()[SNew(STextBlock).Font(Font(9)).AutoWrapText(true).ColorAndOpacity(Dim).Text_Lambda([Item] { auto* S = Item(); return S ? WCTEXT(S->Note()) : FText(); })]]
							+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(8, 0, 0, 0)[SNew(STextBlock).Font(Font(12, true)).Text_Lambda([Item] { auto* S = Item(); return S ? WCTEXT(S->Price()) : FText(); }).ColorAndOpacity_Lambda([Item] { auto* S = Item(); return FSlateColor(S && S->Can() ? Green : Dim); })]]]]];
		}
		Cols->AddSlot().AutoWidth().Padding(8, 0)[V];
	}
	return SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(.010f, .011f, .012f, .96f)).Padding(24)
		[SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight().Padding(8, 0, 8, 16)[SNew(SHorizontalBox)
				+ SHorizontalBox::Slot().FillWidth(1)[SNew(STextBlock).Text(WCTEXT(TEXT("REQUISITIONS"))).Font(Font(22, true)).ColorAndOpacity(Paper)]
				+ SHorizontalBox::Slot().AutoWidth()[SNew(STextBlock).Font(Font(18, true)).ColorAndOpacity(Green).Text_Lambda([this] { return GM.IsValid() ? WCTEXT(TEXT("$") + N(int64(GM->Rules.Get().money)) + TEXT("     ") + N(GM->Rules.Get().xp) + TEXT(" XP")) : FText(); })]]
			+ SVerticalBox::Slot().AutoHeight()[SNew(SBox).MaxDesiredHeight(760)[SNew(SScrollBox) + SScrollBox::Slot()[Cols]]]
			+ SVerticalBox::Slot().AutoHeight().Padding(8, 12, 8, 0)[SNew(STextBlock).Text(WCTEXT(TEXT("Money buys. Sorting unlocks. The queue does not pause while you read this.     [Tab] Close"))).Font(Font(10)).ColorAndOpacity(Dim)]];
}

TSharedRef<SWidget> SWCHud::MenuPanel()
{
	auto Btn = [this](TFunction<FString()> Label, TFunction<void()> Do) -> TSharedRef<SWidget>
	{
		return SNew(SBox).WidthOverride(380).Padding(FMargin(0, 3))[SNew(SButton).ButtonStyle(FCoreStyle::Get(), "NoBorder").ContentPadding(0).OnClicked_Lambda([Do] { Do(); return FReply::Handled(); })
			[SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(.07f, .072f, .066f, 1)).Padding(FMargin(14, 9))[SNew(STextBlock).Text_Lambda([Label] { return WCTEXT(Label()); }).Font(Font(13, true)).ColorAndOpacity(Paper)]]];
	};
	auto Slide = [](const TCHAR* Label, float Start, TFunction<void(float)> Set) -> TSharedRef<SWidget>
	{
		return SNew(SHorizontalBox) + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SBox).WidthOverride(150)[SNew(STextBlock).Text(WCTEXT(Label)).Font(Font(12)).ColorAndOpacity(Paper)]]
			+ SHorizontalBox::Slot().FillWidth(1).Padding(0, 8)[SNew(SSlider).Value(Start).OnValueChanged_Lambda([Set](float V) { Set(V); })];
	};
	return SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(.010f, .011f, .012f, .96f)).Padding(30)[SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()[SNew(STextBlock).Font(Font(24, true)).ColorAndOpacity(Paper).Text_Lambda([this] { return WCTEXT(GM.IsValid() && GM->ShiftOver() ? TEXT("SHIFT COMPLETE") : TEXT("ON BREAK")); })]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 6, 0, 14)[SNew(STextBlock).Font(Font(12)).ColorAndOpacity(Dim).AutoWrapText(true).Text_Lambda([this]
			{
				if (!GM.IsValid()) return FText(); const State& S = GM->Rules.Get();
				return WCTEXT(FString::Printf(TEXT("%s visitors dealt with. %lld breaches. %d minutes.%s"), *N(S.kills), (long long)S.breaches, int32(S.time / 60), GM->ShiftOver() ? TEXT("\nLevel 4 is behind the door marked Authorized Personnel. You are not.") : TEXT("")));
			})]
		+ SVerticalBox::Slot().AutoHeight()[SNew(SBox).Visibility_Lambda([this] { return GM.IsValid() && GM->ShiftOver() ? EVisibility::Collapsed : EVisibility::Visible; })[Btn([] { return FString(TEXT("Back to work")); }, [this] { if (auto* P = Player()) P->SetMenu(false); })]]
		+ SVerticalBox::Slot().AutoHeight()[Slide(TEXT("Volume"), AWCFx::MasterVolume, [](float V) { AWCFx::MasterVolume = V; GConfig->SetFloat(TEXT("WrongCaliber"), TEXT("Volume"), V, GGameUserSettingsIni); })]
		+ SVerticalBox::Slot().AutoHeight()[Slide(TEXT("Mouse speed"), [this] { auto* P = Player(); return P ? (P->Sensitivity - .2f) / 2 : .4f; }(), [this](float V) { if (auto* P = Player()) P->Sensitivity = .2f + V * 2; GConfig->SetFloat(TEXT("WrongCaliber"), TEXT("MouseSpeed"), .2f + V * 2, GGameUserSettingsIni); })]
		+ SVerticalBox::Slot().AutoHeight()[Btn([] { static const TCHAR* Q[] = {TEXT("Low"), TEXT("Medium"), TEXT("High"), TEXT("Epic"), TEXT("Cinematic")}; return FString(TEXT("Graphics: ")) + Q[FMath::Clamp(UGameUserSettings::GetGameUserSettings()->GetShadowQuality(), 0, 4)]; },
			[] { auto* S = UGameUserSettings::GetGameUserSettings(); const float Res = S->GetResolutionScaleNormalized(); S->SetOverallScalabilityLevel((FMath::Clamp(S->GetShadowQuality(), 0, 3) + 1) % 4); S->SetResolutionScaleNormalized(Res); S->ApplySettings(false); })]
		+ SVerticalBox::Slot().AutoHeight()[Btn([this] { return FString(FPlatformTime::Seconds() < SureUntil ? TEXT("Lose this shift? Click again") : TEXT("Start a new shift")); }, [this] { if (!GM.IsValid()) return; if (GM->ShiftOver() || FPlatformTime::Seconds() < SureUntil) GM->StartOver(); else SureUntil = FPlatformTime::Seconds() + 4; })]
		+ SVerticalBox::Slot().AutoHeight()[Btn([] { return FString(TEXT("Save and leave")); }, [this] { if (GM.IsValid()) { GM->SaveNow(); UKismetSystemLibrary::QuitGame(GM.Get(), nullptr, EQuitPreference::Quit, false); } })]];
}

int32 SWCHud::OnPaint(const FPaintArgs& Args, const FGeometry& Whole, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 L, const FWidgetStyle& Style, bool bEnabled) const
{
	auto* P = Player(); if (!P || !GM.IsValid()) return SCompoundWidget::OnPaint(Args, Whole, Cull, Out, L, Style, bEnabled);
	constexpr float Big = 1.25f; const FGeometry G = Whole.MakeChild(Whole.GetLocalSize() / Big, FSlateLayoutTransform(Big));
	const State& S = GM->Rules.Get(); const FVector2D Z = FVector2D(G.GetLocalSize()); const TSharedRef<FSlateFontMeasure> Meas = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	auto Rect = [&](double X, double Y, double W, double H, const FLinearColor& C) { FSlateDrawElement::MakeBox(Out, L, G.ToPaintGeometry(FVector2f(float(W), float(H)), FSlateLayoutTransform(FVector2f(float(X), float(Y)))), White(), ESlateDrawEffect::None, C); };
	// Align: 0 left, .5 centre, 1 right.
	auto Text = [&](const FString& T, double X, double Y, int32 Size, bool bBold, const FLinearColor& C, double Align = 0)
	{
		const FSlateFontInfo F = Font(Size, bBold); const FVector2D M = FVector2D(Meas->Measure(T, F)); const FVector2f At(float(X - M.X * Align), float(Y));
		FSlateDrawElement::MakeText(Out, L + 1, G.ToPaintGeometry(FVector2f(M), FSlateLayoutTransform(At + FVector2f(1, 1))), T, F, ESlateDrawEffect::None, FLinearColor(0, 0, 0, .7f * C.A));
		FSlateDrawElement::MakeText(Out, L + 2, G.ToPaintGeometry(FVector2f(M), FSlateLayoutTransform(At)), T, F, ESlateDrawEffect::None, C);
	};
	auto Bar = [&](double X, double Y, double W, double H, double F, const FLinearColor& C) { Rect(X, Y, W, H, FLinearColor(0, 0, 0, .65f)); Rect(X, Y, W * FMath::Clamp(F, 0., 1.), H, C); };
	const double Now = GM->GetWorld()->GetTimeSeconds(), CX = Z.X * .5;
	auto Plate = [&](const FString& T, double X, double Y, int32 Size, bool bBold, const FLinearColor& C, double Align = 0) { const FVector2D M = FVector2D(Meas->Measure(T, Font(Size, bBold))); Rect(X - M.X * Align - 9, Y - 4, M.X + 18, M.Y + 8, FLinearColor(.012f, .013f, .014f, .68f)); Text(T, X, Y, Size, bBold, C, Align); };

	// Top left: what you have, and what the next unlock is.
	Rect(24, 24, 330, 92, Panel); Text(TEXT("$") + N(int64(S.money)), 38, 30, 24, true, FMath::Lerp(Green, Paper, float(FMath::Clamp(1 - (Now - GM->MoneyFlash) * 4, 0., 1.))));
	int32 Next = -1; for (int32 g = 0; g < kGuns; ++g) if (!GM->Rules.Unlocked(Gun(g))) { Next = g; break; }
	const double Prev = Next > 0 ? kGunDefs[Next - 1].unlockXp : 0; Text(N(S.xp) + TEXT(" XP"), 340, 36, 13, true, Amber, 1);
	Bar(38, 74, 302, 8, Next >= 0 ? (S.xp - Prev) / (kGunDefs[Next].unlockXp - Prev) : 1, Amber);
	Text(Next >= 0 ? FString::Printf(TEXT("%s at %s XP"), UTF8_TO_TCHAR(kGunDefs[Next].name), *N(kGunDefs[Next].unlockXp)) : FString(TEXT("Everything on the list is approved")), 38, 88, 10, false, Dim);
	bool bBuy = false; if (!P->bShopOpen) for (auto& I : GM->Shop) if (I.Can() && I.Shown()) { bBuy = true; break; }
	if (!P->bShopOpen) Plate(bBuy ? TEXT("[Tab] Requisitions: something is affordable") : TEXT("[Tab] Requisitions"), 33, 124, 11, bBuy, bBuy ? Green : Dim);

	if (!P->bShopOpen && !GM->Goal.IsEmpty()) { Plate(GM->Goal, 33, 153, 13, true, Paper); Rect(24, 149, 3, 28, Amber); }
	if (GM->bGoalMark && !P->bShopOpen && !P->bMenuOpen) if (auto* PC = Cast<APlayerController>(P->GetController()))
	{
		FVector2D At; int32 VX = 1, VY = 1; PC->GetViewportSize(VX, VY);
		if (PC->ProjectWorldLocationToScreen(GM->GoalAt, At))
		{
			const double X = FMath::Clamp(At.X / VX, .04, .96) * Z.X, MY = FMath::Clamp(At.Y / VY, .24, .82) * Z.Y + FMath::Sin(Now * 3) * 4; for (int32 i = 0; i < 11; ++i) Rect(X - 11 + i, MY + i * 1.5, 22 - i * 2, 2, Amber);
			Plate(FString::Printf(TEXT("%.0f m"), FVector::Dist(GM->GoalAt, P->GetActorLocation()) / 100), X, MY - 30, 12, true, Paper, .5);
		}
		else
		{
			// Behind you: an arrow at the edge you should turn toward.
			const FVector To = GM->GoalAt - P->GetActorLocation(); const bool bRight = FRotator::NormalizeAxis(To.Rotation().Yaw - PC->GetControlRotation().Yaw) > 0; const double X = bRight ? Z.X - 40 : 40, MY = Z.Y * .5;
			for (int32 i = 0; i < 11; ++i) Rect(bRight ? X + i * 1.5 : X - i * 1.5, MY - 11 + i, 2, 22 - i * 2, Amber);
		}
	}

	// Top centre: the queue and the wall.
	Rect(CX - 210, 24, 420, 74, Panel); Text(N(GM->Rules.HordeLeft()), CX, 26, 22, true, Paper, .5); Text(TEXT("still in the queue"), CX, 57, 10, false, Dim, .5);
	const double Wf = S.wall / S.wallMax; Bar(CX - 196, 78, 392, 9, Wf, Wf < .3 ? Red : Wf < .6 ? Amber : Paper);
	if (GM->Rules.Surging()) Text(FString::Printf(TEXT("SURGE  %d"), FMath::CeilToInt32(S.surgeEnds - S.time)), CX, 104, 14, true, Red, .5); else if (GM->Rules.SurgeWarning()) Text(FString::Printf(TEXT("Surge in %d"), FMath::CeilToInt32(S.nextSurge - S.time)), CX, 104, 12, true, Amber, .5);

	// Right: each caliber, stockpile then rack. Only what is in play.
	auto Live = [&](int32 r) { return S.bay[r] || S.front[r] || GM->Rules.RoundInUse(Round(r)); };
	int32 Rows = 0; for (int32 r = 0; r < 7; ++r) if (Live(r)) ++Rows;
	const double RX = Z.X - 274; Rect(RX, 24, 250, 34 + Rows * 24, Panel); Text(TEXT("BAY"), RX + 168, 30, 9, true, Dim, 1); Text(TEXT("WALL"), RX + 236, 30, 9, true, Dim, 1); double Y = 48;
	for (int32 r = 0; r < 7; ++r)
	{
		if (!Live(r)) continue; const bool bNeed = S.guns[int(Rules::FirstGunFor(Round(r)))] > 0 && S.front[r] < 20;
		Rect(RX + 14, Y + 4, 5, 13, WCA::RoundColor(Round(r))); Text(WCA::RoundName(Round(r)).ToString(), RX + 28, Y, 12, false, Paper); Text(N(S.bay[r]), RX + 168, Y, 12, true, Paper, 1);
		Text(N(S.front[r]), RX + 236, Y, 12, true, bNeed && FMath::Fmod(Now, .8) < .5 ? Red : S.feed[r] ? Green : Paper, 1); Y += 24;
	}

	// Bottom: bucket on foot, gun on the turret.
	if (P->bOnTurret)
	{
		static const Gun Gs[] = {Gun::MachineGun, Gun::HeavyGun, Gun::Launcher, Gun::Railgun}; const double BX = Z.X - 24 - 250, BY = Z.Y - 24 - 142; Rect(BX, BY, 250, 142, Panel);
		for (int32 i = 0; i < 4; ++i)
		{
			const Gun Q = Gs[i]; const int32 R = int(kGunDefs[int(Q)].round); const bool bOn = P->Turret == Q, bOk = GM->Rules.TurretAllowed(Q); const double X = BX + 14, RY = BY + 8 + i * 28; if (bOn) Rect(X - 6, RY - 2, 234, 26, FLinearColor(.10f, .095f, .075f, 1));
			Text(FString::Printf(TEXT("%d  %s"), i + 1, *WCA::RoundName(Round(R)).ToString()), X, RY, 12, true, bOn ? Paper : bOk ? Dim : Faint); Text(bOk ? N(S.front[R]) : FString(TEXT("Not approved")), BX + 236, RY, 11, false, !bOk ? Faint : S.front[R] < 10 ? Red : Paper, 1);
		}
		Bar(BX + 14, BY + 126, 222, 7, P->Heat, P->bHot ? Red : FMath::Lerp(Paper, Red, P->Heat)); if (P->bHot) Text(TEXT("Barrel is resting"), CX, Z.Y * .5 + 40, 12, true, Red, .5);
		const FLinearColor C = P->KillMark > 0 ? Red : Paper; const double q = 7 + P->Heat * 8, M = Z.Y * .5; Rect(CX - q - 9, M - 1, 9, 2, C); Rect(CX + q, M - 1, 9, 2, C); Rect(CX - 1, M - q - 9, 2, 9, C); Rect(CX - 1, M + q, 2, 9, C);
		if (P->HitMark > 0) for (int32 a = 0; a < 4; ++a) { const double sx = a & 1 ? 1 : -1, sy = a & 2 ? 1 : -1; for (int32 k = 0; k < 5; ++k) Rect(CX + sx * (5 + k * 2) - 1, M + sy * (5 + k * 2) - 1, 2, 2, C); }
	}
	else
	{
		const int32 n = P->InBucket(), Cap = GM->Rules.BucketSize(); const double BX = CX - 210, BY = Z.Y - 74; Rect(BX, BY, 420, 50, Panel); Text(P->bCarrying ? TEXT("For the wall") : TEXT("Bucket"), BX + 14, BY + 6, 11, false, Dim); Text(FString::Printf(TEXT("%d / %d"), n, Cap), BX + 406, BY + 5, 12, true, n >= Cap ? Amber : Paper, 1);
		Rect(BX + 14, BY + 30, 392, 10, FLinearColor(0, 0, 0, .65f)); double X = BX + 14; for (int32 r = 0; r < kRounds; ++r) { const double w = 392. * P->Bucket[r] / Cap; if (w > 0) { Rect(X, BY + 30, FMath::Max(1., w - 1), 10, WCA::RoundColor(Round(r))); X += w; } }
		Rect(CX - 2, Z.Y * .5 - 2, 4, 4, P->bCanDig ? Amber : FLinearColor(Paper.R, Paper.G, Paper.B, .6f));
	}
	if (!P->Prompt.IsEmpty() && !P->bShopOpen) { if (P->bOnTurret) Text(P->Prompt, Z.X - 38, Z.Y - 190, 11, false, Dim, 1); else Plate(P->Prompt, CX, Z.Y * .5 + 46, 14, true, Paper, .5); }

	// Banner and public address.
	if (GM->BannerAge < 4) { const float A = FMath::Clamp(FMath::Min(GM->BannerAge * 4, (4 - GM->BannerAge) * 1.5f), 0.f, 1.f); Text(GM->Banner, CX, Z.Y * .22, 36, true, FLinearColor(Paper.R, Paper.G, Paper.B, A), .5); Text(GM->BannerNote, CX, Z.Y * .22 + 52, 14, false, FLinearColor(Amber.R, Amber.G, Amber.B, A), .5); }
	if (GM->CaptionAge < 7)
	{
		const FString Said = GM->Caption.Left(int32(GM->CaptionAge * 45)); const float A = FMath::Clamp((7 - GM->CaptionAge) * 1.5f, 0.f, 1.f); const FVector2D M = FVector2D(Meas->Measure(GM->Caption, Font(15))); const double X = CX - M.X * .5, YY = P->bOnTurret ? Z.Y * .22 + 84 : Z.Y - 140;
		Rect(X - 18, YY - 8, M.X + 36, 40, FLinearColor(.018f, .019f, .02f, .72f * A)); Rect(X - 18, YY - 8, 3, 40, FLinearColor(Amber.R, Amber.G, Amber.B, A)); Text(Said, X, YY, 15, false, FLinearColor(Paper.R, Paper.G, Paper.B, A));
	}
	return SCompoundWidget::OnPaint(Args, Whole, Cull, Out, L + 4, Style, bEnabled);
}
