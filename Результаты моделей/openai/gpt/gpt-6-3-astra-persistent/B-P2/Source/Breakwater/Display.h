#pragma once
#include "Raid.h"
#include "Engine/Canvas.h"
#include "CanvasItem.h"

namespace Instrument
{
using Ink=FLinearColor;
inline const Ink Frost{.965f,.98f,1.f,1.f};
inline const Ink White{1,1,1,1};
inline const Ink Mist{.63f,.73f,.78f,1.f};
inline const Ink Smoke{.14f,.19f,.22f,1.f};
inline const Ink Coal{.007f,.013f,.018f,1.f};
inline const Ink Teal{.24f,.85f,.96f,1.f};
inline const Ink Sea{.14f,.86f,.69f,1.f};
inline const Ink Gold{1.f,.566f,.095f,1.f};
inline const Ink Orange{1.f,.245f,.07f,1.f};
inline const Ink Alert{1.f,.081f,.041f,1.f};
inline Ink Tone(Ink Color,float Alpha)
{
    Color.A*=FMath::Clamp(Alpha,0.f,1.f);
    return Color;
}
enum EType : int { Body,Label,Heavy,Title,Mono };
inline FString Digits(int32 N){return FString::FromInt(N);}
inline FString Pair(int32 N){return FString::Printf(TEXT("%02d"),N);}
inline FString Meter(float D){return FString::Printf(TEXT("%.0f m"),D*.01f);}
inline FString Clock(float T){int32 N=FMath::CeilToInt(FMath::Max(T,0.f));return FString::Printf(TEXT("%d:%02d"),N/60,N%60);}
inline FVector2D Forward(float Bearing)
{
    float Angle=FMath::DegreesToRadians(Bearing);
    return {FMath::Sin(Angle),-FMath::Cos(Angle)};
}
}

class FOverlay
{
public:
    using Ink=FLinearColor;
    using EType=Instrument::EType;
    using V2=FVector2D;
    FRaid& R;
    FInstruments& D;
    UCanvas& C;
    FTrooper& S;
    float Pixel,W,H,X,Y,T;
    FOverlay(FRaid& Match,UCanvas& Canvas);
    void Rect(float L,float Top,float Width,float Height,Ink Color);
    void Frame(float L,float Top,float Width,float Height,Ink Color,float Line=1);
    void Line(V2 A,V2 B,float Thick,Ink Color);
    void Arc(float U,float V,float Radius,float Start,float Length,float Size,Ink Color);
    void Texture(UTexture2D* Tex,float L,float Top,float Width,float Height,Ink Color,V2 UV=V2(0,0),V2 Span=V2(1,1),float Yaw=0);
    void Grad(float L,float Top,float Width,float Height,Ink Color,bool Reversed=false);
    void Icon(int Index,float U,float V,float Size,Ink Color,float Yaw=0,bool Shadow=false);
    void Profile(int Key,float U,float V,float Width,Ink Color);
    float Text(const FString& Value,float U,float V,float Size,Ink Color=Instrument::White,EType Font=Instrument::Label,float Align=0,bool Shadow=true,float Tracking=0);
    float WidthOf(const FString& Value,float Size,EType Font=Instrument::Label);
    void Keycap(const FString& Value,float U,float V,float Width,float Height,Ink Color=Instrument::White,bool Lit=false);
    bool Project(const FVector& Point,V2& Pos,float Margin=0) const;
    void Draw();
    void Compass();
    void Population();
    void Scope();
    void Sight();
    void Grenades();
    void Bleed();
    void Vital();
    void Armament();
    void DriverDisplay();
    void FlightGlass(const FFieldVehicle& V);
    void Prompts();
    void Insertion();
    void Indicator();
    void Readout();
    void MiniMap();
    void FullMap();
    void MapBody(bool Small,V2 Center,float Size,V2 Target,float Span);
    void Journal();
    void Menu();
    void EndCard();
    void Guide();
    void Inventory();
};
