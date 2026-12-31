#include "City/CityMenu.h"
#include "City/CityMode.h"
#include "City/CityMobs.h"
#include "City/CityPlayer.h"
#include "Game/WCFx.h"
#include "Game/WCPlayer.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/GameUserSettings.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Rendering/DrawElements.h"
#include "Rendering/SlateRenderer.h"
#include "Styling/CoreStyle.h"
#include "Widgets/SViewport.h"

namespace Weighbridge
{
using PageId = ECityPage;
using V = FVector2f;
using C = FColor;
constexpr C Ink(16, 30, 33), Deep(9, 20, 23), Steel(33, 52, 54), Rule(68, 89, 88);
constexpr C Paper(242, 235, 210), Soft(184, 200, 190), Gold(255, 187, 47), Rust(200, 65, 34);
constexpr C Teal(21, 112, 113), Mint(124, 221, 183), Pencil(71, 83, 78);
constexpr const TCHAR* Departments[] = { TEXT("CITY"), TEXT("TURRETS"), TEXT("DECK"), TEXT("SALVAGE"), TEXT("PAINT") };
constexpr int32 NumDepts = UE_ARRAY_COUNT(Departments);
constexpr int32 TabBase = 100;
constexpr float SlideLeft = 617, SlideWidth = 308;

struct Frame
{
	float Scale, Width, Mid;
	explicit Frame(FVector2D Size)
	{
		Scale = FMath::Max(.01f, FMath::Min(float(Size.X / 1920.), float(Size.Y / 1080.)));
		Width = float(Size.X) / Scale;
		Mid = (Width - 1920) * .5f;
	}
};
struct Die
{
	float X, Y, W, H;
	bool Contains(FVector2D P) const { return P.X >= X && P.X < X + W && P.Y >= Y && P.Y < Y + H; }
};

// The test rig, pointer and printing press all use these same stops.
// None is the requisitions desk, visible only while the pawn has bShop set.
inline int32 ShopRows = 6;      // six rows fill the page; more than that and they close up
// Title has a fourth row on top once there is a city to go back to.
bool GKept = false, GSure = false;
FString GKeptLabel;
Die Stop(PageId Page, int32 I)
{
	switch (Page)
	{
	case PageId::Title: return {86, (GKept ? 558 : 590) + I * 91.f, 500, 82};
	case PageId::Pause: return {86, 455 + I * 91.f, 500, 82};
	case PageId::Pick: return I == 3 ? Die{170, 931, 265, 73} : Die{170 + 536.f * I, 258, 508, 631};
	case PageId::Settings: return I == 8 ? Die{204, 904, 310, 76} : Die{204, 257 + 76.f * I, 869, 70};
	case PageId::Report: return {1166, 673 + 85.f * I, 548, 76};
	case PageId::None:
		if (I >= TabBase) return {160 + 1600.f / NumDepts * (I - TabBase), 232, 1600.f / NumDepts - 5, 70};
		return I < 0 ? Die{1510, 914, 250, 74} : Die{160, 334 + I * FMath::Min(89.f, 534.f / ShopRows), 852, FMath::Min(83.f, 534.f / ShopRows - 6)};
	default: return {};
	}
}
bool IsSlider(int32 I) { return I >= 3 && I <= 5; }
float Value(int32 I)
{
	return FMath::Clamp(I == 3 ? (AWCPlayer::Fov - 70) / 40 : I == 4 ? AWCFx::MasterVolume : (AWCPlayer::Sensitivity - .2f) / 2, 0.f, 1.f);
}
bool Anchored(PageId P) { return P == PageId::Title || P == PageId::Pause; }
FVector2D Mouse(const FGeometry& G, const FPointerEvent& E, PageId P)
{
	const FVector2D Size(G.GetLocalSize());
	const Frame F(Size);
	return G.AbsoluteToLocal(E.GetScreenSpacePosition()) / F.Scale - FVector2D(Anchored(P) ? 0 : F.Mid, (Size.Y / F.Scale - 1080) * .5);
}
float Ease(double Age, double Duration)
{
	const float T = FMath::Clamp(float(Age / Duration), 0.f, 1.f);
	return 1 - (1 - T) * (1 - T) * (1 - T);
}
FString Number(double N) { return FText::AsNumber(int64(N)).ToString(); }
FString Time(double T) { return FString::Printf(TEXT("%02d:%02d"), int32(T / 60), int32(T) % 60); }

// All ink is one triangle batch. Type is on the next layer, with no external
// brushes, files, dynamic materials or font atlases to manage.
struct Press
{
	const FGeometry& G;
	FSlateWindowElementList& Out;
	int32 Layer;
	TSharedRef<FSlateFontMeasure> Measure;
	TArray<FSlateVertex> Vertices;
	TArray<SlateIndex> Indices;
	float DX = 0, DY = 0;
	Press(const FGeometry& In, FSlateWindowElementList& Elements, int32 L)
		: G(In), Out(Elements), Layer(L), Measure(FSlateApplication::Get().GetRenderer()->GetFontMeasureService())
	{
		Vertices.Reserve(5200);
		Indices.Reserve(8000);
	}
	void Print()
	{
		FSlateDrawElement::MakeCustomVerts(Out, Layer, FSlateResourceHandle(), Vertices, Indices, nullptr, 0, 0);
	}
	void Point(V P, C Color)
	{
		Vertices.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(G.GetAccumulatedRenderTransform(), P + V(DX, DY), V(.5f, .5f), Color));
	}
	void Quad(V A, V B, V D, V E, C Color)
	{
		const SlateIndex N = SlateIndex(Vertices.Num());
		Point(A, Color); Point(B, Color); Point(D, Color); Point(E, Color);
		Indices.Append({N, SlateIndex(N+1), SlateIndex(N+2), N, SlateIndex(N+2), SlateIndex(N+3)});
	}
	void Box(float X, float Y, float W, float H, C Color)
	{
		Quad({X,Y}, {X+W,Y}, {X+W,Y+H}, {X,Y+H}, Color);
	}
	void Sheet(float X, float Y, float W, float H, float Cut, C Color)
	{
		Box(X,Y,W-Cut,H,Color);
		Quad({X+W-Cut,Y}, {X+W,Y+Cut}, {X+W,Y+H}, {X+W-Cut,Y+H}, Color);
	}
	void Line(V A, V B, float W, C Color)
	{
		const V D = (B - A).GetSafeNormal() * (W * .5f), N(-D.Y, D.X);
		Quad(A-N, B-N, B+N, A+N, Color);
	}
	void Disc(float X, float Y, float R, C Color, int32 Steps = 20)
	{
		const SlateIndex N = SlateIndex(Vertices.Num());
		for (int32 I=0; I<Steps; ++I)
		{
			float S, Co;
			FMath::SinCos(&S, &Co, I * (2.f * PI / Steps));
			Point({X + R*Co, Y + R*S}, Color);
			if (I >= 2) Indices.Append({N, SlateIndex(N+I-1), SlateIndex(N+I)});
		}
	}
	void Text(const FString& S, float X, float Y, int32 Size, C Color, bool Bold = true, float Align = 0, float Limit = 0)
	{
		if (S.IsEmpty()) return;
		FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle(Bold ? "Bold" : "Regular", Size);
		V M(Measure->Measure(S, Font));
		if (Limit > 0 && M.X > Limit)
		{
			Font.Size = FMath::Max(10, FMath::FloorToInt(Size * Limit / M.X));
			M = V(Measure->Measure(S, Font));
		}
		const V At(X + DX - M.X * Align, Y + DY - M.Y * .5f);
		FSlateDrawElement::MakeText(Out, Layer + 1, G.ToPaintGeometry(M, FSlateLayoutTransform(At)), S, Font, ESlateDrawEffect::None, FLinearColor::FromSRGBColor(Color));
	}
	void Arrow(float X, float Y, C Color, float S = 1)
	{
		Box(X, Y-3*S, 31*S, 6*S, Color);
		Quad({X+18*S,Y-13*S}, {X+26*S,Y-13*S}, {X+39*S,Y}, {X+31*S,Y}, Color);
		Quad({X+18*S,Y+13*S}, {X+26*S,Y+13*S}, {X+39*S,Y}, {X+31*S,Y}, Color);
	}
	void Stripes(float X, float Y, int32 N, float Pitch, float H, C Color)
	{
		for (int32 I=0; I<N; ++I, X+=Pitch)
			Quad({X,Y+H}, {X+H*.52f,Y}, {X+H*.52f+Pitch*.52f,Y}, {X+Pitch*.52f,Y+H}, Color);
	}
	void Mark(float X, float Y, C Color)
	{
		for (int32 I=0; I<3; ++I)
		{
			const float U = X + I * 16;
			Quad({U,Y}, {U+12,Y}, {U+21,Y+24}, {U+9,Y+24}, Color);
		}
		Box(X+9,Y+29,44,5,Color);
	}
	void Cross(float X, float Y, C Color)
	{
		Box(X-10,Y-1,20,2,Color); Box(X-1,Y-10,2,20,Color);
	}
	// Small, fixed-seed areas of missing ink, printed over the large type.
	void Wear(float X, float Y, float W, float H, int32 N, C Color)
	{
		FRandomStream Random(913);
		for (int32 I=0; I<N; ++I)
			Box(X+Random.FRand()*W, Y+Random.FRand()*H, .8f+Random.FRand()*5, .65f+Random.FRand()*1.7f, Color);
	}

