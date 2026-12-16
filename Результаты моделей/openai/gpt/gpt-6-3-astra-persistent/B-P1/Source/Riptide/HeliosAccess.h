#pragma once
#include "TideWorld.h"

namespace Tide::SeaAccess
{
inline int Slip(const FMatch& M,const FPilot& A)
{
    const FHelios& H=M.Helios;
    if(!H.Valid()||!A.Wet||A.Submerging||A.Ladder>=0||A.Vehicle>=0||
       V::DistSquared2D(A.P,H.At)>57.*57.||A.State!=EState::Ground)return -1;
    V P=H.OnBoard(A.P);
    if(P.X< -54.4||P.X> -45.16||FMath::Abs(P.Y)<15.21||FMath::Abs(P.Y)>21.54)return -1;
    int SideId=P.Y>.0?1:0;
    V Reach=H.Ramps[SideId][0];
    Reach.X=FMath::Clamp(P.X,-51.44,-46.7);
    if(V::DistSquared2D(Reach,P)>3.4*3.4)return -1;
    return M.Clear(A.Eyes(),H.World(Reach)+Z(1.37))?SideId:-1;
}

inline bool Catch(FMatch& M,FPilot& A,const FInput& Command,int Who)
{
    if(!M.Helios.Valid())return false;
    bool Human=Who==0&&!M.Automated;
    if(A.Rail<0)
    {
        if(!Command.Action&&!Command.Jump)return false;
        int Rail=Slip(M,A);
        if(Rail<0||Command.Crouch)return false;
        A.Rail=Rail;A.RailAt=M.Time;
        A.Load=A.Med=0.;A.Velocity=V::ZeroVector;
        M.Sound(TEXT("step_metal"),A.P,.64,.92,Human);
    }
    const FHelios& H=M.Helios;
    V Offset=H.OnBoard(A.P);
    if(Command.Crouch||M.Time-A.RailAt>1.3||Offset.X> -43.||FMath::Abs(Offset.Y)<14.)
    {
        A.Rail=-1;return false;
    }
    V Target=H.Ramps[A.Rail][0];Target.X=FMath::Clamp(Offset.X,-50.51,-46.76);
    V Wish=H.World(Target)-A.P;V Delta=Wish.GetClampedToMaxSize(M.Dt*5.82);
    M.Sweep(A.P,Flat(Delta),.343,1.5,.67);
    A.P.Z+=Delta.Z;
    A.Eye=Damp(A.Eye,1.41,7.6,M.Dt);
    A.Yaw=R::NormalizeAxis(A.Yaw+R::NormalizeAxis(H.Bearing-A.Yaw)*Sat(M.Dt*7.1));
    A.Pitch=Damp(A.Pitch,-3.,3.41,M.Dt);
    A.Standing=false;A.Sprinting=false;A.AirTime=0.;
    if(Human){M.Prompt.Reset();M.SubPrompt.Reset();}
    if(V::DistSquared(A.P,H.World(Target))<.037*.037)
    {
        A.P=H.World(Target);A.Wet=false;
        A.DeckUntil=M.Time+.83;A.Standing=true;A.Rail=-1;A.PathAt=.0;A.Think=.0;
        A.Route.Reset();
        M.Sound(TEXT("land"),A.P,.53,1.07,Human);
    }
    return true;
}

inline bool Seek(const FMatch& M,FPilot& A,V& Course,bool& Straight,FInput& Input)
{
    const auto& H=M.Helios;
    if(!H.Valid()||A.Goal.Z<2.||!FHelios::AboveDeck(H.OnBoard(A.Goal))||
       V::DistSquared2D(A.P,H.At)>145.*145.||A.Stair>=0)return false;
    V P=H.OnBoard(A.P);
    bool AtSide=P.X< -26.&&P.X> -53.6&&FMath::Abs(P.Y)>15.47;
    if(!A.Wet&&!AtSide&&A.Rail<0)return false;
    int Id=P.Y<0.?0:1;
    const auto& Route=H.Ramps[Id];
    if(A.Wet||A.Rail>=0)
    {
        int Edge=Slip(M,A);
        if(Edge>=0||A.Rail>=0){Input.Action=true;Straight=true;}
        V To=Route[0];
        To.Y+=Id?2.16:-2.16;
        // Intercept the side of the launch, not its wake.
        double ETA=FMath::Min(3.21,V::Dist2D(A.P,H.World(To))/4.85);
        Course=H.World(To)+H.Velocity*ETA;
    }
    else
    {
        Straight=true;
        Course=H.World(P.X<Route[1].X-.43?Route[1]:Route[2]);
    }
    return true;
}
}
