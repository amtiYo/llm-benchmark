#include "Raid.h"
using namespace BW;

// Use the centre of the climbable volume, never the outer mesh bounds.
// The same traversal also works for boarding a hull from the water.
int32 FRaid::NearestLadder(const FTrooper& S,bool TestView) const
{
    if(S.Dead || S.Downed || S.Climb.Id>=0 || S.Drop!=EDescent::Ground || S.Vehicle>=0 ||
        S.Handling.Action==EManipulation::Vault || Time-S.Climb.Released<.28f) return -1;
    int32 Pick=-1;
    float Best=MAX_flt;
    for(int32 I0=0;I0<Field.Ladders.Num();++I0)
    {
        const auto& L=Field.Ladders[I0];
        if(!Field.Sound(L.Piece) || !Field.Sound(L.Deck)) continue;
        float H=S.Feet.Z-L.Start.Z;
        if(H< -74 || H>L.Height()+76) continue;
        const bool Top=H>L.Height()-52;
        FVector Goal=L.Start+Up(FMath::Clamp(H,0.f,L.Height()));
        float Dist=FVector::Dist2D(S.Feet,Goal);
        float Exit=FVector::Dist2D(S.Feet,L.Exit);
        if(Dist>L.Radius+51 && !(Top && Exit<L.Radius+39)) continue;
        FVector Target=Goal+L.Face*35+Up(Top?12:151);
        FVector Dir=(Target-S.Eye()).GetSafeNormal();
        const float Facing=Dir|S.Facing.Vector();
        if(TestView && Facing<-.06f && (Dist>65 || Top)) continue;
        if(TestView && Dist>105 && Facing<.28f && !Top) continue;
        // Check across the room at chest height to avoid mounting through walls.
        FVector A=S.Feet+Up(Top?81:105);
        FVector B=Goal+Up(Top?81:105);
        if(!Field.Sight(A,B,L.Piece)) continue;
        float Score=Dist+125*(1-Facing);
        if(Score<Best) {Best=Score;Pick=I0;}
    }
    return Pick;
}

void FRaid::Mount(FTrooper& S,int32 Access)
{
    if(!Field.Ladders.IsValidIndex(Access) || S.Dead || S.Downed || S.Climb.Id>=0) return;
    const auto& L=Field.Ladders[Access];
    auto& C=S.Climb;
    C=FClimbing();
    C.Id=Access;
    C.Rise=FMath::Clamp(float(S.Feet.Z-L.Start.Z),0.f,L.Height());
    C.Automatic=C.Rise>L.Height()-53?-1:1;
    C.Origin=S.Feet;
    S.Handling=FHandlingState();
    S.JumpBuffer=S.Run=S.Speed=S.Lean=S.VerticalBob=0;
    S.Crouch=S.Swimming=0;
    S.Posture=FPosture();
    S.Grounded=S.Water=S.Duck=false;
    S.Motion=FVector::ZeroVector;
    S.Standing=-1;
    if(!S.Id) Lens.ToggledDuck=Lens.ToggledAim=Lens.ToggledSprint=false;
    Cue(EBeat::Step,S.Eye(),L.Face,S.Id,3,.8f);
    if(Testing) UE_LOG(LogTemp,Display,TEXT("Breakwater | %.1fs %d mounted ladder %d at %.1f, toward %s"),
        Time,S.Id,Access,C.Rise,C.Automatic>0?TEXT("deck"):TEXT("ground"));
}
void FRaid::Ascend(FTrooper& S,float Dt)
{
    auto& C=S.Climb;
    const auto& L=Field.Ladders[C.Id];
    auto& Input=S.Input;
    const bool Bot=S.Id>0 || League;
    const float Total=L.Height();
    const float Facing=L.Face.Rotation().Yaw;
    const bool Jump=Input.Jump && !Bot;
    const bool Forced=S.Downed || S.Dead || !Field.Sound(L.Piece) || !Field.Sound(L.Deck);
    const bool LetGo=Forced || Jump || (Input.Use && !Bot);
    Input.Use=false;
    S.Facing.Yaw=Turn(S.Facing.Yaw,Facing,FMath::Max(0.f,FMath::Min(400.f*Dt,
        FMath::Abs(Angle(S.Facing.Yaw,Facing))-72.f*Ease(C.Grip))));
    S.Facing.Pitch=FMath::Clamp(S.Facing.Pitch,-68.,78.);
    if(!C.Mounted && !LetGo)
    {
        C.Grip=Sat(C.Grip+Dt*3.48f);
        C.Mounted=C.Grip>=1;
        S.Feet=FMath::Lerp(C.Origin,L.Start+Up(C.Rise),Ease(C.Grip));
        S.Facing.Pitch=Approach(S.Facing.Pitch,(C.Automatic>0?24:-28),4,Dt);
        return;
    }
    if(!Bot && FMath::Abs(Input.Along)>.05f) C.Automatic=0;
    const float Dir=C.Automatic!=0?C.Automatic:Input.Along;
    const float Speed=Dir>=0 ? (Input.Sprint?248:192):(Input.Sprint?385:285);
    C.Speed=Approach(C.Speed,Dir*Speed,15,Dt);
    if(C.Dismount<=0 && !LetGo)
    {
        C.Rise=FMath::Clamp(C.Rise+Dt*C.Speed,0.f,Total);
        S.Step=C.Rise/L.Rung*UE_PI;
        S.Feet=L.Start+Up(C.Rise);
        S.Motion=Up(C.Speed);
        C.Foot+=Dt*FMath::Abs(C.Speed);
        if(C.Foot>=L.Rung*1.76f)
        {
            C.Foot-=L.Rung*1.76f;
            Cue(EBeat::Step,S.Feet+Up(53),L.Face,S.Id,3,.83);
            Report(S.Feet,S.Id,980);
        }
        if(C.Speed>0 && C.Rise>=Total)
        {
            C.Dismount=.001f;
            C.Speed=0;
        }
    }
    if(C.Dismount>0 && !LetGo)
    {
        C.Dismount=Sat(C.Dismount+Dt*2.56f);
        S.Feet=FMath::Lerp(L.Top,L.Exit,Ease(C.Dismount))+Up(19*FMath::Sin(C.Dismount*UE_PI));
        S.Motion=FVector::ZeroVector;
        S.Facing.Pitch=Approach(S.Facing.Pitch,-2,7,Dt);
    }
    if(!LetGo && C.Dismount<1 && !(C.Rise<=0 && C.Speed<0)) return;
    bool Deck=C.Dismount>=1.f;
    if(Testing) UE_LOG(LogTemp,Display,TEXT("Breakwater | %.1fs %d released ladder %d Z %.1f, deck %d, forced %d"),
        Time,S.Id,C.Id,S.Feet.Z,int(Deck),int(Forced));
    C.Id=-1;
    C.Released=Time;
    S.Motion=FVector::ZeroVector;
    if(LetGo)
    {
        S.Motion=-L.Face*(Jump?214:66)+Up(Jump?286:-57);
        S.LastJump=Time;
        S.JumpBuffer=0;
    }
    else
    {
        S.Grounded=Deck || L.Start.Z>0;
        S.LastGround=Time;
        if(!Deck && !S.Grounded)
        {
            S.Water=true;
            S.Swimming=1;
            S.Motion=-L.Face*60;
        }
        if(!S.Id) Lens.Landing=Deck?.33f:.15f;
        Cue(EBeat::Land,S.Feet,FVector::UpVector,S.Id,3,.42);
    }
    S.Handling.Raise=1;
    S.Handling.Delay=.29f;
    if(Bot)
    {
        auto& Mind=S.Brain;
        Mind.Path.Reset();
        Mind.Route.Reset();
        Mind.Origin=Mind.LastPos=S.Feet;
        Mind.Replan=Mind.NoProgress=Mind.Decision=0;
        Mind.MoveCheck=Time+.73f;
    }
}