	// Steel alphabet. Each die has a 60 x 100 body, two corner chamfers
	// and a continuous web across the enclosed letters for stencil bridges.
	void Word(const TCHAR* S, float X, float Y, float W, float H, C Color, C Ground)
	{
		const int32 N = FCString::Strlen(S);
		float Units = -6;
		for (int32 I=0; I<N; ++I) Units += S[I]=='I' ? 26 : S[I]==' ' ? 32 : 66;
		const float A = W / Units, B = H / 100;
		for (; *S; ++S)
		{
			auto R = [&](float U, float T, float Width, float Height) { Box(X+U*A,Y+T*B,Width*A,Height*B,Color); };
			auto Q = [&](float U, float T, float D, float E, float J, float K, float L, float M)
			{
				Quad({X+U*A,Y+T*B}, {X+D*A,Y+E*B}, {X+J*A,Y+K*B}, {X+L*A,Y+M*B}, Color);
			};
			auto Cap = [&](float T, float Sign)
			{
				Q(0,T+Sign*12, 11,T, 49,T, 60,T+Sign*12);
				R(0,T+(Sign<0 ? -18 : 12),60,6);
			};
			switch (*S)
			{
			case 'W':
				Q(0,0,15,0,21,100,6,100); Q(11,100,24,23,34,23,25,100);
				Q(35,100,26,23,36,23,49,100); Q(45,0,60,0,54,100,39,100); break;
			case 'R': case 'B':
				R(0,0,19,100); R(18,0,31,18); Q(48,0,60,12,60,45,48,55);
				R(41,12,10,34); R(18,40,32,18);
				if (*S=='R') Q(26,54,47,54,60,100,39,100);
				else { R(41,56,19,32); R(15,82,34,18); Q(48,82,60,82,60,88,48,100); Q(40,48,50,48,60,58,40,58); }
				Box(X+26*A,Y,4*A,18*B,Ground); break;
			case 'O': case 'C': case 'G':
				Cap(0,1); Cap(100,-1); R(0,17,19,66);
				R(41,17,19,*S=='O' ? 66 : 17); R(41,*S=='G' ? 46 : 66,19,*S=='G' ? 37 : 17);
				if (*S=='G') R(28,46,32,16);
				if (*S=='O') Box(X+27*A,Y,5*A,100*B,Ground);
				break;
			case 'N': R(0,0,17,100); R(43,0,17,100); Q(12,0,21,0,49,84,43,100); Q(12,0,12,25,39,100,45,100); break;
			case 'A': Q(0,100,14,0,31,0,20,100); Q(29,0,46,0,60,100,40,100); R(16,62,28,16); R(24,0,12,17); break;
			case 'L': R(0,0,20,100); R(20,81,40,19); break;
			case 'I': R(0,0,20,100); break;
			case 'E': R(0,0,19,100); R(18,0,42,18); R(18,40,35,18); R(18,82,42,18); break;
			case 'K': R(0,0,19,100); Q(13,55,40,0,60,0,26,68); Q(20,55,35,37,60,100,38,100); break;
			}
			X += (*S=='I' ? 26 : *S==' ' ? 32 : 66)*A;
		}
	}

	// Three different cross-sections. The bands are facets of a single case.
	void Round(float X, float Base, int32 Kind, float S, C Accent)
	{
		const float R = Kind == 0 ? 23 : Kind == 1 ? 35 : 41;
		const float H = Kind == 0 ? 220 : Kind == 1 ? 135 : 188;
		auto Part = [&](float Z, float Top, float W0, float W1, C Paint)
		{
			Quad({X-W0*S,Base-Z*S}, {X-W1*S,Base-Top*S}, {X+W1*S,Base-Top*S}, {X+W0*S,Base-Z*S}, Paint);
		};
		auto Band = [&](float Z, float Top, float W0, float W1, C Body, C Light)
		{
			Part(Z,Top,W0,W1,Ink);
			Part(Z+1,Top-1,W0-3,W1-3,Body);
			auto Shade = [&](float A, float B, C Hue)
			{
				Quad({X+W0*A*S,Base-(Z+2)*S}, {X+W1*A*S,Base-(Top-2)*S},
					{X+W1*B*S,Base-(Top-2)*S}, {X+W0*B*S,Base-(Z+2)*S}, Hue);
			};
			Shade(-.72f,-.43f,Light); Shade(-.34f,-.27f,Paper); Shade(.28f,.76f,C(20,25,26,105)); Shade(.76f,.9f,Ink);
		};
		constexpr C Brass(203,137,54), Shine(255,213,116), Copper(185,81,39), Bright(244,152,77);
		if (Kind == 0)
		{
			Band(210,249,15,12,Copper,Bright); Band(247,275,12,6,Copper,Bright);
			Part(273,297,6,1,Ink); Part(273,289,4,1,Bright);
			Band(10,176,R,R-1,Brass,Shine); Band(175,196,R-1,17,Brass,Shine); Band(195,H,17,17,Brass,Shine);
		}
		else if (Kind == 1)
		{
			Band(129,160,31,29,Copper,Bright); Band(158,176,29,23,Copper,Bright);
			Band(174,185,23,13,Copper,Bright); Part(184,188,13,6,Ink);
			Band(13,H,R,R-1,Brass,Shine);
		}
		else
		{
			Band(36,H+36,R,R,Accent,C(245,132,94));
			for (int32 I=-6; I<=6; ++I) Box(X+(I*5.f)*S,Base-217*S,1.5f*S,159*S,C(20,28,31,95));
			Part(217,224,R,R-5,Ink); Part(215,218,R-3,R-3,Bright);
			Band(8,51,R+2,R+2,Brass,Shine);
			Part(42,46,R+2,R+2,Ink);
		}
		Part(0,15,R+3,R+3,Ink); Part(2,8,R,R,Shine); Part(10,12,R-5,R-5,Brass);
	}
	void Ruler(float X, float Y, int32 N, float Pitch, C Color, float Travel = 0)
	{
		for (int32 I=0; I<N; ++I)
			Box(X+I*Pitch+Travel,Y,2,I%5==0 ? 16 : 7,Color);
	}
	void Row(Die D, const TCHAR* Label, int32 I, bool Hot, bool Light = false)
	{
		const C Fg = Hot || Light ? Ink : Paper;
		const float Y = D.Y+D.H*.5f;
		Sheet(D.X,D.Y,D.W,D.H,Hot ? 19 : 0,Hot ? Gold : Light ? C(216,211,190) : Steel);
		Text(FString::Printf(TEXT("%02d"),I+1),D.X+22,Y,14,Hot || Light ? Pencil : Soft);
		Box(D.X+69,D.Y+17,2,D.H-34,Hot || Light ? C(44,55,48,90) : Rule);
		Text(Label,D.X+94,Y,22,Fg);
		if (Hot) Arrow(D.X+D.W-70,Y,Ink);
	}
};

