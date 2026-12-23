#include "Raid.h"

using namespace BW;

namespace BulletMath
{
bool Capsule(FVector A,FVector Dir,FVector Lo,FVector Hi,double R,double& Until)
{
    const FVector Axis=Hi-Lo;
    const FVector Offset=A-Lo;
    const double L=Axis|Axis;
    const double H=Offset|Axis;
    const double V=Dir|Axis;
    const double Length=Dir|Dir;
    if(Length<1.e-8) return false;
    const double D=Offset|Dir;
    const double Q=(Offset|Offset)-R*R;
    double a=Length*L-V*V;
    double b=L*D-V*H;
    double c=L*Q-H*H;
    double Disc=b*b-a*c;
    if(Disc>=0 && a>1.e-6)
    {
        const double T=(-b-FMath::Sqrt(Disc))/a;
        double E=H+T*V;
        if(E>0 && E<L && T>=0 && T<Until)
        {
            Until=T;
            return true;
        }
    }
    bool Hit=false;
    for(const FVector& Center:{Lo,Hi})
    {
        const FVector Delta=A-Center;
        double U=Delta|Dir;
        double W=(Delta|Delta)-R*R;
        Disc=U*U-Length*W;
        if(Disc<0) continue;
        double T=W<0?0:(-U-FMath::Sqrt(Disc))/Length;
        if(T>=0 && T<Until) { Until=T;Hit=true; }
    }
    return Hit;
}

bool Explodes(int K){ return BWGun::Heavy(K) || K==BWGun::Frag; }
FExplosion Payload(const FTracer& T,FVector P,FVector N)
{
    const bool Thrown=T.Kind==BWGun::Frag;
    const bool Main=T.Kind==BWGun::Tank;
    float R=Main?827.f:T.Kind==BWGun::Launcher?681.f:T.Kind==BWGun::Cannon?452.f:Thrown?590.f:604.f;
    float Scale=Main?1.57f:Thrown?.89f:T.Kind==BWGun::Cannon?.72f:1.f;
    EDeath Death=Thrown?EDeath::Grenade:(BWGun::Shell(T.Kind)?EDeath::Cannon:EDeath::Rocket);
    return FExplosion{P,N,R,488.f*Scale,164.f*Scale,T.Damage*1.36f,T.From,Death};
}
}

