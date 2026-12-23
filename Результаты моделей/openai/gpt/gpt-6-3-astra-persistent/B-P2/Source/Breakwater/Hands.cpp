#include "Raid.h"

void FRaid::StowParts()
{
    for(auto* M:ModPiece) if(M && M->IsVisible()) M->SetVisibility(false);
    PartsPose=BWFit::FPose();
    Glove=-1;
}
void FRaid::ShowHands(int32 Choice)
{
    if(Choice<0)
    {
        if(HeldModel>=0) for(auto* Part:GunPiece) if(Part) Part->SetVisibility(false);
        if(HeldModel>=0) StowParts();
        HeldModel=-1;
        return;
    }
    Hands.Weapon=Choice;
    Grip=ArmPose(Hands);
    BWMotion::Animate(Hands,Grip,BodyAction);
    const bool Set=!Survey && Troops.IsValidIndex(Watching) && Subject().Bag.Key()==Choice;
    if(Set)
    {
        const auto& Task=Subject().Handling;
        const auto& Mag=Subject().Bag.Hand();
        const int Fitting=Task.Action==EManipulation::Fitting?Task.Target:0;
        const float Phase=Fitting<0?1.f-Task.Phase():Task.Phase();
        PartsPose=BWFit::Pose(Choice,Mag.Parts|FMath::Abs(Fitting),Mag.Flip,
            Mag.Illuminated && Fitting!=-4,FMath::Abs(Fitting),Phase);
        if(Fitting || Mag.Parts) BWFit::Animate(Hands,Grip,PartsPose);
    }
    else PartsPose=BWFit::FPose();
    FTransform Parts[]={Grip.Body,Grip.Mag,Grip.Bolt,Grip.Left,Grip.Right};
    if(HeldModel!=Choice)
    {
        const TCHAR* Keys[]={TEXT(""),TEXT("Mag"),TEXT("Bolt"),TEXT("L"),TEXT("R")};
        FString Base=FString(TEXT("Arm"))+ArmSpec(Choice).Key;
        for(int32 I=0;I<5;++I)
        {
            if(!GunPiece[I]) GunPiece[I]=Prop(Base+Keys[I],Equipment(TEXT("Arm")),Parts[I],View,false,true);
            else GunPiece[I]->SetStaticMesh(Model(Base+Keys[I]));
            GunPiece[I]->SetVisibility(true);
        }
        HeldModel=Choice;
        Glove=-1;
    }
    int UseHand=PartsPose.Hand?PartsPose.Kit:0;
    if(Glove!=UseHand)
    {
        FString Name=PartsPose.Hand?FString(PartsPose.Hand):FString(TEXT("Arm"))+ArmSpec(Choice).Key+TEXT("L");
        GunPiece[3]->SetStaticMesh(Model(Name));
        Glove=UseHand;
    }
    for(int32 I=0;I<5;++I) GunPiece[I]->SetRelativeTransform(Parts[I]);
    for(int I=0;I<BWFit::Count;++I)
    {
        auto*& Part=ModPiece[I];
        auto* Name=PartsPose.Mesh[I];
        if(!Name)
        {
            if(Part && Part->IsVisible()) Part->SetVisibility(false);
            continue;
        }
        auto T=PartsPose.Local[I]*Grip.Body;
        if(!Part) Part=Prop(Name,Equipment(TEXT("Arm")),T,View,false,true);
        else
        {
            if(Part->GetStaticMesh()!=Model(Name)) Part->SetStaticMesh(Model(Name));
            if(!Part->IsVisible()) Part->SetVisibility(true);
            Part->SetRelativeTransform(T);
        }
    }
}

void FRaid::ShowGear(FGearState State)
{
    Grip=GearPose(State);
    const FTransform Parts[]={Grip.Body,Grip.Mag,Grip.Bolt,Grip.Left,Grip.Right};
    const TCHAR* Names[5];
    for(int I=0;I<5;++I) Names[I]=GearModel(State.Mode,I);
    HoldProp(BWGun::HandheldCount+int32(State.Mode),Names,Parts);
}

void FRaid::HoldProp(int32 Key,const TCHAR* const* Names,const FTransform* Parts)
{
    if(HeldModel>=0 && HeldModel<BWGun::HandheldCount) StowParts();
    for(int32 I=0;I<5;++I)
    {
        auto*& Piece=GunPiece[I];
        const TCHAR* Name=Names[I];
        if(!Name)
        {
            if(Piece && Piece->IsVisible()) Piece->SetVisibility(false);
            continue;
        }
        if(!Piece) Piece=Prop(Name,Equipment(TEXT("Arm")),Parts[I],View,false,true);
        else if(HeldModel!=Key || !Piece->IsVisible())
        {
            Piece->SetStaticMesh(Model(Name));
            Piece->SetVisibility(true);
        }
        Piece->SetRelativeTransform(Parts[I]);
    }
    HeldModel=Key;
}