void Gate(Press& P, AWCCityMode& GM, float Width, int32 Sel, float Cursor, float Seat, float Travel)
{
	const bool Break = GM.Page == PageId::Pause;
	const float Edge = 759 - Seat*60;
	P.Box(0,0,Width,1080,C(4,14,16,Break ? 112 : 10));
	P.Quad({0,0},{Edge+22,0},{Edge-90,1080},{0,1080},C(5,12,15,145));
	P.Quad({0,0},{Edge,0},{Edge-112,1080},{0,1080},Ink);
	P.Quad({Edge-15,0},{Edge-5,0},{Edge-117,1080},{Edge-127,1080},Teal);
	P.Quad({Edge-15,0},{Edge-5,0},{Edge-33,270},{Edge-43,270},Gold);
	// The edge of the gate is a moving chain. Only the links travel.
	for (int32 I=-1; I<29; ++I)
	{
		const float Y=I*40.f+Travel;
		const float X=Edge-10-Y*112/1080;
		P.Quad({X-5,Y},{X+5,Y},{X+1.5f,Y+34},{X-8.5f,Y+34},Deep);
		P.Quad({X-3,Y+2},{X+3,Y+2},{X,Y+31},{X-6,Y+31},Y<270 ? Gold : Rule);
		P.Box(X-4,Y+24,4,4,Ink);
	}
	P.Mark(86,77,Gold);
	P.Text(TEXT("MUNICIPAL  SALVAGE"),161,94,16,Paper);
	P.Text(TEXT("01   /   BW"),611,94,14,Soft,true,1);
	P.Box(86,139,525,2,Rule);
	if (Break)
	{
		P.Word(TEXT("ON BREAK"),86,192,525,112,Paper,Ink);
		P.Text(GM.SavedAt < 0 ? FString(TEXT("Paused. The city is written down once a minute.")) : FString::Printf(TEXT("Paused. Last written down %s ago."),*Time(FMath::Max(0.,GM.Played-GM.SavedAt))),86,360,19,Soft,false,0,525);
		P.Stripes(86,401,15,17,13,Gold);
	}
	else
	{
		P.Word(TEXT("WRONG"),86,195-18*Seat,525,154,Paper,Ink);
		P.Word(TEXT("CALIBER"),86,364+14*Seat,525,144,Gold,Ink);
		P.Wear(86,195,525,313,420,C(10,24,26,110));
		P.Box(86,542,525,2,Rule);
	}
	const TCHAR* Start[] = {TEXT("CONTINUE"),GSure ? TEXT("REPLACE THE OLD ONE?") : GKept ? TEXT("NEW CITY") : TEXT("START THE CITY"),TEXT("SETTINGS"),TEXT("QUIT")};
	const int32 First = GKept ? 0 : 1;
	static const TCHAR* Pause[] = {TEXT("RESUME"),TEXT("SETTINGS"),TEXT("START AGAIN"),TEXT("QUIT")};
	for (int32 I=0; I<(Break ? 4 : 4-First); ++I)
		P.Row(Stop(GM.Page,I),Break ? Pause[I] : Start[I+First],I,I==Sel);
	P.Box(64,Stop(GM.Page,0).Y+91*Cursor,10,82,Gold);
	P.Ruler(86,942,50,10,Rule);
	P.Text(Break ? TEXT("ARROWS   Select       ENTER   Confirm       ESC   Resume") : TEXT("ARROWS   Select       ENTER   Confirm"),86,991,15,Soft,true,0,520);
	// The builder's plate drops into the lower stop after the gate catches.
	P.DY+=Seat*95;
	const float X = Width - 465;
	P.Sheet(X,879,380,125,26,C(8,21,23,238));
	P.Box(X,879,8,125,Gold);
	P.Box(X+27,938,316,2,Rule);
	if (!Break && !GKept) P.Ruler(X+220,958,12,10,Rule);
	P.Stripes(X+280,902,5,13,13,Gold);
	P.Text(Break ? TEXT("TRIP METER") : TEXT("01   /   BREAKWATER"),X+30,916,17,Gold);
	P.Text(Break ? FString::Printf(TEXT("%.0f m     /     %s"),GM.City->Drive.Gone/100.,*Time(GM.Played)) : GKept ? GKeptLabel : FString(TEXT("Population  1")),X+30,966,20,Paper,true,0,Break || GKept ? 307 : 181);
	P.DY-=Seat*95;
}

