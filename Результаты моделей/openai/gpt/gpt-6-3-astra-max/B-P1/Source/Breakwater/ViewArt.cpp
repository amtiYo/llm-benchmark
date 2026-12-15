#include "ViewArt.h"
#include "Components/PointLightComponent.h"
#include "GameFramework/Actor.h"

namespace BreakwaterView
{
#include "ViewArtShapes.inl"
#include "ViewArtHands.inl"
#include "ViewArtPlane.inl"
#include "ViewArtGear.inl"

constexpr double ViewScale=.25; // Keep the entire view model inside the player radius.

template<class T>
static T* Child(USceneComponent* Parent)
{
    auto* Result=NewObject<T>(Parent->GetOwner());
    Result->SetMobility(EComponentMobility::Movable);
    Result->SetupAttachment(Parent);
    return Result;
}

static UProceduralMeshComponent* Art(USceneComponent* Parent,FGeo& G,UMaterialInterface* Material,bool bInterior=false)
{
    auto* Part=Child<UProceduralMeshComponent>(Parent);
    Part->SetCastShadow(bInterior);
    Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Part->SetGenerateOverlapEvents(false);
    Part->SetCanEverAffectNavigation(false);
    const double Scale=bInterior?.009:.043;
    for(int32 I=0;I<G.P.Num();++I)
    {
        const V& P=G.P[I];
        G.UV[I]=FVector2D(P.X+P.Z*.47,P.Y+P.Z*.87)*Scale;
    }
    G.Build(Part,Material);
    Part->RegisterComponent();
    return Part;
}

static UPointLightComponent* Lamp(USceneComponent* Parent,V Offset,FLinearColor Color,float Power,float Radius,float Source)
{
    auto* Light=Child<UPointLightComponent>(Parent);
    Light->SetRelativeLocation(Offset);
    Light->SetCastShadows(false);
    Light->SetIntensityUnits(ELightUnits::Candelas);
    Light->SetIntensity(Power);
    Light->SetAttenuationRadius(Radius);
    Light->SetSourceRadius(Source);
    Light->SetLightColor(Color);
    Light->SetVolumetricScatteringIntensity(0.f);
    Light->RegisterComponent();
    return Light;
}

static void Flame(FGeo& G)
{
    G.Ball({4.,0,0},{6.,2.15,2.13},Arc,10,5);
    G.Tube({5.,0,0},{25.,0,0},2.4,Arc,8,0.12);
    for(int J=0;J<11;++J)
    {
        double T=J*UE_TWO_PI/11.;
        V Ray(.42+.24*(J%3),FMath::Cos(T),FMath::Sin(T));
        double Length=5.+(J*7)%10;
        G.Tube(V(1,0,0),Ray*Length,1.51,J%2?Arc:Amber,6,.12);
        if(J%2==0) G.Tube(Ray*(Length+1.),Ray*(Length+3.12),.22,Amber,4,.09);
    }
}

static double Ease(double A,double B,double X)
{
    double T=FMath::Clamp((X-A)/(B-A),0.,1.);
    return T*T*(3.-2.*T);
}
}

