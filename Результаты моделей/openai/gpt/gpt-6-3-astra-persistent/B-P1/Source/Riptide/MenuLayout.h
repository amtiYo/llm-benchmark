#pragma once
#include "TideWorld.h"

namespace Tide
{
// Logical coordinates shared by the canvas and the relative mouse cursor.
// Keep the cursor in the viewport while pausing or confirming a new island.
inline double UIScale(int32 Width,int32 Height)
{
    return FMath::Max(.38,FMath::Min(double(Width)/1440.,double(Height)/828.));
}
struct FReviewLayout
{
    double Size,L,R,T0,Bottom,A,B,Bar,From,To;
    explicit FReviewLayout(double W,double H)
    {
        Size=FMath::Min(832.,FMath::Min(H-191.,W-728.));
        L=.5*(W-Size);R=L+Size;
        T0=(H-Size-109.)*.5;Bottom=T0+Size;
        A=L-315.;B=R+44.;
        Bar=Bottom+54.;From=A+98.;To=B+261.;
    }
    V2 Point(V P)const
    {
        double Edge=.5*Size-4.;
        return V2(L+Size*.5+FMath::Clamp(P.Y*Size/(SeaExtent*2.),-Edge,Edge),
            T0+Size*.5-FMath::Clamp(P.X*Size/(SeaExtent*2.),-Edge,Edge));
    }
    double Seconds(double X,double Finish)const{return Finish*Sat((X-From)/(To-From));}
    int FirstEvent(const FMatch& M)const
    {
        int Seen=0;
        for(int Pilot:M.History.Out)
            if(M.Agents[Pilot].Down<=M.History.Cursor)++Seen;
        return FMath::Clamp(Seen-5,0,FMath::Max(0,M.History.Out.Num()-8));
    }
};
struct FMenuLayout
{
    double W,H;
    FMenuLayout(double Width,double Height):W(Width),H(Height){}
    double Top(int Id)const
    {
        return H*.5-252.+40.*Id+17.*((Id>=2)+(Id>=6)+(Id>=11));
    }
    bool In(V2 P,double X,double Y,double Width,double Height)const
    {
        return P.X>=X&&P.X<X+Width&&P.Y>=Y&&P.Y<Y+Height;
    }
    int Hover(V2 P)const
    {
        if(P.X<48.||P.X>557.)return -1;
        for(int Id=0;Id<13;++Id)if(In(P,48.,Top(Id)-9.,509.,40.))return Id;
        return -1;
    }
    int Confirm(V2 P)const
    {
        if(In(P,W*.5-212.,H*.5+30.,202.,57.))return 1;
        if(In(P,W*.5,H*.5+30.,203.,57.))return 2;
        return 0;
    }
};
}
