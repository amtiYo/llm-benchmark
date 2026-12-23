#include "Raid.h"

using namespace BW;

// Mount or recover one part. Until the hands return, nothing has been
// removed from the pack, so changing weapons cannot duplicate a fitting.
bool FRaid::StartFit(FTrooper& S,int32 Kit)
{
    auto& M=S.Bag.Hand();
    auto& H=S.Handling;
    const int Part=FMath::Abs(Kit);
    if(!S.Ready() || !H.Free() || !Part || !(BWFit::Compatible(M.Key)&Part)) return false;
    if(Kit>0 && S.Bag.NextPart(Part)!=Part) return false;
    if(Kit<0 && (!(M.Parts&Part) || (S.Bag.Spare&Part))) return false;
    if(M.Key==BWGun::Bolt && H.LastShot<.98f) return false;
    if(M.Flip>.001f && M.Flip<.999f) return false;
    if(!S.Id)
    {
        Stock.Flash=0;
        Lens.ToggledAim=false;
    }
    H.Start(EManipulation::Fitting,BWFit::Duration(Part)*(Kit>0?1.f:.82f),Kit);
    H.Raise=0;
    Cue(EBeat::Tool,S.Center(),S.Facing.Vector(),S.Id,Kit);
    return true;
}

void FRaid::Equip(FTrooper& S,int32 Slot)
{
    if(!S.Ready() || Slot<0 || Slot>1 || !S.Bag.Slots[Slot].Valid() || Slot==S.Bag.Current) return;
    if(S.Handling.Action!=EManipulation::None && S.Handling.Action!=EManipulation::Reload && S.Handling.Action!=EManipulation::Inspect) return;
    S.Handling.PendingReload=false;
    S.Handling.Start(EManipulation::Switch,.425f,Slot);
    if(!S.Id) Lens.ToggledAim=false;
    Cue(EBeat::Switch,S.Center(),S.Facing.Vector(),S.Id,S.Bag.Slots[Slot].Key);
}
void FRaid::Reload(FTrooper& S)
{
    if(!S.Ready() || !S.Handling.Free()) return;
    if(S.Bag.Key()==BWGun::Bolt && S.Handling.LastShot<.98f) {S.Handling.PendingReload=true;return;}
    const auto& Mag=S.Bag.Hand();
    const auto& Spec=ArmSpec(Mag.Key);
    if(Mag.Rounds>=Spec.Capacity || S.Bag.Ammo[RoundsFor(Mag.Key).Supply]<=0) return;
    S.Handling.Start(EManipulation::Reload,Spec.ReloadSecs*(Mag.Rounds>0?.94f:1.f));
    if(!S.Id) Lens.ToggledAim=false;
}

