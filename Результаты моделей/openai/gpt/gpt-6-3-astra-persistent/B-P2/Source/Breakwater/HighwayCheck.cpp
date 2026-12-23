#include "Raid.h"

// Run with -BWTest=Roads -NullRHI to validate an ensemble of generated road
// networks. Walk the actual collision surface and both sides of each lane.
void FRaid::HighwayCheck()
{
    for(int32 I=0;I<FMath::Clamp(Trials,1,1000);++I)
    {
        const double Start=FPlatformTime::Seconds();
        const int32 Num=(uint32(Seed)+I*810914213u)&0x7fffffffu;
        Island.Generate(Num);
        const double Millis=(FPlatformTime::Seconds()-Start)*1000;
        float Flat=0;
        for(auto& Area:Island.Sites)
        {
            const float X=Area.ExtentX-460,Y=Area.ExtentY-460;
            for(int U=-5;U<=5;++U)
            for(int V=-2;V<=2;++V)
            {
                if(Area.Coastal() && U>4) continue;
                Flat=FMath::Max(Flat,float(FMath::Abs(Island.Ground(Area.At(U*X*.2,V*Y*.5))-Area.Center.Z+(Area.Type==EPort::Bastion?8.f:0.f))));
            }
        }
        if(Flat>5)
            UE_LOG(LogTemp,Display,TEXT("Breakwater | Site differential %d %.1f"),Num,Flat);
        auto& Str=Island.Strait;
        double Sill=0,Mid=0,Bed=0,Head=0;
        for(int Y=-7;Y<=7;++Y)
        {
            for(float U:{-190.f,0.f,80.f,Str.Length()-80.f,Str.Length(),Str.Length()+310.f})
                Sill=FMath::Max(Sill,FMath::Abs(Island.Ground(Str.At(U,Y*50))-Str.Landing.Z+8.f));
            for(float U=1360;U<Str.Length()-1360;U+=204)
                Bed=FMath::Max(Bed,double(Island.Ground(Str.At(U,Y*95))));
            for(float U=184;U<Str.Length()-184;U+=199)
                Mid=FMath::Max(Mid,Island.Ground(Str.At(U,Y*55))-Str.Landing.Z);
            for(float U=0;U<=6220;U+=74)
                Head=FMath::Max(Head,FMath::Abs(Island.Ground(Str.At(Str.Length()+U,Y*40))-Str.Landing.Z+8.f));
        }
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Battery %d spans %d+%d sill %.1f bed %.1f rise %.1f entry %.1f"),Num,Str.Before,Str.After,Sill,Bed,Mid,Head);
        double Length=0,Peak=0,Tilt=0,Highest=0,Gap=0,Cliff=0,Severe=0,Warn=0,Grade=0,Dry=0;
        FVector Worst=FVector::ZeroVector;
        int32 Index=0,Hard=-1;
        for(const auto& Path:Island.Roads)
        {
            double S=0;
            for(int32 J=1;J<Path.Path.Num();++J)
            {
                auto A=Path.Path[J-1];
                auto B=Path.Path[J];
                const FVector X=(B-A).GetSafeNormal2D(), Y=BW::Right(X);
                const double L=FVector::Dist2D(A,B);
                const int N=FMath::Max(1,FMath::CeilToInt(L/125.));
                for(int K=0;K<N;++K)
                {
                    FVector P=A+X*((K+.5)*L/N);
                    const double H=Island.Ground(P);
                    const double Cross=FMath::Abs(Island.Ground(P-Y*258)-Island.Ground(P+Y*258))/516.;
                    const double Roll=FMath::Abs(Island.Ground(P-X*224)-Island.Ground(P+X*224))/448.;
                    const double Pitch=FMath::Abs(Island.Ground(P-X*83)-Island.Ground(P+X*83))/166.;
                    if(H<121) Dry+=L/N;
                    if(Roll>Peak){Peak=Roll;Worst=P;Hard=Index;}
                    Tilt=FMath::Max(Tilt,Cross);
                    Highest=FMath::Max(Highest,Pitch);
                    Gap=FMath::Max(Gap,FMath::Abs(H-P.Z));
                    if(Roll>.25) Warn+=L/N;
                    if(Roll>.38) Severe+=L/N;
                    if(Roll>.62) Cliff+=L/N;
                    Grade+=Roll*L/N;
                    S=FMath::Max(S,Roll);
                    Length+=L/N;
                }
            }
            if(I==0) UE_LOG(LogTemp,Display,TEXT("Breakwater | Track %d peak %.3f samples %d  %s to %s"),Index,S,Path.Path.Num(),
                *Path.Path[0].ToCompactString(),*Path.Path.Last().ToCompactString());
            ++Index;
        }
        if(Peak>.365 && Hard>=0)
        {
            auto& Lane=Island.Roads[Hard];
            float Close=MAX_flt;
            int32 Tag=0;
            for(int J=0;J<Lane.Path.Num();++J)
            {
                float D=FVector::Dist2D(Lane.Path[J],Worst);
                if(D<Close) {Close=D;Tag=J;}
            }
            const auto Heading=(Lane.Path[FMath::Min(Tag+1,Lane.Path.Num()-1)]-Lane.Path[FMath::Max(Tag-1,0)]).GetSafeNormal2D();
            for(auto& Area:Island.Sites)
            {
                FVector2D L=Area.ToLocal(Worst);
                if(L.Size()>FMath::Max(Area.ExtentX,Area.ExtentY)+13000) continue;
                UE_LOG(LogTemp,Display,TEXT("Breakwater | Pin %d %d %s z %.0f u %.0f v %.0f edge %.0f %.0f"),Num,int(Area.Type),*Area.Name,
                    Area.Center.Z,L.X,L.Y,FMath::Abs(L.X)-Area.ExtentX,FMath::Abs(L.Y)-Area.ExtentY);
            }
            for(int T=-14;T<=14;++T)
            {
                FVector P=Worst+Heading*(FIsland::Grid*T);
                const auto& Cell=Island.Sample(P);
                UE_LOG(LogTemp,Display,TEXT("Breakwater | Pin pt %d %d z %.1f uz %d road %d along %.1f side %.2f"),Num,T,Island.Ground(P),Cell.Urban,Cell.Route,Cell.Along,Cell.Side);
            }
        }
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Roads %d ms %.1f length %.0f grade %.3f peak %.3f short %.3f side %.3f jump %.0f warn %.1f severe %.1f cliff %.1f inundated %.1f worst %d %s"),
            Num,Millis,Length*.01,Grade/Length,Peak,Highest,Tilt,Gap,Warn*.01,Severe*.01,Cliff*.01,Dry*.01,Hard,*Worst.ToCompactString());
    }
}
