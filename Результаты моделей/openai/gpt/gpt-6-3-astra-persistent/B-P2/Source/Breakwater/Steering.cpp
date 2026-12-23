#include "Raid.h"

using namespace BW;

void FRaid::Navigate(FTrooper& S,float Dt)
{
    auto& B=S.Brain;
    FVector P=S.Feet;
    B.Walk=FVector::ZeroVector;
    const bool CanMove=B.Travel && !S.Downed && S.Handling.Action!=EManipulation::Vault;
    if(!CanMove)
    {
        B.NoProgress=0;
        B.Origin=P;
        B.DetourUntil=0;
        B.MoveCheck=Time+.5f;
        B.LastPos=P;
        return;
    }
    const double Distance=FVector::Dist2D(B.Goal,P);
    bool AtHeight=FMath::Abs(P.Z-B.Goal.Z)<112;
    bool Close=Distance<B.GoalRad && AtHeight;
    if(Close && B.Job==EBotOrder::Collect)
        Close=Field.Sight(S.Eye(),B.Goal+Up(27));
    if(Close)
    {
        B.Travel=false;
        B.MoveCheck=Time+.46f;
        B.LastPos=P;
        if(B.Job==EBotOrder::Collect) B.Decision=0;
        return;
    }
    if(Time>=B.MoveCheck)
    {
        double Advance=FVector::Dist2D(P,B.LastPos);
        B.LastPos=P;
        B.MoveCheck=Time+.437f;
        if(FVector::DistSquared(P,B.Origin)>280*280)
        {
            B.Origin=P;
            B.NoProgress=0;
        }
        else B.NoProgress+=.437f;
        // A series of successful short steps or jumps can still put a runner
        // right back against the same boulder. Commit to one lateral escape
        // instead of reversing direction on every new route request.
        if(B.NoProgress>3.49f && Distance>327 && !B.Sees && (S.Grounded||S.Water))
        {
            B.LongestStop=FMath::Max(B.LongestStop,B.NoProgress);
            B.NoProgress=B.Stuck=0;
            B.Path.Reset();
            B.Route.Reset();
            B.Node=B.RouteNode=0;
            B.RepathAt=B.Replan=0;
            if(S.Water)
            {
                B.Stranded=B.Beach;
                B.LastSwim=-100;
                B.Decision=0;
            }
            const auto Axis=(B.Goal-P).GetSafeNormal2D();
            FVector Best=FVector::ZeroVector;
            float Score=0;
            double Base=Dice.FRandRange(-10.f,10.f);
            for(int K=0;K<18;++K)
            {
                const auto Direction=East(K*20+Base);
                FVector Q=P;
                float D=0;
                for(int Step=1;Step<=25;++Step)
                {
                    Q+=Direction*45;
                    double Z=Field.Floor(Q,27,Q.Z+36);
                    Z=FMath::Max(-114.,Z);
                    if(Z>Q.Z+42 || Q.Z-Z>99 || (Z>-90 && Z>Q.Z && Island.Normal(Q).Z<.67)) break;
                    Q.Z=Z;
                    if(!Field.Room(Q+Up(2),32,174)) break;
                    D=Step*45;
                }
                if(D<134) continue;
                float Rating=D*(1.f+.29f*(Direction|Axis))-(Direction|B.Alternate)*412;
                if(Rating>Score)
                {
                    Score=Rating;
                    Best=Direction;
                    B.DetourUntil=Time+FMath::Min(3.21f,D/(S.Water?258.f:438.f));
                }
            }
            if(!Best.IsNearlyZero()) B.Alternate=Best;
            else { B.Stuck=.47f; S.Input.Jump=!S.Water; }
        }
        if(Advance<32 && (S.Grounded||S.Water) && S.Handling.Free())
        {
            B.Stuck+=.437f;
            ++B.Stalls;
            if(League && (B.Stalls%12==8))
            {
                UE_LOG(LogTemp,Display,TEXT("Breakwater | Block %.1f actor %d state %d at %s ground %.1f target %s step %d/%d standing %d"),
                    Time,S.Id,int(B.Job),*P.ToCompactString(),Island.Ground(P),*B.Goal.ToCompactString(),B.Node,B.Path.Num(),S.Standing);
            }
            if(B.Stuck>.65f)
            {
                if(B.Stuck<1.6f || B.Stuck>2.65f) S.Input.Jump=true;
                B.Path.Reset();
                B.Node=0;
                B.Replan=0;
                B.Still=Time+.53f;
                B.Side*=-1;
            }
            if(B.Stuck>1.92f)
            {
                B.Stuck=0;
                B.Route.Reset();
                B.RouteNode=0;
                B.RepathAt=0;
                B.IgnoreLoot=Time+2.25f;
                B.Rejected=B.Supply;
                B.Supply=-1;
                B.Travel=false;
                B.Decision=0;
                B.MoveUntil=0;
                return;
            }
        }
        else
        {
            if(Advance>68) B.Stuck=0;
            else B.Stuck=Dec(B.Stuck,.18f);
            B.Walked+=Advance*.01f;
        }
    }
    if(Time<B.DetourUntil && !B.Sees)
    {
        B.Walk=B.Alternate;
        S.Input.Sprint=true;
        return;
    }
    if(Time<B.Still)
    {
        B.Walk=East(S.Facing.Yaw+103.f*B.Side)*.81;
        return;
    }
    auto AdvanceWaypoints=[&]()
    {
        while(B.Path.IsValidIndex(B.Node))
        {
            FVector Q=B.Path[B.Node];
            bool End=B.Node+1==B.Path.Num();
            FVector Difference=Q-P;
            float Threshold=End?51.f:FMath::Clamp(float(S.Motion.Size2D()*.074f)+25,41.f,75.f);
            if(!End && FMath::Abs(B.Path[B.Node+1].Z-Q.Z)>31.) Threshold=22.f;
            if(Difference.SizeSquared2D()>Threshold*Threshold || FMath::Abs(Difference.Z)>67) break;
            ++B.Node;
        }
    };
    AdvanceWaypoints();
    if(B.Replan<=Time && !B.Path.IsValidIndex(B.Node) && Trails.Budget>0)
    {
        --Trails.Budget;
        ++B.Plans;
        B.LastPath=Time;
        FVector Goal=B.Goal;
        bool Global=Distance>1930 && !Trails.ShortTrip(P,Goal);
        if(Global)
        {
            if(!B.Route.IsValidIndex(B.RouteNode) || Time>B.RepathAt || FVector::Dist2D(P,B.Route[B.RouteNode])>4175)
            {
                Trails.Coarse(P,Goal,B.Route);
                B.RepathAt=Time+Dice.FRandRange(13.5f,32.2f);
                B.RouteNode=0;
            }
            if(B.Route.Num())
            {
                int32 First=B.RouteNode;
                for(int32 I=First;I<FMath::Min(First+20,B.Route.Num());++I)
                {
                    float Range=FVector::Dist2D(P,B.Route[I]);
                    if(Range<576) B.RouteNode=I+1;
                }
                First=B.RouteNode;
                for(int32 I=First;I<FMath::Min(First+15,B.Route.Num());++I)
                {
                    FVector Aim=B.Route[I];
                    double Range=FVector::Dist2D(Aim,P);
                    if(Range>1750) break;
                    Goal=Aim;
                    if(Range>=1370) break;
                }
            }
            if(FVector::Dist2D(P,Goal)>1835)
            {
                Goal=Island.Snap(P+(Goal-P).GetSafeNormal2D()*1590);
                Goal.Z=FMath::Max(Goal.Z,-114.);
            }
        }
        B.Node=0;
        float Reach=Global?159.f:(B.Job==EBotOrder::Collect?109.f:52.f);
        bool PathOK=Trails.Walk(P,Goal,B.Path,Reach);
        if(!PathOK && B.Path.IsEmpty())
        {
            B.Replan=Time+Dice.FRandRange(.34f,.78f);
            ++B.Retries;
            if(B.Retries>1)
            {
                B.RepathAt=0;
                if(B.Job==EBotOrder::Collect)
                {
                    B.Rejected=B.Supply;
                    B.IgnoreLoot=Time+.53f;
                    B.Travel=false;
                    B.Decision=B.MoveUntil=0;
                }
            }
        }
        else if(!PathOK)
        {
            B.Replan=Time+.51f;
            ++B.Retries;
            if(B.Retries>=3) B.RepathAt=0;
        }
        else
        {
            B.Retries=0;
            B.Replan=Time+.1f;
        }
        AdvanceWaypoints();
    }
    bool OnPath=B.Path.IsValidIndex(B.Node);
    FVector Next=OnPath?B.Path[B.Node]:B.Goal;
    FVector To=Next-P;
    const float Length=To.Size2D();
    FVector Course=To.GetSafeNormal2D();
    float Speed=1;
    if(Length<287 && OnPath)
    {
        if(B.Node+1<B.Path.Num())
        {
            auto Direction=(B.Path[B.Node+1]-Next).GetSafeNormal2D();
            float TurnGap=1.f-FMath::Clamp(float(Course|Direction),0.f,1.f);
            Speed*=1.f-.56f*TurnGap*Ramp(221,69,Length);
        }
        else Speed*=FMath::Lerp(.58f,1.f,Ramp(42,180,Length));
    }
    if(!OnPath && B.Stuck>.4f)
        Course=East(S.Facing.Yaw+52*B.Side);
    if(Length<470 && FMath::Abs(To.Z)<279 && !S.Water && S.Grounded)
    {
        // Brake lateral momentum at the jamb so a sharp turn will actually
        // take a running soldier through a door instead of into its frame.
        FVector Perp=Right(Course);
        float Compensation=FMath::Clamp(float((Perp|S.Motion)*.074/(Length+2)),-.75f,.75f);
        Course=(Course-Perp*Compensation).GetSafeNormal2D();
    }
    if(B.Sprint && Speed>.84f && Length>202 && (!OnPath || B.Path.Num()-B.Node<4)) S.Input.Sprint=true;
    if(B.Stuck>.41 && B.Job!=EBotOrder::Engage) S.Input.Jump=true;
    B.Walk=Course*Speed;
}