void FRaid::FinishTask(FTrooper& S)
{
    auto& Job=S.Handling;
    auto& Pack=S.Bag;
    switch(Job.Action)
    {
        case EManipulation::Fitting:
            Pack.Fit(Job.Target);
            if(!S.Id && !League)
            {
                int32 Kit=FMath::Abs(Job.Target);
                Stock.Picked=FString(FitLabel::Name(Kit)).ToUpper();
                Stock.Picked+=Job.Target<0?TEXT("   STOWED"):Kit==2?TEXT("    /    V   FLIP"):Kit==4?TEXT("    /    L   LIGHT"):TEXT("   FITTED");
                Stock.Flash=1.47f;
            }
            if(Testing && (Test==TEXT("Kits") || !S.Id))
                UE_LOG(LogTemp,Display,TEXT("Breakwater | %.2fs %s fitting %d weapon %d mask %d spare %d"),
                    Time,*S.Tag,Job.Target,Pack.Key(),Pack.Hand().Parts,Pack.Loose);
            break;
        case EManipulation::Switch:
            Pack.Current=Job.Target;
            Job.LastShot=60; Job.Bloom=0;
            break;
        case EManipulation::Reload:
        {
            FMagazine& Mag=Pack.Hand();
            int32& Supply=Pack.Ammo[RoundsFor(Mag.Key).Supply];
            int32 Feed=FMath::Min(ArmSpec(Mag.Key).Capacity-Mag.Rounds,Supply);
            Supply-=Feed;
            Mag.Rounds+=Feed;
            break;
        }
        case EManipulation::Heal:
            if(Pack.Kits>0)
            {
                --Pack.Kits;
                ++S.Brain.Med;
                S.HP=FMath::Min(100.f,S.HP+73.f);
                Cue(EBeat::Med,S.Center(),FVector::UpVector,S.Id);
            }
            break;
        case EManipulation::Plate:
            if(Pack.Armor>0)
            {
                --Pack.Armor;
                S.Shield=FMath::Min(100.f,S.Shield+50.f);
                Cue(EBeat::Plate,S.Center(),FVector::UpVector,S.Id);
            }
            break;
        case EManipulation::Throw:
            Grenade(S);
            break;
        case EManipulation::Pack:
            ReleaseCharge(S);
            break;
        case EManipulation::Radio:
            RequestRecon(S);
            break;
        case EManipulation::Melee:
        {
            FVector P=S.Eye(),X=S.Facing.Vector();
            FContact Hit=Trace(P,P+X*188,22,S.Id);
            Job.Contact=Hit.Blocked;
            if(Hit.Trooper!=-1) Wound(Troops[Hit.Trooper],S.Id,67,EDeath::Melee,P);
            else if(Hit.Piece>=0) DamageStructure(Hit.Piece,88,Hit.Pos,X,S.Id);
            if(Hit.Blocked) Cue(EBeat::Impact,Hit.Pos,Hit.Normal,S.Id,Hit.Trooper>=0?int(EStuff::Cloth):int(EStuff::Stone),1.f);
            break;
        }
        default: break;
    }
    Job.Done=true;
}

