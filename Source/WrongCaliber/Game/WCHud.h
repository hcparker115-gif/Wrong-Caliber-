// Every screen: title, kit choice, planning, the shift, requisitions, pause, settings and the report. Reads the rules, never changes them.
#pragma once
#include "CoreMinimal.h"
#include "Rules/WCRules.h"
#include "Widgets/DeclarativeSyntaxSupport.h"
#include "Widgets/SCompoundWidget.h"
class AWCGameMode;
class AWCPlayer;

class SWCHud : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SWCHud) {}
		SLATE_ARGUMENT(TWeakObjectPtr<AWCGameMode>, Game)
	SLATE_END_ARGS()
	void Construct(const FArguments& Args);
	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;
private:
	AWCPlayer* Player() const;
	// A flat, square button. Bright when it can be used, a pointer when hovered.
	TSharedRef<SWidget> Button(TFunction<FString()> Label, TFunction<void()> Do, TFunction<bool()> Can = {}, float Width = 340, TFunction<FString()> Sub = {});
	TSharedRef<SWidget> TitlePanel(); TSharedRef<SWidget> ChoosePanel(); TSharedRef<SWidget> BuildPanel(); TSharedRef<SWidget> ShopPanel(); TSharedRef<SWidget> PausePanel(); TSharedRef<SWidget> SettingsPanel(); TSharedRef<SWidget> ReportPanel();
	TWeakObjectPtr<AWCGameMode> GM;
	double SureUntil = 0;
};
