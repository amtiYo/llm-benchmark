#include "Raid.h"
#include "../../Art/Airbase/Airbase.inl"
#include "../../Art/Crossing/Crossing.inl"

using namespace BW;

void FRaid::SmokeBloom(const FTracer& Round)
{
    auto& Cloud=Combat.Curtains.AddDefaulted_GetRef();
    Cloud.At=Time;
    Cloud.Start=Cloud.Center=Round.Pos;
    Cloud.Id=++Combat.Larks;
    Cloud.Seed=FMath::Frac(.6180339f*Cloud.Id+.0137f*(Seed%73));
    Cloud.Drift=Squall.Axis*(7.1f+Squall.Curtain(Cloud.Start,Time)*7.9f);
    if(!Field.Sight(Cloud.Start+Up(93),Cloud.Start+Up(600)))
    {
        Cloud.Drift*=.13;
        Cloud.Shadow=.15f;
    }
    else if(!Field.Sight(Cloud.Start+Up(113),Cloud.Start+Up(113)+Sky.Sun*5343)) Cloud.Shadow=.47f;
    Cue(EBeat::Utility,Round.Pos,Up(1),Round.From,BWKit::Pop);
    Report(Round.Pos,Round.From,9150);
    if(Testing && Test==TEXT("Support"))
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Lark %d bloomed %.2f sec after release, offset %.2f m at %s"),
            Cloud.Id,Round.Life,FVector::Dist2D(Round.Pos,Round.Start)*.01,*Round.Pos.ToCompactString());
}

bool FRaid::Obscured(FVector A,FVector B) const
{
    if(Combat.Curtains.IsEmpty()) return false;
    const auto V=B-A;
    const double L=V.Size();
    if(L<47) return false;
    double Optical=0;
    for(const auto& C:Combat.Curtains)
    {
        if(C.Power<.001f) continue;
        const FVector O=(A-C.Center)/C.Radii;
        const FVector D=V/C.Radii;
        const double D2=D.SizeSquared();
        const double T=-(O|D)/D2;
        const double Near2=(O+D*T).SizeSquared();
        if(Near2>=.72) continue;
        const double Span=FMath::Sqrt((.72-Near2)/D2);
        // Integrate a tapered ellipsoid, clipped against both endpoints.
        // Overlapping wisps add opacity before we make an AI sight decision.
        const double Low=FMath::Max(0.,T-Span)-T;
        const double High=FMath::Min(1.,T+Span)-T;
        if(High<=Low) continue;
        const double Profile=.72-Near2-D2*(High*High+High*Low+Low*Low)/3.;
        Optical+=L*(High-Low)*C.Power*Profile;
        if(Optical>69.) return true;
    }
    return false;
}

const FFieldPack* FRaid::PackOf(int32 Id) const
{
    return Combat.Charges.FindByPredicate([Id](const FFieldPack& P){return P.Owner==Id;});
}

void FRaid::StartCharge(FTrooper& S)
{
    using EA=BWSupport::EAction;
    EA Mode=EA::Remote;
    if(!PackOf(S.Id))
    {
        if(S.Bag.Charges<=0)
        {
            if(!S.Id)
            {
                Stock.Picked=TEXT("CARRICK CHARGE REQUIRED");
                Stock.Flash=1.3f;
            }
            return;
        }
        auto Hit=Trace(S.Eye(),S.Eye()+S.Facing.Vector()*124,0,S.Id);
        Mode=(Hit.Blocked && !Hit.Water && Hit.Trooper<0 && Hit.Drone<0 && Hit.Pack<0)?EA::Plant:EA::Toss;
    }
    S.Handling.Start(EManipulation::Pack,BWSupport::Duration(Mode),int(Mode));
    Cue(EBeat::Utility,S.Eye(),S.Facing.Vector(),S.Id,
        Mode==EA::Remote?BWKit::Click:Mode==EA::Plant?BWKit::Plant:BWKit::Toss);
    if(!S.Id) { Lens.ToggledAim=false; Stock.Flash=0; }
}

namespace FieldGearDetail
{
    FTransform Leaf(const FDrawBridge& Draw,int Panel)
    {
        return BWCrossing::Pose(Draw.Open,Draw.Gate).Part[Panel].Pose*Draw.Span;
    }
}

