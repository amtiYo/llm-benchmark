#include "Effects.h"
#include "Raid.h"

using namespace BW;
namespace WeatherFX
{
    // Midpoint displacement at logarithmic scales. Branches fork away
    // from a parent segment and are thinner below the point of origin.
    static void Branch(TArray<FCombatVisuals::FStroke>& Arcs,FRandomStream& Random,
                       FVector A,FVector B,int Level,float Size)
    {
        if(Level==0)
        {
            const auto Gap=(B-A)*.077f;
            Arcs.Add({A-Gap,B+Gap,Size*Random.FRandRange(.88f,1.067f)});
            return;
        }
        auto M=FMath::Lerp(A,B,Random.FRandRange(.432f,.587f));
        float Length=FVector::Dist(A,B);
        M+=Random.VRand()*FVector(1.,1.,.51)*Length*Random.FRandRange(.081f,.213f);
        if(Level>=2 && Level<=5 && Size>.69f && Random.FRand()<.44f)
        {
            auto End=M+Random.VRand()*Length*.81+FVector(0,0,-Length*.624);
            End.Z=FMath::Max(End.Z,0.);
            Branch(Arcs,Random,M,End,Level-1,Size*.39f);
        }
        Branch(Arcs,Random,A,M,Level-1,Size);
        Branch(Arcs,Random,M,B,Level-1,Size);
    }
    static inline float Wrap(float V,float Span)
    {
        return V-FMath::FloorToFloat(V/Span+.5f)*Span;
    }
}

void FCombatVisuals::Lightning()
{
    const auto& W=R->Squall;
    if(W.Light<.027f) return;
    if(Discharge!=W.Serial)
    {
        Arcs.Reset();
        Discharge=W.Serial;
        FRandomStream Random(int32(W.ArcSeed));
        auto High=W.Strike+Up(79200.f)+W.Axis*10300;
        WeatherFX::Branch(Arcs,Random,High,W.Strike,7,1.f);
    }
    const float Distance=FVector::Dist2D(Eye,W.Strike);
    const float Limit=1.f-Ramp(74700,179000,Distance)*.88f;
    const float Stroke=Ramp(.41f,.045f,Time-W.Lightning)*Limit;
    if(Stroke<.01f) return;
    const auto Glow=FColor(167,196,255);
    float Width=FMath::Max(220.f,Distance/Focal*4.3f);
    for(const auto& Segment:Arcs)
    {
        auto Delta=Segment.B-Segment.A;
        auto Side=(Delta^(Segment.A-Eye)).GetSafeNormal();
        if(Side.IsNearlyZero()) Side=Across;
        float H=Width*Segment.Width;
        auto Point=(Segment.A+Segment.B)*.5;
        float Rise=1-Ramp(39600,86100,Point.Z);
        float Bright=Rise*W.Light*Stroke;
        if(Segment.Width>.7f)
            Quad(ESheet::Rain,Point,Delta*1.14,Side*(H*5.2f),3,Glow,.28f*Bright,15.f);
        Quad(ESheet::Rain,Point,Delta*1.04,Side*H,3,Glow,Bright,63.*Segment.Width);
    }
    const float Heat=Stroke*W.Light;
    Sprite(ESheet::Sparks,W.Strike+Up(1630),13461,16262,0,9,Glow,Heat,9.2);
}

