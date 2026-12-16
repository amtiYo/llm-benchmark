#include "TideWorld.h"
#include "Tuning.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace Tide
{
namespace
{
struct FWreckContact
{
    double Level=0.,Pitch=0.,Roll=0.;
};
// Fit two slopes across the lower hull and place it against the highest
// contacts. This prevents a vehicle from balancing on its central pivot in
// midair when a blast has removed the several metres of road beneath it.
FWreckContact WreckContact(const FMatch& M,const FWreckage& W,double Ceiling)
{
    FWreckContact Contact;
    double Middle=M.Floor(W.P,Ceiling,W.Radius*.59);
    Contact.Level=Middle;
    if(!W.Body||W.P.Z>Middle+FMath::Max(7.,-W.Velocity.Z*.56))return Contact;
    constexpr double Length[]={1.57,2.38,2.34,.73};
    constexpr double Width[]={.82,.83,2.89,.29};
    const double L=Length[W.Kind],B=Width[W.Kind];
    V F=Dir(W.Angle.Yaw),S=Side(F);
    auto Sample=[&](double X,double Y)
    {
        V P=W.P+F*(X*L)+S*(Y*B);
        double H=M.Floor(P,Ceiling,.113);
        return FMath::Clamp(H,Middle-3.1,Middle+2.56);
    };
    double Left=Sample(0,-1),Right=Sample(0,1),Back=Sample(-1,0),Front=Sample(1,0);
    static constexpr double Limit=.472;
    double DX=FMath::Clamp((Front-Back)/(2.*L),-Limit,Limit);
    double DY=FMath::Clamp((Right-Left)/(2.*B),-Limit,Limit);
    Contact.Pitch=FMath::RadiansToDegrees(FMath::Atan(DX));
    Contact.Roll=-FMath::RadiansToDegrees(FMath::Atan(DY));
    double SideH=FMath::Max(Left+DY*B,Right-DY*B);
    double EndH=FMath::Max(Back+DX*L,Front-DX*L);
    double High=FMath::Max(SideH,EndH);
    double Mean=(Left+Right+Back+Front)*.25;
    Contact.Level=FMath::Max(Middle,Mix(Mean,High,.79)-.031);
    return Contact;
}
}
bool FMatch::ReadScars()
{
    if(!Scars[4].Shell.IsEmpty())return true;
    TSharedPtr<FJsonObject> Root;
    FString Data;
    if(!FFileHelper::LoadFileToString(Data,*(FPaths::ProjectContentDir()/TEXT("Raw/fleet_scar.json")))||
       !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Data),Root))return false;
    auto Vec=[](const TArray<TSharedPtr<FJsonValue>>& Array,int I=0)
    {
        return V(Array[I]->AsNumber(),Array[I+1]->AsNumber(),Array[I+2]->AsNumber());
    };
    constexpr const TCHAR* Keys[]={TEXT("fleet_scar_rover"),TEXT("fleet_scar_boat"),TEXT("fleet_scar_vtol"),TEXT("fleet_scar_dart"),TEXT("fleet_ray_scar")};
    TSharedPtr<FJsonObject> RayData;
    if(!FFileHelper::LoadFileToString(Data,*(FPaths::ProjectContentDir()/TEXT("Raw/fleet_ray.json")))||
       !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Data),RayData))return false;
    Root->Values.Append(RayData->Values);
    for(auto Key:Keys)if(!Root->HasField(Key))return false;
    for(int I=0;I<5;++I)
    {
        auto Desc=Root->GetObjectField(Keys[I]);
        FImpactSpec& Spec=Scars[I];
        Spec.Shell=Keys[I];Spec.Heat=Vec(Desc->GetArrayField(TEXT("heat")));
        Spec.Waterline=Desc->GetNumberField(TEXT("waterline"));
        for(const auto& P:Desc->GetArrayField(TEXT("debris")))
        {
            auto Block=P->AsObject();
            FPanelSpec Panel;
            Panel.Mesh=FName(*Block->GetStringField(TEXT("mesh")));
            Panel.Socket=Vec(Block->GetArrayField(TEXT("origin")));
            Panel.Rest=Block->GetNumberField(TEXT("rest"));
            Panel.Radius=Block->GetNumberField(TEXT("radius"));
            Spec.Panels.Add(Panel);
        }
        auto& Blueprint=Prefabs.Add(Spec.Shell);
        Blueprint.Size=Vec(Desc->GetArrayField(TEXT("size")));
        auto& Model=Blueprint.Models.AddDefaulted_GetRef();
        Model.Kind=EPart::Prop;Model.Model=FName(Keys[I]);
        for(const auto& P:Desc->GetArrayField(TEXT("boxes")))
        {
            const auto& Box=P->AsArray();
            Model.Boxes.Add({Vec(Box),Vec(Box,3)*.5,Dir(Box[6]->AsNumber()),-1});
        }
    }
    return true;
}

