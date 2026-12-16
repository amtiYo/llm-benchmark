#pragma once
#include "TideWorld.h"

namespace Tide::OceanSurvey
{
template<class Haze,class Strand,class Halo,class Light>
inline void Effects(const FMatch& M,V Eye,V Forward,Haze&& Puff,Strand&& Ribbon,Halo&& Flare,Light&& Lamp)
{
    const FHelios& H=M.Helios;
    if(!H.Valid()||V::DistSquared(H.At,Eye)>530.*530.)return;
    if(V::DistSquared(H.At,Eye)<134.*134.)
    {
        for(auto Socket:H.Lights)
        {
            V Point=H.World(Socket);
            V Ray=Eye-Point;
            double Distance=Ray.Size();
            double LampPower=Step(.25,1.8,-Ray.Z)*Step(33.,21.,Distance);
            if(LampPower<.001)continue;
            C Color=RGB(Socket.Z>12.?0xfff0cc:0xc2e9ff);
            Lamp(Point-Z(.28),Color,9.3*LampPower,5.32);
            double Gain=Step(.08,.51,-Ray.GetSafeNormal().Z)*LampPower;
            Flare(Point-Z(.086),.83,.48,Color,.17*Gain,1.43);
        }
        for(const auto& Ramp:H.Ramps)
        {
            V Point=H.World(Ramp[0]+Z(2.12));
            double Pulse=.59+.22*FMath::Sin(M.Time*5.);
            double Fade=Step(69.,27.,V::Dist(Eye,Point));
            Flare(Point,.81,.28,RGB(0x7dfff8),Fade*Pulse*.31,2.4);
        }
    }
    double Speed=Sat(H.Speed/H.Pace);
    if(Speed<.023)return;
    const V Beam=Side(H.Axis);
    const C White=RGB(0xd5efff)*(1.-M.Scene.Squall*.39);
    auto Fan=[&](V Socket,int Row,bool Jet)
    {
        V Base=H.World(Socket);
        double Range=V::Distance(Eye,Base);
        if(Range>477.||((Base-Eye)|Forward)<-14.)return;
        double Near=Step(401.,39.,Range);
        double Visibility=Speed*Step(476.,264.,Range);
        double Sign=Socket.Y<0.?-1.:1.;
        double Swell=Sat(.62+.3*FMath::Sin(M.Real*1.52+Row*.94)+M.Waves(Base)*.93);
        double Force=Jet?.7:Row>1?.48:.93;
        int Budget=Range<88.?56:Range<184.?35:18;
        for(int J=0;J<Budget;++J)
        {
            uint32 Key=771u+Row*8771u+J*233u;
            double Clock=M.Real*(.72+Hash(Key)*.44)+Hash(Key+2)*5.;
            int Cycle=FMath::FloorToInt(Clock);
            Key+=Cycle*229u;
            double Age=Clock-Cycle;
            double Fade=Step(.0,.16,Age)*Step(1.,.34,Age);
            double D=Hash(Key+4);
            double E=Hash(Key+5);
            double Spray=Speed*Force*(1.55+E*4.8)*(.44+.62*Swell);
            double Along=Jet?-Age*(3.74+D*8.15):1.-Age*(4.68+D*7.37);
            double Across=Jet?(D-.5)*(3.22+Age*4.81):(.22+D*1.73)+Age*(1.35+E*3.59);
            V P=Base+H.Axis*Along+Beam*(Across*Sign);
            P.Z=M.Waves(P)+.035+Age*(1.-Age)*Spray;
            double Size=(.39+D*.47+Age*1.1)*(Jet?.87:1.);
            double Alpha=Visibility*Fade;
            if(J<33)
            {
                V Pattern(Hash(Key+7),Hash(Key+8),Hash(Key+9));
                Puff(P,Size,White,Alpha*(.28+E*.37),Pattern);
                if(J%4==0)Flare(P,Size,Size*(.13+.14*D),White,.24*Alpha,1.14);
            }
            else
            {
                V Toss=(H.Axis*(-2.66-D)+Beam*Sign*3.81+Z((1.-2.*Age)*Spray))*.034;
                Ribbon(P-Toss,P+Toss,.009+E*.031,White,Near*Alpha*(.39+.32*E),1.79);
            }
        }
    };
    for(int I=0;I<H.Foam.Num();++I)Fan(H.Foam[I],I,false);
    for(int I=0;I<H.Wake.Num();++I)Fan(H.Wake[I],I+4,true);
}
}