void FCombatVisuals::Precipitation(float Dt)
{
    const auto& W=R->Squall;
    if(!W.Active) return;
    Lightning();
    float Intensity=W.Downpour;
    const bool InHold=R->Survey?R->Test==TEXT("Hold"):R->Subject().Drop==EDescent::Cabin;
    const bool Enclosed=!R->Survey && R->Fleet.Valid(R->Subject().Vehicle) &&
                !R->Fleet[R->Subject().Vehicle].Exposed() && !R->Fleet[R->Subject().Vehicle].Chase;
    Visor=Approach(Visor,Intensity*W.Open,Intensity>Visor?1.64f:.66f,Dt);
    if(Intensity<.016 && Visor<.03f) return;
    constexpr int Main=3970,Drops=6831,Cells=37;
    constexpr float Step=142.f;
    if(Shower.IsEmpty())
    {
        FRandomStream Seed(R->Seed^0xd580226);
        Shower.Reserve(Drops);
        Clouds.SetNum(Cells*Cells);
        for(int I=0;I<Drops;++I)
            Shower.Add({FVector3f(Seed.FRand(),Seed.FRand(),Seed.FRand()),Seed.FRand()});
    }
    FVector EyeSpeed=R->Survey?FVector::ZeroVector:R->Subject().Motion;
    if(Enclosed) EyeSpeed=R->Fleet[R->Subject().Vehicle].Velocity;
    const auto Wind=W.Axis*(W.Wind*34730.f);
    const auto Relative=Wind-Up(1130)-EyeSpeed*.79;
    const auto Down=Relative.GetSafeNormal();
    const float Speed=FMath::Clamp(Relative.Size()/1130.,.61,4.8);
    FVector3f Camera(Eye),Travel(Wind*Time);
    bool Altitude=Eye.Z-R->Island.Ground(Eye)>9400;
    const float Density=R->Options.Quality==0?.66f:1.f;
    const float Radius=InHold?393.f:Enclosed?216.f:117.f;
    const float Dim=(1.f-.477f*W.Cloud)*(1.f+W.Light*.87f);
    if(Intensity>.016f)
    {
        auto& Sheet=Current->Atlas[int(ESheet::Rain)];
        Sheet.Reserve(1300);
        const int NearCount=FMath::RoundToInt(Intensity*Main*Density);
        int End=Main+FMath::RoundToInt(Intensity*(Drops-Main)*Density);
        for(int I=0;I<End;++I)
        {
            if(I==NearCount && I<Main) I=Main;
            const auto& Drop=Shower[I];
            const bool Close=I<Main;
            const float Span=Close?1970.f:4571.f;
            const float Fall=Time*(962.f+Drop.Scale*296.f);
            const auto Local=Drop.Position*Span+Travel-Camera;
            const double X=WeatherFX::Wrap(Local.X,Span),Y=WeatherFX::Wrap(Local.Y,Span);
            const double Z=WeatherFX::Wrap(Local.Z-Fall,Span);
            FVector To(X,Y,Z);
            const float Depth=To|Forward;
            if(Depth<Radius || FMath::Abs(To|Across)>Depth*1.17 || FMath::Abs(To|Above)>Depth*.76) continue;
            const float Distance=To.Size();
            const float Fading=1.f-Ramp(.37f*Span,.508f*Span,Distance);
            if(Fading<.03f || (!Close && Distance<654)) continue;
            FVector P=Eye+To;
            float Level=0;
            if(!Altitude)
            {
                const FIntPoint Key(FMath::FloorToInt(P.X/Step),FMath::FloorToInt(P.Y/Step));
                auto& Tile=Clouds[((Key.X%Cells+Cells)%Cells)+Cells*((Key.Y%Cells+Cells)%Cells)];
                if(Tile.Key!=Key || Tile.Due<Time)
                {
                    Tile.Key=Key;
                    FVector Probe((.5+Key.X)*Step,(.5+Key.Y)*Step,0.);
                    Tile.Top=FMath::Max(0.,R->Field.Floor(Probe,16,48000));
                    Tile.Due=Time+.83f+Drop.Scale*.34f;
                }
                Level=Tile.Top;
                const float Diff=P.Z-Level;
                if(Diff<1.f)
                {
                    if(Close && Diff>-140 && Diff<0 && Distance<780 && Drop.Scale>.42f)
                    {
                        const float Age=-Diff/140;
                        Level=FMath::Max(0.,R->Field.Floor(P,4,48000));
                        if(FMath::Abs(P.Z-Level)>227) continue;
                        const float Size=8+Age*23;
                        const auto Origin=FVector(P.X,P.Y,Level+1.6f);
                        Quad(ESheet::Rain,Origin,{Size,0,0},{0,Size,0},1,FColor(189,201,245),
                                .57f*(1.f-Age),Dim*.88f);
                        Sprite(ESheet::Sparks,Origin+Up(3),4.3f,7.f,0,2,FColor(201,221,255),.58f*(1-Age),Dim*.89f);
                    }
                    continue;
                }
                if(W.UnderCover && Depth<263) continue;
            }
            const float Sub=FMath::Lerp(.51f,1.33f,Drop.Scale);
            const float Thickness=(.329f+Depth/Focal*1.094f)*Sub;
            const float Length=(Close?22.f:36.f)*Sub*Speed;
            const float Alpha=Fading*(Close?.394f:.328f)*Ramp(Radius,Radius+121,Depth)*(.51f+.49f*Drop.Scale);
            auto Edge=(To^Down).GetSafeNormal();
            Quad(ESheet::Rain,P,Down*Length,Edge*Thickness,0,FColor(181,200,224),Alpha,Dim*1.47f,6.f);
        }
    }
    if(Visor<.023f || InHold || Enclosed || R->Survey) return;
    // Small lens beads cling to the edge of the frame then slide away.
    // The center stays clear at every field of view.
    const float LensDepth=17.f;
    const float StepPx=LensDepth/Focal;
    for(int K=0;K<34;++K)
    {
        const auto& Drop=Shower[K];
        const float Stage=FMath::Frac(Time*(.291f+.13f*Drop.Scale)+Drop.Position.X);
        const float U=(Drop.Position.Y*2.f-1.f)*741.f;
        const float V=(Drop.Position.Z*2.f-1.f)*491.f-201*FMath::Pow(Stage,3.f);
        if(FMath::Abs(U)<392 && FMath::Abs(V)<240) continue;
        float Weight=Ramp(0,.075,Stage)*Ramp(1,.38,Stage)*Visor;
        if(Weight<.021f || FMath::Abs(V)>448) continue;
        const float Size=StepPx*(9.f+32.f*FMath::Square(Drop.Scale));
        auto Screen=Eye+Forward*LensDepth+Across*U*StepPx+Above*V*StepPx;
        Quad(ESheet::Rain,Screen,Across*Size,-Above*Size*(1.18+Stage*.76),2,FColor(151,187,209),Weight*.56f,Dim*.79);
    }
}