void Pick(Press& P, int32 Sel, float Lift, double Age)
{
	static constexpr C Label[] = {C(127,177,107),C(234,172,55),C(208,75,44)};
	static constexpr const TCHAR* Cal[] = {TEXT("5.56"), TEXT("9 mm"), TEXT("12 GA")};
	static constexpr const TCHAR* Hand[] = {TEXT("Surplus rifle"),TEXT("Service pistol"),TEXT("Break-action")};
	static constexpr const TCHAR* Guns[] = {TEXT("Two long-range turrets"),TEXT("Two rapid-fire turrets"),TEXT("Two slug turrets")};
	static constexpr const TCHAR* Detail[] = {TEXT("RIFLE"),TEXT("PISTOL"),TEXT("SLUG")};
	P.Sheet(170,61,1580,161,32,Ink);
	P.Mark(205,101,Gold);
	P.Text(TEXT("STANDARD ISSUE"),285,120,37,Paper);
	P.Text(TEXT("The street has all three. You get one."),286,178,19,Soft,false);
	P.Text(TEXT("300 ROUNDS   /   2 TURRETS"),1704,143,18,Gold,true,1);
	for (int32 I=0; I<3; ++I)
	{
		const Die D = Stop(PageId::Pick,I);
		const bool Hot = I==Sel;
		const float X = D.X, Y = D.Y, Rise = 1-Ease(Age-.028*I,.16);
		const C Stock = Hot ? Paper : C(203,204,183);
		P.Box(X+9,Y+11,D.W,D.H,C(4,11,14,140));
		if (Hot) P.Sheet(X-6,Y-6,D.W+12,D.H+12,38,Gold);
		P.Sheet(X,Y,D.W,D.H,34,Stock);
		P.Sheet(X,Y,D.W,66,34,Label[I]);
		P.Text(FString::Printf(TEXT("LOT   /   0%d"),I+1),X+30,Y+33,16,Ink);
		P.Text(Detail[I],X+460,Y+33,16,Ink,true,1);
		for (int32 J=0; J<29; ++J)
			P.Line({X+31+J*12,Y+402},{X+164+J*12,Y+94},1.5f,C(34,50,43,34));
		P.Cross(X+45,Y+112,Pencil); P.Cross(X+463,Y+112,Pencil);
		P.Cross(X+45,Y+386,Pencil); P.Cross(X+463,Y+386,Pencil);
		const float Foot = Y+389-((I==0) ? 0 : I==1 ? 40 : 25)+Rise*26;
		for (int32 J=-1; J<=1; ++J)
		{
			const float S = (I==0 ? .89f : I==1 ? 1.17f : 1.06f) * (J ? .85f : 1.f);
			const float Mid = X+254+J*(I==0 ? 75 : I==1 ? 106 : 113);
			const float Up = Hot && J==0 ? 19*Lift : 0;
			const float Shadow=(I==0 ? 26 : I==1 ? 38 : 44)*S-Up*.33f;
			P.Box(Mid-Shadow,Foot+4-Up*.58f,2*Shadow,4,C(38,45,39,Up>0 ? 46 : 88));
			P.Round(Mid,Foot-Up,I,S,Label[I]);
		}
		P.Box(X+28,Y+420,D.W-56,3,Ink);
		P.Text(Cal[I],X+29,Y+478,53,Ink);
		P.Text(Hand[I],X+475,Y+478,20,Ink,true,1,226);
		P.Text(Guns[I],X+30,Y+538,18,Pencil);
		P.Box(X,Y+578,D.W,53,Hot ? Gold : Ink);
		P.Text(Hot ? TEXT("ISSUE THIS KIT") : TEXT("SELECT"),X+30,Y+604,16,Hot ? Ink : Soft);
		if (Hot) P.Arrow(X+438,Y+604,Ink,.85f);
		else P.Stripes(X+393,Y+597,6,13,14,Rule);
	}
	P.Row(Stop(PageId::Pick,3),TEXT("BACK"),3,Sel==3);
	P.Box(1130,931,620,73,Ink);
	P.Text(TEXT("ARROWS   Select       ENTER   Issue       ESC   Back"),1709,967,16,Paper,true,1);
}

void Settings(Press& P, int32 Sel, bool Reduce, float Cursor, float Seat)
{
	P.Sheet(156,66,1608,948,42,Ink);
	P.Box(156,66,976,948,Paper);
	P.Mark(204,122,Teal);
	P.Text(TEXT("SETTINGS"),283,139,37,Ink);
	P.Text(TEXT("CALIBRATION   /   01"),1073,139,15,Pencil,true,1);
	P.Box(204,199,869,4,Ink);
	P.Text(TEXT("UP / DOWN   Select       LEFT / RIGHT   Adjust       ENTER   Change       ESC   Back"),204,228,15,Pencil,true,0,869);
	const auto* User = UGameUserSettings::GetGameUserSettings();
	static constexpr const TCHAR* Names[] = {TEXT("Quality"),TEXT("Window"),TEXT("Vertical sync"),TEXT("Field of view"),TEXT("Volume"),TEXT("Mouse speed"),TEXT("Invert look"),TEXT("Reduce motion")};
	static constexpr const TCHAR* Quality[] = {TEXT("Low"),TEXT("Medium"),TEXT("High"),TEXT("Epic"),TEXT("Cinematic")};
	const FString Values[] = {
		Quality[FMath::Clamp(User->GetShadowQuality(),0,4)],
		User->GetFullscreenMode()==EWindowMode::Windowed ? TEXT("Windowed") : TEXT("Full screen"),
		User->IsVSyncEnabled() ? TEXT("On") : TEXT("Off"),
		FString::Printf(TEXT("%.0f"),AWCPlayer::Fov), FString::Printf(TEXT("%.0f%%"),100*AWCFx::MasterVolume),
		FString::Printf(TEXT("%.2f"),AWCPlayer::Sensitivity), AWCPlayer::bInvert ? TEXT("On") : TEXT("Off"), Reduce ? TEXT("On") : TEXT("Off")
	};
	for (int32 I=0; I<8; ++I)
	{
		const Die D = Stop(PageId::Settings,I);
		const float Y = D.Y+35;
		if (I==Sel) P.Sheet(D.X,D.Y,D.W,D.H,17,Gold);
		else P.Box(D.X,D.Y+D.H,D.W,1.6f,C(167,168,146));
		P.Text(Names[I],D.X+20,Y,21,Ink);
		if (IsSlider(I))
		{
			const float W = SlideWidth * Value(I);
			for (int32 J=0; J<=10; ++J) P.Box(SlideLeft+SlideWidth*J/10,Y+10,1.5f,J%5==0 ? 8 : 4,Pencil);
			P.Box(SlideLeft,Y-4,SlideWidth,8,C(145,149,132));
			P.Box(SlideLeft,Y-4,W,8,Teal);
			P.Box(SlideLeft+W-8,Y-16,16,32,Ink);
		}
		else
		{
			P.Text(TEXT("<"),776,Y,18,Pencil); P.Text(TEXT(">"),1041,Y,18,Pencil);
		}
		P.Text(Values[I],IsSlider(I) ? 1043 : 912,Y,19,Ink,true,IsSlider(I) ? 1 : .5f);
	}
	P.Row(Stop(PageId::Settings,8),TEXT("BACK"),8,Sel==8,true);
	P.Box(182,257+Cursor*76+(Cursor>7 ? (Cursor-7)*39 : 0),8,70,Teal);
	P.Text(TEXT("OPERATOR'S GUIDE"),1187,146,24,Gold);
	P.Stripes(1187,197,28,18,13,Rule);
	static constexpr const TCHAR* Keys[] = {TEXT("W A S D"),TEXT("SHIFT"),TEXT("SPACE"),TEXT("E"),TEXT("Q"),TEXT("F"),TEXT("V"),TEXT("B"),TEXT("C"),TEXT("TAB"),TEXT("R"),TEXT("HOLD R"),TEXT("T   /   G")};
	static constexpr const TCHAR* Actions[] = {TEXT("Walk or drive"),TEXT("Run"),TEXT("Jump or brake"),TEXT("Use"),TEXT("Plan a route"),TEXT("Roll or hold"),TEXT("Reverse"),TEXT("Build"),TEXT("Call courier"),TEXT("Requisitions"),TEXT("Reload"),TEXT("Winch home"),TEXT("Swap turret parts")};
	for (int32 I=0; I<UE_ARRAY_COUNT(Keys); ++I)
	{
		const float Y = 274+I*55.f;
		P.Box(1187,Y-20,132,40,Steel);
		P.Text(Keys[I],1253,Y,15,Gold,true,.5f);
		P.Text(Actions[I],1351+Seat*22,Y,19,Paper,false);
	}
}

