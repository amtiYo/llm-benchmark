#include "Raid.h"
#include "../../Art/People/ManPose.inl"
#include "Components/SkyLightComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/TextureCube.h"
#include "Engine/World.h"
#include "Materials/Material.h"

UStaticMesh* FRaid::Model(const FString& Name)
{
    return Asset<UStaticMesh>(Name.StartsWith(TEXT("/"))?Name:TEXT("/Game/Art/SM_")+Name);
}
UTexture2D* FRaid::Image(const FString& Name)
{
    return Asset<UTexture2D>(TEXT("/Game/Art/T_")+Name);
}
UMaterialInstanceDynamic* FRaid::Surface(const FString& Base,const FString& Key)
{
    FString Id=Base+TEXT(":")+Key;
    if(UMaterialInstanceDynamic** Found=Finishes.Find(Id)) return *Found;
    UMaterialInterface* Parent=Asset<UMaterialInterface>(TEXT("/Game/Materials/M_")+Base);
    auto* SurfaceMat=Keep(UMaterialInstanceDynamic::Create(Parent,Pawn));
    Finishes.Add(Id,SurfaceMat);
    return SurfaceMat;
}
UMaterialInstanceDynamic* FRaid::Equipment(const FString& Atlas)
{
    const FString Base=TEXT("Equipment");
    if(UMaterialInstanceDynamic** Found=Finishes.Find(Base+TEXT(":")+Atlas)) return *Found;
    auto* Finish=Surface(Base,Atlas);
    if(!Atlas.IsEmpty()) Finish->SetTextureParameterValue(TEXT("Markings"),Image(Atlas));
    Finish->SetScalarParameterValue(TEXT("GlowPower"),Sky.Radiance*1.35*Sky.Practical());
    return Finish;
}
UMaterialInstanceDynamic* FRaid::Masonry(const FString& Face)
{
    const FString Base=TEXT("Masonry");
    if(UMaterialInstanceDynamic** Found=Finishes.Find(Base+TEXT(":")+Face)) return *Found;
    auto* Finish=Surface(Base,Face);
    Finish->SetTextureParameterValue(TEXT("Face"),Image(Face));
    Finish->SetTextureParameterValue(TEXT("Packed"),Image(Face+TEXT("_P")));
    return Finish;
}
void FRaid::Configure(UPrimitiveComponent* Mesh,bool Shadow)
{
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->SetGenerateOverlapEvents(false);
    Mesh->SetCanEverAffectNavigation(false);
    Mesh->SetCastShadow(Shadow);
    Mesh->SetReceivesDecals(false);
}
UStaticMeshComponent* FRaid::Prop(const FString& Name,UMaterialInterface* Material,const FTransform& Transform,USceneComponent* Parent,bool Shadow,bool Weapon)
{
    auto* Part=MakePart<UStaticMeshComponent>(Parent);
    Configure(Part,Shadow&&!Weapon);
    Part->SetStaticMesh(Model(Name));
    if(Material) Part->SetMaterial(0,Material);
    if(Weapon)
    {
        Part->SetFirstPersonPrimitiveType(EFirstPersonPrimitiveType::FirstPerson);
        Part->SetBoundsScale(2.f);
    }
    Part->SetRelativeTransform(Transform);
    Part->RegisterComponent();
    return Part;
}
UPointLightComponent* FRaid::Light(USceneComponent* Parent,FVector Loc,FLinearColor Hue,float Range,float Power)
{
    auto* Lamp=MakePart<UPointLightComponent>(Parent);
    Lamp->SetRelativeLocation(Loc);
    Lamp->SetCastShadows(false);
    Lamp->SetUseInverseSquaredFalloff(false);
    Lamp->SetLightFalloffExponent(3.2);
    Lamp->SetLightColor(Hue);
    Lamp->SetAttenuationRadius(Range);
    Lamp->SetIntensity(Power);
    Lamp->SetSourceRadius(15);
    Lamp->RegisterComponent();
    return Lamp;
}

