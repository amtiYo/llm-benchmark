#include "Display.h"

namespace Tide::Print
{
void FDisplay::Medal(bool Victory)
{
    const double Age=M.History.LastFrame>0.?Clock-M.History.LastFrame:5.;
    const V2 P(W*.778,Y-24.+(1.-Step(.0,.48,Age))*28.);
    const double Size=(.9+.10*Step(.0,.46,Age)+.047*Step(.0,.32,Age)*Step(.61,.32,Age));
    const C Bright=Victory?RGB(0xfff0ae):RGB(0xd0ffff);
    const C Gold0=Victory?Gold:Cool;
    const C Edge=Victory?RGB(0xce7525):RGB(0x298aa7);
    const C Dark=Victory?RGB(0x774938):RGB(0x194765);
    auto Q=[&](double X0,double Y0){return P+V2(X0,Y0)*Size;};
    auto Cut=[&](V2 A,V2 B,V2 D,V2 E,C ShadeA,C ShadeB)
    {
        Raw(A,B,D,White,White,White,ShadeA,ShadeB,ShadeB);
        Raw(A,D,E,White,White,White,ShadeA,ShadeB,ShadeA);
    };
    auto Star=[&](V2 Origin,double Radius0,C Color)
    {
        for(int J=0;J<10;++J)
        {
            V2 U=Origin+Tilt(V2(0.,-Radius0*(J%2?.475:1.)),J*36.);
            V2 W0=Origin+Tilt(V2(0.,-Radius0*(J%2?1.:.475)),J*36.+36.);
            Tri(Origin,U,W0,Color);
        }
    };
    Mark(Glyphs::Aura,P.X,P.Y,560.*Size,Op(Gold0,.13));
    for(int K=0;K<64;++K)
    {
        double A=360.*K/64.+Clock*1.6;
        double Height0=K%4?4.5:12.;
        V2 Start=P+Tilt(V2(173.*Size,0.),A);
        Segment(Start,P+Tilt(V2((173.+Height0)*Size,0.),A),Op(Bright,K%4?.17:.61),K%4?1.31:1.97);
    }
    Ring(P,164.*Size,Op(Gold0,.217),1.2);
    Ring(P,169.*Size,Op(Bright,.266),1.,Clock*6.,117.);
    Ring(P,169.*Size,Op(Bright,.266),1.,180.+Clock*6.,117.);
    if(Victory)
    {
        for(int K=0;K<47;++K)
        {
            double T0=FMath::Frac(Hash(K*751u)+Age*(.14+.11*Hash(K+138)));
            V2 Spot=P+Tilt(V2(102.+T0*158.,0.),K*137.506+T0*37.);
            double Size0=2.7+6.*Hash(K+480);
            V2 Span0=Tilt(V2(1.76,0.),K+T0*460.),V0=Tilt(V2(0.,Size0),K+T0*460.);
            Quad(Spot-Span0,Spot+V0,Spot+Span0,Spot-V0,Op(K%3?Gold0:Bright,Step(.0,.4,T0)*Step(1.,.51,T0)));
        }
    }
    for(double Sign:{-1.,1.})
    {
        for(int J=0;J<4;++J)
        {
            double Span0=-72.+J*32.;
            double End=232.-J*27.;
            V2 Root0=Q(Sign*71.,Span0+22.);
            V2 Root1=Q(Sign*79.,Span0+43.);
            V2 Tip0=Q(Sign*End,Span0-9.);
            V2 Tip1=Q(Sign*(End-19.),Span0+18.);
            Cut(Root0,Tip0,Tip1,Root1,Edge,Gold0);
            Tri(Tip0,Root0,Tip1,Op(Bright,.57));
            Segment(Tip0,Root0,Bright,2.);
            Segment(Tip1,Root1,Dark,2.);
        }
    }
    // A faceted brass frame surrounding a recessed enamel face.
    const V2 Border0[]={{0.,-124.},{108.,-83.},{103.,25.},{72.,84.},{0.,143.},
        {-72.,84.},{-103.,25.},{-108.,-83.}};
    for(int I=0;I<8;++I)
    {
        V2 U=Border0[I]*Size,V0=Border0[(I+1)%8]*Size;
        Tri(P,P+U*1.07,P+V0*1.07,Ink);
        Cut(P+U,P+V0,P+V0*.91,P+U*.91,I<2||I==7?Bright:Edge,I%2?Gold0:Edge);
        Cut(P+U*.918,P+V0*.918,P+V0*.882,P+U*.882,Dark,Gold0);
        Raw(P,P+U*.88,P+V0*.88,White,White,White,RGB(0x1b3842),Ink,Ink);
        Segment(P+U*.832,P+V0*.832,Op(Bright,.43),1.34);
        Segment(P+U,P+V0,Op(Bright,.79),1.69);
    }
    if(Victory)
    {
        Star(Q(0.,-69.),16.*Size,Gold0);
        for(double K:{-1.,1.})Star(Q(K*36.,-61.),10.*Size,Bright);
    }
    else Logo(P.X-22.*Size,P.Y-84.*Size,28.*Size,Cool);
    FString Rank=Number(FMath::Max(1,Player.Rank));
    double FontSize=Rank.Len()>1?68.:82.;
    Write(Rank,P.X-5.*Size,P.Y-FontSize*.5*Size-1.,FontSize*Size,Edge,Strong,.5,-2.);
    Write(Rank,P.X-5.*Size,P.Y-FontSize*.5*Size-5.,FontSize*Size,Bright,Strong,.5,-2.);
    Segment(Q(-36.,55.),Q(36.,55.),Op(Gold0,.73),1.5);
    Write(TEXT("OF 36"),P.X+2.,P.Y+70.*Size,16.*Size,Gold0,Cond,.5,2.);
    if(Victory)Star(Q(0.,-154.),18.8*Size,Bright);
}
}
