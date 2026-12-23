#include "Raid.h"
#include "Engine/StaticMesh.h"

using namespace BW;

void FRaid::PreloadFleet()
{
    Equipment(TEXT("Mot"));
    Model(TEXT("MotWingHub"));
    Model(TEXT("PropSweep"));
    for(int K=0;K<2;++K)
    {
        auto* Blur=Surface(TEXT("PropSweep"),K?TEXT("Inside"):TEXT("Outside"));
        Blur->SetScalarParameterValue(TEXT("Energy"),Sky.Radiance*.82f);
        Blur->SetScalarParameterValue(TEXT("Seat"),K);
    }
    for(int32 Kind=0;Kind<FleetKinds;++Kind)
    {
        Equipment(FleetAtlas(Kind));
        const auto& Wreck=FleetWreck(Kind);
        Model(Wreck.Body);
        Model(Wreck.Low);
        Model(Wreck.Fragment);
    }
    for(int32 Kind=0;Kind<FleetKinds;++Kind)
    for(int32 Variant=0;Variant<4;++Variant)
    {
        FMotorState Request;
        Request.Kind=Kind;
        Request.Low=Variant==0;
        Request.Inside=Variant>=2;
        Request.Gunner=Variant==3;
        auto Scheme=FleetPose(Request);
        if(Kind==MotorWing) Request.Throttle=1;
        if(Kind==MotorTank || Kind==MotorWing || Kind==MotorJet || Kind==MotorQuad)
        {
            auto Hit=FleetPose(Request,true);
            for(int I=0;I<Hit.Count;++I) Model(Hit.Part[I].Name);
        }
        for(int I=0;I<Scheme.Count;++I) Model(Scheme.Part[I].Name);
    }
    Model(BWInterceptor::Wreck(true).Body);
    Model(BWInterceptor::Wreck(true).Low);
    Model(TEXT("MotFighterLow"));
}

void FRaid::DisplayFleet()
{
    for(auto& V:Fleet.List)
    {
        const double Distance=FVector::Dist(V.Pos,Eye);
        bool Owner=V.Driver==Watching && (Outcome==EEnding::Fighting || Outcome==EEnding::Observe);
        bool Interior=Owner && !V.RemoteSight && (!V.Chase || V.Zoom>.47f) && (V.Zoom<=.47f || !V.CanFire());
        auto& Art=V.Visual;
        if(!Owner && Distance>(V.Flying()?184000:126000))
        {
            if(Art.Parent && Art.Visible)
            {
                Art.Parent->SetVisibility(false,true);
                Art.Visible=false;
            }
            continue;
        }
        bool Simple=!Owner && Distance>(Art.Low?12300:15000);
        const bool Damaged=(V.Tank() || V.Wing() || V.Jet() || V.Quad()) && V.Condition()<.56f;
        const auto& A=V.WingState;
        const bool Turning=V.Wing() && !V.Wreck && V.Engine>.43f;
        const bool Bind=Art.Turning!=Turning || Art.Damaged!=Damaged || !Art.Visible || Art.Low!=Simple || Art.Interior!=Interior || Art.Burnt!=V.Wreck || Art.Roof!=V.State.Gunner;
        if(!Bind && !Owner && (V.Sleep || Time<Art.At)) continue;
        Art.At=Time+(Owner?0:(Simple?.067f:(Distance>7300?.023f:0)));
        FMotorState Request=V.State;
        Request.Low=Simple;
        Request.Inside=Interior;
        auto Scheme=V.Quad()?BWQuad::Pose(Request,V.Ride,Damaged):V.Wing()?BWAviation::Pose(Request,A.Gear,A.Flaps,A.Rudder,Damaged,
               V.Rotation.Pitch,V.Pos.Z,A.Output):FleetPose(Request,Damaged);
        check(Scheme.Count<=MotorParts);
        if(V.Wing()) Scheme.Part[1].Name=Turning?TEXT("MotWingHub"):
            Simple?TEXT("MotWingPropLow"):TEXT("MotWingProp");
        if(V.Wreck)
        {
            const auto& Remains=V.Tipped?BWInterceptor::Wreck(true):FleetWreck(V.Kind());
            Scheme.Count=0;
            Scheme.Add(Simple?Remains.Low:Remains.Body,FVector::ZeroVector,FQuat::Identity,FleetAtlas(V.Kind()));
        }
        auto Transform=V.Pose();
        if(!Art.Parent)
        {
            Art.Parent=MakePart<USceneComponent>();
            Art.Parent->SetRelativeTransform(Transform);
            Art.Parent->RegisterComponent();
        }
        else Art.Parent->SetWorldTransform(Transform);
        if(!Art.Visible) Art.Parent->SetVisibility(true);
        if(Turning)
        {
            auto* Blur=Surface(TEXT("PropSweep"),Interior?TEXT("Inside"):TEXT("Outside"));
            if(!Art.Disc) Art.Disc=Prop(TEXT("PropSweep"),Blur,Scheme.Part[1].Pose,Art.Parent,false);
            else
            {
                if(Bind) {Art.Disc->SetVisibility(true);Art.Disc->SetMaterial(0,Blur);}
                Art.Disc->SetRelativeTransform(Scheme.Part[1].Pose);
            }
        }
        else if(Art.Disc && Bind) Art.Disc->SetVisibility(false);
        for(int32 I=0;I<Scheme.Count;++I)
        {
            auto& Slot=Art.Seg[I];
            const auto& Part=Scheme.Part[I];
            FTransform Relative=Part.Pose;
            if(Bind || !Slot)
            {
                auto* Finish=Equipment(Part.Atlas);
                if(!Slot) Slot=Prop(Part.Name,Finish,Relative,Art.Parent,!Simple);
                else
                {
                    Slot->SetStaticMesh(Model(Part.Name));
                    Slot->SetMaterial(0,Finish);
                    Slot->SetCastShadow(!Simple);
                    Slot->SetVisibility(true);
                }
            }
            Slot->SetRelativeTransform(Relative);
        }
        for(int I=Scheme.Count;I<Art.Count;++I) if(Art.Seg[I]) Art.Seg[I]->SetVisibility(false);
        Art.Visible=true;
        Art.Count=Scheme.Count;
        Art.Low=Simple;
        Art.Interior=Interior;
        Art.Burnt=V.Wreck;
        Art.Damaged=Damaged;
        Art.Turning=Turning;
        Art.Roof=V.State.Gunner;
    }
}