void FRaid::MakeWeather(int32 Index,float Azimuth)
{
    // One static sky capture per match. A hemisphere of HDR cloud photography replaces costly volumetric ray marching.
    struct FLightRig { float Pitch, Peak, Lux, SkyScale, EV, Fill, Disc; FLinearColor Hue; };
    static const FLightRig Profiles[] = {
        {37.88f,.59936f,88000,7900,14.4f,.78f,1.f,{1,.894f,.761f}},
        { 4.66f,.61181f,1150,172,8.7f,.89f,.22f,{1,.685f,.42f}},
        { 7.30f,.63818f,4750,430,10.05f,.85f,.94f,{1,.71f,.49f}},
        {28.56f,.46997f,31500,5750,13.4f,.82f,.7f,{1,.924f,.835f}},
        {26.8f,.59936f,214,34,6.91f,1.287f,1.f,{.414f,.637f,1.f}}
    };
    Sky.SkyIndex=FMath::Clamp(Index,0,4);
    const auto& R=Profiles[Sky.SkyIndex];
    Sky.Sun=FRotator(R.Pitch,Azimuth,0).Vector();
    Sky.Lux=R.Lux;
    Sky.Radiance=R.SkyScale;
    Sky.Hue=R.Hue;
    Sky.EV=R.EV;
    Sky.Offset=R.Peak-Azimuth/360;
    auto& PP=View->PostProcessSettings;
    UE_LOG(LogTemp,Display,TEXT("Breakwater | New camera exposure range %g %g overrides %d %d"),PP.AutoExposureMinBrightness,
        PP.AutoExposureMaxBrightness,int(PP.bOverride_AutoExposureMinBrightness),int(PP.bOverride_AutoExposureMaxBrightness));
    PP.bOverride_AutoExposureMethod=true;
    PP.AutoExposureMethod=AEM_Manual;
    PP.bOverride_AutoExposureApplyPhysicalCameraExposure=true;
    PP.AutoExposureApplyPhysicalCameraExposure=false;
    PP.bOverride_AutoExposureBias=true;
    PP.AutoExposureBias=-Sky.EV;
    PP.bOverride_VignetteIntensity=true;
    PP.VignetteIntensity=.35f;
    PP.bOverride_BloomIntensity=true;
    PP.BloomIntensity=Sky.Night()?.51f:.35f;
    PP.bOverride_ColorSaturation=true;
    PP.ColorSaturation=FVector4(1,1,1,.92);
    PP.bOverride_ColorContrast=true;
    PP.ColorContrast=FVector4(1,1,1,1.055);
    PP.bOverride_AmbientOcclusionIntensity=true;
    PP.AmbientOcclusionIntensity=.78;
    PP.bOverride_AmbientOcclusionRadius=true;
    PP.AmbientOcclusionRadius=90;
    PP.bOverride_MotionBlurAmount=true;
    PP.MotionBlurAmount=0;

    Sky.Key=MakePart<UDirectionalLightComponent>();
    Sky.Key->SetRelativeRotation((-Sky.Sun).Rotation());
    Sky.Key->SetIntensity(Sky.Lux);
    Sky.Key->SetLightColor(Sky.Hue);
    Sky.Key->SetAtmosphereSunLight(false);
    Sky.Key->SetLightSourceAngle(1.05f);
    Sky.Key->SetDynamicShadowDistanceMovableLight(13200);
    Sky.Key->SetDynamicShadowCascades(3);
    Sky.Key->SetCascadeDistributionExponent(3.6f);
    Sky.Key->SetShadowBias(.46);
    Sky.Key->SetShadowSlopeBias(.46);
    Sky.Key->SetShadowAmount(1.f);
    Sky.Key->SetCastShadows(true);
    UMaterialInstanceDynamic* Shadow=Surface(TEXT("CloudShadow"));
    Shadow->SetScalarParameterValue(TEXT("Cover"),Index==1?.25f:Index==2?.4f:Index==3?.6f:Index==4?.41f:.36f);
    Shadow->SetVectorParameterValue(TEXT("SunDir"),FLinearColor(Sky.Sun.X,Sky.Sun.Y,Sky.Sun.Z));
    Sky.Key->SetLightFunctionMaterial(Shadow);
    Sky.Key->SetLightFunctionFadeDistance(285000);
    Sky.Key->RegisterComponent();

    Sky.Sky=Surface(TEXT("Sky"));
    auto* Panorama=Image(FString::Printf(TEXT("Sky%d"),Sky.Panorama()));
    Panorama->SetForceMipLevelsToBeResident(3600);
    Sky.Sky->SetTextureParameterValue(TEXT("Clouds"),Panorama);
    Sky.Sky->SetVectorParameterValue(TEXT("Bearing"),FLinearColor(Sky.Offset,Sky.Night()?1.f:0.f,0));
    Sky.Sky->SetVectorParameterValue(TEXT("SunDir"),FLinearColor(Sky.Sun.X,Sky.Sun.Y,Sky.Sun.Z));
    Sky.Sky->SetVectorParameterValue(TEXT("SunHue"),Sky.Hue);
    Sky.Sky->SetScalarParameterValue(TEXT("Radiance"),Sky.Radiance);
    Sky.Sky->SetScalarParameterValue(TEXT("Disc"),R.Disc);
    Sky.Dome=Prop(TEXT("/Engine/BasicShapes/Sphere"),Sky.Sky,FTransform(FRotator::ZeroRotator,FVector::ZeroVector,FVector(62500)),nullptr,false);

    Sky.Haze=MakePart<UExponentialHeightFogComponent>();
    Sky.Haze->SetFogDensity(Sky.Night()?.0055f:.0048f);
    Sky.Haze->SetFogHeightFalloff(.023);
    Sky.Haze->SetFogInscatteringColor((Sky.Night()?FLinearColor(.138,.213,.331):FLinearColor(.55,.704,.84))*Sky.Radiance);
    Sky.Haze->SetDirectionalInscatteringColor(FLinearColor::Black);
    Sky.Haze->SetDirectionalInscatteringExponent(5.);
    Sky.Haze->SetStartDistance(2200);
    Sky.Haze->SetFogMaxOpacity(.975);
    Sky.Haze->SetFogCutoffDistance(2400000);
    Sky.Haze->RegisterComponent();

    Sky.Fill=MakePart<USkyLightComponent>();
    Sky.Fill->SetCastShadows(false);
    Sky.Fill->SetRealTimeCaptureEnabled(false);
    Sky.Fill->SourceType=SLS_SpecifiedCubemap;
    Sky.Fill->bLowerHemisphereIsBlack=false;
    Sky.Fill->SetCubemap(Asset<UTextureCube>(FString::Printf(TEXT("/Game/Art/C_Light%d"),Sky.Panorama())));
    Sky.Fill->SetSourceCubemapAngle(FMath::Fmod(Azimuth+540.f-360.f*Sky.Offset,360.f));
    Squall.FillFactor=R.Fill*R.SkyScale*.66f;
    Sky.Fill->SetIntensity(Squall.FillFactor);
    Sky.Fill->RegisterComponent();
    Sky.Fill->RecaptureSky();
    BeginStorm();
}
void FRaid::MakeTransport()
{
    if(Survey) Ship.Pose=FTransform(FRotator(0,0,0),FVector(0,0,42800));
    auto Bay=BWAirlift::Pose(Survey?Ship.Clear:0,Ship.Clear);
    auto* Alloy=Equipment(TEXT("Mot"));
    Ship.Hold=Ship.Bay[0]=Prop(Bay.Part[0].Name,Alloy,Ship.Pose);
    for(int I=1;I<Bay.Count;++I)
        Ship.Bay[I]=Prop(Bay.Part[I].Name,Alloy,Bay.Part[I].Pose,Ship.Hold);
    Ship.Lamp=Bay.Green;
    Ship.Open=Bay.Open;
    Model(TEXT("MotBayGreen"));
    if(!Survey)
    {
        Ship.Airframe=Prop(TEXT("MotPlane"),Equipment(TEXT("Mot")),Ship.Pose);
        Ship.Airframe->SetVisibility(false);
        for(auto& Hawk:Ship.Hawks)
        {
            Hawk=Prop(BWTactical::Spec(BWTactical::Fighter).Body,Alloy,Ship.Pose,nullptr,false);
            Hawk->SetVisibility(false);
        }
    }
    DisplayTransport();
    static const FLinearColor Hues[]={ {.97,.021,.008}, {.56,.78,1}, {1,.023,.012}, {1,.71,.46} };
    for(int32 I=0;I<4;++I)
        Ship.Strips.Add(Light(Ship.Hold,{double(-594+340*I),0,227},Hues[I],550,(I%2?4.7f:6.84f)*Sky.Radiance*(Sky.Night()?1.86f:1.f)));
}
