// The whole screen layer: status, captions, requisitions, pause. Reads the rules, never changes them.
#pragma once
#include "CoreMinimal.h"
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
	TSharedRef<SWidget> ShopPanel();
	TSharedRef<SWidget> MenuPanel();
	TWeakObjectPtr<AWCGameMode> GM;
	double SureUntil = 0;
};