void FRaid::DriverView(FFieldVehicle& V,FTrooper& S)
{
    ShowHands(-1);
    auto Art=V.Quad()?BWQuad::Pose(V.State,V.Ride):FleetPose(V.State);
    const auto Root=V.Pose();
    const float Distance=V.Velocity.Size2D();
    const bool Zoom=V.Zoom>.47f;
    const bool Optic=V.CanFire() && (Zoom || V.RemoteSight);
    float Level=Ease(V.Zoom);
    float Jolt=Lens.Shake*Lens.ShakePower;
    float Pulse=FMath::Sin(Time*28.7f)+FMath::Sin(Time*43.2f)*.38f;
    FRotator Rotation=(Root.GetRotation()*Art.View).Rotator();
    FVector Camera=Root.TransformPosition(Optic?Art.Optic:Art.Eye+V.Isolated);
    float FOV=FMath::Clamp(Options.FieldOfView,85.f,104.f);
    float Magnification=V.Tank()?18.5f:V.Jet()?25.5f:V.Armored()?24.f:V.Wing()?42.f:V.Flying()?31.f:V.CanFire()?36.f:70.f;
    if(V.Quad()) FOV=FMath::Clamp(FOV+4,91.f,106.f);
    FOV=FMath::Lerp(FOV+Ramp(337,3100,Distance)*5.8f,Magnification,Level);
    if(V.Chase && !Zoom)
    {
        float Back=V.Quad()?562.f:V.Wing()?1920.f:V.Flying()?1670.f:(V.Tank()?1338.f:V.Armored()?1108.f:V.Jet()?1970.f:V.Boat()?1183.f:909.f);
        float Raise=V.Quad()?114.f:V.Wing()?398.f:V.Flying()?360.f:(V.Armored()?335.f:V.Jet()?519.f:V.Boat()?281.f:249.f);
        FVector Shoulder=V.Center()+Up(V.Flying()?166:91);
        FVector Aim=Rotation.Vector();
        FVector Offset=-Aim*Back+Up(Raise);
        FVector Target=Shoulder+Offset;
        FSurfaceHit Barrier;
        if(Field.Sweep(Shoulder,Target,Barrier,26)) Target=Shoulder+Offset*FMath::Max(.07f,Barrier.Fraction-.024f);
        Camera=Target;
        Camera.Z=FMath::Max(Camera.Z,63.);
        Rotation=(V.Center()+Aim*(V.CanFire()?2300:1780)+Up(56)-Camera).Rotation();
        Rotation.Roll=V.Rotation.Roll*(V.Wing()?.42:.22);
        FOV+=2.74f;
    }
    else
    {
        if(V.Wing())
        {
            // Retain every degree of bank in the seat. Head turns happen
            // about the local cockpit, independent of the flight controls.
            auto& A=V.WingState;
            if(!Optic)
            {
                auto Head=FRotator(A.ScanPitch,A.ScanYaw,0).Quaternion();
                Rotation=(Root.GetRotation()*Head).Rotator();
            }
            else Rotation.Roll*=.82f;
        }
        else if(V.Quad()) Rotation.Roll*=.67;
        else if(Optic) Rotation.Roll*=V.Flying()?.27f:.14f;
        else if(V.Flying()) Rotation.Roll*=.82;
        Rotation.Pitch+=.103f*Pulse*V.Engine*(1-Level)+.49f*Pulse*Jolt;
        Rotation.Yaw+=.34f*Jolt*FMath::Sin(Time*24.13f);
        Rotation.Roll+=Lens.Roll;
    }
    SetCamera(Camera,Rotation,FOV);
    FVector Origin=Root.TransformPosition(Optic?Art.Optic:Art.Eye);
    if(V.Flying() && V.State.Pitch<-23) Origin=Root.TransformPosition(Art.Optic);
    FContact Hit=Trace(Origin,Origin+V.Forward()*97000,0,S.Id,V.Id);
    Fleet.Cursor=Origin+V.Forward()*FMath::Max(897.f,FVector::Dist(Hit.Pos,Origin));
}
