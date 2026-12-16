#include "TideWorld.h"
#include "Landing.h"
#include "HeliosAccess.h"
#include "Boarding.h"
#include "Tuning.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"

namespace Tide
{
namespace
{
constexpr int ZoneCount=6;
constexpr double Sizes[]={789.,532.,324.,165.,65.,0.};
constexpr double Quiet[]={53.,33.,26.,19.,14.,11.};
constexpr double Squeeze[]={61.,53.,43.,37.,30.,41.};
}
void FMatch::Begin()
{
    static const TCHAR* Calls[]={
        TEXT("YOU"),TEXT("Drift"),TEXT("Kelpie"),TEXT("Ion"),TEXT("Vector"),TEXT("Keel"),TEXT("Echo"),
        TEXT("Pearl"),TEXT("Kestrel"),TEXT("Cove"),TEXT("Monsoon"),TEXT("Nomad"),TEXT("Index"),TEXT("Floe"),
        TEXT("Pilot"),TEXT("Sol"),TEXT("Cobalt"),TEXT("Breeze"),TEXT("Ember"),TEXT("Delta"),TEXT("Quill"),
        TEXT("Nimbus"),TEXT("Koa"),TEXT("Flux"),TEXT("Calypso"),TEXT("Arc"),TEXT("Atlas"),TEXT("Marlow"),
        TEXT("Signal"),TEXT("Skiff"),TEXT("Nix"),TEXT("Vale"),TEXT("Crux"),TEXT("Zinc"),TEXT("Spray"),TEXT("Wisp")
    };
    static_assert(UE_ARRAY_COUNT(Calls)==Pilots);
    int Welcome=0;double Best=-1.e6;
    for(int I=0;I<Sites.Num();++I)
    {
        if(!Sites[I].Port)continue;
        V F=Sites[I].Pos.GetSafeNormal2D();
        double Score=Hash(Seed+I*720)*.42+Sites[I].Pos.Size2D()/1100.-FMath::Abs((F|Scene.SunDirection)-.1)*.39;
        if(Sites[I].Type==1)Score+=.21;
        if(Score>Best){Best=Score;Welcome=I;}
    }
    JumpDeadline=31.;
    PlaneYaw=Sites.IsEmpty()?180.:AngleTo(Sites[Welcome].Pos)+180.;
    FlightDir=Dir(PlaneYaw);
    Drift=V::ZeroVector;
    Plane=FlightDir*(-149.)+Z(307.);
    Agents.SetNum(Pilots);
    Approach::FPlan Destinations(*this);
    Alive=Pilots;
    for(int i=0;i<Agents.Num();++i)
    {
        FPilot& Who=Agents[i];
        Who.Name=Calls[i]; Who.P=Plane;Who.Yaw=R::NormalizeAxis(PlaneYaw+180.);
        Who.Pitch=-10.; Who.Skill=Roll(.32,.94);
        Who.Style=SimRNG.RandRange(0,3);
        Who.State=EState::Flight;
        Who.Join=Roll(0.,2.);
        Who.StepAt=Roll(.15,1.);
        if(!Sites.IsEmpty())
        {
            int32 Dest=Destinations.District(i,Who.Style,Seed);
            auto& Site=Sites[Dest];
            Who.Goal=Ground(Site.Pos+Dir(Roll(0,360))*Roll(2.,Site.Size*.68));
            if(Site.Type>=8&&!Site.Entries.IsEmpty())
                Who.Goal=Site.Entries[SimRNG.RandRange(0,Site.Entries.Num()-1)];
            Who.Goal=Approach::Target(*this,i,Site,Who.Goal);
            double Along=Who.Goal|FlightDir;
            Who.JumpAt=FMath::Clamp((Along+145.)/27.+Roll(-5.,3.5),Roll(.5,6.),JumpDeadline-1.);
        }
    }
    Boarding::Dispatch(Agents,JumpDeadline);
    ZoneStart=Quiet[0];ZoneEnd=ZoneStart+Squeeze[0];
    TArray<int32,TInlineAllocator<24>> Inland;
    for(int I=0;I<Sites.Num();++I)
        if(Sites[I].Type<8||Sites[I].Type==11)Inland.Add(I);
    int32 Last=Inland.Num()?Inland[SimRNG.RandRange(0,Inland.Num()-1)]:0;
    Final=Sites.Num()?Flat(Sites[Last].Pos):V(123,62,0);
    if(Final.Size2D()>669.)Final=Final.GetSafeNormal2D()*607.;
    if(Height(Final)<1.&&Sites.Num())
    {
        for(const auto& Site:Sites)
            if(!Site.Port&&Site.Type<8&&Site.Pos.Size2D()<650.){Final=Flat(Site.Pos);break;}
    }
    Target=Final*.31+Dir(Roll(0,360))*Roll(19.,76.);
    TargetRadius=Sizes[0];
    Forecast();
    PlanNextEye();
    Apex.Ascent=Spout.Scheduled?FMath::Max(17.,Spout.Arrival-21.):39.+Hash(uint32(Seed)+4516u)*29.;
    Lightning=0;NextBolt=79.;SupplyAt=68.;ResultAt=-1;SavedRound=false;LastHint=-10;
    Freight={};Signals.Reset();SignalTime=-100.;NextSweep=0.;
    Look.Yaw=Player().Yaw;Look.Pitch=Player().Pitch;
    Armed=Automated; UI.WaitingForInput=!Armed;
    History={};
    if(!SkipDraw){History.Frames.Reserve(1872);RecordCourse();}
    for(auto& Pilot:Agents)Pilot.LastP=Pilot.P;
    UE_LOG(LogTemp,Display,TEXT("RIPTIDE flight %.0f  /  %s  /  finish %s"),PlaneYaw,*IslandName,*Final.ToString());
}

void FMatch::StepGame(double Seconds,const FInput& Command)
{
    Dt=Seconds;
    Intro+=Dt;
    if(!Armed)
    {
        // The crew waits for a deliberate input. The first jump can happen immediately.
        Armed=Command.Jump||Command.Fired||Command.Action||Command.Run||FMath::Abs(Command.Forward)+FMath::Abs(Command.Right)>.1;
        UI.WaitingForInput=!Armed;
        if(!Armed)
        {
            Plane=FlightDir*(-149.+15.*FMath::Sin(Intro*.24))+Z(307.+1.9*FMath::Sin(Intro*.52));
            Player().P=Plane;
            Player().Yaw=R::NormalizeAxis(Player().Yaw+Command.MouseX);
            Player().Pitch=FMath::Clamp(Player().Pitch+Command.MouseY,-84.,81.);
            return;
        }
        Drift=Plane-(FlightDir*(-149.)+Z(307.));
    }
    if(Ended)
    {
        UpdateDebris();
        UpdateFX();
        return;
    }
    Time+=Dt;
    Plane=FlightDir*(-149.+Time*27.4)+Z(307.+3.6*FMath::Sin(Time*.35))+Drift*Step(3.,0.,Time);
    if(Time>JumpDeadline)Plane+=Z(FMath::Min(138.,(Time-JumpDeadline)*4.8));
    AdvanceHelios();
    Balloon();
    Zone();
    if(Ended)return;
    AdvanceGale();
    UpdateTransit();
    for(int32 Index=0;Index<Agents.Num();++Index)
    {
        auto& A=Agents[Index];
        if(!A.Alive())continue;
        FInput Cmd=Index==0?Command:Bot(Index);
        A.Wish=V(Cmd.Aim?1.:0.,Cmd.Right,Cmd.Forward);
        A.Yaw=R::NormalizeAxis(A.Yaw+Cmd.MouseX);
        A.Pitch=FMath::Clamp(A.Pitch+Cmd.MouseY,-88.,85.);
        A.Cool=FMath::Max(0.,A.Cool-Dt);
        A.Boost=FMath::Max(0.,A.Boost-Dt);
        A.Kick=Damp(A.Kick,0.,15.,Dt);
        A.SwapTimer=FMath::Max(0.,A.SwapTimer-Dt);
        A.HealFx=FMath::Max(0.,A.HealFx-Dt);
        if(A.State==EState::Flight)
        {
            A.P=Plane;
            if(!SkipDraw&&A.CabinSeat>=0&&Watch().State==EState::Flight)
            {
                double Left=A.JumpAt-Time;
                Boarding::FRoute Path(A.CabinSeat,Left);
                auto At=[&](double When){return Left<=When&&Left+Dt>When;};
                V Foot=Plane+Rot(Path.P,FlightDir);
                double Pitch=.88+.16*Hash(317*Index);
                if(A.CabinSeat<6&&At(Path.Start+.53))
                    Sound(TEXT("equip"),Foot+Z(1.2),.21,Pitch);
                if((At(.14)||At(.37)||At(.57)||At(.78))&&Left<=Path.Start)
                    Sound(TEXT("step_metal"),Foot,.32,Pitch);
            }
            if(Cmd.Jump||Cmd.Fired||Time>=JumpDeadline||((Index>0||Automated)&&Time>=A.JumpAt))Drop(Index);
            continue;
        }
        if(A.State==EState::Dive||A.State==EState::Chute)
        {
            Glide(Index,Cmd);
            continue;
        }
        if(A.Mantle.Active()){TraverseLedge(Index,Cmd);continue;}
        if(Index==0&&!Automated)FindPrompt();
        if(A.Tram>=0)TravelTransit(Index,Cmd);
        else if(A.Vehicle!=-1)Drive(Index,Cmd);
        else
        {
            if(SeaAccess::Catch(*this,A,Cmd,Index)||RideSpring(A,Cmd,Index)||RideGale(A,Cmd,Index))continue;
            bool AutoRead=Index>0||Automated;
            if((Cmd.Action||AutoRead)&&ForecastPanel(A,AutoRead)&&
                (AutoRead||(NextItem==-1&&NextRide==-1&&NextStop==-1)))
            {
                ReadForecast(Index);
            }
            else if(Cmd.Action)
            {
                int32 Item=Index==0&&!Automated?NextItem:A.Interest;
                int32 Vehicle=Index==0&&!Automated?NextRide:A.SeekVehicle;
                int32 StopId=Index==0&&!Automated?NextStop:A.WantStop;
                if(StopId>=0)BoardTransit(Index,StopId);
                else if(Vehicle!=-1&&Item==-1)Board(Index,Vehicle);
                else if(Items.IsValidIndex(Item)&&Items[Item].Active)
                {
                    V Grab=Items[Item].P;
                    Take(Index,Item);
                    if(!Index&&!Automated&&!Items[Item].Active)
                    {
                        A.InteractAt=Time;A.ReachItem=Grab;
                    }
                }
            }
            if(A.Vehicle<0&&A.Tram<0)
            {
                Walk(Index,Cmd);
                if(A.Alive()&&A.Ladder<0&&!A.Submerging&&!A.Mantle.Active())ProcessGear(Index,Cmd);
            }
        }
        if(A.P.ContainsNaN()||A.P.Z< -26.)
        {
            A.P=Ground(Sites[0].Pos);
            A.P.Z=FMath::Max(0.,A.P.Z)+1.;
            A.Velocity=V::ZeroVector;
        }
    }
    for(int32 I=0;I<Rides.Num();++I) if(Rides[I].Active)MoveRide(I);
    UpdateDebris();
    StepDiscs();
    for(int32 I=Orbs.Num()-1;I>=0;--I)
    {
        auto& O=Orbs[I];
        O.Life-=Dt;
        O.Velocity.Z-=7.9*Dt;
        V Move=O.Velocity*Dt;
        FTrace Contact=Cast(O.P,Move,Move.Size()+.056,O.Owner,true,true);
        V Next=Contact.Hit?Contact.Point:O.P+Move;
        Trail(O.P,Next,RGB(0xff7840),.175,.166);
        O.P=Next;
        if(Contact.Hit||O.Life<=0.)
        {
            FOrb Copy=O;
            Orbs.RemoveAtSwap(I);
            Blast(Copy.P,Copy.Owner,Copy.Power,Copy.Radius);
        }
    }
    for(auto& It:Items)
    {
        if(!It.Active)continue;
        if(It.DropZ>=0.)DropItem(It);
        if(It.Fall<=0.)continue;
        FallSupply(It);
    }
    UpdateFX();
    if(Alive<=1&&!Ended)FinishRound();
    else if(!Ended&&Time>=History.Next)RecordCourse();
    if(!Player().Alive()&&Focus!=0&&!Watch().Alive())
    {
        for(int I=1;I<Agents.Num();++I) if(Agents[I].Alive()){Focus=I;break;}
    }
}

void FMatch::PlanNextEye()
{
    Apex.NextRadius=Phase+1<ZoneCount?Sizes[Phase+1]:.0;
    if(Apex.NextRadius<1.)
    {
        Apex.Projected=Target+(Final-Target).GetClampedToMaxSize(TargetRadius*.86);
        return;
    }
    // Forecasts and the ring share a single sample. Downloading the data
    // can never reroll the outcome, even if the observatory is destroyed.
    V Bias=Dir(Roll(.0,360.))*Roll(.0,Apex.NextRadius*.29);
    Apex.Projected=Target+(Final+Bias-Target).GetClampedToMaxSize((TargetRadius-Apex.NextRadius)*.84);
}

void FMatch::Zone()
{
    if(Time>=ZoneStart)
    {
        double U=Smooth((Time-ZoneStart)/(ZoneEnd-ZoneStart));
        Radius=Mix(OldRadius,TargetRadius,U);Center=OldCenter+(Target-OldCenter)*U;
    }
    if(Time>=ZoneEnd&&Phase<ZoneCount-1)
    {
        ++Phase;
        OldCenter=Center;OldRadius=Radius;TargetRadius=Sizes[Phase];
        ZoneStart=Time+Quiet[Phase]*(Alive<=4?.40:Alive<=8?.74:1.);ZoneEnd=ZoneStart+Squeeze[Phase];
        Target=Apex.Projected;
        if(TargetRadius<1.)Final=Target;
        PlanNextEye();
        Tell(Phase>=4?TEXT("FINAL FRONT"):TEXT("EYE SHIFTED"),TEXT("New safe area marked"),2.5,RGB(0x86e7fc));
        Sound(TEXT("zone"),Player().P,.83,1.,true);
    }
    if(Time>=ZoneStart&&Time-Dt<ZoneStart)
    {
        Tell(TEXT("STORM CLOSING"),TEXT("Move into the eye"),2.6,RGB(0xffbb60));
        Sound(TEXT("zone"),Player().P,.84,.83,true);
    }
    // With only a few contenders left, the offshore dish broadcasts an
    // old position snapped to a 72 m grid square. Everyone, including
    // the AI, receives the same cells and never a live tracking marker.
    if(Alive<=4&&Alive>=2&&Time>96.&&Time>=NextSweep&&Radius>91.)
    {
        constexpr double CellWidth=72.;
        auto Snap=[](double P){return (FMath::FloorToDouble(P/CellWidth)+.5)*CellWidth;};
        SignalTime=Time;
        NextSweep=Time+(Alive==2?17.:24.);
        Signals.Reset();
        for(int I=0;I<Agents.Num();++I)
        {
            const auto& A=Agents[I];
            if(A.Alive())Signals.Add({V(Snap(A.P.X),Snap(A.P.Y),0.),I});
        }
        Tell(TEXT("EYEWALL SCAN"),TEXT("Last known sectors on the map"),2.75,RGB(0xffad6c));
        Sound(TEXT("mark"),Watch().P,.86,.72,true);
    }
    if(Time>NextBolt)
    {
        Lightning=1.;
        NextBolt=Time+Roll(7.,23.);
        V Arc=Center+Dir(Roll(0,360))*Radius;
        Arc.Z=FMath::Max(Height(Arc),0.);
        for(int I=0;I<26;++I)
        {
            V Next=Arc+Z(Roll(8.,22.))+Dir(Roll(0,360))*Roll(2.,12.);
            Trail(Arc,Next,C(.47,.81,1.),Roll(1.,2.8),.24);
            Arc=Next;
        }
        Sound(TEXT("thunder"),Arc,.82,Roll(.85,1.12));
    }
    else Lightning=Damp(Lightning,0.,7.4,Dt);
    Resupply();
    for(int32 I=0;I<Agents.Num();++I)
    {
        auto& A=Agents[I];
        if(!A.Alive()||A.State==EState::Flight)continue;
        if(V::Dist2D(A.P,Center)>Radius||Radius<=.05)
        {
            double Damage=Radius<=.05?38.:2.25+Phase*1.35;
            if(Time<=ZoneStart&&Phase==0)continue;
            A.HP-=Damage*Dt;
            if(I==0)Look.Hurt=FMath::Max(.245,Look.Hurt);
            if(A.HP<=0)Eliminate(I,Time-A.LastHit<7.?A.LastSource:-1);
        }
    }
}

void FMatch::Eliminate(int32 Who,int32 By)
{
    FPilot& Victim=Agents[Who];
    if(!Victim.Alive())return;
    if(Alive<=1){Victim.HP=FMath::Max(1.,Victim.HP);return;}
    if(Victim.Vehicle>=0)Exit(Who);
    if(Victim.Tram>=0)LeaveTransit(Who,true);
    Victim.WaitStop=-1;Victim.Mantle.Shape=-1;
    Victim.HP=0;Victim.State=EState::Out; Victim.Rank=Alive--; Victim.LostTo=By; Victim.Down=Time;
    Victim.Velocity=V::ZeroVector;
    const bool Credited=Agents.IsValidIndex(By)&&By!=Who;
    if(Credited)Agents[By].Kills++;
    FString Cause=Credited?Agents[By].Name:TEXT("STORM");
    Events.Insert(FEvent{Cause,Victim.Name,Credited?Agents[By].Held().Id:-1,Time,Who==0||By==0},0);
    if(Events.Num()>6)Events.Pop();
    Burst(Victim.P+Z(.96),RGB(0x89e2fa),3,1.14);
    Sound(TEXT("out"),Victim.P,.91,1.);
    for(int N=0;N<2;++N)
    {
        if(Victim.Gear[N].Id==-1)continue;
        V P=Victim.P+Dir(135.+N*170.)*.74;
        P.Z=FMath::Max(FMath::Max(0.,Floor(P,Victim.P.Z+1.)),Victim.P.Z)+.18;
        SpawnItem(ELoot::Blaster,P,Victim.Gear[N].Id,Victim.Gear[N].Level);
    }
    SpawnItem(ELoot::Power,Victim.P+Z(.21),0,0,45);
    if(Victim.Medkits>0)SpawnItem(ELoot::Medical,Victim.P+V(.34,.45,.22),0,0,1);
    SettleLoot(Victim.P,1.28);
    if(By==0&&Who!=0)
    {
        Look.Kill=1.;
        Feed={TEXT("ELIMINATED"),Victim.Name,Time+2.25,RGB(0xffcb70)};
        Sound(TEXT("confirm"),Victim.P,.82,1.,true);
    }
    if(Who==0)
    {
        ResultAt=Time;
        Focus=Credited?By:0;
        if(Focus==0)for(int I=1;I<Agents.Num();++I)if(Agents[I].Alive()){Focus=I;break;}
        UI.Map=false; UI.Instructions=false;
        Sound(TEXT("defeat"),Victim.P,1.,1.,true);
        UpdateStats();
    }
}
void FMatch::FinishRound()
{
    Ended=true; Finish=Time;
    for(int I=0;I<Agents.Num();++I)if(Agents[I].Alive()){Winner=I;Agents[I].Rank=1;break;}
    if(Winner>=0)Focus=Winner;
    if(Winner==0)
    {
        UpdateStats();
        Sound(TEXT("victory"),Player().P,1.,1.,true);
        Look.Hurt=0;
    }
    UI.Map=false;UI.Instructions=false;
    RecordCourse(true);
    UE_LOG(LogTemp,Display,TEXT("RIPTIDE finish %.1f  winner %d  placement %d  kills %d"),Time,Winner,Player().Rank,Player().Kills);
}
void FMatch::UpdateStats()
{
    if(Automated||SavedRound||!Test.IsEmpty())return;
    SavedRound=true;
    CareerMatches++;
    CareerKills+=Player().Kills;
    if(Player().Rank==1)CareerWins++;
    CareerBest=FMath::Max(CareerBest,Player().Kills);
    SaveSettings();
}
}