FContact FRaid::Trace(FVector A,FVector B,float Radius,int32 Ignore,int32 Mount)
{
    FContact Hit;
    const FVector D=B-A;
    FSurfaceHit Barrier;
    if(Field.Sweep(A,B,Barrier,Radius))
    {
        Hit.Blocked=true;
        Hit.Piece=Barrier.Piece;
        Hit.T=Barrier.Fraction;
        Hit.Normal=Barrier.Normal;
    }
    if(A.Z>0 && B.Z<=0)
    {
        const float T=A.Z/(A.Z-B.Z);
        if(T<Hit.T)
        {
            Hit.T=T;
            Hit.Piece=-1;
            Hit.Water=Hit.Blocked=true;
            Hit.Normal=FVector::UpVector;
        }
    }
    const FBox Bounds=FBox(A.ComponentMin(B),A.ComponentMax(B)).ExpandBy(FVector(133+Radius,133+Radius,223+Radius));
    double Until=Hit.T;
    auto Wide=Bounds.ExpandBy(932);
    for(const auto& V:Fleet.List)
    {
        if(V.Id==Mount || !Wide.IsInside(V.Pos)) continue;
        FVector N;
        if(!V.HitTest(A,D,Radius,Until,N)) continue;
        Hit.T=Until;
        Hit.Vehicle=V.Id;
        Hit.Piece=-1;
        Hit.Water=false;
        Hit.Blocked=true;
        Hit.Normal=N;
    }
    for(const auto& S:Troops)
    {
        if(S.Id==Ignore || S.Dead || S.Drop==EDescent::Cabin || !Bounds.IsInside(S.Feet)) continue;
        if(S.Vehicle>=0 && (!Fleet[S.Vehicle].Exposed() || S.Vehicle==Mount)) continue;
        // The lean and crouch offsets follow the same eye and torso positions
        // used by movement. Limbs absorb a lower fraction of a round's energy.
        FVector Center=S.Center();
        FVector Head=S.Eye();
        FVector Forward=East(S.Facing.Yaw);
        FVector Side=Right(Forward);
        FVector Chest=Center+(Head-Center)*.48;
        FVector Pelvis=S.Feet+Up(S.Downed?28:(S.Water?71:78-S.Crouch*33));
        const auto& Shape=S.Posture;
        Pelvis-=Up(10*Shape.Skid);
        if(Shape.Prone>0)
        {
            Pelvis=FMath::Lerp(Pelvis,S.Feet+Up(17)+Forward*(-11+Shape.Reach-58.f*Shape.Prone),Shape.Prone);
            Chest=FMath::Lerp(Chest,Center-Up(6)-Side*7,Shape.Prone);
        }
        const auto& Rig=S.Visual;
        const bool OnQuad=S.Vehicle>=0 && Fleet[S.Vehicle].Quad();
        if(OnQuad)
        {
            // Derive the target capsules from the same controls as the rider.
            // This also works for the local operator and distant AI.
            const auto& Bike=Fleet[S.Vehicle];
            const auto Rider=BWQuad::Seat(Bike.State,Bike.Ride);
            Head=Bike.World(Rider.Neck+Rider.Head.RotateVector(FVector(.9,0,13)));
            Chest=Bike.World(Rider.Waist+Rider.Torso.RotateVector(FVector(1.7,0,29)));
            Pelvis=Bike.World(Rider.Hips);
            Center=FMath::Lerp(Chest,Pelvis,.64);
            Forward=Bike.Axis();
            Side=Right(Forward);
        }
        else if(!League && Rig.Visible && Time-Rig.Updated<.137f)
        {
            Head=Rig.Head;
            Chest=Rig.Chest;
            Pelvis=Rig.Hips;
            Center=FMath::Lerp(Chest,Pelvis,.64);
        }
        else if(S.Water)
        {
            Head+=East(S.Facing.Yaw)*47;
            Chest+=East(S.Facing.Yaw)*26;
        }
        int32 ZoneId=-1;
        if(BulletMath::Capsule(A,D,Pelvis,Chest,22.+Radius,Until)) ZoneId=0;
        if(BulletMath::Capsule(A,D,Head-Up(10),Head+Up(4),13.3+Radius,Until)) ZoneId=1;
        if(!S.Water && !S.Downed)
        {
            for(int Sign:{-1,1})
            {
                FVector Sole=S.Feet+Up(11)+Side*Sign*(11+8*Shape.Prone);
                Sole+=Forward*(Shape.Skid*74-Shape.Prone*99+Shape.Reach-58*Shape.Prone)-Up(Shape.Rise);
                if(OnQuad)
                {
                    const auto& Bike=Fleet[S.Vehicle];
                    const auto Leg=BWQuad::Leg(Sign,BWQuad::Seat(Bike.State,Bike.Ride));
                    auto Knee=Bike.World(Leg.Knee);
                    if(BulletMath::Capsule(A,D,Bike.World(Leg.Ankle),Knee,11.+Radius,Until)) ZoneId=2;
                    if(BulletMath::Capsule(A,D,Knee,Bike.World(Leg.Hip),12.+Radius,Until)) ZoneId=2;
                }
                else if(BulletMath::Capsule(A,D,Sole,Pelvis+Side*Sign*8,12.+Radius,Until)) ZoneId=2;
                if(BulletMath::Capsule(A,D,Chest+Side*Sign*22,Center+Side*Sign*24,9.+Radius,Until))
                    ZoneId=2;
            }
        }
        if(ZoneId>=0)
        {
            Hit.Vehicle=-1;
            Hit.Trooper=S.Id;
            Hit.Zone=ZoneId;
            Hit.T=Until;
            Hit.Piece=-1;
            Hit.Water=false;
            Hit.Blocked=true;
            Hit.Normal=-D.GetSafeNormal();
        }
    }
    for(int32 I=0;I<Air.Scouts.Num();++I)
    {
        const auto& Scout=Air.Scouts[I];
        if(Scout.Strength<=0 || !Wide.ExpandBy(244).IsInside(Scout.Position)) continue;
        const FTransform Root=Scout.Pose();
        const auto& Airframe=BWTactical::Spec(BWTactical::Drone);
        FVector Start=Root.InverseTransformPosition(A);
        FVector Travel=Root.InverseTransformVectorNoScale(D);
        for(int32 Slot=0;Slot<5;++Slot)
        {
            const auto& Part=Airframe.Box[Slot];
            FBarrier Hull;
            Hull.Center=Part.Center;
            Hull.Half=Part.Extent;
            FVector Normal;
            if(Hull.Intersect(Start,Travel,Radius+5,Until,Normal))
            {
                Hit.T=Until;
                Hit.Vehicle=Hit.Trooper=Hit.Piece=-1;
                Hit.Drone=I;
                Hit.Water=false;
                Hit.Normal=Root.TransformVectorNoScale(Normal);
                Hit.Blocked=true;
            }
        }
    }
    // A small exposed package can be hit, even on a moving carrier.
    for(int32 I=0;I<Combat.Charges.Num();++I)
    {
        const auto& Pack=Combat.Charges[I];
        if(!Pack.Stuck || Pack.Signal || !Bounds.IsInside(Pack.Pose.GetTranslation())) continue;
        const FVector P=Pack.Pose.GetTranslation();
        const FVector Y=Pack.Pose.GetUnitAxis(EAxis::Y);
        if(!BulletMath::Capsule(A,D,P-Y*8,P+Y*8,6.+Radius,Until)) continue;
        Hit=FContact();
        Hit.Blocked=true;
        Hit.T=Until;
        Hit.Normal=-D.GetSafeNormal();
        Hit.Pack=I;
    }
    Hit.Pos=A+D*Hit.T;
    return Hit;
}

