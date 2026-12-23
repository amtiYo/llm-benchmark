#include "Raid.h"

using namespace BW;

bool FRaid::Vault(FTrooper& S)
{
    if(!S.Grounded || S.Downed || !S.Handling.Free() || S.Posture.Blend>.04f || S.Posture.Slide>0 || S.FlippingVisor()) return false;
    FVector X=East(S.Facing.Yaw);
    FVector P=S.Feet;
    FSurfaceHit Barrier;
    if(!Field.Sweep(P+Up(46),P+Up(46)+X*123,Barrier,5)) return false;
    if(Barrier.Volume<0 || Barrier.Normal.Z>.7) return false;
    auto& Shape=Field.Barriers[Barrier.Volume];
    double Rise=Shape.High(Shape.Local(Barrier.Point).X)-P.Z;
    if(Rise<36 || Rise>153) return false;
    // A window needs enough room for the shoulders and a clear point on
    // the other side. Higher ledges are climbed instead of skipped.
    for(float Travel:{171.f,135.f,95.f,51.f})
    {
        FVector Q=Barrier.Point+X*Travel;
        Q.Z=Field.Floor(Q,27,P.Z+Rise+18);
        if(Q.Z<P.Z-89 || Q.Z>P.Z+161) continue;
        if(!Field.Room(Q+Up(1),32,114)) continue;
        bool Clear=true;
        for(float T:{.21f,.54f,.79f})
        {
            FVector L=FMath::Lerp(P,Q,T);
            L.Z=P.Z+Rise+6;
            if(!Field.Room(L,29,100)) { Clear=false; break; }
        }
        if(!Clear) continue;
        S.VaultFrom=P;
        S.VaultTo=Q;
        S.VaultHeight=Rise+6;
        S.Handling.Start(EManipulation::Vault,Travel>115?.59f:.51f);
        Cue(EBeat::Jump,P,S.Facing.Vector(),S.Id,1);
        S.Motion=FVector::ZeroVector;
        S.Grounded=false;
        S.JumpBuffer=0;
        return true;
    }
    return false;
}

