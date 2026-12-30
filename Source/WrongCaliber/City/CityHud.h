// The instruments on deck and the menu surface above them.
#pragma once
#include "CoreMinimal.h"
#include "Widgets/DeclarativeSyntaxSupport.h"
#include "Widgets/SCompoundWidget.h"
class AWCCityMode; class AWCCityPlayer; namespace DeckHud { struct FCache; }

class SWCCityHud : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SWCCityHud) {} SLATE_ARGUMENT(TWeakObjectPtr<AWCCityMode>, Game) SLATE_END_ARGS()
	void Construct(const FArguments& Args);
	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;
private:
	AWCCityPlayer* Player() const;
	TSharedRef<SWidget> Button(TFunction<FString()> Label, TFunction<void()> Do, TFunction<bool()> Can = {}, float Width = 340, TFunction<FString()> Sub = {});
	TSharedRef<SWidget> TitlePanel(); TSharedRef<SWidget> PickPanel(); TSharedRef<SWidget> ShopPanel(); TSharedRef<SWidget> PausePanel(); TSharedRef<SWidget> SettingsPanel(); TSharedRef<SWidget> ReportPanel();
	TWeakObjectPtr<AWCCityMode> GM;
	mutable TSharedPtr<DeckHud::FCache> Instruments;
};
