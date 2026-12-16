#pragma once
#include "HighwayDriver.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "HAL/PlatformMisc.h"

namespace Tide
{
inline void TestRoadDriving(FMatch& M)
{
    int Rounds=1,TargetRoad=-1;
    FParse::Value(FCommandLine::Get(),TEXT("TideRounds="),Rounds);
    FParse::Value(FCommandLine::Get(),TEXT("TideProbeRoad="),TargetRoad);
    const int First=M.Seed;
    const bool Both=FParse::Param(FCommandLine::Get(),TEXT("TideBoth"));
    const bool Reverse=FParse::Param(FCommandLine::Get(),TEXT("TideReverse"));
    for(int Rnd=0;Rnd<Rounds;++Rnd)
    {
        if(Rnd)M.NewRound(First+Rnd*3517);
        M.Dt=1./60.;
        int Track=0,Passed=0;
        double Distance=.0,Good=.0,Outside=.0,Wild=.0,Seconds=.0,Deviation=.0,PeakRoll=.0;
        for(auto& Pilot:M.Agents)Pilot.State=EState::Out;
        int Ride=M.Rides.AddDefaulted();
        for(int I=0;I<M.Roads.Num();++I)
        {
            const auto& P=M.Roads[I].Points;
            if((TargetRoad>=0&&I!=TargetRoad)||P.Num()<13)continue;
            for(int K=0;K<(Both?2:1);++K)for(int Flip=0;Flip<(Reverse?2:1);++Flip)
            {
                bool Back=Reverse?Flip!=0:(Rnd+I+K)%2!=0;
                FDrivePath Path;
                for(int J=0;J<P.Num();++J)Path.Add(P[Back?P.Num()-J-1:J]);
                if(Path.Length.Last()<40.)continue;
                double End=Path.Length.Last();
                auto& A=M.Agents[0];
                A=FPilot{};A.State=EState::Driving;A.Vehicle=Ride;A.Join=M.Time;
                auto& Unit=M.Rides[Ride];Unit=FVehicle{};
                Unit.Kind=K==0?EVehicle::Rover:EVehicle::Bike;
                Unit.Driver=0;Unit.P=Path.Points[0]+Z(.02);Unit.Hull=375.;
                Unit.Yaw=AngleTo(Path.Points[2]-Unit.P);
                A.P=Unit.P;A.Yaw=Unit.Yaw;
                ++Track;
                Distance+=End;
                Traffic::FGuidance Guide;
                double Prev=.0,Peak=.0,PeakBank=.0,MaximumSpeed=.0;
                int Stalled=0,Ticks=0;
                bool Done=false;
                for(int J=0;J<(4.+End/7.)*60.;++J)
                {
                    FInput Drive;
                    Guide=Traffic::Follow(Unit,Drive,Path);
                    if(Guide.Remaining<1.6&&Guide.Offset<3.01){Done=true;break;}
                    if(Guide.Progress-Prev<.014)++Stalled;
                    else Stalled=0;
                    if(Guide.Offset>8.5||Stalled>113||!Unit.Active||Unit.P.Z<-.47)break;
                    double StepD=FMath::Max(.0,Guide.Progress-Prev);
                    if(Guide.Offset>2.31)Outside+=StepD;
                    if(Guide.Offset>3.44)Wild+=StepD;
                    Good+=StepD;Deviation+=StepD*Guide.Offset;
                    Peak=FMath::Max(Peak,Guide.Offset);
                    Prev=Guide.Progress;
                    PeakBank=FMath::Max(PeakBank,FMath::Abs(Unit.Roll));
                    MaximumSpeed=FMath::Max(MaximumSpeed,Unit.Speed);
                    if(TargetRoad==I&&J%10==0)
                        UE_LOG(LogTemp,Display,TEXT("PURSUE %d %d %d s%.1f err%.2f at %s speed%.1f vmax%.1f steer%.2f grade%.1f bank%.1f"),
                            I,Flip,K,Guide.Progress,Guide.Offset,*Unit.P.ToString(),Unit.Speed,Guide.Limit,Drive.Right,Unit.Pitch,Unit.Roll);
                    ++Ticks;M.Time+=M.Dt;M.Real+=M.Dt;
                    M.Drive(0,Drive);M.MoveRide(Ride);
                }
                PeakRoll=FMath::Max(PeakRoll,PeakBank);
                Seconds+=Ticks*M.Dt;
                if(Done){++Passed;Good+=Guide.Remaining;}
                if(!Done||TargetRoad==I)
                {
                    TArray<int32> Near;
                    M.Collect(Unit.P,2.7,Near);
                    FString Obstacle=TEXT("open");
                    for(int Id:Near)
                    {
                        const auto& B=M.Boxes[Id];
                        if(B.Center.Z+B.Ext.Z<Unit.P.Z+.43||B.Center.Z-B.Ext.Z>Unit.P.Z+1.94)continue;
                        const auto& Part=M.Parts[B.Part];
                        Obstacle=M.Buildings.IsValidIndex(Part.Structure)?M.Buildings[Part.Structure].Name:TEXT("natural");
                        break;
                    }
                    UE_LOG(LogTemp,Display,TEXT("DRIVECHECK %d %d %d %d %d %.1f/%.1f err%.2f peak%.2f bank%.1f speed%.1f %s %s"),
                        M.Seed,I,int(Back),K,int(Done),Guide.Progress,End,Guide.Offset,Peak,PeakBank,MaximumSpeed,*Obstacle,*Unit.P.ToString());
                }
            }
        }
        UE_LOG(LogTemp,Display,TEXT("TRACKSTATS %d %d %d %.2f %.2f %.2f %.2f %.2f %.2f %.3f"),
            M.Seed,Track,Passed,Distance,Good,Outside,Wild,Seconds,Deviation,PeakRoll);
    }
    FPlatformMisc::RequestExit(false);
}
}
