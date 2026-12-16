#include "TideWorld.h"
#include "Tuning.h"
#include "GaleSpray.h"
#include "HeliosFx.h"
#include "Dart.h"
#include "Ray.h"
#include "HalcyonPoses.h"
#include "Components/PointLightComponent.h"

namespace Tide
{
namespace
{
enum EParticle { Lens, Fire, Streak, Haze, Droplet, Ember, Pulse, Foam, Rock, Plank, Plaster, Alloy };
void Quad(FMesh& M,V Pos,V H,V Vt,V N,C Color,V2 Extra)
{
    int Id=M.Add(Pos-H-Vt,N,V2(0,0),Color,Extra);
    M.Add(Pos+H-Vt,N,V2(1,0),Color,Extra);
    M.Add(Pos+H+Vt,N,V2(1,1),Color,Extra);
    M.Add(Pos-H+Vt,N,V2(0,1),Color,Extra);
    M.Quad(Id,Id+1,Id+2,Id+3);
}
struct FLightHit
{
    V P=V::ZeroVector;
    C Hue=C::White;
    double Power=0,Size=0,Score=0;
};
}
void FMatch::Tell(FString Title,FString Detail,double Duration,C Color)
{
    Toast={MoveTemp(Title),MoveTemp(Detail),Time+Duration,Color};
}
void FMatch::Trail(V A,V B,C Color,double Size,double Life)
{
    if(SkipDraw||FX.Num()>1900)return;
    V Axis=B-A;
    if(Axis.SizeSquared()<.0001)return;
    V Closest=A+Axis*Sat(((Look.P-A)|Axis)/Axis.SizeSquared());
    if(Size<1.&&V::DistSquared(Closest,Look.P)>470.*470.)return;
    FEffect E;
    E.A=A;E.B=B;E.Duration=Life;E.Radius=Size;E.Color=Color;
    E.Kind=Life>.78?Foam:Streak;
    E.Power=Size>.44?3.7:Size>.062?6.6:4.7;
    E.Hand=V::DistSquared(A,Look.Muzzle)<.0025;
    FX.Add(E);
}
void FMatch::Burst(V Pos,C Color,int Kind,double Scale)
{
    if(SkipDraw||FX.Num()>1850||Scale<=0.)return;
    const double Range=V::Distance(Pos,Look.P);
    if(Range>(Kind==2||Kind==4?540.:Kind==0?339.:185.))return;
    if(Range<68.&&Kind==5&&FMath::Abs(Pos.Z)<1.76)
        SurfaceRipple(Pos,.47+.74*Scale,-1.45-1.08*Scale,.44+.24*Scale);
    bool Hand=Kind==0&&V::DistSquared(Pos,Look.Muzzle)<.0025;
    auto RandFx=[&](double A,double B){return Mix(A,B,VisualRNG.FRand());};
    auto Wind=[&](double A,double B)
    {
        return Dir(RandFx(-180.,180.))*RandFx(A,B)+Z(RandFx(-.14*B,.75*B));
    };
    auto Add=[&](int Type,V P,V Vel,C Tint,double Life,double Size,double Power=1.)
    {
        FEffect E;
        E.Kind=Type;E.A=P;E.Vel=Vel;
        E.Color=Tint;E.Duration=Life;E.Radius=Size;E.Power=Power;
        E.B=V(RandFx(-1.,1.),RandFx(-1.,1.),RandFx(0.,1.));
        E.Hand=Hand&&Type==Lens;
        FX.Add(E);
    };
    const int Cost=Range<79.&&Options.Detail>0?2:1;
    const double S=FMath::Max(.16,Scale);
    if(Kind==0)
    {
        double Core=Hand?.101:.36;
        Add(Lens,Pos,V::ZeroVector,Color,Hand?.058:.104,S*Core,Hand?3.9:8.1);
        if(Hand)
        {
            V Out=Look.Angles.Vector();
            for(int I=0;I<3;++I)
                Add(Ember,Pos,Out*RandFx(1.7,3.8)+Wind(.39,1.),Color,RandFx(.044,.075),.0032,3.2);
        }
    }
    else if(Kind==1)
    {
        bool Hot=Color.R>Color.B*2.7&&Color.R>.8;
        if(Hot)Add(Lens,Pos,Wind(.1,.3),Color,.061,.455*S,5.1);
        for(int I=0;I<(Hot?4*Cost:Cost);++I)
        {
            V D=Wind(1.2,6.)+Z(RandFx(1.8,4.7));
            if(Hot) Add(Ember,Pos,D*1.76,Color,RandFx(.11,.39),RandFx(.009,.028)*S,5.1);
            else Add(Rock,Pos,D*.72,Color,RandFx(.27,.69),RandFx(.035,.107)*S);
        }
        C Dust=Hot?RGB(0x918275):Color;
        for(int I=0;I<Cost;++I)
            Add(Haze,Pos+Wind(0,.15*S),Wind(.11,.64)*S+Z(RandFx(.53,1.42)),Dust,RandFx(.41,.96),RandFx(.47,.98)*S,.52);
    }
    else if(Kind==2)
    {
        Add(Lens,Pos,V::ZeroVector,Color,.32,2.4*S,8.2);
        Add(Pulse,Pos,V::ZeroVector,RGB(0xffdf98),.32,2.69*S,3.);
        for(int I=0;I<8*Cost;++I)
        {
            V Radial=Wind(.22,.91);
            V Origin=Pos+Radial*(.49*S);
            V Kick=Radial*RandFx(2.4,6.1)+Z(RandFx(.67,3.4));
            Add(Fire,Origin,Kick,RGB(I%3?0xff8837:0xffca63),RandFx(.28,.65),RandFx(.57,1.13)*S,RandFx(1.8,4.2));
            Add(Haze,Origin+Radial*(.36*S),Kick*.78+Z(RandFx(.63,1.8)),RGB(I%3?0x474540:0x685e52),RandFx(1.7,3.94),RandFx(.52,1.19)*S,.75);
        }
        for(int I=0;I<17*Cost;++I)
        {
            V Kick=Wind(1.,8.)*2.+Z(RandFx(2.4,11.8));
            Add(Ember,Pos,Kick,RGB(I%4?0xff9a38:0xffdc7b),RandFx(.34,1.27),RandFx(.016,.054),RandFx(4.,12.));
            if(I%2==0) Add(Rock+(I/2)%4,Pos,Kick*.78,Color,RandFx(.96,2.55),RandFx(.042,.23)*S);
        }
    }
    else if(Kind==3)
    {
        Add(Lens,Pos,V::ZeroVector,Color,.19,.64*S,3.57);
        Add(Pulse,Pos,V::ZeroVector,Color,.38,1.59*S,2.);
        for(int I=0;I<8*Cost;++I)
            Add(Ember,Pos+Wind(.0,.26),Wind(.4,3.8)*S+Z(RandFx(.38,8.)),Color,RandFx(.18,.62),RandFx(.013,.065),4.4);
    }
    else if(Kind==4)
    {
        for(int I=0;I<9*Cost;++I)
        {
            V Diff=Wind(.25,1.15)*S;
            Add(Haze,Pos+Diff,Wind(.33,2.27)+Z(RandFx(.2,1.82)),Color,RandFx(1.23,3.4),RandFx(.41,1.27)*S,.76);
            for(int J=0;J<2;++J)
                Add(Rock+(I+J)%4,Pos+Diff,Wind(1.,5.4)+Z(RandFx(1.1,7.96)),Color,RandFx(1.68,4.15),S*RandFx(.069,.31));
        }
    }
    else if(Kind==5)
    {
        Add(Haze,Pos,Z(1.2*S),Color,RandFx(.43,.88),.98*S,.71);
        int Num=(Scale>.67?9:3)*Cost;
        for(int I=0;I<Num;++I)
            Add(Droplet,Pos+Wind(.02,.31)*S,Wind(.68,2.61)*S+Z(RandFx(2.9,6.9)*S),Color,RandFx(.26,.65)*FMath::Sqrt(S),RandFx(.053,.169)*S,1.);
    }
}
void FMatch::UpdateFX()
{
    if(SkipDraw)return;
    for(int I=FX.Num()-1;I>=0;--I)
    {
        auto& E=FX[I];
        E.Time+=Dt;
        if(E.Time>=E.Duration)
        {
            FX.RemoveAtSwap(I,1,EAllowShrinking::No);
            continue;
        }
        if(E.Kind>=Rock||E.Kind==Ember||E.Kind==Droplet)
        {
            bool Solid=E.Kind>=Rock;
            E.Vel.Z-=Dt*(Solid?17.2:13.6);
            E.A+=E.Vel*Dt;
            if(E.Vel.Z<0.)
            {
                double H=FMath::Max(Height(E.A),-.1);
                if(H>E.A.Z-.16*E.Radius)
                {
                    if(Solid&&H>.01)
                    {
                        E.A.Z=H+.18*E.Radius;
                        E.Vel*=.48;E.Vel.Z*=-.79;
                    }
                    else E.Time=E.Duration;
                }
            }
        }
        else if(E.Kind==Haze||E.Kind==Fire||E.Kind==Lens)
        {
            E.A+=E.Vel*Dt;
            E.Vel=(E.Vel+V(.71,.34,1.)*Dt)*FMath::Exp(-1.27*Dt);
        }
    }
}
void FMatch::DrawFX()
{
    FMesh Beams,Mist,Shadows;
    FLightHit Bright[3];
    const V Eye=Look.P;
    FRotationMatrix Axes(Look.Angles);
    const V Forward=Axes.GetUnitAxis(EAxis::X),Right=Axes.GetUnitAxis(EAxis::Y),Up=Axes.GetUnitAxis(EAxis::Z);
    auto Lamp=[&](V P,C Color,double Power,double Size)
    {
        double Score=Power/(.03+V::DistSquared(P,Eye));
        if(Score<Bright[2].Score||Score<.0005)return;
        FLightHit Candidate{P,Color,Power,Size,Score};
        for(auto& Light:Bright)
        {
            if(Candidate.Score>Light.Score) Swap(Candidate,Light);
        }
    };
    auto Flare=[&](V P,double Width,double Height0,C Tint,double Alpha,double Gain)
    {
        if(Alpha<.002)return;
        Tint.A=Sat(Alpha);
        Quad(Beams,P,Right*Width,Up*Height0,-Forward,Tint,V2(Gain,1.));
    };
    auto Ribbon=[&](V A,V B,double Radius0,C Color,double Alpha,double Gain)
    {
        if(Alpha<.002)return;
        double DA=(A-Eye)|Forward,DB=(B-Eye)|Forward;
        if(FMath::Max(DA,DB)<.034)return;
        if(DA<.03) A+=(B-A)*((.03-DA)/(DB-DA));
        if(DB<.03) B+=(A-B)*((.03-DB)/(DA-DB));
        V H=((B-A)^(Eye-A)).GetSafeNormal(1.e-9,Right)*Radius0;
        Color.A=Sat(Alpha);
        Quad(Beams,(A+B)*.5,H,(B-A)*.5,-Forward,Color,V2(Gain,0.));
    };
    auto Puff=[&](V Pos,double Size,C Tint,double Alpha,const V& Variant)
    {
        if(Alpha<.003)return;
        Tint.A=Sat(Alpha);
        double A=Variant.Z*6.28;
        V H=Right*FMath::Cos(A)+Up*FMath::Sin(A);
        V J=Up*FMath::Cos(A)-Right*FMath::Sin(A);
        Quad(Mist,Pos,H*Size,J*(Size*(1.+Variant.X*.27)),-Forward,Tint,V2(Variant.X,Variant.Y));
    };
    auto Shade=[&](V Pos,double Size,double Stretch,V Heading,double Alpha)
    {
        Quad(Shadows,Pos+Z(.026),Heading*Size*Stretch,Side(Heading)*Size,V::UpVector,RGB(0x030711,Alpha),V2(0,0));
    };
    // Steam is far beyond the ring. Keep its translucency bounds independent
    // of nearby debris so depth sorting follows the camera through the wall.
    FMesh Steam;
    if(((Scene.Vent-Eye)|Forward)>-1530.)
    {
        Steam.Reserve(72);
        for(int I=0;I<18;++I)
        {
            double Age=FMath::Frac(Real*.016+I/18.);
            double Radius0=67.+Age*234.;
            double VaporPhase=(I*5.+Real*.26);
            V Pos=Scene.Vent+Z(Age*486.)+Side(FlightDir)*(Age*Age*734.+Age*82.)
                +V(75.*FMath::Sin(VaporPhase),81.*FMath::Cos(VaporPhase),26.*FMath::Sin(VaporPhase*.87))*Age;
            double Alpha=(.42-.26*Age)*Step(.0,.11,Age)*Step(1.,.51,Age);
            C Tint=C(.313,.355,.396)*(1.-Scene.Squall*.59);
            Tint.A=Alpha;
            double Angle=VaporPhase*.371;
            V H=Right*FMath::Cos(Angle)+Up*FMath::Sin(Angle);
            V J=Up*FMath::Cos(Angle)-Right*FMath::Sin(Angle);
            Quad(Steam,Pos,H*Radius0,J*(Radius0*.82),-Forward,Tint,V2(Hash(82+I),Hash(181+I)));
        }
    }
    Steam.Submit(Scene.Plume);
    Beams.Reserve(FX.Num()*4+192+int(900*Scene.Rain));
    for(const auto& Disc:Discs)
    {
        if(V::DistSquared(Disc.P,Eye)>194.*194.||V::DistSquared(Disc.P,Eye)<.37)continue;
        C Hue=RGB(Disc.Returning?0x67e8ff:0xff6ab5);
        Lamp(Disc.P,Hue,1.05,2.4);
        Flare(Disc.P,.55,.31,Hue,.137,2.38);
        Flare(Disc.P,.83,.078,Hue,.169,2.19);
    }
    // Condensed plumes at the plant. Keep the centre of the chimney clear
    // for a rising pilot and let the wind catch the jet above the lip.
    for(int Port=0;Port<Vents.Num();++Port)
    {
        const auto& Vent=Vents[Port];
        if(!Parts[Vent.Part].Active)continue;
        V P=Vent.Source;
        bool Main=Port==0;
        double Distance=V::Distance(P,Eye);
        double Range=Main?1570.:694.;
        double Seen=Step(Range,Range*.58,Distance);
        if(Seen<=.0||((P-Eye)|Forward)<(Main?-135.:-56.))continue;
        double Push=.0;
        if(Main)
        {
            for(const auto& Pilot:Agents)
                Push=FMath::Max(Push,Step(3.2,.11,Time-Pilot.LiftAt));
            if(Distance<220.)
            {
                const C Amber=RGB(0xffaf52);
                Lamp(P+Z(.96),Amber,13.8+71.*Push,7.);
                double Near=Seen*Step(220.,81.,Distance);
                for(int N=0;N<39;++N)
                {
                    double U=FMath::Frac(Intro*(.171+.13*Hash(N*971))+Hash(N*1471));
                    double H0=U*63.;
                    V Radial=Dir(U*216.+N*137.5+Intro*22.);
                    V A=P+Radial*(2.2+1.62*Hash(N*7141))*(1.+U*.36)+Z(H0);
                    V Tip=A+(Z(1.)+Side(Radial)*.285)*(.3+1.51*Hash(N*486671));
                    double Light=Step(.0,.046,U)*Step(1.,.51,U)*Near*Step(.71,2.4,V::Distance(A,Eye));
                    Ribbon(A,Tip,.026+Push*.013,Amber,Light*.51,2.57+Push*2.7);
                    Flare(Tip,.17,.46,Amber,Light*.42,1.66);
                }
                for(int K=0;K<12;++K)
                {
                    V A=P+Dir(K*30.)*3.07+Z(.23);
                    double Pulse=1.+.33*FMath::Sin(Intro*3.7-K*.524);
                    Flare(A,.56,.63+Push*.8,Amber,.37*Near,2.8*Pulse);
                    Ribbon(A,A+Z((1.1+Push*4.)*Pulse),.057,Amber,.77*Near,3.8);
                }
            }
        }
        int Count=Main?62:17;
        V WindDir=Side(FlightDir);
        for(int N=0;N<Count;++N)
        {
            int Key=N+Port*149;
            V Noise(Hash(3793*Key),Hash(2597*Key),Hash(1733*Key));
            double T0=FMath::Frac(N/double(Count)+Intro*(Main?.115:.171+.025*Port));
            double U=Main?T0:T0*(.76+.25*Noise.Y);
            double H0=U*(Main?125.:43.*Vent.Volume);
            double Out=Main?Step(52.,128.,H0):U;
            V Sideways=Dir(N*137.508+U*188.+Intro*11.);
            double Width0=(Main?2.36+1.58*Noise.X+Out*5.7:Vent.Volume*(.21+U*5.3));
            V At=P+Z(H0)+Sideways*Width0+WindDir*(Out*Out*(Main?53.:13.));
            double Size=Main?1.18+U*1.86+Out*(14.+Noise.Z*7.):Vent.Volume*(1.15+U*8.6);
            double Alpha=Seen*Step(1.,.52,U)*Step(.0,.027,U)*Step(.19,1.13,V::Distance(At,Eye)/Size);
            double Strength=Main?.14+.36*Out+.125*Push:.36+.06*FMath::Cos(Intro*3.+Port);
            C Color=C::LerpUsingHSV(RGB(0xffcc88),RGB(0xe4eeed),Main?Step(1.,38.,H0):1.);
            Puff(At,Size,Color*(1.-Scene.Squall*.39),Alpha*Strength,Noise);
        }
    }
    // White water at the points where a body crosses the surface. The impact
    // envelope travels radially, then dissolves into low spray and short wakes.
    const C Seafoam=RGB(0xd0edf7);
    for(const FSpray& Spray:Plumes)
    {
        if(((Spray.At-Eye)|Forward)<-14.)continue;
        double Distance=V::Distance(Spray.At,Eye);
        double Strength=Spray.Weight;
        double Scale=Step(754.,390.,Distance);
        double Elapsed=Spray.Age;
        uint32 Key=Spray.Stream*2000u+uint32(Seed);
        if(Spray.Kind==0)
        {
            V Q=Spray.At+Z(Waves(Spray.At)+.046);
            Flare(Q,1.8*Strength,.29*Strength,Seafoam,.37*Scale,1.54);
            continue;
        }
        bool Blow=Spray.Kind==2;
        if(!Blow)
        {
            double Radius0=Strength*(1.9+FMath::Sqrt(Elapsed)*6.8);
            for(int J=0;J<65;++J)
            {
                auto Salt=Key+J*37u;
                V Q=Spray.At+Dir(J*5.53846)*Radius0*(.87+.28*Hash(Salt));
                Q.Z=Waves(Q)+.063;
                double Opacity=(.13+.14*Hash(Salt+1))*Scale*Step(3.66,.47,Elapsed);
                double Size=Strength*(.53+Hash(Salt+3)*1.48);
                Flare(Q,Size,Size*(.091+.18*Hash(Salt+7)),Seafoam,Opacity,1.12);
                if(J%3==0)Puff(Q,Size*.77,Seafoam,Opacity*1.41,V(Hash(Salt+4),Hash(Salt+5),Hash(Salt+6)));
            }
        }
        int Count=Blow?19:Distance>372.?21:54;
        for(int J=0;J<Count;++J)
        {
            uint32 S0=Key+J*101u;
            V Kick=Dir(Hash(S0)*360.);
            V Toss=Spray.At;
            double Size,Alpha;
            if(Blow)
            {
                double U=FMath::Frac(Real*1.03+Hash(S0+1));
                Toss+=Z(U*4.86*Strength)+Kick*(.16+U*U*1.33)*Strength+V(1.46,-.37,.11)*U*U;
                Size=(.28+1.23*U)*FMath::Sqrt(Strength);Alpha=.68*(1.-U);
            }
            else
            {
                double U=Elapsed-Hash(S0+1)*.142;
                if(U<=0.)continue;
                double Vz=(4.2+Hash(S0+2)*7.94)*FMath::Sqrt(Strength);
                Toss+=Kick*(Strength*(1.1+U*(1.46+Hash(S0+4)*3.48)));
                Toss.Z=FMath::Max(.027,Vz*U-6.64*U*U);
                Size=Strength*(.78+1.48*U)*(.51+Hash(S0+3)*.51);
                Alpha=(.69-.33*Sat(U*1.12))*Step(3.47,1.01,U);
                if(Toss.Z>.62)
                {
                    V D=(Kick*.24+Z(.41-.41*U))*Strength;
                    Ribbon(Toss-D,Toss+D,Size*.176,Seafoam,Alpha*Scale,1.58);
                }
            }
            Puff(Toss,Size,Seafoam,Alpha*Scale,V(Hash(S0+7),Hash(S0+8),Hash(S0+9)));
        }
    }
    for(int Id:Moorings)
    {
        const auto& Box=Items[Id];
        if(!Box.Active)continue;
        V P=Flat(Box.P);
        double Distance=V::Dist(P,Eye);
        if(Distance>267.)continue;
        P+=Z(Waves(P));
        V Lantern=P+R(3.*FMath::Sin(Real*1.52+Id*.19),Id*37.,4.22*FMath::Cos(Real*1.74+Id)).RotateVector(Z(.738));
        double Blink=.61+.37*FMath::Cos(Real*3.1+Id);
        C Teal=RGB(0x5fffe3);
        Flare(Lantern,.31+.005*Distance,.314+.005*Distance,Teal,Blink,2.4);
        Flare(Lantern,.95+.011*Distance,.067+.00089*Distance,Teal,Blink,2.47);
        if(Distance>57.)continue;
        if(Eye.Z<.05)
        {
            V Last=Box.P;
            for(int I=1;I<=8;++I)
            {
                double U=I/8.;
                V Q=FMath::Lerp(Box.P,P,U)+V(1.,.51,0.)*(.44*U*(1.-U));
                Ribbon(Last,Q,.015,Teal,.45,1.07);Last=Q;
            }
            Flare(Box.P+Z(.48),.28,.19,Teal,Blink,2.47);
        }
        else
        {
            double T0=FMath::Frac(Real*.52+Id*.17);
            V Last;
            for(int J=0;J<=18;++J)
            {
                V Q=P+Dir(20.*J)*(.46+1.69*T0);
                Q.Z=Waves(Q)+.029;
                if(J)Ribbon(Last,Q,.046,Seafoam,.24*(1.-T0),1.);
                Last=Q;
            }
        }
    }
    if(Eye.Z<-.02)
    {
        V LightPath=Flat(Scene.SunDirection)*.68+Z(.96);
        double Far=Step(.0,4.1,-Eye.Z);
        for(int I=0;I<59;++I)
        {
            uint32 S0=Seed+I*89u;
            double X0=Hash(S0+1281)*47.+.66*FMath::Sin(Real*.51+I);
            double Y0=Hash(S0-782)*47.+.71*FMath::Cos(Real*.43-I);
            V Origin=V(X0+47.*FMath::RoundToDouble((Eye.X-X0)/47.),Y0+47.*FMath::RoundToDouble((Eye.Y-Y0)/47.),0.);
            V End=Origin-LightPath*(6.55+Hash(S0+31)*19.);
            double D=V::Distance(Eye,Origin);
            double Alpha=Step(1.7,6.,D)*Step(23.,17.,D)*Far*.034*(.71+.28*FMath::Sin(I*3.97+Real*.71));
            if(Alpha<.002)continue;
            Ribbon(Origin,End,.46+Hash(S0+2)*2.1,RGB(0x75edfc),Alpha,1.12);
            Ribbon(Origin,End,.04+Hash(S0+12)*.17,RGB(0x94f8ff),Alpha*.6,1.4);
        }
        // Suspended grains drift in world space, independently of camera rotation.
        for(int I=0;I<267;++I)
        {
            uint32 S0=Seed+91*I;
            auto Tile=[](double Base,double Value)
            {
                return Base+14.*(FMath::Frac(3.5+Value-Base/14.+101.)-.5);
            };
            V Q(Tile(Eye.X,Hash(S0)+Real*.005),Tile(Eye.Y,Hash(S0+11)+.004*Real),
                Tile(Eye.Z,Hash(S0+17)+.008*Real));
            if(Q.Z>.0||((Q-Eye)|Forward)<.14)continue;
            double D=V::Dist(Q,Eye);
            double Size=.004+.009*Hash(S0+28);
            Flare(Q,Size,Size,Seafoam,.37*Step(7.,1.4,D),1.);
        }
        if(Watch().Submerging&&Look.LastEye==Focus)
        {
            for(int I=0;I<27;++I)
            {
                double U=FMath::Frac(Real*.76+Hash(I*19));
                double S=(I%2?1.:-1.);
                V Q=Eye+Forward*(.32+.51*U)+Right*S*(.151+.34*Hash(I+8)+.153*U)+Z(-.32+U*1.13);
                if(Q.Z>=-.07)continue;
                double Size=.004+.012*Hash(27+I);
                Flare(Q,Size,Size,Seafoam,.54*(1.-U),1.6);
            }
        }
    }
    else if(Look.Spray>.015)
    {
        for(int I=0;I<57;++I)
        {
            double U=Hash(8901+I);
            V Q=Eye+Forward*.298+Right*(Hash(I+16)*.65-.325)+Up*(U*.39-.27+.15*Look.Spray);
            double Size=.0012+.0069*Hash(147+I);
            Flare(Q,Size,Size*(1.+U*.91),Seafoam,Look.Spray*.42,1.);
        }
    }
    OceanSurvey::Effects(*this,Eye,Forward,Puff,Ribbon,Flare,Lamp);
    Squalls::Debris(*this,Eye,Forward,Puff,Ribbon);
    if(Scene.Rain>.014&&Eye.Z>.21&&!(UI.FirstDrive&&Watch().Vehicle>=0)
        &&!Cast(Eye+Z(.23),V::UpVector,25.,-2,false).Hit)
    {
        // Tile the falling field in world space so turning doesn't drag
        // streaks with the view. Drop those outside the inner sphere.
        auto Wrap=[](double S){return S-30.*FMath::FloorToDouble(S/30.+.5);};
        const int N=Options.Detail==0?1460:2630;
        const V Crosswind=CurrentWind(Eye);
        for(int I=0;I<N;++I)
        {
            double Weight=Sat(Scene.Rain*1.63-Hash(6739+I)*.63);
            if(Weight<.03)continue;
            double Speed=18.3+6.6*Hash(317+I*33);
            V Vel=V(3.2,1.8,-Speed);
            V D0=V(Hash(3211+I),Hash(7921+I),Hash(14341+I))*30.+Vel*Real-Eye;
            double PlaneZ=Wrap(D0.Z);
            V Bent=D0-Crosswind*(PlaneZ*.87/Speed);
            V D(Wrap(Bent.X),Wrap(Bent.Y),PlaneZ);
            if((D|Forward)<1.07||D.SizeSquared()>207.)continue;
            double Range=D.Size();
            double Alpha=(.326+.24*Hash(9023+I))*Weight*Step(14.,8.,Range)*Step(1.05,3.,Range);
            V Mid=Eye+D;
            V Half=(Vel+Crosswind*.87)*(.006+.0081*Hash(2371+I));
            Ribbon(Mid-Half,Mid+Half,.004+.00110*Range,RGB(0xaccde1),Alpha,1.42);
        }
    }
    if(!FX.IsEmpty()) Mist.Reserve(FX.Num());
    if(Time<75.&&Watch().State!=EState::Flight&&Time-Watch().Launch>.48)
    {
        T Airframe(R(0,PlaneYaw,0),Plane);
        for(int S:{-1,1})
        {
            V Tip=Airframe.TransformPosition(V(-4.96,S*20.17,5.19));
            Ribbon(Tip,Tip-FlightDir*49.+Z(1.7),.21,RGB(0xd0eef9),.22,1.);
            Flare(Tip,.39,.39,RGB(S>0?0x4cfff3:0xff603c),.79,4.7);
            for(V Engine:{V(-1.78,S*7.115,2.312),V(-2.96,S*12.471,2.312)})
            {
                V Outlet=Airframe.TransformPosition(Engine);
                Ribbon(Outlet,Outlet-FlightDir*73.+Z(.98),.43,RGB(0xe4f6ff),.12,1.1);
            }
        }
    }
    if(Freight.InRange(Time))
    {
        const T Carrier=Freight.Pose(Time);
        const double U=Time-Freight.Release;
        HalcyonPoses::FState Delivery;
        Delivery.Time=Time;Delivery.Relative=U;Delivery.Bank=Carrier.Rotator().Roll;
        Delivery.Target=Carrier.InverseTransformPosition(Freight.Destination);
        const double FadeOut=Step(1470.,532.,V::Dist(Eye,Carrier.GetTranslation()));
        if(FadeOut>.001)
        {
            for(int S:{-1,1})
            {
                V Tip=Carrier.TransformPosition(HalcyonPoses::Tip(S>0)),Last=Tip;
                for(int J=1;J<10;++J)
                {
                    T Prior=Freight.Pose(Time-.189*J);
                    V P=Prior.TransformPosition(HalcyonPoses::Tip(S>0))+Z(J*.22);
                    double Alpha=FadeOut*Step(10.,1.,J)*(.08+.132*Step(1.,6.,FMath::Abs(U)));
                    Ribbon(Last,P,.26+J*.14,RGB(0xe4f6fd),Alpha,1.08);Last=P;
                }
                V Flash=Carrier.TransformPosition(V(3.75,S*4.012,-2.95));
                double Blink=HalcyonPoses::Detail::Beacon(Time+(S>0?0.:.84));
                Flare(Flash,.76,.62,RGB(0xff9a34),FadeOut*Blink,5.1);
            }
            double Cone=Step(-9.,-4.,U)*Step(5.,1.,U)*FadeOut;
            if(Cone>.001)
            {
                T Light=HalcyonPoses::Lamp(Delivery)*Carrier;
                V P=Light.GetLocation(),D=Light.GetRotation().GetForwardVector();
                Flare(P,1.15,.85,RGB(0xfff0cc),.79*Cone,5.9);
                double Distance=V::Distance(P,Freight.Destination);
                for(int J=0;J<12;++J)
                {
                    double T0=J/12.,T1=(J+1.)/12.;
                    Ribbon(P+D*(Distance*T0),P+D*(Distance*T1),.64+T0*Distance*.044,
                           RGB(0xffe6aa),Cone*.14*FMath::Exp(-T0*2.48),1.1);
                }
                Lamp(Freight.Destination+Z(4.7),RGB(0xffd697),Cone*18.,12.);
            }
        }
    }
    for(auto& E:FX)
    {
        V P=E.Hand?Look.Muzzle:E.A;
        double Age=Sat(E.Time/E.Duration),Fade=1.-Age;
        double R0=E.Radius;
        if(E.Kind!=Streak&&E.Kind!=Foam&&((P-Eye)|Forward)<-R0*2.)continue;
        if(E.Kind==Lens)
        {
            double Size=R0*(1.-Age*.55);
            if(E.Hand)P+=Forward*.033;
            Flare(P,Size,Size,E.Color,Fade*Fade,E.Power);
            Flare(P,Size*.36,Size*.36,C::White,Fade*Fade,E.Power*.8);
            Flare(P,Size*1.82,Size*.047,E.Color,Fade*.67,E.Power*.78);
            if(E.Hand)Lamp(P+Forward*.052,E.Color,.17*Fade,1.87);
            else Lamp(P,E.Color,Fade*FMath::Min(318.,R0*R0*14.),FMath::Clamp(R0*3.1,1.8,14.));
        }
        else if(E.Kind==Streak)
        {
            V Axis=E.B-P;
            double Span=Axis.Size();
            double Thickness=FMath::Min(R0,E.Hand?.014:R0);
            double Distance=V::Distance(Eye,P);
            V End=E.B;
            if(E.Duration<.14&&Span>28.)
            {
                End=P+Axis*FMath::Min(1.,(.033+E.Time)*1680./Span);
                P+=Axis*FMath::Min(.88,Age*Age*.86);
            }
            if(R0<.44)
            {
                double W=FMath::Min(.095,.00054*Distance);
                Thickness=FMath::Max(W,Thickness);
            }
            if(E.Hand) P+=Axis.GetSafeNormal()*.022;
            Ribbon(P,End,Thickness*2.7,E.Color,Fade*Fade*.27,E.Power*.74);
            Ribbon(P,End,Thickness*.76,E.Color,Fade*Fade*.8,E.Power*1.65);
        }
        else if(E.Kind==Foam)
        {
            V Q=E.B;
            P.Z=Waves(P)+.117;Q.Z=Waves(Q)+.124;
            Ribbon(P,Q,R0*(1.+Age*.75),E.Color,Fade*.19,1.);
            // The final argument is a dimensionless texture variation.
            // World coordinates here would stretch the mist into giant sails.
            uint32 Salt=NoiseBits(uint32(FMath::FloorToInt(P.X*11.))*69191u+
                                  uint32(FMath::FloorToInt(P.Y*11.))*17111u);
            V Noise(Hash(Salt),Hash(Salt+1),Hash(Salt+2));
            Puff((P+Q)*.5,R0*(.91+Age*1.82),RGB(0xdce9e9),Fade*.36,Noise);
        }
        else if(E.Kind==Haze)
        {
            double Size=R0*(.43+.99*FMath::Sqrt(Age));
            double Transmission=Step(.14,.79,V::Dist(Eye,P)/Size);
            Puff(P,Size,E.Color,E.Power*Transmission*Step(1.,.28,Age)*Step(-.055,.091,Age),E.B);
        }
        else if(E.Kind==Fire)
        {
            double Size=R0*(.32+.97*FMath::Sqrt(Age));
            C Hue=FMath::Lerp(E.Color,RGB(0xcf4713),Sat(Age*1.47));
            Puff(P,Size,Hue,Fade*.85,E.B);
            Flare(P,Size*.93,Size,Hue,Fade*Fade,E.Power);
        }
        else if(E.Kind==Ember||E.Kind==Droplet)
        {
            V Back=E.Vel*(E.Kind==Ember?.024:.031);
            if(E.Kind==Droplet)Puff(P,R0*(.61+Age),E.Color,Fade*.85,E.B);
            Ribbon(P-Back,P,R0*Fade,E.Color,Fade,E.Power);
            Flare(P,1.9*R0,1.9*R0,E.Color,.38*Fade,E.Power);
        }
        else if(E.Kind==Pulse)
        {
            V Last;
            double Reach=R0*(1.-FMath::Pow(Fade,2.2));
            for(int I=0;I<=42;++I)
            {
                V Next=P+Dir(360.*I/42.)*Reach+Z(.16*Age);
                if(I>0)Ribbon(Last,Next,.05*R0*Fade,E.Color,.72*Fade,E.Power);
                Last=Next;
            }
        }
        else if(E.Kind>=Rock)
        {
            const TCHAR* PartsList[]={TEXT("vfx_chunk0"),TEXT("vfx_chunk1"),TEXT("vfx_chunk2"),TEXT("vfx_chunk3")};
            double Turn=FMath::Min(1.45,E.Time)*501.;
            double Size=R0*Step(1.,.79,Age);
            if(Size>.004)
                Show(PartsList[E.Kind-Rock],T(R(E.B.Z*Turn,E.B.Y*Turn,E.B.X*Turn),P,V(Size)));
        }
    }
    for(auto& O:Orbs)
    {
        Flare(O.P,.58,.58,RGB(0xff7c35),1.,4.);
        Flare(O.P,.22,.21,C::White,1.,9.2);
        Lamp(O.P,RGB(0xff8a30),21.,4.9);
    }
    for(const auto& It:Items)
    {
        if(!It.Active)continue;
        V P=It.P;
        V Rel=P-Eye;
        bool Supply=It.Type==ELoot::Supply;
        double Dist2=Rel.SizeSquared();
        if((Rel|Forward)<-2.||Dist2>(Supply?1050.*1050.:61.*61.))continue;
        C Tint=ItemColor(It);
        if(Supply&&It.Beacon&&It.Fall<=0.)
        {
            Ribbon(P+Z(.45),P+Z(86.),.91,Tint,.42,2.2);
            Ribbon(P+Z(.46),P+Z(73.),.29,Tint,.72,3.8);
            Flare(P+Z(.67),1.25,1.25,Tint,.7,3.);
            Lamp(P+Z(.72),Tint,5.2,3.8);
        }
        bool Closed=It.Type==ELoot::Case||Supply;
        if((Closed&&It.Fall>0.)||Dist2>61.*61.)continue;
        double Pulse0=.78+.22*FMath::Sin(Real*3.5+P.Y);
        double Reach=Closed?.65:It.Type==ELoot::Blaster?.51:.33;
        P+=Z(Closed?.32:.044);
        Flare(P,Reach,Reach*.69,Tint,.184*Pulse0,1.5);
        if(Dist2<29.*29.)
        {
            double Glow=Step(29.,16.,FMath::Sqrt(Dist2))*Pulse0;
            Ribbon(P+Z(.061),P+Z(Reach*.8),.029,Tint,.47*Glow,2.2);
            Flare(P+Z(Reach*.8),.078,.078,Tint,.83*Glow,2.1);
            if(Closed)Lamp(P+Z(.17),Tint,1.46,2.23);
        }
        if(!Closed&&Dist2<38.*38.)
            Shade(It.P-Z(.152),Reach,1.,Dir(0.),.43);
    }
    // The smoke starts at a modelled tear in the hull. The rising column is
    // advected with the island wind and bends behind a falling airframe.
    for(const auto& W:Debris)
    {
        if(!W.Body||W.P.Z< -1.36||V::DistSquared(W.P,Eye)>467.*467.)continue;
        V At=W.P+W.Angle.RotateVector(Scars[W.Kind].Heat);
        bool Small=W.Kind==int(EVehicle::Bike);
        double Size=Small?.57:W.Kind==int(EVehicle::Jet)?1.31:1.;
        double Age=W.Age;
        double Temper=W.Splash?Step(3.1,.4,W.Age-W.FloatTime):1.;
        double Burn=Step(27.,9.,Age)*Temper;
        double Warm=Step(10.3,4.2,Age)*Temper;
        double Dist=V::Distance(Eye,W.P);
        if(Dist<72.&&W.Grounded)
            Shade(W.P+Z(.064),1.39*Size,1.58,Dir(W.Angle.Yaw),.81);
        if(Burn<.007)continue;
        double Heat=.74+.11*FMath::Sin(32.*Time+W.P.X)+.12*FMath::Cos(51.*Time+W.P.Y);
        if(Warm>.02)
        {
            if(Dist<61.)Lamp(At+Z(.47),RGB(0xff8234),4.3*Heat*Warm,3.8*Size);
            Flare(At,Size*1.25,Size*.98,RGB(0xff9928),Warm*Heat*.86,3.);
            if(Dist<164.)for(int J=0;J<10;++J)
            {
                double U=FMath::Frac(J*.1+Time*1.28+W.P.Y);
                V Spot0=At+(Dir(53.*J+W.P.X)*(.32-U*.12)+Z(.15+U*.87)+V(.16,-.084,0.)*U)*Size;
                C Col=J%3==0?RGB(0xffda73):J%2==0?RGB(0xff5411):RGB(0xff932d);
                Flare(Spot0,Size*(.49-.27*U),Size*(.66-.28*U),Col,Warm*(1.-U)*Heat,2.4);
            }
        }
        int Count=Dist<122.?19:9;
        V Wind=Dir(AngleTo(Scene.SunDirection)+47.);
        for(int J=0;J<Count;++J)
        {
            double U=FMath::Frac(Time*.32+W.P.X+double(J)/Count);
            double Sec=3.12*U;
            if(Age<Sec)continue;
            double Phase0=U*1.29+J*2.79;
            V Q=At+Z(.34+U*(Small?6.7:11.3))*Size;
            Q+=Wind*((1.4+Scene.Squall*.86)*Sec*U)+Dir(Phase0*71.)*Size*(.13+.73*U);
            Q-=W.Velocity*(Sec*.52);
            double Width0=(.63+3.45*U)*Size;
            double Fade=Burn*Step(1.,.52,U)*Step(.0,.11,U)*(.69+.08*FMath::Cos(Phase0));
            Puff(Q,Width0,W.Splash?RGB(0xcbe0e6):RGB(0x282e2d),Fade,V(J*.13,.47,.23*J));
        }
    }
    for(const auto& Unit:Rides)
    {
        if(!Unit.Active||V::DistSquared(Unit.P,Eye)>198.*198.)continue;
        T Body(R(Unit.Pitch,Unit.Yaw,Unit.Roll),Unit.P);
        const bool Boat=Unit.Kind==EVehicle::Boat,Jet=Unit.Kind==EVehicle::Jet;
        bool Bike=Unit.Kind==EVehicle::Bike;
        double Integrity=Unit.Hull/MaxHull(Unit.Kind);
        if(Unit.Kind==EVehicle::Ray)
        {
            T Craft=RayPoses::Mount(RayFrame(Unit,false),Body);
            double Face=(Eye-Unit.P).GetSafeNormal()|Dir(Unit.Yaw);
            if(Unit.Driver!=Focus||!UI.FirstDrive)
            {
                if(Unit.Driver>=0)
                {
                    double Beacon=.5+.5*FMath::Cos(Real*10.78);
                    Flare(Craft.TransformPosition(V(-1.192,0.,2.04)),.17,.094,RGB(0xff9d31),.74*FMath::Pow(Beacon,5.),2.3);
                }
                for(int S:{-1,1})
                {
                    if(Face>.24)
                    {
                        V RunningLight=Craft.TransformPosition(V(2.294,.817*S,.849));
                        Flare(RunningLight,.23,.118,RGB(0xd2fbff),Step(.21,.89,Face)*.65,2.4);
                    }
                    if(Face<0.)
                    {
                        V Tail=Craft.TransformPosition(V(-2.365,.669*S,.732));
                        Flare(Tail,.146,.119,RGB(0xff431d),Unit.Brake>.5?.77:.38,2.28);
                    }
                    if(Unit.Boosting)
                    {
                        V Back=Craft.TransformPosition(V(-2.136,.804*S,1.595));
                        Ribbon(Back,Back+Craft.TransformVector(V(-1.93,0.,.04)),.246,RGB(0x55e6f4),.46,2.21);
                        Flare(Back,.46,.39,RGB(0x99ecff),.67*Step(.12,-.72,Face),2.65);
                    }
                }
            }
        }
        else if(Bike&&Unit.Driver>=0&&!(Unit.Driver==Focus&&UI.FirstDrive))
        {
            auto State=BikeFrame(Unit,false);
            T Chassis=DartPoses::Mount(State,Body);
            T Beam=DartPoses::Lamp(State.Steer)*Chassis;
            V Back=Chassis.TransformPosition(V(-.93,0.,.97));
            V ToEye=(Eye-Beam.GetLocation()).GetSafeNormal();
            double Dot=ToEye|Beam.GetRotation().GetForwardVector();
            if(Dot>.32)Flare(Beam.GetLocation(),.27,.15,RGB(0x9fe5ff),Step(.32,.93,Dot)*.58,2.4);
            if(Dot<0.)Flare(Back,.138,.074,RGB(0xff3517),Unit.Brake>.5?.79:.41,2.3);
        }
        else if(!Bike&&Unit.Driver!=Focus)
        {
            for(int S:{-1,1})
            {
                V Tail=Body.TransformPosition(Boat?V(-3.076,.944*S,.833):Jet?V(0,4.767*S,1.798):V(-2.347,.765*S,1.041));
                C Color=Jet&&S>0?RGB(0x6cfff0):RGB(0xff3820);
                if(Jet||((Eye-Tail)|Dir(Unit.Yaw))<0.)
                    Flare(Tail,.17,.13,Color,Jet?.51:Unit.Brake>.5?.77:.31,2.3);
                if(Unit.Boosting)
                {
                    V Outlet=Body.TransformPosition(Boat?V(-3.71,.65*S,.08):Jet?V(-3.63,.247*S,1.597):V(-2.341,.562*S,.678));
                    V Back=Body.TransformVector(V(-1.3,0.,.04));
                    Ribbon(Outlet,Outlet+Back,.197,RGB(0x4ce4fb),.46,2.1);
                    Flare(Outlet,.41,.32,RGB(0x88ddfe),.93,3.);
                }
            }
        }
        if(!Boat&&V::DistSquared(Unit.P,Eye)<72.*72.)
        {
            V Under=Ground(Unit.P);
            double Distance=Unit.P.Z-Under.Z;
            if(Distance<7.)
                Shade(Under,Jet?3.5:Bike?.644:1.75,Jet?1.26:Bike?2.16:1.82,Dir(Unit.Yaw),.78*Step(7.,0.,Distance));
        }
        if(Integrity<.42)
        {
            for(int J=0;J<6;++J)
            {
                double Phase0=FMath::Frac(Time*.51+J/6.);
                V Spot=Body.TransformPosition(V(-1.16,0,1.18))+V(2.,.84,4.1)*Phase0-Unit.Vel*(.31*Phase0);
                Puff(Spot,.62+Phase0*1.21,RGB(0x424442),.84*(1.-Phase0),V(J*.13,.68,.26*J));
            }
        }
    }
    for(int I=0;I<Agents.Num();++I)
    {
        const auto& A=Agents[I];
        if(A.State!=EState::Ground||!A.Standing||A.Wet||V::DistSquared(Eye,A.P)>76.*76.)continue;
        Shade(A.P,.5,1.26,Dir(A.Yaw),.61);
    }
    if(UI.Pinged&&!Ended)
    {
        C Hue=RGB(0xffcf53);
        double D=V::Distance(Look.P,UI.Marker);
        double W=FMath::Clamp(.00138*D,.036,.87);
        Ribbon(UI.Marker,UI.Marker+Z(FMath::Min(D*.4,188.)),W,Hue,.8,2.4);
        Flare(UI.Marker+Z(.52),W*4.,W*4.,Hue,.8,2.);
    }
    for(int I=0;I<3;++I)
    {
        auto& Info=Bright[I];
        auto* Light=Scene.Lamps[5+I];
        if(Info.Power>0.)
        {
            Light->SetWorldLocation(Info.P*100.);
            Light->SetLightColor(Info.Hue);
            Light->SetAttenuationRadius(Info.Size*100.);
            Light->SetSourceRadius(Info.Size<2.?5.:45.);
        }
        Light->SetIntensity(Info.Power);
    }
    Beams.Submit(Scene.Glints);Mist.Submit(Scene.Mist);Shadows.Submit(Scene.Shadows);
}
}
