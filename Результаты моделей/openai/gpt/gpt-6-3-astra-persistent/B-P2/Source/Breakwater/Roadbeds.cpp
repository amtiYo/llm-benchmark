#include "Island.h"

namespace RoadLevel
{
struct FVertex
{
    int32 Sample=0;
    int32 Adjacent[8]={};
    float Low=0,High=0,Floor=0,Ceiling=0,Target=0,Limit=.18f;
    float Z=0,Filtered=0;
    bool Locked=false;
};
inline float Smooth(float Lo,float Hi,float X)
{
    float V=FMath::Clamp((X-Lo)/(Hi-Lo),0.f,1.f);
    return V*V*(3.f-2.f*V);
}
inline float Profile(const FTrack& Road,const FCell& Point)
{
    int I=Point.Segment;
    float T=Point.Along*100-Road.Station[I-1];
    float K=FMath::Clamp(T/FMath::Max(.01f,Road.Station[I]-Road.Station[I-1]),0.f,1.f);
    return FMath::Lerp(float(Road.Path[I-1].Z),float(Road.Path[I].Z),K);
}
}

// Grade an entire connected carriageway in one pass. Applying one centreline
// after another creates cliffs at crossings, especially below an airfield.
void FIsland::Roadbeds()
{
    using namespace RoadLevel;
    constexpr int Offset[]={-Width-1,-Width,-Width+1,-1,1,Width-1,Width,Width+1};
    constexpr float Ratio[]={1.414214f,1,1.414214f,1,1,1.414214f,1,1.414214f};
    constexpr float Bed=548.f;
    TArray<FVertex> Strip;
    TArray<int32> Slot, Verge;
    Slot.SetNumZeroed(Samples.Num());
    Strip.Reserve(47000);
    Strip.AddDefaulted();
    for(int I=Width+1;I<Samples.Num()-Width-1;++I)
    {
        const auto& C=Samples[I];
        if(C.Route==255) continue;
        if(C.Road>Bed)
        {
            Verge.Add(I);
            continue;
        }
        Slot[I]=Strip.Num();
        auto& V=Strip.AddDefaulted_GetRef();
        V.Sample=I;
        V.Locked=C.Urban>=243;
        V.Target=V.Locked?C.H:FMath::Max(173.f,Profile(Roads[C.Route],C));
    }
    const int32 CountPoints=Strip.Num()-1;
    for(int I=1;I<=CountPoints;++I)
    {
        auto& V=Strip[I];
        auto& C=Samples[V.Sample];
        for(int J=0;J<8;++J)
            V.Adjacent[J]=Slot[V.Sample+Offset[J]];
        // Fade paint at the ends of roads and across overlapping alignments.
        float Station=C.Along*100;
        float Free=FMath::Min(Station,Roads[C.Route].Station.Last()-Station);
        if(Free>154 && C.Road<505)
        {
            for(int Y=-3;Y<=3;++Y)
            for(int X=-3;X<=3;++X)
            {
                if(Y*Y+X*X>10) continue;
                const auto& Q=Samples[V.Sample+X+Width*Y];
                if(Q.Route!=C.Route && Q.Road<499)
                    Free=FMath::Min(Free,Grid*FMath::Sqrt(float(X*X+Y*Y)));
            }
        }
        C.Paint=uint8(255*Smooth(201,487,Free));
    }

    // Propagate the tightest admissible upper and lower height envelopes over
    // the eight-neighbour grid. The first pair smooths the profile. The second
    // holds finished pads level. Extra gradient is allowed only on connections
    // whose anchors are too close to meet at the normal design gradient.
    for(int Attempt=0;Attempt<8;++Attempt)
    {
        for(int I=1;I<=CountPoints;++I)
        {
            auto& V=Strip[I];
            V.High=V.Low=V.Target;
            V.Floor=V.Locked?V.Target:-1e6f;
            V.Ceiling=V.Locked?V.Target:1e6f;
        }
        for(int Pass=0;Pass<14;++Pass)
        {
            bool Active=false;
            for(int Side=0;Side<2;++Side)
            for(int K=0;K<CountPoints;++K)
            {
                auto& V=Strip[Side?CountPoints-K:K+1];
                float Low=V.Low,High=V.High,Floor=V.Floor,Ceiling=V.Ceiling;
                for(int D=4*Side;D<4*Side+4;++D)
                {
                    if(!V.Adjacent[D]) continue;
                    const auto& Q=Strip[V.Adjacent[D]];
                    const float Rise=Grid*Ratio[D]*.5f*(V.Limit+Q.Limit);
                    Low=FMath::Max(Low,Q.Low-Rise);
                    High=FMath::Min(High,Q.High+Rise);
                    Floor=FMath::Max(Floor,Q.Floor-Rise);
                    Ceiling=FMath::Min(Ceiling,Q.Ceiling+Rise);
                }
                Active|=Low>V.Low+.005f || High<V.High-.005f || Floor>V.Floor+.005f || Ceiling<V.Ceiling-.005f;
                V.Low=Low;V.High=High;V.Floor=Floor;V.Ceiling=Ceiling;
            }
            if(!Active) break;
        }
        bool Retry=false;
        for(int I=1;I<=CountPoints;++I)
        {
            auto& V=Strip[I];
            if(V.Floor>V.Ceiling+.022f)
            {
                V.Limit+=FMath::Clamp(.033f+(V.Floor-V.Ceiling)*.000010f,.033f,.136f);
                V.Z=(V.Floor+V.Ceiling)*.5f;
                Retry=true;
            }
            else V.Z=FMath::Clamp(.5f*(V.Low+V.High),V.Floor,V.Ceiling);
            if(V.Locked) V.Z=V.Target;
        }
        if(!Retry) break;
    }
    for(int Pass=0;Pass<14;++Pass)
    {
        for(int I=1;I<=CountPoints;++I)
        {
            auto& V=Strip[I];
            if(V.Locked) continue;
            float Sum=V.Z*2.f,Weight=2.f;
            for(int Next:V.Adjacent)
            {
                if(!Next) continue;
                Sum+=Strip[Next].Z;
                Weight+=1;
            }
            V.Filtered=Sum/Weight;
        }
        for(int I=1;I<=CountPoints;++I)
            if(!Strip[I].Locked) Strip[I].Z=Strip[I].Filtered;
    }
    for(int I=1;I<=CountPoints;++I)
    {
        auto& C=Samples[Strip[I].Sample];
        C.H=Strip[I].Z;
        C.Rock=0;
        C.Soil=FMath::Max(C.Soil,uint8(227));
    }
    for(auto& Road:Roads)
        for(auto& P:Road.Path) P.Z=Ground(P);
    for(const int I:Verge)
    {
        auto& C=Samples[I];
        if(C.Urban>=243) continue;
        float Z=Profile(Roads[C.Route],C);
        float Cut=FMath::Abs(Z-C.H);
        float Span=FMath::Clamp(1320.f+Cut*.92f,1570.f,2250.f);
        float W=(1-Smooth(Bed-70,Span,C.Road))*(1-Smooth(125,244,C.Urban));
        C.H=FMath::Lerp(C.H,Z,W);
        C.Rock=uint8(C.Rock*(1-W));
        C.Soil=FMath::Max(C.Soil,uint8(W*228));
    }
    // Melt the tops and toes of cuts into the original relief. All embankments
    // remain ordinary terrain and can be excavated by shell impacts.
    for(int Pass=0;Pass<4;++Pass)
    {
        for(int K=0;K<Verge.Num();++K)
        {
            int I=Verge[(Pass&1)?Verge.Num()-1-K:K];
            auto& C=Samples[I];
            if(C.Urban>=243) continue;
            float Mean=(Samples[I-1].H+Samples[I+1].H+Samples[I-Width].H+Samples[I+Width].H)*.25f;
            C.H=FMath::Lerp(C.H,Mean,.65f*(1.f-Smooth(1730,2250,C.Road)));
        }
    }
}
