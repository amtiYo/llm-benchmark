#pragma once
#include "CoreMinimal.h"

class UTexture2D;
class UFont;

// Per-match resources are retained by the pawn. This state also holds the
// input focus of the overlay so no menu can consume a gameplay click.
struct FInstruments
{
    UFont* Fonts[5]={};
    UTexture2D *Atlas=nullptr,*Profiles=nullptr,*Scope=nullptr,*Glass=nullptr,*Veil=nullptr,*Map=nullptr;
    UTexture2D *Night=nullptr,*Grain=nullptr;
    FVector2D Mouse{720,405},Previous{720,405},MapCenter{0,0};
    float Zoom=1,Width=1440,Height=810,Ratio=1,Rate=0,ClickAt=-1,Alert=-8;
    float Scroll=0,Timer=0,LastPanel=-1;
    int32 Hover=-1,Row=0,Prompt=-1,LastRow=-1;
    bool Drag=false,JustMoved=false,IgnoreClick=false,Quiet=false;
    FString Message;
    FString Detail;
    TArray<FVector4> Rows;
    void Resize(float ScreenX,float ScreenY)
    {
        Ratio=FMath::Max(.2f,FMath::Min(ScreenX/1440.f,ScreenY/810.f));
        Width=ScreenX/Ratio;
        Height=ScreenY/Ratio;
    }
    float MapSpan() const { return FMath::Min(Width-570,Height-112); }
    FVector2D MapMid() const {return {Width*.5f+86,Height*.5f+7};}
    FVector2D MapPoint(FVector2D Cursor) const
    {
        return MapCenter+(Cursor-MapMid())*(230400./(MapSpan()*Zoom));
    }
    void Constrain();
};