// Treat a ladder as a connection between two navigable floors. The bot keeps
// its real tactical objective during the approach, including its reservation.
bool FRaid::RouteClimb(FTrooper& S)
{
    auto& B=S.Brain;
    B.ClimbGoal=-1;
    if(S.Downed || !B.Travel || FMath::Abs(S.Feet.Z-B.Goal.Z)<198 ||
       S.Handling.Action==EManipulation::Vault || Time-S.Climb.Released<.33f) return false;
    float Score=MAX_flt;
    bool GoingUp=false;
    for(int32 I0=0;I0<Field.Ladders.Num();++I0)
    {
        const auto& L=Field.Ladders[I0];
        bool Afloat=L.Start.Z<0;
        const bool Upward=FMath::Abs(B.Goal.Z-L.Exit.Z)<70 && (S.Water==Afloat) &&
            FVector::DistSquared2D(B.Goal,L.Exit)<(Afloat?4700*4700:1200*1200);
        const bool Downward=FMath::Abs(S.Feet.Z-L.Exit.Z)<45 && !Afloat &&
            FVector::DistSquared2D(S.Feet,L.Exit)<1120*1120;
        if(!Upward && !Downward) continue;
        if(!Field.Sound(L.Piece) || !Field.Sound(L.Deck)) continue;
        if(Upward && S.Feet.Z>L.Exit.Z-124) continue;
        FVector ApproachPoint=Upward?L.Start:L.Exit;
        float Dist=FVector::DistSquared(S.Feet,ApproachPoint);
        if(Dist<Score && Dist<7320*7320){B.ClimbGoal=I0;Score=Dist;GoingUp=Upward;}
    }
    if(B.ClimbGoal<0) return false;
    const auto& L=Field.Ladders[B.ClimbGoal];
    B.ClimbPoint=GoingUp?L.Start:L.Exit;
    if(NearestLadder(S,false)!=B.ClimbGoal) return false;
    S.Facing=L.Face.Rotation();
    Mount(S,B.ClimbGoal);
    B.MoveUntil+=L.Height()*.0053f+1;
    return true;
}
