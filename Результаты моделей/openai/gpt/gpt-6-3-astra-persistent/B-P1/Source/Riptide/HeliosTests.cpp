#include "TideWorld.h"
#include "HeliosAccess.h"
#include "Tuning.h"

namespace Tide
{
void FMatch::TestHelios(int& Passed,int& Failed)
{
    auto& H=Helios;
    auto& A=Player();
    auto Expect=[&](bool Ok,const TCHAR* Caption)
    {
        if(Ok){++Passed;return;}
        ++Failed;
        UE_LOG(LogTemp,Display,TEXT("CHECK FAILED carrier %d / %s / position %s / %.1f sec"),Seed,Caption,*H.OnBoard(A.P).ToString(),Time);
    };
    Expect(H.Valid(),TEXT("channel surveyed"));
    if(!H.Valid())return;
    Expect(H.LocalBoxes.Num()>208&&H.Ramps.Num()==2&&H.Passages.Num()==7,TEXT("complete authored geometry"));
    Expect(Rides.IsValidIndex(H.Kite)&&Rides.IsValidIndex(H.Ray),TEXT("both berths"));
    const auto& Ship=Parts[H.Body];
    auto& Kite=Rides[H.Kite];
    auto& Ray=Rides[H.Ray];
    const V KiteP=H.OnBoard(Kite.P),RayP=H.OnBoard(Ray.P);
    for(auto& Pilot:Agents)Pilot.State=EState::Out;
    auto Pose=[&](V Point,V Face)
    {
        A=FPilot{};A.State=EState::Ground;A.P=H.World(Point);A.Standing=true;
        A.Yaw=R::NormalizeAxis(H.Bearing+AngleTo(Face));A.Wet=Point.Z<-.65;A.Join=Time;
        A.Eye=A.Wet?1.07:1.6;A.Shield=70.;A.Goal=H.World(V(5.2,.0,5.6));
    };
    auto Advance=[&](double StepSize=1./60.)
    {
        Time+=StepSize;Real=Time;Dt=StepSize;AdvanceHelios();
    };
    auto WalkTo=[&](V LocalGoal,double Limit)
    {
        for(int I=0;I<int(Limit*60.);++I)
        {
            Advance();
            V To=H.World(LocalGoal)-A.P;
            A.Yaw=AngleTo(To);
            FInput Cmd;Cmd.Forward=1.;
            Walk(0,Cmd);
            if(To.SizeSquared2D()<.22*.22&&FMath::Abs(LocalGoal.Z-H.OnBoard(A.P).Z)<.42)return true;
        }
        return false;
    };
    Time=H.Start+6.6;Advance();
    bool Carried=true,Kept=true,ParkedKite=true,ParkedRay=true,ClearRoute=true;
    const V Stay(1.69,-.32,5.6);
    Pose(Stay,V::ForwardVector);
    int Item=Items.Num()-1;
    const V LocalItem=H.OnBoard(Items[Item].P);
    double StartYaw=R::NormalizeAxis(A.Yaw-H.Bearing);
    for(int I=0;I<308;++I)
    {
        Advance();
        MoveRide(H.Kite);MoveRide(H.Ray);Walk(0,FInput{});
        Carried&=V::Distance(H.OnBoard(A.P),Stay)<.023&&FMath::Abs(R::NormalizeAxis(A.Yaw-H.Bearing-StartYaw))<.003;
        Kept&=V::Distance(H.OnBoard(Items[Item].P),LocalItem)<.001;
        ParkedKite&=V::Distance(H.OnBoard(Kite.P),KiteP)<.032;
        ParkedRay&=V::Dist2D(H.OnBoard(Ray.P),RayP)<.036;
        ClearRoute&=FMath::Abs(Floor(H.World(Stay),H.At.Z+6.,.12)-H.At.Z-5.6)<.003;
    }
    Expect(Carried,TEXT("passenger tracks moving deck"));
    Expect(Kept,TEXT("equipment tracks moving deck"));
    Expect(ParkedKite,TEXT("KITE tracks moving deck"));
    Expect(ParkedRay,TEXT("RAY tracks moving deck"));
    if(!Carried||!Kept||!ParkedKite||!ParkedRay)
        UE_LOG(LogTemp,Display,TEXT("HELIOS shift yaw %.5f, last %s to %s, kite %s, ray %s"),R::NormalizeAxis(A.Yaw-H.Bearing-StartYaw),*LocalItem.ToString(),*H.OnBoard(Items[Item].P).ToString(),*H.OnBoard(Kite.P).ToString(),*H.OnBoard(Ray.P).ToString());
    Expect(ClearRoute,TEXT("continuous floor queries"));
    for(int SideId=0;SideId<2;++SideId)
    {
        const auto& Ramp=H.Ramps[SideId];
        double Sign=SideId?1.:-1.;
        Pose(V(-49.12,19.86*Sign,-.74),V(.0,-Sign,.0));
        A.Eye=1.07;
        FindPrompt();
        Expect(SeaAccess::Slip(*this,A)==SideId&&Prompt==TEXT("BOARD HELIOS"),TEXT("stern rail prompt"));
        bool Grabbed=false;
        for(int J=0;J<78;++J)
        {
            Advance();
            FInput Cmd;Cmd.Action=!J;
            if(SeaAccess::Catch(*this,A,Cmd,0))Grabbed=true;
            if(!A.Wet&&A.Rail<0)break;
        }
        Expect(Grabbed&&A.Standing&&!A.Wet&&A.Rail<0&&V::Dist(H.OnBoard(A.P),Ramp[0])<.52,TEXT("grab moving rail from sea"));
        Expect(WalkTo(Ramp[1],5.3)&&WalkTo(Ramp[2],1.3),TEXT("walk stair from water"));
        const auto& Passage=H.Passages[SideId];
        bool Climb=true;
        for(int J=1;J<Passage.Num()&&Climb;++J)
            Climb=WalkTo(Passage[J],V::Distance(Passage[J-1],Passage[J])*.244+1.);
        Expect(Climb&&H.OnBoard(A.P).Z>11.,TEXT("walk to wheelhouse"));
        V From=Passage.Last();
        for(int J=Passage.Num()-2;J>=0&&Climb;--J)
        {
            Climb=WalkTo(Passage[J],V::Distance(From,Passage[J])*.26+1.);From=Passage[J];
        }
        Expect(Climb&&H.OnBoard(A.P).Z<5.89,TEXT("return via exterior catwalk"));
    }
    Pose(H.Passages[2][0],V::ForwardVector);
    Expect(WalkTo(H.Passages[2][1],12.3),TEXT("through the hangar"));
    Pose(H.Passages[3][0],V::RightVector);
    Expect(WalkTo(H.Passages[3][1],6.9),TEXT("cross the full beam"));
    int Supply=Items.Num()-18+3;
    V Socket=H.OnBoard(Items[Supply].P);
    Pose(V(Socket.X-.89,Socket.Y,11.36),V::ForwardVector);
    A.Pitch=-49.;
    FindPrompt();Take(0,Supply);
    Expect(!Items[Supply].Active&&A.Held().Id!=-1&&A.Caches==1,TEXT("open moving supply case"));

    auto Depart=[&](int UnitId,bool Jet)
    {
        auto& Unit=Rides[UnitId];
        V LocalP=H.OnBoard(Unit.P);
        Pose(LocalP+V(.0,Jet?2.16:-2.27,.0),V(.0,Jet?-1.:1.,.0));
        Board(0,UnitId);
        if(A.Vehicle!=UnitId)return false;
        int N=Jet?124:172;
        for(int I=0;I<N;++I)
        {
            Advance();
            FInput DriveCmd;DriveCmd.Forward=1.;DriveCmd.Rise=Jet?1.:.0;
            Drive(0,DriveCmd);MoveRide(UnitId);
        }
        V Last=H.OnBoard(Unit.P);
        bool ClearDeparture=Jet?Last.Z>27.&&Last.X< -49.:Last.X< -64.&&Last.Z<1.6&&Unit.Speed>17.;
        Exit(0);
        return ClearDeparture&&Unit.Active&&Unit.Hull>MaxHull(Unit.Kind)-.1;
    };
    Expect(Depart(H.Kite,true),TEXT("Kite takes off astern"));
    Expect(Depart(H.Ray,false),TEXT("Ray rolls off the flight deck"));
    bool SeaPath=true,BoxGrid=true;
    const double Remaining=FMath::Max(.0,H.End()-Time);
    for(int I=0;I<92;++I)
    {
        Advance(Remaining/92.+.001);
        for(double X:{-46.,-20.,.0,22.,49.})for(double Y:{-13.,.0,13.})
            SeaPath&=Height(H.World(V(X,Y,.0)))<-3.18;
        int Slot=int(NoiseBits(uint32(I)+Seed)%Ship.Shapes.Num()),Id=Ship.Shapes[Slot];
        TArray<int32> Close;Collect(Boxes[Id].Center,.1,Close);BoxGrid&=Close.Contains(Id);
        BoxGrid&=V::Distance(H.OnBoard(Boxes[Id].Center),H.LocalBoxes[Slot].Center)<.001;
    }
    Expect(SeaPath&&H.Speed<.15,TEXT("channel to final mooring"));
    Expect(BoxGrid,TEXT("moving shape reindex"));
    const auto& Channel=H.Passages[6];
    int BoatId=Rides.AddDefaulted();
    auto& Boat=Rides[BoatId];Boat.P=H.World(Channel[0]);Boat.Yaw=H.Bearing;
    Boat.Kind=EVehicle::Boat;Boat.Hull=MaxHull(Boat.Kind);
    Pose(Channel[0]+V(.0,-1.,.0),V::RightVector);
    Board(0,BoatId);
    bool Seated=A.Vehicle==BoatId;
    for(int J=0;Seated&&J<465&&H.OnBoard(Boat.P).X<Channel[1].X;++J)
    {
        Advance();
        FInput Cmd;Cmd.Forward=1.;Drive(0,Cmd);MoveRide(BoatId);
    }
    Expect(Seated&&H.OnBoard(Boat.P).X>=Channel[1].X-.05&&Boat.Hull>=MaxHull(Boat.Kind)-.1,TEXT("Manta passes between hulls"));
}
}
