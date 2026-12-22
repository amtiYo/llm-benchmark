#pragma once
#include "CoreMinimal.h"
#include "Widgets/SLeafWidget.h"
#include "Fonts/SlateFontInfo.h"
#include "Styling/SlateBrush.h"
#include "UObject/GCObject.h"
class ASalPC; class ASalMatch; class ASalSoldier; class ASalVehicle; class ASalGameMode; class UTexture2D; struct FSalWorld; struct FSalItem;

/** The entire interface: HUD, map, inventory, menus. One widget that paints everything itself (single batch of draw elements, no UMG tree). */
class SSalHud : public SLeafWidget, public FGCObject
{
public:
	SLATE_BEGIN_ARGS(SSalHud) : _PC(nullptr) {} SLATE_ARGUMENT(ASalPC*, PC) SLATE_END_ARGS()
	void Construct(const FArguments& A); bool bResults = false; virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(100, 100); }
	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEn) const override;
	virtual FReply OnMouseButtonDown(const FGeometry& G, const FPointerEvent& E) override; virtual FReply OnMouseButtonUp(const FGeometry& G, const FPointerEvent& E) override; virtual FReply OnMouseMove(const FGeometry& G, const FPointerEvent& E) override; virtual FReply OnMouseWheel(const FGeometry& G, const FPointerEvent& E) override;
	virtual void AddReferencedObjects(FReferenceCollector& C) override; virtual FString GetReferencerName() const override { return TEXT("SSalHud"); }
	enum class EPage : uint8 { Main, Options, Controls, Credits, Match }; EPage Page = EPage::Main; void BuildMap(const FSalWorld& W); bool bHidden = false; void Paint();
private:
	TWeakObjectPtr<ASalPC> PC; FSlateBrush MapB; TObjectPtr<UTexture2D> MapT = nullptr; const FSalWorld* MapW = nullptr;
	// paint state
	const FGeometry* Ge = nullptr; FSlateWindowElementList* El = nullptr; int32 La = 0; FVector2f S = FVector2f(1600, 900); float U = 1; float Now = 0, Dt = 0; double Last = 0; float Al = 1; FVector2f Mouse = FVector2f(-1, -1); bool bDown = false; struct FHit { FSlateRect R; TFunction<void()> F; TFunction<void(float)> D; }; TArray<FHit> Hits; int32 Drag = -1; FString Hover; float Scroll = 0; FVector2f Pan0; bool bPan = false; float PanD = 0; FSlateRect MapR; FVector2D MapC; float MapS = 1;
	FSlateFontInfo Font(float Sz, int32 W = 0, int32 Track = 0) const; FVector2f Size(const FString& T, const FSlateFontInfo& F) const; FVector2f Text(const FString& T, FVector2f P, float Sz, FLinearColor C, int32 W = 0, int32 Align = 0, int32 Track = 0, bool bShadow = true); void Box(FVector2f P, FVector2f Z, FLinearColor C); void Frame(FVector2f P, FVector2f Z, FLinearColor C, float T = 1); void Line(FVector2f A, FVector2f B, FLinearColor C, float T = 1); void Lines(const TArray<FVector2f>& P, FLinearColor C, float T = 1); void Arc(FVector2f C, float R, float A0, float A1, FLinearColor Co, float T = 1); void Tri(FVector2f A, FVector2f B, FVector2f C, FLinearColor Co); void Verts(const TArray<FVector2f>& P, const TArray<FVector2f>& UV, const TArray<uint32>& I, FLinearColor C, const FSlateBrush* B); void Disc(FVector2f C, float R, FLinearColor Co, int32 N = 24); void Grad(FVector2f P, FVector2f Z, FLinearColor A, FLinearColor B, bool bVert);
	bool Btn(const FString& T, FVector2f P, FVector2f Z, TFunction<void()> F, bool bSel = false, float Sz = 20, bool bEn = true); void Slider(const FString& T, FVector2f P, float W, float& V, float A, float B, const TCHAR* Fmt); void Choice(const FString& T, FVector2f P, float W, int32& V, const TArray<FString>& O); void Check(const FString& T, FVector2f P, float W, bool& V);
	void Game(ASalPC& P, ASalMatch& M); void Compass(ASalPC& P, ASalMatch& M, float Yaw); void Mini(ASalPC& P, ASalMatch& M); void Status(ASalPC& P, ASalMatch& M, ASalSoldier& Me); void Cross(ASalPC& P, ASalMatch& M, ASalSoldier& Me); void VehHud(ASalPC& P, ASalMatch& M, ASalSoldier& Me, ASalVehicle& V); void Feed(ASalMatch& M); void Msgs(ASalMatch& M); void Big(ASalPC& P, ASalMatch& M); void Inv(ASalPC& P, ASalMatch& M); void Results(ASalPC& P, ASalMatch& M); void Pause(ASalPC& P); void Menu(ASalPC& P, ASalGameMode& G); void Options(FVector2f P, float W); void Controls(FVector2f P, float W); void Credits(FVector2f P, FVector2f Z); void Load(ASalGameMode& G); void Prompt(ASalPC& P, ASalMatch& M, ASalSoldier& Me); void Scope(ASalPC& P, ASalSoldier& Me); void Key(const FString& K, const FString& T, FVector2f P, int32 Align = 0, float Sz = 17); bool Project(ASalPC& P, const FVector& W, FVector2f& O) const; FVector2f ToMap(const FVector2D& W) const { return FVector2f(MapR.Left + MapR.GetSize().X * 0.5f + (W.X - MapC.X) * MapS, MapR.Top + MapR.GetSize().Y * 0.5f + (W.Y - MapC.Y) * MapS); }
	TMap<FString, float> Anim; float Ease(const FString& K, float T, float Sp = 10); TArray<FString> CredL; TMap<FString, FString> Subs; float HurtA[8] = {}; float ResT = 0, ResA = 0; float ShownHp = 100, TrailHp = 100; FString SubT; float SubA = 0;
};
