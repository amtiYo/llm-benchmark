#include "TideWorld.h"
#include "Footprint.h"
#include "Tuning.h"
#include "Components/PointLightComponent.h"

namespace Tide
{
void FMatch::Board(int32 Who,int32 Hull)
{
    if(!Rides.IsValidIndex(Hull))return;
    FVehicle& Unit=Rides[Hull];
    FPilot& A=Agents[Who];
    if(!Unit.Active||Unit.Driver!=-1||A.Vehicle>=0||!A.Alive()||V::Dist(A.P,Unit.P)>6.35)return;
    if(!Clear(A.Eyes(),Unit.P+Z(1.34)))return;
    Unit.Driver=Who;A.Vehicle=Hull;A.State=EState::Driving;
    A.DrivePath.Clear();A.DrivePath.Replan=0.;
    A.Med=A.Slide=A.Load=A.AirTime=0;
    A.P=Unit.P;A.Yaw=R::NormalizeAxis(Unit.Yaw);
    A.Pitch=Unit.Kind==EVehicle::Bike||Unit.Kind==EVehicle::Ray?-12.:-6.;A.Velocity=Unit.Vel;
    A.ProgressAt=Time;A.Progress=Unit.P;A.Stuck=0.;
    A.Join=Time;A.Intent={};A.Wet=A.Submerging=A.Returning=false;A.AirSupply=1.;
    A.SeekVehicle=-1;A.Interest=-1;A.Route.Reset();A.Crossing=A.Boarding=A.Stair=-1;A.OnStair=A.Leaving=A.Vault=false;A.SteerAt=A.Replan=0.;
    Unit.Thrust=Unit.Lift=Unit.Turn=0;
    if(Unit.Kind==EVehicle::Jet)Unit.Lift=.62;
    if(Who==0)
    {
        Look.Aim=0;Look.Kick=0;Look.Swap=1.;
        Prompt.Reset();
        Tell(VehicleName(Unit.Kind),Unit.Kind==EVehicle::Ray?TEXT("SPACE  Hop    C  Brake    SHIFT  Boost"):Unit.Kind==EVehicle::Jet?TEXT("SPACE  Climb    C  Descend    V  View"):TEXT("WASD  Steer    SHIFT  Boost    V  View"),3.25);
    }
    Sound(TEXT("board"),Unit.P,.91,Unit.Kind==EVehicle::Jet?.89:1.,Who==0);
}
void FMatch::Exit(int32 Who)
{
    auto& A=Agents[Who];
    if(!Rides.IsValidIndex(A.Vehicle))return;
    auto& Unit=Rides[A.Vehicle];
    Unit.Driver=-1;Unit.Thrust=Unit.Lift=Unit.Turn=0.;Unit.Boosting=false;
    A.DrivePath.Clear();
    A.Vehicle=-1;A.State=EState::Ground;A.Crossing=A.Boarding=A.Stair=-1;A.OnStair=A.Leaving=A.Vault=false;A.Replan=0.;
    const bool PlaneExit=Unit.Kind==EVehicle::Jet&&Unit.P.Z-FMath::Max(0.,Height(Unit.P))>7.5;
    V ExitP=Unit.P;double Best=-1.e6;
    for(int K=0;K<24;++K)
    {
        double Heading=Unit.Yaw+(K==23?180.:(K%2?-1:1)*(K<12?90.+(K/2)*15.:75.-((K-12)/2)*15.));
        double Rad=Unit.Kind==EVehicle::Jet?5.26:Unit.Kind==EVehicle::Boat?3.7:Unit.Kind==EVehicle::Bike?1.57:Unit.Kind==EVehicle::Ray?2.75:2.44;
        V Bound=Traffic::Extent(Unit.Kind);
        V Axis=Dir(Heading-Unit.Yaw);
        double Edge=1./FMath::Max(FMath::Abs(Axis.X)/Bound.X,FMath::Abs(Axis.Y)/Bound.Y);
        V Candidate=Unit.P+Dir(Heading)*FMath::Max(Rad,Edge+.27);
        double Feet=Floor(Candidate,Unit.P.Z+2.7,.35);
        if(Feet>Unit.P.Z+2.75) continue;
        Candidate.Z=FMath::Max(Feet,Unit.P.Z-.5)+.22;
        V Eye=Candidate+Z(1.35);
        if(!Clear(Unit.P+Z(1.65),Eye))continue;
        V TestP=Candidate;
        if(Sweep(TestP,V::ZeroVector,.38,1.8,.22)||Traffic::Occupied(Rides,Candidate,1.8,.14))continue;
        double Score=FMath::Min(Feet,Unit.P.Z+1.6)-.2*K;
        if(Score>Best){Best=Score;ExitP=Candidate;}
    }
    if(Best< -1.e5)ExitP=Unit.P+Z(3.08);
    A.P=ExitP;A.Eye=1.61;A.Velocity=Flat(Unit.Vel)*.31;
    A.Standing=false;A.Sprinting=false;
    A.AirTime=0;A.Join=Time;A.ExitAt=Time+9.;A.Think=0;A.ProgressAt=Time;A.Progress=ExitP;A.Stuck=0.;A.Decision=0.;
    A.Yaw=R::NormalizeAxis(A.Yaw);
    if(PlaneExit)
    {
        A.State=EState::Chute;A.Chute=1.;A.Launch=Time-3.1;
        Sound(TEXT("canopy"),A.P,.74,1.,Who==0);
    }
    Sound(TEXT("equip"),A.P,.74,.87,Who==0);
}
void FMatch::Drive(int32 Who,const FInput& Cmd)
{
    FPilot& A=Agents[Who];
    if(!Rides.IsValidIndex(A.Vehicle)){A.Vehicle=-1;A.State=EState::Ground;return;}
    auto& Unit=Rides[A.Vehicle];
    if((Cmd.Action&&Time-A.Join>.39)||!Unit.Active){Exit(Who);return;}
    bool Jet=Unit.Kind==EVehicle::Jet;
    bool Human=Who==0&&!Automated;
    Unit.Thrust=Cmd.Forward;Unit.Turn=Cmd.Right;
    const bool Skimmer=Unit.Kind==EVehicle::Ray;
    Unit.Brake=(!Jet&&((Cmd.JumpHeld&&!Skimmer)||Cmd.Crouch))?1.:0.;
    if(Skimmer&&Cmd.Jump&&HopReady(Unit,Time))
    {
        Unit.HopAt=Time;Unit.Boost-=.31;
        Unit.Vel.Z=11.46+FMath::Clamp(.21*Unit.Vel.Z,-.65,1.3);
        Unit.SpringSpeed=11.3;
        Sound(TEXT("rayhop"),Unit.P,.91,Roll(.93,1.07),Human);
        bool Sea=Height(Unit.P)<.12;
        Burst(Unit.P+Z(.23),Sea?RGB(0xadecf6):RGB(0xdebd8f),Sea?5:1,1.66);
        if(Human)Look.Shake=.23;
    }
    Unit.Lift=Jet?FMath::Clamp(Cmd.Rise+Step(.95,.12,Time-A.Join),-1.,1.):0.;
    Unit.Boosting=Cmd.Run&&Unit.Boost>.015&&Cmd.Forward>.08;
    Unit.Boost=Sat(Unit.Boost+Dt*(Unit.Boosting?-.23:.128));
    A.Pitch=FMath::Clamp(A.Pitch,Jet?-79.:-58.,63.);
    if(Human)
    {
        Unit.Idle=(Cmd.MouseX!=0.||Cmd.MouseY!=0.||Cmd.Aim||Cmd.Fire)?0.:Unit.Idle+Dt;
        if(UI.FirstDrive)
        {
            A.Yaw=Unit.Yaw+FMath::Clamp(R::NormalizeAxis(A.Yaw-Unit.Yaw),-108.,108.);
            A.Pitch=FMath::Clamp(A.Pitch,-52.,55.);
        }
        if(Unit.Idle>1.45&&FMath::Abs(Unit.Speed)>3.)
        {
            A.Yaw+=R::NormalizeAxis(Unit.Yaw-A.Yaw)*(1.-FMath::Exp(-1.5*Dt));
            A.Pitch=Damp(A.Pitch,Jet?-13.:Unit.Kind==EVehicle::Bike||Skimmer?-12.:-7.,.97,Dt);
        }
    }
    if((Cmd.Fire||Cmd.Fired)&&A.Cool<=0.)Shoot(Who,true);
}

void FMatch::MoveRide(int32 I)
{
    auto& Unit=Rides[I];
    if(Unit.Kind==EVehicle::Ray){MoveRay(I);return;}
    bool Jet=Unit.Kind==EVehicle::Jet,Boat=Unit.Kind==EVehicle::Boat;
    const bool Bike=Unit.Kind==EVehicle::Bike;
    bool Driven=Unit.Driver>=0;
    auto* Pilot=Driven?&Agents[Unit.Driver]:nullptr;
    if(!Driven&&FMath::Abs(Unit.Speed)<.035&&Unit.Vel.Size()<.05&&
        (Boat||Unit.P.Z-FMath::Max(Jet?0.:-.53,Floor(Unit.P,Unit.P.Z+.59,.69))<.24))
    {
        if(Bike)
        {
            Unit.Roll=Damp(Unit.Roll,0.,6.,Dt);
            Unit.Forks=Damp(Unit.Forks,.007,7.,Dt);
            Unit.Damper=Damp(Unit.Damper,.007,7.,Dt);
        }
        if(Boat)
        {
            Unit.P.Z=Waves(Unit.P);
            Unit.Roll=1.44*FMath::Sin(Real*1.52+I*3.);
            Unit.Pitch=.78*FMath::Sin(Real*2.35+I*1.74);
        }
        return;
    }
    bool Human=Unit.Driver==0&&!Automated;
    bool Boosting=Driven&&Unit.Boosting;
    const double MaxSpeed=Jet?47.:Boat?35.2:Bike?35.9:28.;
    const double PriorSpeed=Unit.Speed;
    const double Fraction=FMath::Abs(Unit.Speed)/MaxSpeed;
    double GroundH=Floor(Unit.P,Unit.P.Z+.59,Bike?.33:.92);
    double Depth=-GroundH;
    double SpeedLimit=MaxSpeed*(Boosting?1.46:1.);
    if(Boat&&Depth<.16)SpeedLimit*=.27;
    if(!Boat&&!Jet&&Depth>.3)SpeedLimit*=.23;
    Unit.Steer=Damp(Unit.Steer,Driven?Unit.Turn:0.,Jet?4.85:Bike?9.07:7.8,Dt);
    double TargetSpeed=Driven?SpeedLimit*Unit.Thrust*(Unit.Thrust>=0.?1.:.54):0.;
    if(Unit.Brake>.5)TargetSpeed=0.;
    double Rate=!Driven?.92:Unit.Brake>.5?4.2:Unit.Thrust==0.?.81:Jet?1.17:Boat?1.36:1.55;
    if(Bike)
    {
        if(TargetSpeed<0.)TargetSpeed*=.54;
        double Traction=Unit.Airborne>.065?.14:1.;
        double Limit=(Unit.Brake>.5?39.:Unit.Speed*TargetSpeed<0.?31.:Boosting?25.1:18.7)*Traction*Dt;
        Unit.Speed+=FMath::Clamp(Damp(Unit.Speed,TargetSpeed,Rate,Dt)-Unit.Speed,-Limit,Limit);
    }
    else Unit.Speed=Damp(Unit.Speed,TargetSpeed,Rate,Dt);
    double RateTurn=Jet?84.:Boat?71.:Bike?123.:94.;
    if(Bike&&Unit.Airborne>.055)RateTurn*=.24;
    double Heading=Unit.Steer*RateTurn*Dt*(Jet?1.:(Unit.Speed<-.23?-1.:1.)*
        (.29+.88*Step(0.,6.,FMath::Abs(Unit.Speed)))*(1.-(Bike?.4:.27)*Sat(Fraction)));
    Unit.Yaw=R::NormalizeAxis(Unit.Yaw+Heading);
    if(Human)Pilot->Yaw=R::NormalizeAxis(Pilot->Yaw+Heading);
    V Forward=Dir(Unit.Yaw),Right=Side(Forward);
    V Desired=Forward*Unit.Speed;
    if(Spout.Active)Desired+=CurrentWind(Unit.P)*(Jet?.52:Boat?.32:Bike?.112:.068);
    double Grip=Jet?2.36:Boat?3.4:Unit.Brake>.0?2.7:Bike?(Unit.Airborne>.05?.34:13.6):7.4;
    Unit.Vel.X=Damp(Unit.Vel.X,Desired.X,Grip,Dt);
    Unit.Vel.Y=Damp(Unit.Vel.Y,Desired.Y,Grip,Dt);
    double Tilt=0.,Bank=0.;
    V Old=Unit.P;
    if(Jet)
    {
        double Bottom=FMath::Max(GroundH,0.);
        double TargetLift=Driven?Unit.Lift*18.6:-5.2;
        if(Unit.P.Z>196.)TargetLift=FMath::Min(TargetLift,-3.);
        if(Unit.P.Z>235.)TargetLift=-15.;
        if(Driven&&Unit.Thrust>.2&&Unit.Lift>=-.01)TargetLift=FMath::Max(TargetLift,FMath::Clamp(4.4-(Unit.P.Z-Bottom),0.,7.));
        Unit.Vel.Z=Damp(Unit.Vel.Z,TargetLift,3.8,Dt);
        Unit.P.Z=FMath::Max(Bottom,Unit.P.Z+Unit.Vel.Z*Dt);
        if(Unit.P.Z<=Bottom+.01)Unit.Vel.Z=0.;
        Tilt=-Unit.Thrust*9.+Unit.Vel.Z*.28;
        Bank=Unit.Steer*22.;
        Unit.Spin=FMath::Fmod(Unit.Spin+Dt*1075.,360.);
    }
    double Rad=Jet?1.96:Boat?1.36:Bike?.536:1.12;
    bool Impact=Sweep(Unit.P,Flat(Unit.Vel)*Dt,Rad,Jet?2.63:1.85,Jet?.03:Boat?.12:.5);
    for(int J=0;J<Rides.Num();++J)
    {
        if(I==J||!Rides[J].Active)continue;
        const double Clearance=Rad+(Rides[J].Kind==EVehicle::Bike?.59:1.32);
        V Diff=Unit.P-Rides[J].P;
        if(FMath::Abs(Diff.Z)>2.35||Diff.SizeSquared2D()>FMath::Square(Clearance))continue;
        Unit.P=Rides[J].P+Diff.GetSafeNormal2D()*Clearance+Z(Diff.Z);
        Impact=true;
    }
    double NewH=Floor(Unit.P,Unit.P.Z+.62,Bike?.285:.81);
    if(Boat&&NewH>.3&&NewH>GroundH+.007)
    {
        Unit.P=Old;NewH=GroundH;Impact=true;
    }
    if(!Jet&&!Boat&&NewH-GroundH>1.)
    {
        Unit.P=Old;NewH=GroundH;Impact=true;
    }
    if(Impact)
    {
        double Force=FMath::Abs(Unit.Speed);
        if(Force>7.)
        {
            V Nose=Unit.P+Forward*(Unit.Speed>=0?1.:-1.)*(Bike?.98:1.59);
            TArray<int32> Near;
            Collect(Nose,Rad+.61,Near);
            for(auto Shape:Near)
            {
                auto& Box=Boxes[Shape];
                if(FMath::Abs(Box.Center.Z-Unit.P.Z)>Box.Ext.Z+1.7)continue;
                HitPart(Box.Part,Force*(Bike?3.81:6.8),Nose);
            }
            if(Human)Look.Shake=Sat(Force/24.);
            Sound(TEXT("crash"),Unit.P,.54,Roll(.7,.92));
            Burst(Nose+Z(.76),RGB(0xffb762),1,1.2);
            if(Force>19.)HitVehicle(I,-1,(Force-18.)*.68,Nose);
            if(!Unit.Active)return;
        }
        Unit.Speed*=.36;Unit.Vel.X*=.39;Unit.Vel.Y*=.39;
    }
    if(Boat)
    {
        double Up=FMath::Max(NewH,Waves(Unit.P));
        Unit.P.Z=Up+Sat(Fraction)*.14;
        Tilt=2.5*Fraction+1.75*(Waves(Unit.P+Forward*3.)-Waves(Unit.P-Forward*3.));
        Bank=-Unit.Steer*Fraction*7.9+1.16*FMath::Sin(Real*1.52+I);
        Unit.Vel.Z=0.;
    }
    else if(Bike)
    {
        auto Bed=[&](V P){return FMath::Max(-.53,Floor(P,Unit.P.Z+.79,.22));};
        const double Front=Bed(Unit.P+Forward*.792),Back=Bed(Unit.P-Forward*.764);
        const double Bottom=FMath::Max(FMath::Max(NewH,-.53),.5*(Front+Back)-.012);
        const double Gradient=FMath::Clamp(FMath::Atan2(Front-Back,1.556)*57.296,-36.,36.);
        // At a crest, carry the vertical component of the wheel velocity.
        // On landing, a damped spring takes the impact in the fork and swingarm.
        const double Rise=FMath::Clamp((Bottom-Old.Z)/Dt,-11.6,11.6);
        Unit.Vel.Z-=20.5*Dt;
        double NextHeight=Unit.P.Z+Dt*Unit.Vel.Z;
        if(NextHeight<=Bottom+.009)
        {
            if(Unit.Airborne>.086&&Unit.Vel.Z<-1.78)
            {
                double Load=Sat((-Unit.Vel.Z+FMath::Max(0.,Rise))/11.);
                Unit.SpringSpeed+=Load*2.85;
                Sound(TEXT("land"),Unit.P,.39+Load*.54,1.02,Human);
                if(Human)Look.Land=FMath::Max(Look.Land,.67*Load);
            }
            Unit.Airborne=0.;Unit.P.Z=Bottom;
            Unit.Vel.Z=Damp(Unit.Vel.Z,Rise,29.,Dt);
            if(FMath::Abs(Unit.Speed)<.75)Unit.Vel.Z=0.;
            Tilt=Gradient;
        }
        else
        {
            Unit.P.Z=NextHeight;Unit.Airborne+=Dt;
            Tilt=FMath::Clamp(Unit.Pitch+Dt*(Unit.Thrust*5.-15.),-17.,23.);
        }
        double Transfer=FMath::Clamp((PriorSpeed-Unit.Speed)/Dt,-24.,36.)*.00134;
        double Sag=Driven?.025:.007;
        if(Unit.Airborne>.042)Sag=-.041;
        Unit.SpringSpeed+=Dt*(-416.*Unit.Bound-23.*Unit.SpringSpeed);
        Unit.Bound=FMath::Clamp(Unit.Bound+Unit.SpringSpeed*Dt,-.061,.12);
        Unit.Forks=Damp(Unit.Forks,Sag+Transfer+Unit.Bound,23.,Dt);
        Unit.Damper=Damp(Unit.Damper,Sag-Transfer*.66+.94*Unit.Bound,20.,Dt);
        Bank=Unit.Steer*Step(.4,12.,FMath::Abs(Unit.Speed))*(Unit.Brake>.5?21.:29.);
        Unit.Spin=FMath::Fmod(Unit.Spin-Unit.Speed*Dt*165.1,360.);
        if(Depth>1.41&&Driven)
        {
            HitVehicle(I,-1,22.*Dt,Unit.P);
            if(!Unit.Active)return;
        }
    }
    else if(!Jet)
    {
        auto Bed=[&](V P){return FMath::Max(-.53,Floor(P,Unit.P.Z+.81,.43));};
        double Front=Bed(Unit.P+Forward*1.52),Back=Bed(Unit.P-Forward*1.52);
        double L=Bed(Unit.P-Right*.95),Rt=Bed(Unit.P+Right*.95);
        double Bottom=FMath::Max(FMath::Max(NewH,-.53),.25*(Front+Back+L+Rt)-.017);
        Unit.Vel.Z-=23.*Dt;
        if(Unit.P.Z+Unit.Vel.Z*Dt<=Bottom)
        {
            if(Unit.Vel.Z< -6.){Sound(TEXT("land"),Unit.P,.87,.79);if(Human)Look.Land=.77;}
            Unit.P.Z=Bottom;Unit.Vel.Z=0;
        }
        else Unit.P.Z+=Unit.Vel.Z*Dt;
        Tilt=FMath::Clamp(FMath::Atan2(Front-Back,3.04)*57.296,-25.,25.);
        Bank=FMath::Clamp(FMath::Atan2(L-Rt,1.9)*57.296,-27.,27.)-Unit.Steer*Fraction*4.;
        Unit.Spin=FMath::Fmod(Unit.Spin-Unit.Speed*Dt*116.93,360.);
        if(Depth>1.65&&Driven)
        {
            HitVehicle(I,-1,22.*Dt,Unit.P);
            if(!Unit.Active)return;
        }
    }
    else if(Unit.P.Z<NewH)
    {
        Unit.P.Z=NewH;Unit.Vel.Z=FMath::Max(0.,Unit.Vel.Z);
    }
    Unit.Pitch=Damp(Unit.Pitch,Tilt,Bike?12.:7.8,Dt);
    Unit.Roll=Damp(Unit.Roll,Bank,Bike?5.75:7.8,Dt);
    if(Driven&&Pilot&&Pilot->Alive()&&Unit.Driver>=0)
    {
        Pilot->Velocity=Unit.Vel;Pilot->P=Unit.P;Pilot->Travel+=V::Dist(Old,Unit.P);
        for(int J=0;J<Agents.Num();++J)
        {
            auto& Other=Agents[J];
            if(J==Unit.Driver||!Other.Alive()||Other.Vehicle!=-1||FMath::Abs(Other.P.Z-Unit.P.Z)>1.99)continue;
            V Q=Local(Other.P-Unit.P,Forward);
            if(FMath::Abs(Q.X)>(Bike?1.47:2.64)||FMath::Abs(Q.Y)>(Bike?.71:1.31)||Time-Other.LastHit<.62)continue;
            if(FMath::Abs(Unit.Speed)>5.9)
            {
                HitPilot(J,Unit.Driver,FMath::Abs(Unit.Speed)*(Bike?1.9:3.1),Other.P+Z(.78));
                Other.Velocity=Forward*Unit.Speed*.77+Z(5.2);Other.Standing=false;
            }
        }
        Unit.SmokeAt-=Dt;
        if(Unit.SmokeAt<=0.&&Fraction>.13)
        {
            Unit.SmokeAt=Jet?.092:.074;
            if(!SkipDraw&&V::DistSquared(Unit.P,Look.P)<250.*250.)
            {
                if(Boat)
                {
                    for(int S:{-1,1})
                    {
                        V P=Unit.P-Forward*3.73+Right*(S*.639)+Z(.072);
                        Burst(P,RGB(0xc9f6fc),5,.35*Fraction);
                        Trail(P,P-Forward*3.+Right*(S*.82),RGB(0xabedef),.56,.94);
                    }
                }
                else if(!Jet&&Unit.P.Z-NewH<.36)
                    Burst(Unit.P-Forward*(Bike?.84:1.71)+Z(.18),RGB(0xbc9a6f),1,.38*Fraction);
                else if(Jet)
                {
                    if(Unit.P.Z-NewH<6.)Burst(Ground(Unit.P)+Z(.3),RGB(0xcabda6),1,1.);
                }
            }
        }
    }
}
}
