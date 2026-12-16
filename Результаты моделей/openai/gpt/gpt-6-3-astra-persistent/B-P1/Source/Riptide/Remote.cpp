#include "TideWorld.h"

namespace Tide
{
// Beyond the navigable shelf, the remaining volcanic chain is real geometry
// so a pilot can fly past it and still see parallax behind the nearer cays.
void FMatch::Horizon()
{
    FRandomStream Weather(Seed^0xcd7035b);
    auto Pick=[&](double A,double B){return Mix(A,B,Weather.FRand());};
    FMesh Rock;
    Rock.Reserve(53000);
    auto Cone=[&](V Site,V Axis,double Radius0,double Peak,bool Main)
    {
        int32 N=Main?94:51;
        double Wide=Pick(.64,1.15);
        double A1=Pick(0.,2.*PI),A2=Pick(0.,2.*PI);
        double Amount=Pick(.66,1.07);
        double Offset=Pick(-.17,.23);
        int32 Row=N+1;
        double Width=2.86*Radius0/N;
        int32 Salt=Weather.RandRange(0,20000000);
        TArray<double> Land;
        Land.SetNumUninitialized(Row*Row);
        for(int J=0;J<Row;++J)for(int I=0;I<Row;++I)
        {
            double X=(I-N*.5)*2.86/N,Y=(J-N*.5)*2.86/N;
            double Az=FMath::Atan2(Y,X);
            double Distance=FMath::Sqrt(X*X+Y*Y);
            double Broad=FMath::Sin(3.*Az+A1+Distance*1.1)*.18+FMath::Cos(6.*Az+A2)*.094;
            double Ridge=0.;
            for(int T0=0;T0<4;++T0)
            {
                double F=(T0+1)*(T0+2)*2.55;
                double V0=FMath::Sin(Az*F+A2*F+Distance*4.2+Broad*.42*F);
                Ridge+=(.58-FMath::Abs(V0))*(.21/(T0+1));
            }
            double Rad=Distance*(1.+Broad+Ridge*Amount);
            double H=FMath::Pow(Sat(1.-Rad),Main?1.56:1.04);
            H+=FMath::Sin(11.9*X+4.3*Y+A1)*.083*FMath::Sin(A2+Y*5.2)*Step(.0,.32,Distance)*Step(1.34,.4,Distance);
            if(Main)
            {
                H=FMath::Min(H,.894+.025*FMath::Sin(6.*Az)-.177*Step(.091,0.,Distance));
                H+=Step(.31,.09,Distance)*Offset*X;
            }
            H+=.043*(Hash(Salt+J*Row+I)-.5);
            Land[J*Row+I]=(H-.056)*Peak-8.;
        }
        auto Bed=[&](int32 I,int32 J){return Land[FMath::Clamp(J,0,N)*Row+FMath::Clamp(I,0,N)];};
        for(int J=0;J<Row;++J)for(int I=0;I<Row;++I)
        {
            double H=Bed(I,J);
            V P=Site+Rot(V((I-N*.5)*Width,(J-N*.5)*Width*Wide,H),Axis);
            V Normal0=Rot(V(Bed(I-1,J)-Bed(I+1,J),(Bed(I,J-1)-Bed(I,J+1))/Wide,Width*2.).GetSafeNormal(),Axis);
            double Sunward=Sat(Normal0|Scene.SunDirection);
            double Arid=Step(.42,.91,H/Peak);
            double Light=(.51+.65*Sunward)*(.84+.21*Hash(532*I+J+Salt));
            C Color=FMath::Lerp(C(.053,.102,.111),C(.102,.103,.119),float(Arid))*Light;
            int Q=Rock.Add(P,Normal0,V2(H/Peak,Sunward),Color);
            if(I>0&&J>0&&(H>0.||Bed(I-1,J)>0.||Bed(I-1,J-1)>0.||Bed(I,J-1)>0.))
                Rock.Quad(Q-Row-1,Q-Row,Q,Q-1);
        }
    };
    double Bearing=AngleTo(-FlightDir)+(Weather.FRand()<.5?-1.:1.)*Pick(11.,23.);
    for(int I=0;I<5;++I)
    {
        V D=Dir(Bearing+72.*I+(I==0?0.:Pick(-22.,18.)));
        double Distance=I==0?4710.:Pick(3540.,6450.);
        double Rad=I==0?1720.:Pick(668.,1450.);
        double Rise=I==0?1070.:Rad*Pick(.29,.64);
        V At=D*Distance;
        Cone(At,Side(D),Rad,Rise,I==0);
        if(I==0)Scene.Vent=At+Z(Rise*.776);
        for(int J:{-1,1})
        {
            V Offset=Side(D)*(J*Rad*Pick(.71,1.45))+D*Pick(-475.,405.);
            Cone(At+Offset,D,Rad*Pick(.44,.77),Rise*Pick(.22,.55),false);
        }
    }
    Scene.Rim=Dynamic(TEXT("M_Distant"));
    Rock.Submit(Surface(Scene.Rim,false));
}
}
