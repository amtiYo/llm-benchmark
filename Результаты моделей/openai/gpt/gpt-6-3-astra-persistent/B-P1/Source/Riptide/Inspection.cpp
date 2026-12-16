#include "TideWorld.h"
#include "TrialData.h"
#include "EgressChecks.h"
#include "RoadStats.h"
#include "DrivingChecks.h"
#include "UnrealClient.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "HAL/PlatformMisc.h"
#include "HAL/PlatformMemory.h"
#include "Misc/Paths.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#if WITH_EDITOR
#include "ShaderCompiler.h"
#include "AssetCompilingManager.h"
#endif
#include "WoodsCheck.h"
#include "AthleteCheck.h"

namespace Tide
{
void FMatch::Diagnose()
{
    if(Frame==1)
    {
        TestAt=FPlatformTime::Seconds();
        UE_LOG(LogTemp,Display,TEXT("CHECK %s / %d"),*Test,Seed);
    }
    const double Stamp=FPlatformTime::Seconds();
    FString CheckRoot=FPaths::ProjectDir();
    FParse::Value(FCommandLine::Get(),TEXT("TideRoot="),CheckRoot);
    if(Test==TEXT("prefs"))
    {
        bool Writing=FParse::Param(FCommandLine::Get(),TEXT("WriteProbe"));
        if(Writing)
        {
            Options.Sensitivity=1.27;Options.Fov=97.;Options.Volume=.61;
            Options.Invert=true;Options.Difficulty=2;Options.ShowFPS=true;
            CareerMatches=25;CareerKills=46;CareerWins=3;CareerBest=12;
            SaveSettings();
            Options={};CareerMatches=CareerKills=CareerWins=CareerBest=0;
            LoadSettings();
        }
        bool Good=FMath::Abs(Options.Sensitivity-1.27)<.001&&FMath::Abs(Options.Volume-.61)<.001&&
            Options.Fov==97.&&Options.Invert&&Options.Difficulty==2&&Options.ShowFPS&&
            CareerMatches==25&&CareerKills==46&&CareerWins==3&&CareerBest==12;
        UE_LOG(LogTemp,Display,TEXT("REPORT prefs %s / %s / %s"),Writing?TEXT("save"):TEXT("relaunch"),
            Good?TEXT("PASS"):TEXT("CHECK FAILED"),*CheckRoot);
        FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("forest")||Test==TEXT("oldforest")||Test==TEXT("cards")){CheckWoods(*this,CheckRoot,Stamp);return;}
    if(Test==TEXT("roadtest")){TestRoadDriving(*this);return;}
    if(Test==TEXT("athletes")){CheckAthletes(*this,CheckRoot,Stamp);return;}
    if(Test==TEXT("spout")||Test==TEXT("windride")){CheckWeather(CheckRoot,Stamp);return;}
    if(Test==TEXT("photo")){CheckPhoto(CheckRoot,Stamp);return;}
    if(Test==TEXT("input")){CheckInput();return;}
    if(Test==TEXT("homes")){CheckHomes(CheckRoot,Stamp);return;}
    if(Test==TEXT("earth")){CheckGround(CheckRoot,Stamp);return;}
    if(Test==TEXT("water")){CheckWater(CheckRoot,Stamp);return;}
    if(Test==TEXT("ledge")){CheckLedge(CheckRoot,Stamp);return;}
    if(Test==TEXT("apex")){CheckApex(CheckRoot,Stamp);return;}
    if(Test==TEXT("helios")){CheckHelios(CheckRoot,Stamp);return;}
    if(Test==TEXT("ray")){CheckRay(CheckRoot,Stamp);return;}
    if(Test==TEXT("coastline")){CheckCoast(CheckRoot,Stamp);return;}
    if(Test==TEXT("works")){CheckWorks(CheckRoot,Stamp);return;}
    if(Test==TEXT("discs")){CheckDiscs(CheckRoot,Stamp);return;}
    if(Test==TEXT("scars")){CheckScars(CheckRoot,Stamp);return;}
    if(Test==TEXT("crew")){CheckCrew(CheckRoot,Stamp);return;}
    if(Test==TEXT("roads")){CheckRoads(CheckRoot,Stamp);return;}
    if(Test==TEXT("highline")){CheckTower(CheckRoot,Stamp);return;}
    if(Test==TEXT("gestures")){CheckGestures(CheckRoot,Stamp);return;}
    if(Test==TEXT("skyline")){CheckTransit(CheckRoot,Stamp);return;}
    if(Test==TEXT("ocean")||Test==TEXT("delivery")||Test==TEXT("reef")){CheckBlue(CheckRoot,Stamp);return;}
    if(Test==TEXT("review"))
    {
        const TCHAR* Captions[]={TEXT("rank"),TEXT("launch"),TEXT("crowd"),TEXT("trail"),TEXT("late"),TEXT("winner")};
        if(TestIndex>=UE_ARRAY_COUNT(Captions)){FPlatformMisc::RequestExit(false);return;}
#if WITH_EDITOR
        if(GShaderCompilingManager&&GShaderCompilingManager->GetNumRemainingJobs()>0)return;
#endif
        if(Frame<28)return;
        if(!Ended)
        {
            Armed=Automated=true;UI.WaitingForInput=false;Real=0.;
            for(int J=0;!Ended&&J<28000;++J)
            {
                Dt=1./60.;Real+=Dt;
                auto Cmd=Bot(0);
                StepGame(Dt,Cmd);
            }
            if(!Ended||Winner<0){UE_LOG(LogTemp,Error,TEXT("CHECK FAILED review did not finish"));FPlatformMisc::RequestExit(false);return;}
            View(.51);
            TestAt=FPlatformTime::Seconds();
            int Bad=0;
            for(int N=0;N<History.Frames.Num();++N)
            {
                auto& Frame0=History.Frames[N];
                if(History.FrameAt(Frame0.At)!=N)++Bad;
                if(N>0&&(Frame0.At-History.Frames[N-1].At>.285||Frame0.Alive>History.Frames[N-1].Alive))++Bad;
                for(auto& Point:Frame0.Track)if(Point.P.ContainsNaN()||Point.Health>100||Point.Shield>100)++Bad;
            }
            if(History.Out.Num()!=Pilots-1||History.Frames.IsEmpty()||History.Frames.Last().At!=Finish||
               History.Frames.Last().Alive!=1||History.Frames.Last().Track[Winner].Kills!=Agents[Winner].Kills)++Bad;
            UE_LOG(LogTemp,Display,TEXT("REPORT review winner=%d rank=%d samples=%d events=%d errors=%d"),Winner,Player().Rank,History.Frames.Num(),History.Out.Num(),Bad);
        }
        History.Open=TestIndex>0;
        History.Selected=TestIndex>=4?Winner:0;
        History.Cursor=TestIndex==1?8.5:TestIndex==2?44.6:TestIndex==3?FMath::Max(72.,Player().Down+.86):TestIndex==4?Finish-15.:Finish;
        History.Running=TestIndex==2||TestIndex==4;
        if(++Checks<31||FPlatformTime::Seconds()-TestAt<.64||FScreenshotRequest::IsScreenshotRequested())return;
        FString Name=FString::Printf(TEXT("Saved/Tests/%s_%d_%s.png"),*Test,Seed,Captions[TestIndex]);
        FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(CheckRoot/Name),false,false);
        UE_LOG(LogTemp,Display,TEXT("CAPTURE %s"),*Name);
        Checks=0;TestAt=Stamp;++TestIndex;
        return;
    }
    if(Test==TEXT("launch"))
    {
        if(Frame<28)return;
#if WITH_EDITOR
        if(GShaderCompilingManager&&GShaderCompilingManager->GetNumRemainingJobs()>0)return;
#endif
        ++TestIndex;
        auto Key=[&](FKey K,int T0)
        {
            if(TestIndex==T0)PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,IE_Pressed,1.f));
            if(TestIndex==T0+2)PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,IE_Released,0.f));
        };
        Key(EKeys::M,37);Key(EKeys::M,80);
        if(TestIndex==48)
        {
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX,IE_Axis,172.f,1));
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseY,IE_Axis,96.f,1));
        }
        Key(EKeys::LeftMouseButton,53);
        Key(EKeys::W,88);Key(EKeys::SpaceBar,131);Key(EKeys::SpaceBar,265);
        const int Frames[]={32,46,74,114,139,145,151,154,159,165,175,216,259,281,320};
        const TCHAR* Captions[]={
            TEXT("fresh"),TEXT("map"),TEXT("pin"),TEXT("crossing"),TEXT("sprinter"),TEXT("ramp"),TEXT("lip"),TEXT("fall"),
            TEXT("clear"),TEXT("leap"),TEXT("air"),TEXT("jumpers"),TEXT("dive"),TEXT("deploy"),TEXT("wide")
        };
        static_assert(UE_ARRAY_COUNT(Frames)==UE_ARRAY_COUNT(Captions));
        for(int I=0;I<UE_ARRAY_COUNT(Frames);++I)
        {
            if(TestIndex!=Frames[I])continue;
            const FString Title=FString::Printf(TEXT("Saved/Tests/%s_%d_%s.png"),*Test,Seed,Captions[I]);
            FString Path=FPaths::ConvertRelativePathToFull(CheckRoot/Title);
            FScreenshotRequest::RequestScreenshot(Path,false,false);
            UE_LOG(LogTemp,Display,TEXT("CAPTURE %s / state %d / eye %s / angles %s"),*Title,int(Watch().State),*Look.P.ToString(),*Look.Angles.ToString());
        }
        if(TestIndex>328)FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("soak")||Test==TEXT("course")||Test==TEXT("layers")){CheckPerformance();return;}
    if(SkipDraw&&(Test==TEXT("cruise")||Test==TEXT("climate")||Test==TEXT("traverse")))
    {
        int32 Rounds=1,First=Seed,Passed=0,Failed=0;
        FParse::Value(FCommandLine::Get(),TEXT("TideRounds="),Rounds);
        for(int Iter=0;Iter<Rounds;++Iter)
        {
            if(Iter)NewRound(First+Iter*3517);
            if(Test==TEXT("cruise"))TestHelios(Passed,Failed);
            else if(Test==TEXT("traverse"))TestLedge(Passed,Failed);
            else TestApex(Passed,Failed);
        }
        UE_LOG(LogTemp,Display,TEXT("REPORT %s %d passed, %d failed"),Test==TEXT("cruise")?TEXT("carrier"):*Test,Passed,Failed);
        FPlatformMisc::RequestExit(false);return;
    }
    if(SkipDraw&&Test==TEXT("egress")){CheckEgress(*this);return;}
    if(SkipDraw&&Test==TEXT("roadstats")){RoadStats(*this);return;}
    if(SkipDraw&&Test==TEXT("systems")){CheckSystems();return;}
    if(SkipDraw)
    {
        int32 Rounds=1,Rate=30;
        FParse::Value(FCommandLine::Get(),TEXT("TideRounds="),Rounds);
        FParse::Value(FCommandLine::Get(),TEXT("TideTickRate="),Rate);
        double TickSize=1./FMath::Clamp(Rate,15,144);
        int32 FirstSeed=Seed;int32 Failed=0;
        int RouteId=-1;
        double TraceBegin=0.,TraceEnd=490.;
        FParse::Value(FCommandLine::Get(),TEXT("TideTrail="),RouteId);
        FParse::Value(FCommandLine::Get(),TEXT("TideFrom="),TraceBegin);
        FParse::Value(FCommandLine::Get(),TEXT("TideTo="),TraceEnd);
        bool Detailed=FParse::Param(FCommandLine::Get(),TEXT("TideTelemetry"));
        bool Verbose=FParse::Param(FCommandLine::Get(),TEXT("TideTraceRoutes"));
        FString Table,CaseList;
        TArray<FString> Cases;
        if(FParse::Value(FCommandLine::Get(),TEXT("TideCases="),CaseList))
        {
            CaseList.ParseIntoArray(Cases,TEXT("+"),true);
            Rounds=Cases.Num();
        }
        for(int Iter=0;Iter<Rounds;++Iter)
        {
            if(Cases.IsValidIndex(Iter))NewRound(FCString::Atoi(*Cases[Iter]));
            else if(Iter>0)NewRound(FirstSeed+Iter*3517);
            Real=0.;
            int32 Next=30,MostArmed=0,MostFighting=0,Combat=0,Shots=0,Highest=0;
            int32 PerType[5]={};bool Broken=false;
            TSet<int> Visited;
            FTrialData Trial;
            double Since=FPlatformTime::Seconds();
            int32 Guard=Rate*562;
            while(!Ended&&--Guard>0)
            {
                Dt=TickSize;Real+=Dt;
                auto Cmd=Bot(0);
                StepGame(TickSize,Cmd);
                if(Agents.IsValidIndex(RouteId)&&Time<=TraceEnd&&Time>=TraceBegin&&Guard%FMath::Max(1,Rate/8)==0)
                {
                    const auto& Pilot=Agents[RouteId];
                    V D=Pilot.Goal-Pilot.P;
                    V Way=Pilot.Route.IsEmpty()?D:Pilot.Route.Last()-Pilot.P;
                    if(Guard%FMath::Max(1,Rate/8)==0)
                    {
                        V Choice=Pilot.Edge-Pilot.P;
                        FString Details;
                        TArray<int> Near;
                        Collect(Pilot.P,.79,Near);
                        for(int Id:Near)
                        {
                            const auto& Box=Boxes[Id];
                            if(Box.Center.Z-Box.Ext.Z>Pilot.P.Z+2.7||Box.Center.Z+Box.Ext.Z<Pilot.P.Z+.01)continue;
                            V Where=Local(Pilot.P-Box.Center,Box.Axis);
                            Details+=FString::Printf(TEXT(" %s@(%.3f %.3f floor %.3f high %.3f yaw%.1f)"),*Parts[Box.Part].Slot.Key.ToString(),FMath::Abs(Where.X)-Box.Ext.X,FMath::Abs(Where.Y)-Box.Ext.Y,Box.Center.Z-Box.Ext.Z-Pilot.P.Z,Box.Center.Z+Box.Ext.Z-Pilot.P.Z,AngleTo(Box.Axis));
                        }
                        for(int J=0;J<Rides.Num();++J)
                        {
                            const auto& U=Rides[J];
                            if(!U.Active||V::DistSquared2D(Pilot.P,U.P)>36.)continue;
                            Details+=FString::Printf(TEXT(" unit%d.%d(%.5f %.5f %.5f yaw %.4f) at %.5f %.5f %.5f"),J,int(U.Kind),U.P.X,U.P.Y,U.P.Z,U.Yaw,Pilot.P.X,Pilot.P.Y,Pilot.P.Z);
                        }
                        UE_LOG(LogTemp,Display,TEXT("TRACEC %.2f speed %.3f %.3f %.3f on %.1f head %.3f recover %.2f vec %.2f %.2f %.2f focus %d %s"),Time,Pilot.Velocity.X,Pilot.Velocity.Y,Pilot.Velocity.Z,Pilot.Standing?1.:0.,Overhead(Pilot.P,.342)-Pilot.P.Z,Pilot.TacticUntil-Time,Choice.X,Choice.Y,Choice.Z,Pilot.Enemy,*Details);
                    }
                    UE_LOG(LogTemp,Display,TEXT("TRACEP %.2f %d (%7.2f %7.2f %5.2f) H%5.2f yaw%3.0f goal %5.1f %5.1f next(%2d) %5.2f %5.2f delay %.2f stall %.2f stairs %d/%d mode %d"),
                        Time,RouteId,Pilot.P.X,Pilot.P.Y,Pilot.P.Z,Height(Pilot.P),Pilot.Yaw,D.X,D.Y,Pilot.Route.Num(),
                        Way.X,Way.Y,Time-Pilot.ProgressAt,Pilot.Stuck,Pilot.Stair,Pilot.StairStep,(int)Pilot.State);
                }
                if(Detailed)Trial.Observe(*this,Verbose);
                int32 With=0,Fighting=0;
                for(const auto& Pilot:Agents)
                {
                    if(Pilot.P.ContainsNaN()||Pilot.Velocity.ContainsNaN()||Pilot.HP>101.)Broken=true;
                    if(Pilot.Vehicle!=-1&&!Visited.Contains(Pilot.Vehicle))
                    {
                        PerType[int(Rides[Pilot.Vehicle].Kind)]++;Visited.Add(Pilot.Vehicle);
                    }
                    if(Pilot.Held().Id!=-1)++With;
                    if(Pilot.Shots>0)++Fighting;
                }
                MostArmed=FMath::Max(MostArmed,With);
                MostFighting=FMath::Max(MostFighting,Fighting);
                if(Time>Next)
                {
                    UE_LOG(LogTemp,Display,TEXT("SIM %d %ds alive=%d armed=%d firing=%d rides=%d ring=%.1f"),Seed,Next,Alive,With,Fighting,Visited.Num(),Radius);
                    Next+=30;
                }
                if(Broken)break;
            }
            if(Detailed)Trial.Report(*this,Table);
            int32 Remaining=0;
            for(const auto& Pilot:Agents)
            {
                Combat+=Pilot.Kills;Shots+=Pilot.Shots;Highest=FMath::Max(Highest,Pilot.Kills);
                if(Pilot.Alive())++Remaining;

            }
            bool Valid=!Broken&&Ended&&Remaining==1&&Winner>=0&&Alive==1;
            if(!Valid)++Failed;
            UE_LOG(LogTemp,Display,TEXT("REPORT seed=%d %s time=%.1f alive=%d winner=%d armed=%d fought=%d eliminations=%d max=%d shots=%d rides=%d/%d/%d/%d/%d cpu=%.2fs"),
                Seed,Valid?TEXT("PASS"):TEXT("FAIL"),Time,Remaining,Winner,MostArmed,MostFighting,Combat,Highest,Shots,PerType[0],PerType[1],PerType[2],PerType[3],PerType[4],FPlatformTime::Seconds()-Since);
        }
        if(Detailed)
        {
            FString Output=CheckRoot/FString::Printf(TEXT("Saved/Tests/metrics_%d.csv"),FirstSeed);
            FFileHelper::SaveStringToFile(Table,*Output,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
        }
        UE_LOG(LogTemp,Display,TEXT("REPORT %d / %d match checks passed"),Rounds-Failed,Rounds);
        FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("play")||Test==TEXT("perf"))
    {
        if(Frame%90==0)
            UE_LOG(LogTemp,Display,TEXT("CHECK measured %.2f fps  time %.2f  %d alive | %.2f GB"),90./(Stamp-TestAt),Time,Alive,double(FPlatformMemory::GetStats().UsedPhysical)/(1024.*1024*1024));
        if(Frame%90==0)TestAt=Stamp;
        if(Frame>=1170)FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("outfit")||Test==TEXT("cockpit")||Test==TEXT("interface")||Test==TEXT("legs")||Test==TEXT("finale")||Test==TEXT("dart")||Test==TEXT("gallery"))
    {
        const TCHAR* Captions[]={
            TEXT("cabin"),TEXT("crew"),TEXT("dive"),TEXT("chute"),TEXT("harbor"),
            TEXT("surge"),TEXT("aim"),TEXT("breaker"),TEXT("prism"),TEXT("scope"),TEXT("vortex"),
            TEXT("charge"),TEXT("patch"),TEXT("impact"),TEXT("volley"),
            TEXT("rover"),TEXT("seat"),TEXT("swell"),TEXT("deck"),TEXT("vtol"),TEXT("kite"),
            TEXT("chart"),TEXT("pause"),TEXT("guide"),TEXT("podium"),TEXT("spectate"),TEXT("storm"),
            TEXT("feet"),TEXT("sprint"),TEXT("squat"),TEXT("slide"),TEXT("airborne"),TEXT("fins"),TEXT("ladder"),TEXT("scan"),TEXT("sectors"),
            TEXT("chase"),TEXT("bike"),TEXT("tilt"),TEXT("dash"),TEXT("pass")
        };
        int32 Index=TestIndex;
        if(Test==TEXT("cockpit"))Index+=15;
        if(Test==TEXT("interface"))Index+=21;
        if(Test==TEXT("legs"))Index+=27;
        if(Test==TEXT("finale"))Index+=34;
        if(Test==TEXT("dart"))Index+=36;
        if((Test==TEXT("outfit")&&Index>=15)||(Test==TEXT("cockpit")&&Index>=21)||(Test==TEXT("legs")&&Index>=34)||(Test==TEXT("finale")&&Index>=36)||(Test!=TEXT("legs")&&Test!=TEXT("finale")&&Test!=TEXT("dart")&&Index>=27)||Index>=UE_ARRAY_COUNT(Captions)){FPlatformMisc::RequestExit(false);return;}
        auto& A=Player();const auto& Port=Sites[0];
        if(Checks==0)
        {
            UI={}; Look={};Focus=0;Time=0;Alive=Pilots;
            UI.NoHUD=FParse::Param(FCommandLine::Get(),TEXT("TideClean"));
            Ended=false;Winner=-1;FX.Reset();Orbs.Reset();Events.Reset();
            Toast={}; Feed={};Prompt.Reset();SubPrompt.Reset();
            if(Index>=2)
            {
                A.State=EState::Ground;Time=82.;A.P=Port.Pos+Side(Port.Axis)*2.8;
                A.Eye=1.61;A.Yaw=AngleTo(Port.Axis)+28.;A.Pitch=-3.8;A.Standing=true;
                A.Wish=V::ZeroVector;A.Chute=0.;A.Velocity=V::ZeroVector;A.Vehicle=-1;
                A.HP=84;A.Shield=56;A.Kills=3;A.Load=0.;A.Med=0.;A.Gear[0]={0,1,23};A.Gear[1]={2,0,6};
                A.Kick=0.;A.Recoil=0.;Alive=23;A.Slot=0;A.Damage=412;A.Travel=1273;
                for(int J=1;J<Agents.Num();++J)Agents[J].State=EState::Flight;
                Plane=V(-3000,0,400);
                if(Index==2||Index==3)
                {
                    bool High=Index==2;
                    A.State=High?EState::Dive:EState::Chute;
                    A.P=Port.Pos-Port.Axis*(High?295.:115.)+Z(High?268.:71.);
                    A.Yaw=AngleTo(Port.Axis);A.Pitch=High?-39.:-23.;A.Chute=High?0.:1.;
                    A.Velocity=Port.Axis*24.-Z(High?37.:7.);
                    A.Gear[0]={};A.Gear[1]={};Time=High?4.:11.;A.Shield=A.Kills=0;A.HP=100.;Alive=Pilots;
                    for(int J=1;J<=4;++J)
                    {
                        auto& Other=Agents[J];Other.State=EState::Chute;Other.Chute=1.;
                        Other.P=A.P+Port.Axis*(25.+J*16.)+Side(Port.Axis)*(J%2?-1.:1.)*(11.+J*4.)-Z((High?21.:12.)+J*4.);
                        Other.Yaw=A.Yaw+J*37.;
                    }
                }
                if(Index==4)
                {
                    A.Gear[0]={};A.Gear[1]={};
                    SpawnItem(ELoot::Blaster,A.P+Dir(A.Yaw)*2.61+Z(.29),0,1);
                    FindPrompt();
                }
                if(Index==6||Index==9)A.Wish.X=1.;
                if(Index==7)A.Gear[0]={1,2,7};
                if(Index==8||Index==9)A.Gear[0]={2,1,4};
                if(Index==10)A.Gear[0]={3,2,3};
                if(Index==11){A.Load=.78;A.Recharge=1.42;A.Gear[0].Charges=2;}
                if(Index==12)A.Med=1.47;
                if((Index>=5&&Index<=14)||Index==25||Index==26)
                {
                    auto& Other=Agents[3];Other.State=EState::Ground;Other.Chute=0.;Other.Gear[0]={1,0,5};
                    Other.P=A.P+Dir(A.Yaw)*(Index==9?24.:Index==13?12.:8.)+Side(Dir(A.Yaw))*(Index==9?0.25:Index==14?0.:Index==13?2.16:-1.67);
                    Other.P.Z=Floor(Other.P,A.P.Z+.9);
                    Other.Yaw=A.Yaw+172.;Other.Pitch=0.;Other.Kills=5;
                    if(Index==14||Index==9)A.Pitch=-1.1;
                }
                if((Index>=15&&Index<21)||Index>=36)
                {
                    UI.FirstDrive=Index>=36?Index==37||Index==38||Index==39:(Index%2==0);
                    EVehicle Kind=Index>=36?EVehicle::Bike:Index<=16?EVehicle::Rover:Index<=18?EVehicle::Boat:EVehicle::Jet;
                    int I=Rides.IndexOfByPredicate([&](auto& U){return U.Kind==Kind;});
                    if(I>=0)
                    {
                        auto& U=Rides[I]; A.Vehicle=I;A.State=EState::Driving;
                        if(Kind==EVehicle::Jet){U.P=Port.Pos-Port.Axis*151.+Z(85.);U.Yaw=AngleTo(Port.Axis);U.Pitch=-3.;U.Roll=7.6;}
                        if(Kind==EVehicle::Rover){U.P=Port.Pos-Port.Axis*7.;U.Yaw=AngleTo(Port.Axis)+2.;}
                        if(Kind==EVehicle::Boat){U.P=Flat(Port.Pos)+Port.Axis*133.+Side(Port.Axis)*51.;U.Yaw=AngleTo(Port.Pos-U.P)+23.;}
                        U.Speed=21.;U.Steer=.18;U.Driver=0;U.Vel=Dir(U.Yaw)*U.Speed;
                        if(Kind==EVehicle::Bike)
                        {
                            U.P=Port.Pos-Port.Axis*8.;U.Yaw=AngleTo(Port.Axis)+.7;
                            U.Roll=Index==38||Index==40?21.:0.;U.Steer=U.Roll/29.;U.Boosting=Index==40;
                            U.Speed=Index==40?43.4:34.7;U.Vel=Dir(U.Yaw)*U.Speed;
                        }
                        A.P=U.P;A.Yaw=U.Yaw+(UI.FirstDrive?0.:Index==40?74.:-16.);
                        A.Pitch=Kind==EVehicle::Bike?(Index==39?-42.:-12.):(Kind==EVehicle::Jet?(UI.FirstDrive?-13.:-19.):UI.FirstDrive?-7.:-10.);
                    }
                }
                if(Index==21){UI.Map=true;UI.Pinged=true;UI.Marker=Sites[4].Pos;UI.MapX=.3;UI.MapY=-.22;}
                if(Index==22||Index==23){UI.Paused=true;UI.Instructions=Index==23;UI.Menu=8;}
                if(Index==24){Ended=true;Winner=0;Alive=1;A.Rank=1;A.Kills=7;Time=312.;Finish=Time;}
                if(Index==25){A.State=EState::Out;A.HP=0;A.Rank=13;A.LostTo=3;A.Down=Time-3.;Focus=3;Alive=11;}
                if(Index>=27&&Index<34)
                {
                    A.Pitch=-82.;A.P=Port.Pos+Port.Axis*2.7;
                    A.Sprinting=A.Wet=false;A.Slide=A.AirTime=0.;A.StridePhase=.48;
                    Center=V::ZeroVector;Radius=1250.;Time=42.;
                    if(Index!=28&&Index!=29)A.Gear[0]={};
                    if(Index==28){A.Sprinting=true;A.Velocity=Dir(A.Yaw)*8.12;A.StridePhase=1.16;A.Pitch=-68.;}
                    if(Index==29)A.Eye=1.05;
                    if(Index==30){A.Velocity=Dir(A.Yaw)*10.;A.Slide=.6;A.Eye=.81;A.Pitch=-69.;}
                    if(Index==31)
                    {
                        A.State=EState::Chute;A.Standing=false;A.Eye=1.52;
                        A.P+=Z(63.);A.Velocity=Dir(A.Yaw)*13.-Z(8.);A.Chute=1.;A.AirTime=3.1;
                    }
                    if(Index==32){A.Wet=true;A.P=Flat(Port.Pos)+Port.Axis*95.-Z(.73);A.Eye=1.07;A.Pitch=-67.;}
                    if(Index==33&&!Ladders.IsEmpty())
                    {
                        const auto& L=Ladders[0];A.Ladder=0;A.Climb=.52;A.Standing=false;A.Eye=1.28;
                        A.P=L.Water+Z(1.46);A.Yaw=AngleTo(L.Deck-L.Water);A.Pitch=-68.;
                    }
                }
                if(Index==34||Index==35)
                {
                    Center=Flat(A.P)+Dir(A.Yaw)*104.;Radius=315.;TargetRadius=133.;Target=Center;
                    Phase=3;Time=208.;ZoneStart=214.;ZoneEnd=267.;NextSweep=0.;NextBolt=SupplyAt=224.;
                    Alive=4;
                    for(int I=1;I<Agents.Num();++I)
                    {
                        Agents[I].State=I<4?EState::Ground:EState::Out;
                        if(I<4)Agents[I].P=Ground(A.P+Dir(A.Yaw-120.+I*76.)*(I==1?130.:I==2?181.:252.));
                    }
                    Zone();Time+=.87;
                    UI.Map=Index==35;
                }
                if(Index==26){Center=Flat(A.P)+Dir(A.Yaw)*99.;Radius=84.;Time=268.;Phase=4;ZoneStart=256.;ZoneEnd=286.;TargetRadius=44.;Target=Center;Look.Hurt=.48;}
            }
            else
            {
                UI.WaitingForInput=true;
                if(Index==1){A.Yaw=PlaneYaw+97.;A.Pitch=-8.;}
            }
            Look.Aspect=16./10.;
            View(.32);
            if(Index==13)
            {
                V Impact=A.P+Dir(A.Yaw)*10.7+Z(.61);
                Blast(Impact,0,87.,6.2);
                for(int Step=0;Step<10;++Step){Dt=.016666;UpdateFX();}
            }
            if(Index==14)
            {
                DrawPeople();
                Shoot(0,false);
                Look.Head=false;Look.Hit=1.;Look.HitDmg=19.;A.Kick=.82;
                Dt=.024;UpdateFX();
            }
        }
        if(Index>=15&&Index<21&&Rides.IsValidIndex(A.Vehicle))
            Rides[A.Vehicle].Spin=Real*421.;
        if(Index!=13&&Index!=14)View(Delta);
#if WITH_EDITOR
        if(GShaderCompilingManager&&GShaderCompilingManager->GetNumRemainingJobs()>0)
        {
            TestAt=Stamp;Checks=1;return;
        }
#endif
        ++Checks;
        int32 Warm=TestIndex==0?52:26;
        if(Checks>=Warm&&Stamp-TestAt>.4&&!FScreenshotRequest::IsScreenshotRequested())
        {
            const FString Title=FString::Printf(TEXT("Saved/Tests/%s_%d_%s.png"),*Test,Seed,Captions[Index]);
            FString Path=FPaths::ConvertRelativePathToFull(CheckRoot/Title);
            FScreenshotRequest::RequestScreenshot(Path,false,false);
            UE_LOG(LogTemp,Display,TEXT("CAPTURE %s  /  %d frames  %.1f FPS"),*Title,Checks,double(Checks)/(Stamp-TestAt));
            Checks=0;TestAt=Stamp;++TestIndex;
        }
        return;
    }
    if(Test==TEXT("breach"))
    {
        const TCHAR* Captions[]={TEXT("villa"),TEXT("crack"),TEXT("shards"),TEXT("collapse"),TEXT("dust"),TEXT("ruins"),
            TEXT("span"),TEXT("flash"),TEXT("drop"),TEXT("splash"),TEXT("debris"),TEXT("gap")};
        if(TestIndex>=UE_ARRAY_COUNT(Captions)){FPlatformMisc::RequestExit(false);return;}
        UI.NoHUD=true;Armed=false;
        Player().State=EState::Out;
        Plane=V(-4000.,0.,0.);
        bool Bridge=TestIndex>=6&&Bridges.Num();
        int Stage=TestIndex%6;
        V At,TargetP;
        int PlaceId=-1;
        if(!Bridge)
        {
            PlaceId=Buildings.IndexOfByPredicate([](auto& B){return B.Name==TEXT("casita");});
            if(PlaceId<0){FPlatformMisc::RequestExit(false);return;}
            auto& House=Buildings[PlaceId];
            At=House.P+Rot(V(-16.2,5.1,2.77),Dir(House.Heading));
            TargetP=House.P+Z(2.6);
        }
        else
        {
            auto& Cross=Bridges[0];
            int Part=Cross.Sections[Cross.Sections.Num()/2];
            V Mid=Parts[Part].Pos;
            PlaceId=Parts[Part].Structure;
            At=Mid+Side(Cross.Axis)*24.+Cross.Axis*17.+Z(1.71);
            TargetP=Mid+Z(.41);
        }
        Look.P=At;Look.Angles=(TargetP-At).Rotation();Look.Fov=82.;
        if(Checks==0)
        {
            if(Stage==0){FX.Reset();Falls.Reset();Time=0.;}
            if(Stage==1)
            {
                auto Parts0=Buildings[PlaceId].Parts;
                for(int Id:Parts0)if(Bridge||Parts[Id].Kind==EPart::Wall)
                    HitPart(Id,500.,TargetP);
                V FocusP=Bridge?TargetP:TargetP-Dir(Buildings[PlaceId].Heading)*4.1-Z(1.8);
                Blast(FocusP,-1,96.,6.);
            }
            const double Times[]={0.,.07,.42,.69,1.22,4.7};
            while(Time<Times[Stage]-1.e-5)
            {
                Dt=FMath::Min(1./60.,Times[Stage]-Time); Time+=Dt;
                for(auto& L:Items)if(L.Active&&L.DropZ>=0.)DropItem(L);
                Delta=Dt;UpdateFX();DrawFalls();
                for(auto& KV:Scene.Frames)KV.Value.Reset();
            }
        }
        Delta=0.;
#if WITH_EDITOR
        if(GShaderCompilingManager&&GShaderCompilingManager->GetNumRemainingJobs()>0)
        { TestAt=Stamp;Checks=1;return;}
#endif
        ++Checks;
        if(Checks>=26&&Stamp-TestAt>.34&&!FScreenshotRequest::IsScreenshotRequested())
        {
            const FString Title=FString::Printf(TEXT("Saved/Tests/%s_%d_%s.png"),*Test,Seed,Captions[TestIndex]);
            FString Path=FPaths::ConvertRelativePathToFull(CheckRoot/Title);
            FScreenshotRequest::RequestScreenshot(Path,false,false);
            UE_LOG(LogTemp,Display,TEXT("CAPTURE %s / %d falling bodies %d particles"),*Title,Falls.Num(),FX.Num());
            Checks=0;TestAt=Stamp;++TestIndex;
        }
        return;
    }
    if(Test==TEXT("voyage")||Test==TEXT("miraluz")||Test==TEXT("meadow")||Test==TEXT("street"))
    {
        const TCHAR* Captions[]={TEXT("landing"),TEXT("inn"),TEXT("market"),TEXT("pier"),TEXT("caldera"),TEXT("stern"),TEXT("bow"),TEXT("swim"),TEXT("bridge"),TEXT("traffic"),TEXT("underpass"),TEXT("depot"),TEXT("observatory"),TEXT("grove"),TEXT("shore"),TEXT("plains"),TEXT("clouds"),TEXT("gate"),TEXT("grotto"),TEXT("stairs"),TEXT("crown"),TEXT("platform"),TEXT("channel"),TEXT("station"),TEXT("banyan"),TEXT("ancient"),TEXT("steam"),TEXT("rain"),
            TEXT("resort"),TEXT("pool"),TEXT("lobby"),TEXT("stairwell"),TEXT("roof"),TEXT("suite"),TEXT("retreat"),TEXT("west"),TEXT("ruins"),
            TEXT("road"),TEXT("turnoff"),TEXT("verge"),TEXT("meadow"),TEXT("tree"),TEXT("forest"),TEXT("wild"),TEXT("lawn"),TEXT("port"),
            TEXT("avenue"),TEXT("quay"),TEXT("hill"),TEXT("cafe"),TEXT("bikes"),TEXT("shelter"),
            TEXT("vine"),TEXT("brick"),TEXT("crossing"),TEXT("flags"),TEXT("green"),TEXT("overhead"),TEXT("pier")};
        if(Test==TEXT("street")&&TestIndex==0)TestIndex=46;
        if(Test==TEXT("meadow")&&TestIndex>=46){FPlatformMisc::RequestExit(false);return;}
        if(Test==TEXT("miraluz")&&TestIndex>=37){FPlatformMisc::RequestExit(false);return;}
        if(Test==TEXT("meadow")&&TestIndex==0)TestIndex=37;
        if(Test==TEXT("miraluz")&&TestIndex==0)TestIndex=28;
        if(Test==TEXT("voyage")&&TestIndex>=28){FPlatformMisc::RequestExit(false);return;}
        if(TestIndex>=UE_ARRAY_COUNT(Captions)){FPlatformMisc::RequestExit(false);return;}
        UI.NoHUD=true;Armed=false;
        auto& A=Player(); A.State=EState::Out;
        Plane=V(-4000.,0.,0.);
        auto Site=[](const FSite& S,V LocalP){return S.Pos+Rot(LocalP,S.Axis);};
        auto Locate=[&](int Type)->const FSite&
        {
            for(const auto& S:Sites)if(S.Type==Type)return S;
            return Sites[0];
        };
        auto& Port=Sites[0];auto& Town=Locate(4);auto& Wreck=Locate(8);
        V At=Site(Port,V(-65.,39.,42.)),Aim=Port.Pos;double Fov=81.;
        if(TestIndex==1){At=Site(Port,V(-3.,.23,1.58));Aim=Site(Port,V(15.,10.,1.45));}
        if(TestIndex==2){At=Site(Town,V(-29.,-.87,1.56));Aim=Site(Town,V(0.,6.,2.11));}
        if(TestIndex==3){At=Site(Port,V(Port.Size+27.,1.6,1.54));Aim=Site(Port,V(Port.Size+14.,-3.,.48));}
        if(TestIndex==4){At=Site(Wreck,V(25.,-88.,28.));Aim=Wreck.Pos+Z(4.);Fov=86.;}
        if(TestIndex==5){At=Site(Wreck,V(-21.,4.,8.55));Aim=Site(Wreck,V(-39.,5.,8.38));Fov=96.;}
        if(TestIndex==6){At=Site(Wreck,V(29.,8.,12.45));Aim=Site(Wreck,V(9.,3.,5.));}
        if(TestIndex==7&&!Gangways.IsEmpty()){auto& Path=Gangways[0];At=Path[0]+(Path[0]-Path[1]).GetSafeNormal2D()*4.;At.Z=.46;Aim=Path[1];}
        if(TestIndex>=8&&TestIndex<=10&&Bridges.Num())
        {
            const auto& B=Bridges[0];
            Aim=B.Center+Z(1.81);
            if(TestIndex==8) At=Aim+Side(B.Axis)*(B.Count*11.+23.)+B.Axis*(B.Count*5.)+Z(39.);
            if(TestIndex==9) At=B.Center-B.Axis*(8.*B.Count-3.)+Z(1.62);
            if(TestIndex==10){At=B.Center+Side(B.Axis)*21.+B.Axis*6.;At.Z=1.27;Aim.Z=4.;}
        }
        if(TestIndex==11){auto& S=Locate(1);At=Site(S,V(-35.,1.45,1.65));Aim=S.Pos+Z(3.1);}
        if(TestIndex==12){auto& S=Locate(3);At=Site(S,V(47.,-38.,31.));Aim=S.Pos+Z(8.7);}
        if(TestIndex==13)
        {
            for(auto& Piece:Parts)
            {
                if(Piece.Kind!=EPart::Tree||Piece.Pos.Z<7.)continue;
                At=Ground(Piece.Pos+V(-6.3,1.,0.))+Z(1.73);Aim=Piece.Pos+Z(1.98);
                if(Clear(At,At+(Aim-At)*.74))break;
            }
        }
        if(TestIndex==14)
        {
            At=Site(Port,V(Port.Size+46.,62.,-1.11));At.Z=FMath::Max(At.Z,Height(At)+1.62);
            Aim=Site(Port,V(Port.Size-18.,9.,1.2));
        }
        if(TestIndex==15){At=Site(Locate(6),V(69.,47.,11.));Aim=Sites[1].Pos+Z(9.4);}
        if(TestIndex==16){At=V(-178.,-640.,355.);Aim=V(35.,160.,-43.);Fov=99.;}
        if(TestIndex>=17)
        {
            auto& S=Locate(9);
            if(TestIndex==17){At=Site(S,V(26.,-68.,16.7));Aim=S.Pos+Z(13.71);Fov=82.;}
            if(TestIndex==18){At=Site(S,V(-39.,.18,4.14));Aim=Site(S,V(-27.9,-.6,3.68));Fov=94.;}
            if(TestIndex==19){At=Site(S,V(-44.,15.,3.92));Aim=Site(S,V(-27.,9.67,9.));Fov=91.;}
            if(TestIndex==20){At=Site(S,V(-20.1,.22,29.52));Aim=Site(S,V(11.,-.3,26.));Fov=87.;}
            auto& Weather=Locate(10);
            if(TestIndex==21){At=Site(Weather,V(-48.,-85.,33.));Aim=Weather.Pos+Z(12.4);Fov=68.;}
            if(TestIndex==22){At=Site(Weather,V(-45.,0.,1.4));Aim=Site(Weather,V(-3.,0.,4.5));Fov=92.;}
            if(TestIndex==23){At=Site(Weather,V(-21.,0.,13.61));Aim=Site(Weather,V(21.,0.,13.));Fov=86.;}
            if(TestIndex==24||TestIndex==25)
            {
                for(auto& Piece:Parts)
                {
                    if(Piece.Kind!=EPart::Tree||Piece.Shapes.Num()<2)continue;
                    V D=Boxes[Piece.Shapes[0]].Axis;
                    double Dist=TestIndex==24?17.4:5.6;
                    At=Ground(Piece.Pos+Side(D)*Dist+D*1.6)+Z(1.67);
                    Aim=Piece.Pos+Z(TestIndex==24?5.3:2.)+D*1.1;
                    if(Clear(At,At+(Aim-At)*.74))break;
                }
            }
            if(TestIndex==26){At=V(0.,0.,206.);Aim=Scene.Vent-Z(215.);Fov=67.;}
            if(TestIndex>=37)
            {
                if(TestIndex==37||TestIndex==38)
                {
                    if(!Roads.IsEmpty())
                    {
                        const FRoad* Lane=&Roads[0];
                        for(auto& Road:Roads)if(Road.Points.Num()>Lane->Points.Num())Lane=&Road;
                        int K=TestIndex==37?Lane->Points.Num()/2:19;
                        K=FMath::Clamp(K,5,Lane->Points.Num()-1);
                        V F=(Lane->Points[K-3]-Lane->Points[K]).GetSafeNormal2D();
                        At=Lane->Points[K]+Side(F)*2.41;
                        At.Z=Floor(At,At.Z+1.25,.25)+1.59;
                        Aim=Lane->Points[K-5];
                        Aim.Z=Floor(Aim,Aim.Z+1.25,.25)+1.23;Fov=86.;
                    }
                }
                if(TestIndex>=39&&TestIndex<=43)
                {
                    for(auto& Piece:Parts)
                    {
                        if(Piece.Kind!=EPart::Tree||Piece.Pos.Z<7.||Piece.Shapes.Num()<1)continue;
                        V D=Boxes[Piece.Shapes[0]].Axis;
                        if(TestIndex>=41&&TestIndex<=42&&Piece.Shapes.Num()<2)continue;
                        double Dist=TestIndex==40?3.5:TestIndex==41?5.6:TestIndex==42?13.5:8.31;
                        V Point=Ground(Piece.Pos+Side(D)*Dist+D*1.6);
                        At=Point+Z(TestIndex==40?.36:1.67);
                        Aim=TestIndex==39?Ground(Point-Side(D)*1.99):TestIndex==40?Ground(Point+D*4.8)+Z(.54):
                            TestIndex==43?Ground(Point+Side(D)*13.2)+Z(1.17):Piece.Pos+Z(TestIndex==41?2.:3.11)+D*1.1;
                        if(Clear(At,At+(Aim-At)*.74))break;
                    }
                }
                if(TestIndex==44){At=Site(Town,V(-29.,-.87,1.56));Aim=Site(Town,V(0.,6.,2.11));}
                if(TestIndex==45){At=Site(Port,V(-65.,39.,42.));Aim=Port.Pos;}
                if(TestIndex==46){At=Site(Town,V(-29.,-.87,1.56));Aim=Site(Town,V(0.,6.,2.11));}
                if(TestIndex==47){At=Site(Port,V(-5.,.04,1.62));Aim=Site(Port,V(15.,10.,1.45));}
                if(TestIndex==48){At=Site(Locate(6),V(23.,.28,1.64));Aim=Site(Locate(6),V(-13.,-4.1,2.52));}
                if(TestIndex>=49&&TestIndex<=56)
                {
                    const TCHAR* Subject[]={TEXT("cafe"),TEXT("bikes"),TEXT("shelter"),TEXT("vines"),TEXT("walk_brick"),TEXT("walk_drop"),TEXT("pennants"),TEXT("thicket")};
                    for(const auto& House:Buildings)
                    {
                        if(House.Name!=Subject[TestIndex-49])continue;
                        V D=Dir(House.Heading);
                        V F=Side(D);
                        double Dist=TestIndex==50?4.3:TestIndex==52?5.8:TestIndex>=53?2.54:7.56;
                        At=House.P-D*Dist+F*Dist*.49+Z(TestIndex>=53?.84:1.67);
                        Aim=House.P+Z(TestIndex<=52?1.13:TestIndex==56?.56:.19);
                        if(TestIndex==55){At=House.P-D*9.67-F*5.-Z(4.98);Aim=House.P-Z(2.84);}
                        Fov=TestIndex==50?64.:80.;
                        if(Clear(At,At+(Aim-At)*.83))break;
                    }
                }
                if(TestIndex==57){At=Site(Town,V(-33.,4.,21.));Aim=Site(Town,V(0.,.2,0.));Fov=90.;}
                if(TestIndex==58){At=Site(Port,V(26.,-1.,1.57));Aim=Site(Port,V(-6.,-7.5,2.37));Fov=87.;}
            }
            if(TestIndex>=28&&TestIndex<=36)
            {
                auto& Hotel=Locate(11);
                auto Camera=[&](V P,V Q,double Lens){At=Site(Hotel,P);Aim=Site(Hotel,Q);Fov=Lens;};
                if(TestIndex==28)Camera(V(-62.,26.,24.),V(-6.,0.,6.),66.);
                if(TestIndex==29)Camera(V(-30.8,-6.27,1.72),V(-5.,1.,4.91),90.);
                if(TestIndex==30)Camera(V(-12.4,.12,1.92),V(3.,1.43,2.4),93.);
                if(TestIndex==31)Camera(V(-7.3,7.97,1.83),V(7.,8.15,5.55),89.);
                if(TestIndex==32)Camera(V(-10.315,-8.92,15.31),V(-27.,7.63,7.8),85.);
                if(TestIndex==33)Camera(V(-1.5,-17.316,6.229),V(-4.614,-13.714,5.803),84.);
                if(TestIndex==34)Camera(V(-12.,72.,34.26),V(-18.,-7.9,1.32),72.);
                if(TestIndex>=35)
                {
                    Camera(V(-54.,-21.,13.63),V(-3.,-4.3,4.52),71.);
                    if(Checks==0)
                    {
                        int HotelId=Buildings.IndexOfByPredicate([](const FStructure& B){return B.Name==TEXT("hotel");});
                        if(HotelId>=0)
                        {
                            Falls.Reset();Time=84.;
                            HitPart(Buildings[HotelId].Parts[TestIndex==35?3:0],2400.,Hotel.Pos);
                            for(int I=0;I<112;++I){Dt=.016666;UpdateFX();}
                        }
                    }
                }
            }
            if(TestIndex==27)
            {
                At=Site(Port,V(-15.,.26,1.63));Aim=Site(Port,V(15.,10.,2.83));
                Time=345.;Radius=8.;Center=Flat(At)+Port.Axis*128.;
            }
        }
        Look.P=At;Look.Angles=(Aim-At).Rotation();Look.Fov=Fov;
#if WITH_EDITOR
        if(GShaderCompilingManager&&GShaderCompilingManager->GetNumRemainingJobs()>0)
        { TestAt=Stamp;Checks=0;return;}
#endif
        ++Checks;
        if(Checks>=38&&Stamp-TestAt>(TestIndex==36?2.45:.45)&&!FScreenshotRequest::IsScreenshotRequested())
        {
            const FString Title=FString::Printf(TEXT("Saved/Tests/%s_%d_%s.png"),*Test,Seed,Captions[TestIndex]);
            FString Path=FPaths::ConvertRelativePathToFull(CheckRoot/Title);
            FScreenshotRequest::RequestScreenshot(Path,false,false);
            UE_LOG(LogTemp,Display,TEXT("CAPTURE %s / %s"),*Title,*Look.P.ToString());
            Checks=0;TestAt=Stamp;++TestIndex;
        }
        return;
    }
    if(Test==TEXT("survey")||Test==TEXT("hold"))
    {
        UI.NoHUD=true;
        const FSite& S=Sites[0];
        V Area=S.Pos;
        const TCHAR* Captions[]={TEXT("hold"),TEXT("air"),TEXT("coast"),TEXT("sea"),TEXT("village"),TEXT("ridge")};
        if(TestIndex>=UE_ARRAY_COUNT(Captions)||(Test==TEXT("hold")&&TestIndex>0)){FPlatformMisc::RequestExit(false);return;}
        Watch().State=TestIndex==0?EState::Flight:EState::Chute;
        if(TestIndex==0)
        {
            PlaneYaw=0.;
            Plane=V(-52.,0.,325.);
            Look.P=Plane+V(-1.05,0,1.63);
            Look.Angles=R(-8.,180.,0.);
            Look.Fov=101.;
        }
        else
        {
            V Aim=V::ZeroVector;
            if(TestIndex==1){Look.P=V(-118.,-707.,429.);Aim=V(0.,-220.,24.);}
            if(TestIndex==2){Look.P=Area+S.Axis*194.+Side(S.Axis)*111.+Z(102.);Aim=Area;}
            if(TestIndex==3){Look.P=Area+S.Axis*(S.Size+17.)+Z(1.7);Aim=Look.P+Rot(V(-.35,.9,-.08),S.Axis);}
            if(TestIndex==4){Look.P=Area+Side(S.Axis)*2.8+Z(1.63);Aim=Look.P+Rot(V(.9,.48,-.02),S.Axis);}
            if(TestIndex==5){Look.P=Ground(Sites[6%Sites.Num()].Pos)+Z(7.);Aim=V(300,90,-40);}
            Look.Angles=(Aim-Look.P).Rotation();
            Look.Fov=94.;
        }
#if WITH_EDITOR
        if(GShaderCompilingManager&&GShaderCompilingManager->GetNumRemainingJobs()>0)
        {
            if(Frame%120==0)UE_LOG(LogTemp,Display,TEXT("CHECK awaiting %d shader jobs"),GShaderCompilingManager->GetNumRemainingJobs());
            TestAt=Stamp;Checks=0;return;
        }
#endif
        ++Checks;
        if(Checks>=52&&Stamp-TestAt>.8)
        {
            if (TestIndex==0) if(ISM** I=Scene.Actors.Find(TEXT("fleet_cabin"))){T Q; (*I)->GetInstanceTransform(0,Q,true);UE_LOG(LogTemp, Display,TEXT("TIDE actor %s  cabin %s  size %s"),*Owner->GetActorTransform().ToString(),*Q.ToString(),*(*I)->Bounds.GetBox().ToString());}
            const FString Title=FString::Printf(TEXT("Saved/Tests/%s_%d_%s.png"),*Test,Seed,Captions[TestIndex]);
            FString Path=FPaths::ConvertRelativePathToFull(CheckRoot/Title);
            FScreenshotRequest::RequestScreenshot(Path,false,false);
            UE_LOG(LogTemp,Display,TEXT("CAPTURE %s  /  %d frames  %.1f FPS at %s  angles %s"),*Title,Checks,double(Checks)/(Stamp-TestAt),*Look.P.ToString(),*Look.Angles.ToString());
            Checks=0;TestAt=Stamp;++TestIndex;
        }
    }
}
}
