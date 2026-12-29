// Breakwater public works. One hit surface, in the same units as the printing dies.
#pragma once

#include "CoreMinimal.h"
#include "Widgets/SLeafWidget.h"
#include "Widgets/DeclarativeSyntaxSupport.h"

class AWCCityMode;
enum class ECityPage : uint8;

class SWCCityMenu final : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SWCCityMenu) {}
		SLATE_ARGUMENT(TWeakObjectPtr<AWCCityMode>, Game)
	SLATE_END_ARGS()
	void Construct(const FArguments& Args);
	static FVector2D Where(FName Button);
	virtual bool SupportsKeyboardFocus() const override { return true; }
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D::ZeroVector; }
	virtual void Tick(const FGeometry&, double, float) override;
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry&, const FSlateRect&, FSlateWindowElementList&, int32, const FWidgetStyle&, bool) const override;
	virtual FReply OnKeyDown(const FGeometry&, const FKeyEvent&) override;
	virtual FReply OnMouseMove(const FGeometry&, const FPointerEvent&) override;
	virtual FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent&) override;
	virtual FReply OnMouseButtonDoubleClick(const FGeometry& G, const FPointerEvent& E) override { return OnMouseButtonDown(G, E); }
	virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override;
	virtual void OnMouseCaptureLost(const FCaptureLostEvent&) override;
	virtual FCursorReply OnCursorQuery(const FGeometry&, const FPointerEvent&) const override;

private:
	void Layout();
	void Select(int32 Index);
	void Section(int32 Index);
	void Activate(int32 Direction = 1);
	void Slide(float Value);
	void Skip();
	int32 Hit(FVector2D At) const;
	TWeakObjectPtr<AWCCityMode> GM;
	// Each section of the shop shows only the city's visible item indices.
	TArray<int32> Items;
	ECityPage Page{};
	int32 Selected = 0, Count = 0, Dept = 0, TabHover = -1, DownIndex = -1;
	bool bOpen = false, bReduce = false, bDragging = false, bProfile = false;
	double Opened = 0, Changed = 0, Purchased = -10;
	float Previous = 0;
	FString Order;
	double TickMs = 0;
	mutable double TotalMs = 0, MaxMs = 0;
	mutable int32 Samples = 0;
};
