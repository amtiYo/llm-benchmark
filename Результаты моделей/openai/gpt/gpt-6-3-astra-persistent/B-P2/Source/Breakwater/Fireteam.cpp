#include "Raid.h"
using namespace BW;

// Enemies know which way a report came from, then have to acquire a visual
// contact. A lost contact is pursued at the last observed point only.
void FRaid::Sense(FTrooper& S)
{
    FBrain& B=S.Brain;
    const auto& P=S.Feet;
    const auto Origin=S.Vehicle<0?S.Eye():Fleet[S.Vehicle].Sight();
    FVector LookDir=East(S.Facing.Yaw);
    float SoundQuality=0;
    for(const FAudioClue& Noise:Combat.Noises)
    {
        if(Noise.Source==S.Id || Noise.Source<0 || Noise.At<=B.LastSignal || Time-Noise.At>1.17f) continue;
        float Range=FVector::Dist(P,Noise.Point);
        if(Range>=Noise.Range) continue;
        float Quality=(1.f-Range/Noise.Range)*FMath::Min(1.f,Noise.Range/2470.f);
        if(Quality<SoundQuality || (Quality<.14f && Range>1550)) continue;
        SoundQuality=Quality;
        if(B.AlertUntil>Time && Time-S.LastThreat<1 && Noise.Source!=S.Aggressor) continue;
        float Error=Range*.115f*(1.f-B.Skill*.54f);
        B.Noise=Noise.Point+East(Dice.FRandRange(-180,180))*Dice.FRandRange(0,Error);
        B.LastNoise=Noise.At;
        B.AlertUntil=FMath::Max(B.AlertUntil,Time+2.35f+Quality*4.85f);
        B.Source=Noise.Source;
    }
    B.LastSignal=Time;
    int Target=-1;
    FVector Focus=FVector::ZeroVector;
    const int Previous=B.Enemy;
    float Low=MAX_flt;
    bool Alerted=Time<B.AlertUntil;
    bool Aiming=S.Handling.Shoulder>.45f;
    const int Key=S.Bag.Key();
    const float Rain=Squall.Curtain(Origin,Time);
    const bool StrikePilot=S.Vehicle>=0 && Fleet[S.Vehicle].Wing();
    const float DistanceMax=(1.f-.411f*Rain)*(StrikePilot?44500.f:S.Vehicle>=0?29700.f:Key==BWGun::Bolt?38500.f:Key==1?28400.f:(Key==2 || Key==3?13500.f:21100.f))*(.77f+.32f*B.Skill);
    for(const auto& Other:Troops)
    {
        if(Other.Id==S.Id || Other.Dead || Other.Drop==EDescent::Cabin || Other.SpawnShield>.13f) continue;
        if(Other.Flying() && (Time<83 || Other.Landing>5700)) continue;
        const FVector Delta=Other.Center()-Origin;
        const float Dist2=Delta.SizeSquared();
        bool Old=Previous==Other.Id;
        bool Heard=Alerted && B.Source==Other.Id;
        bool Attacker=S.Aggressor==Other.Id && Time-S.LastThreat<4.2f;
        bool Vehicle=Other.Vehicle>=0;
        const bool Beacon=Other.Bag.Hand().Illuminated && Other.Ready();
        float Maximum=DistanceMax*(Beacon?1.31f:1.f)*(Old?1.26f:(Attacker?1.14f:1.f))*(Vehicle?1.59f:1.f);
        if(Sky.Night() && !Beacon && !StrikePilot)
        {
            const bool Flash=Other.Handling.LastShot<.23f && !Other.Bag.Hand().Quiet();
            Maximum*=Flash?.93f:S.Visor>=.806f?.79f:.434f;
        }
        if(Dist2>Maximum*Maximum) continue;
        float Range=FMath::Sqrt(Dist2);
        if(Squall.Active && Range>3550 && !Old && !Attacker)
        {
            const float Fog=Squall.Curtain(Other.Center(),Time);
            if(Range>Maximum*(1.f-.36f*Fog)) continue;
        }
        float Dot=LookDir|Delta.GetSafeNormal2D();
        float Threshold=Aiming?.64f:.235f;
        if(Old || Attacker) Threshold=-.41f;
        else if(Heard) Threshold=-.15f;
        else if(Range<941) Threshold=-.51f;
        if(Range>340 && Dot<Threshold) continue;
        if(!Old && !Beacon && !Heard && !Vehicle && Range>3800.f)
        {
            float Conceal=FMath::Lerp(.6f,1.f,Other.Speed)*(1.f-.28f*Other.Crouch);
            auto& Cell=Island.Sample(Other.Feet);
            Conceal*=FMath::Lerp(.72f,1.f,Cell.Shade/255.f);
            Conceal*=1.f-Other.Posture.Prone*(.12f+.29f*Cell.Hay/255.f);
            if(Range>Maximum*Conceal*(.8f+.2f*Dot)) continue;
        }
        float Score=Range*(1.f+.26f*(1.f-Dot));
        if(StrikePilot)
        {
            // Prefer a visible target ahead with room for a pass.
            // A lateral contact directly beneath the wing is low value.
            float Aspect=LookDir|Delta.GetSafeNormal();
            float GroundDistance=Delta.Size2D();
            Score=FMath::Abs(Range-25100.f)*.33f+(1.f-Aspect)*72100.f+4930;
            Score+=45200.f*(1.f-Ramp(3700.f,16000.f,GroundDistance));
            if(Vehicle) Score*=.71f;
            if(Old && GroundDistance>10500) Score*=.73f;
        }
        if(Old) Score*=.54f;
        if(Attacker) Score*=.49f;
        if(Heard) Score*=.82f;
        if(Other.Downed) Score*=.88f;
        if(Score>=Low) continue;
        FVector Aim=Other.Center()+Up(Other.Downed?6:15-12*Other.Posture.Prone);
        if(Obscured(Origin,Aim) || !Field.Sight(Origin,Aim))
        {
            Aim=Other.Eye()-Up(6);
            if(Obscured(Origin,Aim) || !Field.Sight(Origin,Aim)) continue;
            Score*=1.33f;
        }
        if(Score>=Low) continue;
        // A parked or disabled vehicle is hard cover, just like a wall.
        bool Shielded=false;
        FVector Sightline=Aim-Origin;
        FBox Bounds(Origin.ComponentMin(Aim)-FVector(960),Origin.ComponentMax(Aim)+FVector(960));
        for(auto& Hull:Fleet.List)
        {
            if(Hull.Id==Other.Vehicle || Hull.Id==S.Vehicle || !Bounds.IsInside(Hull.Pos)) continue;
            FVector Normal;
            double Span=1;
            if(Hull.HitTest(Origin,Sightline,.1f,Span,Normal)) { Shielded=true;break; }
        }
        if(Shielded) continue;
        Target=Other.Id;
        Focus=Aim;
        Low=Score;
    }
    B.Sees=Target>=0;
    if(B.Sees)
    {
        const auto& Enemy=Troops[Target];
        bool Fresh=Previous!=Target || Time-B.LastContact>1.64f;
        B.Range=FVector::Dist(Origin,Focus);
        if(Fresh)
        {
            B.React=Time+Dice.FRandRange(.33f,.71f)+.34f*(1-B.Skill)+.195f*Ramp(1450,13700,B.Range);
            if(S.Aggressor==Target && Time-S.LastThreat<1.3f) B.React-=.18f;
            B.Decision=0;
            B.Burst=0;
            B.Rest=0;
            B.Lock=0;
            B.Focus=0;
            B.LastPeek=0;
            B.LastBurst=0;
            B.LastChange=Time;
            B.Confidence=0;
            B.TakingCover=false;
            B.NextSlide=Time+Dice.FRandRange(.25f,.76f);
        }
        B.Target=Focus;
        B.LastKnown=Enemy.Feet;
        B.SeenVelocity=Enemy.Motion;
        B.LastContact=Time;
        B.Enemy=Target;
        B.AlertUntil=Time+7.61f;
    }
    else if(B.Enemy>=0 && (Time-B.LastContact>6.2f || Troops[B.Enemy].Dead))
    {
        B.Enemy=-1;
        B.Decision=0;
        B.TakingCover=false;
        B.Burst=B.Focus=0;
    }
}

