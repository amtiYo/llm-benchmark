#pragma once
#include "TideWorld.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

namespace Tide
{
inline void CheckEgress(FMatch& M)
{
    const int32 First=M.Seed;
    int32 Rounds=1;
    FParse::Value(FCommandLine::Get(),TEXT("TideRounds="),Rounds);
    int32 Total=0,Errors=0;
    double Worst=0.;
    for(int Rnd=0;Rnd<Rounds;++Rnd)
    {
        if(Rnd)M.NewRound(First+Rnd*3517);
        for(auto& Pilot:M.Agents)Pilot.State=EState::Out;
        auto& A=M.Agents[22];
        M.ZoneEnd=.0;M.Radius=47.;M.TargetRadius=2.;M.Dt=1./60.;
        auto Expect=[&](V At,V Destination,const TCHAR* Kind,double Required,double Timeout)
        {
            A=FPilot{};
            M.Time=101.;M.Real=M.Time;
            At.Z=FMath::Max(-.69,M.Floor(At,At.Z+.427,.32));
            A.P=At;A.State=EState::Ground;A.Yaw=AngleTo(Destination-At);A.Gear[0]={0,1,25};
            A.Standing=true;A.Goal=M.Target=Destination;A.Progress=A.LastP=A.P;A.ProgressAt=M.Time;
            M.Center=Flat(Destination);
            int Steps=0;
            while(V::DistSquared2D(At,A.P)<Required*Required&&Steps<int(60.*Timeout))
            {
                M.Time+=M.Dt;M.Real=M.Time;
                auto Cmd=M.Bot(22);
                A.Wish=V(Cmd.Aim?1.:0.,Cmd.Right,Cmd.Forward);
                A.Yaw=R::NormalizeAxis(A.Yaw+Cmd.MouseX);
                A.Pitch=FMath::Clamp(A.Pitch+Cmd.MouseY,-88.,85.);
                M.Walk(22,Cmd);
                ++Steps;
            }
            double Elapsed=Steps/60.;
            Worst=FMath::Max(Worst,Elapsed);
            ++Total;
            if(Elapsed>=Timeout)
            {
                ++Errors;
                UE_LOG(LogTemp,Display,TEXT("CHECK FAILED egress %d / %s / start %s / dest %s / reached %s / %.1fm"),M.Seed,Kind,*At.ToString(),*Destination.ToString(),*A.P.ToString(),V::Dist2D(A.P,At));
            }
        };
        if(M.Seed==70425)
        {
            FVehicle Original=M.Rides[1];
            auto& U=M.Rides[1];
            U.Kind=EVehicle::Rover;U.P=V(-391.28823,-788.57212,2.47);U.Yaw=91.1118;
            for(double Bearing:{38.,70.,116.,.0,170.})
            {
                V Origin(-392.74074,-786.60169,2.47);
                Expect(Origin,Origin+Dir(Bearing)*511.,TEXT("post and parked rover"),4.7,7.4);
            }
            U=Original;
        }
        if(M.Seed==49323)Expect(V(-568.67,3.97,18.87),V(205.31,-156.95,74.19),TEXT("closing wedge"),4.7,7.);
        if(M.Seed==52840)Expect(V(571.70,-106.99,39.92),V(75.9,488.68,38.71),TEXT("rising slope"),4.7,7.);
        if(M.Seed==28221)Expect(V(16.18,-249.86,71.66),V(285.28,-463.84,46.2),TEXT("overhang"),4.7,7.);
        if(M.Seed==73942)Expect(V(517.83,-294.73,28.52),V(-522.,107.,35.),TEXT("clinic corner"),6.,9.);
        if(M.Seed==172418)Expect(V(269.30,650.58,7.41),V(380.,157.69,36.),TEXT("turn on gangway"),9.,9.);
        for(const auto& B:M.Buildings)
        {
            if(B.Name!=TEXT("clinic"))continue;
            V F=Dir(B.Heading);
            for(double Side0:{-1.,1.})
                for(double Yaw:{-37.,42.,146.})
                {
                    V P=B.P+Rot(Side0>0.?V(1.11,6.53,.17):V(-.914,6.52,.17),F);
                    Expect(P,B.P+Dir(B.Heading+Yaw)*120.,TEXT("furniture"),5.,9.);
                }
        }
        for(const auto& Path:M.Gangways)
        {
            if(Path.Num()<3)continue;
            V Away=-Flat(Path[2]).GetSafeNormal();
            V Target=M.Ground(Away*147.);
            Expect(Path[2],Target,TEXT("disembark"),8.,9.);
            if(Path[1].Z>7.)
                Expect(FMath::Lerp(Path[0],Path[1],.76),Target,TEXT("reverse ramp"),9.,9.);
        }
    }
    UE_LOG(LogTemp,Display,TEXT("REPORT escape %d / %d passed, %.2fs max"),Total-Errors,Total,Worst);
    FPlatformMisc::RequestExit(false);
}
}