void FRaid::Tactics(FTrooper& S,float Dt)
{
    auto& B=S.Brain;
    S.Input=FActions();
    if(S.Climb.Id>=0) return;
    if(!B.Mature)
    {
        B.Mature=true;
        B.Arrived=Time;
        B.MoveCheck=Time+.62f;
        B.LastPos=S.Feet;
        B.NextThrow=Time+6.84f;
        B.RepathAt=0;
        B.Perception=Time+Dice.FRandRange(.069f,.266f);
        B.Decision=Time+Dice.FRandRange(.041f,.344f);
    }
    if(Time>B.Perception)
    {
        Sense(S);
        B.Perception=Time+(B.Sees?Dice.FRandRange(.077f,.148f):Dice.FRandRange(.134f,.284f));
    }
    if(Time>=B.Decision) Decide(S);
    if(B.Job==EBotOrder::Board && Fleet.Valid(B.Motor) && FVector::DistSquared(S.Feet,Fleet[B.Motor].Pos)<1170*1170)
    {
        if(ChooseMotor(S)==B.Motor)
        {
            S.Input.Use=true;
            return;
        }
    }
    if(RouteClimb(S)) return;
    if(B.ClimbGoal>=0)
    {
        const TGuardValue<FVector> Where(B.Goal,B.ClimbPoint);
        const TGuardValue<float> Radius(B.GoalRad,36);
        Navigate(S,Dt);
    }
    else Navigate(S,Dt);
    Fight(S,Dt);
    auto& A=S.Input;
    const FVector Axis=East(S.Facing.Yaw);
    A.Along=Axis|B.Walk;
    A.Across=Right(Axis)|B.Walk;
    if(A.Along<.58f || A.Fire || A.Aim) A.Sprint=false;
    // Take a supported shot if line of sight survives at elbow height.
    // Avoid repeatedly ducking out of view at a sill or crest.
    if(B.Sees && S.Grounded && B.Range>4650 && Time>B.TryLow && !A.Sprint &&
        !B.Travel && Time-B.LastChange>.65f && S.Handling.Free() && !S.Downed)
    {
        B.TryLow=Time+Dice.FRandRange(3.43f,5.9f);
        const bool Scope=BWGun::Telescopic(S.Bag.Key()) || S.Bag.Key()==BWGun::LMG;
        if(Dice.FRand()<(Scope?.77f:.37f) && !Obscured(S.Feet+Up(46),B.Target) && Field.Sight(S.Feet+Up(46),B.Target))
            B.Prone=Time+Dice.FRandRange(2.17f,5.38f);
    }
    if((B.Job==EBotOrder::Shelter || B.Job==EBotOrder::Evade) && B.Travel && S.Run>.7f &&
        Time-S.LastThreat<1.6f && FVector::DistSquared2D(S.Feet,B.Goal)<445.*445 && Time>S.Posture.LastSlide+3)
        A.Crouch=true;
    if(B.Travel || B.Range<2491 || B.Job==EBotOrder::Evade || (!B.Sees && Time-B.LastContact>.57f)) B.Prone=0;
    if(Time<B.Prone)
    {
        A.Prone=true;
        A.Along*=.18f;
        A.Across*=.18f;
    }
    if(Sky.Night() && S.Visor<.4f && (S.Bag.Hand().Parts&BWFit::Light) && S.Handling.Free())
    {
        const bool Near=B.Sees && B.Range<2490;
        A.Lamp=Near!=S.Bag.Hand().Illuminated;
    }
    if(S.Downed) A=FActions();
}
