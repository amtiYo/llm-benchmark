#include "TideWorld.h"
#include "Footprint.h"
#include "Egress.h"
#include "HeliosAccess.h"
#include "Tuning.h"

namespace Tide
{
namespace
{
struct FStepCell
{
    float Cost=1.e7f;
    float Elevation=0;
    int16 Parent=-1;
    int8 Pass=-1;
    bool Closed=false;
};
struct FNode {float F; int32 Id; bool operator<(const FNode& Other)const{return F<Other.F;}};
}
void FMatch::Navigate(int32 Who,V Destination)
{
    // Bounded local A*. It samples the live collision grid, so a newly broken
    // wall or a crater changes the next search without a navigation bake.
    auto& A=Agents[Who];
    A.Route.Reset();
    A.PathAt=Time+Roll(.81,1.52);
    if(V::Dist2D(A.P,Destination)<.63)return;
    V Axis=(Destination-A.P).GetSafeNormal2D();
    V Near=A.P+Axis*FMath::Min(15.,V::Dist2D(Destination,A.P));
    Near.Z=FMath::Max(-.42,Floor(Near,A.P.Z+1.));
    V Direct=Flat(Near-A.P);
    V TestP=A.P;
    TArray<Traffic::FHull,TInlineAllocator<12>> Vehicles;
    bool Blocked=false;
    for(int I=0;I<Rides.Num();++I)
    {
        const auto& U=Rides[I];
        if(!U.Active||I==A.SeekVehicle||V::DistSquared2D(A.P,U.P)>31.*31.)continue;
        const auto& Hull=Vehicles.Emplace_GetRef(U);
        Blocked|=Hull.Across(A.P,Near);
    }
    if(!Blocked&&A.Stuck<.42&&!Sweep(TestP,Direct.GetClampedToMaxSize(4.24),.4,1.68,.37)&&
       Clear(A.P+Z(.96),Near+Z(.94))&&Clear(A.P+Z(.43),Near+Z(.43)))return;
    constexpr int Half=23,Width=Half*2+1,Total=Width*Width,StartId=Half*Width+Half;
    constexpr double Size=.823;
    FStepCell Nodes[Total];
    auto WorldP=[&](int Id){return A.P+V((Id%Width-Half)*Size,(Id/Width-Half)*Size,0);};
    auto Allowed=[&](int Id,int From)
    {
        auto& Node=Nodes[Id];
        if(Node.Pass!=-1)return Node.Pass==1;
        V P=WorldP(Id);
        double H=Height(P);
        double Top=Floor(P,H+.44,.32);
        double GroundRef=Nodes[From].Elevation;
        if(GroundRef-H<.65)P.Z=FMath::Max(-.72,Top);
        else P.Z=FMath::Max(-.72,Floor(P,GroundRef+.45,.34));
        Node.Elevation=P.Z;
        Node.Pass=Sweep(P,V::ZeroVector,.36,1.73,.41)?0:1;
        if(Node.Pass)for(const auto& Hull:Vehicles)
            if(Hull.Inside(P,1.79,.1)){Node.Pass=0;break;}
        return Node.Pass==1;
    };
    V DeltaGoal=Flat(Destination-A.P);
    double Extent=FMath::Max(FMath::Abs(DeltaGoal.X),FMath::Abs(DeltaGoal.Y));
    if(Extent>Half*Size)DeltaGoal*=Half*Size/Extent;
    V End=A.P+DeltaGoal;
    auto Heuristic=[&](int Id){return float(V::Dist2D(WorldP(Id),End));};
    TArray<FNode,TInlineAllocator<256>> Queue;
    int Best=StartId;float BestDistance=Heuristic(Best);
    Nodes[StartId].Pass=1;Nodes[StartId].Elevation=A.P.Z;Nodes[StartId].Cost=0.f;
    Queue.HeapPush(FNode{0.f,StartId});
    int Limit=580;
    while(!Queue.IsEmpty()&&--Limit>0)
    {
        FNode Top;Queue.HeapPop(Top,EAllowShrinking::No);
        int N=Top.Id;
        if(Nodes[N].Closed)continue;
        Nodes[N].Closed=true;
        float Remaining=Heuristic(N);
        if(Remaining<BestDistance){BestDistance=Remaining;Best=N;}
        if(Remaining<.57f)break;
        for(int YY=-1;YY<=1;++YY)for(int XX=-1;XX<=1;++XX)
        {
            if(XX==0&&YY==0)continue;
            int X=N%Width+XX,Y=N/Width+YY;
            if(uint32(X)>=Width||uint32(Y)>=Width)continue;
            int Id=X+Y*Width;
            if(Nodes[Id].Closed||!Allowed(Id,N))continue;
            if(XX*YY&&(!Allowed(N+XX,N)||!Allowed(N+YY*Width,N)))continue;
            float Rise=Nodes[Id].Elevation-Nodes[N].Elevation;
            if(Rise>1.18f||Rise< -5.15f)continue;
            float Cost=Nodes[N].Cost+(XX*YY?1.39f:1.f)+FMath::Abs(Rise)*.58f+(Nodes[Id].Elevation<-.46?.36f:0.f);
            if(Cost>=Nodes[Id].Cost)continue;
            Nodes[Id].Cost=Cost;Nodes[Id].Parent=N;
            Queue.HeapPush(FNode{Cost+Heuristic(Id)*1.13f,Id});
        }
    }
    for(int Id=Best;Id>=0&&Id!=StartId;Id=Nodes[Id].Parent)
    {
        V P=WorldP(Id);P.Z=Nodes[Id].Elevation;
        A.Route.Add(P);
    }
    if(A.Route.IsEmpty()&&A.Stuck>.6)A.Route.Add(A.P+Dir(AngleTo(Axis)+A.Strafe*104.)*3.);
}

FInput FMatch::Bot(int32 Who)
{
    FPilot& A=Agents[Who];
    FInput Cmd;
    if(!A.Alive())return Cmd;
    if(A.Mantle.Active()){Cmd.Forward=1.;return Cmd;}
    if(A.State==EState::Flight){Cmd.Jump=Time>=A.JumpAt;return Cmd;}
    auto Aim=[&](V TargetP,double TurnSpeed)
    {
        R AimRot=(TargetP-A.Eyes()).Rotation();
        Cmd.MouseX=FMath::Clamp(R::NormalizeAxis(AimRot.Yaw-A.Yaw),-TurnSpeed*Dt,TurnSpeed*Dt);
        Cmd.MouseY=FMath::Clamp(AimRot.Pitch-A.Pitch,-TurnSpeed*Dt,TurnSpeed*Dt);
    };
    if(A.State==EState::Dive||A.State==EState::Chute)
    {
        double Above=FMath::Max(2.,A.P.Z-A.Goal.Z);
        V Landing=Helios.Lead(A.Goal,FMath::Clamp(Above/(A.State==EState::Dive?54.:13.),.0,3.8));
        double Range=V::Dist2D(A.P,Landing);
        Aim(Landing,214.);
        double Facing=Dir(A.Yaw)|(Landing-A.P).GetSafeNormal2D();
        if(A.State==EState::Dive)
        {
            Cmd.Jump=Range>Above*.56+144.;
            Cmd.Forward=Facing>.1?1.:0.;
            Cmd.Run=Range<Above*.51;
        }
        else
        {
            double Speed=FMath::Clamp(Range*9.15/Above,0.,25.);
            Cmd.Forward=FMath::Clamp((Speed-4.4)/18.6,-.26,1.);
            Cmd.Run=Speed>21.&&Range<Above*2.7;
            Cmd.Aim=Range>Above*2.82;
            Cmd.Crouch=Range<Above*.87;
        }
        return Cmd;
    }
    const bool InRide=A.Vehicle>=0;
    const bool HasGear=InRide||A.Held().Id!=-1;
    const V Eye=A.Eyes();
    const double Outside=V::Dist2D(A.P,Center)-Radius;
    double GoalEdge=V::Dist2D(A.P,Target)-TargetRadius;
    const double UntilClosed=ZoneEnd-Time;
    const bool Escaping=Outside> -8.||GoalEdge+44.>UntilClosed*5.25;
    bool Need=A.Held().Id<0&&!InRide;
    if(Time>=A.Think)
    {
        double Rate=Roll(.139,.26);
        A.Think=Time+Rate;
        double Moved=V::Dist2D(A.LastP,A.P);
        bool Pursuing=A.Interest>=0||A.SeekVehicle>=0||V::Dist2D(A.P,A.Goal)>1.7;
        A.Stuck=Moved<.24&&Pursuing?A.Stuck+Rate:FMath::Max(0.,A.Stuck-Rate*2.);
        if((InRide?V::DistSquared2D(A.Progress,A.P)>5.27*5.27:V::DistSquared(A.Progress,A.P)>2.94*2.94)
            ||Time-A.LastShot<1.6||A.Med>0.)
        {A.ProgressAt=Time;A.Progress=A.P;}
        if(!InRide&&Time-A.ProgressAt>3.76)
        {
            A.Stuck=2.57;A.ProgressAt=Time;
        }
        A.LastP=A.P;
        int Found=-1;
        double Value=-1.e6;
        V Facing=Dir(A.Yaw);
        const double Search=InRide?283.:A.Held().Id==2?249.:157.;
        for(int I=0;I<Agents.Num();++I)
        {
            if(I==Who)continue;
            const auto& Other=Agents[I];
            if(!Other.Alive()||Other.State==EState::Flight||Other.State==EState::Dive)continue;
            if(Other.Submerging&&Other.Eyes().Z<-.06)continue;
            double Dist2=V::DistSquared(A.P,Other.P);
            if(Dist2>Search*Search)continue;
            double Dist=FMath::Sqrt(Dist2);
            // Newly arrived, empty-handed contenders are lower priority than
            // anyone able to react. Airborne pilots returning to a fight
            // with a kit still need to choose their approach carefully.
            bool Unarmed=Other.Held().Id<0&&Other.Vehicle<0&&Other.Boost<.01&&Other.Shots==0;
            if(Other.State==EState::Chute&&(Dist>65.||Unarmed))continue;
            if(Unarmed&&Other.State==EState::Ground&&Time-Other.Join<1.53)continue;
            double Dot=Facing|(Other.P-A.P).GetSafeNormal2D();
            bool Heard=(Dist<42.&&Other.Sprinting)||(Dist<133.&&Time-Other.LastShot<1.53)||Dist<13.;
            bool Recalled=(I==A.Enemy&&Time-A.Seen<4.2)||(I==A.LastSource&&Time-A.LastHit<2.1);
            if(Dot<.18&&!Recalled&&!Heard)continue;
            if(!InRide&&Dist>92.+A.Skill*79.&&Time-Other.LastShot>2.&&Other.Vehicle<0)continue;
            double Weight=-Dist+(I==A.Enemy?21.:0.)+(I==A.LastSource&&Time-A.LastHit<2.?25.:0.)+Dot*9.;
            if(Weight<Value)continue;
            V AimPoint=Other.P+Z(Other.Vehicle!=-1?1.13:Other.Eye*.76);
            if(!Clear(Eye,AimPoint)&&!Clear(Eye,Other.Eyes()))
            {
                if(Heard&&Time-A.LastHeard>.91&&A.Enemy<0)
                {
                    A.Suspicion=Other.P+Dir(Roll(0,360))*Roll(1.,Dist*.167+2.);
                    A.LastHeard=Time;
                    A.Decision=FMath::Min(A.Decision,Time+.29);
                }
                continue;
            }
            Found=I; Value=Weight;
        }
        if(Found>=0)
        {
            if(A.Enemy!=Found||Time-A.Seen>1.85)
            {
                A.React=Time+Mix(.69,.17,A.Skill)*Roll(.83,1.37);
                if(Found==0)A.React+=Options.Difficulty==0?.51:.15;
                A.Decision=0.;
            }
            A.Enemy=Found;A.Known=Agents[Found].P+Z(Agents[Found].Eye*.78);A.Seen=Time;
        }
        else if(A.Enemy>=0&&(Time-A.Seen>4.75||!Agents[A.Enemy].Alive()))A.Enemy=-1;
        if(Time>=A.TacticUntil&&(Time>=A.Decision||A.Stuck>2.45||(!InRide&&A.Interest>=0&&!Items[A.Interest].Active)))
        {
            if(A.Stuck>2.45&&!InRide)
            {
                if(A.Boarding>=0){A.Blocked(-10000-A.Boarding,Time+12.);A.Boarding=-1;}
                if(A.Interest>=0)A.Blocked(A.Interest,Time+19.);
                if(A.SeekVehicle>=0)A.Blocked(-2-A.SeekVehicle,Time+26.);
                A.ProgressAt=Time;A.EdgeAt=Time+.5;
            }
            A.Decision=Time+Roll(.69,1.75);
            A.Strafe=Roll()<.5?-1.:1.;
            int LastInterest=A.Interest;
            A.Interest=-1;A.SeekVehicle=-1;
            double Nearest=1.e6;
            // A remote landing can warrant an early departure. Give an empty
            // pilot time to grab equipment within a few strides en route.
            const bool QuickGrab=Need&&Escaping&&Outside<3.&&Time-A.Join<9.3;
            if((!Escaping||QuickGrab)&&!InRide&&(Need||A.Enemy<0||Time-A.Seen>1.5))
            {
                for(int I=0;I<Items.Num();++I)
                {
                    const auto& L=Items[I];if(!L.Active||L.Fall>0||L.Sunken)continue;
                    double Dist2=V::DistSquared(A.P,L.P);
                    if(Dist2>(QuickGrab?27.*27.:Need?161000.:11500.))continue;
                    double Score=FMath::Sqrt(Dist2);
                    if(L.Type==ELoot::Case||L.Type==ELoot::Supply)
                    {
                        if(!Need&&A.Shield>=87.&&A.Held().Level>=1)continue;
                        Score*=.73;
                    }
                    else if(L.Type==ELoot::Blaster)
                    {
                        bool Spare=A.Gear[1-A.Slot].Id<0&&A.Held().Id!=L.Gear&&Dist2<15.*15.;
                        if(!Need&&!Spare&&L.Quality<=A.Held().Level&&A.Energy>8)continue;
                        Score*=.95-L.Quality*.15;
                    }
                    else if(Need)continue;
                    else if(L.Type==ELoot::Medical){if(A.Medkits>=2||A.HP>80)continue;}
                    else if(L.Type==ELoot::Power){if(A.Energy>=48)continue;}
                    else if(L.Type==ELoot::Armor){if(A.Shield>=89)continue;Score*=.76;}
                    // A case on the floor above costs extra time to reach.
                    Score+=2.4*FMath::Max(0.,FMath::Abs(L.P.Z-A.P.Z)-1.);
                    if(I==LastInterest)Score*=A.Stair>=0?.39:.82;
                    if(Score>=Nearest||A.Skipping(I,Time))continue;
                    if(!Need&&V::Dist2D(L.P,Center)>Radius+4.)continue;
                    if(Score<32.&&!Clear(Eye,L.P+Z(.26)))Score+=9.;
                    if(Score>=Nearest)continue;
                    Nearest=Score;
                    A.Interest=I;
                }
            }
            if(!InRide&&Time>=A.ExitAt&&Radius>85.&&A.Enemy<0)
            {
                double Best=Need?25.:A.Style==3?123.:58.;
                if(Escaping)Best=36.;
                for(int I=0;I<Rides.Num();++I)
                {
                    const auto& Unit=Rides[I];
                    if(!Unit.Active||Unit.Driver!=-1||Unit.Hull<85.)continue;
                    if(A.Skipping(-2-I,Time))continue;
                    double D=V::Distance(A.P,Unit.P);
                    if(Unit.Kind==EVehicle::Boat)
                    {
                        if(Height(Target)>.1&&Radius<331.)continue;
                        if(!A.Wet&&A.Style!=2&&A.Style!=3)continue;
                        D*=A.Wet?.15:.59;
                    }
                    if(Unit.Kind==EVehicle::Jet)D*=.46;
                    if(Unit.Kind==EVehicle::Ray)D*=A.Wet?.26:Escaping?.37:.55;
                    if(Unit.Kind==EVehicle::Rover&&A.Style==0)D*=1.53;
                    if(D>Best||D>Nearest*(A.Wet?2.3:QuickGrab?.46:A.Style==3?2.1:.79))continue;
                    A.SeekVehicle=I; Best=D;
                }
                if(A.SeekVehicle>=0)A.Interest=-1;
            }
            if(A.SeekVehicle>=0)A.Goal=Rides[A.SeekVehicle].P;
            else if(A.Interest>=0)A.Goal=Items[A.Interest].P;
            else if(Escaping)
            {
                if(A.ForecastFor==Phase+1&&Apex.NextRadius>1.)
                    A.Goal=Ground(Apex.Projected+Dir(Who*137.5)*Apex.NextRadius*.39);
                else A.Goal=Ground(Target+Dir(Who*137.5)*TargetRadius*.39);
            }
            else if(A.Enemy>=0&&HasGear)
            {
                V Toward=(A.Known-A.P).GetSafeNormal2D();
                double D=V::Dist2D(A.P,A.Known);
                double Optimal=InRide?32.:A.Held().Id==1?11.:A.Held().Id==2?66.:A.Held().Id==4?20.:29.;
                A.Goal=Ground(A.Known-Toward*FMath::Min(Optimal,D+5.)+Side(Toward)*A.Strafe*Roll(4.,15.));
                if(Time-A.Seen>1.4) A.Goal=Ground(A.Known+Side(Toward)*A.Strafe*4.);
                // When hurt, test nearby cover for a spot hidden from the last seen rival.
                if(A.HP<64.&&Time-A.LastHit<3.&& !InRide)
                {
                    for(int K=0;K<11;++K)
                    {
                        V P=Ground(A.P+Dir(Roll(0,360))*Roll(3.,11.));
                        if(V::Dist2D(P,Center)>Radius)continue;
                        if(!Clear(P+Z(.99),A.Known)&&Clear(Eye,P+Z(1.09))){A.Goal=P;break;}
                    }
                }
            }
            else if(!Need&&Time-A.LastHeard<3.6&&A.Enemy<0&&A.Style!=1)
            {
                V To=(A.Suspicion-A.P).GetSafeNormal2D();
                A.Goal=Ground(A.Suspicion-To*6.+Side(To)*A.Strafe*7.);
            }
            else if(!Need&&Time-SignalTime<15.&&Radius>88.&&Alive<=4)
            {
                double Best=1.e7;
                for(const auto& Echo:Signals)
                {
                    if(Echo.Index==Who||!Agents[Echo.Index].Alive())continue;
                    double Dist=V::Dist2D(A.P,Echo.CellCenter);
                    if(Dist>Best)continue;
                    const V Axis0=(Echo.CellCenter-A.P).GetSafeNormal2D();
                    double Side0=Hash(Who*147+Seed)<.5?-1.:1.;
                    // Flank to a nearby approach, then look for visual contact.
                    V Probe=Echo.CellCenter-Axis0*FMath::Min(34.,Dist*.19)+Side(Axis0)*(Side0*19.);
                    if(V::Dist2D(Probe,Center)>Radius-6.)Probe=Center+(Probe-Center).GetClampedToMaxSize(Radius*.87);
                    if(Dist<43.)Probe=Echo.CellCenter+Dir(Roll(0,360))*Roll(7.,23.);
                    A.Goal=Ground(Probe);
                    Best=Dist;
                }
            }
            else if(A.Stuck>1.9||V::Dist2D(A.Goal,A.P)<9.||V::Dist2D(A.Goal,Center)>Radius+30.||
                (A.DrivePath.Points.IsEmpty()&&Roll()<.22))
            {
                V Pick=Target;
                double Interest=-1.e6;
                for(int K=0;K<12;++K)
                {
                    V P=Target+Dir(Roll(0,360))*Roll(.02,.84)*TargetRadius;
                    if(!Sites.IsEmpty()&&K<6)
                    {
                        const auto& S=Sites[SimRNG.RandRange(0,Sites.Num()-1)];
                        P=S.Pos+Dir(Roll(0,360))*Roll(2.,S.Size);
                    }
                    P=Ground(P);
                    if(V::Dist2D(P,Target)>TargetRadius+21.||P.Z<0.)continue;
                    double Rank=-V::Dist2D(P,A.P)*.23+Roll(0,83)+Step(1.,27.,P.Z)*9.;
                    if(Rank>Interest){Pick=P;Interest=Rank;}
                }
                A.Goal=Ground(Pick);
            }
            if(A.Stuck>2.45&&!InRide)
            {
                // Contact with the wall we are escaping is expected. Score
                // actual progress of a standing capsule, including sliding
                // along the face, instead of giving every direction zero.
                A.Interest=A.SeekVehicle=A.Crossing=A.Stair=A.Boarding=A.WaitStop=A.WantStop=-1;
                A.Leaving=A.Vault=A.OnStair=false;
                A.Route.Reset();
                A.EdgeAt=A.StairAt=Time+1.84;
                double Grade=-1.e6;
                V Pull=Flat(A.Goal-A.P).GetSafeNormal();
                for(int N=0;N<16;++N)
                {
                    V D=Dir(A.Yaw+N*22.5);
                    V Probe=A.P;
                    for(int M=1;M<=21;++M)
                    {
                        V Old=Probe;
                        Sweep(Probe,D*.42,.343,1.79,A.Wet?.67:.44);
                        Traffic::Separate(*this,Probe,Old,1.79,A.Wet?.67:.44);
                        double H=FMath::Max(-.79,Floor(Probe,Probe.Z+.47,.32));
                        if(H>Probe.Z+.64||V::DistSquared2D(Probe,Old)<.015){Probe=Old;break;}
                        Probe.Z=H;
                    }
                    double Open=V::Dist2D(A.P,Probe);
                    double Quality=Open+(D|Pull)*.47+Hash(Who*567u+uint32(Time*18.)+N)*.41;
                    if(Quality>Grade){Grade=Quality;A.Edge=Open<.54?A.P+D*3.8:Probe;}
                }
                double RescueTime=1.32;
                if(Egress::Plan(*this,A,RescueTime))A.Stuck=0.;
                else A.Stuck=.34;
                A.TacticUntil=A.Decision=Time+RescueTime;
            }
            A.PathAt=0.;
        }
    }
    bool Enemy=A.Enemy>=0&&Agents[A.Enemy].Alive();
    bool Engaged=Enemy&&Time-A.Seen<.42&&HasGear;
    bool Ready=Engaged&&Time>A.React;
    if(A.Tram>=0)
    {
        if(Engaged)
        {
            Aim(A.Known,146.+A.Skill*79.);
            Cmd.Aim=true;
            Cmd.Fire=Ready&&(A.AimVector()|(A.Known-Eye).GetSafeNormal())>.98&&
                V::Dist(Eye,A.Known)<Kit(A.Held().Id).Distance&&Clear(Eye,A.Known);
        }
        else
        {
            Cmd.Reload=A.Held().Id>=0&&A.Energy>0&&A.Held().Charges<Kit(A.Held().Id).Capacity*.62;
            Cmd.Heal=A.HP<71.&&A.Medkits>0&&A.Med<=0.;
        }
        return Cmd;
    }
    if(InRide)
    {
        FVehicle& Unit=Rides[A.Vehicle];
        V Go;
        bool OnRoad=FollowRoad(A,Unit,Cmd,Go,Engaged&&V::DistSquared2D(A.Known,A.P)<82.*82.);
        if(!OnRoad)Go=WayThrough(Who,A.Goal);
        bool Boat=Unit.Kind==EVehicle::Boat,Jet=Unit.Kind==EVehicle::Jet;
        bool Skimmer=Unit.Kind==EVehicle::Ray;
        double Range=V::Dist2D(Unit.P,OnRoad?A.Goal:Go);
        if(Boat&&Height(Go)>.01)
        {
            V Guide=(Go-A.P).GetSafeNormal2D();
            for(int K=0;K<8;++K)
            {
                V D=Dir(AngleTo(Guide)+((K+1)/2)*(K%2?-1:1)*27.);
                if(Height(Unit.P+D*29.)<-.35){Go=Unit.P+D*57.;break;}
            }
        }
        double Error=.0;
        if(!OnRoad)
        {
            Error=R::NormalizeAxis((Jet?AngleTo(Go-Unit.P):SteerTo(Who,Go))-Unit.Yaw);
            Cmd.Right=FMath::Clamp(Error/42.,-1.,1.);
            Cmd.Forward=FMath::Abs(Error)>113.?.25:FMath::Abs(Error)>63.?.46:Range<16.?.33:1.;
            if(!Jet&&A.Crossing>=0)Cmd.Forward=FMath::Clamp(Cmd.Forward,.38,.84);
            Cmd.Run=Range>132.&&FMath::Abs(Error)<18.&&A.Crossing<0;
        }
        if(Jet)
        {
            V Ahead=Unit.P+Dir(Unit.Yaw)*21.;
            double Highest=FMath::Max(Height(Unit.P),Height(Ahead));
            for(int J=1;J<=4;++J)
            {
                V P=Unit.P+Dir(Unit.Yaw)*(J*12.);
                Highest=FMath::Max(Highest,Floor(P,224.,3.8));
            }
            double Clearance=Unit.P.Z-FMath::Max(0.,Highest);
            Cmd.Rise=FMath::Clamp(((Engaged?24.:42.)-Clearance)*.097,-1.,1.);
        }
        if(Skimmer&&HopReady(Unit,Time))
        {
            V Ahead=Unit.P+Dir(Unit.Yaw)*FMath::Clamp(4.21+.41*Unit.Speed,6.,19.);
            double Rise=Floor(Ahead,Unit.P.Z+4.1,1.32)-Unit.P.Z;
            Cmd.Jump=(Rise>.72&&Rise<3.41&&Unit.Speed>9.&&FMath::Abs(Error)<37.)||A.Stuck>.45;
        }
        if(!Jet&&(A.Stuck>.83||(!Boat&&!Skimmer&&Floor(Unit.P,Unit.P.Z+.77)<-.9)))Cmd.Forward=-.71;
        if((A.Stuck>1.95||Radius<52.||Unit.Hull<42.||(Boat&&Time-A.Join>14.&&GoalEdge>63.)||(!Jet&&Range<7.&&A.Crossing<0))&&Time-A.Join>2.)Cmd.Action=true;
        if(!Jet&&(Time-A.ProgressAt>3.74||(!Boat&&!Skimmer&&Unit.P.Z<-.39&&Time-A.ProgressAt>2.))&&Time-A.Join>2.)
        {
            A.Blocked(-2-A.Vehicle,Time+57.);
            Cmd.Action=true;
            A.Stuck=.0;A.ProgressAt=Time;A.Decision=0.;
        }
        Aim(Engaged?A.Known:Go+Z(2.),117.);
        Cmd.Fire=Ready&&Time-A.Join>1.25&&(A.AimVector()|(A.Known-Eye).GetSafeNormal())>.96;
        return Cmd;
    }
    if(A.Interest>=0&&Items.IsValidIndex(A.Interest)&&Items[A.Interest].Active)
    {
        V P=Items[A.Interest].P;
        if((!Need||Time-A.Join>.62-.31*A.Skill)&&V::DistSquared(Eye,P)<3.15*3.15&&Clear(Eye,P+Z(.5)))
            Cmd.Action=true;
    }
    if(A.SeekVehicle>=0&&V::Dist(A.P,Rides[A.SeekVehicle].P)<4.4)Cmd.Action=true;
    V Course;
    const bool Recovering=Time<A.TacticUntil&&V::DistSquared2D(A.P,A.Edge)>.35;
    bool Straight=Recovering;
    const bool BoardingShip=!Recovering&&SeaAccess::Seek(*this,A,Course,Straight,Cmd);
    const bool Transit=!Recovering&&!BoardingShip&&RideTo(A,A.Goal,Course,Straight);
    if(Recovering){Course=A.Edge;Cmd.Action=false;}
    else if(!Transit&&!BoardingShip)Course=WayThrough(Who,A.Goal);
    else if(Transit&&Straight)Cmd.Action=A.WaitStop<0&&V::DistSquared(A.P,Course)<.76*.76;
    if(!Recovering)
    {
        if(Straight||(A.Boarding>=0&&A.RampStep>0)||A.OnStair||A.Leaving)A.Route.Reset();
        else if(Time>A.PathAt)Navigate(Who,Course);
    }
    // Retain a bend until the pilot can actually round the corner. A radius
    // larger than the grid cell used to discard the first sidestep at a door.
    const double Reach=Recovering?.236:.39;
    while(!A.Route.IsEmpty()&&V::DistSquared2D(A.P,A.Route.Last())<Reach*Reach)A.Route.Pop(EAllowShrinking::No);
    V P=A.Route.IsEmpty()?Course:A.Route.Last();
    V Direction=(P-A.P).GetSafeNormal2D();
    if(V::Dist2D(P,A.P)<(Recovering?.141:.29))Direction=V::ZeroVector;
    if(Recovering&&A.Route.Num()>1)Direction*=FMath::Clamp(V::Dist2D(P,A.P)*1.69,.36,1.);
    V LookAt=Engaged?A.Known:Time-A.LastHeard<1.6&&!Need?A.Suspicion+Z(.96):(Eye+Direction*16.);
    if(LookAt!=Eye)Aim(LookAt,Engaged?115.+A.Skill*112.:217.);
    V Axis=Dir(A.Yaw);
    Cmd.Forward=Direction|Axis;
    Cmd.Right=Direction|Side(Axis);
    Cmd.Run=(!Engaged||Escaping)&&A.Boarding<0&&!A.OnStair&&(!Straight||(Recovering&&A.Route.Num()<=1));
    if(A.Wet&&A.Boarding<0)
        for(const auto& L:Ladders)
            if(Parts[L.Part].Active&&V::DistSquared2D(L.Water,A.P)<1.17&&V::Dist2D(Course,L.Deck)<.57)Cmd.Action=true;
    Cmd.Jump=(!A.OnStair&&(!Recovering||A.Route.IsEmpty())&&A.Stuck>.42&&Time-A.StepAt>1.05&&(!A.Wet||A.Stuck>1.12));
    if(A.Leaving&&A.Vault&&A.Standing&&Time-A.StepAt>.92)
    {
        V NearEdge=A.P;
        if(Sweep(NearEdge,Direction*1.72,.38,1.71,.42))Cmd.Jump=true;
    }
    if(Cmd.Jump)A.StepAt=Time;
    Cmd.JumpHeld=!A.OnStair&&(A.Stuck>.42||(A.Leaving&&A.Vault));
    if(A.Medkits>0&&A.HP<62.&&Time-A.LastHit>1.8&&(!Engaged||A.HP<25.)&&!Escaping)Cmd.Heal=true;
    Cmd.Crouch=Engaged&&A.Style==1&&Time-A.LastHit<1.4&&!Escaping;
    if(!A.Wet&&A.Standing&&A.Tram<0&&Overhead(A.P,.35)<A.P.Z+2.03)
    {
        Cmd.Crouch=true;Cmd.Run=Cmd.Jump=Cmd.JumpHeld=false;
    }
    if(Enemy&&Time-A.LastSwitch>2.1&&A.Gear[1-A.Slot].Id>=0&&A.Med<=0.)
    {
        double Range=V::Distance(A.Known,A.P);
        auto Grade=[&](const FGear& G)
        {
            if(G.Charges<=0&&A.Energy<=0)return -5.;
            double RangeValue=G.Id==1?1.39-Step(9.,32.,Range)*1.27:
                G.Id==2?.4+Step(18.,68.,Range):G.Id==3?Step(8.,18.,Range)*Step(151.,63.,Range)*1.22:
                G.Id==4?1.18-Step(27.,62.,Range):1.-.53*Step(60.,159.,Range);
            return RangeValue+.14*G.Level-(G.Charges==0?.33:0.);
        };
        if(Grade(A.Gear[1-A.Slot])>Grade(A.Held())+.15)
        {
            Cmd.Swap=1-A.Slot;A.LastSwitch=Time;
        }
    }
    if(Ready&&A.Med<=0.)
    {
        double Dot=A.AimVector()|(A.Known-Eye).GetSafeNormal();
        double D=V::Distance(A.Known,A.P);
        bool Pulse=FMath::Fmod(Time+Who*.47,1.39)<.73+A.Skill*.41;
        Cmd.Fire=Dot>.975&&D<Kit(A.Held().Id).Distance&&Pulse;
        Cmd.Aim=true;
        if(A.Held().Id==3&&D<7.7)Cmd.Fire=false;
        if(D<22.&&A.Boost<=0.&&A.Skill>.6&&Dot>.972&&Time-A.React>.78)Cmd.Ability=true;
        if(A.Held().Charges<1&&A.Energy==0&&A.Gear[1-A.Slot].Id>=0)Cmd.Swap=1-A.Slot;
    }
    if(!Engaged&&A.Held().Id!=-1&&A.Held().Charges<Kit(A.Held().Id).Capacity*.48&&A.Energy>0)Cmd.Reload=true;
    return Cmd;
}
}
