#include "TideWorld.h"

namespace Tide
{
// Runs are authored in the same frame and metres as the structural boxes.
// The local grid handles paths to the first landing. On the stairs themselves
// the pilot steers between turns using exactly the same controls as a player.
void FMatch::RegisterStairs(int32 Id)
{
    const FStructure& B=Buildings[Id];
    if(B.Name!=TEXT("hotel")&&B.Name!=TEXT("arch")&&B.Name!=TEXT("casita")&&B.Name!=TEXT("post")&&B.Name!=TEXT("tower")&&B.Name!=TEXT("apex")&&B.Name!=TEXT("forecast"))return;
    V Axis=Dir(B.Heading);
    auto Path=[&](double X,double Y)->FStaircase&
    {
        auto& Pathway=Stairs.AddDefaulted_GetRef();
        Pathway.Base=B.P;Pathway.Axis=Axis;Pathway.X=X;Pathway.Y=Y;
        return Pathway;
    };
    auto Add=[&](FStaircase& S,int32 Support,double X,double Y,double Deck)
    {
        if(!B.Parts.IsValidIndex(Support))return;
        S.Landings.Add({B.P+Rot(V(X,Y,Deck),Axis),B.Parts[Support]});
    };
    if(B.Name==TEXT("apex"))
    {
        auto& S=Path(12.,12.);
        Add(S,0,-12.35,.0,.0);
        Add(S,0,-6.18,.0,.17);
        Add(S,0,-6.18,-6.18,.17);
        Add(S,1,6.18,-6.18,4.79);
        Add(S,2,6.18,6.18,9.41);
        Add(S,3,-6.18,6.18,14.03);
        Add(S,4,-6.18,-6.18,18.65);
        Add(S,4,-3.948,-6.18,18.65);
        Add(S,4,-3.948,-9.941,18.65);
    }
    else if(B.Name==TEXT("forecast"))
    {
        for(int Sign:{-1,1})
        {
            auto& S=Path(10.5,15.5);
            Add(S,0,-10.9,.0,.0);
            Add(S,0,-6.18,.0,.17);
            Add(S,0,-6.18,11.74*Sign,.17);
            Add(S,Sign<0?2:3,6.18,11.74*Sign,4.79);
            Add(S,1,6.18,.0,4.79);
            Add(S,1,3.18,.0,4.79);
        }
    }
    else if(B.Name==TEXT("tower"))
    {
        FStaircase& S=Path(8.39,7.99);
        Add(S,0,-8.80,0.,0.);
        Add(S,0,-5.04,0.,.17);
        for(int Floor0=0;Floor0<5;++Floor0)
        {
            double Sign=Floor0%2?-1.:1.;
            int Support=Floor0<2?1:Floor0<4?2:3;
            Add(S,Support,-5.04*Sign,-1.28*Sign,.17+4.2*Floor0);
            Add(S,Support,5.04*Sign,-1.28*Sign,.17+4.2*(Floor0+1));
        }
        Add(S,3,5.04,1.28,21.17);
        Add(S,3,0.,1.28,21.17);
        Add(S,3,-4.96,1.28,21.17);
        Add(S,3,-4.96,0.,21.17);
        Add(S,3,-7.32,0.,21.17);
    }
    else if(B.Name==TEXT("hotel"))
    {
        for(double K:{-1.,1.})
        {
            FStaircase& S=Path(13.5,19.5);
            int32 Wing=K<0.?3:5;
            Add(S,0,-13.68,0.,.17);
            Add(S,0,-7.36,0.,.17);
            Add(S,Wing,-7.36,7.90*K,.17);
            Add(S,Wing,7.46,7.90*K,4.57);
            Add(S,Wing+1,7.46,11.10*K,4.57);
            Add(S,Wing+1,-7.36,11.10*K,8.97);
            Add(S,Wing+1,-7.36,7.90*K,8.97);
            Add(S,Wing+1,7.46,7.90*K,13.37);
            Add(S,2,7.46,0.,13.37);
        }
    }
    else if(B.Name==TEXT("arch"))
    {
        FStaircase& S=Path(43.1,16.3);
        Add(S,0,-39.09,13.21,2.49);
        Add(S,0,-19.33,13.21,10.718);
        Add(S,0,-19.33,10.173,10.718);
        Add(S,0,-39.09,10.173,18.946);
        Add(S,0,-39.09,7.136,18.946);
        Add(S,0,-19.27,7.136,27.174);
        Add(S,1,-19.27,0.,27.174);
        Add(S,1,-.41,0.,30.11);
        Add(S,1,18.46,0.,27.174);
        Add(S,1,26.4,0.,27.174);
    }
    else
    {
        FStaircase& S=Path(5.96,6.83);
        Add(S,0,-6.07,5.777,.08);
        Add(S,0,3.062,5.777,3.68);
        Add(S,0,3.062,1.292,3.68);
        Add(S,0,.58,.21,3.68);
        Add(S,0,-4.17,.02,3.68);
        Add(S,0,-4.17,-3.778,3.68);
    }
}

bool FMatch::ViaStairs(FPilot& A,V End,V& Next)
{
    auto Release=[&](double Wait)
    {
        A.Stair=-1;A.OnStair=false;A.StairAt=Time+Wait;
        A.PathAt=0.;A.Route.Reset();
    };
    if(A.Stair>=0)
    {
        auto& S=Stairs[A.Stair];
        const auto& L=S.Landings[A.StairStep];
        if(!Parts[L.Part].Active||Time>A.StairUntil||A.Stuck>1.92||A.Wet||A.P.Z<L.P.Z-10.)
        {
            Release(1.63);
            return false;
        }
        if(V::DistSquared2D(A.P,L.P)<.34*.34&&FMath::Abs(L.P.Z-A.P.Z)<.71)
        {
            if(A.StairStep==A.StairEnd)
            {
                // A goal can change while a pilot is committed to a flight.
                // Replan from this landing before giving movement back to the grid.
                Release(0.);Next=A.P;return true;
            }
            A.StairStep+=A.StairStep<A.StairEnd?1:-1;
            A.OnStair=true;A.StairUntil=Time+9.34;
        }
        const auto& To=S.Landings[A.StairStep];
        if(!Parts[To.Part].Active){Release(.81);return false;}
        Next=To.P;
        if(!A.OnStair&&V::DistSquared2D(A.P,Next)<3.68*3.68&&Clear(A.Eyes(),Next+Z(1.24)))A.OnStair=true;
        return true;
    }
    if(A.Wet||!A.Standing||Time<A.StairAt||FMath::Abs(End.Z-A.P.Z)<2.31)return false;
    A.StairAt=Time+.31;
    const bool Up=End.Z>A.P.Z;
    double Score=1.e6;
    for(int I=0;I<Stairs.Num();++I)
    {
        const auto& S=Stairs[I];
        if(S.Landings.Num()<2||V::DistSquared2D(A.P,S.Base)>FMath::Square(S.X+S.Y+19.))continue;
        V Where=Local((Up?End:A.P)-S.Base,S.Axis);
        if(FMath::Abs(Where.X)>S.X||FMath::Abs(Where.Y)>S.Y)continue;
        V To=Local(End-S.Base,S.Axis);
        bool Outside=FMath::Abs(To.X)>S.X||FMath::Abs(To.Y)>S.Y;
        const double Level=!Up&&Outside?S.Landings[0].P.Z:End.Z;
        // The lowest landing is often a doorstep. A trip to a lower town
        // should never send a pilot already on the ground floor back to it.
        if(!Up&&A.P.Z-Level<1.46)continue;
        const int Move=Up?1:-1;
        for(int From=0;From<S.Landings.Num();++From)
        {
            const auto& Entry=S.Landings[From];
            if(FMath::Abs(Entry.P.Z-A.P.Z)>1.16||!Parts[Entry.Part].Active)continue;
            double Approach=V::Distance(Entry.P,A.P);
            if(Approach>46.)continue;
            if(!Clear(A.Eyes(),Entry.P+Z(1.15)))Approach+=18.;
            double Length=0.;
            for(int J=From+Move;S.Landings.IsValidIndex(J);J+=Move)
            {
                const auto& ExitPoint=S.Landings[J];
                if(!Parts[ExitPoint.Part].Active)break;
                Length+=V::Distance(S.Landings[J-Move].P,ExitPoint.P);
                if(FMath::Abs(ExitPoint.P.Z-Level)>1.52)continue;
                if(!Up&&Outside&&J>0)continue;
                if(S.X>40.)
                {
                    if(Up&&J<(To.X>21.?9:To.X>15.?8:To.X> -15.?6:0))continue;
                    if(!Up&&From<(Local(A.P-S.Base,S.Axis).X>19.?8:0))continue;
                }
                double Value=Approach+Length*.77+V::Dist2D(ExitPoint.P,End);
                if(!Outside&&!Clear(ExitPoint.P+Z(1.04),End+Z(.41)))Value+=16.;
                if(Value>=Score)continue;
                Score=Value;A.Stair=I;A.StairStep=From;A.StairEnd=J;
            }
        }
    }
    if(A.Stair<0)return false;
    Next=Stairs[A.Stair].Landings[A.StairStep].P;
    A.PathAt=0.;A.Route.Reset();A.Crossing=-1;
    A.StairUntil=Time+7.5+V::Dist2D(A.P,Next)*.24;
    return true;
}
}
