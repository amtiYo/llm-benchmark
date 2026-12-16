#include "TideWorld.h"
#include "AvianPoses.h"

namespace Tide
{
void FMatch::SeedBirds()
{
    auto Add=[&](V P,V Flight,int Count,bool Perch)
    {
        FRookery& F=Rookeries.AddDefaulted_GetRef();
        F.Center=P;F.Flight=Flight;F.Size=Count;
        F.Perched=Perch;
        F.Next=Real+3.+Hash(Seed+Rookeries.Num()*17)*9.;
    };
    for(auto& S:Sites)
    {
        bool Wreck=S.Type==8||S.Type==10;
        if(!Wreck&&!S.Port)continue;
        V F=Wreck?Side(S.Axis):S.Axis;
        Add(S.Pos+F*(Wreck?18.:S.Size+27.)+Z(S.Type==10?42.:Wreck?32.:29.),F,7+S.Type%4,false);
        if(!Wreck)
        {
            // Stand along the last few boards. The flock scatters over open water.
            Add(S.Pos+F*(S.Size+24.8)+Side(F)*(-1.71)+Z(.185),F,4,true);
        }
    }
    TArray<int32> Near;
    for(int I=0;I<76;++I)
    {
        V D=Dir(360.*Hash(Seed+I*147));
        double L=1087.;
        for(;L>341.&&Height(D*L)<.23;L-=1.5){}
        V P=Ground(D*L);
        if(P.Z<.14||P.Z>.83||Normal(P).Z<.982)continue;
        bool OK=true;
        for(auto& F:Rookeries)if(V::DistSquared2D(P,F.Center)<98.*98.){OK=false;break;}
        if(!OK)continue;
        Collect(P,6.,Near);if(!Near.IsEmpty())continue;
        V ToSea=Normal(P).GetSafeNormal2D();
        if(ToSea.IsNearlyZero())ToSea=D;
        Add(P+Z(.183),ToSea,5+I%6,true);
    }
}
void FMatch::DrawBirds()
{
    for(int Id=0;Id<Rookeries.Num();++Id)
    {
        auto& F=Rookeries[Id];
        double D=V::Distance(F.Center,Look.P);
        if(D>359.)continue;
        bool Pier=F.Center.Z>1.8;
        if(F.Perched&&Real-F.Start>58.)
        {
            double Threat=1000.;
            for(const auto& Pilot:Agents)
            {
                if(!Pilot.Alive()||Pilot.State==EState::Flight)continue;
                double Dist=V::Distance(Pilot.P,F.Center);
                if(Pilot.Vehicle>=0)Dist*=.57;
                if(Time-Pilot.LastShot<.4)Dist*=.28;
                Threat=FMath::Min(Threat,Dist);
            }
            if(Threat<10.||(!Pier&&Height(F.Center)<-.02)||(Pier&&Floor(F.Center,3.)<.1))
            {
                F.Start=Real;
                if(D<64.)
                {
                    Sound(TEXT("flutter"),F.Center,.89,.92+Hash(Id)*.2);
                    Sound(TEXT("gull_reply"),F.Center,.53,.91+Hash(Id*11)*.19);
                }
            }
        }
        if(!F.Perched&&Real>F.Next)
        {
            if(D<56.)Sound((Id%2)?TEXT("gull"):TEXT("gull_reply"),F.Center,.56,.87+Hash(Id)*.23);
            F.Next=Real+12.+19.*Hash(Id*29+int(Real*9.));
        }
        for(int J=0;J<F.Size;++J)
        {
            uint32 Key=Seed+Id*1508+J*314;
            double X=Hash(Key),Y=Hash(Key+33);
            double K=J-(F.Size-1)*.5;
            double Angle=AngleTo(F.Flight)+X*44.-22.;
            double T0=Real+J*1.72+Y*43.;
            double Beat=.45,Tuck=0.,Bank=0.,Pitch=0.;
            V At=F.Center;
            if(F.Perched)
            {
                V Origin=At+Side(F.Flight)*(Pier?.185*K:K*1.16)+F.Flight*(Pier?(X-1.)*2.9:Y*2.24-1.6);
                if(!Pier)Origin.Z=FMath::Max(.16,Height(Origin)+.188);
                double Age=Real-F.Start-(.08+.31*Y);
                double Elapsed=FMath::Clamp(Age,0.,57.);
                if(Age>58.)Elapsed=0.;
                // Smoothly open the elbows on launch and fold on landing. A
                // broad banking turn takes the bird out to sea and back.
                double U=Elapsed/57.;
                double W=U*2.*PI;
                double H=Step(0.,6.2,Elapsed)*Step(57.,49.,Elapsed);
                double Speed=Step(0.,.42,Elapsed)*Step(57.,55.87,Elapsed);
                double Span=71.+17.*Y;
                double Side0=(J%2?-1.:1.);
                V GlideAxis=Dir(Angle);
                At=Origin+(GlideAxis*FMath::Sin(W)*Span+Side(GlideAxis)*(1.-FMath::Cos(W))*Side0*47.)*Speed;
                At.Z+=H*(13.+X*8.1+FMath::Sin(Real*.84+K)*.93)+1.4*Speed;
                if(H>.075)
                    At.Z=FMath::Max(At.Z,Height(At)+H*7.);
                Angle+=FMath::Atan2(FMath::Sin(W)*Side0*47.,FMath::Cos(W)*Span)*57.2958;
                Bank=Side0*Speed*(7.3+FMath::Sin(T0*1.77)*3.);
                Pitch=Speed*(1.-H)*FMath::Cos(U*PI)*18.;
                Tuck=1.-Step(0.,.31,Elapsed)*Step(57.,56.57,Elapsed);
                Beat=Mix(1.,.07+.87*Step(-.16,.65,FMath::Sin(T0*.58)),H);
            }
            else
            {
                double Length=29.+17.*X,Omega=(Id%2?-1.:1.)*11.4/Length;
                Angle=Real*Omega*57.2958+K*12.+Y*11.;
                At+=Dir(Angle)*Length+Z(2.27*FMath::Cos(T0*.66)+K*1.21);
                At.Z=FMath::Max(At.Z,Height(At)+9.);
                Angle+=Omega<0.?-90.:90.;
                Bank=(Omega<0.?-1.:1.)*(18.+FMath::Sin(T0*.81)*6.);
                Beat=.09+.91*Step(-.1,.71,FMath::Cos(T0*.72));
                Pitch=FMath::Sin(T0*.53)*4.;
            }
            double Distance=V::Distance(At,Look.P);
            if(Distance>250.||((At-Look.P)|Look.Angles.Vector())< -1.2)continue;
            double Size=(.86+.25*X)*Step(250.,191.,Distance);
            if(Size<.02)continue;
            T Body(R(Pitch,Angle,Bank),At,V(Size));
            AvianPoses::FState State;
            State.Variant=J+Id;State.Phase=FMath::Fmod(T0*(14.2+X*3.),2.*PI);
            State.Beat=Beat;State.Tuck=Tuck;State.Distance=Distance;
            AvianPoses::Bird(State,[&](const TCHAR* Name,const T& Pose){Show(Name,Pose*Body);});
        }
    }
}
}