void FRaid::Trigger(FTrooper& S,float Dt)
{
    auto& A=S.Input;
    auto& H=S.Handling;
    auto& B=S.Bag;
    H.LastShot+=Dt;
    H.Delay=FMath::Max(-Dt,H.Delay-Dt);
    H.Bloom=Dec(H.Bloom,Dt*(H.LastShot>.17f?2.74f:.8f));
    H.Spread=Dec(H.Spread,Dt*3.1f);
    if(H.LastShot>.265f) H.Consecutive=0;
    H.Buffered=Dec(H.Buffered,Dt);
    if(A.Trigger) H.Buffered=.107f;
    if(!S.Ready() || H.Action==EManipulation::Vault) return;
    auto& Equipped=B.Hand();
    auto& F=Equipped.Flip;
    const bool Human=!S.Id && !League;
    if(H.Action==EManipulation::Fitting && ((A.Trigger && Equipped.Rounds>0) || A.Switch ||
        A.Slot>=0 || A.Bash || (!Human && A.Fire)))
    {
        H.Reset();
        H.Raise=.28f;
    }
    if(H.Free() && A.Camera && (Equipped.Parts&BWFit::Magnifier))
    {
        Equipped.Zoomed=!Equipped.Zoomed;
        Cue(EBeat::Tool,S.Center(),S.Facing.Vector(),S.Id,Equipped.Zoomed?5:6);
    }
    if(H.Free() && A.Lamp && (Equipped.Parts&BWFit::Light))
    {
        Equipped.Illuminated=!Equipped.Illuminated;
        Cue(EBeat::Tool,S.Center(),S.Facing.Vector(),S.Id,Equipped.Illuminated?7:8);
    }
    if(Equipped.Parts&BWFit::Magnifier)
        F=FMath::Clamp(F+(Equipped.Zoomed?1.f:-1.f)*Dt/BWFit::FlipSeconds,0.f,1.f);
    if(S.Id==0 && A.Auto && BWGun::SelectFire(B.Key()))
    {
        B.Hand().Single=!B.Hand().Single;
        Stock.Picked=B.Hand().Single?TEXT("SEMI-AUTO"):TEXT("FULL AUTO");
        Stock.Flash=1.1f;
        Cue(EBeat::Switch,S.Center(),S.Facing.Vector(),S.Id,B.Key());
    }
    if(A.Switch || A.Slot>=0) Equip(S,A.Switch?1-B.Current:A.Slot);
    if(H.Action==EManipulation::Inspect && (A.Fire||A.Aim||A.Sprint||A.Reload||A.Use))
        H.Reset();
    if((H.Action==EManipulation::Reload || H.Action==EManipulation::Heal || H.Action==EManipulation::Plate) &&
        !S.Id && A.Trigger && B.Hand().Rounds>0 && !H.Done) H.Reset();
    if(H.Action==EManipulation::Throw && !S.Id && !League && !H.Done)
    {
        if(A.Switch || A.Slot>=0 || A.Bash)
        {
            H.Reset();
            H.Raise=1;
            return;
        }
        // Tap for a quick overhand throw. Holding the key keeps the
        // lever closed. The fuse only starts once it leaves the hand.
        if(H.Phase()<.34f) H.Roll=A.Alt;
        if((H.Target==0?A.HoldSmoke:A.HoldFrag) && H.Phase()>=.301f && H.Phase()<.34f)
        {
            H.ThrowHold+=Dt;
            return;
        }
    }
    if(!H.Free())
    {
        const float Prev=H.Phase();
        H.Elapsed+=Dt;
        const float Now=H.Phase();
        switch(H.Action)
        {
            case EManipulation::Switch:
                H.Raise=Ramp(0,.42f,Now)-Ramp(.48f,1,Now);
                if(!H.Done && Now>.44f) FinishTask(S);
                break;
            case EManipulation::Reload:
            {
                constexpr float Timing[]={.222f,.329f,.592f,.728f,.841f};
                for(int I=0;I<5;++I)
                    if(Prev<Timing[I] && Now>=Timing[I]) Cue(EBeat::Reload,S.Center(),S.Facing.Vector(),S.Id,I);
                if(!H.Done && Now>.842f) FinishTask(S);
                break;
            }
            case EManipulation::Radio:
                if(Prev<.247f && Now>=.247f) Cue(EBeat::Drone,S.Center(),Up(1),S.Id,4);
                if(Prev<.328f && Now>=.328f) Cue(EBeat::Drone,S.Center(),Up(1),S.Id,0);
                if(!H.Done && Now>=.607f) FinishTask(S);
                H.Raise=Ramp(0,.19f,Now)-Ramp(.71f,1,Now);
                break;
            case EManipulation::Pack:
                if(!H.Done && Now>=BWSupport::Trigger(BWSupport::EAction(H.Target))) FinishTask(S);
                break;
            case EManipulation::Throw:
                if(!H.Done && Now>=.62f) FinishTask(S);
                break;
            case EManipulation::Melee:
                if(!H.Done && Now>=.34f) FinishTask(S);
                H.Raise=0;
                break;
            case EManipulation::Plate:
            case EManipulation::Heal:
                if(!H.Done && Now>=.84f) FinishTask(S);
                break;
            default: break;
        }
        if(Now<1) return;
        if(!H.Done) FinishTask(S);
        H.Reset();
    }
    if(A.Apply && B.Armor && S.Shield<100) H.Start(EManipulation::Plate,1.58f);
    else if(A.Heal && B.Kits && S.HP<100) H.Start(EManipulation::Heal,2.38f);
    else if(A.Charge && S.Recover<=0)
        StartCharge(S);
    else if(A.Smoke && S.Recover<=0)
    {
        if(B.Smokes>0)
        {
            H.Start(EManipulation::Throw,BWSupport::Duration(BWSupport::EAction::Smoke),0);
            H.Roll=Human?A.Alt:S.Brain.ThrowShort;
            Cue(EBeat::Utility,S.Center(),S.Facing.Vector(),S.Id,BWKit::Draw);
        }
        else if(Human)
        {
            Stock.Picked=TEXT("SMOKE GRENADE REQUIRED");
            Stock.Flash=1.18f;
        }
    }
    else if(A.Toss && B.Frags>0 && S.Recover<=0)
    {
        H.Start(EManipulation::Throw,.906f);
        H.Roll=(S.Id || League)?S.Brain.ThrowShort:A.Alt;
        Cue(EBeat::Pin,S.Center(),S.Facing.Vector(),S.Id);
    }
    else if(A.Bash && H.Delay<=0)
    {
        H.Contact=false;
        H.Start(EManipulation::Melee,BWMotion::BashSeconds);
    }
    else if(A.Fit || (A.Lamp && !(Equipped.Parts&BWFit::Light)) ||
        (A.Camera && (BWFit::Compatible(B.Key())&BWFit::Magnifier) && !(Equipped.Parts&BWFit::Magnifier)))
    {
        int32 Want=A.Lamp?BWFit::Light:A.Camera?BWFit::Magnifier:7;
        if(!StartFit(S,B.NextPart(Want)) && Human)
        {
            Stock.Picked=A.Lamp?TEXT("WEAPON LIGHT REQUIRED"):A.Camera?TEXT("MAGNIFIER REQUIRED"):TEXT("NO COMPATIBLE PARTS");
            Stock.Flash=1.18f;
        }
    }
    else if(!Human && !StaticRange && !A.Sprint && !A.Aim && !A.Fire && !A.Reload &&
        Time-S.Brain.LastContact>4.5f && Time-S.Brain.LastNoise>2.6f &&
        Time-S.LastThreat>8.f && H.LastShot>2.f && !H.PendingReload && B.NextPart())
    {
        StartFit(S,B.NextPart());
    }
    else if(A.Radio)
    {
        if(B.Radio>0 && Time-S.LastRecon>=21.f)
        {
            H.Start(EManipulation::Radio,1.31f);
            if(!S.Id) Lens.ToggledAim=false;
        }
        else if(!S.Id)
        {
            Stock.Picked=B.Radio?TEXT("RECON ALREADY IN FLIGHT"):TEXT("RECON RADIO REQUIRED");
            Stock.Flash=1.35f;
        }
    }
    else if(A.Inspect && (B.Key()!=BWGun::Bolt || H.LastShot>=.98f)) H.Start(EManipulation::Inspect,2.72f);
    if(!H.Free())
    {
        if(H.Action==EManipulation::Heal || H.Action==EManipulation::Plate || H.Action==EManipulation::Melee || H.Action==EManipulation::Inspect)
            Cue(EBeat::Start,S.Center(),S.Facing.Vector(),S.Id,int(H.Action));
        return;
    }
    if(A.Reload || H.PendingReload) {H.PendingReload=false;Reload(S);}
    if(H.Delay>0 || !H.Free() || S.Recover>.198f) return;
    FMagazine& Mag=B.Hand();
    if(Mag.Rounds<=0)
    {
        if(A.Trigger) Cue(EBeat::Dry,S.Center(),S.Facing.Vector(),S.Id);
        if(H.LastShot>.31f && B.Ammo[RoundsFor(Mag.Key).Supply]>0) Reload(S);
        else if(H.LastShot>.39f && B.Slots[1-B.Current].Valid() && B.Slots[1-B.Current].Rounds>0)
            Equip(S,1-B.Current);
        return;
    }
    if(H.Buffered>0 || (A.Fire && (!Mag.Single || S.Id!=0)))
        Discharge(S);
}
void FRaid::Kick(int32 Key,float Sequence,float Aim)
{
    const FBallistics& Stats=RoundsFor(Key);
    float Force=Stats.Throw*(1.f-.27f*Aim)*(Player().Bag.Hand().Quiet()?.936f:1.f);
    float Lateral=Stats.Pull*(Dice.FRandRange(-1.28f,1.24f)+.52f*FMath::Sin(Sequence*1.63f));
    float Support=1.f-.242f*Player().Posture.Prone;
    Force*=Support;
    Lateral*=Support;
    Lens.RecoilVel+=Force*28.f;
    Lens.KickVel+=Lateral*43.f;
    Lens.Roll=FMath::Clamp(Lens.Roll+Lateral*3.7f-.16f*Force,-1.72f,1.52f);
    Player().Facing.Pitch=FMath::Min(86.,Player().Facing.Pitch+.27*Force);
    Player().Facing.Yaw+=Lateral*.3;
}
void FRaid::ShootCamera(float Dt)
{
    int Steps=FMath::CeilToInt(Dt*149.f);
    float Step=Dt/FMath::Max(1,Steps);
    for(int K=0;K<Steps;++K)
    {
        Lens.RecoilVel-=(Lens.Recoil*352.f+Lens.RecoilVel*31.f)*Step;
        Lens.Recoil+=Lens.RecoilVel*Step;
        Lens.KickVel-=(Lens.Kick*471.f+Lens.KickVel*38.f)*Step;
        Lens.Kick+=Lens.KickVel*Step;
    }
    Lens.Pitch=Lens.Recoil;
    Lens.Yaw=Lens.Kick;
    Lens.Roll=Approach(Lens.Roll,0,13,Dt);
    Lens.Hit=Dec(Lens.Hit,Dt);
    Lens.HitKill=Dec(Lens.HitKill,Dt);
    Lens.HitHead=Dec(Lens.HitHead,Dt);
    Lens.VehicleHit=Dec(Lens.VehicleHit,Dt);
    Lens.Wound=Dec(Lens.Wound,Dt*.96f);
    Lens.Fear=Dec(Lens.Fear,Dt*.83f);
    Lens.Looted=Dec(Lens.Looted,Dt);
    Combat.KillTimer=Dec(Combat.KillTimer,Dt);
}
void FRaid::Steady(float Dt)
{
    auto& S=Player();
    const bool Optical=S.Ready() && S.Bag.Hand().Telescopic();
    const int Dial=S.Bag.Key()==BWGun::Bolt?1:0;
    const auto& A=S.Input;
    const float Shoulder=S.Handling.Shoulder;
    if(Optical && BWGun::Telescopic(S.Bag.Key()) && A.Camera && (A.Aim || Shoulder>.5f))
    {
        Lens.LowPower[Dial]=!Lens.LowPower[Dial];
        Cue(EBeat::Focus,S.Eye(),S.Facing.Vector(),S.Id,Lens.LowPower[Dial]?2:3);
    }
    const float Power=Lens.LowPower[Dial]?0.f:1.f;
    Lens.Power=Shoulder<.3f?Power:Approach(Lens.Power,Power,18.f,Dt);
    const float Activity=Sat(S.Run+S.Swimming*.76f+(S.Climb.Id>=0?.68f:0.f));
    Lens.Effort=Approach(Lens.Effort,Activity,Activity>Lens.Effort?.43f:.31f,Dt);
    if(Lens.Spent && Lens.Breath>.55f && !A.Steady) Lens.Spent=false;
    const bool Holding=Optical && A.Aim && A.Steady && !Lens.Spent && S.Grounded && Shoulder>.58f && S.Speed<.28f;
    if(Holding)
    {
        Lens.Breath=Dec(Lens.Breath,Dt*(.228f+.119f*Lens.Effort));
        if(!Lens.Breath) Lens.Spent=true;
    }
    else Lens.Breath=Sat(Lens.Breath+Dt*(A.Steady && !Lens.Spent?.02f:.169f));
    if(Holding!=Lens.Holding && Optical && (Holding || Lens.Anchored>.61f))
        Cue(EBeat::Focus,S.Eye(),S.Facing.Vector(),S.Id,Holding?0:1);
    Lens.Holding=Holding;
    Lens.Anchored=Approach(Lens.Anchored,Holding?1.f:0.f,Holding?12:5.8f,Dt);
    Lens.BreathPhase+=Dt*(1.9f+Lens.Effort*1.52f)*(1.f-.923f*Lens.Anchored);
    float Phase=Lens.BreathPhase;
    // The reticle and projectile leave on the same axis. Drift comes from
    // movement and exertion and can be damped in a stationary crouch.
    float Scale=Optical?Ramp(.45f,.96f,Shoulder)*(1-.91f*Lens.Anchored)*(1-.31f*S.Crouch):0;
    Scale*=1.f-.38f*S.Posture.Prone;
    Scale*=1.f+.77f*Lens.Effort+.63f*S.Speed+S.Suppress*.32f+(Lens.Spent?.56f:0.f);
    Lens.SwayX=Scale*(.037f*FMath::Sin(Phase*.719f)+.012f*FMath::Sin(Phase*1.77f+.37f));
    Lens.SwayY=Scale*(.067f*FMath::Sin(Phase)+.016f*FMath::Sin(Phase*2.15f));
    Lens.Pitch+=Lens.SwayY;
    Lens.Yaw+=Lens.SwayX;
}
void FRaid::Discharge(FTrooper& S)
{
    auto& H=S.Handling;
    auto& Mag=S.Bag.Hand();
    int32 Key=Mag.Key;
    const auto& Spec=RoundsFor(Key);
    float Aim=Ease(H.Shoulder);
    float Dispersion=FMath::Lerp(Spec.Hip,Spec.Tight,Aim);
    Dispersion+=(.88f-.75f*Aim)*H.Spread;
    Dispersion+=(.48f-.39f*Aim)*S.Speed+.69f*S.Run;
    Dispersion*=1-.29f*S.Crouch-.202f*S.Posture.Prone;
    Dispersion+=S.Posture.Skid*(.82f-.662f*Aim);
    if(!S.Grounded) Dispersion+=1.46f;
    FRotator Rotation=S.Facing;
    FVector Muzzle=S.Eye();
    if(S.Id==0)
    {
        Rotation.Pitch+=Lens.Pitch;
        Rotation.Yaw+=Lens.Yaw;
        Muzzle+=Up(S.VerticalBob);
    }
    else
    {
        Dispersion+=(.082f+.385f*(1-S.Brain.Skill))*(Key==BWGun::Bolt?.41f:1.f);
    }
    float T=Dice.FRandRange(0,2*PI);
    float Offset=FMath::Sqrt(Dice.FRand())*Dispersion;
    Rotation.Pitch+=Offset*FMath::Cos(T);
    Rotation.Yaw+=Offset*FMath::Sin(T);
    FVector Direction=Rotation.Vector();
    Ballistic(S.Id,Key,Muzzle,Direction,S.Id==0?1.f:.74f+.18f*S.Brain.Skill);
    --Mag.Rounds;
    ++S.Shots;
    ++H.Consecutive;
    H.Spread=FMath::Min(1.31f,H.Spread+.451f);
    H.Bloom=FMath::Min(1.f,H.Bloom+.257f);
    H.Buffered=0;
    H.Delay+=Spec.Cadence*(S.Id>0?1.14f:1.f);
    H.LastShot=0;
    if(S.Id==0)
    {
        Kick(Key,H.Consecutive,Aim);
        Combat.LastShot=Time;
    }
}

