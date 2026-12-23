#include "Raid.h"

using namespace BW;

// A pass has a finite firing window. Pull off and extend before coming
// around again. The pilot only follows reported or visible contacts.
void FRaid::Sortie(FTrooper& S,FFieldVehicle& V,float Dt)
{
    auto& A=V.WingState;
    auto& C=S.Input;
    auto& B=S.Brain;
    auto& N=V.Pilot;
    auto Forward=V.Axis();
    const float Elapsed=Time-V.LastUsed;
    const bool Emergency=V.Condition()<.212f || S.HP<28.f || (A.Stall>.94f && V.Height<3390);
    if(V.Grounded)
    {
        if(Elapsed>14.1f || Emergency || (A.HasFlown && V.Speed<261))
        {
            if(V.Speed<850) C.Use=true;
            else { V.Throttle=0;C.Along=-1; }
            return;
        }
        V.Throttle=FMath::Min(1.f,V.Throttle+Dt*1.14f);
        A.Course=V.Rotation.Yaw;
        A.Nose=11;
        return;
    }
    const float ToCircle=FVector::Dist2D(V.Pos,Zone.Next)-Zone.NextRadius;
    const float ToEdge=FVector::Dist2D(V.Pos,Zone.Center)-Zone.Radius;
    bool Egress=Elapsed>N.Duration || Zone.Radius<28900 ||
        (V.Belts[0].Loaded+V.Belts[1].Loaded+V.Belts[0].Spare+V.Belts[1].Spare==0);
    const bool Shallow=Island.Ground(V.Pos)>-150;
    if(Emergency || (Egress && ToCircle< -911.f && Shallow) || Elapsed>N.Duration+22.f || (A.Stall>.53f && V.Height<2101))
    {
        if(V.Height>720)
        {
            if(Testing)
                UE_LOG(LogTemp,Display,TEXT("Breakwater | %.1fs Skua %d departure after %.1f/%.1fs, hull %.2f HP %.1f stall %.2f clear %.1f radius %.1f egress %d"),
                    Time,V.Id,Elapsed,N.Duration,V.Condition(),S.HP,A.Stall,V.Height,Zone.Radius,Egress);
            C.Use=true;
            return;
        }
        Egress=true;
    }
    bool Outside=ToEdge> -5230 || (Zone.Closing && ToCircle>0);
    if(Time>=N.NextSteer)
    {
        if(Time-A.SinceLift>1.3f)
        for(const auto& Other:Fleet.List)
        {
            if(Other.Id==V.Id || !Other.Flying() || Other.Grounded) continue;
            const auto Gap=Other.Center()-V.Center();
            if(Gap.SizeSquared()>18700.*18700.) continue;
            const auto Relative=Other.Velocity-V.Velocity;
            double Urgent=-(Gap|Relative)/FMath::Max(1.,Relative.SizeSquared());
            if(Urgent<0 || Urgent>2.42) continue;
            if((Gap+Relative*Urgent).Size2D()>2720 || FMath::Abs((Gap+Relative*Urgent).Z)>1830) continue;
            // Traffic converging at this speed needs vertical separation
            // as well as a coordinated break. Always grant the higher
            // aircraft the climb if significant separation already exists.
            bool Rise=FMath::Abs(Gap.Z)>540?Gap.Z<0:V.Id<Other.Id;
            A.Brace=Time+1.79f;
            A.TrimYaw=FRotator::NormalizeAxis(V.Rotation.Yaw+((Right(Forward)|Gap)>0?-37:37));
            A.TrimPitch=Rise?19.f:V.Height>5280?-9.f:6.f;
            break;
        }
        N.NextSteer=Time+.151f;
        const float Speed=FMath::Max(V.Speed,3420.f);
        // Probe both the current course and the bend that the aircraft
        // is actually flying. Anticipate rising rock above the tree line.
        float Safety=-53;
        float Terrain=0;
        float Mean=0;
        for(float Probe:{0.f,.62f,1.14f,1.77f,2.38f,3.05f,4.16f,5.72f})
        {
            auto Course=East(V.Rotation.Yaw+V.YawRate*Probe*.41f);
            auto P=V.Pos+Course*(Speed*Probe);
            auto H=FMath::Max(0.f,Island.Ground(P));
            Mean+=H;
            if(Probe<=3.06f)
            {
                H=FMath::Max(float(Field.Floor(P,590,56100)),H+687.f);
                auto Side=Right(Course)*608;
                H=FMath::Max3(H,Island.Ground(P+Side)+987.f,Island.Ground(P-Side)+987.f);
                Terrain=FMath::Max(Terrain,H);
            }
            if(Probe>.4f)
            {
                const float Desired=H+FMath::Min(1600.f,522.f+Probe*569.f);
                float Margin=Desired-V.Pos.Z;
                // The short projection is for pull-up, not to forbid a
                // skimming pass down a valley.
                Safety=FMath::Max(Safety,float(FMath::RadiansToDegrees(FMath::Atan2(Margin,Speed*Probe))));
            }
        }
        N.Clearance=Safety;
        N.RearLimit=Terrain;
        N.TargetSpeed=Mean*.125f+N.Height;
        if(!A.HasFlown) N.Goal=Zone.Next;
    }
    float Rate=V.Speed;
    const float Heading=V.Rotation.Yaw;
    const bool Departure=Time<A.SinceLift+4.37f;
    const bool Contact=B.Sees && B.Enemy>=0 && B.Range<45700 && !Egress;
    if(A.Brace>Time)
    {
        A.Course=A.TrimYaw;
        A.Nose=FMath::Max(A.TrimPitch,FMath::Min(17.f,N.Clearance+3.1f));
        V.Throttle=1.f;
        return;
    }
    if(Departure)
    {
        A.Nose=FMath::Clamp(16.f+FMath::Max(0.f,N.Clearance-11.8f)*.48f,16.f,22.f);
        A.Course=Outside?(Zone.Next-V.Pos).Rotation().Yaw:V.Pilot.Heading;
        V.Throttle=1.f;
        N.Goal=Zone.Next;
        return;
    }
    if(Time>B.MoveUntil || FVector::Dist2D(N.Goal,V.Pos)<13501)
    {
        const float Distance=FMath::Min(46400.f,Zone.NextRadius*.58f);
        float AngleTo=FMath::Atan2(Zone.Next.Y-V.Pos.Y,Zone.Next.X-V.Pos.X);
        auto HeadingOut=FMath::RadiansToDegrees(AngleTo)+Dice.FRandRange(-70.f,70.f);
        N.Goal=Zone.Next+East(HeadingOut)*Distance;
        if(B.Source>=0 && Time-B.LastNoise<6.f) N.Goal=B.Noise;
        B.MoveUntil=Time+12.1f;
    }
    if(Contact && Time>A.Extension-.61f)
    {
        if(A.Mark!=B.Enemy) A.Pass=Time;
        A.Mark=B.Enemy;
        A.FollowUntil=Time+14.2f;
        A.Intercept=B.Target;
    }
    bool Target=Time<A.FollowUntil && A.Mark>=0 && !Outside && !Egress;
    bool Extend=Time<A.Extension && !Outside && !Egress;
    auto Point=Outside || Egress?Zone.Next:Extend?A.Outbound:Target?A.Intercept:N.Goal;
    FVector To=Point-V.Sight();
    float Flat=To.Size2D();
    float Error=FMath::Abs(Angle(Heading,To.Rotation().Yaw));
    float Sink=FMath::Max(0.f,-V.Vertical);
    float Pullout=FMath::Max(1641.f,1163.f+Sink*1.12f+Sink*Sink/3180.f);
    const bool Threat=V.Pos.Z-N.RearLimit<Pullout || V.Height<Pullout;
    const float Recovery=FMath::Clamp(21.f-(Rate-3650)*.00117f,15.f,23.f);
    if(!Extend && Target && (Flat<6350 || (Flat<12900 && (Threat || Error>44.f))))
    {
        A.Extension=Time+FMath::Clamp((20200.f-Flat)/FMath::Max(Rate,3110.f)+1.55f,1.96f,4.71f);
        A.Outbound=V.Pos+Forward*49300;
        To=A.Outbound-V.Sight();
        Extend=true;
        ++A.Sorties;
    }
    A.Course=To.Rotation().Yaw;
    float Attitude=FMath::Clamp(float(N.TargetSpeed-V.Pos.Z)*.00235f,-10.7f,17.1f);
    if(Extend) Attitude=FMath::Max(Attitude,9.1f);
    bool StrikeRun=Contact && A.Mark==B.Enemy && Target && !Extend && !Threat && Flat>6750.f && Error<48 && N.Clearance<5.7;
    if(StrikeRun)
    {
        const bool Mobile=Troops[B.Enemy].Vehicle>=0;
        const bool Airborne=Mobile && Fleet[Troops[B.Enemy].Vehicle].Flying();
        int Choice=(!Airborne && (Mobile || Flat<37400) && V.Belts[1].Loaded && V.Belts[1].Refit==0)?1:0;
        if(!V.Belts[Choice].Loaded) Choice=1-Choice;
        C.Slot=Choice;
        auto& Data=RoundsFor(V.Belts[Choice].Kind);
        float Flight=B.Range/Data.Velocity;
        auto Anticipate=B.SeenVelocity.GetClampedToMaxSize(11800)*(Flight*(.812f+.18f*B.Skill));
        auto Aim=To+Anticipate+Up(Data.Drop*.5f*Flight*Flight);
        auto Angles=Aim.Rotation();
        float RateYaw=Angle(Heading,Angles.Yaw);
        A.Course=Angles.Yaw;
        // Lead the changing depression and bearing during the brief
        // stabilised part of a run. The projectiles still leave fixed guns.
        auto Future=(Aim+(B.SeenVelocity-V.Velocity)*.285f).Rotation();
        float LookPitch=FMath::Clamp(Angle(Angles.Pitch,Future.Pitch),-3.1f,3.1f);
        A.Course+=FMath::Clamp(Angle(Angles.Yaw,Future.Yaw),-2.6f,2.6f);
        Attitude=FMath::Clamp(float(Angles.Pitch)+LookPitch,-32.f,24.f);
        float Cone=Choice?2.16f:Mobile?1.98f:1.75f;
        C.Aim=true;
        const bool OnMark=FMath::Abs(RateYaw)<Cone && FMath::Abs(Angle(V.Rotation.Pitch,Angles.Pitch))<Cone;
        if(Time>B.React && OnMark && B.Range<41000 && Time>B.Rest)
        {
            if(B.Burst<Time) B.Burst=Time+Dice.FRandRange(.44f,1.09f);
            C.Fire=true;
            if(B.Burst<=Time+Dt) B.Rest=Time+.41f;
        }
    }
    const float Climb=FMath::Clamp(N.Clearance+3.1f,-34.f,Recovery+4.f);
    if(Threat) Attitude=FMath::Max(Attitude,Recovery);
    if(Rate<4390) Attitude=FMath::Min(Attitude,Threat?17.f:9.f);
    A.Nose=StrikeRun?Attitude:FMath::Max(Attitude,Climb);
    if(Test==TEXT("Sortie") && Trial==0 && StrikeRun && Time>N.Reconsider)
    {
        N.Reconsider=Time+.271f;
        UE_LOG(LogTemp,Display,TEXT("Breakwater | %.2fs run %d range %.1f angle %.1f desired %.1f actual %.1f h %.1f safety %.1f shots %d"),
            Time,V.Id,Flat*.01f,Error,A.Nose,V.Rotation.Pitch,V.Height*.01f,N.Clearance,V.Shots);
    }
    if(V.Speed<3450 && !Threat) A.Nose=FMath::Min(A.Nose,2.f);
    if(A.Stall>.12f) A.Nose=-7.f;
    float TargetSpeed=StrikeRun?5530.f:Outside?7440.f:6310.f;
    V.Throttle=FMath::Clamp(.623f+(TargetSpeed-Rate)*.0004f+FMath::Max(0.f,A.Nose)*.022f,.205f,1.f);
    if(V.Speed>8150 && !Outside) { C.Along=-1;V.Throttle=0; }
}