namespace Doctrine
{
    static float Merit(const FPockets& Pack,const FMagazine& Mag,float Range,bool Armor)
    {
        if(!Mag.Valid()) return -80;
        if(Mag.Rounds==0 && Pack.Ammo[RoundsFor(Mag.Key).Supply]<=0) return -50;
        float Score=0;
        switch(Mag.Key)
        {
            case BWGun::Bolt: Score=Range>4200?10.3f:Range>1900?6.86f:3.26f; break;
            case BWGun::Shotgun: Score=Range>2930?.36f:Range>1700?5.42f:11.27f; break;
            case 5: Score=Range<1440?5.7f:8.42f; break;
            case 0: Score=8.12f; break;
            case 1: Score=Range>5140?9.38f:6.25f; break;
            case 2: Score=Range>3610?5.81f:8.92f; break;
            case 3: Score=Range<3580?4.71f:2.f; break;
            case 4: Score=Range<984?-.1f:(Armor?22.f:(Range>3382?6.14f:4.08f)); break;
        }
        if(!Mag.Rounds && Range<3500) Score-=4.21f;
        return Score;
    }
}

void FRaid::Fight(FTrooper& S,float Dt)
{
    auto& A=S.Input;
    auto& B=S.Brain;
    auto& Bag=S.Bag;
    auto& Hand=S.Handling;
    const int Key=Bag.Key();
    const float Skill=B.Skill;
    const auto& Data=RoundsFor(Key);
    const auto& Weapon=ArmSpec(Key);
    bool Recent=B.Enemy>=0 && Time-B.LastContact<4.f;
    bool Heard=Time-B.LastNoise<2.8f && Time<B.AlertUntil;
    bool Taking=B.TakingCover && B.Job==EBotOrder::Shelter;
    bool Thrown=Hand.Action==EManipulation::Throw;
    bool Fighting=(B.Sees || (Recent && Time-B.LastContact<.73f));
    bool Under=Time-S.LastWound<1.17f || S.Suppress>.2f;
    if(B.Sees && B.Enemy>=0 && Troops[B.Enemy].Dead){ B.Sees=Recent=Fighting=false; B.Enemy=-1; B.Decision=0; }
    B.Confidence=Approach(B.Confidence,(B.Sees && Time>B.React)?1.f:0.f,B.Sees?.84f:.58f,Dt);
    FVector Origin=S.Eye();
    bool SeeVehicle=B.Enemy>=0 && Troops[B.Enemy].Vehicle>=0;
    if(Thrown)
    {
        // Finish the committed throw towards the observed patch of ground,
        // even if the contact has left sight or another operator appears.
        S.Facing.Yaw=Turn(S.Facing.Yaw,B.ThrowAngle.Yaw,Dt*199);
        S.Facing.Pitch=Turn(S.Facing.Pitch,B.ThrowAngle.Pitch,Dt*143);
        A.Sprint=false;
        B.Walk*=.46f;
        return;
    }
    if(Under && Recent && (S.HP<68 || (Taking && S.Shield<18) || SeeVehicle) && B.Range>1150 &&
       Time>B.NextThrow && Time>B.React && Hand.Free() && S.Ready() && Bag.Smokes>0 &&
       B.Job!=EBotOrder::Evade && S.Recover<=0 && !Obscured(Origin,B.LastKnown+Up(93)))
    {
        // Put a short screen between the last threat and our route out.
        B.NextThrow=Time+Dice.FRandRange(1.11f,2.1f);
        if(Dice.FRand()<.37f+.28f*Skill)
        {
            B.ThrowAngle=(B.LastKnown-Origin).Rotation();
            B.ThrowAngle.Pitch=FMath::Clamp(-27.+B.ThrowAngle.Pitch*.38,-54.,-14.);
            B.ThrowShort=true;
            A.Smoke=true;
            A.Sprint=false;
            B.Walk*=.45f;
            B.NextThrow=Time+Dice.FRandRange(13.f,19.f);
            B.Rest=Time+1.26f;
            return;
        }
    }
    if(Recent && !SeeVehicle && B.Range>917 && B.Range<3790 && Bag.Frags>0 && Hand.Free() && S.Ready() &&
       !Under && Time>B.NextThrow && Time>B.React && Time-B.LastContact<2.17f && Time-B.LastChange>.52f &&
       B.Job!=EBotOrder::Evade && B.Job!=EBotOrder::Board && !S.Water && S.Recover<=0)
    {
        B.NextThrow=Time+Dice.FRandRange(.92f,2.1f);
        bool Opportunity=(!B.Sees || Taking || B.SeenVelocity.SizeSquared2D()<185*185 || Bag.Hand().Rounds<=2);
        if(Dice.FRand()<(Opportunity?.63f:.12f) && PickThrow(S))
        {
            A.Toss=true;
            A.Sprint=false;
            B.Walk*=.46f;
            B.NextThrow=Time+Dice.FRandRange(8.7f,15.2f);
            B.Rest=Time+1.04f;
            return;
        }
    }
    if(Hand.Free() && S.Ready() && Time>B.Check)
    {
        B.Check=Time+.25f;
        const int Next=1-Bag.Current;
        float Range=Recent?B.Range:4900;
        float Merit=Doctrine::Merit(Bag,Bag.Hand(),Range,SeeVehicle);
        float Alternative=Doctrine::Merit(Bag,Bag.Slots[Next],Range,SeeVehicle);
        if(Alternative>Merit+1.47f && Bag.Slots[Next].Valid()) A.Slot=Next;
        else if((!Fighting || Taking) && !Under)
        {
            if(S.HP<67 && Bag.Kits>0 && (!Recent || B.Range>3800 || Taking)) A.Heal=true;
            else if(S.Shield<58 && Bag.Armor>0) A.Apply=true;
            else if(Bag.Hand().Rounds<Weapon.Capacity*.57f && Bag.Ammo[Data.Supply]>0) A.Reload=true;
        }
    }
    bool Hurried=B.Job==EBotOrder::Evade || B.Job==EBotOrder::Move;
    bool IsRunning=Hurried && !B.Sees;
    if(B.Sees && B.Range<142 && Hand.Free() && Time>=B.React && S.Ready())
        A.Bash=true;
    if(Recent && (Fighting || B.Job==EBotOrder::Flank || Taking))
    {
        float Flight=B.Range/(Data.Velocity*.96f);
        FVector Estimate=B.Target;
        float Response=Time-B.LastContact;
        Estimate+=B.SeenVelocity*FMath::Min(.49f,Flight*(.57f+.38f*Skill)+Response*.72f);
        Estimate+=Up(.5f*Data.Drop*Flight*Flight);
        Estimate+=B.SeenVelocity*FMath::Sin(Time*2.39f+S.Id)*.076f;
        FVector Delta=Estimate-Origin;
        if(!B.Sees && !Taking && Time-B.LastContact>.54f) Delta=B.LastKnown+Up(137)-Origin;
        float AimError=FMath::Lerp(1.29f,.30f,Skill);
        AimError*=1.18f-.46f*B.Confidence;
        AimError+=.162f*S.Speed+.59f*S.Suppress;
        AimError*=FMath::Lerp(3.1f,.72f,Ramp(410,6340,B.Range));
        if(Key==1) AimError*=.59f;
        if(Key==BWGun::Bolt) AimError*=.41f;
        if(SeeVehicle) AimError*=.48f;
        if(Time>B.Focus)
        {
            B.BiasYaw=Dice.FRandRange(-1,1);
            B.BiasPitch=Dice.FRandRange(-.78f,.62f);
            B.Focus=Time+Dice.FRandRange(.17f,.428f);
        }
        auto Desired=Delta.Rotation();
        Desired.Yaw+=AimError*(B.BiasYaw+.55f*FMath::Sin(3.41f*Time+S.Id));
        Desired.Pitch+=AimError*(B.BiasPitch+.46f*FMath::Cos(4.17f*Time+S.Id));
        float Speed=136+Skill*164+40*Ramp(2450,0,B.Range);
        S.Facing.Yaw=Turn(S.Facing.Yaw,Desired.Yaw,Dt*Speed);
        S.Facing.Pitch=Turn(S.Facing.Pitch,Desired.Pitch,Dt*Speed*.73f);
        float Deviation=FMath::Abs(Angle(S.Facing.Yaw,Desired.Yaw))+FMath::Abs(Angle(S.Facing.Pitch,Desired.Pitch));
        bool Near=B.Range<725;
        A.Aim=!Near && !Taking && !S.Water;
        bool ClearShot=B.Sees || (Time-B.LastContact<.275f && B.Burst>Time);
        if(Time>=B.React && ClearShot && !IsRunning && Deviation<(Near?15.f:6.f) && !Taking && Hand.Free() && S.Ready())
        {
            if(Time>=B.Rest && Time>=B.Burst && B.Sees)
            {
                int Count=Dice.RandRange(2,5);
                if(B.Range<1420) Count+=Dice.RandRange(1,3);
                if(!BWGun::SelectFire(Key)) Count=1;
                if(Key==5) Count+=Dice.RandRange(2,4);
                if(B.Range>7400 && Key!=5) Count=FMath::Min(Count,3);
                B.Burst=Time+FMath::Max(.067f,Data.Cadence*(Count-.38f)*1.14f);
                float Pace=Dice.FRandRange(.19f,.565f)+.22f*(1.f-Skill);
                if(Key==3 || Key==1 || Key==BWGun::Shotgun) Pace*=.665f;
                B.Rest=B.Burst+Pace+.18f*Ramp(3800,10300,B.Range);
            }
            if(B.Burst>Time && (Key!=BWGun::Shotgun || B.Range<3310) && (Key!=4 || B.Range>773) && (Near || Hand.Shoulder>.58f))
            {
                A.Fire=true;
                A.Trigger=Hand.Delay<=Dt;
                B.LastBurst=Time;
            }
        }
        else if(Hand.Action==EManipulation::Heal && B.Sees && B.Range<1743 && Time-S.LastThreat<.56f)
            S.Handling.Reset();
        A.Crouch=Taking || (!A.Sprint && B.Range>2411 && B.Walk.Size2D()<.37f && FMath::Sin(Time*1.58f+S.Id)<.31f);
    }
    else
    {
        FVector Aim=B.Walk;
        if(Heard && !Hurried && B.Job!=EBotOrder::Collect)
            Aim=(B.Noise-Origin).GetSafeNormal();
        else if(Recent && !Hurried) Aim=(B.LastKnown+Up(129)-Origin).GetSafeNormal();
        if(Aim.SizeSquared2D()>.01)
        {
            FRotator Desired=Aim.Rotation();
            if(B.Walk.SizeSquared2D()<.09 && !Heard && !Recent) Desired.Yaw+=FMath::Sin(Time*1.1+S.Id)*51;
            S.Facing.Yaw=Turn(S.Facing.Yaw,Desired.Yaw,(180.f+Skill*110.f)*Dt);
            S.Facing.Pitch=Approach(S.Facing.Pitch,FMath::Clamp(float(Desired.Pitch),-28.f,23.f),7.8f,Dt);
        }
        else
        {
            S.Facing.Yaw+=Dt*(22.f*B.Side+34.f*FMath::Sin(S.Id+TWO_PI*Time*.312f));
            S.Facing.Pitch=Approach(S.Facing.Pitch,-3.f,3.8f,Dt);
        }
        A.Crouch=Taking && B.Walk.IsNearlyZero();
    }
    S.Facing.Yaw=FRotator::NormalizeAxis(S.Facing.Yaw);
    S.Facing.Pitch=FMath::Clamp(S.Facing.Pitch,-83.,80.);
}
