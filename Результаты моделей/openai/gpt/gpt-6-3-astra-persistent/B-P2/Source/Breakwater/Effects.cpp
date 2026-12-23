#include "Effects.h"
#include "Raid.h"
#include "Engine/StaticMesh.h"
#include "../../Art/Arms/ArmEject.inl"

using namespace BW;
namespace CombatFilm
{
struct FScreen
{
    const TCHAR* Key;
    int Columns,Rows,Size;
    float Heat=0;
    bool Additive=false;
};
static const FScreen Canisters[]={
    {TEXT("Spall"),4,4,256},
    {TEXT("FxWake"),8,4,128},
    {TEXT("FxSignal"),8,4,192},
    {TEXT("FxSmoke"),8,4,192},
    {TEXT("FxDust"),8,4,256},
    {TEXT("FxSplash"),8,4,192},
    {TEXT("FxBlast"),8,8,512,3.8f},
    {TEXT("FxFlame"),8,4,256,3.2f},
    {TEXT("FxJet"),4,4,256,0,true},
    {TEXT("FxMuzzle"),4,4,256,0,true},
    {TEXT("Spall"),4,4,256},
    {TEXT("Spall"),4,4,256,0,true},
    {TEXT("Downpour"),1,1,128},
};
static_assert(UE_ARRAY_COUNT(Canisters)==int32(ESheet::Count));
}
void FCombatVisuals::Start(FRaid& Match)
{
    R=&Match;
    Dice.Initialize(Match.Seed^0x7d5411);
    Canvas=R->MakePart<UBattleCanvas>();
    R->Configure(Canvas,false);
    for(int32 I=0;I<int32(ESheet::Count);++I)
    {
        const auto& Data=CombatFilm::Canisters[I];
        if(I==int32(ESheet::Rain))
        {
            auto* Water=R->Surface(Data.Key);
            Water->SetScalarParameterValue(TEXT("Energy"),Match.Sky.Radiance);
            Canvas->SetMaterial(I,Water);
            continue;
        }
        auto* Mat=R->Surface(Data.Additive?TEXT("Arc"):TEXT("Plume"),Data.Key);
        Mat->SetVectorParameterValue(TEXT("Grid"),FLinearColor(Data.Columns,Data.Rows,Data.Size));
        Mat->SetScalarParameterValue(TEXT("Energy"),Match.Sky.Radiance);
        if(!Data.Additive) Mat->SetScalarParameterValue(TEXT("Heat"),Data.Heat);
        Mat->SetTextureParameterValue(TEXT("Frames"),R->Image(Data.Key));
        Canvas->SetMaterial(I,Mat);
    }
    Canvas->RegisterComponent();
    for(auto*& Flash:Lamp)
    {
        Flash=R->Light(nullptr,FVector::ZeroVector,FLinearColor(1,.52,.173),321,0);
        Flash->SetVisibility(false);
    }
    for(int32 K=0;K<BWGun::Count;++K)
    {
        if(auto* Name=ArmCaseModel(K)) R->Model(Name);
        if(auto* Name=ArmRoundModel(K)) R->Model(Name);
    }
    LoadDebris();
    CoastBirds();
    Particles.Reserve(768);
    Lines.Reserve(512);
    Brass.Reserve(48);
    Damage.Reserve(448);
}

void FCombatVisuals::Place(const FString& Name,UMaterialInterface* Material,FTransform Pose,bool Shadow)
{
    if(Cursor>=Pool.Num()) Pool.AddDefaulted();
    auto& Slot=Pool[Cursor++];
    if(!Slot.Mesh)
        Slot.Mesh=R->Prop(Name,Material,Pose,nullptr,Shadow);
    else
    {
        if(Slot.Model!=Name)
        {
            Slot.Mesh->SetStaticMesh(R->Model(Name));
            Slot.Mesh->SetCastShadow(Shadow);
        }
        if(Slot.Skin!=Material) Slot.Mesh->SetMaterial(0,Material);
        if(!Slot.Active) Slot.Mesh->SetVisibility(true);
        Slot.Mesh->SetWorldTransform(Pose);
    }
    Slot.Skin=Material;
    Slot.Active=true;
    Slot.Model=Name;
}

