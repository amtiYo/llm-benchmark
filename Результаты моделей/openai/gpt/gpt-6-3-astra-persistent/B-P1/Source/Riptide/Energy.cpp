#include "TideWorld.h"
#include "Tuning.h"

namespace Tide
{
void FMatch::ProcessGear(int32 Who,const FInput& Cmd)
{
    auto& A=Agents[Who];
    const bool Human=Who==0&&!Automated;
    if(Human)
    {
        bool Stop=Cmd.Fire||Cmd.Fired||Cmd.Aim||Cmd.Heal||Cmd.Action||Cmd.Reload||Cmd.Jump||Cmd.Ability||
            Cmd.Swap>=0||A.Load>0.||A.Med>0.||A.SwapTimer>0.||A.Sprinting||A.Slide>0.||A.Wet||A.Held().Id<0;
        bool Busy=Time-A.InspectStart<2.45&&A.InspectStart>A.InspectCancel;
        if(Busy&&(Stop||Cmd.Inspect||A.LastHit>A.InspectStart))A.InspectCancel=Time;
        if(Busy&&A.InspectStart>A.InspectCancel&&A.Held().Id>=0)
        {
            static const FName Details[]={TEXT("view_surge"),TEXT("view_breaker"),TEXT("view_prism"),TEXT("view_vortex"),TEXT("view_loop")};
            constexpr double Contact[]={.843,.693,.933,1.036,1.058};
            constexpr double Beats[]={1.077,1.054,1.161,1.208,1.26};
            auto At=[&](double T0){return Time>=A.InspectStart+T0&&Time-Dt<A.InspectStart+T0;};
            int Id=A.Held().Id;
            if(At(Contact[Id]-.034))Sound(TEXT("adjust"),A.P,.52,1.06,true);
            if(At(Beats[Id]))Sound(Details[Id],A.P,.81,1.,true);
            if(At(2.26))Sound(TEXT("settle"),A.P,.64,.97,true);
        }
        if(!Busy&&Cmd.Inspect&&!Stop)
        {
            A.InspectStart=Time;Sound(TEXT("equip"),A.P,.36,1.22,true);
        }
    }
    if(Cmd.Swap>=0&&Cmd.Swap<2&&Cmd.Swap!=A.Slot&&A.Gear[Cmd.Swap].Id!=-1)
    {
        A.Slot=Cmd.Swap;
        A.Load=0.;A.Med=0.; A.SwapTimer=.37;A.Cool=.16;
        Sound(TEXT("equip"),A.P,.66,Roll(.93,1.14),Human);
    }
    FGear& Held=A.Held();
    const auto& K=Kit(Held.Id);
    A.Spring=Damp(A.Spring,0.,20.,Dt);
    A.Recoil=Damp(A.Recoil,0.,9.,Dt)+A.Spring*Dt;
    A.YawSpring=Damp(A.YawSpring,0.,12.,Dt);
    if(Cmd.Ability&&A.Boost<=0.)
    {
        V Eye=A.Eyes();V Axis=A.AimVector();
        FTrace Trace=Cast(Eye,Axis,24.,Who,true,true);
        V At=Trace.Point;At.Z=FMath::Max(Height(At)+.15,At.Z);
        Trail(Eye+Axis*.42-Z(.17),At,RGB(0x71f6ff),.137,.19);
        Burst(At,RGB(0x74eeff),3,2.);
        A.Boost=14.;A.Med=0;A.Load=0.;
        Blast(At,Who,66.,6.2);
        if(Human)
        {
            Look.Shake=FMath::Max(Look.Shake,.41);
            Sound(TEXT("pulse"),A.P,.87,1.,true);
        }
        if(!A.Alive())return;
    }
    if(Cmd.Heal&&A.Med<=0.)
    {
        if(A.Medkits>0&&A.HP<99.5)
        {
            A.Med=2.12;A.Load=0.;
            Sound(TEXT("aid"),A.P,.66,.97,Human);
        }
        else if(Human)Tell(A.Medkits<1?TEXT("NO PATCHES"):TEXT("FULL HEALTH"),TEXT(""),1.);
    }
    if(A.Med>0.)
    {
        A.Med-=Dt;
        if(Cmd.Fire)A.Med=0.;
        else if(A.Med<=0.)
        {
            A.HP=FMath::Min(100.,A.HP+61.);
            --A.Medkits;A.HealFx=1.;
            Sound(TEXT("pickup"),A.P,.8,1.2,Human);
            if(Human)Look.Heal=1.;
        }
        if(A.Med>0.)return;
    }
    if(Held.Id<0)
    {
        if(Human&&Cmd.Fired&&Time-LastHint>1.8)
        {
            LastHint=Time;
            Tell(TEXT("FIND A BLASTER"),TEXT("E  Take gear   /   Q  Pulse"),2.1);
        }
        return;
    }
    if(A.Load>0.)
    {
        A.Load-=Dt;
        if(A.Load<=0.)
        {
            int32 Units=FMath::Min(K.Capacity-Held.Charges,A.Energy);
            A.Energy-=Units;Held.Charges+=Units;A.Load=0.;
            if(Human)Sound(TEXT("lock"),A.P,.7,.98+Held.Id*.05,true);
        }
        return;
    }
    if((Cmd.Reload||(Held.Charges==0&&A.Cool<=.06))&&Held.Charges<K.Capacity&&A.Energy>0)
    {
        A.Load=K.SwapTime;A.Recharge=A.Load;
        Sound(Human?TEXT("transfer"):TEXT("cell"),A.P,Human?.81:.68,1.42/K.SwapTime,Human);
        return;
    }
    if(A.Cool<=0.&&A.SwapTimer<.2&&(Cmd.Fire||Cmd.Fired))
    {
        if(Held.Charges>0)
        {
            Shoot(Who,false);
        }
        else if(Human&&Cmd.Fired)
        {
            Sound(TEXT("dry"),A.P,.69,1.,true);
            Tell(TEXT("NO CELLS"),TEXT("Swap gear or find power cells"),1.7);
        }
    }
}

void FMatch::Shoot(int32 Who,bool Mounted)
{
    auto& A=Agents[Who];
    bool Human=Who==0&&!Automated;
    auto& Hand=A.Held();
    double Up=1.+.093*Hand.Level;
    FVehicle* Unit=Mounted?&Rides[A.Vehicle]:nullptr;
    int Type=Mounted?(Unit->Kind==EVehicle::Jet||Unit->Kind==EVehicle::Bike||Unit->Kind==EVehicle::Ray?0:3):Hand.Id;
    const FKit& K=Kit(Type);
    C Hue=Mounted?RGB(0xffac61):RGB(K.Color);
    V Direction=R(A.Pitch+A.Recoil,A.Yaw+A.YawSpring,0).Vector();
    V Eye=A.Eyes();
    V Outlet=Eye+Direction*.72+Side(Dir(A.Yaw))*.14-Z(.16);
    if(Mounted)
    {
        T Mount(R(Unit->Pitch,Unit->Yaw,Unit->Roll),Unit->P);
        bool Alternate=A.Shots%2;
        V Tip=Unit->Kind==EVehicle::Ray?V(2.264,.993,.839):Unit->Kind==EVehicle::Bike?V(.798,.219,1.14):Unit->Kind==EVehicle::Rover?V(2.12,.68,1.196):Unit->Kind==EVehicle::Boat?V(2.01,.831,1.072):V(2.91,1.317,1.093);
        if(Alternate)Tip.Y*=-1.;
        Outlet=Mount.TransformPosition(Tip);
        Eye=Unit->P+Z(Unit->Kind==EVehicle::Jet?1.99:1.75);
        if(Human)
        {
            V Sight=Look.Angles.Vector();
            auto Point=Cast(Look.P,Sight,525.,Who,true,true);
            Direction=(Point.Point-Eye).GetSafeNormal(1.e-6,Sight);
        }
    }
    else if(Human)
    {
        if(V::DistSquared(Look.Muzzle,Eye)<4.)Outlet=Look.Muzzle;
        Direction=Look.Angles.Vector();
    }
    else
    {
        V AimAt=A.Known;
        if(A.Enemy!=-1&&Agents.IsValidIndex(A.Enemy))
        {
            const FPilot& Enemy=Agents[A.Enemy];
            V CenterPoint=Enemy.P+Z(Enemy.Vehicle>=0?.96:Enemy.Eye*.70);
            if(Time-A.Seen<.34&&Enemy.Alive()&&Clear(Eye,CenterPoint))
            {
                AimAt=CenterPoint;
                if(Type==3||Type==4)AimAt+=Enemy.Velocity*(V::Distance(Eye,AimAt)/(Type==4?93.:75.)*A.Skill);
            }
        }
        Direction=(AimAt-Eye).GetSafeNormal(1.e-6,Direction);
    }
    if(!Mounted)--Hand.Charges;
    ++A.Shots;
    const double UnitDamage=Type==3?84.:Type==0?21.:K.Damage;
    double Power=Mounted?UnitDamage:K.Damage*Up;
    double Shake=Mounted?1.0:K.Kick;
    double Spread=Mounted?.011:K.Scatter;
    if(Human)
    {
        Spread*=(A.Wish.X>.5?.34:1.)*(1.+(A.Tram>=0?0.:FMath::Min(1.,A.Velocity.Size2D()*.11)));
        if(Type==1)Spread=K.Scatter*(A.Wish.X>.5?.76:1.);
    }
    else
    {
        double Ease=Step(.08,1.7,Time-A.React);
        double Accuracy=(.014+.048*(1.-A.Skill))*(1.17-.43*Ease);
        if(A.Enemy==0)Accuracy*=Options.Difficulty==0?1.86:Options.Difficulty==2?.82:1.26;
        Spread+=Accuracy*(Type==2?.61:1.);
        Power*=A.Enemy==0?(Options.Difficulty==0?.45:Options.Difficulty==2?.86:.68):.83;
    }
    A.LastShot=Time;A.LastSound=Time;
    A.Cool=Mounted?(Type==3?.62:.124):K.Interval*(Hand.Level>=2?.94:1.);
    A.Kick=1.;
    if(Human)
    {
        A.Spring+=Shake*(A.Wish.X>.5?21.:29.);
        A.YawSpring+=Roll(-.15,.15)*Shake;
        Look.Kick=1.;Look.Shake=FMath::Max(.117*Shake,Look.Shake);
        Look.Bloom=.11*Shake;
    }
    Sound(K.Cue,Outlet,Human?.91:.77,Roll(.953,1.047)*(Mounted?.79:1.),Human);
    if(Human&&!Mounted)
    {
        static const FName Release[]={TEXT("tick_surge"),TEXT("tick_breaker"),TEXT("tick_prism"),TEXT("tick_vortex"),TEXT("tick_loop")};
        Sound(Release[Type],Outlet,Type==0?.48:.73,1.+.021*FMath::Sin(17.1*A.Shots),true);
    }
    Burst(Outlet,Hue,0,Mounted?1.3:Type==1?.84:.53);
    const int Count=Type==1?9:1;
    auto Basis=FRotationMatrix::MakeFromX(Direction);
    V X=Basis.GetUnitAxis(EAxis::Y),Y=Basis.GetUnitAxis(EAxis::Z);
    for(int Pellet=0;Pellet<Count;++Pellet)
    {
        double Distance=FMath::Sqrt(Roll(.0,1.))*Spread;
        double Angle=Roll(0.,2.*PI);
        if(Pellet==0&&Count>1)Distance*=.32;
        V Ray=(Direction+(X*FMath::Cos(Angle)+Y*FMath::Sin(Angle))*Distance).GetSafeNormal();
        if(Type==4)
        {
            FDisc& Disc=Discs.AddDefaulted_GetRef();
            Disc.P=Eye;Disc.Velocity=Ray*93.;Disc.Who=Who;Disc.Slot=A.Slot;
            Disc.Born=Time;Disc.Power=Power;
            Trail(Outlet,Eye+Ray*.83,Hue,.053,.077);
            continue;
        }
        if(Type==3)
        {
            V Source=Eye+Ray*.51;
            FTrace Pre=Cast(Eye,Ray,.6,Who,true,true);
            if(Pre.Hit){Blast(Pre.Point,Who,Power,5.9);break;}
            Orbs.Add({Source,Ray*(Mounted?95.:74.)+Z(1.33),3.17,Mounted?6.8:6.14,Power,Who});
            Trail(Outlet,Source+Ray*1.1,Hue,.089,.093);
            continue;
        }
        auto Hit=Cast(Eye,Ray,Mounted?470.:K.Distance,Who,true,true);
        Trail(Outlet,Hit.Point,Hue,Type==2?.069:Mounted?.052:Type==0?.029:.023,Type==2?.18:.079);
        if(Hit.Actor!=-1)
        {
            bool Critical=Hit.Point.Z-Agents[Hit.Actor].P.Z>Agents[Hit.Actor].Eye-.14;
            double Falloff=Type==1?Mix(1.,.26,Step(11.,52.,Hit.D)):Type==2?1.:Mix(1.,.65,Step(64.,253.,Hit.D));
            HitPilot(Hit.Actor,Who,Power*Falloff*(Critical?1.58:1.),Hit.Point,Critical);
        }
        else if(Hit.Hull!=-1)
        {
            HitVehicle(Hit.Hull,Who,Power*.86,Hit.Point);
        }
        else if(Hit.Hit)
        {
            if(Hit.Shape!=-1)HitPart(Boxes[Hit.Shape].Part,Power*(Type==1?.72:.78),Hit.Point);
            if(Hit.D<230.||V::DistSquared(Hit.Point,Look.P)<175.*175.)
            {
                Burst(Hit.Point+Hit.Normal*.06,Hit.Water?RGB(0xb9f9ff):Hit.Shape!=-1?RGB(0xffb664):RGB(0xe4cfa6),Hit.Water?5:1,Type==1?.34:.66);
                if(Pellet==0)Sound(Hit.Water?TEXT("splash"):Hit.Shape!=-1?TEXT("metal"):TEXT("dust"),Hit.Point,.46,Roll(.87,1.25));
            }
        }
    }
}

void FMatch::HitPilot(int32 Who,int32 By,double Power,V Point,bool Critical)
{
    if(!Agents.IsValidIndex(Who)||Power<=0.)return;
    FPilot& A=Agents[Who];
    if(!A.Alive()||A.State==EState::Flight)return;
    const double Before=A.Shield;
    const double Absorb=FMath::Min(A.Shield,Power);
    bool Valid=Agents.IsValidIndex(By)&&Who!=By;
    A.Shield-=Absorb;
    A.HP-=Power-Absorb;
    A.Med=0.;A.LastHit=Time;A.LastSource=By;
    if(Valid)
    {
        auto& Instigator=Agents[By];
        ++Instigator.Hits;Instigator.Damage+=Power+FMath::Min(0.,A.HP);
        if(A.Enemy==-1||Time-A.Seen>.31)
        {
            A.Enemy=By;A.Known=Instigator.Eyes(); A.Think=0.;
            A.React=Time+Roll(.17,.48);A.PathAt=0.;
        }
    }
    if(Who==0)
    {
        Look.Hurt=Sat(.44+Power/74.);
        Look.HurtYaw=Valid?AngleTo(Agents[By].P-A.P):A.Yaw;
        Look.Shake=FMath::Max(Look.Shake,.245);
        Sound(Before>0.?TEXT("shield"):TEXT("hurt"),Point,.86,Roll(.9,1.09),true);
    }
    if(By==0&&Who!=0)
    {
        Look.Hit=1.;Look.Head=Critical;Look.HitDmg=Power;
        if(Before>0.&&A.Shield<=0.)Look.Break=1.;
        Sound(Before>0.&&A.Shield<=0.?TEXT("break"):TEXT("hit"),Point,.61,Critical?1.27:.98,true);
    }
    Burst(Point,Before>0?RGB(0x60baff):RGB(0xffad5c),0,.76);
    if(A.HP<=0)Eliminate(Who,By);
}

void FMatch::HitVehicle(int32 Index,int32 By,double Power,V Point)
{
    if(!Rides.IsValidIndex(Index)||!Rides[Index].Active)return;
    auto& Unit=Rides[Index];
    Unit.Hull-=Power;
    Burst(Point,RGB(0xffc565),1,.73);
    if(By==0&&Unit.Driver!=0)
    {
        Look.Hit=1.;Look.Head=false;Look.HitDmg=Power;
        Sound(TEXT("hit"),Point,.54,.85,true);
    }
    if(Unit.Hull<=0.)
    {
        Unit.Active=false;
        if(Unit.Driver!=-1)
        {
            int Pilot=Unit.Driver;Exit(Pilot);
            HitPilot(Pilot,By,71.,Unit.P+Z(1.25));
        }
        Blast(Unit.P+Z(.76),By,83.,7.3);
        BeginWreck(Index);
    }
}

void FMatch::Blast(V Pos,int32 By,double Power,double Size)
{
    bool InWater=Pos.Z<.26&&Height(Pos)<-.45;
    Sound(InWater?TEXT("splash"):TEXT("blast"),Pos,1.,Roll(.88,1.05));
    Burst(Pos,InWater?RGB(0x71d2e7):RGB(0xff813c),InWater?5:2,Size*.39);
    if(!SkipDraw)Look.Shake=FMath::Max(Look.Shake,Step(62.,1.,V::Distance(Look.P,Pos))*1.28);
    TArray<int32> Near;
    Collect(Pos,Size*1.41,Near);
    TMap<int32,double> Impact;
    for(int Id:Near)
    {
        auto& Box=Boxes[Id];
        V Q=Local(Pos-Box.Center,Box.Axis);
        double D=(Q-Q.BoundToBox(-Box.Ext,Box.Ext)).Size();
        if(D<Size*1.41)
        {
            double& Highest=Impact.FindOrAdd(Box.Part);
            Highest=FMath::Max(Highest,Power*2.85*Step(Size*1.42,.0,D));
        }
    }
    if(FMath::Abs(Height(Pos)-Pos.Z)<Size*.79)Crater(Ground(Pos),Size*.83);
    for(auto& KV:Impact)HitPart(KV.Key,KV.Value,Pos);
    for(int I=0;I<Agents.Num();++I)
    {
        FPilot& A=Agents[I];
        if(!A.Alive()||A.Vehicle>=0||A.State==EState::Flight)continue;
        V Mid=A.P+Z(.86),Diff=Mid-Pos;
        double D=Diff.Size();
        if(D>Size*1.26)continue;
        double Weight=Step(Size*1.26,.62,D);
        if(!Clear(Pos+Z(.38),Mid))Weight*=.35;
        double Mult=I==By?.26:1.;
        if(I==0&&I!=By) Mult*=Options.Difficulty==0?.51:.79;
        HitPilot(I,By,Power*Weight*Mult,Mid);
        if(A.Alive())
        {
            A.Velocity+=(Diff.GetSafeNormal2D()*12.+Z(6.6))*Weight;
            A.Standing=false;
        }
    }
    for(int I=0;I<Rides.Num();++I)
    {
        if(!Rides[I].Active)continue;
        double D=V::Distance(Pos,Rides[I].P+Z(.86));
        if(D<Size*1.5)HitVehicle(I,By,Power*1.52*Step(Size*1.5,2.,D),Pos);
    }
    SettleLoot(Pos,Size*1.76);
    Scene.GrassOrigin=V(9000.,0.,0.);
}
}