void FRaid::Grenade(FTrooper& S)
{
    const bool Soft=S.Handling.Action==EManipulation::Throw && S.Handling.Target==0;
    int32& Count=Soft?S.Bag.Smokes:S.Bag.Frags;
    if(Count<=0) return;
    --Count;
    FVector Dir=S.Facing.Vector();
    FVector Origin=S.Eye();
    FTracer& Round=Combat.Shots.AddDefaulted_GetRef();
    Round.From=S.Id;
    Round.Kind=BWGun::Frag;
    Round.Pos=Round.Start=Round.Last=Origin;
    Round.Velocity=FragPhysics::Velocity(Dir,S.Motion,S.Handling.Roll);
    if(Soft)
    {
        Round.Smoke=true;
        Report(Origin,S.Id,820);
        Cue(EBeat::Utility,Origin,Dir,S.Id,BWKit::Throw);
        return;
    }
    ++Combat.FragTossed;
    Round.Damage=157.f;
    Report(Origin,S.Id,780);
    Cue(EBeat::Throw,Origin,Dir,S.Id);
}

void FRaid::Report(FVector Pos,int32 Source,float Range)
{
    if(Combat.Noises.Num()<96) Combat.Noises.Add(FAudioClue{Time,Range,Source,Pos});
    else
    {
        Combat.Noises[Combat.Queue]=FAudioClue{Time,Range,Source,Pos};
        Combat.Queue=(Combat.Queue+1)%96;
    }
}