void FRaid::Stick(FFieldPack& P,const FContact& Hit)
{
    const FVector Normal=Hit.Normal.GetSafeNormal(1.e-6,FVector::UpVector);
    const auto X=-Normal;
    auto Z=FMath::Abs(Normal.Z)<.89?FVector::UpVector:P.Pose.GetUnitAxis(EAxis::Y);
    auto Q=FRotationMatrix::MakeFromXZ(X,Z).ToQuat();
    P.Pose=FTransform(Q,Hit.Pos+Normal*BWSupport::Seat);
    P.Stuck=true;
    P.Speed=FVector::ZeroVector;
    P.Piece=Hit.Piece;
    P.Vehicle=Hit.Vehicle;
    P.Panel=-1;
    const auto& Draw=Field.Viaduct;
    if(P.Vehicle>=0) P.Relative=P.Pose.GetRelativeTransform(Fleet[P.Vehicle].Pose());
    else if(P.Piece>=0 && Draw.Ready())
        for(int I=0;I<8;++I) if(P.Piece==Draw.Part[I])
        {
            P.Panel=I;
            P.Relative=P.Pose.GetRelativeTransform(FieldGearDetail::Leaf(Draw,I));
            break;
        }
    Cue(EBeat::Utility,P.Pose.GetTranslation(),Normal,P.Owner,BWKit::Stick);
    if(Testing && Test==TEXT("Support"))
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Carrick contact after %.3fs on piece %d, vehicle %d, bridge panel %d normal %s"),
            Time-P.At,P.Piece,P.Vehicle,P.Panel,*Normal.ToCompactString());
}

void FRaid::ReleaseCharge(FTrooper& S)
{
    using EA=BWSupport::EAction;
    const EA Mode=EA(S.Handling.Target);
    if(Mode==EA::Remote)
    {
        for(auto& P:Combat.Charges) if(P.Owner==S.Id) P.Signal=true;
        return;
    }
    if(S.Bag.Charges<=0 || PackOf(S.Id)) return;
    const auto X=S.Facing.Vector();
    const auto Origin=S.Eye();
    const auto Hit=Trace(Origin,Origin+X*(Mode==EA::Plant?149:51),0,S.Id);
    if(Mode==EA::Plant && !Hit.Blocked)
    {
        if(!S.Id)
        {
            Stock.Picked=TEXT("OUT OF REACH");
            Stock.Flash=1.f;
        }
        return;
    }
    --S.Bag.Charges;
    auto& P=Combat.Charges.AddDefaulted_GetRef();
    P.At=Time;
    P.Owner=S.Id;
    P.Pose=FTransform(S.Facing,Hit.Pos);
    if(Hit.Blocked && Hit.Trooper<0 && Hit.Drone<0 && Hit.Pack<0) Stick(P,Hit);
    else P.Speed=X*1231+Up(226)+S.Motion*.39;
}

void FRaid::StepUtilities(float Dt)
{
    for(int I=Combat.Curtains.Num()-1;I>=0;--I)
    {
        auto& C=Combat.Curtains[I];
        float Lifetime=Time-C.At;
        if(Lifetime>22.4f)
        {
            Combat.Curtains.RemoveAtSwap(I,1,EAllowShrinking::No);
            continue;
        }
        float R=EaseOut((Lifetime-.05f)/2.28f);
        float Lift=Ramp(6.7f,22.4f,Lifetime);
        float Wide=54+557*R+175*Lift+Lifetime*2;
        C.Center=C.Start+C.Drift*(Lifetime*(.43+.58*Lift))+Up(19+128*R+169*Lift);
        C.Radii=FVector(Wide,Wide*.927,39+308*R+199*Lift);
        C.Power=Ramp(0,.35f,Lifetime)*(1.32f-.21f*R)*FMath::Square(Ramp(22.4f,13.3f,Lifetime));
    }
    for(int I=Combat.Charges.Num()-1;I>=0;--I)
    {
        auto& P=Combat.Charges[I];
        const float Lifetime=Time-P.At;
        if(P.Stuck && P.Piece>=0 && !Field.Sound(P.Piece))
        {
            P.Stuck=false;
            P.Panel=P.Piece=-1;
        }
        if(!P.Stuck)
        {
            const auto Last=P.Pose.GetLocation();
            P.Speed=P.Speed*(1.-Dt*.12)-Up(Dt*1076);
            const auto Hit=Trace(Last,Last+P.Speed*Dt,0,P.Owner);
            if(Hit.Blocked && Hit.Trooper<0 && Hit.Pack<0 && Hit.Drone<0) Stick(P,Hit);
            else
            {
                if(Hit.Blocked) P.Speed=Up(-220);
                auto Spin=P.Pose.GetRotation()*FQuat(FVector::RightVector,Dt*7.7);
                P.Pose=FTransform(Spin,Last+P.Speed*Dt);
            }
        }
        else if(P.Vehicle>=0) P.Pose=P.Relative*Fleet[P.Vehicle].Pose();
        else if(P.Panel>=0) P.Pose=P.Relative*FieldGearDetail::Leaf(Field.Viaduct,P.Panel);
        if(P.Signal)
        {
            const auto N=-P.Pose.GetUnitAxis(EAxis::X);
            Combat.Pending.Add(FExplosion{P.Pose.GetLocation()+N*6,N,603,1380,168,248,P.Owner,EDeath::Blast});
            ++Combat.Breaches;
            Combat.Charges.RemoveAtSwap(I,1,EAllowShrinking::No);
        }
        else if((Troops[P.Owner].Dead && Lifetime>180) || P.Pose.GetLocation().Z< -4400)
            Combat.Charges.RemoveAtSwap(I,1,EAllowShrinking::No);
    }
}

