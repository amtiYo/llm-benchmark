#include "TideWorld.h"
#include "Tuning.h"
#include "Footprint.h"

namespace Tide
{
void FMatch::TestRay(int& Passed,int& Failed)
{
    auto& A=Player();
    auto Check=[&](bool OK,const TCHAR* Caption)
    {
        if(OK){++Passed;return;}
        ++Failed;UE_LOG(LogTemp,Display,TEXT("CHECK FAILED %d %s / pilot %s"),Seed,Caption,*A.P.ToString());
    };
    int Installed=0;
    for(const auto& P:Rides)if(P.Kind==EVehicle::Ray&&P.Active)++Installed;
    Check(Installed>=4,TEXT("beach launches"));
    Check(!Scars[4].Shell.IsEmpty(),TEXT("Ray wreck loaded"));
    // Controlled foreshore at the corner of the height field. Exercise both
    // transitions at two step sizes through the actual driver and hull code.
    const V Origin(915.,-1089.,0.);
    TArray<TPair<int32,float>> Restore;
    for(int J=0;J<Cells;++J)for(int I=0;I<Cells;++I)
    {
        V Off=V(I*Cell-SeaExtent,J*Cell-SeaExtent,.0)-Origin;
        if(FMath::Abs(Off.X)>131.||FMath::Abs(Off.Y)>17.)continue;
        Restore.Emplace(J*Stride+I,G(I,J).H);
        G(I,J).H=float(FMath::Clamp(.147*Off.X,-5.17,1.96));
    }
    int Id=Rides.AddDefaulted();
    auto& U=Rides[Id];
    Time+=1.;
    auto FrameStep=[&](FInput Cmd)
    {
        Time+=Dt;Real+=Dt;
        A.Cool=FMath::Max(.0,A.Cool-Dt);
        Drive(0,Cmd);
        MoveRide(Id);
    };
    for(int Hz:{60,120})for(int Sign:{1,-1})
    {
        Dt=1./Hz;
        U=FVehicle{};U.Kind=EVehicle::Ray;U.Hull=MaxHull(U.Kind);
        U.P=Origin+V(-Sign*39.,.0,Sign>0?.06:2.021);U.Yaw=Sign>0?.0:180.;
        A=FPilot{};A.State=EState::Ground;A.P=U.P+V(.0,2.77,.0);A.Yaw=-90.;
        Board(0,Id);
        Check(A.Vehicle==Id&&U.Driver==0,TEXT("board hovercraft"));
        FInput Cmd;Cmd.Forward=1.;
        for(int J=0;J<int(2.94*Hz);++J)FrameStep(Cmd);
        double Distance=(U.P.X-Origin.X)*Sign;
        Check(Distance>20.&&U.Speed>21.&&(Sign>0?U.P.Z>1.92:U.P.Z<.53),
            Sign>0?TEXT("Ray water to beach"):TEXT("Ray sand to water"));
        Cmd.Jump=true;FrameStep(Cmd);
        Check(U.Boost<.71&&!HopReady(U,Time)&&U.Vel.Z>8.,TEXT("hop takes reserve"));
        double First=U.HopAt,Peak=.0;
        Cmd.Jump=false;Cmd.Forward=0.;Cmd.Crouch=true;
        for(int J=0;J<int(1.48*Hz);++J)
        {
            Cmd.Jump=J==Hz/2;
            FrameStep(Cmd);
            Peak=FMath::Max(Peak,U.P.Z-FMath::Max(.0,Height(U.P)));
        }
        Check(First==U.HopAt&&Peak>2.54&&Peak<4.2,TEXT("only one mid-air hop impulse"));
        Check(U.TouchAt>First&&U.Airborne<.06&&U.Bound>-.4,TEXT("cushion touchdown"));
        Cmd.Crouch=false;Cmd.Right=1.;Cmd.Forward=.72;Cmd.Run=true;
        double Energy=U.Boost;
        for(int J=0;J<int(.61*Hz);++J)FrameStep(Cmd);
        Check(U.Steer>.76&&U.Boost<Energy&&U.Drift<-.3,TEXT("differential thrust and slide"));
        Cmd.Fire=true;Look.P=A.P+Z(1.7);Look.Angles=R(0,A.Yaw,0);
        FrameStep(Cmd);
        Check(A.Shots==1,TEXT("Ray emitter"));
        Exit(0);
        Check(A.Vehicle<0&&!Traffic::Occupied(Rides,A.P,1.79),TEXT("land beside skirt"));
    }
    if(!Scars[4].Shell.IsEmpty())
    {
        Debris.Reset();
        U=FVehicle{};U.Kind=EVehicle::Ray;U.P=Origin-V(61.,0.,-.07);
        U.Hull=.5;A.P=Origin;
        HitVehicle(Id,-1,789.,U.P);
        for(int J=0;J<132;++J){Dt=1./60.;Time+=Dt;UpdateDebris();}
        Check(!Debris.IsEmpty()&&Debris[0].Body&&Debris[0].Splash&&Debris[0].P.Z>-.99,TEXT("Ray broken cushion takes on water"));
        for(int J=0;J<555;++J){Time+=Dt;UpdateDebris();}
        Check(Debris.IsEmpty()||Debris[0].P.Z< -2.35,TEXT("Ray sinks after flotation fails"));
        Debris.Reset();
    }
    for(const auto& Original:Restore)Grid[Original.Key].H=Original.Value;
    Rides.Pop(EAllowShrinking::No);Dt=1./60.;
}
}