void FMatch::BeginWreck(int32 Index)
{
    const auto& Unit=Rides[Index];
    int Kind=int(Unit.Kind);
    const auto& Spec=Scars[Kind];
    if(Spec.Shell.IsEmpty())return;
    T Base(R(Unit.Pitch,Unit.Yaw,Unit.Roll),Unit.P);
    FRandomStream Toss(NoiseBits(Seed+Index*401u));
    auto Random=[&](double A,double B){return Mix(A,B,Toss.FRand());};
    V Speed=Unit.Vel;
    bool Airborne=Unit.P.Z-FMath::Max(0.,Floor(Unit.P,Unit.P.Z+.77))>3.76;
    bool Boat=Unit.Kind==EVehicle::Boat||Unit.Kind==EVehicle::Ray;
    bool Light=Unit.Kind==EVehicle::Bike;
    auto& Shell=Debris.AddDefaulted_GetRef();
    Shell.Mesh=FName(*Spec.Shell);Shell.Body=true;Shell.Kind=Kind;Shell.Waterline=Spec.Waterline;
    Shell.P=Unit.P+Z(Boat?.0:.07);
    Shell.Velocity=Speed*(Airborne?.82:.61)+Z(Boat?1.66:Light?4.1:2.8);
    Shell.Angle=Base.Rotator();
    Shell.Spin=R(Random(-21.,13.),Random(-28.,28.),Random(-22.,22.))*(Airborne?3.2:1.);
    Shell.Radius=Light?.41:Boat?1.17:Unit.Kind==EVehicle::Rover?.96:1.6;
    Shell.Rest=0.;
    if(SkipDraw)return;
    for(const auto& Panel:Spec.Panels)
    {
        auto& Part=Debris.AddDefaulted_GetRef();
        Part.Mesh=Panel.Mesh;Part.Kind=Kind;
        Part.P=Base.TransformPosition(Panel.Socket);
        Part.Angle=Base.Rotator();
        Part.Radius=Panel.Radius;Part.Rest=Panel.Rest;
        V Away=Flat(Part.P-Unit.P).GetSafeNormal(1.e-6,Side(Dir(Unit.Yaw)));
        Part.Velocity=Speed*.71+Away*Random(2.8,5.2)+Dir(Random(-180.,180.))*Random(1.63,3.8)+Z(Random(5.3,9.3));
        Part.Spin=R(Random(-381.,491.),Random(-234.,274.),Random(-487.,536.));
    }
}