void Report(Press& P, AWCCityMode& GM, int32 Sel, float Seat, double Age)
{
	P.Box(1086,44,708,1000,C(5,17,19,160));
	P.Box(1100,44,680,976,Paper);
	for (int32 I=0; I<34; ++I)
	{
		const float X=1100+I*20.f;
		P.Quad({X,1020},{X+20,1020},{X+10,1031},{X+10,1031},Paper);
	}
	P.Box(1100,44,680,13,Gold);
	P.Mark(1166,99,Teal);
	P.Text(TEXT("CITY 09    /    FUEL RECEIPT"),1240,115,16,Ink);
	P.Text(TEXT("FULL TANK"),1166,193,40,Ink);
	P.Text(AWCField::Town ? TEXT("End of the demo. The road goes on.") : TEXT("The Boulevard is past the overpass. Bring a wider ship."),1166,251,18,Pencil,false);
	const float Stamp = 1-Ease(Age-.125,.105);
	P.Box(1534,154-Stamp*24,180,68,Rust);
	P.Box(1539,159-Stamp*24,170,58,Paper);
	P.Text(TEXT("PAID"),1624,188-Stamp*24,26,Rust,true,.5f);
	P.Wear(1534,154-Stamp*24,180,68,70,C(242,235,210,140));
	const AWCCity* City = GM.City;
	static constexpr const TCHAR* Labels[] = {TEXT("Distance driven"),TEXT("Rounds sorted"),TEXT("Sold to couriers"),TEXT("Pushed aside for later"),TEXT("Visitors processed"),TEXT("Of those, driven over"),TEXT("Shots fired"),TEXT("Time")};
	const FString Figures[] = {Number(City->Drive.Gone/100)+TEXT(" m"),Number(City->Sorted),Number(City->Sold),Number(City->Overboard),Number(GM.Kills),Number(GM.Mobs->Crushed),Number(double(City->ShotsFired)),Time(GM.Played)};
	for (int32 I=0; I<8; ++I)
	{
		const float Y = 322+I*41.f;
		if (Age<.018*I) continue;
		P.Text(Labels[I],1166,Y,17,Ink,false);
		P.Text(Figures[I],1714,Y+Seat*15,17,Ink,true,1);
	}
	for (int32 I=0; I<38; ++I)
	{
		P.Box(1166+I*14.5f,286,8,2,Pencil); P.Box(1166+I*14.5f,640,8,2,Pencil);
	}
	static constexpr const TCHAR* Choices[] = {TEXT("KEEP DRIVING"),TEXT("START AGAIN"),TEXT("RETURN TO TITLE")};
	for (int32 I=0; I<3; ++I) P.Row(Stop(PageId::Report,I),Choices[I],I,I==Sel,true);
	P.Box(1140,960,600,4,Ink);
	P.Text(TEXT("CUSTOMER COPY     /     KEEP FOR YOUR RECORDS"),1440,989,14,Pencil,true,.5f);
	for (int32 I=0; I<30; ++I)
	{
		const float Y=80+I*31.5f;
		P.Disc(1120,Y,6.5f,C(84,83,70),12);
		P.Disc(1760,Y,6.5f,C(84,83,70),12);
	}
	// The paper advances behind the moving print head. The buttons never move.
	if (Age<.21)
	{
		const float Y=291+343*FMath::Clamp(float(Age/.21),0.f,1.f);
		P.Box(1155,Y,570,3,Teal);
		P.Box(1149,Y-3,13,9,Ink); P.Box(1718,Y-3,13,9,Ink);
	}
}

// Elevations from the parts book. Draw the major assemblies in two inks.
void Diagram(Press& P, int32 Dept, const FString& Name, float Phase)
{
	const float OldX=P.DX, OldY=P.DY;
	P.DX+=1411; P.DY+=527;
	auto Plate = [&](float X, float Y, float W, float H, C Fill)
	{
		P.Box(X-4,Y-4,W+8,H+8,Ink);
		P.Box(X,Y,W,H,Fill);
		P.Box(X,Y,W,5,C(255,250,220,110));
	};
	auto Wheel = [&](float X, float Y, float R)
	{
		P.Disc(X,Y,R,Ink,40); P.Disc(X,Y,R-5,Teal,40); P.Disc(X,Y,R*.64f,Ink,32); P.Disc(X,Y,R*.33f,Gold);
		for (int32 I=0; I<8; ++I)
		{
			float S, Co; FMath::SinCos(&S,&Co,I*PI/4+Phase);
			P.Disc(X+Co*.76f*R,Y+S*.76f*R,2.6f,Paper,8);
		}
	};
	if (Dept==4)
	{
		// Three open tins and what is in them.
		FCityPaint Q; for (int32 I=0; I<FCityPaint::Liveries(); ++I) if (Name==FCityPaint::LiveryName(I)) Q=FCityPaint::Livery(I); const bool Own=Name.StartsWith(TEXT("Mix"));
		for (int32 I=0; I<3; ++I)
		{
			const FColor K=Own ? FCityPaint::Mix(FMath::Frac(I/3.f+Phase*.02f),.62f,.62f) : Q.Color(I); const float X=(I-1)*156.f;
			Plate(X-62,-78,124,178,Steel); Plate(X-62,-22,124,86,K); P.Box(X-68,-86,136,13,Ink); P.Box(X-54,-83,108,7,K); P.Box(X+30,-80,13,72+I*9.f,K);
		}
	}
	else if (Name.Contains(TEXT("Fuel")))
	{
		const int32 N=Name.Contains(TEXT("tank")) ? 3 : 1;
		for (int32 I=0; I<N; ++I)
		{
			const float X=(I-(N-1)*.5f)*143;
			Plate(X-34,-122,40,22,Gold); Plate(X-57,-103,114,206,Teal);
			for (int32 J=-1; J<=1; ++J) Plate(X-64,J*94.f-7,128,14,Gold);
			P.Stripes(X-40,-69,5,14,24,Paper);
			P.Box(X+29,14,15,67,Steel);
		}
	}
	else if (Name.Contains(TEXT("Armour")))
	{
		Plate(-217,-81,434,162,Pencil);
		for (int32 I=0; I<3; ++I)
		{
			const float X=-204+139.f*I;
			Plate(X,-70,128,140,Teal);
			for (int32 J=0; J<4; ++J) P.Disc(X+13+(J%2)*102,(J/2)*114.f-57,5,Paper);
			P.Stripes(X+12,-15,6,15,30,Gold);
		}
	}
	else if (Dept==1 || Name.Contains(TEXT("gun")))
	{
		if (Dept==1)
		{
			Plate(-171,83,252,23,Gold); Plate(-122,40,153,41,Steel); Plate(-141,24,194,19,Teal);
		}
		else
		{
			P.Line({-92,0},{-116,113},59,Ink); P.Line({-92,0},{-116,108},46,Teal);
			P.Line({-155,-14},{-227,18},48,Ink);
		}
		const bool Slug=Name.Contains(TEXT("slug"));
		const bool Short=Name.StartsWith(TEXT("9"));
		const float Muzzle=Short ? 113 : Slug ? 138 : 170;
		Plate(-22,-57,Muzzle+30,Slug ? 36 : 22,Steel);
		Plate(Muzzle,-65,71,Slug ? 52 : 37,Gold);
		for (int32 I=0; I<3; ++I) P.Box(Muzzle+10+I*15.f,-57,8,Slug ? 35 : 20,Ink);
		Plate(-173,-81,214,97,Teal); Plate(-131,-105,111,21,Steel);
		P.Stripes(-75,-65,6,14,24,Gold);
		for (int32 I=0; I<5; ++I) P.Box(-75+I*20.f,-24,12,23,Ink);
		Wheel(-124,-31,30);
	}
	else if (Dept==3)
	{
		Plate(-151,-30,302,60,Steel);
		if (Name.Contains(TEXT("trigger")))
		{
			Plate(-116,-61,204,104,Teal); P.Line({25,25},{-18,113},31,Ink);
			P.Line({25,25},{-18,109},18,Gold); Wheel(22,-8,47); Wheel(-67,-17,32);
		}
		else
		{
			Plate(-193,-48,64,96,Teal); Plate(118,-62,85,124,Teal);
			for (int32 I=0; I<7; ++I) Plate(-110+I*32.f,-47,17,94,Gold);
			Plate(-52,-84,86,26,Steel);
		}
	}
	else
	{
		Plate(-202,65,409,36,Steel); Plate(-177,-41,336,105,Teal);
		if (Name.Contains(TEXT("Scoop")))
		{
			P.Quad({-165,-44},{-137,-101},{164,-101},{224,-44},Ink);
			P.Stripes(-104,-87,12,18,28,Gold);
			Wheel(-95,15,60); Wheel(66,15,60);
		}
		else
		{
			P.Quad({-225,-111},{171,-111},{124,-38},{-165,-38},Ink);
			P.Quad({-207,-102},{154,-102},{119,-52},{-161,-52},Gold);
			P.Stripes(-139,-91,13,18,28,Ink);
			Plate(-14,-25,190,66,Gold);
			for (int32 I=0; I<9; ++I) P.Box(I*19.f,-15,9,45,Ink);
			Wheel(-110,9,56);
		}
	}
	P.DX=OldX; P.DY=OldY;
}