void FViewArt::Init(USceneComponent* CameraParent,USceneComponent* PlaneParent,UMaterialInterface* Material)
{
    using namespace BreakwaterView;
    Eye=CameraParent;
    FGeo Seconds;
    Seconds.Beam({-.31,0.,0.},{1.57,0.,0.},.079,.04,Amber);
    Seconds.Box({1.28,0.,0.},{.29,.134,.05},Amber);
    {
        FGeo Hull, Lamps;
        Transport(Hull,Lamps);
        Plane=Art(PlaneParent,Hull,Material,true);
        Strobes=Art(Plane,Lamps,Material);
        Lamp(Plane,{79.,-39.,24.},{.54f,.79f,1.f},12.f,425.f,33.f);
        for(double S:{-1.,1.})
        {
            Lamp(Plane,V(173.,136.*S,8.),{.14f,1.f,.82f},1.82f,134.f,12.f);
            Lamp(Plane,V(197.,133.*S,-119.),{1.f,.25f,.064f},2.1f,151.f,13.f);
        }
    }
    for(int J=0;J<2;++J)
    {
        FGeo Open,Closed;
        AirArms(Open,Closed,J?1.:-1.,J?nullptr:&DiveWatch.Dial);
        Air[J]=Art(Eye,Open,Material);
        Rig[J]=Art(Eye,Closed,Material);
        if(!J)
        {
            DiveWatch.Hand=Art(Air[J],Seconds,Material);
            DiveWatch.Hand->SetVisibility(false);
        }
        for(auto* Limb:{Air[J],Rig[J]})
        {
            Limb->SetRelativeScale3D(V(ViewScale));
            Limb->SetVisibility(false);
        }
    }
    Fill=Lamp(Eye,{2.,-7.,5.},{.63f,.78f,1.f},.045f,36.f,4.2f);
    Fill->SetVisibility(false);
    Flash=Lamp(Eye,{0.,0.,0.},{1.f,.42f,.09f},0.f,120.f,4.f);
    FGeo Burst;
    Flame(Burst);
    for(int J=0;J<4;++J)
    {
        FSlot& Slot=Slots[J];
        Slot.Tip=Framing[J].Tip;
        Slot.Root=Child<USceneComponent>(Eye);
        Slot.Root->SetRelativeScale3D(V(ViewScale));
        Slot.Root->RegisterComponent();
        FGeo Body,Cell,Action,Hand,Scope;
        Equipment(J,Body,Cell,Action,Hand,Scope,&Slot.Watch.Dial);
        Slot.Body=Art(Slot.Root,Body,Material);
        Slot.Left=Art(Slot.Body,Hand,Material);
        Slot.Watch.Hand=Art(Slot.Left,Seconds,Material);
        Slot.Cell=Art(Slot.Body,Cell,Material);
        Slot.Bolt=Art(Slot.Body,Action,Material);
        Slot.Fire=Art(Slot.Body,Burst,Material);
        if(J==3)
        {
            Bezel(Scope,{28.,0,0},{28.1,0,0},5.12,3.7,Black,48);
            Art(Slot.Root,Scope,Material);
            FGeo Cup;
            Bezel(Cup,{18.1,0,0},{18.4,0,0},14.,4.18,C(0x040608),48);
            Slot.Eyecup=Art(Slot.Root,Cup,Material);
        }
        Slot.Root->SetVisibility(false,true);
    }
}

FVector FViewArt::Muzzle() const
{
    if(Active<0) return Eye?Eye->GetComponentLocation():FVector::ZeroVector;
    const FSlot& S=Slots[Active];
    return S.Body->GetComponentTransform().TransformPosition(S.Tip);
}