void FRaid::Ballistic(int32 From,int32 Weapon,FVector Origin,FVector Aim,float Power,int32 Mount)
{
    const auto& Data=RoundsFor(Weapon);
    const bool Mounted=Weapon>=BWGun::HandheldCount;
    const bool Quiet=!Mounted && Troops.IsValidIndex(From) && Troops[From].Bag.Key()==Weapon && Troops[From].Bag.Hand().Quiet();
    const bool Buck=Weapon==BWGun::Shotgun;
    const bool LongGun=Weapon==BWGun::Bolt;
    FVector AxisA,AxisB;
    if(Buck) Aim.FindBestAxisVectors(AxisA,AxisB);
    const float Roll=Buck?Dice.FRandRange(0,2*PI):0;
    for(int32 I=0;I<(Buck?9:1);++I)
    {
        FTracer& Round=Combat.Shots.AddDefaulted_GetRef();
        Round.From=From;
        Round.Mount=Mount;
        Round.Kind=Weapon;
        Round.Start=Round.Pos=Round.Last=Origin;
        Round.Velocity=Aim*Data.Velocity;
        if(Buck && I)
        {
            // Rotate and jitter the whole pattern while keeping a reliable centre.
            const float Radius=.0269f*FMath::Sqrt((I+Dice.FRandRange(-.49f,.41f))/8.f);
            const float Phase=Roll+2.39996f*I+Dice.FRandRange(-.23f,.23f);
            FVector Offset=(AxisA*FMath::Cos(Phase)+AxisB*FMath::Sin(Phase))*Radius;
            Round.Velocity=(Aim+Offset).GetSafeNormal()*Data.Velocity*Dice.FRandRange(.967f,1.02f);
            Round.Whiz=true;
        }
        Round.Boost=Power;
        Round.Damage=Data.Damage*Power;
        Round.Glint=Mounted || Weapon==BWGun::Launcher || (!Quiet && (LongGun || (!Buck && Dice.FRand()<.31f)));
        Round.Sharp=Weapon==BWGun::DMR || Weapon==BWGun::LMG || LongGun || Mounted;
    }
    const float Radius=Mounted || LongGun?43800.f:(Weapon==3 || Weapon==2?15900.f:27300.f);
    Report(Origin,From,Radius*(Quiet?.27f:1.f));
    Cue(EBeat::Shot,Origin,Aim,From,Weapon,Power,Quiet?1:0);
}

