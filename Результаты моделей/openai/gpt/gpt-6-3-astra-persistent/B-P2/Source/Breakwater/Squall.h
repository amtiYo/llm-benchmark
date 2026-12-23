#pragma once
#include "CoreMinimal.h"
#include "Contest.h"

// The storm is a moving strip. Position and width are expressed in km,
// travel speed in km/s. Rain and wet ground have different trailing edges.
struct FSquall
{
    bool Active=false,Demo=false,UnderCover=false;
    int32 Override=0,Serial=0;
    FRandomStream Stream;
    FVector Axis=FVector(1,0,0),Strike=FVector::ZeroVector;
    float Peak=175,Wind=.0115f,Position=-12,Cloud=0,Downpour=0,Wet=0,Open=1,Strength=0;
    float Exposure=0,Light=0,LastLight=0,FillFactor=0,UpdateAt=0,CheckAt=0,Last=-1;
    float Lightning=-100,NextFlash=0,ArcSeed=0,Charge=0,LastTime=0;
    float Curtain(const FVector& P,float T) const
    {
        if(!Active) return 0;
        const float Dep=(Override>=2 || Demo)?Position:(T-Peak)*Wind;
        const float D=(P|Axis)*.00001f-Dep;
        if(FMath::Abs(D)>.91f) return 0;
        return (1.f-BW::Ramp(.172f,.874f,FMath::Abs(D)))*
                (.82f+.126f*FMath::Sin(T*.37f+D*11)+.052f*FMath::Cos(T*1.03f));
    }
};
