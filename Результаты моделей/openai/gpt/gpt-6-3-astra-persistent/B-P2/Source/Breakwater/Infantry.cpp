#include "Raid.h"
#include "Engine/StaticMesh.h"

void FRaid::HideRig(FArmature& Rig)
{
    if(Rig.Root && Rig.Visible) Rig.Root->SetVisibility(false,true);
    Rig.Visible=false;
}
void FRaid::PoseArmature(FArmature& Rig,const FManState& Actor,int32 Skin,FTransform Base,int32 Level,int32 Gun,USceneComponent* Parent,const FManPose* Mounted)
{
    const bool Canopy=Actor.Mode==EManMode::Canopy;
    bool HasGun=Actor.Armed && Gun>=0 && Level<=1;
    UMaterialInterface* Cloth=Equipment(Skin==1?TEXT("Man1"):(Skin==2?TEXT("Man2"):TEXT("Man")));
    if(!Rig.Root)
    {
        Rig.Root=MakePart<USceneComponent>(Parent);
        Rig.Root->SetRelativeTransform(Base);
        Rig.Root->RegisterComponent();
    }
    else Rig.Root->SetRelativeTransform(Base);
    if(Rig.Weapon && Rig.Weapon->IsVisible()!=HasGun) Rig.Weapon->SetVisibility(HasGun);
    if(!Rig.Visible || Rig.LOD!=Level || Canopy!=Rig.Canopy)
    {
        Rig.Root->SetVisibility(true);
        if(Rig.Impostor) Rig.Impostor->SetVisibility(Level==2);
        if(Rig.Chute) Rig.Chute->SetVisibility(Canopy);
        if(Rig.Weapon) Rig.Weapon->SetVisibility(HasGun);
        for(int32 I=0;I<ManParts;++I)
            if(Rig.Seg[I]) Rig.Seg[I]->SetVisibility(Level!=2);
    }
    Rig.Visible=true;
    if(Rig.Thrown && (Level==2 || Actor.Throw<=0)) Rig.Thrown->SetVisibility(false);
    if(Level==2)
    {
        const int32 Key=ManFarKey(Actor);
        const auto& Body=ManFarTargets(Key);
        Rig.Head=Base.TransformPosition(Body.Head);
        Rig.Chest=Base.TransformPosition(Body.Chest);
        Rig.Hips=Base.TransformPosition(Body.Hips);
        Rig.Updated=Time;
        if(Rig.Mesh!=Key)
        {
            if(!Rig.Impostor)
                Rig.Impostor=Prop(ManFarMesh(Key),Cloth,FTransform::Identity,Rig.Root,false);
            else Rig.Impostor->SetStaticMesh(Model(ManFarMesh(Key)));
            Rig.Mesh=Key;
        }
    }
    if(Level<2 || Canopy)
    {
        FManPose Pose=Mounted?*Mounted:ManPose(Actor);
        if(Level<2)
        {
            Rig.Head=Base.TransformPosition(Pose.Head);
            Rig.Chest=Base.TransformPosition(Pose.Chest);
            Rig.Hips=Base.TransformPosition(Pose.Hips);
            Rig.Updated=Time;
            bool Simple=Level==1;
            auto EquipmentPose=Actor;
            if(Mounted) EquipmentPose.Mode=EManMode::Ladder;
            const int32 Style=ManStyle(EquipmentPose);
            for(int32 I=0;I<ManParts;++I)
            {
                auto*& Part=Rig.Seg[I];
                if(!Part) Part=Prop(ManMesh(I,Simple,Style),Cloth,Pose.Part[I],Rig.Root);
                else
                {
                    if(Rig.LOD!=Level || Rig.Style!=Style) Part->SetStaticMesh(Model(ManMesh(I,Simple,Style)));
                    Part->SetRelativeTransform(Pose.Part[I]);
                }
            }
            Rig.Style=Style;
            const int32 OwnerId=static_cast<int32>(Actor.Seed);
            if(Pose.bGrenade && Troops.IsValidIndex(OwnerId))
            {
                const bool Cloud=Troops[OwnerId].Handling.Target==0;
                const FString Device=Cloud?TEXT("ArmSmokeLow"):TEXT("ArmFragLow");
                if(!Rig.Thrown) Rig.Thrown=Prop(Device,Equipment(TEXT("Arm")),Pose.Grenade,Rig.Root);
                else
                {
                    Rig.Thrown->SetStaticMesh(Model(Device));
                    Rig.Thrown->SetRelativeTransform(Pose.Grenade);
                }
                Rig.Thrown->SetVisibility(true);
            }
            else if(Rig.Thrown) Rig.Thrown->SetVisibility(false);
            if(HasGun)
            {
                if(!Rig.Weapon || Gun!=Rig.Kind)
                {
                    const FString Name=FString(TEXT("Arm"))+ArmSpec(Gun).Key+TEXT("Low");
                    if(!Rig.Weapon) Rig.Weapon=Prop(Name,Equipment(TEXT("Arm")),Pose.Rifle,Rig.Root);
                    else Rig.Weapon->SetStaticMesh(Model(Name));
                    Rig.Kind=Gun;
                }
                Rig.Weapon->SetVisibility(true);
                Rig.Weapon->SetRelativeTransform(Pose.Rifle);
            }
            else if(Rig.Weapon) Rig.Weapon->SetVisibility(false);
        }
        if(Canopy)
        {
            const FString MeshId=Level==0?TEXT("ManChute"):TEXT("ManChuteLow");
            if(!Rig.Chute) Rig.Chute=Prop(MeshId,Cloth,Pose.Chute,Rig.Root);
            else
            {
                if(Level!=Rig.LOD) Rig.Chute->SetStaticMesh(Model(MeshId));
                Rig.Chute->SetRelativeTransform(Pose.Chute);
            }
        }
    }
    if(Level<=1 && Actor.Night>=0)
    {
        const auto LensMount=BWNight::Helmet(Actor.Night,Level==1);
        for(int I=0;I<2;++I)
        {
            auto*& Tube=Rig.Goggles[I];
            auto* Name=LensMount.Mesh[I];
            if(!Tube) Tube=Prop(Name,Equipment(TEXT("Arm")),LensMount.Local[I],Rig.Seg[ManHead]);
            else
            {
                if(Level!=Rig.LOD) Tube->SetStaticMesh(Model(Name));
                Tube->SetRelativeTransform(LensMount.Local[I]);
                if(!Tube->IsVisible()) Tube->SetVisibility(true);
            }
        }
    }
    else for(auto* Tube:Rig.Goggles) if(Tube && Tube->IsVisible()) Tube->SetVisibility(false);
    Rig.LOD=Level;
    Rig.Canopy=Canopy;
}

