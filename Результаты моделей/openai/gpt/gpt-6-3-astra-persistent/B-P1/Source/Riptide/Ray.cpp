#include "Ray.h"
#include "Tuning.h"

namespace Tide
{
void FMatch::SpawnRay()
{
    // One beach launch near each harbour. Keep the swimming line between
    // the ladder and the boats clear. Prefer a shallow slope towards water.
    TArray<int32> Near;
    int Count=0;
    auto Launch=[&](V Base,V Axis,double Width,int Key)
    {
        double Best=-1.e6;
        V Choice,Heading;
        for(int I=0;I<214;++I)
        {
            uint32 S=NoiseBits(Seed+I*2213u+Key*15299u);
            double Y=(I%2?1.:-1.)*(11.68+Hash(S)*Width);
            double X=Hash(S+17)*(I<128?27.:73.)+(I<128?2.:-15.);
            V Point=Ground(Base+Rot(V(X,Y,0.),Axis));
            if(Point.Z< -3.4||Point.Z>1.92||Normal(Point).Z<.944)continue;
            if(ReserveClearance(Point,4.7,6.))continue;
            Collect(Point,5.1,Near);
            if(!Near.IsEmpty())continue;
            bool Busy=false;
            for(const auto& U:Rides)if(V::DistSquared2D(Point,U.P)<FMath::Square(U.Kind==EVehicle::Ray?89.:8.2)){Busy=true;break;}
            if(Busy)continue;
            for(const auto& L:Items)if(V::DistSquared2D(Point,L.P)<4.4*4.4){Busy=true;break;}
            if(Busy)continue;
            V View=(Normal(Point).GetSafeNormal2D()+Axis*1.12).GetSafeNormal2D();
            if(View.IsNearlyZero())View=Axis;
            V Check=Point+View*9.;
            Collect(Check,5.12,Near);
            if(!Near.IsEmpty()||Height(Check)>1.3)continue;
            V Beam=Side(View)*1.31;
            auto Bed=[&](V At){return FMath::Max(.0,Height(At));};
            if(FMath::Abs(Bed(Point+Beam)-Bed(Point-Beam))>.74)continue;
            double Score=-.069*V::Dist2D(Base,Point)-.89*FMath::Abs(Point.Z-.31)
                -.28*FMath::Abs(Bed(Point+View)-Bed(Point-View))+.35*Hash(S+121);
            if(Score>Best){Choice=Point;Heading=View;Best=Score;}
        }
        if(Best< -1.e5)return;
        FVehicle& U=Rides.AddDefaulted_GetRef();
        U.Kind=EVehicle::Ray;U.Hull=MaxHull(U.Kind);
        U.P=Choice;U.P.Z=FMath::Max(.0,Choice.Z)+.067;
        U.Yaw=AngleTo(Heading);
        U.Pitch=FMath::Atan2(FMath::Max(.0,Height(Choice+Heading*1.7))-
            FMath::Max(.0,Height(Choice-Heading*1.7)),3.4)*57.29578;
        ++Count;
    };
    for(int I=0;I<Sites.Num();++I)
    {
        const auto& S=Sites[I];
        if(S.Port)Launch(S.Pos+S.Axis*S.Size,S.Axis,26.,I);
    }
    for(int I=0;I<Sites.Num();++I)
    {
        const auto& S=Sites[I];
        if(S.Type==11)Launch(S.Pos+S.Axis*42.,S.Axis,69.,I);
        if(S.Type==9)Launch(S.Pos,S.Axis,58.,I);
    }
    // Reserve distant coves on exceptionally rocky seeds.
    for(int J=0;J<40&&Count<4;++J)
    {
        V D=Dir(360.*Hash(Seed+J*721u));
        for(double K=973.;K>381.;K-=10.)
        {
            if(Height(D*K)<.31)continue;
            Launch(D*K,D,44.,117+J);
            break;
        }
    }
    UE_LOG(LogTemp,Display,TEXT("RIPTIDE ray %d beach launches"),Count);
}

void FMatch::MoveRay(int32 Index)
{
    auto& U=Rides[Index];
    const V Old=U.P;
    const bool Driven=U.Driver>=0,Human=U.Driver==0&&!Automated;
    const bool Push=Driven&&U.Boosting;
    const double Lateral=FMath::Abs(U.Speed);
    const double Flow=Sat(Lateral/34.);
    const bool Brake=Driven&&U.Brake>.5;
    const bool InAir=U.Airborne>.056;
    // Differential thrust can pivot the hull even when stationary. At speed
    // the skirt has little lateral traction so the velocity lags the bow.
    U.Steer=Damp(U.Steer,Driven?U.Turn:0.,7.14,Dt);
    double YawStep=U.Steer*(103.-40.*Flow)*Dt*(InAir?.51:1.)*(U.Speed<-1.?-1.:1.);
    U.Yaw=R::NormalizeAxis(U.Yaw+YawStep);
    if(Human)Agents[0].Yaw=R::NormalizeAxis(Agents[0].Yaw+YawStep);
    V Forward=Dir(U.Yaw),Right=Side(Forward);
    double Along=U.Vel|Forward;
    double Sideways=U.Vel|Right;
    const double Top=Push?46.:32.;
    double Desired=Driven&&!Brake?U.Thrust*(U.Thrust>=0.?Top:13.):0.;
    double Rate=!Driven?1.89:Brake?4.3:Desired==0.?.73:Along*Desired<0.?2.21:1.27;
    double Limit=(Brake?34.:Push?27.2:18.9)*Dt*(InAir?.18:1.);
    Along+=FMath::Clamp(Damp(Along,Desired,Rate,Dt)-Along,-Limit,Limit);
    Sideways=Damp(Sideways,.0,InAir?.19:Brake?4.37:2.61+.77*Flow,Dt);
    U.Drift=Sideways;
    V Horizontal=Forward*Along+Right*Sideways;
    if(Spout.Active&&Driven)Horizontal+=CurrentWind(U.P)*Dt*(InAir?.86:.55);
    U.Vel.X=Horizontal.X;U.Vel.Y=Horizontal.Y;U.Speed=Along;
    U.Spin=FMath::Fmod(U.Spin+Dt*((Driven?477.:6.3)+Flow*1336.+(Push?519.:.0)),360.);
    // Use the entire skirt, including its two overhangs, as the sweep.
    V ContactP=U.P;
    bool Impact=false;
    if(Driven||Horizontal.SizeSquared()>.0001||InAir)
    {
        U.P+=Horizontal*Dt;
        for(double Nose:{1.23,-1.23,.0})
        {
            V Offset=Forward*Nose;
            V Probe=Old+Offset;
            if(Sweep(Probe,U.P-Old,1.31,2.25,.61))
            {
                ContactP=Probe;
                U.P=Probe-Offset;Impact=true;
            }
        }
        for(int J=0;J<Rides.Num();++J)
        {
            if(Index==J||!Rides[J].Active)continue;
            V Diff=U.P-Rides[J].P;
            if(FMath::Abs(Diff.Z)>2.43)continue;
            double Pad=Rides[J].Kind==EVehicle::Bike?2.34:3.26;
            if(Diff.SizeSquared2D()>Pad*Pad)continue;
            U.P=Rides[J].P+Diff.GetSafeNormal2D(.00001,-Forward)*Pad+Z(Diff.Z);
            ContactP=U.P;Impact=true;
        }
    }
    auto Bed=[&](V At)
    {
        double H=Floor(At,U.P.Z+.79,.31);
        return H>.26?H:FMath::Max(H,Waves(At));
    };
    auto Surface=[&]()
    {
        double Front=Bed(U.P+Forward*1.88),Rear=Bed(U.P-Forward*1.88);
        double Port=Bed(U.P-Right*1.16),Star=Bed(U.P+Right*1.16);
        double Support=FMath::Max(Bed(U.P),.5*FMath::Max(Front+Rear,Port+Star));
        return V(FMath::Atan2(Front-Rear,3.76)*57.296,FMath::Atan2(Port-Star,2.32)*57.296,Support+.061);
    };
    V Grounding=Surface();
    if(Grounding.Z-Old.Z>1.21&&V::DistSquared2D(Old,U.P)>.0001)
    {
        U.P=Old;Grounding=Surface();Impact=true;ContactP=U.P+Forward*1.52;
    }
    double Pitch=FMath::Clamp(Grounding.X,-29.,29.);
    double Bank=FMath::Clamp(Grounding.Y,-23.,23.);
    bool Sea=Height(U.P)<.06;
    if(Impact)
    {
        double Force=Horizontal.Size2D();
        if(Force>7.)
        {
            V Nose=ContactP+Horizontal.GetSafeNormal()*1.23;
            TArray<int32> Close;
            Collect(Nose,1.72,Close);
            TArray<int32,TInlineAllocator<12>> Owners;
            for(int K:Close)
            {
                auto& Box=Boxes[K];
                if(FMath::Abs(Box.Center.Z-U.P.Z)>Box.Ext.Z+1.65)continue;
                Owners.AddUnique(Box.Part);
            }
            for(int K:Owners)HitPart(K,Force*5.25,Nose);
            if(Human)Look.Shake=Sat(Force/24.);
            Sound(TEXT("crash"),U.P,.62,Roll(.83,.94),Human);
            Burst(Nose+Z(.46),RGB(0xffb762),1,1.16);
            if(Force>16.)HitVehicle(Index,-1,(Force-16.)*.86,Nose);
            if(!U.Active)return;
        }
        U.Speed*=.36;U.Vel.X*=.39;U.Vel.Y*=.39;
    }
    // A cushion follows waves and ramp crests. Hops conserve forward motion
    // and lock out further lift until after the skirt has touched down.
    U.Vel.Z-=20.4*Dt;
    if(U.Vel.Z>0.)
    {
        double Clearance=U.Vel.Z*Dt+.08;
        for(double K:{-1.76,.0,1.96})
        {
            V From=U.P+Forward*K+Z(K<0.?2.26:1.75);
            FTrace Above=Cast(From,V::UpVector,Clearance,U.Driver,false);
            if(Above.Hit){U.Vel.Z=0.;break;}
        }
    }
    double High=U.P.Z+Dt*U.Vel.Z;
    if(High<=Grounding.Z+.026)
    {
        if(U.Airborne>.109&&U.Vel.Z<-1.78)
        {
            double Load=Sat(-U.Vel.Z/12.);
            U.TouchAt=Time;U.SpringSpeed-=Load*14.9;
            U.Bound=FMath::Min(.08,U.Bound);
            Sound(Sea?TEXT("splash"):TEXT("land"),U.P,.63+Load*.48,.86,Human);
            if(Human){Look.Shake=FMath::Max(Look.Shake,.47*Load);if(Sea)Look.Spray=.89;}
            Burst(U.P+Z(.23),Sea?RGB(0xadecf6):RGB(0xdebd8f),Sea?5:1,.4+Load*1.41);
        }
        U.P.Z=Grounding.Z;U.Airborne=.0;
        U.Vel.Z=FMath::Clamp((Grounding.Z-Old.Z)/Dt,-4.8,Sea?1.27:5.74);
        Pitch+=Flow*2.15+.87*U.Thrust;
        Bank-=U.Steer*Flow*5.79;
    }
    else
    {
        U.P.Z=High;
        U.Airborne+=Dt;
        Pitch=FMath::Clamp(U.Vel.Z*.79,-13.,13.);
        Bank=-U.Steer*9.34;
    }
    double Deflection=Sat((Time-U.HopAt)*-5.3+1.)+Flow*.298+(Driven?.067:.0);
    U.SpringSpeed+=((Deflection-U.Bound)*139.-U.SpringSpeed*11.74)*Dt;
    U.Bound=FMath::Clamp(U.Bound+U.SpringSpeed*Dt,-1.,1.);
    U.Pitch=Damp(U.Pitch,Pitch,7.53,Dt);U.Roll=Damp(U.Roll,Bank,7.05,Dt);
    if(!Driven)return;
    auto& Pilot=Agents[U.Driver];
    Pilot.P=U.P;Pilot.Velocity=U.Vel;Pilot.Travel+=V::Dist(U.P,Old);
    if(Lateral>5.9)for(int J=0;J<Agents.Num();++J)
    {
        auto& Other=Agents[J];
        if(!Other.Alive()||Other.Vehicle!=-1||Time-Other.LastHit<.62)continue;
        V Q=Local(Other.P-U.P,Forward);
        if(FMath::Abs(Q.X)>2.62||FMath::Abs(Q.Y)>1.59||Q.Z< -1.62||Q.Z>1.92)continue;
        HitPilot(J,U.Driver,Lateral*2.17,Other.P+Z(.78));
        Other.Velocity=Horizontal*.64+Z(5.2);Other.Standing=false;
    }
    U.SmokeAt-=Dt;
    if(U.SmokeAt<=0.&&Flow>.1&&U.Airborne<.03)
    {
        U.SmokeAt=.083;
        if(!SkipDraw&&V::DistSquared(U.P,Look.P)<250.*250.)
        {
            for(int Sign:{-1,1})
            {
                V P=U.P-Forward*2.36+Right*(Sign*.72)+Z(.067);
                Burst(P,Sea?RGB(0xd0f5ff):RGB(0xd0b890),Sea?5:1,(Sea?.58:.41)*Flow);
                if(Sea)Trail(P,P-Forward*2.91+Right*(Sign*.96),RGB(0xbaecf7),.58,.82);
            }
        }
    }
}
}