void Shop(Press& P, AWCCity& City, const TArray<int32>& Items, int32 Dept, int32 Sel, int32 Hover, const FString& Order, double Since, float Phase)
{
	P.Sheet(115,73,1690,944,42,Ink);
	P.Mark(160,132,Gold);
	P.Text(TEXT("REQUISITIONS"),243,149,38,Paper);
	P.Text(TEXT("$")+Number(City.Money),1420,148,29,Mint,true,1,300);
	P.Text(Number(City.Xp)+TEXT(" XP"),1759,148,27,Gold,true,1,310);
	for (int32 I=0; I<NumDepts; ++I)
	{
		const Die D=Stop(PageId::None,TabBase+I);
		P.Sheet(D.X,D.Y,D.W,D.H,19,I==Dept ? Gold : I==Hover ? Rule : Steel);
		P.Text(Departments[I],D.X+26,D.Y+35,19,I==Dept ? Ink : Paper);
		P.Text(FString::Printf(TEXT("/ 0%d"),I+1),D.X+D.W-26,D.Y+35,15,I==Dept ? Pencil : Soft,true,1);
	}
	for (int32 I=0; I<Items.Num(); ++I)
	{
		const FCityShopItem& Item=City.Shop[Items[I]];
		const bool Hot = Sel==I, Can=Item.Can();
		const Die D=Stop(PageId::None,I);
		const float Y=D.Y+D.H*.5f;
		P.Box(D.X,D.Y,D.W,D.H,Hot ? Paper : Steel);
		P.Box(D.X,D.Y,9,D.H,Can ? (Hot ? Teal : Mint) : Rule);
		P.Text(Item.Name(),D.X+31,Y,21,Hot ? Ink : Can ? Paper : Soft,true,0,540);
		P.Text(Item.Price(),D.X+D.W-29,Y,20,Hot ? Can ? Teal : Pencil : Can ? Mint : Soft,true,1,237);
	}
	if (Items.IsEmpty())
	{
		P.Text(TEXT("BENCH EMPTY"),180,413,25,Gold);
		P.Text(TEXT("Bring a crate of parts home in the truck."),180,474,19,Paper,false);
		P.Text(TEXT("The bench can copy what you find."),180,512,19,Paper,false);
	}
	P.Sheet(1062,334,698,528,30,Paper);
	for (int32 I=1; I<=20; ++I) P.Box(1075+I*32.f,366,1,314,C(15,89,89,38));
	for (int32 I=1; I<=9; ++I) P.Box(1094,362+I*32.f,634,1,C(15,89,89,38));
	P.Cross(1100,373,Teal); P.Cross(1720,373,Teal); P.Cross(1100,666,Teal); P.Cross(1720,666,Teal);
	P.Box(1094,696,634,3,Ink);
	if (!Items.IsEmpty())
	{
		const int32 Shown=Items.IsValidIndex(Sel) ? Sel : 0;
		const FCityShopItem& S = City.Shop[Items[Shown]];
		Diagram(P,Dept,S.Name(),Phase);
		P.Text(S.Note(),1094,750,19,Ink,true,0,632);
		P.Text(S.Can() ? TEXT("CLICK  /  ENTER    Purchase") : TEXT("Unavailable"),1094,811,18,S.Can() ? Teal : Rust);
		P.Text(S.Price(),1728,811,18,Ink,true,1);
	}
	else
	{
		P.Box(1211,438,400,149,Ink);
		P.Box(1217,444,388,137,Paper);
		P.Stripes(1240,457,19,18,19,Pencil);
		P.Text(TEXT("NO SAMPLE"),1411,525,34,Pencil,true,.5f);
		P.Text(TEXT("Parts on file"),1094,750,19,Ink);
		P.Text(TEXT("0   /   4"),1728,750,19,Ink,true,1);
		P.Text(TEXT("Look for salvage lamps along the road."),1094,811,17,Pencil,false);
	}
	if (Since<1.8 && !Order.IsEmpty())
	{
		P.Sheet(1092,353,511,52,14,Teal);
		P.Text(TEXT("ORDERED    /    ")+Order,1110,379,16,Paper,true,0,468);
	}
	P.Box(160,893,1600,2,Rule);
	P.Text(TEXT("LEFT / RIGHT   Section      UP / DOWN   Item      ENTER   Buy"),160,932,16,Paper);
	P.Text(TEXT("Sorting earns XP. Visitors and couriers pay cash. Press B on deck to place your kit."),160,972,17,Soft,false,0,1320);
	P.Sheet(1510,914,250,74,16,Sel==Items.Num() ? Gold : Steel);
	P.Text(TEXT("TAB    CLOSE"),1635,951,17,Sel==Items.Num() ? Ink : Paper,true,.5f);
}
} // namespace Weighbridge
using namespace Weighbridge;

FVector2D SWCCityMenu::Where(FName Button)
{
	FVector2D Size(1920,1080);
	if (GEngine && GEngine->GameViewport) GEngine->GameViewport->GetViewportSize(Size);
	const Frame F(Size);
	const PageId P = Button==TEXT("Start") || Button==TEXT("Continue") ? PageId::Title : Button==TEXT("9mm") ? PageId::Pick :
		Button==TEXT("Resume") ? PageId::Pause : PageId::None;
	const Die D = Stop(P,P==PageId::Pick || (GKept && Button==TEXT("Start")) ? 1 : 0);
	return FVector2D((D.X+D.W*.5f+(Anchored(P) ? 0 : F.Mid))*F.Scale/Size.X, .5+(D.Y+D.H*.5f-540)*F.Scale/Size.Y);
}