void FViewArt::Tick(float Dt,const FViewPose& P)
{
    using namespace BreakwaterView;
    if(!Eye) return;
    Dt=FMath::Clamp(Dt,0.f,.1f);
    Time+=Dt;
    Transition+=Dt;
    auto SweepWatch=[this](FWatch& Watch)
    {
        const double Whole=FMath::FloorToDouble(Time);
        const double Seconds=Whole+Ease(0.,.113,Time-Whole);
        Watch.Hand->SetRelativeTransform(FTransform(R(0.,Seconds*6.,0.))*Watch.Dial);
    };
    int32 Index=P.Pose==EViewPose::Ground?FMath::Clamp(P.Slot,0,3):-1;
    if(Index!=Active)
    {
        if(Active>=0) Slots[Active].Root->SetVisibility(false,true);
        Active=Index;
        Swap=1.f;
        Flash->SetIntensity(0.f);
        if(Active>=0) Slots[Active].Root->SetVisibility(true,true);
    }
    if(P.Pose!=LastPose)
    {
        Transition=0.f;
        Fill->SetVisibility(Index>=0 || P.Pose==EViewPose::Dive || P.Pose==EViewPose::Chute);
        for(int J=0;J<2;++J)
        {
            Air[J]->SetVisibility(P.Pose==EViewPose::Dive,true);
            Rig[J]->SetVisibility(P.Pose==EViewPose::Chute);
        }
        if(P.Pose==EViewPose::Ground && LastPose==EViewPose::Chute) Spring=-2.f;
        LastPose=P.Pose;
        PrevV=P.Vertical;
    }
    if(P.Pose==EViewPose::Cabin && Plane->IsVisible())
        Strobes->SetVisibility(FMath::Fmod(Time,1.4f)<1.17f);

    auto Approach=[Dt](float& Value,float Target,float Rate)
    {
        Value+=(Target-Value)*(1.f-FMath::Exp(-Rate*Dt));
    };
    float Rate=.01667f/FMath::Max(.003f,Dt);
    Approach(SwayYaw,FMath::Clamp(P.DeltaYaw*Rate,-6.f,6.f),13.f);
    Approach(SwayPitch,FMath::Clamp(P.DeltaPitch*Rate,-6.f,6.f),13.f);
    Approach(Lean,P.Strafe,8.f);
    if(P.Pose==EViewPose::Dive || P.Pose==EViewPose::Chute)
    {
        const double Lift=1.-Ease(0.,P.Pose==EViewPose::Dive?.43:.31,Transition);
        if(P.Pose==EViewPose::Dive) SweepWatch(DiveWatch);
        for(int J=0;J<2;++J)
        {
            double S=J?1.:-1., F=FMath::Sin(2.7*Time+S);
            if(P.Pose==EViewPose::Dive)
            {
                double Ripple=FMath::Sin(14.*Time+S)*.46+F*.78;
                Air[J]->SetRelativeLocationAndRotation(V(0,Lean*1.52-SwayYaw*.31+S*6.*Lift,Ripple-16.*Lift)*ViewScale,
                    R(1.42*Ripple-.31*SwayPitch-7.*Lift,1.36*F-.24*SwayYaw,Lean*2.7+S*F));
            }
            else
                Rig[J]->SetRelativeLocationAndRotation(V(0,0,F*.59-18.*Lift)*ViewScale,
                    R(F*.88-SwayPitch*.21-13.*Lift,-SwayYaw*.25,Lean*2.1+F*.44));
        }
    }
    if(Index<0) return;
    FSlot& S=Slots[Index];
    const FFraming& F=Framing[Index];
    const float Shot=FMath::Max(0.f,P.SinceShot);
    if(Shot<LastShot)
        RollKick=FMath::Sin(Time*127.4f);
    LastShot=Shot;
    Swap=FMath::Max(0.f,Swap-Dt*4.6f);
    float Load=P.Reload;
    double Raise=Ease(.01,.28,Load)*(1.-Ease(.71,1.,Load));
    double Aim=Ease(.015,.965,P.Ads)*(1.-Raise);
    double Hip=1.-Aim;
    double Weight=Ease(0.,1.,Swap);
    Approach(Move,P.Movement,9.f);
    Approach(Run,P.Sprint*Hip*(1.-Raise),10.f);
    Bob+=Dt*(6.55f+4.41f*Move);
    if(PrevV < -140.f && P.Vertical>=-50.f) Spring=FMath::Max(-2.61f,PrevV*.0036f);
    PrevV=P.Vertical;
    Approach(Spring,0.f,11.f);

    // Impulse, overshoot, and a slower recovery. ADS keeps the optical axis
    // centred while the body recoils towards the eye.
    const double Strength[]={1.16,.71,1.47,1.21};
    double Impulse=FMath::Exp(-Shot*17.)*(FMath::Cos(Shot*25.)+.5*FMath::Sin(Shot*25.))*Strength[Index];
    double Lift=FMath::Sin(Shot*23.)*FMath::Exp(-Shot*12.)*Strength[Index];
    double Foot=FMath::Sin(Bob)*Move, Stride=FMath::Cos(Bob*2.)*Move;
    double Idle=FMath::Sin(2.22*Time);
    double Fall=FMath::Clamp(P.Vertical*.00142,-.8,.84);
    V Position=F.Offset*Hip;
    Position+=V(-1.73*Impulse+.49*Stride,0.,0.);
    Position+=V(-6.3*Run+1.1*Weight-2.8*Raise,
            .94*Foot+.18*Idle-.78*SwayYaw-.76*Lean+4.1*Run-3.1*Raise+7.6*Weight,
            .66*Stride+.21*Idle-.45*SwayPitch+Spring+Fall-3.6*Run+5.4*Raise-13.2*Weight)*Hip;
    R Attitude=F.Attitude*Hip;
    Attitude.Pitch+=(Lift*5.2+.49*Stride-.46*SwayPitch-6.1*Run+13.3*Raise-29.*Weight)*Hip;
    Attitude.Yaw+=(Impulse*RollKick*1.84+.4*Foot-.46*SwayYaw-19.2*Run-9.2*Raise+14.*Weight)*Hip;
    Attitude.Roll+=(3.6*Foot+1.4*Idle+SwayYaw+2.9*Lean+34.*Run+34.*Raise-23.*Weight)*Hip;
    Attitude.Roll+=RollKick*Impulse*2.;
    S.Root->SetRelativeLocationAndRotation(Position*ViewScale,Attitude);
    if(Index==3)
    {
        // Clear the physical aperture while zooming through the telescopic view.
        S.Body->SetRelativeLocation(V(0,0,-10.*Ease(.31,.9,Aim)));
        S.Eyecup->SetVisibility(Aim>.965);
    }

    // Reach, pull, swing back, seat, and recover in five overlapping stages.
    double Reach=Ease(.045,.255,Load)*(1.-Ease(.724,.97,Load));
    double Pull=Ease(.245,.39,Load)*(1.-Ease(.49,.7,Load));
    double Seat=Ease(.65,.72,Load)*(1.-Ease(.72,.79,Load));
    double Sweep=FMath::Sin(Pull*UE_PI)*.84;
    V Translation=V(-1.2*Pull,-4.41*Pull-Sweep,-18.5*Pull+Seat*.61);
    R Rotation(-21.*Pull,11.*Pull,23.*Pull);
    V RotOffset=F.Cell-Rotation.RotateVector(F.Cell);
    S.Cell->SetRelativeLocationAndRotation(Translation+RotOffset,Rotation);
    double Rack=Ease(.68,.785,Load)*(1.-Ease(.785,.847,Load));
    double Cycle=Ease(0.,.03,Shot)*(1.-Ease(.03,.086,Shot));
    if(Index==2) Cycle=Ease(.104,.252,Shot)*(1.-Ease(.252,.413,Shot));
    if(Index==3) Cycle=Ease(.119,.278,Shot)*(1.-Ease(.326,.463,Shot));
    double Travel=FMath::Max(Cycle,Rack)*(Index<2?2.36:6.48);
    S.Bolt->SetRelativeLocation(V(-Travel,0,0));
    V Goal=F.Cell+V(-6.2,-4.2,-1.34);
    V Toward=Rotation.RotateVector((Goal-F.LeftWrist)*Reach)+Translation+RotOffset;
    if(Index==2) Toward.X-=Travel*(1.-Reach);
    S.Left->SetRelativeLocationAndRotation(Toward,Rotation);
    SweepWatch(S.Watch);

    bool Visible=Shot<.043f && Swap<.2f;
    S.Fire->SetVisibility(Visible);
    if(Visible)
    {
        S.Fire->SetRelativeLocationAndRotation(F.Tip,R(0,0,Time*719.));
        S.Fire->SetRelativeScale3D(V((1.-Shot*13.)*Strength[Index]*(1.-.49*Aim)));
    }
    if(Shot<.091f)
    {
        Flash->SetWorldLocation(Muzzle()+Eye->GetUpVector()*3.);
        Flash->SetIntensity(.69f*FMath::Exp(-Shot*38.f));
    }
    else if(Flash->Intensity>0.f)
        Flash->SetIntensity(0.f);
}