void FRaid::Advance(FTracer& Bullet,float Dt)
{
    const auto& Weapon=RoundsFor(Bullet.Kind);
    const bool Thrown=Bullet.Kind==BWGun::Frag;
    Bullet.Life+=Dt;
    Bullet.Last=Bullet.Pos;
    if(Bullet.Smoke && FragPhysics::Blooms(Bullet.Life,Bullet.Bounces,false))
    {
        SmokeBloom(Bullet);
        Bullet.Spent=true;
        return;
    }
    if(Thrown && !Bullet.Smoke && Bullet.Life>FragPhysics::Fuse)
    {
        if(Test==TEXT("Pins")) UE_LOG(LogTemp,Display,TEXT("Breakwater | Final landing at %s distance %.0f cm"),*Bullet.Pos.ToCompactString(),FVector::Dist2D(Player().Feet,Bullet.Pos));
        Combat.Pending.Add(BulletMath::Payload(Bullet,Bullet.Pos,FVector::UpVector));
        Bullet.Spent=true; return;
    }
    if(Thrown && Bullet.Bounces>=6) return;
    if(Thrown) Bullet.Velocity=FragPhysics::Step(Bullet.Velocity,Dt);
    else
    {
        Bullet.Velocity*=1.f-Weapon.Drift*Dt;
        Bullet.Velocity.Z-=Weapon.Drop*Dt;
    }
    FVector To=Bullet.Pos+Bullet.Velocity*Dt;
    const FVector Aim=Bullet.Velocity.GetSafeNormal();
    const float Radius=Thrown?4.7f:(BulletMath::Explodes(Bullet.Kind)?3.4f:.34f);
    FContact Hit=Trace(Bullet.Pos,To,Radius,(Thrown && Bullet.Life>.32f)?-1:Bullet.From,Bullet.Mount);
    Bullet.Length+=FVector::Dist(Bullet.Pos,Hit.Pos);
    Bullet.Pos=Hit.Pos;
    if(FX.Canvas && (Bullet.Glint || BWGun::Rocket(Bullet.Kind))) FX.Travel(Bullet);
    if(!Bullet.Whiz && Bullet.From!=0 && !Player().Dead && Hit.Trooper!=0)
    {
        const FVector Nearest=FMath::ClosestPointOnSegment(Player().Eye(),Bullet.Last,Hit.Pos);
        float D2=FVector::DistSquared(Player().Eye(),Nearest);
        if(!Thrown && D2<395*395)
        {
            Bullet.Whiz=true;
            Lens.Fear=FMath::Min(1.f,Lens.Fear+.53f);
            Player().Suppress=.92f;
            Player().LastThreat=Time;
            Cue(EBeat::Flyby,Nearest,Aim,Bullet.From,Bullet.Kind);
        }
    }
    if(!Hit.Blocked)
    {
        if((Bullet.Kind==BWGun::Shotgun && Bullet.Length>7650.f) || Bullet.Life>8.f || FMath::Abs(To.X)>163000 || FMath::Abs(To.Y)>163000 || To.Z< -1100)
            Bullet.Spent=true;
        return;
    }
    if(Thrown)
    {
        if(Hit.Water)
        {
            Cue(EBeat::Splash,Hit.Pos,Hit.Normal,Bullet.From,BWGun::Frag);
            Bullet.Pos.Z=Bullet.Smoke?2:-31;
            Bullet.Bounces=6;
        }
        else
        {
            Bullet.Velocity=FragPhysics::Rebound(Bullet.Velocity,Hit.Normal);
            Bullet.Pos+=Hit.Normal*1.6;
            if(FragPhysics::Rest(Bullet.Velocity)) Bullet.Bounces=6;
            else ++Bullet.Bounces;
            if(Bullet.Bounces<=3)
            {
                if(Bullet.Smoke) Cue(EBeat::Utility,Bullet.Pos,Hit.Normal,Bullet.From,BWKit::Bounce);
                else Cue(EBeat::Bounce,Bullet.Pos,Hit.Normal,Bullet.From,BWGun::Frag,.88f);
            }
        }
        if(Bullet.Smoke && FragPhysics::Blooms(Bullet.Life,Bullet.Bounces,true))
        {
            SmokeBloom(Bullet);
            Bullet.Spent=true;
        }
        return;
    }
    Bullet.Spent=true;
    if(Hit.Pack>=0)
    {
        Combat.Charges[Hit.Pack].Signal=true;
        return;
    }
    if(BulletMath::Explodes(Bullet.Kind))
    {
        if(Hit.Drone>=0) DamageRecon(Hit.Drone,Bullet.From,Bullet.Damage,Hit.Pos);
        Combat.Pending.Add(BulletMath::Payload(Bullet,Hit.Pos+Hit.Normal*6.,Hit.Normal));
        return;
    }
    const float Energy=Bullet.Kind==BWGun::Shotgun
        ?Bullet.Damage*(1.f-.93f*Ramp(825,Weapon.Reach,Bullet.Length))
        :Bullet.Damage*(1.f-.46f*Ramp(Weapon.Reach*.24f,Weapon.Reach*1.29f,Bullet.Length));
    if(Hit.Trooper>=0)
    {
        float Damage=Energy*(Hit.Zone==1?1.967f:(Hit.Zone==2?.728f:1.f));
        Wound(Troops[Hit.Trooper],Bullet.From,Damage,Hit.Zone==1?EDeath::Head:EDeath::Round,Bullet.Start,Bullet.Kind);
        Cue(EBeat::Impact,Hit.Pos,Hit.Normal,Bullet.From,int(EStuff::Cloth),.76f);
    }
    else if(Hit.Drone>=0)
    {
        DamageRecon(Hit.Drone,Bullet.From,Energy,Hit.Pos);
        Cue(EBeat::Impact,Hit.Pos,Hit.Normal,Bullet.From,int(EStuff::Metal),1.08,-2);
    }
    else if(Hit.Vehicle>=0)
    {
        auto& V=Fleet[Hit.Vehicle];
        float Scale=V.Data().Resist;
        if(Bullet.Kind==BWGun::MG) Scale=V.Tank()?.105f:V.Armored()?.29f:1.04f;
        else if(Bullet.Kind==1 || Bullet.Kind==BWGun::Bolt) Scale*=1.24f;
        HurtHull(Hit.Vehicle,Energy*Scale,Bullet.From,Hit.Pos,EDeath::Round,Bullet.Kind);
        Cue(EBeat::Impact,Hit.Pos,Hit.Normal,Bullet.From,int(EStuff::Metal),1.12f,-2);
    }
    else if(Hit.Water)
        Cue(EBeat::Splash,Hit.Pos,Hit.Normal,Bullet.From,Bullet.Kind,.76f);
    else
    {
        EStuff Material=EStuff::Soil;
        if(Hit.Piece>=0)
        {
            Material=Field.Pieces[Hit.Piece].Type;
            DamageStructure(Hit.Piece,Energy*(Bullet.Sharp?.89f:.61f),Hit.Pos,Aim,Bullet.From);
        }
        else
        {
            const auto& Surface=Island.Sample(Hit.Pos);
            Material=Surface.Road<355?EStuff::Pavement:(Surface.Rock>144?EStuff::Rock:EStuff::Soil);
        }
        Cue(EBeat::Impact,Hit.Pos,Hit.Normal,Bullet.From,int(Material),Bullet.Sharp?1.26f:1.f,Hit.Piece);
    }
}

void FRaid::CombatStep(float Dt)
{
    for(int32 I=Combat.Shots.Num()-1;I>=0;--I)
    {
        auto& Bullet=Combat.Shots[I];
        if(Bullet.Kind==BWGun::Frag)
        {
            Bullet.Residual+=Dt;
            while(Bullet.Residual>=FragPhysics::Tick && !Bullet.Spent)
            {
                Advance(Bullet,FragPhysics::Tick);
                Bullet.Residual-=FragPhysics::Tick;
            }
        }
        else Advance(Bullet,Dt);
        if(Bullet.Spent) Combat.Shots.RemoveAtSwap(I,1,EAllowShrinking::No);
    }
    int32 Iter=0;
    while(!Combat.Pending.IsEmpty() && Iter++<12) Detonate(Combat.Pending.Pop(EAllowShrinking::No));
}
