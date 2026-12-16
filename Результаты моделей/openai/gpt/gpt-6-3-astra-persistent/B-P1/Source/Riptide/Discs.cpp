#include "TideWorld.h"
#include "Tuning.h"

namespace Tide
{
void FMatch::StepDiscs()
{
    const C Rose=RGB(Kit(4).Color);
    const C ClearSky=RGB(0x67e8ff);
    for(int I=Discs.Num()-1;I>=0;--I)
    {
        auto& Disc=Discs[I];
        if(!Agents.IsValidIndex(Disc.Who)||Time-Disc.Born>2.32)
        {Discs.RemoveAtSwap(I);continue;}
        auto& Pilot=Agents[Disc.Who];
        bool Human=Disc.Who==0&&!Automated;
        bool Gone=false;
        if(!Disc.Returning&&(Disc.Distance>=Kit(4).Distance||Disc.Bounces>=2))
        {
            Disc.Returning=true;
            Burst(Disc.P,ClearSky,3,.54);
            Sound(TEXT("skip"),Disc.P,.68,.67);
        }
        // Spend exactly one simulation step even after a hit. Separate contact
        // masks allow a second pass only if the pilot remains in the return arc.
        double Left=Dt;
        for(int StepId=0;StepId<7&&Left>1.e-6&&!Gone;++StepId)
        {
            const bool Back=Disc.Returning;
            const C Hue=Back?ClearSky:Rose;
            double Reach=1.e6;
            if(Back)
            {
                if(!Pilot.Alive()||Pilot.Vehicle>=0)
                {Gone=true;break;}
                V Wrist=Pilot.Eyes()-Z(.14)+Side(Dir(Pilot.Yaw))*.14+Pilot.AimVector()*.31;
                V To=Wrist-Disc.P;
                Reach=To.Size();
                Disc.Velocity=To.GetSafeNormal(1.e-10,V::ForwardVector)*111.;
            }
            double Speed=Disc.Velocity.Size();
            const V Axis=Disc.Velocity/Speed;
            double Length=FMath::Min(Reach,Speed*Left);
            uint64& Mask=Back?Disc.Back:Disc.Tag;
            auto Result=Cast(Disc.P,Axis,Length,Disc.Who,true,true,Mask,.118);
            V Tip=Result.Point;
            if(!Disc.Heard&&!Human&&V::DistSquared(Tip,Look.P)<2.9*2.9)
            {
                Disc.Heard=true;
                Sound(TEXT("flyby"),Tip,.9,Back?.86:1.04);
            }
            Trail(Disc.P,Tip,Hue*.56,.038,.079);
            V Edge=(Axis^V::UpVector).GetSafeNormal(1.e-6,V::RightVector)*.116;
            Trail(Disc.P+Edge,Tip+Edge,Hue*.57,.019,.051);
            Trail(Disc.P-Edge,Tip-Edge,Hue*.57,.019,.051);
            Disc.P=Tip;
            Left-=Result.D/Speed;
            Disc.Distance+=Result.D;
            if(!Result.Hit)
            {
                if(Back&&Length>=Reach-.001)
                {
                    bool Charged=Disc.Tag||Disc.Back;
                    auto& KitSlot=Pilot.Gear[Disc.Slot];
                    bool Accept=Charged&&KitSlot.Id==4&&KitSlot.Charges<Kit(4).Capacity;
                    if(Accept)
                    {
                        ++KitSlot.Charges;
                        Pilot.ReturnAt=Time;
                        if(KitSlot.Charges==Kit(4).Capacity&&Pilot.Slot==Disc.Slot)Pilot.Load=.0;
                    }
                    Sound(TEXT("catch"),Tip,Accept?.84:.33,Accept?1.17:.83,Human);
                    if(Accept&&!Human)Burst(Tip,ClearSky,0,.26);
                    Gone=true;
                }
                break;
            }
            double Power=Disc.Power*(1.+.117*Disc.Bounces)*(Back?.63:1.);
            if(Result.Actor>=0)
            {
                Mask|=uint64(1)<<Result.Actor;
                HitPilot(Result.Actor,Disc.Who,Power,Tip);
                Burst(Tip,Hue,3,.35);
                continue;
            }
            if(Result.Hull>=0)
            {
                HitVehicle(Result.Hull,Disc.Who,Power*.86,Tip);
                Mask|=uint64(1)<<63;
            }
            else if(Result.Shape>=0)
                HitPart(Boxes[Result.Shape].Part,Power*.82,Tip);
            Burst(Tip+Result.Normal*.074,Hue,Result.Water?5:3,.57);
            Sound(Result.Water?TEXT("splash"):TEXT("skip"),Tip,.77,1.08+Disc.Bounces*.23);
            if(Back){Gone=true;break;}
            Disc.P=Tip+Result.Normal*.053;
            Disc.Velocity-=Result.Normal*(2.*(Result.Normal|Disc.Velocity));
            ++Disc.Bounces;
            if(Disc.Bounces>=2||Result.Hull>=0)
            {
                Disc.Returning=true;
                break;
            }
        }
        if(Gone)Discs.RemoveAtSwap(I);
    }
}

void FMatch::DrawDiscs()
{
    for(const auto& Disc:Discs)
    {
        double Near=V::DistSquared(Disc.P,Look.P);
        if(Near>197.*197.||Near<.36)continue;
        R Attitude=Disc.Velocity.Rotation();
        Attitude.Roll=15.+23.*FMath::Sin((Time-Disc.Born)*9.);
        FQuat Turn(V::UpVector,(Time-Disc.Born)*47.);
        Show(TEXT("suit_loop_disc_world"),T(Attitude.Quaternion()*Turn,Disc.P));
    }
}
}
