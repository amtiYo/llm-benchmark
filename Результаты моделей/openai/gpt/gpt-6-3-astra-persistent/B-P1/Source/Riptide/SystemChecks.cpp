#include "TideWorld.h"
#include "Tuning.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

namespace Tide
{
// Exercise the shipped movement, trace, pickup and vehicle paths against each
// generated island. No renderer or wall clock required. See Tools/systems.sh.
void FMatch::CheckSystems()
{
    int Rounds=1,Failed=0,Passed=0;
    FParse::Value(FCommandLine::Get(),TEXT("TideRounds="),Rounds);
    const int First=Seed;
    constexpr double StepSize=1./60.;
    for(int Rnd=0;Rnd<Rounds;++Rnd)
    {
        if(Rnd)
        {
            // Simulate the last contraction of the previous island.
            OldCenter=Center=V(-387.,463.,0.);Radius=19.;OldRadius=72.;
            NewRound(First+Rnd*3517);
        }
        auto& A=Player();
        auto Expect=[&](bool Success,const TCHAR* Label)
        {
            if(Success){++Passed;return;}
            ++Failed;
            UE_LOG(LogTemp,Display,TEXT("CHECK FAILED %d %s / pilot %s  H %.2f"),Seed,Label,*A.P.ToString(),Height(A.P));
        };
        auto OnFoot=[&](V P,V Forward)
        {
            if(A.Vehicle>=0)Exit(0);
            A=FPilot{};
            A.State=EState::Ground;A.P=P;
            A.Yaw=AngleTo(Forward);A.Standing=true;
            Dt=StepSize;
            A.Wet=P.Z<-.65;
        };
        auto Advance=[&](FInput Cmd)
        {
            Time+=StepSize;Real+=StepSize;Dt=StepSize;
            Walk(0,Cmd);
        };
        auto PilotRoute=[&](V Goal,V Base,V Axis,const TCHAR* Label)
        {
            A.Goal=Goal;A.Think=Time+44.;A.PathAt=0.;A.Route.Reset();
            for(int J=0;J<1650&&V::Distance(A.P,Goal)>.75;++J)
            {
                if(Rnd==0&&J%60==0&&FParse::Param(FCommandLine::Get(),TEXT("TideRouteLog")))
                    UE_LOG(LogTemp,Display,TEXT("ROUTE %s t=%.1f at %.3f %.3f %.3f stair=%d/%d/%d locked=%d path=%d"),
                        Label,J/60.,Local(A.P-Base,Axis).X,Local(A.P-Base,Axis).Y,A.P.Z-Base.Z,A.Stair,A.StairStep,A.StairEnd,A.OnStair,A.Route.Num());
                auto Cmd=Bot(0);
                A.Yaw=R::NormalizeAxis(A.Yaw+Cmd.MouseX);
                A.Pitch+=Cmd.MouseY;
                Advance(Cmd);
            }
            bool OK=V::Distance(A.P,Goal)<.82;
            if(!OK)UE_LOG(LogTemp,Display,TEXT("CHECK route seed=%d %s from %s to %s stair %d step %d end %d local %d"),
                Seed,Label,*Local(A.P-Base,Axis).ToString(),*Local(Goal-Base,Axis).ToString(),A.Stair,A.StairStep,A.StairEnd,A.Route.Num());
            if(!OK)
            {
                TArray<int32> Near;
                Collect(A.P,1.94,Near);
                for(int Id:Near)
                {
                    const auto& Box=Boxes[Id];
                    const auto& Piece=Parts[Box.Part];
                    if(Box.Center.Z-Box.Ext.Z>A.P.Z+1.91||Box.Center.Z+Box.Ext.Z<A.P.Z-.35)continue;
                    FString Name=Buildings.IsValidIndex(Piece.Structure)?Buildings[Piece.Structure].Name:TEXT("outcrop");
                    UE_LOG(LogTemp,Display,TEXT("CHECK near %s %d box %s ext %s local angle %.1f"),*Name,Id,*Local(Box.Center-Base,Axis).ToString(),*Box.Ext.ToString(),R::NormalizeAxis(AngleTo(Box.Axis)-AngleTo(Axis)));
                }
            }
            Expect(OK,Label);
            return OK;
        };
        auto RideStep=[&](FInput Cmd)
        {
            Time+=StepSize;Real+=StepSize;Dt=StepSize;
            A.Cool=FMath::Max(0.,A.Cool-Dt);
            Drive(0,Cmd);
            if(A.Vehicle>=0)MoveRide(A.Vehicle);
        };
        int StartFailures=Failed;
        {
            double Due[Pilots]={};
            bool Ordered=true;
            for(int J=1;J<Agents.Num();++J)
            {
                const auto& Crew=Agents[J];
                if(Crew.CabinSeat<0||Crew.CabinSeat>=Pilots-1||Due[Crew.CabinSeat]>0.)
                    Ordered=false;
                else Due[Crew.CabinSeat]=Crew.JumpAt;
            }
            for(int J=0;J<Pilots-1;++J)
                if(Due[J]>JumpDeadline||Due[J]<(J?Due[J-1]+.219:1.26))Ordered=false;
            Expect(Ordered,TEXT("cabin run order and aisle spacing"));
        }
        Expect(Center.IsZero()&&OldCenter==Center&&Radius==1250.&&OldRadius==Radius,TEXT("storm origin on rematch"));
        Expect(Sites.Num()>=12,TEXT("populated island"));
        Expect(Gangways.Num()==6,TEXT("Caldera and Eyewall gangways"));
        int Platform=Sites.IndexOfByPredicate([](const FSite& S){return S.Type==10;});
        Expect(Platform>=0,TEXT("weather station site"));
        if(Platform>=0)
        {
            const auto& S=Sites[Platform];
            V Mid=S.Pos-S.Axis*51.;
            bool Bump=Sweep(Mid,S.Axis*102.,1.54,3.2,0.);
            Expect(!Bump&&V::Dist(Mid,S.Pos+S.Axis*51.)<.08,TEXT("boat through station channel"));
        }
        Expect(Ladders.Num()>=4,TEXT("reachable piers"));
        Expect(Bridges.Num()>0,TEXT("bridge route"));
        Expect(Items.Num()>255,TEXT("loot count"));
        // A genuine first input. Unarmed waiting must never advance the storm.
        Automated=false;Armed=false;
        for(int I=1;I<Agents.Num();++I)Agents[I].JumpAt=31.;
        StepGame(StepSize,FInput{});
        Expect(!Armed&&Time==0.&&A.State==EState::Flight,TEXT("ready in cabin"));
        FInput Cmd; Cmd.Jump=true;
        StepGame(StepSize,Cmd);
        Expect(Armed&&A.State==EState::Dive,TEXT("jump starts flight"));
        V ExitP=A.P;
        Cmd.Jump=false;Cmd.Forward=1.;Cmd.Right=.18;
        for(int J=0;J<91;++J)StepGame(StepSize,Cmd);
        Expect(A.P.Z<ExitP.Z-20.&&V::Dist2D(A.P,ExitP)>12.,TEXT("steer in dive"));
        Cmd.Jump=true;StepGame(StepSize,Cmd);
        Expect(A.State==EState::Chute,TEXT("deploy canopy"));
        Cmd.Jump=false;
        for(int J=0;J<44;++J)StepGame(StepSize,Cmd);
        Cmd.Jump=true;StepGame(StepSize,Cmd);
        Expect(A.State==EState::Dive,TEXT("cut high canopy"));
        Cmd.Jump=false;Cmd.Run=true;
        bool Open=false;
        double ReserveH=0.;
        for(int J=0;J<2020&&A.State!=EState::Ground;++J)
        {
            StepGame(StepSize,Cmd);
            if(!Open&&A.State==EState::Chute)ReserveH=A.P.Z;
            Open|=A.State==EState::Chute;
        }
        if(Time>21.59) UE_LOG(LogTemp,Display,TEXT("CHECK long glide %d reserve altitude %.1f touch %.2f sec alt %.2f state=%d"),
            Seed,ReserveH,Time,A.P.Z,int32(A.State));
        if(!Open||A.State!=EState::Ground)UE_LOG(LogTemp,Display,TEXT("CHECK descent seed=%d deployed=%d state=%d time=%.2f"),Seed,int(Open),int(A.State),Time);
        Expect(Open&&A.State==EState::Ground&&A.Alive(),TEXT("reserve and land"));
        Cmd=FInput{};Cmd.Forward=1.;
        for(auto& L:Ladders)
        {
            OnFoot(L.Water,L.Deck-L.Water);
            for(int J=0;J<61;++J)Advance(Cmd);
            Expect(A.P.Z>L.Deck.Z-.12&&V::Dist2D(A.P,L.Deck)<.57,TEXT("climb pier ladder"));
            V Along=(L.Water-L.Deck).GetSafeNormal2D();
            A.P=L.Deck+Along*.26;A.Yaw=AngleTo(Along);A.Pitch=-36.;
            FindPrompt();
            Expect(NextRide>=0&&Rides[NextRide].Kind==EVehicle::Boat,TEXT("boat prompt from dock"));
        }
        for(const auto& House:Buildings)
        {
            const bool Cargo=House.Name==TEXT("citrus");
            if(!Cargo&&House.Name!=TEXT("ferry")&&House.Name!=TEXT("library"))continue;
            const V Axis=Dir(House.Heading);
            const double Width=Cargo?6.62:6.14,DoorY=Cargo?-3.016:-1.419;
            for(int Sign:{1,-1})
            {
                const V From=House.P+Rot(V(-Width*Sign,DoorY,.18),Axis);
                const V To=House.P+Rot(V(Width*Sign,DoorY,.18),Axis);
                OnFoot(From,Axis*Sign);
                for(int J=0;J<227&&((To-A.P)|Axis)*Sign>.08;++J)Advance(Cmd);
                bool Through=V::Dist2D(A.P,To)<.48&&FMath::Abs(A.P.Z-To.Z)<.4;
                if(!Through)UE_LOG(LogTemp,Display,TEXT("CHECK route seed=%d %s %d stopped at %s"),Seed,*House.Name,Sign,*Local(A.P-House.P,Axis).ToString());
                Expect(Through,TEXT("walk civic corridor"));
            }
        }
        for(const auto& Path:Gangways)
        {
            if(Path.Num()<3)continue;
            V Up=(Path[1]-Path[0]).GetSafeNormal2D();
            V From=Path[0]-Up*1.35;From.Z=-.74;
            OnFoot(From,Up);
            for(int J=0;J<495&&((Path[1]-A.P)|Up)>.08;++J)Advance(Cmd);
            Expect(V::Dist2D(A.P,Path[1])<.52&&FMath::Abs(A.P.Z-Path[1].Z)<.32,TEXT("offshore stair head"));
            for(int J=0;J<140&&V::Dist2D(A.P,Path[2])>.09;++J)
            {
                A.Yaw=AngleTo(Path[2]-A.P);Advance(Cmd);
            }
            Expect(V::Dist2D(A.P,Path[2])<.51&&FMath::Abs(A.P.Z-Path[2].Z)<.30,TEXT("board offshore deck"));
        }
        // Cover all swim states with the very same Walk() path as manual input.
        OnFoot(V(-1094.,-1089.,-.77),Dir(9.));
        FInput Dive;Dive.Crouch=true;
        for(int J=0;J<100;++J)Advance(Dive);
        Expect(A.Submerging&&A.P.Z< -6.21&&A.AirSupply<.964,TEXT("dive to survey depth"));
        V DiveP=A.P;
        Dive.Crouch=false;Dive.Forward=1.;Dive.Run=true;
        for(int J=0;J<77;++J)Advance(Dive);
        Expect(A.Submerging&&FMath::Abs(A.P.Z-DiveP.Z)<.69&&V::Dist2D(A.P,DiveP)>4.51,TEXT("swim at held depth"));
        Dive.Forward=0.;Dive.JumpHeld=true;
        for(int J=0;J<145;++J)Advance(Dive);
        Expect(!A.Submerging&&A.Wet&&A.Eyes().Z>.05,TEXT("swim up, regain surface"));
        Dive.JumpHeld=false;Dive.Crouch=true;
        for(int J=0;J<62;++J)Advance(Dive);
        Dive.Crouch=false;A.AirSupply=.017;
        for(int J=0;J<150;++J)Advance(Dive);
        Expect(!A.Submerging&&A.Wet&&A.AirSupply>.24,TEXT("low suit air triggers automatic ascent"));
        Expect(Whales.Num()>0,TEXT("deep-water passages surveyed"));
        Expect(Moorings.Num()>0,TEXT("submerged salvage surveyed"));
        if(!Moorings.IsEmpty())
        {
            int Index=Moorings[0];V Chest=Items[Index].P;
            OnFoot(Chest-V(1.81,0.,.61),V::ForwardVector);
            A.P.Z=FMath::Max(A.P.Z,Height(A.P)+.054);A.Eye=1.07;
            A.AirSupply=.41;A.Submerging=true;
            A.Pitch=(Chest-A.Eyes()).Rotation().Pitch;
            FindPrompt();
            Expect(NextItem==Index,TEXT("reef case interaction reachable"));
            Take(0,Index);
            Expect(A.Caches==1&&A.AirSupply==1.&&A.Held().Level==2,TEXT("reef cache restores suit air"));
        }
        int Gate=Sites.IndexOfByPredicate([](const FSite& S){return S.Type==9;});
        Expect(Gate>=0,TEXT("arch site chosen"));
        if(Gate>=0)
        {
            const auto& S=Sites[Gate];
            auto P0=[&](V Q){return S.Pos+Rot(Q,S.Axis);};
            V Flight=P0(V(0,-39.,6.8));
            bool Bump=Sweep(Flight,Side(S.Axis)*78.,3.75,3.8,0.);
            Expect(!Bump&&V::Dist(Flight,P0(V(0,39.,6.8)))<.17,TEXT("pass under the arch"));
            OnFoot(P0(V(-44.,13.21,2.30)),S.Axis);
            auto WalkTo=[&](double X,double Y)
            {
                V TargetP=P0(V(X,Y,0.));
                for(int J=0;J<760&&V::Dist2D(TargetP,A.P)>.085;++J)
                {
                    A.Yaw=AngleTo(TargetP-A.P);Advance(Cmd);
                }
                return V::Dist2D(TargetP,A.P)<.34;
            };
            bool Climbed=WalkTo(-19.33,13.21)&&WalkTo(-19.33,10.173)
                &&WalkTo(-39.09,10.173)&&WalkTo(-39.09,7.136)
                &&WalkTo(-19.27,7.136)&&WalkTo(-19.27,0.);
            Expect(Climbed&&A.P.Z>=27.,TEXT("climb arch return stairs"));
            Expect(WalkTo(27.,0.)&&A.P.Z>=26.6,TEXT("cross arch crown"));
            OnFoot(P0(V(-44.,13.21,2.30)),S.Axis);
            if(PilotRoute(P0(V(26.,0.,27.174)),S.Pos,S.Axis,TEXT("bot ascends Sun Gate")))
                PilotRoute(P0(V(-44.,13.21,2.30)),S.Pos,S.Axis,TEXT("bot leaves Sun Gate"));
        }
        for(const TCHAR* Residence:{TEXT("casita"),TEXT("post")})
        {
            int FlatId=Buildings.IndexOfByPredicate([&](const FStructure& B){return B.Name==Residence;});
            if(FlatId<0)continue;
            const V At=Buildings[FlatId].P;
            const V Axis=Dir(Buildings[FlatId].Heading);
            const V Hinge=At+Rot(V(-6.07,5.777,.11),Axis);
            OnFoot(Hinge,Axis);
            if(PilotRoute(At+Rot(V(-4.17,-3.778,3.68),Axis),At,Axis,Residence[0]=='p'?TEXT("bot reaches post suite"):TEXT("bot reaches casita suite")))
                PilotRoute(Hinge,At,Axis,TEXT("bot returns downstairs"));
        }
        int Terminal=Buildings.IndexOfByPredicate([](const FStructure& B){return B.Name==TEXT("terminal");});
        if(Terminal>=0)
        {
            const auto& Hall=Buildings[Terminal];
            const V Axis0=Dir(Hall.Heading);
            auto P0=[&](double X,double Y){return Hall.P+Rot(V(X,Y,.01),Axis0);};
            for(int Wing:{0,1})
            {
                OnFoot(P0(-7.73,0.),Axis0);
                auto WalkTo=[&](V Goal)
                {
                    for(int J=0;J<325&&V::Dist2D(A.P,Goal)>.09;++J)
                    {
                        A.Yaw=AngleTo(Goal-A.P);Advance(Cmd);
                    }
                    return V::Dist2D(A.P,Goal)<.2;
                };
                Expect(WalkTo(P0(-.736,.0))&&FMath::Abs(A.P.Z-Hall.P.Z-.17)<.039&&
                    WalkTo(Wing?P0(-.736,9.43):P0(7.57,0.)),Wing?TEXT("terminal to apron"):TEXT("terminal through aisle"));
            }
        }
        int TowerId=Buildings.IndexOfByPredicate([](const FStructure& B){return B.Name==TEXT("tower");});
        if(Prefabs.Contains(TEXT("tower"))&&Sites.ContainsByPredicate([](const FSite& S){return S.Type==5;}))
            Expect(TowerId>=0&&TowerCap>=0&&WindMount>=0,TEXT("Highline airfield installed"));
        if(TowerId>=0)
        {
            V Base=Buildings[TowerId].P;
            V Axis0=Dir(Buildings[TowerId].Heading);
            auto P0=[&](double X,double Y,double Deck){return Base+Rot(V(X,Y,Deck),Axis0);};
            V Entry=P0(-8.80,0.,0.);
            V Catwalk=P0(-7.32,0.,21.17);
            OnFoot(Entry,Axis0);
            auto WalkTo=[&](double X,double Y)
            {
                V TargetP=P0(X,Y,.0);
                for(int J=0;J<260&&V::Dist2D(TargetP,A.P)>.085;++J)
                {
                    A.Yaw=AngleTo(TargetP-A.P);Advance(Cmd);
                }
                return V::Dist2D(TargetP,A.P)<.34;
            };
            bool Full=WalkTo(-5.04,0.);
            for(int Flight0=0;Flight0<5&&Full;++Flight0)
            {
                double Sign=Flight0%2?-1.:1.;
                Full=WalkTo(-5.04*Sign,-1.28*Sign)&&WalkTo(5.04*Sign,-1.28*Sign)&&A.P.Z>=Base.Z+4.2*(Flight0+1);
            }
            Full=Full&&WalkTo(5.04,1.28)&&WalkTo(-4.96,1.28)&&WalkTo(-4.96,.0)&&WalkTo(-7.32,.0);
            Expect(Full&&V::Distance(A.P,Catwalk)<.39,TEXT("five flights to control room balcony"));
            OnFoot(Entry,Axis0);
            if(PilotRoute(Catwalk,Base,Axis0,TEXT("bot reaches airfield balcony")))
                PilotRoute(Entry,Base,Axis0,TEXT("bot leaves control tower"));
            OnFoot(P0(-11.4,0.,0.),Axis0);
            const auto Braces=Buildings[TowerId].Parts;
            HitPart(Braces[3],623.,Catwalk);
            Expect(!Parts[TowerCap].Active&&!Parts[Braces[10]].Active&&Parts[Braces[1]].Active,TEXT("loss of cabin and beacon"));
            HitPart(Braces[0],1630.,Base);
            bool Gone=true;
            for(int Section:Braces)Gone&=!Parts[Section].Active;
            Expect(Gone&&Buildings[TowerId].Ruined,TEXT("tower support cascade"));
        }
        int HotelId=Buildings.IndexOfByPredicate([](const FStructure& B){return B.Name==TEXT("hotel");});
        if(Prefabs.Contains(TEXT("hotel")))Expect(HotelId>=0,TEXT("clear resort beach"));
        if(HotelId>=0)
        {
            const V At=Buildings[HotelId].P;
            const V Inland=Dir(Buildings[HotelId].Heading);
            const auto HotelParts=Buildings[HotelId].Parts;
            auto Reach=[&](double X,double Y,double Deck)
            {
                V Q=At+Rot(V(X,Y,Deck),Inland);
                for(int J=0;J<453&&V::Dist2D(Q,A.P)>.11;++J)
                {
                    A.Yaw=AngleTo(Q-A.P);Advance(Cmd);
                }
                bool Arrived=V::Dist2D(Q,A.P)<.31&&FMath::Abs(Q.Z-A.P.Z)<.46;
                if(!Arrived)UE_LOG(LogTemp,Display,TEXT("CHECK hotel seed %d target %.2f %.2f %.2f at %s"),Seed,X,Y,Deck,*Local(A.P-At,Inland).ToString());
                return Arrived;
            };
            for(double S:{-1.,1.})
            {
                OnFoot(At-Inland*14.64,Inland);
                bool Ascend=Reach(-7.36,0.,.17)&&Reach(-7.36,S*7.9,.17)
                    &&Reach(7.46,S*7.9,4.57)&&Reach(7.46,S*11.1,4.57)
                    &&Reach(-7.36,S*11.1,8.97)&&Reach(-7.36,S*7.9,8.97)
                    &&Reach(7.46,S*7.9,13.37)&&Reach(7.46,0.,13.37)&&Reach(0.,0.,13.37);
                Expect(Ascend,TEXT("Miraluz climb hotel terrace"));
                if(Ascend)
                {
                    bool Descend=Reach(7.46,0.,13.37)&&Reach(7.46,S*7.9,13.37)
                        &&Reach(-7.36,S*7.9,8.97)&&Reach(-7.36,S*11.1,8.97)
                        &&Reach(7.46,S*11.1,4.57)&&Reach(7.46,S*7.9,4.57)
                        &&Reach(-7.36,S*7.9,.17)&&Reach(-7.36,0.,.17)&&Reach(-14.6,0.,0.);
                    Expect(Descend,TEXT("Miraluz descend lobby"));
                }
                OnFoot(At-Inland*14.64,Inland);
                if(PilotRoute(At+Z(13.37),At,Inland,TEXT("bot climbs to hotel roof")))
                    PilotRoute(At-Inland*14.64,At,Inland,TEXT("bot returns to hotel entrance"));
                if(S<0.)
                {
                    HitPart(HotelParts[3],2400.,At);
                    Expect(!Parts[HotelParts[4]].Active&&!Parts[HotelParts[10]].Active&&!Parts[HotelParts[11]].Active
                        &&Parts[HotelParts[1]].Active&&Parts[HotelParts[5]].Active,TEXT("hotel loses just one wing"));
                }
            }
            HitPart(HotelParts[0],2500.,At);
            Expect(Buildings[HotelId].Ruined,TEXT("Miraluz foundation collapse"));
            bool ClearCases=true;
            for(const auto& Item:Items)
                if(Item.Active&&Item.Type==ELoot::Case&&V::Dist2D(Item.P,At)<18.)ClearCases=false;
            Expect(ClearCases,TEXT("terrace caches fall with the hotel"));
        }
        // Each live vehicle can be entered, steered, fired and exited. Start
        // inside a clear test area to isolate drive physics from parked props.
        int Ids[5]={-1,-1,-1,-1,-1};
        for(int I=0;I<Rides.Num();++I)Ids[int(Rides[I].Kind)]=I;
        for(int K=0;K<4;++K)
        {
            int I=Ids[K];
            Expect(I>=0,TEXT("drivable class present"));
            if(I<0)continue;
            auto& U=Rides[I];
            FVehicle Before=U;
            if(K==0||K==3){U.P=Sites[0].Pos;U.Yaw=Sites[0].Direction;}
            if(K==1){U.P=V(-1107.,-1107.,0.);U.Yaw=11.;}
            if(K==2){U.P=V(212.,346.,158.);U.Yaw=45.;}
            OnFoot(U.P+Side(Dir(U.Yaw))*2.75,Dir(U.Yaw));Board(0,I);
            Expect(A.Vehicle==I&&U.Driver==0,TEXT("enter ride"));
            V Park=U.P;
            FInput DriveCmd;DriveCmd.Forward=.75;DriveCmd.Right=.23;
            DriveCmd.Rise=1.;DriveCmd.Run=true;
            for(int J=0;J<60;++J)RideStep(DriveCmd);
            Expect(V::Dist(Park,U.P)>4.&&U.Boost<1.&&FMath::Abs(U.Steer)>.04,TEXT("steer and boost"));
            if(K==3)
            {
                Expect(U.Roll>1.8&&U.Forks<.12&&U.Damper<.12,TEXT("bike leans and fork settles"));
                double BeforeBrake=FMath::Abs(U.Speed);
                DriveCmd.JumpHeld=true;DriveCmd.Forward=DriveCmd.Right=0.;
                for(int J=0;J<19;++J)RideStep(DriveCmd);
                Expect(FMath::Abs(U.Speed)<BeforeBrake*.85&&U.Forks>U.Damper-.01,TEXT("bike brakes progressively"));
            }
            Look.P=A.P+Z(1.7);Look.Angles=R(0,A.Yaw,0);
            DriveCmd.Fire=true;RideStep(DriveCmd);
            Expect(A.Shots==1,TEXT("vehicle emitter"));
            Exit(0);
            Expect(A.Vehicle<0&&U.Driver<0&&(K!=2||A.State==EState::Chute),TEXT("exit and air bailout"));
            U=Before;Orbs.Reset();
        }
        if(Ids[0]>=0)for(auto& Cross:Bridges)
        {
            Expect(Cross.Count==Cross.Sections.Num(),TEXT("all bridge sections present"));
            if(Cross.Sections.IsEmpty())continue;
            auto& Car=Rides[Ids[0]];
            FVehicle Original=Car;
            V StartP=Cross.Center-Cross.Axis*(Cross.Count*8.+6.);
            StartP.Z=Height(StartP);
            OnFoot(StartP,Cross.Axis);Car.P=StartP;Car.Yaw=AngleTo(Cross.Axis);
            Board(0,Ids[0]);double Hull=Car.Hull;
            FInput Gas;Gas.Forward=.81;
            double Needed=16.*Cross.Count+12.;
            for(int J=0;J<1450&&((Car.P-StartP)|Cross.Axis)<Needed;++J)
            {
                double Prior=Car.Hull; V Old=Car.P;
                RideStep(Gas);
                if(Car.Hull<Prior-.01)UE_LOG(LogTemp,Display,TEXT("CHECK bridge impact seed=%d m=%.1f origin %s"),Seed,(Old-StartP)|Cross.Axis,*Old.ToString());
            }
            double Along=(Car.P-StartP)|Cross.Axis;
            bool Full=Along>Needed-.5&&Car.Hull>=Hull-.1;
            if(!Full)
            {
                UE_LOG(LogTemp,Display,TEXT("CHECK bridge %.2f of %.2f / hull %.1f / speed %.2f"),Along,Needed,Car.Hull,Car.Speed);
                TArray<int32> Close;Collect(Car.P,4.,Close);
                for(int Id:Close)
                {
                    auto& Box=Boxes[Id]; auto& Part=Parts[Box.Part];
                    UE_LOG(LogTemp,Display,TEXT("CHECK near %s %s / dev %s extent %s"),*Part.Slot.Key.ToString(),
                        Buildings.IsValidIndex(Part.Structure)?*Buildings[Part.Structure].Name:TEXT("world"),
                        *Local(Box.Center-Car.P,Cross.Axis).ToString(),*Box.Ext.ToString());
                }
            }
            Expect(Full,TEXT("drive full bridge without water damage"));
            int Middle=Cross.Count/2;int Part=Cross.Sections[Middle];
            V At=Parts[Part].Pos;
            Car.P=At;Car.Speed=0.;Car.Vel=V::ZeroVector;Car.Thrust=0.;
            HitPart(Part,1100.,At);
            Expect(!Parts[Part].Active&&Floor(At,At.Z+.15)<At.Z-3.,TEXT("missing deck has no collision"));
            for(int J=0;J<70;++J)RideStep(FInput{});
            Expect(Car.P.Z<At.Z-2.5,TEXT("vehicle falls through breach"));
            Exit(0);Car=Original;
        }
        V P=Sites[0].Pos,Front=Sites[0].Axis;
        OnFoot(P,Front);
        for(int K=0;K<5;++K)
        {
            SpawnItem(ELoot::Blaster,P+Front*1.17+Z(.23),K,2,1);
            Take(0,Items.Num()-1); A.Cool=A.SwapTimer=0.;A.Energy=180;
            Expect(A.Held().Id==K&&A.Held().Level==2,TEXT("equip and swap"));
            Look.P=A.Eyes();Look.Angles=R(-4.,A.Yaw,0);
            int Before=A.Shots;
            FInput Trigger; Trigger.Fire=true;ProcessGear(0,Trigger);
            Expect(A.Shots==Before+1&&A.Held().Charges==Kit(K).Capacity-1,TEXT("fire and consume cell"));
            FInput Reload;Reload.Reload=true;ProcessGear(0,Reload);
            for(int J=0;J<210&&A.Load>0.;++J)ProcessGear(0,FInput{});
            Expect(A.Held().Charges==Kit(K).Capacity&&A.Energy==179,TEXT("finish recharge"));
            Orbs.Reset();
        }
        A.HP=37.;A.Medkits=1;
        FInput Heal;Heal.Heal=true;
        ProcessGear(0,Heal);for(int J=0;J<147;++J)ProcessGear(0,FInput{});
        Expect(A.HP>96.&&A.Medkits==0,TEXT("complete patch"));
        A.Shield=0.;A.Energy=1;
        SpawnItem(ELoot::Case,A.P+Front*.83+Z(.34),2,2);
        Take(0,Items.Num()-1);
        Expect(A.Shield==35.&&A.Energy>=61&&A.Held().Id==2,TEXT("open supply case"));
        int House=Buildings.IndexOfByPredicate([](const FStructure& B){return B.Walls>=3;});
        Expect(House>=0,TEXT("sectional housing"));
        if(House>=0)
        {
            TArray<int32> List=Buildings[House].Parts;
            for(int Piece:List)if(Parts[Piece].Kind==EPart::Wall)
                HitPart(Piece,500.,Parts[Piece].Pos);
            Expect(Buildings[House].Ruined,TEXT("unsupported structure collapse"));
            for(int Piece:List)
                Expect(!Parts[Piece].Active,TEXT("ruins collision cleared"));
        }
        V Mark=Ground(P+Front*4.7);
        OnFoot(P,Front);A.Pitch=-19.;
        FInput Pulse;Pulse.Ability=true;
        ProcessGear(0,Pulse);
        Expect(Height(Mark)<Mark.Z-.32&&A.Boost>13.,TEXT("pulse cuts real terrain"));
        // Exercise the scheduled flight directly so that delayed collectibles and
        // their final positions are verified even in very short matches.
        Time=143.;SupplyAt=171.;Radius=431.;TargetRadius=315.;Target=Flat(Sites[2].Pos);
        Freight={};Resupply();
        Expect(!Freight.Released&&Freight.InRange(Time),TEXT("freighter approaching"));
        double T0=Freight.Release;
        Time=T0-.5;Resupply();
        Expect(Freight.Announced&&!Freight.Released,TEXT("freight location announced before release"));
        Time=T0;int BeforeCargo=Items.Num();Resupply();
        Expect(Freight.Released&&Items.Num()==BeforeCargo+1,TEXT("one crate released"));
        if(Items.Num()>BeforeCargo)
        {
            FItem& Parcel=Items.Last();
            V Hook=Freight.Pose(T0).TransformPosition(V(0.,0.,-4.96));
            Expect(V::Dist(Hook,Parcel.P)<.002,TEXT("crate clears the cargo bay from its hoist"));
            bool Descent=true;
            for(int J=0;J<2400&&Parcel.Fall>0.;++J)
            {
                double Height0=Parcel.P.Z;
                Time+=StepSize;FallSupply(Parcel);
                Descent&=Height0>=Parcel.P.Z-.001;
            }
            Expect(Descent&&Parcel.Beacon&&Parcel.Fall==0.&&V::Dist2D(Parcel.P,Freight.Destination)<.15,
                TEXT("amber canopy reaches its chart marker"));
            Expect(FMath::Abs(Parcel.P.Z-FMath::Max(0.,Floor(Parcel.P,263.,.21))-.4)<.05,TEXT("supply rests on actual terrain or deck"));
        }
        Freight={};
        // Last squads get dated cell areas together. Check the coarse
        // location and the cooldown independently of AI reaction time.
        for(int I=1;I<Agents.Num();++I)Agents[I].State=I<=2?EState::Ground:EState::Out;
        Alive=3;Time=197.;ZoneStart=211.;ZoneEnd=251.;SupplyAt=221.;NextBolt=213.;
        Center=Flat(A.P);Radius=332.;
        Agents[1].P=Ground(A.P+V(145.,-31.,0.));
        Agents[2].P=Ground(A.P+V(-71.,128.,0.));
        Zone();
        Expect(Signals.Num()==3&&SignalTime==Time,TEXT("last three share a radar sweep"));
        if(Signals.Num()==3)
        {
            V FirstSignal=Signals[1].CellCenter;
            bool Precise=true;
            for(const auto& Echo:Signals)
            {
                V Offset=Flat(Agents[Echo.Index].P)-Echo.CellCenter;
                Precise&=Offset.GetAbsMax()<=36.0001&&Echo.CellCenter.Z==0.;
            }
            Expect(Precise,TEXT("sweep cells are centered on last sector"));
            Time+=4.;Agents[1].P.X+=89.;Zone();
            Expect(Signals[1].CellCenter.Equals(FirstSignal)&&SignalTime==197.,TEXT("sweeps never live-track"));
            Time+=21.;Zone();
            Expect(Signals[1].CellCenter.X>FirstSignal.X&&SignalTime==Time,TEXT("next sweep reflects changed sector"));
        }
        TestTransit(Passed,Failed);
        {
            // Regression for an island where a falling pilot could enter
            // the overlap of a basalt core with one of its tapered ends.
            const V Rock0=V(-970.,972.,124.);
            V Heading=Dir(Seed%358);
            int32 RockId=Parts.AddDefaulted();
            Parts[RockId].Kind=EPart::Rock;
            AddShape({Rock0,V(8.3,6.7,8.53),Heading,RockId},RockId);
            AddShape({Rock0+Heading*9.7,V(2.7,4.5,7.23),Heading,RockId},RockId);
            V Wedged=Rock0+Heading*6.6;
            bool WasInside=Sweep(Wedged,V::ZeroVector,.343,1.79,.44);
            bool Repeats=Sweep(Wedged,V::ZeroVector,.343,1.79,.44);
            Expect(WasInside&&!Repeats&&V::Dist2D(Wedged,Rock0)<13.4,TEXT("compound rock separates on first contact"));
            Parts[RockId].Active=false;
            // Keep the entire capsule under a low overhang when stepping up.
            // Releasing crouch under the lip must not eject the pilot.
            int32 Lip=Parts.AddDefaulted();
            Parts[Lip].Kind=EPart::Rock;
            AddShape({Rock0-Z(.52),V(14.,6.,.52),Heading,Lip},Lip);
            AddShape({Rock0+Heading*1.04+Z(.15),V(1.04,3.,.15),Heading,Lip},Lip);
            AddShape({Rock0+Z(2.51),V(4.1,3.,.53),Heading,Lip},Lip);
            OnFoot(Rock0-Heading*2.31,Heading);
            A.P=Rock0-Heading*2.31;
            FInput StepInput;StepInput.Forward=1.;
            for(int J=0;J<38;++J)Advance(StepInput);
            double Distance=(A.P-Rock0)|Heading;
            Expect(Distance<-.28&&Distance>-.62,TEXT("standing pilot stops where step removes headroom"));
            StepInput.Crouch=true;
            for(int J=0;J<24;++J)Advance(StepInput);
            StepInput.Crouch=false;
            for(int J=0;J<6;++J)Advance(StepInput);
            V Offset=Local(A.P-Rock0,Heading);
            Expect(Offset.X>.47&&Offset.X<1.6&&FMath::Abs(Offset.Z-.30)<.01&&A.Eye<1.2,TEXT("crouch passes safely below overhang"));
            for(int J=0;J<64;++J)Advance(StepInput);
            Expect(((A.P-Rock0)|Heading)>4.4&&A.Eye>1.47,TEXT("clear of low rock and standing"));
            Parts[Lip].Active=false;
        }
        {
            V Point=Ground(V(-1004.32,1081.15,.0));
            V Far=Ground(Point+V(7.7,.0,.0));
            Crater(Point,4.87);
            const double DepthOnce=Point.Z-Height(Point);
            Expect(DepthOnce>1.71&&DepthOnce<2.33&&FMath::Abs(Height(Far)-Far.Z)<.0001,TEXT("impact has a local depression"));
            Crater(Point,4.87);
            Expect(FMath::Abs(2.*DepthOnce-(Point.Z-Height(Point)))<.0001,TEXT("high resolution overlapping impact sum"));
            double Jump=.0;
            for(int I=-14;I<=14;++I)
            {
                double X=Cell*FMath::RoundToDouble(Point.X/Cell)+I*Cell/FRelief::Count;
                Jump=FMath::Max(Jump,FMath::Abs(Height(X-.00001,Point.Y)-Height(X+.00001,Point.Y)));
            }
            Expect(Jump<.0003,TEXT("refined crater cells meet at shared edges"));
        }
        {
            // Centre line, away from earlier pickup and pulse fixtures.
            V Point=Ground(Sites[0].Pos-Sites[0].Axis*17.96);
            int32 Station=PlaceBuilding(TEXT("chest"),Point,Sites[0].Direction,true);
            Expect(Station!=-1,TEXT("place case on road"));
            if(Station!=-1)
            {
                FItem& Case=Items.Last();
                int Piece=Case.Part;
                double InitialZ=Case.P.Z;
                Crater(Point,5.25);
                SettleLoot(Point,6.);
                Expect(Case.DropZ>=.29&&Case.DropZ<InitialZ-.31,TEXT("lost support starts a drop"));
                double Z0=Case.DropZ;
                for(int J=0;J<129&&Case.DropZ>=.0;++J){Dt=StepSize;DropItem(Case);}
                bool Synced=FMath::Abs(Case.P.Z-Z0)<.001&&FMath::Abs(Parts[Piece].Pos.Z-Case.P.Z+.29)<.001;
                if(!Parts[Piece].Shapes.IsEmpty())
                    Synced&=FMath::Abs(Boxes[Parts[Piece].Shapes[0]].Center.Z-Case.P.Z)<.001;
                Expect(Synced&&Case.DropZ<0.,TEXT("dropped case and hitboxes grounded together"));
                OnFoot(Case.P-Sites[0].Axis*1.41,Sites[0].Axis);
                A.P.Z=FMath::Max(.0,Height(A.P));Take(0,Items.Num()-1);
                Expect(!Case.Active&&!Parts[Piece].Active,TEXT("open lowered case"));
            }
        }
        TestWorks(Passed,Failed);
        TestScars(Passed,Failed);
        TestRay(Passed,Failed);
        TestDiscs(Passed,Failed);
        {
            auto& G=Spout;
            G={};G.Active=G.Scheduled=true;G.Port=0;
            G.At=G.Origin=V(1035.,1041.,.0);G.Axis=-V::ForwardVector;
            G.Strength=1.;G.Shear=V(-37.,9.,.0);G.Duration=68.;G.Run=380.;
            G.Arrival=Time-21.;G.WeatherCall=true;G.BoltAt=G.BreakAt=Time+30.;
            OnFoot(G.At+V(.0,18.,-1.11),-V::ForwardVector);
            A.Wet=true;
            A.Submerging=true;
            Expect(!CanRideGale(A),TEXT("diving escapes gale"));
            A.Submerging=false;A.Goal=A.P+V(-301.,.0,.0);
            Expect(CanRideGale(A),TEXT("exposed pilot can ride gale"));
            Automated=false;
            FInput Input0;Input0.Crouch=Input0.Jump=true;
            Expect(!RideGale(A,Input0,0),TEXT("crouch resists wind"));
            Input0.Crouch=false;
            Expect(RideGale(A,Input0,0)&&A.State==EState::Dive,TEXT("surface ride"));
            Input0.Jump=false;
            for(int J=0;J<206;++J)
            {
                Dt=StepSize;Time+=Dt;Real+=Dt;G.At+=G.Axis*(Dt*5.7);
                Glide(0,Input0);
            }
            Expect(A.P.Z>102.&&A.P.Z<162.&&A.State==EState::Dive&&!A.P.ContainsNaN(),TEXT("wind carries pilot above the coast"));
            Input0.Jump=true;
            Glide(0,Input0);
            Expect(A.State==EState::Chute,TEXT("wind to controlled canopy"));
            Time=G.Arrival+G.Duration+18.;AdvanceGale();
            Expect(!G.Active&&G.Haze==.0&&CurrentWind(A.P).IsZero(),TEXT("weather clears"));
        }
        UE_LOG(LogTemp,Display,TEXT("REPORT systems seed=%d %s / %d bridges, %d ladders, %d wreck routes, %d wires"),Seed,Failed==StartFailures?TEXT("PASS"):TEXT("FAIL"),Bridges.Num(),Ladders.Num(),Gangways.Num(),Wires.Num());
        Automated=true;
    }
    UE_LOG(LogTemp,Display,TEXT("REPORT systems %d passed / %d failed"),Passed,Failed);
    FPlatformMisc::RequestExit(false);
}
}
