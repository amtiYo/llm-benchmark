#include "Raid.h"
#include "../../Art/Airbase/Airbase.inl"
#include "../../Art/Crossing/Crossing.inl"

using namespace BW;

int32 FDrawBridge::Near(const FRaid& R,const FTrooper& S) const
{
    if(!Ready() || !S.Ready() || S.Downed || !S.Handling.Free() || S.Water || S.Handling.Shoulder>.55f) return -1;
    const auto P=S.Eye();
    for(int End=0;End<2;++End)
    {
        if(!R.Field.Sound(Panel[End])) continue;
        FVector D=Handle[End]-P;
        if(D.SizeSquared()>246*246) continue;
        if((D.GetSafeNormal()|S.Facing.Vector())<(D.SizeSquared()<94*94?.11:.64)) continue;
        if(R.Field.Sight(P,Handle[End],Panel[End])) return End;
    }
    return -1;
}

void FDrawBridge::Switch(FRaid& R,int32 End)
{
    if(Moving || Lost || End<0 || !R.Field.Sound(Panel[End])) return;
    Rising=Open<.5f;
    Moving=true;
    Start=R.Time;
    Delay=.82f;
    Bell=R.Time+.076f;
    R.Cue(EBeat::Bridge,Handle[End],Up(1),0,0);
    R.Report(Handle[End],0,19200);
}

void FDrawBridge::Position(FRaid& R,bool Begin)
{
    using namespace BWCrossing;
    auto& Set=R.Field;
    const auto Lift=BWCrossing::Pose(Open,Gate);
    const auto Rad=FMath::DegreesToRadians(Open*LiftDegrees);
    const double Cs=FMath::Cos(Rad), Sn=FMath::Sin(Rad);
    const double GateRad=FMath::DegreesToRadians(Gate*GateDegrees);
    for(int K=0;K<8;++K)
    {
        if(!Set.Sound(Part[K])) continue;
        const auto Trans=Lift.Part[K].Pose*Span;
        auto& P=Set.Pieces[Part[K]];
        if(!Begin) Set.Update(P.Stamp,Trans);
        auto* B=Set.Barriers.GetData()+P.First;
        // Project a sloped deck onto a horizontal footprint. Height is
        // evaluated along the incline for bullets, feet and individual tyres.
        if(K<2)
        {
            FTransform Plane=PivotPose(K)*Span;
            auto Incline=[&](FBarrier& Shape,double X,double Y,double Long,double Wide,double Bottom,double Top)
            {
                Shape.Half=FVector(Long*Cs,Wide,(Top-Bottom)*.5/Cs);
                Shape.RampZ=Sn/Cs;
                Shape.Center=Plane.TransformPosition({X*Cs,Y,X*Sn+(Bottom+Top)*.5/Cs});
            };
            Incline(B[0],600,0,600,486,-84,0);
            for(int Side=0;Side<2;++Side)
            {
                double Sign=Side?1.:-1.;
                Incline(B[1+2*Side],657,364*Sign,543,16,0,76);
                Incline(B[2+2*Side],712,478*Sign,488,8,0,114);
            }
        }
        else if(K<4)
        {
            // Short sections resolve the upright arm as well as a moving
            // boom when a car makes contact during the warning sequence.
            auto Height=FMath::Sin(GateRad)*34+12;
            auto Width=FMath::Cos(GateRad)*34+7;
            for(int Section=0;Section<10;++Section)
            {
                auto& Box=B[Section];
                Box.Center=Trans.TransformPosition({0,34.+68.*Section,0});
                Box.Half=FVector(14,Width,Height);
            }
        }
        else
        {
            auto X=Trans.GetUnitAxis(EAxis::X);
            double H=FMath::Max(.17,X.Size2D());
            for(int Side=0;Side<2;++Side)
            {
                auto& Box=B[Side];
                Box.Center=Trans.TransformPosition({Lift.Part[K].Center.X,Side?268.:-268.,0});
                Box.Half={260*H,29,25/H};
                Box.C=X.X/H;
                Box.S=X.Y/H;
                Box.RampZ=X.Z/H;
            }
        }
    }
    int Color=Open>.0001f || Gate<.001f?0:Gate<.999f || (Moving && Rising)?1:2;
    if(Color!=Lamps)
    {
        for(int Side=0;Side<2;++Side)
        {
            Set.Remove(SwitchLight[Side][Lamps]);
            if(Set.Sound(Signal[Side])) Set.Update(SwitchLight[Side][Color],Lift.Part[8+Side].Pose*Span);
        }
        Lamps=Color;
    }
}

