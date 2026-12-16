#include "TideWorld.h"

namespace Tide
{
namespace
{
bool Connected(const TArray<FPart>& Pieces,const FCrossing& Crossing)
{
    if(Crossing.Sections.IsEmpty())return false;
    for(int I:Crossing.Sections)if(!Pieces[I].Active)return false;
    return true;
}
}
// Longer-range choice of crossing before the bounded local pathfinder.
// Routes are advisory. Each new decision checks what is still standing.
V FMatch::WayThrough(int32 Who,V End)
{
    auto& A=Agents[Who];
    const V StartP=A.P;
    bool Driving=A.Vehicle>=0;
    if(Driving&&Rides[A.Vehicle].Kind!=EVehicle::Rover&&Rides[A.Vehicle].Kind!=EVehicle::Bike)return End;
    double Dist=V::Dist2D(StartP,End);
    if(!Driving)
    {
        V StepGoal;
        if(A.Boarding<0)
        {
            if(!A.Leaving&&ViaStairs(A,End,StepGoal))return StepGoal;
            if(Descent(A,End,StepGoal))return StepGoal;
        }
        if(A.Boarding>=0&&(A.Stuck>2.||!Gangways.IsValidIndex(A.Boarding)||Time>A.AccessUntil))
        {
            A.Blocked(-10000-A.Boarding,Time+12.);A.Boarding=-1;A.PathAt=0.;
        }
        if(!A.Wet&&A.Boarding<0&&End.Z>A.P.Z+1.08&&A.Enemy<0)
        {
            // A pilot can land part-way up a gangway or jump onto it from a
            // boat. Start at the current tread instead of swimming back out.
            for(int I=0;I<Gangways.Num();++I)
            {
                const auto& Path=Gangways[I];
                if(Path.Num()<3||Path[1].Z<A.P.Z+.37||V::DistSquared2D(Path[2],End)>75.*75.||A.Skipping(-10000-I,Time))continue;
                V Forward=(Path[1]-Path[0]).GetSafeNormal2D();
                V Q=Local(A.P-Path[0],Forward);
                if(Q.X<-.9||Q.X>V::Dist2D(Path[0],Path[1])+.19||FMath::Abs(Q.Y)>.91)continue;
                A.Boarding=I;A.RampStep=1;A.AccessUntil=Time+8.;
                A.Route.Reset();A.PathAt=.0;break;
            }
        }
        if(A.Wet&&A.Boarding<0&&A.Enemy<0)
        {
            double Cost=800.;
            for(int I=0;I<Gangways.Num();++I)
            {
                if(A.Skipping(-10000-I,Time))continue;
                const auto& Path=Gangways[I];
                if(Path.Num()<3||V::Dist2D(Path[2],End)>75.||End.Z<2.)continue;
                double Swim=V::Dist2D(A.P,Path[0]);
                double Choose=Swim*1.52+V::Dist2D(End,Path[2]);
                if(Swim>94.||Choose>Cost)continue;
                V Approach=Path[0]-(Path[1]-Path[0]).GetSafeNormal2D()*1.8;
                if(!Clear(A.Eyes(),Approach+Z(1.05)))Choose+=60.;
                if(Choose>Cost)continue;
                A.Boarding=I;A.RampStep=0;A.AccessUntil=Time+Swim*.35+13.;
                Cost=Choose;
            }
        }
        if(A.Boarding>=0)
        {
            auto& Path=Gangways[A.Boarding];
            V Toward=(Path[1]-Path[0]).GetSafeNormal2D();
            V From=Path[0]-Toward*1.68;
            if(A.RampStep==0&&V::Dist2D(StartP,From)<.64)++A.RampStep;
            if(A.RampStep==1&&((StartP-Path[1])|Toward)>-.53)++A.RampStep;
            if(A.RampStep==2&&V::Dist2D(StartP,Path[2])<.9){A.Boarding=-1;A.PathAt=0.;}
            else return A.RampStep==0?From:A.RampStep==1?Path[1]:Path[2];
        }
        if(A.Wet&&End.Z>1.3&&A.Enemy<0)
        {
            for(auto& L:Ladders)
            {
                if(!Parts[L.Part].Active)continue;
                double Approach=V::Dist2D(StartP,L.Water);
                if(Approach<18.&&Approach+V::Dist2D(L.Deck,End)<Dist+9.&&Clear(A.Eyes(),L.Water+Z(1.05)))
                    return Approach<1.?L.Deck:L.Water;
            }
        }
    }
    if(A.Crossing>=0&&!Connected(Parts,Bridges[A.Crossing]))
    {
        A.Crossing=-1;A.Route.Reset();A.PathAt=0.;A.Replan=Time+1.;
    }
    if(A.Crossing<0&&Time>=A.Replan&&Dist>32.&&A.Enemy<0)
    {
        A.Replan=Time+1.25;
        double Water=0.;
        int Steps=FMath::Clamp(int(Dist/12.),3,38);
        for(int J=1;J<=Steps;++J)if(Height(FMath::Lerp(StartP,End,double(J)/Steps))<-.45)Water+=Dist/Steps;
        double Cheapest=Dist+Water*(Driving?4.:1.27)+6.;
        if(Water>7.)for(int I=0;I<Bridges.Num();++I)
        {
            auto& B=Bridges[I];
            double Half=B.Count*8.;
            V Q=Local(StartP-B.Center,B.Axis);
            V TargetP=Local(End-B.Center,B.Axis);
            if(Q.X*TargetP.X>=0.||FMath::Abs(TargetP.X)<Half*.83||!Connected(Parts,B))continue;
            double Sign=Q.X>0.?-1.:1.;
            V In=B.Center-B.Axis*(Sign*(Half+6.));
            V Out=B.Center+B.Axis*(Sign*(Half+6.));
            bool OnDeck=FMath::Abs(Q.X)<Half+3.&&FMath::Abs(Q.Y)<4.4&&Q.Z>-.72;
            double Value=OnDeck?V::Dist2D(StartP,Out):V::Dist2D(StartP,In)+Half*2.+12.;
            Value+=V::Dist2D(Out,End);
            if(Value>Cheapest||(!OnDeck&&Value>Dist*(Driving?2.45:1.55)))continue;
            Cheapest=Value;
            A.Crossing=I;A.Sign=Sign;
        }
    }
    if(A.Crossing>=0)
    {
        auto& B=Bridges[A.Crossing];
        double Half=B.Count*8.;
        V Forward=B.Axis*A.Sign;
        V Offset=Local(StartP-B.Center,Forward);
        if(Offset.X>Half+2.||A.Stuck>1.8||((End-B.Center)|Forward)<-Half||
            (FMath::Abs(Offset.X)<Half-3.&&Offset.Z< -1.))
        {
            A.Crossing=-1;A.Replan=Time+1.62;
        }
        else
        {
            V Approach=B.Center-Forward*(Half+(Driving?15.:4.1));
            if(Offset.X<-Half-2.&&FMath::Abs(Offset.Y)>(Driving?2.4:2.9))
            {
                if(Offset.X> -Half-19.&&Driving)Approach-=Forward*4.;
                return Approach;
            }
            return B.Center+Forward*FMath::Min(Half+7.,Offset.X+(Driving?17.:7.));
        }
    }
    return End;
}


// A pilot who landed on a roof cannot walk directly to a pickup one storey
// below. Compare reachable open edges and low parapets. Sample the live
// structure again after each descent, since a floor may have given way.
bool FMatch::Descent(FPilot& A,V End,V& Next)
{
    if(A.Leaving)
    {
        if(Time>A.EdgeUntil||V::DistSquared2D(A.P,A.Edge)<.8||A.P.Z<A.Edge.Z-1.6||A.Wet||A.Stuck>1.92)
        {
            A.Leaving=A.Vault=false;A.PathAt=0.;A.EdgeAt=Time+.5;
            return false;
        }
        Next=A.Edge;
        return true;
    }
    if(A.Wet||Time<A.EdgeAt||!A.Standing||End.Z>A.P.Z-2.27)return false;
    A.EdgeAt=Time+.57;
    double H=FMath::Max(Height(A.P),0.);
    if(A.P.Z-H<2.28)return false;
    double Best=1.e6;
    double Heading=AngleTo(End-A.P);
    for(int I=0;I<19;++I)
    {
        V D=Dir(Heading+I*137.506);
        bool Vault=false;
        V P=A.P;
        for(int J=1;J<=23;++J)
        {
            V Q=P+D*.82;
            double Deck=FMath::Max(-.82,Floor(Q,P.Z+1.415,.35));
            bool Climb=Deck-P.Z>.42;
            if(Climb&&Deck-P.Z>1.29)break;
            V Probe=P;
            if(Sweep(Probe,Q-P,.36,1.77,Climb?1.32:.43))break;
            if(Climb)Vault=true;
            if(P.Z-Deck>1.09||A.P.Z-Deck>1.77)
            {
                double Length=V::Distance(A.P,Q);
                double Score=Length+.87*V::Dist2D(Q,End)+FMath::Max(0.,A.P.Z-Deck-8.)*1.41;
                if(Vault)Score+=2.9;
                if(Deck<-.5&&End.Z>.1)Score+=5.4;
                if(Score<Best)
                {
                    Best=Score;A.Edge=Flat(Q+D*1.72)+Z(A.P.Z);
                    A.Vault=Vault;
                    A.EdgeUntil=Time+1.91+Length*.21;
                }
                break;
            }
            P=Q;P.Z=Deck;
        }
    }
    if(Best>1.e5)return false;
    A.Leaving=true;A.PathAt=0.;A.Route.Reset();
    Next=A.Edge;return true;
}

// Compare modest detours against the intended bearing. Evaluate the predicted
// clearance under the chassis and at both shoulders rather than only sampling
// terrain height. A boat can pass under a bridge a rover can drive over.
double FMatch::SteerTo(int32 Who,V Goal)
{
    auto& A=Agents[Who];
    auto& U=Rides[A.Vehicle];
    bool Boat=U.Kind==EVehicle::Boat,Skimmer=U.Kind==EVehicle::Ray;
    double Bearing=AngleTo(Goal-U.P);
    if(A.Crossing>=0&&FMath::Abs(Local(U.P-Bridges[A.Crossing].Center,Bridges[A.Crossing].Axis).Y)<3.35)
        return Bearing;
    if(Time<A.SteerAt)return A.Bearing;
    A.SteerAt=Time+.126;
    double Winning=1.e7,Angle=Bearing;
    double Preview=FMath::Clamp(9.+FMath::Abs(U.Speed)*.95,12.,36.);
    for(int I=0;I<11;++I)
    {
        double DeltaAngle=((I+1)/2)*(I%2?1.:-1.)*18.;
        double CandidateYaw=Bearing+DeltaAngle;
        double Turn=FMath::Abs(R::NormalizeAxis(CandidateYaw-U.Yaw));
        double Cost=.12*Turn+.36*FMath::Abs(DeltaAngle);
        if(Cost>=Winning)continue;
        V F=Dir(CandidateYaw),P=U.P;
        double Reach=Preview*.25;
        for(int J=1;J<=4;++J)
        {
            V Q=U.P+F*(J*Reach);
            double H=Floor(Q,P.Z+Reach*.39+.34,1.08);
            bool Dry=!Skimmer&&(Boat?H>.07:H<-.57);
            if(Dry){Cost+=388.-J*60.;break;}
            Q.Z=Boat?0.:Skimmer?FMath::Max(.0,H):H;
            double Rise=(Q.Z-P.Z)/Reach;
            if(FMath::Abs(Rise)>.64)Cost+=33.;
            Cost+=FMath::Abs(Rise)*14.;
            V M=Side(F)*1.12;
            V V1=P+Z(1.12),V2_=Q+Z(1.12);
            if(!Clear(V1-M,V2_-M)||!Clear(V1+M,V2_+M)||!Clear(V1,V2_))
            {
                Cost+=164.-J*33.;break;
            }
            P=Q;
        }
        if(Cost<Winning){Winning=Cost;Angle=CandidateYaw;}
    }
    A.Bearing=Angle;
    return Angle;
}
}
