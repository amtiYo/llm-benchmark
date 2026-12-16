#include "TideWorld.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Misc/FileHelper.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "Materials/Material.h"
#include "Materials/MaterialInterface.h"
#include "Misc/PackageName.h"
#include "HAL/IConsoleManager.h"

namespace Tide
{
void FMesh::Reserve(int32 Num)
{
    P.Reserve(Num);N.Reserve(Num);UV.Reserve(Num);A.Reserve(Num);B.Reserve(Num);
    I.Reserve(Num*6);Colors.Reserve(Num);Tangents.Reserve(Num);
}
int32 FMesh::Add(V Pos,V Normal,V2 Tex,C Tint,V2 First,V2 Second)
{
    int32 Id=P.Add(Pos*100.);
    N.Add(Normal);UV.Add(Tex);A.Add(First);B.Add(Second);Colors.Add(Tint.ToFColor(false));
    V Tangent=(V::ForwardVector-Normal*Normal.X).GetSafeNormal(1.e-6,V::RightVector);
    Tangents.Add(FProcMeshTangent(Tangent,false));
    return Id;
}
void FMesh::Submit(PMC* Out)
{
    if(I.IsEmpty()) { Out->ClearAllMeshSections(); return; }
    Out->CreateMeshSection(0,P,I,N,UV,A,B,TArray<V2>(),Colors,Tangents,false);
}

template<class U> U* FMatch::Component(bool Register)
{
    auto* New=NewObject<U>(Owner);
    New->SetMobility(EComponentMobility::Movable);
    New->SetCanEverAffectNavigation(false);
    New->SetupAttachment(Owner->GetRootComponent());
    New->SetAbsolute(true,true,true);
    New->SetWorldTransform(T::Identity);
    Owner->AddInstanceComponent(New);
    Scene.Components.Add(New);
    if(Register) New->RegisterComponent();
    return New;
}
UMaterialInterface* FMatch::Material(FName Name)
{
    if(auto** M=Scene.Surfaces.Find(Name))return *M;
    FString S=Name.ToString();
    auto* M=LoadObject<UMaterialInterface>(nullptr,*(TEXT("/Game/Surf/")+S+TEXT(".")+S));
    if(!M)M=UMaterial::GetDefaultMaterial(MD_Surface);
    Scene.Surfaces.Add(Name,M);
    Owner->Resources.AddUnique(M);
    return M;
}
MID* FMatch::Dynamic(FName Name)
{
    auto* M=MID::Create(Material(Name),Owner);
    Owner->Resources.AddUnique(M);
    return M;
}
UStaticMesh* FMatch::Mesh(FName Name)
{
    if(auto** M=Scene.Models.Find(Name))return *M;
    if(Scene.Missing.Contains(Name))return nullptr;
    FString S=Name.ToString();
    auto* M=LoadObject<UStaticMesh>(nullptr,*(TEXT("/Game/Forms/")+S+TEXT(".")+S),nullptr,LOAD_NoWarn);
    if(!M)
    {
        UE_LOG(LogTemp,Warning,TEXT("RIPTIDE missing form %s"),*S);
        Scene.Missing.Add(Name);
        return nullptr;
    }
    Scene.Models.Add(Name,M);
    Owner->Resources.AddUnique(M);
    return M;
}
PMC* FMatch::Surface(UMaterialInterface* M,bool Shadow)
{
    PMC* New=Component<PMC>(false);
    New->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    New->SetCastShadow(Shadow);
    New->bUseAsyncCooking=false;
    New->SetGenerateOverlapEvents(false);
    New->SetMaterial(0,M);
    New->RegisterComponent();
    return New;
}
ISM* FMatch::Batch(FName Name,bool Mobile)
{
    auto& Bank=Mobile?Scene.Actors:Scene.Permanent;
    if(auto** I=Bank.Find(Name))return *I;
    const FString Requested=Name.ToString();
    const bool Hidden=Requested.StartsWith(TEXT("shade_"));
    UStaticMesh* M=Mesh(Hidden?FName(*Requested.RightChop(6)):Name);
    if(!M)return nullptr;
    const bool Tree=!Mobile&&Requested.StartsWith(TEXT("leaf_"))&&!Requested.StartsWith(TEXT("leaf_grass"))&&
        !Requested.StartsWith(TEXT("leaf_coastdune"))&&!Requested.StartsWith(TEXT("leaf_shrub"));
    ISM* New=Component<ISM>(false);
    New->SetStaticMesh(M);
    New->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    New->SetGenerateOverlapEvents(false);
    FString Key=Name.ToString();
    if(Key.StartsWith(TEXT("leaf_")))New->SetMaterial(0,Scene.Wind);
    if(Key==TEXT("fleet_skyline_glass"))New->SetMaterial(0,Scene.Glass);
    if(Key.StartsWith(TEXT("fleet_vfx_"))) New->SetMaterial(0,Material(TEXT("M_Arc")));
    if(Key.StartsWith(TEXT("wild_crag"))) New->SetMaterial(0,Material(TEXT("M_Basalt")));
    if(Hidden)
    {
        New->SetCastHiddenShadow(true);
        New->SetHiddenInGame(true);
    }
    bool Small=Key.StartsWith(TEXT("leaf_grass"))||Key.StartsWith(TEXT("leaf_sprig"))||Key.StartsWith(TEXT("wild_shingle"))
        ||Key.StartsWith(TEXT("leaf_coastdune"))||Key==TEXT("town_litter")||Key==TEXT("town_fronds");
    bool First=Key.StartsWith(TEXT("suit_"))&&!Key.EndsWith(TEXT("_world"))&&!Key.StartsWith(TEXT("suit_runner_"))&&!Key.StartsWith(TEXT("suit_far"))&&!Key.Contains(TEXT("chute"))&&Key!=TEXT("suit_canopy")&&Key!=TEXT("suit_medical")&&Key!=TEXT("suit_armor")&&Key!=TEXT("suit_power");
    bool Shadow=Key!=TEXT("fleet_skyline_glass")&&!Small&&!Key.Contains(TEXT("vfx_"))&&!First;
    New->SetCastShadow(Shadow);
    if(Small) New->SetCullDistances(4900,7400);
    if(Tree)
    {
        int32 Force=0;
        if(FParse::Value(FCommandLine::Get(),TEXT("TideForestLOD="),Force)&&Force>0)New->SetForcedLodModel(Force);
    }
    if(Key.StartsWith(TEXT("town_dress_"))){New->SetCastShadow(false);New->SetCullDistances(2400,3050);}
    if(Key.StartsWith(TEXT("wild_coastwood")))New->SetCullDistances(9100,14500);
    if(Key.StartsWith(TEXT("leaf_shrub"))||Key==TEXT("town_thicket")||Key==TEXT("town_vines")) New->SetCullDistances(11500,17500);
    if(Key.StartsWith(TEXT("suit_"))&&Key.EndsWith(TEXT("_world"))) New->SetCullDistances(17000,20000);
    New->RegisterComponent();
    Bank.Add(Name,New);
    return New;
}
FSlot FMatch::Place(FName Name,T In)
{
    if(SkipDraw)return {Name,-1};
    int32 Id=Scene.InstanceData.FindOrAdd(Name).Add(Cm(In));
    if(Scene.Ready)if(ISM* I=Batch(Name,false)) I->AddInstance(Cm(In),false);
    return FSlot{Name,Id};
}
void FMatch::Erase(const FSlot& Slot)
{
    if(SkipDraw||Slot.Index<0)return;
    T Hidden(FQuat::Identity,V(0,0,-100000),V(.001));
    if(TArray<T>* A=Scene.InstanceData.Find(Slot.Key))
    {
        if(A->IsValidIndex(Slot.Index))(*A)[Slot.Index]=Hidden;
    }
    if(ISM** I=Scene.Permanent.Find(Slot.Key))(*I)->UpdateInstanceTransform(Slot.Index,Hidden,false,true,true);
}
void FMatch::SubmitWorld()
{
    Scene.Ready=true;
    for(auto& Pair:Scene.InstanceData)
    {
        if(ISM* I=Batch(Pair.Key,false)) I->AddInstances(Pair.Value,false,false,false);
    }
}
void FMatch::Show(FName Name,T In)
{
    Scene.Frames.FindOrAdd(Name).Add(Cm(In));
}
void FMatch::Flush()
{
    for(auto& Pair:Scene.Frames)
    {
        if(ISM* I=Batch(Pair.Key,true))
        {
            auto& Trans=Pair.Value;
            int32 Num=I->GetInstanceCount();
            if(Trans.Num()==0)
            {
                if(Num>0) I->ClearInstances();
            }
            else if(Num!=Trans.Num())
            {
                I->ClearInstances();
                I->AddInstances(Trans,false,false,false);
            }
            else I->BatchUpdateInstancesTransforms(0,Trans,false,true,true);
        }
        Pair.Value.Reset();
    }
}

void FMatch::ApplyDetail()
{
    const bool Detailed=Options.Detail!=0;
    const bool Contact=!FParse::Param(FCommandLine::Get(),TEXT("TideNoContact"))&&
        (Detailed||FParse::Param(FCommandLine::Get(),TEXT("TideContact")));
    if(auto* Cv=IConsoleManager::Get().FindConsoleVariable(TEXT("r.ContactShadows")))
        Cv->Set(Contact?1:0,ECVF_SetByCode);
    Scene.Sun->SetDynamicShadowDistanceMovableLight(!Detailed?4300:Options.Detail==1?9100:14600);
    Scene.Sun->SetDynamicShadowCascades(Detailed?2:1);
    Scene.GrassOrigin=V(9000.,0.,0.);

    Scene.Refraction=!FParse::Param(FCommandLine::Get(),TEXT("TideOpaque"))&&
        (Detailed||FParse::Param(FCommandLine::Get(),TEXT("TideRefraction")));
    MID* Water=Scene.Refraction?Scene.FullWater:Scene.CalmWater;
    if(Water!=Scene.Ocean)
    {
        // Preserve the live wave texture, coastline and cloud lighting across preset changes.
        Water->CopyParameterOverrides(Scene.Ocean);
        Water->SetScalarParameterValue(TEXT("S_Optics"),Scene.Refraction?1.f:0.f);
        Scene.Sea->SetMaterial(0,Water);
        Scene.Ocean=Water;
    }
}

void FMatch::CreateScene()
{
    if(auto* Cv=IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenPercentage"))) Cv->Set(float(Options.Scale),ECVF_SetByCode);
    // UE's static mesh loader primes render data and component PSOs on the
    // first reference. Load the complete small form library during boarding
    // so the first charge, cliff landing and vehicle switch do not block play.
    TArray<FString> Forms;
    if(FFileHelper::LoadFileToStringArray(Forms,*(FPaths::ProjectContentDir()/TEXT("Raw/forms.txt"))))
    {
        for(const FString& Name:Forms)if(!Name.IsEmpty())Mesh(FName(*Name));
    }
    V SunVec=Scene.SunDirection;
    Scene.Heavens=Dynamic(TEXT("M_Heavens"));
    Scene.FullWater=Dynamic(TEXT("M_Tidal"));
    Scene.CalmWater=Dynamic(TEXT("M_Lagoon"));
    Scene.Ocean=Scene.FullWater;
    Scene.Ocean->SetScalarParameterValue(TEXT("S_Optics"),1.f);
    Scene.Wind=Dynamic(TEXT("M_Canopy"));
    Scene.Vapor=Dynamic(TEXT("M_Mist"));
    Scene.Glass=Dynamic(TEXT("M_Glass"));
    Scene.Ring=Dynamic(TEXT("M_Storm"));
    const bool Amber=Scene.Weather==1;
    const bool ClearDay=Scene.Weather==2;
    const TCHAR* SkyName=Amber?TEXT("T_CloudsAmber"):ClearDay?TEXT("T_CloudsBright"):TEXT("T_Clouds");
    FString SkyPath=FString::Printf(TEXT("/Game/Surf/%s.%s"),SkyName,SkyName);
    UTexture2D* Cloud=LoadObject<UTexture2D>(nullptr,*SkyPath);
    C Profile=Amber?C(.637207,.143555,1.):ClearDay?C(.594971,.532227,0.):C(.600342,.478516,0.);
    for(auto* M:{Scene.Heavens,Scene.Ocean,Scene.Glass})
    {
        M->SetVectorParameterValue(TEXT("V_Sun"),C(SunVec.X,SunVec.Y,SunVec.Z));
        M->SetVectorParameterValue(TEXT("V_Exposure"),Profile);
        if(Cloud)M->SetTextureParameterValue(TEXT("T_Clouds"),Cloud);
    }
    UE_LOG(LogTemp,Display,TEXT("RIPTIDE sky %d / %s / %.1f deg"),Scene.Weather,SkyName,SunVec.Rotation().Pitch);
    Scene.SkyShell=Surface(Scene.Heavens);
    FMesh Dome;
    for(int y=0;y<=16;++y)
    {
        for(int x=0;x<=48;++x)
        {
            V D=R(-90+180.*y/16.,360.*x/48.,0).Vector();
            int I=Dome.Add(D*18500.,-D);
            if(x&&y)Dome.Quad(I-50,I-1,I,I-49);
        }
    }
    Dome.Submit(Scene.SkyShell);
    Scene.SkyShell->SetBoundsScale(1.2);
    Scene.Sea=Surface(Scene.Ocean);
    Scene.Wall=Surface(Scene.Ring);
    FMesh Curtain;
    for(int i=0;i<=192;++i)
    {
        V D=Dir(360.*i/192.);
        int A=Curtain.Add(D-Z(152),-D,V2(double(i)/192.,0));
        Curtain.Add(D+Z(692),-D,V2(double(i)/192.,1.));
        if(i>0) Curtain.Quad(A-2,A-1,A+1,A);
    }
    Curtain.Submit(Scene.Wall);
    Scene.Wall->SetWorldScale3D(V(1270.,1270.,1.));
    Scene.Glints=Surface(Material(TEXT("M_Arc")));
    Scene.Mist=Surface(Scene.Vapor);
    Scene.Plume=Surface(Scene.Vapor);
    Scene.Shadows=Surface(Material(TEXT("M_Shade")));
    Scene.Land=Dynamic(TEXT("M_Island"));
    C Strip(9000.,9000.,0.);
    for(const auto& Site:Sites)if(Site.Type==5)
        Strip=C(Site.Pos.X,Site.Pos.Y,FMath::DegreesToRadians(Site.Direction));
    Scene.Land->SetVectorParameterValue(TEXT("V_Runway"),Strip);
    Scene.Lines=Surface(Material(TEXT("M_Beacon")));
    auto* Sun=Component<UDirectionalLightComponent>(false);
    Scene.Sun=Sun;
    Sun->SetWorldRotation((-SunVec).Rotation());
    Sun->SetIntensity(5.1f);
    Sun->SetLightColor(C(1.f,.887f,.723f));
    Sun->SetCastShadows(true);
    Sun->SetLightSourceAngle(1.8);
    Sun->SetShadowBias(.46);
    Sun->SetShadowSlopeBias(.46);
    Sun->ContactShadowLength=.044f;
    Sun->ContactShadowLengthInWS=false;
    Sun->ContactShadowCastingIntensity=.78f;
    Sun->ContactShadowNonCastingIntensity=.35f;
    ApplyDetail();
    Sun->RegisterComponent();
    auto* Fog=Component<UExponentialHeightFogComponent>();
    Scene.Fog=Fog;
    Fog->SetFogDensity(.0062);
    Fog->SetFogHeightFalloff(.057);
    Fog->SetFogInscatteringColor(C(.42,.61,.785));
    Fog->SetDirectionalInscatteringColor(Amber?C(.587,.322,.127):C(.38,.31,.225));
    Fog->SetDirectionalInscatteringExponent(5.);
    Fog->SetStartDistance(1800);
    Fog->SetFogCutoffDistance(1450000);
    Fog->SetFogMaxOpacity(.985);
    auto* Sky=Component<USkyLightComponent>(false);
    Scene.Sky=Sky;
    Sky->SetIntensity(.91);
    Sky->SetLightColor(Amber?C(.744,.833,1.):C(.81,.928,1.));
    Sky->SkyDistanceThreshold=800000;
    Sky->LowerHemisphereColor=C(.142,.153,.149);
    Sky->SetCastShadows(false);
    Sky->RegisterComponent();
    Sky->RecaptureSky();
    for(int i=0;i<8;i++)
    {
        auto* Lamp=Component<UPointLightComponent>(false);
        Lamp->SetIntensityUnits(ELightUnits::Candelas);
        Lamp->SetIntensity(0.0);
        Lamp->SetCastShadows(false);
        Lamp->SetSourceRadius(24.);
        Lamp->SetAttenuationRadius(600.);
        Lamp->RegisterComponent();
        Scene.Lamps.Add(Lamp);
    }
}
void FMatch::Render()
{
    RefreshShades();
    UpdateWater();
    // Render time and simulation time share the same photo shutter.
    for(MID* M:{Scene.Land,Scene.Wind,Scene.Vapor,Scene.Ring,Scene.Heavens,Scene.Rim})
        if(M)M->SetScalarParameterValue(TEXT("S_Tide"),Real);
    Scene.Land->SetVectorParameterValue(TEXT("V_Eye"),C(Look.P.X,Look.P.Y,Look.P.Z,Options.Detail==0?43.f:Options.Detail==1?91.f:146.f));
    Scene.Land->SetScalarParameterValue(TEXT("S_Reach"),Options.Detail==0?43.f:Options.Detail==1?91.f:146.f);
    Scene.Ring->SetScalarParameterValue(TEXT("S_Band"),Step(420.,110.,FMath::Abs(V::Dist2D(Center,Look.P)-Radius)));
    Scene.Wall->SetWorldLocation(Center*100.);
    Scene.Wall->SetWorldScale3D(V(FMath::Max(.2,Radius),FMath::Max(.2,Radius),1.));
    Scene.Wall->SetVisibility(Time>17.&&Radius>1.&&Look.P.Z>=.01);
    Scene.Ring->SetScalarParameterValue(TEXT("S_Pulse"),Lightning);
    Scene.Ring->SetScalarParameterValue(TEXT("S_Close"),Sat(1.-FMath::Abs(V::Dist2D(Center,Look.P)-Radius)/21.));
    double Edge=Radius-V::Dist2D(Center,Look.P);
    Scene.Rain=Step(52.,94.,Time)*Sat(Step(125.,-39.,Edge)*.93+.26*Step(195.,342.,Time));
    Scene.Squall=Sat(Step(26.,346.,Time)*.58+Scene.Rain*.42);
    Scene.Squall=FMath::Max(Scene.Squall,Spout.Haze);
    if(Spout.Active)
    {
        double NearGale=Spout.Strength*Step(286.,15.,V::Dist2D(Spout.At,Look.P));
        Scene.Rain=FMath::Max(Scene.Rain,NearGale*.762);
        Scene.Squall=FMath::Max(Scene.Squall,Spout.Haze+NearGale*.31);
    }
    V TopCloud=Spout.At+Spout.Shear+Z(394.)-Look.P;
    Scene.Heavens->SetVectorParameterValue(TEXT("V_Anvil"),C(TopCloud.X,TopCloud.Y,TopCloud.Z));
    Scene.Heavens->SetScalarParameterValue(TEXT("S_Gale"),FMath::Max(Spout.Strength,Spout.Haze*1.64));
    if(Helios.Valid())
    {
        Scene.Ocean->SetVectorParameterValue(TEXT("V_Hull"),C(Helios.At.X,Helios.At.Y,FMath::DegreesToRadians(Helios.Bearing)));
        Scene.Ocean->SetVectorParameterValue(TEXT("V_Wash"),C(Helios.Turn,Helios.Distance,Helios.End()-Time));
    }
    else Scene.Ocean->SetVectorParameterValue(TEXT("V_Wash"),C(.0,.0,.0));
    Scene.Ocean->SetVectorParameterValue(TEXT("V_Gale"),C(Spout.At.X,Spout.At.Y,Spout.Strength));
    CloudColumn();
    Scene.Heavens->SetScalarParameterValue(TEXT("S_Haze"),Scene.Squall);
    Scene.Heavens->SetScalarParameterValue(TEXT("S_Pulse"),FMath::Max(Lightning,Spout.Flash));
    Scene.Ocean->SetScalarParameterValue(TEXT("S_Haze"),Scene.Squall);
    Scene.Glass->SetScalarParameterValue(TEXT("S_Haze"),Scene.Squall);
    Scene.Land->SetScalarParameterValue(TEXT("S_Wet"),Scene.Rain);
    if(Scene.Rim)Scene.Rim->SetScalarParameterValue(TEXT("S_Haze"),Scene.Squall);
    double Light=Scene.Squall-FMath::Max(Lightning,Spout.Flash)*.54;
    double Depth=Step(.08,-.29,Look.P.Z);
    Scene.Heavens->SetScalarParameterValue(TEXT("S_Below"),Depth);
    if(FMath::Abs(Light-Scene.LightSample)>.017||FMath::Abs(Depth-Scene.WaterSample)>.012)
    {
        Scene.LightSample=Light;Scene.WaterSample=Depth;
        bool Amber=Scene.Weather==1;
        double Power=Amber?6.24:Scene.Weather==2?4.7:5.1;
        C Direct=Amber?C(1.,.627,.344):Scene.Weather==2?C(.941,.96,.98):C(1.,.887,.723);
        Scene.Sun->SetIntensity(Power*FMath::Max(.16,1.-.736*Light));
        Scene.Sky->SetIntensity((Amber?1.06:.91)*(1.-.22*Light));
        Scene.Sun->SetLightColor(FMath::Lerp(Direct,C(.795,.865,.991),float(Scene.Squall)));
        Scene.Fog->SetFogDensity(Mix((Amber?.00795:.0062)+.004*Scene.Squall+.006*Scene.Rain,.816,Depth));
        Scene.Fog->SetStartDistance(Mix(1800.,52.,Depth));
        Scene.Fog->SetFogCutoffDistance(Depth>.01?0.:1450000.);
        Scene.Fog->SetDirectionalInscatteringColor(FMath::Lerp(Amber?C(.587,.322,.127):C(.38,.31,.225),C(.006,.026,.037),float(Depth)));
        C FogTint=FMath::Lerp(Amber?C(.68,.492,.421):C(.42,.61,.785),C(.314,.402,.585),float(Scene.Squall));
        Scene.Fog->SetFogInscatteringColor(FMath::Lerp(FogTint,C(.008,.181,.22),float(Depth))*(1.-.48*Light));
    }
    StreamGrove();DrawFalls();DrawBirds();DrawOceanLife();DrawFleet();DrawWrecks();DrawTransit();DrawPeople();DrawPickups();DrawDiscs();DrawFX();Flush();
}
void FMatch::ClearScene()
{
    for(auto* Comp:Scene.Components)if(IsValid(Comp)) Comp->DestroyComponent();
    Scene={};
    Chart=nullptr;
    Atlas=nullptr;
    Owner->Resources.RemoveAll([](const TObjectPtr<UObject>& O){return O&&(O->IsA<UMaterialInstanceDynamic>()||O->IsA<UTexture2D>());});
}
}