void FCombatVisuals::Quad(ESheet Sheet,FVector Anchor,FVector U,FVector V,float Frame,FColor Hue,
    float Alpha,float Energy,float Soft,float Left,float Top)
{
    if(Alpha<.005f || Energy<=0) return;
    FVector Center=Anchor+U*(.5-Left)+V*(.5-Top);
    FVector To=Center-Eye;
    const float Diameter=FMath::Sqrt(FMath::Max(U.SizeSquared(),V.SizeSquared()));
    const float Depth=To|Forward;
    if(Depth< -Diameter*.81f) return;
    if(FMath::Abs(To|Across)>1.52*Depth+Diameter || FMath::Abs(To|Above)>1.21*Depth+Diameter) return;
    float Pixels=Focal*Diameter/FMath::Max(Depth,1.f);
    if(Pixels<.63f) return;
    int32 Id=int32(Sheet);
    auto& Face=Current->Atlas[Id].AddDefaulted_GetRef();
    const float TileSize=CombatFilm::Canisters[Id].Size;
    FVector Origin=Anchor-U*Left-V*Top;
    Face.Point[0]=FVector3f(Origin);
    Face.Point[1]=FVector3f(Origin+U);
    Face.Point[2]=FVector3f(Origin+V);
    Face.Point[3]=FVector3f(Origin+U+V);
    Face.Color=Hue;
    Face.Color.A=FMath::Clamp(FMath::RoundToInt(255*Alpha),0,255);
    Face.Tile=FVector2f(Frame,FMath::Max(0.f,FMath::Log2(TileSize/Pixels)-.42f));
    Face.Gain=FVector2f(Energy,Soft);
    Face.Depth=Depth;
}
void FCombatVisuals::Sprite(ESheet Sheet,FVector Pos,float Width,float Height,float Angle,float Frame,FColor Hue,
    float Alpha,float Energy,float Soft,float Left,float Top)
{
    float S,C;
    FMath::SinCos(&S,&C,Angle);
    Quad(Sheet,Pos,(Across*C+Above*S)*Width,(Across*S-Above*C)*Height,Frame,Hue,Alpha,Energy,Soft,Left,Top);
}
void FCombatVisuals::Ribbon(FVector A,FVector B,float Width,float Frame,FColor Hue,float Alpha,float Energy,bool Bright)
{
    FVector Delta=B-A;
    FVector Side=(Delta^(A-Eye)).GetSafeNormal();
    if(Side.IsNearlyZero()) Side=Across;
    Quad(Bright?ESheet::Sparks:ESheet::Fleck,A,Delta,Side*Width,Frame,Hue,Alpha,Energy,0,0,.5f);
}

void FCombatVisuals::Tick()
{
    if(!Canvas || !R) return;
    if(Time==R->Time && !R->Survey) return;
    const float Dt=FMath::Clamp(R->Time-Time,0.f,.1f);
    Time=R->Time;
    Eye=R->Eye;
    Forward=R->Look.Vector();
    Across=R->Look.RotateVector(FVector::RightVector);
    Above=R->Look.RotateVector(FVector::UpVector);
    Focal=720.f/FMath::Tan(FMath::DegreesToRadians(R->View->FieldOfView*.5f));
    Cursor=0;
    Current=MakeShared<FCombatCanvas,ESPMode::ThreadSafe>();
    for(const FImpulse& Event:R->Cues) Emit(Event);
    Environment(Dt);
    Wash();
    Flocks(Dt);
    if(!R->Survey)
    {
        Collapse();
        Motors(Dt);
        Weapons(Dt);
        Screen();
        Debris(Dt);
    }
    DrawTrails(Dt);
    Plumes(Dt);
    Precipitation(Dt);
    Lights();
    for(int32 I=Cursor;I<Pool.Num();++I)
    {
        auto& Slot=Pool[I];
        if(Slot.Active) Slot.Mesh->SetVisibility(false);
        Slot.Active=false;
    }
    for(auto& Layer:Current->Atlas)
        if(Layer.Num()>1) Layer.Sort([](const FCombatQuad& A,const FCombatQuad& B){return A.Depth>B.Depth;});
    Canvas->Submit(Current);
}

void FCombatVisuals::Pulse(FVector Point,float Life,float Power,float Range)
{
    if(FVector::DistSquared(Eye,Point)<FMath::Square(Range*8+4900) && Pulses.Num()<64)
        Pulses.Add({Point,Time,Life,Power,Range});
}
void FCombatVisuals::Lights()
{
    for(int32 I=Pulses.Num()-1;I>=0;--I)
        if(Time-Pulses[I].Born>=Pulses[I].Life)
            Pulses.RemoveAtSwap(I,1,EAllowShrinking::No);
    if(Pulses.Num()>UE_ARRAY_COUNT(Lamp))
    {
        auto Importance=[&](const FLightPulse& P){
            return P.Power*(1.f-(Time-P.Born)/P.Life)*P.Range/(FVector::Distance(P.Point,Eye)+.8f*P.Range);
        };
        Pulses.Sort([&](const FLightPulse& A,const FLightPulse& B){return Importance(A)>Importance(B);});
    }
    for(int32 I=0;I<UE_ARRAY_COUNT(Lamp);++I)
    {
        auto* Light=Lamp[I];
        if(!Pulses.IsValidIndex(I))
        {
            if(Light->IsVisible()) Light->SetVisibility(false);
            continue;
        }
        const auto& P=Pulses[I];
        float Fraction=Sat((Time-P.Born)/P.Life);
        float Bright=P.Power*FMath::Square(1-Fraction);
        Light->SetWorldLocation(P.Point);
        Light->SetAttenuationRadius(P.Range);
        Light->SetIntensity(Bright*R->Sky.Radiance);
        if(!Light->IsVisible()) Light->SetVisibility(true);
    }
}