void FDrawBridge::Fragments(FRaid& R)
{
    auto& Set=R.Field;
    Fracture=false;
    for(int K=0;K<Bays.Num();++K)
    {
        auto& Bay=Bays[K];
        int Gone=0;
        for(int Side=0;Side<2;++Side)
        {
            bool Solid=Set.Sound(Bay.Lane[Side]);
            Gone+=!Solid;
            for(int Face=0;Face<3;++Face)
            {
                int Neighbor=Face==0?K+1:Face==1?K-1:K;
                bool Show=false;
                if(Solid && Bays.IsValidIndex(Neighbor))
                {
                    const auto& Next=Bays[Neighbor];
                    if(FVector::DistSquared(Bay.Pose.GetTranslation(),Next.Pose.GetTranslation())<612*612)
                        Show=!Set.Sound(Next.Lane[Face<2?Side:1-Side]);
                }
                if(Show==Bay.Shown[Side][Face]) continue;
                Bay.Shown[Side][Face]=Show;
                auto Mark=Bay.Face[Side][Face];
                if(Show)
                {
                    const auto Cap=BWCrossing::FracturePose(0,Side?1:-1,Face<2?Face:(Side?3:2));
                    Set.Update(Mark,Cap.Pose*Bay.Pose);
                }
                else Set.Remove(Mark);
            }
        }
        // A transverse web alone cannot carry vehicles between bays.
        if(Gone==2 && Set.Sound(Bay.Frame))
            R.DamageStructure(Bay.Frame,1e5,Bay.Pose.TransformPosition({300,0,-34}),Up(1),-1,true);
    }
    if(!Set.Sound(Part[0]) || !Set.Sound(Part[1]))
    {
        Moving=false;
        Lost=true;
    }
    R.Trails.Span();
}

void FDrawBridge::Step(FRaid& R,float Dt)
{
    if(!Ready()) return;
    if(Fracture) Fragments(R);
    if(!Moving) return;
    const bool Before=Passable();
    const float Previous=Open;
    const bool WasMoving=Travel>0 && Travel<1;
    const auto Center=Span.TransformPosition({1200,0,0});
    if(R.Time>=Bell)
    {
        R.Cue(EBeat::Bridge,Center,Up(1),-1,1);
        Bell=R.Time+.76f;
    }
    if(Delay>0) Delay=Dec(Delay,Dt);
    else if(Rising && Traffic>0)
    {
        if(Traffic==1) R.Cue(EBeat::Bridge,Center,Up(1),-1,2);
        Traffic=Sat(Traffic-Dt/1.65f);
        if(Traffic==0) Delay=.426f;
    }
    else if(Rising?Travel<1:Travel>0)
    {
        Travel=Sat(Travel+Dt*(Rising?1:-1)/6.6f);
        if(!Rising && Travel==0) Delay=.308f;
    }
    else if(!Rising && Traffic<1)
    {
        if(Traffic==0) R.Cue(EBeat::Bridge,Center,Up(1),-1,2);
        Traffic=Sat(Traffic+Dt/1.65f);
    }
    else Moving=false;
    if(WasMoving && (Travel==1 || Travel==0))
        R.Cue(EBeat::Bridge,Center,Up(1),-1,Rising?3:4);
    Open=Ease(Travel);
    Gate=Ease(Traffic);
    Position(R);
    if(Passable()!=Before) R.Trails.Span();
    if(Previous==Open) return;

    // Transport riders in the moving reference frame between successive
    // poses. On steeper slopes normal foot motion takes them back downhill.
    const double A=FMath::DegreesToRadians(Previous*BWCrossing::LiftDegrees);
    const double B=FMath::DegreesToRadians(Open*BWCrossing::LiftDegrees);
    const double Cs=FMath::Cos(A),Slope=FMath::Tan(A);
    auto Carry=[&](FVector& Location,float Extent,float Tolerance)
    {
        FVector Q=Span.InverseTransformPosition(Location);
        if(FMath::Abs(Q.Y)>482+Extent || Q.X< -Extent || Q.X>2400+Extent) return false;
        int Side=Q.X>1200?1:0;
        double U=Side?2400-Q.X:Q.X;
        if(U<0 || U>1200*Cs+Extent || FMath::Abs(Q.Z-U*Slope)>Tolerance) return false;
        double X=FMath::Min(1200.,U/Cs);
        Q.X=Side?2400-X*FMath::Cos(B):X*FMath::Cos(B);
        Q.Z+=X*(FMath::Sin(B)-FMath::Sin(A));
        Location=Span.TransformPosition(Q);
        return true;
    };
    for(auto& S:R.Troops)
        if(S.Grounded && !S.Dead && S.Vehicle<0 && (S.Standing==Part[0] || S.Standing==Part[1]))
            Carry(S.Feet,30,18);
    for(auto& V:R.Fleet.List)
        if(V.Wheeled() && !V.Wreck && V.Grounded && Carry(V.Pos,V.Data().Length*.48,69))
            V.Sleep=false;
}