namespace
{
// Keep the operator's complete shadow, with the upper body and the carried
// gun represented by their first-person meshes in the camera itself. Use
// the normal posed legs when looking down, avoiding a disconnected shadow.
void BodyView(FArmature& Rig,bool Local,bool Legs)
{
    const int State=!Local?0:Legs?1:2;
    if(State==Rig.Perspective && !Local) return;
    for(auto* Tube:Rig.Goggles) if(Tube)
        Tube->SetFirstPersonPrimitiveType(Local?EFirstPersonPrimitiveType::WorldSpaceRepresentation:EFirstPersonPrimitiveType::None);
    if(State!=Rig.Perspective)
    {
        for(int I=0;I<ManParts;++I) if(auto* Part=Rig.Seg[I])
        {
            const bool Lower=I==ManPelvis || I>=ManThighL;
            const bool OnlyShadow=Local && !(Legs && Lower);
            Part->SetFirstPersonPrimitiveType(OnlyShadow?EFirstPersonPrimitiveType::WorldSpaceRepresentation:EFirstPersonPrimitiveType::None);
        }
        Rig.Perspective=State;
    }
    if(Rig.Thrown) Rig.Thrown->SetFirstPersonPrimitiveType(Local?EFirstPersonPrimitiveType::WorldSpaceRepresentation:EFirstPersonPrimitiveType::None);
    if(Rig.Weapon)
    {
        auto Kind=Local?EFirstPersonPrimitiveType::WorldSpaceRepresentation:EFirstPersonPrimitiveType::None;
        Rig.Weapon->SetFirstPersonPrimitiveType(Kind);
    }
}
}
void FRaid::DisplayUnits()
{
    for(auto& Op:Troops)
    {
        auto& Rig=Op.Visual;
        const double D=FVector::Dist(Op.Feet,Eye);
        if(Fleet.Valid(Op.Vehicle))
        {
            auto& V=Fleet[Op.Vehicle];
            bool Own=Op.Id==Watching && (!V.Chase || V.Zoom>.47f);
            if(!V.Exposed() || Own || D>17200)
            {
                HideRig(Rig);
                continue;
            }
            FManState Seat;
            Seat.Time=Time;
            Seat.Night=Op.Bag.Tern?Op.Visor:-1.f;
            Seat.Mode=V.Boat()?EManMode::Seated:EManMode::Ground;
            Seat.Seed=Op.Id;
            Seat.Armed=false;
            if(V.Quad())
            {
                const FManPose Rider=BWQuad::Rider(V.State,V.Ride);
                PoseArmature(Rig,Seat,Op.Skin,V.Pose(),D>2810?1:0,-1,nullptr,&Rider);
                SoldierParts(Op,false);
                BodyView(Rig,false,true);
                continue;
            }
            FVector Chair=V.Boat()?FVector(-102,-29,61):FVector(-56,0,123)+BWMotor::Yaw(V.State.Yaw).RotateVector(FVector(-48,0,0));
            FTransform Anchor(FRotator(0,V.Boat()?0.:V.State.Yaw,0),Chair);
            PoseArmature(Rig,Seat,Op.Skin,Anchor*V.Pose(),D>2990?1:0,-1);
            SoldierParts(Op,false);
            BodyView(Rig,false,true);
            continue;
        }
        const bool Local=Op.Id==Watching && Outcome!=EEnding::Out && Outcome!=EEnding::Win;
        if(Op.Drop==EDescent::Cabin || D>174000 ||
              (Op.Dead && (D>9600 || Time-Op.Died>74.f)))
        {
            HideRig(Rig);
            continue;
        }
        int32 LOD=D<(Rig.LOD==0?2690:2210)?0:(D<(Rig.LOD==1?11900:9800) || Op.Dead?1:2);
        if(Rig.Visible && Rig.LOD==LOD && Rig.NextFrame>Time) continue;
        Rig.NextFrame=Time+(LOD==2?.073f:(LOD==1?.027f:0.f));
        const FVector X=BW::East(Op.Facing.Yaw);
        FManState Actor;
        Actor.Seed=Op.Id;
        Actor.Night=Op.Bag.Tern?Op.Visor:-1.f;
        Actor.Time=Time;
        Actor.Armed=Op.Drop==EDescent::Ground && !Op.Water;
        Actor.Mode=Op.Dead || Op.Downed?EManMode::Fallen:(Op.Drop==EDescent::Free?EManMode::Freefall:
            (Op.Drop==EDescent::Chute?EManMode::Canopy:(Op.Water?EManMode::Swim:EManMode::Ground)));
        Actor.Weapon=Op.Bag.Key();
        Actor.Lean=Op.Lean;
        if(Op.Handling.Action==EManipulation::Throw && !Op.Dead)
        {
            Actor.Throw=Op.Handling.Phase();
            Actor.ShortThrow=Op.Handling.Roll;
        }
        Actor.Hit=BW::Sat(1-(Time-Op.LastWound)/.38f);
        if(Actor.Hit>0 && Troops.IsValidIndex(Op.Aggressor))
            Actor.HitYaw=BW::Angle(Op.Facing.Yaw,(Troops[Op.Aggressor].Feet-Op.Feet).Rotation().Yaw);
        Actor.Exit=BW::Sat(Op.AirTime/.84f);
        Actor.Deploy=BW::Sat(Op.Deployment/.68f);
        if(Op.Handling.Action==EManipulation::Vault) Actor.Vault=Op.Handling.Phase();
        double BodyYaw=Op.Facing.Yaw;
        if(!Op.Dead && Op.Downed) {Actor.Mode=EManMode::Downed;Actor.Armed=false;}
        if(!Op.Dead && !Op.Downed && Op.Climb.Id>=0)
        {
            const auto& Ladder=Field.Ladders[Op.Climb.Id];
            Actor.Mode=EManMode::Ladder;
            Actor.Armed=false;
            Actor.Climb=Op.Climb.Rise;
            Actor.Reach=Ladder.Reach;
            Actor.Rung=Ladder.Rung;
            Actor.ClimbTop=Ladder.Height()-(Ladder.Boarding?6:0);
            Actor.Dismount=Op.Climb.Dismount;
            BodyYaw=Ladder.Face.Rotation().Yaw;
        }
        const auto& Stance=Op.Posture;
        Actor.Prone=Stance.Prone;
        Actor.Crawl=Stance.Crawl;
        Actor.Slide=Stance.Slide;
        Actor.Wall=Local?BodyAction.Wall:Stance.Wall;
        Actor.Bash=Op.Handling.Action==EManipulation::Melee?Op.Handling.Phase():0;
        Actor.bContact=Op.Handling.Contact;
        Actor.Phase=Stance.Prone>.24f?Stance.Stride:Op.Step;
        Actor.Forward=Op.Motion|X;
        Actor.Right=Op.Motion|BW::Right(X);
        Actor.Pitch=Op.Facing.Pitch-Stance.Pitch;
        Actor.Aim=FMath::Max(Op.Handling.Shoulder,Op.Handling.LastShot<.4f?1.f:0.f);
        Actor.Fire=BW::Sat(1.f-Op.Handling.LastShot*10.f);
        Actor.Crouch=Op.Crouch;
        if(Op.Handling.Action==EManipulation::Reload) Actor.Reload=Op.Handling.Phase();
        Actor.Death=Op.Dead?BW::Sat((Time-Op.Died)/.88f):Op.Downed?.78f:0;
        FVector Foot=Op.Feet;
        if(Op.Water) Foot.Z=FIsland::Swell(Op.Feet,Time);
        // An operator bending over the chest rig looks down from in front
        // of the waist. The optical origin stays inside the movement capsule
        // near walls. Offset only the presentation, keeping hit zones fixed.
        const float Bow=Local?BW::Ramp(30,81,-Op.Facing.Pitch):0;
        const double Setback=Actor.Mode==EManMode::Canopy?59:43-12*Op.Crouch;
        const FVector Shift=BW::East(BodyYaw)*(Bow*Setback*(1-Actor.Prone));
        Foot+=X*(Stance.Reach-58.f*Stance.Prone+26.f*FMath::Sin(FMath::DegreesToRadians(Stance.Pitch)));
        FTransform T(FRotator(Stance.Pitch,BodyYaw,0),Foot-Shift);
        PoseArmature(Rig,Actor,Op.Skin,T,LOD,Op.Bag.Key());
        if(Local)
        {
            Rig.Head+=Shift;
            Rig.Chest+=Shift;
            Rig.Hips+=Shift;
        }
        const bool Lower=Actor.Mode==EManMode::Ground || Actor.Mode==EManMode::Canopy || Actor.Mode==EManMode::Ladder;
        SoldierParts(Op,!Local && LOD<2 && Actor.Armed && Actor.Mode!=EManMode::Ladder);
        BodyView(Rig,Local,Lower);
    }
}