void FMatch::UpdateDebris()
{
    for(int I=Debris.Num()-1;I>=0;--I)
    {
        auto& W=Debris[I];
        const auto& Spec=Scars[W.Kind];
        W.Age+=Dt;
        W.Elapsed+=Dt;
        if((!W.Body&&W.Age>9.)||W.P.Z< -47.||FMath::Max(FMath::Abs(W.P.X),FMath::Abs(W.P.Y))>1260.)
        {
            Debris.RemoveAtSwap(I,EAllowShrinking::No);continue;
        }
        if(W.Support>=0&&!Parts[W.Support].Active)
        {
            Burst(W.P+Z(.41),RGB(0x877672),4,1.27);
            Debris.RemoveAtSwap(I,EAllowShrinking::No);continue;
        }
        if(W.Grounded)
        {
            // Losing the floor or cutting another crater also drops the wreck.
            if(W.Elapsed<.22)continue;
            W.Elapsed=0.;
            if(W.Support>=0)Parts[W.Support].Active=false;
            auto Below=WreckContact(*this,W,W.P.Z+.77);
            if(W.P.Z-Below.Level-W.Rest<.33)
            {
                if(W.Support>=0)Parts[W.Support].Active=true;
                continue;
            }
            W.Support=-1;W.Grounded=false;
        }
        if(W.Splash)
        {
            double U=W.Age-W.FloatTime;
            double DriftScale=FMath::Exp(-1.3*Dt);
            W.Velocity.X*=DriftScale;W.Velocity.Y*=DriftScale;
            const bool Float=W.Body&&(W.Kind==int(EVehicle::Boat)||W.Kind==int(EVehicle::Ray));
            if(Float&&U<6.32)
            {
                double Bob=Waves(W.P);
                W.P.Z=Bob-W.Waterline-.05-.84*Step(1.7,6.32,U)+.23*FMath::Sin(U*5.73)*FMath::Exp(-U*1.41);
                W.Angle.Pitch=Damp(W.Angle.Pitch,-1.+Step(1.9,6.32,U)*14.,2.,Dt);
                W.Angle.Roll=Damp(W.Angle.Roll,4.21+Step(2.,6.32,U)*13.2,2.,Dt);
                W.Angle.Yaw+=W.Spin.Yaw*Dt*FMath::Exp(-U*.88);
                W.Velocity.Z=-.18;
            }
            else
            {
                W.Velocity.Z=Damp(W.Velocity.Z,-2.14,1.43,Dt);
                W.P.Z+=W.Velocity.Z*Dt;
                W.Angle+=W.Spin*(Dt*.117);
            }
            W.P+=Flat(W.Velocity)*Dt;
            if(U>(Float?18.:10.)||W.P.Z<Height(W.P)-1.12)
                Debris.RemoveAtSwap(I,EAllowShrinking::No);
            continue;
        }
        V Old=W.P;
        W.Velocity.Z-=16.*Dt;
        W.P.Z+=W.Velocity.Z*Dt;
        V Drift0=Flat(W.Velocity)*Dt;
        bool Hit=Sweep(W.P,Drift0,FMath::Clamp(W.Radius*.59,.1,1.03),W.Body?1.13:.46,.37);
        if(Hit)
        {
            V Exact=Old+Drift0;
            V Away=(W.P-Exact).GetSafeNormal2D();
            double In=W.Velocity|Away;
            if(In<-.05)W.Velocity-=Away*In*1.38;
            W.Velocity.X*=.79;W.Velocity.Y*=.79;
            W.Spin*=.74;
        }
        W.Angle=(W.Angle+W.Spin*Dt).GetNormalized();
        const auto Contact=WreckContact(*this,W,Old.Z+.72);
        double Under=Contact.Level;
        if(W.P.Z<=.05&&Under<-.45&&W.Velocity.Z<.0)
        {
            W.Splash=true;W.FloatTime=W.Age;W.Velocity*=.42;
            Burst(W.P,RGB(0x9de7ef),5,W.Body?2.54:.67);
            Sound(TEXT("splash"),W.P,W.Body?1.2:.49,W.Body?.78:1.21);
            continue;
        }
        double Base=Under+W.Rest;
        if(W.Velocity.Z<.0&&W.P.Z-Base<FMath::Max(.87,-W.Velocity.Z*.34))
        {
            double K=Dt*(W.Body?14.:9.);
            W.Angle.Pitch=FMath::Lerp(W.Angle.Pitch,Contact.Pitch,Sat(K));
            W.Angle.Roll=FMath::Lerp(W.Angle.Roll,Contact.Roll,Sat(K));
        }
        if(W.P.Z>Base||W.Velocity.Z>0.)continue;
        double Speed=-W.Velocity.Z;
        W.P.Z=Base+.007;
        if(Speed>2.7&&W.Elapsed>.106)
        {
            W.Elapsed=.0;
            Sound(TEXT("crash"),W.P,W.Body?.87:.42,W.Body?.85:1.32);
            Burst(W.P+Z(.23),RGB(0xe4ccaa),W.Body?4:1,W.Body?1.43:.41);
        }
        W.Velocity.Z=Speed*(W.Body?.14:.29);
        double Slow=W.Body?.53:.69;
        W.Velocity.X*=Slow;W.Velocity.Y*=Slow;W.Spin*=.54;
        if(W.Velocity.Z>.97||W.Velocity.Size2D()>1.06)continue;
        W.Velocity=V::ZeroVector;W.Grounded=true;
        W.Angle.Roll=Contact.Roll;W.Angle.Pitch=Contact.Pitch;
        if(!W.Body)continue;
        auto& Model=Prefabs.FindChecked(Spec.Shell).Models[0];
        V Heading=Dir(W.Angle.Yaw);
        // Give the settled chassis real cover in the same grid as a standing wall.
        W.Support=Parts.AddDefaulted();
        auto& Cover=Parts[W.Support];
        Cover.Pos=W.P;Cover.Kind=EPart::Prop;Cover.HP=MaxHull(EVehicle(W.Kind))*.69;
        for(const auto& Box:Model.Boxes)
        {
            // Gameplay boxes have level tops. Follow the actual centre of each
            // section, including the two outboard fan rings and the tail.
            V C0=W.P+W.Angle.RotateVector(Box.Center);
            V Ext=Box.Ext;
            Ext.Z+=FMath::Min(.121,.34*Ext.Size2D()*FMath::DegreesToRadians(
                FMath::Abs(Contact.Roll)+FMath::Abs(Contact.Pitch)));
            AddShape({C0,Ext,Rot(Box.Axis,Heading),W.Support},W.Support);
        }
        // The hull is non-solid in flight. Once it touches down, resolve
        // a pilot beneath it against ALL its panels in one operation.
        for(auto& Pilot:Agents)
        {
            if(Pilot.State!=EState::Ground||Pilot.Vehicle>=0||Pilot.Tram>=0||
                V::DistSquared(Pilot.P,W.P)>8.5*8.5)continue;
            V Point=Pilot.P;
            if(!Sweep(Point,V::ZeroVector,.354,1.79,Pilot.Wet?.67:.44))continue;
            Point.Z=FMath::Max(Point.Z,Floor(Point,Point.Z+.46,.32));
            Pilot.P=Point;Pilot.Route.Reset();Pilot.PathAt=0.;
        }
        UncoverItems(W.Support);
        SettleLoot(W.P,5.51);
    }
}
void FMatch::DrawWrecks()
{
    for(const auto& W:Debris)
    {
        if(V::DistSquared(Look.P,W.P)>(W.Body?602.*602.:186.*186.))continue;
        double Shrink=W.Body?1.:Step(9.,8.48,W.Age);
        if(Shrink>.003)Show(W.Mesh,T(W.Angle,W.P,V(Shrink)));
    }
}
}
