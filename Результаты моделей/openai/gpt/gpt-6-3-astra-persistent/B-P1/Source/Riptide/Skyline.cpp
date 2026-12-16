#include "TideWorld.h"
#include "SkylinePoses.h"
#include "Math/RotationMatrix.h"

namespace Tide
{
namespace
{
SkylinePoses::FState CabinState(const FGondola& Car,bool Passenger=false)
{
    SkylinePoses::FState S;
    S.Slope=Car.Slope;S.Travel=Car.Distance;S.Speed=Car.Speed;S.Open=Car.Open;
    S.Pitch=Car.Pitch;S.Roll=Car.Roll;S.Progress=Car.Fraction;
    S.Passenger=Passenger;S.Glass=true;
    return S;
}
}
V FCableWay::Landing(int StopIndex,int SideSeat)const
{
    V In=StopIndex==0?Axis:-Axis;
    return Pier[StopIndex]+Rot(SkylinePoses::Board(SideSeat>0,SideSeat!=0),In);
}

V FCableWay::Cable(double Along,int Lane)const
{
    // Match the straight terminal guides over the first ten metres and
    // ease into the main span through a curved transition on either end.
    constexpr double Heel=10.,Arc=15.;
    double Distance=Length-2.*Heel;
    double X=FMath::Clamp(Along-Heel,0.,Distance);
    auto Curve=[](double P){return P<Arc?.5*P*P/Arc:P-Arc*.5;};
    double U=(X<Distance*.5?Curve(X):Distance-Arc-Curve(Distance-X))/(Distance-Arc);
    V P=Pier[0]+Axis*Along+Rot(SkylinePoses::Cable(Lane==0),Axis);
    P.Z+=(Pier[1].Z-Pier[0].Z)*U-4.*Sag*U*(1.-U);
    return P;
}
void FCableWay::Advance(double Clock)
{
    double Phase=FMath::Fmod(Clock+Offset,Cycle());
    bool Return=Phase>=Duration+Dwell;
    double U=Phase-(Return?Duration+Dwell:0.);
    double Ride=FMath::Clamp(U-Dwell,0.,Duration);
    double ToEnd=Duration-Ride;
    auto Travelled=[](double T0)
    {
        double V0=FMath::Min(1.,T0/Accel);
        return Cruise*(T0<Accel?Accel*(V0*V0*V0-.5*V0*V0*V0*V0):T0-.5*Accel);
    };
    double Along=Ride<Duration*.5?Travelled(Ride):Length-Travelled(ToEnd);
    double Velocity=Cruise*Step(.0,Accel,FMath::Min(Ride,ToEnd));
    double Door=Step(.09,.89,U)*Step(Dwell-.09,Dwell-.82,U);
    Remaining=U<Dwell?Dwell-U:Duration+Dwell-U;
    for(int Lane=0;Lane<2;++Lane)
    {
        auto& Unit=Car[Lane];
        int Origin=(Lane==0)!=Return?0:1;
        double Sign=Origin?-1.:1.;
        Unit.Distance=Origin?Length-Along:Along;
        Unit.Fraction=Unit.Distance/Length;
        Unit.Speed=Sign*Velocity;Unit.At=Ride<=0.?Origin:-1;
        Unit.Open=Door;
        double Weight=Step(6.,19.,FMath::Min(Along,Length-Along));
        double Wind=Clock*1.47+Lane*17.;
        double Swing=FMath::Sin(2.84*Ride)*FMath::Exp(-Ride*.42);
        Swing+=2.52*FMath::Sin(1.48*ToEnd)*Step(5.,.26,ToEnd);
        Unit.Pitch=(FMath::Sin(Wind)*.54+Swing*Sign*1.65)*Weight;
        Unit.Roll=(FMath::Cos(Wind*.73)*1.16+FMath::Sin(Wind*.488)*.73)*Weight;
        V At=Cable(Unit.Distance,Lane);
        V Tangent=(Cable(Unit.Distance+.61,Lane)-Cable(Unit.Distance-.61,Lane)).GetSafeNormal();
        Unit.Slope=Tangent.Rotation().Pitch;
        Unit.Velocity=Tangent*(Unit.Speed/FMath::Max(.2,Tangent.Size2D()));
        Unit.Mount=T(R(0.,AngleTo(Axis),0.),At);
        Unit.Body=SkylinePoses::Cabin(CabinState(Unit))*Unit.Mount;
    }
}

void FMatch::BuildCables(FCableWay& Line)
{
    if(SkipDraw)return;
    Line.Wires=Surface(Material(TEXT("M_Shell")),true);
    FMesh Rope;
    constexpr int Sides=6;
    int Count=FMath::CeilToInt(Line.Length/3.15);
    Rope.Reserve(2*(Count+1)*(Sides+1));
    for(int Lane=0;Lane<2;++Lane)
    {
        for(int I=0;I<=Count;++I)
        {
            double S=Line.Length*I/Count;
            V At=Line.Cable(S,Lane);
            V Tangent=(Line.Cable(S+.2,Lane)-Line.Cable(S-.2,Lane)).GetSafeNormal();
            V Right=Side(Line.Axis),Up=Tangent^Right;
            for(int J=0;J<=Sides;++J)
            {
                double A=2.*UE_DOUBLE_PI*J/Sides;
                V N=Right*FMath::Cos(A)+Up*FMath::Sin(A);
                int Index=Rope.Add(At+N*.046,N,V2(S*.86,J*.047),RGB(0x41494b),V2(.53,.71));
                if(I&&J)Rope.Quad(Index-Sides-2,Index-Sides-1,Index,Index-1);
            }
        }
    }
    Rope.Submit(Line.Wires);
}
void FMatch::DrawTransit()
{
    for(const auto& Line:Cables)
    {
        if(!Line.Working)continue;
        for(int I=0;I<2;++I)
        {
            auto& Unit=Line.Car[I];
            const bool Aboard=Unit.Passenger==Focus;
            if(Aboard||V::DistSquared(Unit.Body.GetLocation(),Look.P)<915.*915.)
            {
                auto State=CabinState(Unit,Aboard);
                SkylinePoses::Draw(State,[&](const TCHAR* Name,const T& Pose){Show(Name,Pose*Unit.Mount);});
            }
            if(V::DistSquared(Line.Pier[I],Look.P)>438.*438.)continue;
            T Base(R(.0,AngleTo(Line.Axis)+I*180.,.0),Line.Pier[I]);
            SkylinePoses::Terminal(Line.Car[0].Distance,[&](const TCHAR* Name,const T& Pose){Show(Name,Pose*Base);});
        }
    }
}

bool FMatch::ReserveClearance(V Point,double Radius0,double Height0)const
{
    for(const auto& Line:Cables)
    {
        V D=Local(Point-Line.Pier[0],Line.Axis);
        if(D.X< -Radius0||D.X>Line.Length+Radius0||FMath::Abs(D.Y)>5.11+Radius0)continue;
        if(Line.Cable(D.X,0).Z-8.1<Point.Z+Height0)return true;
    }
    return false;
}

void FMatch::TransitPrompt()
{
    auto& A=Player();
    NextStop=-1;
    if(A.Tram>=0)
    {
        const auto& Line=Cables[A.Tram/2];
        int To=1-A.Origin;
        const auto& Car=Line.Car[A.Tram%2];
        Prompt=Car.At>=0?TEXT("STEP OFF"):TEXT("JUMP OUT");
        SubPrompt=FString::Printf(TEXT("SKYLINE  /  %s  /  %d KM/H"),*Line.Stop[To],FMath::RoundToInt32(FMath::Abs(Car.Speed)*3.6));
        return;
    }
    if(A.State!=EState::Ground||A.Wet||A.Ladder>=0)return;
    for(int I=0;I<Cables.Num();++I)
    {
        const auto& Line=Cables[I];
        if(!Line.Working)continue;
        V F=Line.Axis;
        for(int End=0;End<2;++End)
        {
            V Offset=Local(A.P-Line.Landing(End),F);
            if(FMath::Abs(Offset.X)>3.96||FMath::Abs(Offset.Y)>6.61||FMath::Abs(Offset.Z)>.85)continue;
            int Id=2*I+End;
            if(NextItem>=0&&Id!=A.WaitStop&&V::Dist(A.Eyes(),Items[NextItem].P)<2.57)continue;
            NextStop=Id;NextRide=NextItem=-1;
            int Lane=Line.OpenCar(End);
            bool Here=Lane>=0&&Line.Car[Lane].Passenger<0;
            Prompt=Here?TEXT("RIDE SKYLINE"):A.WaitStop==Id?TEXT("CANCEL BOARDING"):TEXT("QUEUE FOR SKYLINE");
            SubPrompt=FString::Printf(TEXT("TO %s  /  %s %d S"),*Line.Stop[1-End],
                Here?TEXT("LEAVES IN"):TEXT("ARRIVES IN"),FMath::CeilToInt32(Line.Remaining));
            return;
        }
    }
}
void FMatch::BoardTransit(int32 Who,int32 StopId)
{
    if(StopId<0||!Cables.IsValidIndex(StopId/2))return;
    auto& A=Agents[Who];
    auto& Line=Cables[StopId/2];
    int End=StopId%2;
    if(!Line.Working||A.Vehicle>=0||A.Tram>=0||A.State!=EState::Ground)return;
    V Offset=Local(A.P-Line.Landing(End),Line.Axis);
    if(FMath::Abs(Offset.X)>4.12||FMath::Abs(Offset.Y)>6.61||FMath::Abs(Offset.Z)>.96)return;
    int Car=Line.OpenCar(End);
    if(Car<0||Line.Car[Car].Passenger>=0)
    {
        A.WaitStop=A.WaitStop==StopId?-1:StopId;
        if(!Who)Sound(TEXT("mark"),A.P,.63,A.WaitStop==-1?.81:1.04,true);
        return;
    }
    auto& Cab=Line.Car[Car];
    Cab.Passenger=Who;
    A.Tram=2*(StopId/2)+Car;A.Origin=End;A.WaitStop=A.WantStop=-1;
    A.P=Cab.Body.GetTranslation();A.Slide=0.;A.Velocity=V::ZeroVector;
    A.Eye=1.57;A.Yaw=R::NormalizeAxis(AngleTo(Line.Axis)+180.*End);
    A.Pitch=-5.;A.Standing=true;A.Sprinting=false;A.Interest=A.SeekVehicle=-1;
    A.Route.Reset();A.PathAt=0.;A.Stair=A.Boarding=A.Crossing=-1;
    A.OnStair=A.Leaving=false;
    A.Join=Time;A.Med=0.;
    if(Who==0)
    {
        Look.PrevHeight=A.P.Z;Look.FloorOffset=0.;Look.Land=.23;
        Tell(TEXT("SKYLINE"),TEXT("Bound for ")+Line.Stop[1-End],2.42);
    }
    Sound(TEXT("board"),A.P,.87,1.08,Who==0);
}
void FMatch::LeaveTransit(int32 Who,bool Eject)
{
    auto& A=Agents[Who];
    if(A.Tram<0)return;
    auto& Line=Cables[A.Tram/2];
    auto& Cab=Line.Car[A.Tram%2];
    Cab.Passenger=-1;
    bool Disembark=!Eject&&Cab.At>=0;
    A.WaitStop=A.WantStop=A.Tram=-1;A.Foot=0.;A.Velocity=V::ZeroVector;
    A.State=EState::Ground;A.Eye=1.61;A.Standing=Disembark;A.AirTime=0.;
    A.PathAt=A.Think=A.Decision=0.;A.Stuck=0.;A.Join=Time;A.TransitAfter=Time+12.;
    if(Disembark)
    {
        A.P=Line.Landing(Cab.At);
        A.Yaw=R::NormalizeAxis(AngleTo(Line.Axis)+(Cab.At==0?180.:0.));
        A.Pitch=-7.;
        A.Velocity=Dir(A.Yaw)*1.78;
        if(!Who)Tell(Line.Stop[Cab.At],TEXT("Skyline terminal"),2.1);
        Sound(TEXT("equip"),A.P,.68,1.29,!Who);
    }
    else
    {
        V SideStep=Side(Line.Axis)*((A.AimVector()|Side(Line.Axis))>0.?1.:-1.);
        V Out=A.P+SideStep*2.08;
        if(Clear(A.Eyes(),Out+Z(1.42)))A.P=Out;
        double H=FMath::Max(0.,Floor(A.P,A.P.Z+.79,.51));
        A.Velocity=Flat(Cab.Velocity)*.55+SideStep*3.47+Z(1.14);
        if(A.P.Z-H>6.36&&A.Alive()&&A.HP>0.)
        {
            A.State=EState::Chute;A.Chute=1.;A.Launch=Time-3.1;
            Sound(TEXT("canopy"),A.P,.84,1.,!Who);
        }
    }
    A.ProgressAt=Time;A.Progress=A.P;
    if(!Who){NextStop=-1;Prompt.Reset();SubPrompt.Reset();Look.PrevHeight=A.P.Z;Look.FloorOffset=0.;Look.Land=.47;}
}

void FMatch::UpdateTransit()
{
    for(int I=0;I<Cables.Num();++I)
    {
        auto& Line=Cables[I];
        if(!Line.Working)continue;
        if(!Parts[Line.Part[0]].Active||!Parts[Line.Part[1]].Active)
        {
            Line.Working=false;
            if(Line.Wires)Line.Wires->SetVisibility(false);
            for(auto& Car:Line.Car)
            {
                if(Car.Passenger>=0)LeaveTransit(Car.Passenger,true);
                Burst(Car.Body.GetLocation()+Z(1.37),RGB(0x89d7fe),4,2.38);
            }
            for(auto& Pilot:Agents)
                if(Pilot.WaitStop>=0&&Pilot.WaitStop/2==I)Pilot.WaitStop=-1;
            continue;
        }
        bool Docking=Line.Car[0].At<0;
        Line.Advance(Time);
        if(Docking&&Line.Car[0].At>=0)
        {
            for(int Stop=0;Stop<2;++Stop)Sound(TEXT("sky_chime"),Line.Landing(Stop),.77,1.);
        }
        for(int Who=0;Who<Agents.Num();++Who)
        {
            auto& A=Agents[Who];
            if(A.WaitStop<0||A.WaitStop/2!=I)continue;
            int End=A.WaitStop%2;
            V D=Local(A.P-Line.Landing(End),Line.Axis);
            if(!A.Alive()||A.Vehicle>=0||A.Tram>=0||FMath::Abs(D.X)>4.12||FMath::Abs(D.Y)>6.61||FMath::Abs(D.Z)>.96)
                A.WaitStop=-1;
            else
            {
                int Slot=Line.OpenCar(End);
                if(Slot>=0&&Line.Car[Slot].Passenger<0&&Line.Remaining>1.31)BoardTransit(Who,A.WaitStop);
            }
        }
    }
}

void FMatch::TravelTransit(int32 Who,const FInput& Command)
{
    auto& A=Agents[Who];
    const auto& Line=Cables[A.Tram/2];
    auto& Car=Line.Car[A.Tram%2];
    V Old=A.P;
    A.P=Car.Body.GetLocation();A.Velocity=Car.Velocity;
    A.Travel+=V::Distance(Old,A.P);
    bool Arrival=Car.At>=0&&Car.At!=A.Origin&&Car.Open>.76;
    if(Arrival||((Command.Jump||Command.Action)&&Time-A.Join>.39))
    {
        LeaveTransit(Who,Car.At<0);
        return;
    }
    ProcessGear(Who,Command);
}

bool FMatch::RideTo(FPilot& A,V Goal,V& Next,bool& Straight)
{
    Straight=false;
    if(A.Tram>=0||A.Vehicle>=0||A.State!=EState::Ground||A.Wet||A.Stair>=0||A.Boarding>=0)
    {
        A.WaitStop=A.WantStop=-1;return false;
    }
    auto Cancel=[&](double Delay)
    {
        A.WaitStop=A.WantStop=-1;
        A.TransitAfter=Time+Delay;
        A.PathAt=0.;A.Route.Reset();
        return false;
    };
    if(A.WantStop<0)
    {
        if(Time<A.TransitAfter||Radius<77.||A.Enemy>=0||A.SeekVehicle>=0)return false;
        A.TransitAfter=Time+.73;
        double Direct=V::Dist2D(A.P,Goal);
        if(Direct<191.||A.Interest>=0)return false;
        double Best=41.;
        for(int I=0;I<Cables.Num();++I)
        {
            const auto& Line=Cables[I];
            if(!Line.Working)continue;
            for(int End=0;End<2;++End)
            {
                V Far=Line.Pier[1-End];
                if(V::Dist2D(Far,Target)>TargetRadius+76.)continue;
                double Walk=V::Dist2D(A.P,Line.Pier[End]);
                if(Walk>123.||FMath::Abs(A.P.Z-Line.Pier[End].Z)>36.)continue;
                double Feet=Walk/7.23+1.93;
                double Once=Line.Duration+Line.Dwell;
                double Delay=FMath::Fmod(Time+Line.Offset+Feet,Once);
                double Wait=Delay<Line.Dwell-.95?.0:Once-Delay;
                double TripCost=(Feet+Wait+Line.Duration+2.7)*6.41;
                double Gain=Direct-TripCost-V::Dist2D(Goal,Far);
                if(Gain<=Best)continue;
                A.WantStop=I*2+End;Best=Gain;
            }
        }
        if(A.WantStop<0)return false;
        A.Route.Reset();A.PathAt=0.;A.Stuck=0.;
    }
    const auto& Line=Cables[A.WantStop/2];
    int End=A.WantStop%2;
    if(!Line.Working||A.Stuck>2.42||A.Enemy>=0||A.SeekVehicle>=0||A.Interest>=0||V::Dist2D(Line.Pier[1-End],Target)>TargetRadius+115.)
        return Cancel(10.);
    V In=End?-Line.Axis:Line.Axis;
    V At=Local(A.P-Line.Pier[End],In);
    bool AtDeck=FMath::Abs(At.Y)<1.17&&At.Z>2.06&&At.Z<2.87;
    if(AtDeck&&FMath::Abs(At.X)<2.78)
    {
        if(Line.OpenCar(End)<0&&Line.Remaining>7.47)return Cancel(8.);
        Next=A.P;Straight=true;
        A.Stuck=.0;A.ProgressAt=Time;A.Progress=A.P;
        return true;
    }
    if(FMath::Abs(At.Y)<.95&&At.X>-13.7&&At.X<.4&&(At.X<-3.74||AtDeck))
    {
        Next=Line.Landing(End);
        Straight=true;
    }
    else Next=Line.Pier[End]-In*11.82;
    return true;
}
}