void FRaid::DisplayTransport()
{
    bool InHold=Survey || Player().Drop==EDescent::Cabin;
    const bool Exterior=!InHold && Time<Ship.Limit+35;
    if(Ship.Visible!=InHold)
    {
        Ship.Hold->SetVisibility(InHold,true);
        Ship.Visible=InHold;
    }
    if(Ship.Airframe)
    {
        Ship.Airframe->SetVisibility(Exterior);
        if(Exterior)
        {
            bool Far=FVector::Dist(Eye,Ship.Pose.GetTranslation())>18200;
            if(Ship.Far!=Far)
            {
                Ship.Airframe->SetStaticMesh(Model(Far?TEXT("MotPlaneLow"):TEXT("MotPlane")));
                Ship.Far=Far;
            }
            Ship.Airframe->SetWorldTransform(Ship.Pose);
        }
    }
    for(int I=0;I<2 && Ship.Hawks[I];++I)
    {
        auto* Hawk=Ship.Hawks[I];
        bool Visible=Time>=2.4f && Time<22.f;
        Hawk->SetVisibility(Visible);
        if(!Visible) continue;
        bool Low=FVector::DistSquared(Eye,Ship.Escort[I].GetTranslation())>31400.*31400.;
        if(Low!=Ship.HawkLow[I])
        {
            const auto& Art=BWTactical::Spec(BWTactical::Fighter);
            Hawk->SetStaticMesh(Model(Low?Art.Low:Art.Body));
            Ship.HawkLow[I]=Low;
        }
        Hawk->SetWorldTransform(Ship.Escort[I]);
    }
    if(!InHold) return;
    if(!Survey)
    {
        if(Ship.Open<1 || Ship.Lamp!=Ship.Green)
        {
            auto Bay=BWAirlift::Pose(Time,Ship.Clear);
            Ship.Open=Bay.Open;
            for(int I=1;I<BWAirlift::Signal;++I) Ship.Bay[I]->SetRelativeTransform(Bay.Part[I].Pose);
            if(Ship.Lamp!=Bay.Green)
            {
                Ship.Bay[BWAirlift::Signal]->SetStaticMesh(Model(Bay.Part[BWAirlift::Signal].Name));
                Ship.Lamp=Bay.Green;
            }
        }
        Ship.Hold->SetWorldTransform(Ship.Pose);
    }
    for(int32 I=0;I<12;++I)
    {
        auto& Rig=Ship.Soldiers[I];
        float Remain=Survey || I>=10 || !Troops.IsValidIndex(I+1)?500.f:Troops[I+1].DropAt-Time;
        if(Remain<.04f) {HideRig(Rig);continue;}
        if(Rig.Visible && Time<Rig.NextFrame) continue;
        Rig.NextFrame=Time+(I>=10 || Remain<2.f?0.f:.042f);
        const int32 Sign=I%2?1:-1;
        double Emerge=BW::Ramp(2.4f,1.63f,Remain);
        double Run=BW::Ramp(1.64f,.02f,Remain);
        double SeatX=-465+((I/2)*3/2)*65;
        FVector Pos(SeatX,Sign*182,0);
        float Face=-90.f*Sign;
        FManState State;
        State.Mode=I<10?EManMode::Seated:EManMode::AtEase;
        State.Seed=I;
        State.Night=Sky.Night()?(I%3==0?1.f:0.f):-1.f;
        State.Time=Time;
        State.Armed=false;
        if(I>=10)
        {
            State.Signal=BW::Ramp(Ship.Clear-.35f,Ship.Clear+.48f,Time);
            Pos={-577,Sign*149.,0};
            Face=-35.f*Sign;
        }
        else if(Remain<2.4f)
        {
            Pos.Y=FMath::Lerp(Sign*182.,Sign*54.,Emerge);
            Face=FMath::Lerp(Face,-180.f*Sign,float(Emerge));
            Pos.X=FMath::Lerp(SeatX,-1075.,Run);
            Pos.Z=-80*BW::Ramp(-659,-1020,Pos.X);
            State.Mode=EManMode::Ground;
            State.Crouch=1.-Emerge;
            State.Rise=Emerge;
            State.Push=BW::Ramp(.31f,.04f,Remain);
            State.Forward=Emerge*404;
            State.Phase=Time*14.1+I;
        }
        FTransform Base(FRotator(0,Face,0),Pos);
        PoseArmature(Rig,State,I%4==2?1:(I%3==0?2:0),Base,0,-1,Ship.Hold);
    }
}