#include "../../Art/Arms/ArmClimb.inl"

// The ladder rig stays in the same world projection as the rungs. It is
// independent of the reduced first-person scale used by the weapon rig.
void FRaid::ClimbingHands()
{
    const auto& S=Subject();
    const auto& Attach=S.Climb;
    if(Attach.Id<0 || S.Dead || Outcome==EEnding::Win || Outcome==EEnding::Out)
    {
        if(ClimbRig[0] && ClimbRig[0]->IsVisible())
            for(auto* Part:ClimbRig) if(Part) Part->SetVisibility(false);
        return;
    }
    const auto& FramePath=Field.Ladders[Attach.Id];
    FClimbState State;
    State.Time=Time;
    State.Height=Attach.Rise;
    State.Reach=FramePath.Reach;
    State.Rung=FramePath.Rung;
    State.Boarding=FramePath.Boarding;
    State.Total=FramePath.Height()-(State.Boarding?6:0);
    State.Mount=Attach.Grip;
    State.Dismount=Attach.Dismount;
    State.Speed=Attach.Speed;
    auto Motion=ClimbPose(State);
    const TCHAR* Keys[]={ClimbMesh(true,State),ClimbMesh(false,State),ClimbUpperMesh(true),
                        ClimbUpperMesh(false),ClimbChestMesh()};
    const FTransform Locals[]={Motion.Left,Motion.Right,Motion.UpperLeft,Motion.UpperRight,Motion.Chest};
    const FTransform Root(FramePath.Face.Rotation(),S.Feet);
    for(int K=0;K<5;++K)
    {
        auto*& Part=ClimbRig[K];
        const auto Pose=Locals[K]*Root;
        if(!Part) Part=Prop(Keys[K],Equipment(TEXT("Arm")),Pose,nullptr,false);
        else
        {
            if(K<2 && Part->GetStaticMesh()!=Model(Keys[K])) Part->SetStaticMesh(Model(Keys[K]));
            Part->SetWorldTransform(Pose);
            Part->SetVisibility(true);
        }
    }
}

// World and first-person pieces use the exact same receiver sockets.
void FRaid::SoldierParts(FTrooper& Op,bool Show)
{
    auto& Rig=Op.Visual;
    const auto& M=Op.Bag.Hand();
    BWFit::FPose Assembly;
    if(Show && M.Parts && Rig.Weapon && Rig.Weapon->IsVisible())
    {
        const int Mask=!Rig.LOD?M.Parts:(M.Parts&BWFit::Suppressor);
        Assembly=BWFit::Pose(M.Key,Mask,M.Flip,M.Illuminated&&!Op.Dead);
        if(Assembly.Mesh[0]) Assembly.Mesh[0]=BWFit::LowCan(M.Key);
    }
    for(int I=0;I<BWFit::Count;++I)
    {
        auto*& Part=Rig.Parts[I];
        auto* Name=Assembly.Mesh[I];
        if(!Name)
        {
            if(Part && Part->IsVisible()) Part->SetVisibility(false);
            continue;
        }
        if(!Part) Part=Prop(Name,Equipment(TEXT("Arm")),Assembly.Local[I],Rig.Weapon,true);
        else
        {
            if(Part->GetStaticMesh()!=Model(Name)) Part->SetStaticMesh(Model(Name));
            if(!Part->IsVisible()) Part->SetVisibility(true);
            Part->SetRelativeTransform(Assembly.Local[I]);
        }
    }
}

// The hinged optics stay fitted when entering a vehicle or deploying the
// parachute. Only their short travel occupies the weapon hand.
void FRaid::NightInput(float Delta)
{
    auto& S=Player();
    auto& In=S.Input;
    if(S.Dead || S.Downed || Champion>=0) return;
    if(In.NV && !S.FlippingVisor() && S.Climb.Id<0 && S.Handling.Free() && Lens.Glass==0)
    {
        if(!S.Bag.Tern)
        {
            Stock.Picked=TEXT("TERN N-2 REQUIRED");
            Stock.Flash=1.1f;
            return;
        }
        S.Vision=!S.Vision;
        Cue(EBeat::Tool,S.Eye(),S.Facing.Vector(),S.Id,S.Vision?9:10);
    }
    else if(!S.FlippingVisor()) return;
    S.Visor=FMath::Clamp(S.Visor+(S.Vision?1.f:-1.f)*Delta/BWNight::Seconds,0.f,1.f);
    In.Aim=In.Alt=In.Fire=In.Trigger=In.Reload=In.Switch=In.Use=In.Inspect=In.Auto=false;
    In.Lamp=In.Fit=In.Glasses=In.Camera=In.Bash=In.Radio=In.Heal=In.Apply=In.Toss=In.Smoke=In.Charge=false;
    In.Slot=-1;
    Lens.ToggledAim=false;
    S.Handling.Buffered=0;
    if(!S.FlippingVisor() && S.Ready()) S.Handling.Raise=.916f;
}