void SWCCityMenu::Construct(const FArguments& Args)
{
	GM=Args._Game;
	GConfig->GetBool(TEXT("WrongCaliber"),TEXT("ReduceMotion"),bReduce,GGameUserSettingsIni);
	bProfile=FParse::Param(FCommandLine::Get(),TEXT("wcmenuperf"));
	SetVisibility(TAttribute<EVisibility>::CreateLambda([this]
	{
		if (GM.IsValid() && GM->City)
		{
			if (GM->Page!=PageId::None) return EVisibility::Visible;
			const auto* Pawn=GM->Player();
			if (Pawn && Pawn->bShop) return EVisibility::Visible;
		}
		bOpen=false;
		return EVisibility::Collapsed;
	}));
}

void SWCCityMenu::Layout()
{
	if (!GM.IsValid()) return;
	const bool NewPage=!bOpen || Page!=GM->Page;
	if (NewPage)
	{
		Page=GM->Page;
		bOpen=true;
		Opened=Changed=FPlatformTime::Seconds();
		Selected=Page==PageId::Pick ? FMath::Clamp(GM->PickHover,0,2) : 0;
		Previous=float(Selected);
		DownIndex=TabHover=-1;
		bDragging=GSure=false;
		if (Page==PageId::Title) GKept=AWCCityMode::HasSave(&GKeptLabel);
		Dept=0;
		Order.Reset();
	}
	switch (Page)
	{
	case PageId::Title: Count=GKept ? 4 : 3; break;
	case PageId::Report: Count=3; break;
	case PageId::Pause: case PageId::Pick: Count=4; break;
	case PageId::Settings: Count=9; break;
	case PageId::None:
		Items.Reset();
		for (int32 I=0; I<GM->City->Shop.Num(); ++I)
		{
			const auto& Item=GM->City->Shop[I];
			if (Item.Column==Dept && Item.Shown()) Items.Add(I);
		}
		Count=Items.Num()+1; ShopRows=FMath::Max(6,Items.Num());
		Selected=FMath::Clamp(Selected,0,Count-1);
		break;
	default: Count=0; break;
	}
}

void SWCCityMenu::Tick(const FGeometry& G, double Now, float Dt)
{
	const double Start=bProfile ? FPlatformTime::Seconds() : 0;
	SLeafWidget::Tick(G,Now,Dt);
	const bool Opening=GM.IsValid() && (!bOpen || Page!=GM->Page);
	Layout();
	if (!HasKeyboardFocus() && (Opening || FSlateApplication::Get().GetUserFocusedWidget(0) == FSlateApplication::Get().GetGameViewport()))
		FSlateApplication::Get().SetKeyboardFocus(SharedThis(this),EFocusCause::SetDirectly);
	if (bProfile) TickMs=(FPlatformTime::Seconds()-Start)*1000;
}

void SWCCityMenu::Select(int32 Index)
{
	if (Selected==Index || Index<0 || Index>=Count) return;
	Previous=float(Selected);
	Selected=Index; GSure=false;
	Changed=FPlatformTime::Seconds();
	if (Page==PageId::Pick && Selected<3) GM->PickHover=Selected;
}

void SWCCityMenu::Section(int32 Index)
{
	Dept=(Index+NumDepts)%NumDepts;
	Order.Reset();
	Selected=0;
	Changed=FPlatformTime::Seconds();
	Layout();
}

void SWCCityMenu::Skip() { Opened=0; }

int32 SWCCityMenu::Hit(FVector2D At) const
{
	if (Page==PageId::None)
	{
		for (int32 I=0; I<NumDepts; ++I) if (Stop(Page,TabBase+I).Contains(At)) return TabBase+I;
		if (!Items.IsEmpty() && Die{1062,773,698,89}.Contains(At)) return Items.IsValidIndex(Selected) ? Selected : 0;
	}
	for (int32 I=0; I<Count; ++I)
		if (Stop(Page,Page==PageId::None && I==Items.Num() ? -1 : I).Contains(At)) return I;
	return -1;
}

void SWCCityMenu::Slide(float T)
{
	T=FMath::Clamp(T,0.f,1.f);
	const TCHAR* Key=nullptr;
	float V0=0;
	switch (Selected)
	{
	case 3: Key=TEXT("Fov"); V0=AWCPlayer::Fov=70+FMath::RoundToFloat(40*T); break;
	case 4: Key=TEXT("Volume"); V0=AWCFx::MasterVolume=T; break;
	case 5: Key=TEXT("MouseSpeed"); V0=AWCPlayer::Sensitivity=.2f+2*T; break;
	default: return;
	}
	GConfig->SetFloat(TEXT("WrongCaliber"),Key,V0,GGameUserSettingsIni);
}

void SWCCityMenu::Activate(int32 Direction)
{
	if (!GM.IsValid() || !bOpen || Page!=GM->Page) return;
	auto* Pawn=GM->Player();
	if (Page==PageId::None)
	{
		if (!Pawn || !Pawn->bShop) return;
		if (!Items.IsValidIndex(Selected)) { Pawn->SetShop(false); return; }
		const int32 Index=Items[Selected];
		const FString Name=GM->City->Shop[Index].Name();
		if (GM->City->Buy(Index))
		{
			Pawn->ListKit(); Order=Name; Purchased=FPlatformTime::Seconds();
			Layout();
		}
		return;
	}
	if (Page==PageId::Pick)
	{
		if (Selected==3) GM->Back();
		else { GM->Pick(Selected); GM->Resume(); }
		return;
	}
	if (GM->Fx) GM->Fx->PlayUI(TEXT("Purchase_Clunk"),.16f);
	if (Page==PageId::Report)
	{
		if (Selected==0) GM->Resume();
		else if (Selected==1) GM->Restart();
		else GM->ToTitle();
		return;
	}
	if (Page==PageId::Settings)
	{
		auto* U=UGameUserSettings::GetGameUserSettings();
		if (IsSlider(Selected)) { Slide(Value(Selected)+Direction*(Selected==4 ? .05f : .025f)); return; }
		switch (Selected)
		{
		case 0:
		{
			const float Res=U->GetResolutionScaleNormalized();
			U->SetOverallScalabilityLevel((FMath::Clamp(U->GetShadowQuality(),0,3)+4+Direction)%4);
			U->SetResolutionScaleNormalized(Res); U->ApplySettings(false);
			break;
		}
		case 1:
		{
			const bool Win=U->GetFullscreenMode()==EWindowMode::Windowed;
			U->SetFullscreenMode(Win ? EWindowMode::WindowedFullscreen : EWindowMode::Windowed);
			U->SetScreenResolution(Win ? U->GetDesktopResolution() : FIntPoint(1600,900));
			U->ApplySettings(false);
			break;
		}
		case 2: U->SetVSyncEnabled(!U->IsVSyncEnabled()); U->ApplySettings(false); break;
		case 6:
			AWCPlayer::bInvert=!AWCPlayer::bInvert;
			GConfig->SetBool(TEXT("WrongCaliber"),TEXT("Invert"),AWCPlayer::bInvert,GGameUserSettingsIni);
			break;
		case 7:
			bReduce=!bReduce;
			GConfig->SetBool(TEXT("WrongCaliber"),TEXT("ReduceMotion"),bReduce,GGameUserSettingsIni);
			break;
		case 8: GM->Back(); break;
		}
		return;
	}
	if (Page==PageId::Title)
	{
		switch (Selected+(GKept ? 0 : 1))
		{
		case 0: if (!GM->Continue()) { GKept=false; Count=3; } break;
		case 1: if (GKept && !GSure) GSure=true; else GM->OpenPage(PageId::Pick); break;
		case 2: GM->OpenPage(PageId::Settings); break;
		default: UKismetSystemLibrary::QuitGame(GM.Get(),nullptr,EQuitPreference::Quit,false);
		}
		return;
	}
	if (Selected==0) GM->Resume();
	else if (Selected==1) GM->OpenPage(PageId::Settings);
	else if (Selected==2) GM->Restart();
	else { GM->Save(true); UKismetSystemLibrary::QuitGame(GM.Get(),nullptr,EQuitPreference::Quit,false); }
}