void FRaid::Foot(FTrooper& S,float Dt)
{
    constexpr float Radius=30;
    FActions& C=S.Input;
    FHandlingState& Gun=S.Handling;
    const bool Local=S.Id==0;
    float DropInjury=0;
    S.Recover=Dec(S.Recover,Dt);
    S.SpawnShield=Dec(S.SpawnShield,Dt);
    S.Stun=Dec(S.Stun,Dt);
    S.Suppress=Dec(S.Suppress,Dt*1.52f);
    if(S.Climb.Id>=0)
    {
        Ascend(S,Dt);
        return;
    }
    if(Gun.Action==EManipulation::Vault)
    {
        Gun.Elapsed+=Dt;
        float T=Gun.Phase();
        const float Across=Ramp(.22f,.83f,T);
        S.Feet=FMath::Lerp(S.VaultFrom,S.VaultTo,Across);
        float Top=S.VaultFrom.Z+S.VaultHeight;
        S.Feet.Z=FMath::Lerp(S.VaultFrom.Z,double(Top),double(Ramp(.02f,.35f,T)))+
            (S.VaultTo.Z-Top)*Ramp(.69f,1,T);
        S.Crouch=Approach(S.Crouch,T<.74f?1.f:0.f,18,Dt);
        if(T>=1)
        {
            Gun.Reset();
            S.Grounded=true; S.LastGround=Time; S.Motion=East(S.Facing.Yaw)*253;
            if(Local) Lens.Landing=.45f;
        }
        return;
    }
    auto& M=S.Posture;
    if(C.Jump && !S.Downed && M.Blend<=.08f) S.JumpBuffer=.15f;
    else S.JumpBuffer=Dec(S.JumpBuffer,Dt);
    const FVector X=East(S.Facing.Yaw), Y=Right(X);
    FVector Axis=X*C.Along+Y*C.Across;
    if(Axis.SizeSquared()>1) Axis.Normalize();
    const float Water=FIsland::Swell(S.Feet,Time);
    bool Swimming=Field.Floor(S.Feet,24,S.Feet.Z+68)<Water-92 && S.Feet.Z<Water-66;
    if(S.Water!=Swimming)
    {
        S.Water=Swimming;
        if(S.Water)
        {
            if(Gun.Action!=EManipulation::Revive) Gun.Reset();
            S.Motion.Z=0;
            M=FPosture();
        }
        else
        {
            S.Recover=.31f;
            Gun.Raise=1.f;
        }
    }
    S.Swimming=Approach(S.Swimming,Swimming?1.f:0.f,8,Dt);
    // A knee slide borrows the entry momentum. The player can bias the
    // path slightly, but looking back will not reverse the motion.
    if(S.Grounded && C.Crouch && !C.Prone && !S.Duck && !S.Downed && !Swimming &&
        S.Run>.621f && !M.Slide && Time-M.LastSlide>1.26f && Gun.Free() &&
        S.Motion.SizeSquared2D()>521.*521 && (S.Motion|X)>361)
    {
        M.Momentum=S.Motion.GetSafeNormal2D();
        M.LastSlide=Time;
        M.EntrySpeed=FMath::Clamp(float(S.Motion.Size2D()),521.f,759.f);
        M.Slide=.001f;
        Cue(EBeat::Step,S.Feet,S.Facing.Vector(),S.Id,7,.94f,S.Standing);
        Report(S.Feet,S.Id,1763);
    }
    if(M.Slide>0)
    {
        M.Slide+=Dt/BWMotion::SlideSeconds;
        if(!S.Grounded || S.Downed || (S.JumpBuffer>0 && M.Slide>.32f) ||
           (M.Slide>.124f && S.Motion.SizeSquared2D()<86.*86))
            M.Slide=FMath::Max(.764f,M.Slide);
        if(M.Slide>=1.f) M.Slide=0;
        M.Skid=Ramp(0,.281f,M.Slide)-Ramp(.701f,1,M.Slide);
    }
    bool Flat=C.Prone && !S.Downed && !Swimming && !M.Slide && (S.Grounded || M.Flat);
    if(!Flat && M.Blend>.02f && !Swimming && !S.Downed &&
        !Field.Room(S.Feet+Up(.35),Radius,118)) Flat=true;
    if(M.Flat!=Flat)
    {
        M.Flat=Flat;
        Cue(EBeat::Step,S.Feet,S.Facing.Vector(),S.Id,Flat?4:5,.82f,S.Standing);
    }
    if(M.Flat || M.Blend>0)
    {
        M.Blend=Sat(M.Blend+Dt*(M.Flat?2.36f:-2.74f));
        M.Prone=Ease(M.Blend);
    }
    bool Low=C.Crouch || S.Downed || M.Blend>.094f || M.Slide>.01f;
    if(S.Crouch>.05f && !Low && !Field.Room(S.Feet+Up(.2),Radius,177)) Low=true;
    S.Duck=Low && !Swimming;
    S.Crouch=Approach(S.Crouch,S.Duck?1.f:0.f,16,Dt);
    float Height=S.Downed?74:S.Stature();
    bool Sprint=C.Sprint && C.Along>.1f && !C.Aim && !C.Fire && !S.Duck && (Gun.Free() || Gun.Action==EManipulation::Switch);
    S.Run=Approach(S.Run,Sprint?1.f:0.f,12.f,Dt);
    float MaxSpeed=S.Downed?88:(Swimming?(Sprint?344:232):((407.f+S.Run*303.f)*(1.f-S.Crouch*.48f)));
    MaxSpeed=FMath::Lerp(MaxSpeed,104.f,M.Prone);
    MaxSpeed*=C.Along<0?.85f:1.f;
    MaxSpeed*=1-Gun.Shoulder*.42f;
    if(S.Stun>0) MaxSpeed*=.71f;
    if(Gun.Action==EManipulation::Plate || Gun.Action==EManipulation::Heal) MaxSpeed*=.55f;
    FVector Desired=Axis*MaxSpeed;
    if(!Swimming)
    {
        const FVector Normal=Island.Normal(S.Feet);
        if(M.Slide>0)
        {
            const float Grade=S.Feet.Z-Island.Ground(S.Feet)<13?FMath::Clamp(float(Normal|M.Momentum),-.5f,.5f):0.f;
            const auto AxisSide=Right(M.Momentum);
            const float Lateral=(Axis|AxisSide)*.21f;
            float Carry=FMath::Max(0.f,M.EntrySpeed*(1.f-M.Slide)+Grade*M.Slide*568);
            FVector Glide=(M.Momentum+AxisSide*Lateral)*Carry;
            Desired=FMath::Lerp(Glide,Desired,Ramp(.692f,1.f,M.Slide));
        }
        const auto& Bridge=Field.Viaduct;
        if(S.Grounded && Bridge.Open>.34f && (S.Standing==Bridge.Part[0] || S.Standing==Bridge.Part[1]))
        {
            auto Down=Bridge.Span.GetUnitAxis(EAxis::X)*(S.Standing==Bridge.Part[0]?-1.:1.);
            const float Slip=Ramp(.34f,.65f,Bridge.Open);
            Desired-=Down*FMath::Min(0.,Desired|Down)*Slip;
            Desired+=Down*535*Slip;
        }
        if(S.Grounded && Normal.Z<.78f && S.Feet.Z-Island.Ground(S.Feet)<13)
        {
            FVector Down=Normal.GetSafeNormal2D();
            float Climb=FMath::Min(0.f,float(Desired|Down));
            Desired-=Down*Climb*Ramp(.79f,.58f,Normal.Z);
            Desired+=Down*389.f*Ramp(.641f,.37f,Normal.Z);
        }
        if(S.JumpBuffer>0 && (S.Grounded || Time-S.LastGround<.105f) && Time-S.LastJump>.36f &&
            !Flat && M.Blend<.09f && (!M.Slide || M.Slide>.71f))
        {
            if(C.Along>.04f && Vault(S)) return;
            S.JumpBuffer=0;
            S.LastJump=Time;
            S.Grounded=false;
            S.Motion.Z=461;
            Cue(EBeat::Jump,S.Feet,S.Facing.Vector(),S.Id);
            if(Local) Lens.Landing=-.53f;
        }
    }
    double Friction=Swimming?5.2:(S.Grounded?(Axis.IsNearlyZero()?19.2:13.9):3.);
    S.Motion.X=FMath::Lerp(S.Motion.X,Desired.X,1.-FMath::Exp(-Friction*Dt));
    S.Motion.Y=FMath::Lerp(S.Motion.Y,Desired.Y,1.-FMath::Exp(-Friction*Dt));
    FVector P=S.Feet+FVector(S.Motion.X,S.Motion.Y,0)*Dt;
    float Step=Swimming?51.f:(S.Grounded?(39.f-15.f*M.Prone-12.f*M.Skid):0.f);
    FVector Push;
    bool Blocked=Field.Resolve(P,Radius,Height,Step,&Push);
    if(DeflectHull(S,P,Push,Dt))
    {
        Blocked=true;
        if(S.Dead) return;
        Field.Resolve(P,Radius,Height,Step);
    }
    if(Blocked)
    {
        FVector N=Push.GetSafeNormal2D();
        S.Motion-=N*FMath::Min(0.,S.Motion|N);
    }
    int32 Below=-1;
    double Floor=Field.Floor(P,Radius-.15,P.Z+Step+.5f,&Below);
    if(Floor>S.Feet.Z+Step+2 && S.Grounded && Below<0)
    {
        P=S.Feet;
        Floor=Field.Floor(P,Radius,P.Z+Step,&Below);
    }
    if(Swimming)
    {
        P.Z=FMath::Max(Floor,FMath::Lerp(S.Feet.Z,double(Water-114.f),1.-FMath::Exp(-14.*Dt)));
        S.Motion.Z=0;
        S.Grounded=false;
    }
    else
    {
        bool Walk=S.Grounded && P.Z-Floor<30;
        if(!Walk)
        {
            S.Motion.Z=FMath::Max(-4900.,S.Motion.Z-1240.*Dt);
            double Next=P.Z+S.Motion.Z*Dt;
            if(S.Motion.Z>0 && !Field.Room(FVector(P.X,P.Y,Next),Radius-.5,Height))
            {
                S.Motion.Z=0;
                Next=P.Z;
            }
            P.Z=Next;
        }
        if(Walk || P.Z<=Floor)
        {
            if(!S.Grounded)
            {
                float Impact=FMath::Clamp(float(-S.Motion.Z/632.),.21f,1.51f);
                if(Local) Lens.Landing=Impact;
                if(S.Motion.Z< -949 && P.Z>Water-68)
                    DropInjury=FMath::Square(float(-S.Motion.Z-949)/598.f)*119.f+7.f;
                if(S.Motion.Z< -322)
                {
                    S.LastFoot=Time;
                    Cue(EBeat::Land,P,FVector::UpVector,S.Id,0,Impact,Below);
                    Report(P,S.Id,Impact*1790);
                }
                S.Recover=Impact*.139f;
            }
            else
                S.VerticalBob+=S.Feet.Z-Floor;
            P.Z=Floor;
            S.Grounded=true;
            S.LastGround=Time;
            S.Motion.Z=0;
            S.Standing=Below;
        }
        else S.Grounded=false;
    }
    const float Dist=FVector::Dist2D(S.Feet,P);
    if(S.Grounded || Swimming)
    {
        float Stride=Dist/(Swimming?154.f:75.f+S.Run*36.f);
        S.Step+=Stride*PI;
        const bool Crawling=M.Prone>.48f;
        const float Prev=M.Stride;
        if(M.Prone>.12f) M.Stride+=Dist*(2.f*PI/92.f);
        if(Crawling)
        {
            // The elbow lands twice a cycle at pi * n + 1.15 radians.
            if(FMath::FloorToInt((Prev-.96f)/PI)!=FMath::FloorToInt((M.Stride-.96f)/PI) && Time-S.LastFoot>.173f)
            {
                S.LastFoot=Time;
                Cue(EBeat::Step,P,S.Facing.Vector(),S.Id,6,.668f,S.Standing);
            }
        }
        else if(M.Slide==0) S.FootClock+=Stride;
        if(S.FootClock>=1)
        {
            S.FootClock-=FMath::FloorToFloat(S.FootClock);
            if(Time-S.LastFoot>.117f)
            {
                S.LastFoot=Time;
                float Weight=Swimming?.92f:(.76f+.32f*S.Run)*(1-.73f*S.Crouch);
                Cue(EBeat::Step,P,S.Facing.Vector(),S.Id,Swimming?1:0,Weight,S.Standing);
                if(!S.Downed && S.Crouch<.67f && (S.Run>.41f || Swimming))
                    Report(P,S.Id,Swimming?1310:1860);
            }
        }
    }
    S.Speed=Approach(S.Speed,FMath::Clamp(float(S.Motion.Size2D()/401.),0.f,1.f),12,Dt);
    S.VerticalBob=Approach(FMath::Clamp(S.VerticalBob,-21.f,19.f),0,17,Dt);
    S.Feet=P;
    if(DropInjury>0) Wound(S,-1,DropInjury,EDeath::Fall,S.Feet);
    S.Feet.X=FMath::Clamp(S.Feet.X,-113100.,113100.);
    S.Feet.Y=FMath::Clamp(S.Feet.Y,-113100.,113100.);
    if(M.Prone>0)
    {
        // Fit shoulders and helmet against the current support plane. Use
        // floors from the same layer as the hips, never an overhead slab.
        const float H0=Field.Floor(S.Feet+X*57,10,S.Feet.Z+32)-S.Feet.Z;
        const float H1=Field.Floor(S.Feet-X*63,10,S.Feet.Z+32)-S.Feet.Z;
        const float Slope=FMath::Atan((FMath::Clamp(H0,-27.f,28.f)-FMath::Clamp(H1,-27.f,28.f))/120);
        float Pitch=Slope*M.Prone;
        M.Pitch=Approach(M.Pitch,FMath::RadiansToDegrees(Pitch),18,Dt);
        float Lift=FMath::Sin(Pitch)*58.f;
        M.Rise=FMath::Clamp(Approach(M.Rise,Lift,18.f,Dt),-23.f*M.Prone,28.f*M.Prone);
        const float Reach=M.Prone*58.f;
        const FVector Spine=S.Feet+Up(S.Height()-M.Rise);
        const FVector Front=Spine+X*Reach+Up(M.Rise);
        FSurfaceHit Mask;
        float Available=Reach;
        if(Field.Sweep(Spine,Front,Mask,17.f)) Available*=FMath::Max(0.f,Mask.Fraction-.03f);
        M.Reach=FMath::Min(Available,Approach(M.Reach,Reach,24.f,Dt));
        M.Crawl=Approach(M.Crawl,Sat(float(S.Motion.Size2D())/92.f),13.f,Dt);
    }
    else M.Reach=M.Rise=M.Crawl=M.Pitch=0;
    float Lean=S.Grounded && !Sprint?C.Lean*(1-.63f*M.Prone)*(1-M.Skid):0.f;
    if(Lean!=0)
    {
        FSurfaceHit Cover;
        FVector From=S.Feet+Up(S.Height())+X*M.Reach;
        if(Field.Sweep(From,From+Y*(Lean*35),Cover,4)) Lean*=FMath::Clamp(Cover.Fraction*.86f,0.f,1.f);
    }
    S.Lean=Approach(S.Lean,Lean,15,Dt);
    Gun.Raise=Dec(Gun.Raise,Dt*3.2f);
    const bool LongGun=S.Bag.Key()==BWGun::Bolt;
    const bool Cycling=LongGun && Gun.LastShot>.122f && (Gun.LastShot<.861f || !S.Bag.Hand().Rounds);
    const bool Shouldering=C.Aim && Gun.Free() && S.Ready() && !Cycling;
    const float SpeedADS=!Shouldering?17.f:(LongGun?8.6f:S.Bag.Key()==BWGun::LMG?11.7f:S.Bag.Key()==BWGun::DMR?13.3f:16.f);
    Gun.Shoulder=Approach(Gun.Shoulder,Shouldering?1.f:0.f,SpeedADS,Dt);
    if(!League && S.Id!=Watching && S.Visual.Visible && S.Visual.LOD==0)
    {
        float Obstruction=0;
        if(Gun.Free() && S.Ready() && Gun.Shoulder<.95f)
        {
            const auto& Rifle=S.Bag.Hand();
            const auto Range=Rifle.Quiet()?BWFit::Basis(Rifle.Key).End:ArmSpec(Rifle.Key).Muzzle.X;
            FSurfaceHit Contact;
            auto Origin=S.Eye()-Up(10);
            if(Field.Sweep(Origin,Origin+S.Facing.Vector()*(Range+33),Contact,6))
                Obstruction=Ramp(.986f,.26f,Contact.Fraction);
        }
        M.Wall=Approach(M.Wall,Obstruction,16.f,Dt);
        if(M.Wall<.001f) M.Wall=0;
    }
}