void FCombatVisuals::Screen()
{
    for(const auto& P:R->Combat.Charges)
    {
        if(FVector::DistSquared(P.Pose.GetLocation(),Eye)>14300*14300) continue;
        Place(BWSupport::World(BWSupport::EAction::Plant),R->Equipment(TEXT("Arm")),P.Pose,true);
        if(!P.Stuck || FMath::Frac((Time-P.At)*.96f)>.115f) continue;
        auto Pin=P.Pose.TransformPosition({-4.9,3.8,1.3});
        Sprite(ESheet::Sparks,Pin,4,4,0,1,FColor(255,32,14),.85f,4.52f);
    }
    auto Param=[](FVector V){return FLinearColor(V.X,V.Y,V.Z);};
    int Slot=0;
    for(const auto& C:R->Combat.Curtains)
    {
        float D=FVector::Dist(C.Center,Eye);
        if(D>64400 || C.Power<.001f) continue;
        const float Lifetime=Time-C.At;
        if(D<7350)
        {
            Place(BWSupport::World(BWSupport::EAction::Smoke),R->Equipment(TEXT("Arm")),
                FTransform(FRotator(90,C.Seed*360,0),C.Start),true);
        }
        if(Lifetime<3.19f && D>172 && D<15600)
        {
            // Light venting right at the canister before the screen fills in.
            const float Swell=Ramp(.03f,1.3f,Lifetime);
            const float Fade=Ramp(0,.177f,Lifetime)*Ramp(3.19f,1.27f,Lifetime);
            for(int J=0;J<6;++J)
            {
                const float Delay=Lifetime-J*.034f;
                if(Delay<0) break;
                const float Extent=1.-FMath::Exp(-2.15f*Delay);
                auto At=C.Start+East(J*145+31*C.Seed)*(Extent*(147+24*(J%3)))+
                    Up(9+Delay*(32+8*J));
                float Width=12+Extent*173+Swell*66;
                Sprite(ESheet::Fleck,At,Width,Width*.935f,J*2.9f+.39f*Delay,4+J%4,
                    FColor(196,209,211),.66f*Fade,.81f,3.8f);
            }
        }
        const float Wet=R->Squall.Curtain(C.Start,Time);
        const auto& Sky=R->Sky;
        auto* Wisp=R->Surface(TEXT("Wisp"),FString::FromInt(Slot++));
        Wisp->SetVectorParameterValue(TEXT("Core"),Param(C.Center));
        Wisp->SetVectorParameterValue(TEXT("Radii"),Param(C.Radii));
        Wisp->SetVectorParameterValue(TEXT("SunDir"),Param(Sky.Sun));
        Wisp->SetVectorParameterValue(TEXT("Pulse"),FLinearColor(Lifetime,C.Power,C.Seed));
        const auto Key=Sky.Hue*(1.04f*(.39f+.61f*C.Shadow)*(1.f-.8f*Wet));
        const auto Fill=(Sky.Night()?FLinearColor(.177f,.226f,.331f):FLinearColor(.325f,.378f,.43f))*
            (.84f+.16f*C.Shadow);
        Wisp->SetVectorParameterValue(TEXT("KeyLight"),Key);
        Wisp->SetVectorParameterValue(TEXT("FillLight"),Fill);
        Wisp->SetScalarParameterValue(TEXT("Energy"),Sky.Radiance*(1.f-.57f*Wet)*(Sky.Night()?.61f:1.114f));
        Place(TEXT("VaporHull"),Wisp,FTransform(FRotator::ZeroRotator,C.Center,C.Radii*1.04),false);
    }
}
