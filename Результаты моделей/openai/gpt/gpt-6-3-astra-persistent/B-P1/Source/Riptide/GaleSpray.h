#pragma once
#include "TideWorld.h"

namespace Tide::Squalls
{
// Analytical particle paths keep a stable cloud of debris across camera cuts,
// changes of quality level and the still frame used by the photo camera.
template<class Vapor,class Spray>
void Debris(FMatch& M,V Eye,V Forward,Vapor&& Puff,Spray&& Ribbon)
{
    const FSpout& G=M.Spout;
    if(!G.Active||G.Strength<.17||Eye.Z<-.33)return;
    const V Origin=G.At;
    const V Relative=Eye-Origin;
    const double Range=Relative.Size2D();
    if(Range>536.||Relative.Z>420.||((-Relative)|Forward)<-168.)return;
    const double Fog=Step(536.,205.,Range)*Step(420.,120.,Relative.Z);
    const double Pressure=Step(.25,.92,G.Strength)*Fog;
    const double Depth=Step(1.48,-.64,M.Height(Origin));
    const double Clock=G.Clock;
    const V Near=Relative.GetSafeNormal2D();
    const C Tint=FMath::Lerp(RGB(0x958068),RGB(0xcedfe4),float(Depth));
    const C White=RGB(0xd0edf6);
    auto Phase=[](double A){return A-FMath::FloorToDouble(A);};
    constexpr double Tau=2.*UE_DOUBLE_PI;
    // Inflow skims the surface and narrows as it rises through the spray skirt.
    const int Count=M.Options.Detail==0?62:118;
    for(int I=0;I<Count;++I)
    {
        const uint32 Key=11321u+127u*I;
        double N=Hash(Key),W=Hash(Key+2),Q=Hash(Key+3);
        double A=Phase(Clock*(.19+.23*N)+W);
        double H=.13+A*A*(4.4+17.*Q);
        double Rho=(35.+11.*N)*(1.-A)+A*(7.+W*8.);
        V Out=Dir(360.*Q+Clock*(27.+18.*W)+79.*A*A);
        V At=Origin+Out*Rho+Z(H);
        double Front=Step(-.56,.12,Out|Near);
        double Alpha=Pressure*Step(.0,.13,A)*Step(1.,.51,A)*(.26+.67*Front);
        if(Alpha<.015||((At-Eye)|Forward)<-3.)continue;
        V Variant(N,Q,Phase(W+Clock*.059));
        double Size=(1.03+Q*2.7+A*1.6);
        if((At-Eye).SizeSquared()<4.*Size*Size)continue;
        Puff(At,Size,Tint,Alpha*(.33+.13*W),Variant);
    }
    const double Particles=Pressure*Step(281.,88.,Range)*Step(215.,87.,Relative.Z);
    if(Particles<.006)return;
    // Short ballistic sheets of foam on the windward face. Stagger lifetimes
    // and drag to avoid a single, visually uniform wall around the base.
    if(Depth>.045&&Relative.Z<55.)
    {
        const int Shots=M.Options.Detail==0?187:455;
        for(int I=0;I<Shots;++I)
        {
            const uint32 Key=311u+71213u*I;
            double N=Hash(Key),W=Hash(Key+8),Q=Hash(Key+13);
            double A=Phase(Clock*(.7+N*.73)+W);
            V Out=Dir(360.*Q+Clock*(16.+26.*N)+37.*A);
            double D=14.+13.*N+(3.7+W*8.)*A;
            double H=.14+(11.+19.*Q)*(A-A*A);
            V At=Origin+Out*D+Z(H);
            if(((At-Eye)|Forward)<.42)continue;
            double Alpha=Particles*Depth*Step(1.,.26,A)*(.41+.54*Step(-.61,.14,Out|Near));
            V Velocity=Side(Out)*(.65*D)+Z((11.+19.*Q)*(1.-2.*A))+Out*(3.7+W*8.);
            const double Size=.011+.042*W;
            Ribbon(At,At-Velocity*(.005+.012*Q),Size,White,Alpha*.58,1.31);
            if((I&3)==0)Puff(At,Size*8.,White,Alpha*.63,V(Q,N,W));
        }
    }
    if(!G.Broken)return;
    const double Amount=Particles*Step(0.,3.7,G.Broken)*Step(1.3,4.,G.At.Z+.13*G.Broken);
    if(Amount<.008)return;
    static const FName Pieces[]={TEXT("vfx_leaf"),TEXT("vfx_sheet"),TEXT("vfx_strip"),TEXT("vfx_chunk1"),TEXT("vfx_chunk3")};
    // Larger fragments fall out in a lower, wider orbit. Paper, fabric and
    // wet leaves rise up the outside and peel off higher in the column.
    for(int I=0;I<(M.Options.Detail==0?57:153);++I)
    {
        uint32 Key=91139u+uint32(M.Seed)*31u+547u*I;
        double N=Hash(Key),W=Hash(Key+1),Q=Hash(Key+2),F=Hash(Key+3);
        int Kind=I%9==0?3:I%13==0?4:I%7==0?2:I%4==0?1:0;
        bool Heavy=Kind>=3;
        double A=Phase(Clock*(Heavy?.284+.14*Q:.103+.067*Q)+N);
        double Spin=Clock*(Heavy?.47+.27*W:.62+.47*W)+Tau*F+1.53*A*A;
        double Rho=11.+13.*F+5.*FMath::Sin(2.*Spin+4.*W)+(Heavy?13.:17.)*A*A;
        V Out(FMath::Cos(Spin),FMath::Sin(Spin),.0);
        double H=Heavy?2.+A*(1.-A)*(40.+Q*65.):.9+A*(32.+W*89.);
        V At=Origin+G.Shear*(H/426.)+Out*Rho+Z(H);
        if(((At-Eye)|Forward)<1.17)continue;
        double Scale=(Heavy?.19+.48*N:Kind==0?.23+.49*N:.26+.79*N);
        Scale*=Amount*Step(.0,.17,A)*Step(1.,.74,A)*Step(.8,2.4,V::Dist(At,Eye));
        if(Scale<.033)continue;
        R Pose(Clock*(219.+Q*394.)+N*321.,Spin*180./UE_DOUBLE_PI,Clock*(156.+W*584.));
        M.Show(Pieces[Kind],T(Pose,At,V(Scale)));
    }
}
}