FReply SWCCityMenu::OnKeyDown(const FGeometry&, const FKeyEvent& E)
{
	if (!GM.IsValid() || !bOpen) return FReply::Unhandled();
	Layout();
	Skip();
	const FKey K=E.GetKey();
	const int32 Horizontal=K==EKeys::Right ? 1 : K==EKeys::Left ? -1 : 0;
	const int32 Vertical=K==EKeys::Down ? 1 : K==EKeys::Up ? -1 : 0;
	if (K==EKeys::Escape || (K==EKeys::Tab && Page==PageId::None))
	{
		if (!E.IsRepeat())
		{
			if (Page==PageId::None) { if (auto* Pawn=GM->Player()) Pawn->SetShop(false); }
			else GM->Back();
		}
	}
	else if (K==EKeys::Enter || K==EKeys::SpaceBar)
	{
		if (!E.IsRepeat()) Activate();
	}
	else if (Horizontal && Page==PageId::None) Section(Dept+Horizontal);
	else if (Horizontal && Page==PageId::Settings && Selected!=8)
	{
		if (IsSlider(Selected) || !E.IsRepeat()) Activate(Horizontal);
	}
	else if (Count && (Horizontal || Vertical)) Select((Selected+Horizontal+Vertical+Count)%Count);
	else if (K==EKeys::Tab && Count) Select((Selected+(E.IsShiftDown() ? -1 : 1)+Count)%Count);
	else return FReply::Unhandled();
	return FReply::Handled();
}

FReply SWCCityMenu::OnMouseMove(const FGeometry& G, const FPointerEvent& E)
{
	if (!GM.IsValid() || !bOpen) return FReply::Unhandled();
	const FVector2D At=Mouse(G,E,Page);
	if (bDragging) Slide((float(At.X)-SlideLeft)/SlideWidth);
	else if (!E.GetCursorDelta().IsNearlyZero())
	{
		const int32 I=Hit(At);
		TabHover=I>=TabBase ? I-TabBase : -1;
		if (I>=0 && I<TabBase) Select(I);
	}
	return FReply::Handled();
}

FReply SWCCityMenu::OnMouseButtonDown(const FGeometry& G, const FPointerEvent& E)
{
	if (!GM.IsValid() || !bOpen) return FReply::Unhandled();
	Layout();
	Skip();
	if (E.GetEffectingButton()!=EKeys::LeftMouseButton) return FReply::Handled();
	const FVector2D At=Mouse(G,E,Page);
	DownIndex=Hit(At);
	if (DownIndex>=0 && DownIndex<TabBase)
	{
		Select(DownIndex);
		if (Page==PageId::Settings && IsSlider(Selected))
		{
			if (At.X<SlideLeft-20 || At.X>SlideLeft+SlideWidth+20)
			{
				DownIndex=-1;
				return FReply::Handled();
			}
			bDragging=true;
			Slide((float(At.X)-SlideLeft)/SlideWidth);
			return FReply::Handled().CaptureMouse(SharedThis(this));
		}
	}
	return FReply::Handled();
}

FReply SWCCityMenu::OnMouseButtonUp(const FGeometry& G, const FPointerEvent& E)
{
	if (!GM.IsValid() || !bOpen) return FReply::Unhandled();
	if (E.GetEffectingButton()!=EKeys::LeftMouseButton) return FReply::Handled();
	const FVector2D At=Mouse(G,E,Page);
	const int32 I=DownIndex;
	DownIndex=-1;
	if (bDragging)
	{
		bDragging=false;
		Slide((float(At.X)-SlideLeft)/SlideWidth);
		return FReply::Handled().ReleaseMouseCapture();
	}
	if (I>=0 && I==Hit(At))
	{
		if (I>=TabBase) Section(I-TabBase);
		else { Select(I); Activate(Page==PageId::Settings && I<8 && At.X<840 ? -1 : 1); }
	}
	return FReply::Handled();
}

void SWCCityMenu::OnMouseCaptureLost(const FCaptureLostEvent& E)
{
	bDragging=false; DownIndex=-1;
	SLeafWidget::OnMouseCaptureLost(E);
}

FCursorReply SWCCityMenu::OnCursorQuery(const FGeometry& G, const FPointerEvent& E) const
{
	return FCursorReply::Cursor(Hit(Mouse(G,E,Page))>=0 ? EMouseCursor::Hand : EMouseCursor::Default);
}

int32 SWCCityMenu::OnPaint(const FPaintArgs&, const FGeometry& G, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const
{
	if (!bOpen || !GM.IsValid() || !GM->City) return Layer;
	const double Now=FPlatformTime::Seconds(), Age=bReduce ? 1 : Now-Opened;
	const float Seat=1-Ease(Age,.205), Lift=bReduce ? 1 : Ease(Now-Changed,.135);
	const float Cursor=FMath::Lerp(Previous,float(Selected),Lift);
	const float Travel=bReduce ? 0 : float(FMath::Fmod(Now*24.,40.));
	const FVector2D Size(G.GetLocalSize());
	const Frame F(Size);
	const FGeometry Canvas=G.MakeChild(G.GetLocalSize()/F.Scale,FSlateLayoutTransform(F.Scale));
	Press P(Canvas,Out,Layer);
	if (!Anchored(Page))
	{
		P.Box(0,0,F.Width,float(Size.Y)/F.Scale,C(5,16,19,Page==PageId::Report ? 80 : 151));
		P.DX=F.Mid;
	}
	P.DY=(float(Size.Y)/F.Scale-1080)*.5f;
	switch (Page)
	{
	case PageId::Title: case PageId::Pause: Gate(P,*GM,F.Width,Selected,Cursor,Seat,Travel); break;
	case PageId::Pick: Pick(P,Selected,Lift,Age); break;
	case PageId::Settings: Settings(P,Selected,bReduce,Cursor,Seat); break;
	case PageId::Report: Report(P,*GM,Selected,Seat,Age); break;
	case PageId::None: Shop(P,*GM->City,Items,Dept,Selected,TabHover,Order,Now-Purchased,bReduce ? 0 : float(FMath::Fmod(Now,2*PI))); break;
	default: break;
	}
	P.Print();
	if (bProfile)
	{
		const double Ms=TickMs+(FPlatformTime::Seconds()-Now)*1000;
		TotalMs+=Ms;
		MaxMs=FMath::Max(MaxMs,Ms);
		if (++Samples==30)
		{
			UE_LOG(LogTemp,Display,TEXT("MENU PERF page %d tick+paint avg %.3f ms worst %.3f ms"),int32(Page),TotalMs/Samples,MaxMs);
			Samples=0; MaxMs=TotalMs=0;
		}
	}
	return Layer+1;
}
