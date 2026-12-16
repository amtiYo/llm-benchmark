#include "ForgeCommandlet.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "AssetCompilingManager.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Engine/VolumeTexture.h"
#include "Materials/MaterialExpressionSceneDepth.h"
#include "Materials/Material.h"
#include "Materials/MaterialExpressionCustom.h"
#include "Materials/MaterialExpressionSingleLayerWaterMaterialOutput.h"
#include "Materials/MaterialExpressionVertexColor.h"
#include "Materials/MaterialExpressionTextureCoordinate.h"
#include "Materials/MaterialExpressionTextureObject.h"
#include "Materials/MaterialExpressionTextureObjectParameter.h"
#include "Materials/MaterialExpressionWorldPosition.h"
#include "Materials/MaterialExpressionCameraVectorWS.h"
#include "Materials/MaterialExpressionVertexNormalWS.h"
#include "Materials/MaterialExpressionTime.h"
#include "Materials/MaterialExpressionVectorParameter.h"
#include "Materials/MaterialExpressionScalarParameter.h"
#include "MeshDescription.h"
#include "StaticMeshAttributes.h"
#include "StaticMeshResources.h"
#include "MeshReductionSettings.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "UObject/SavePackage.h"
#include "HAL/FileManager.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Dom/JsonObject.h"
#include "PhysicsEngine/BodySetup.h"

IMPLEMENT_MODULE(FDefaultModuleImpl, RiptideForge);

namespace RipForge
{
using FDict = TSharedPtr<FJsonObject>;
FString Root;
TMap<FString,UTexture2D*> Textures;
TMap<FString,UMaterial*> Materials;

template<typename T>
T* NewAsset(const FString& Path)
{
    UPackage* P = CreatePackage(*Path);
    P->MarkAsFullyLoaded();
    return NewObject<T>(P, *FPackageName::GetLongPackageAssetName(Path), RF_Public|RF_Standalone|RF_Transactional);
}

bool Store(UObject* Asset)
{
    UPackage* P = Asset->GetOutermost();
    FAssetRegistryModule::AssetCreated(Asset);
    P->MarkPackageDirty();
    FString File = FPackageName::LongPackageNameToFilename(P->GetName(),FPackageName::GetAssetPackageExtension());
    FSavePackageArgs Save;
    Save.TopLevelFlags = RF_Public|RF_Standalone;
    Save.SaveFlags = SAVE_NoError;
    bool Ok = UPackage::SavePackage(P,Asset,*File,Save);
    UE_LOG(LogTemp,Display,TEXT("Forge %s %s"), Ok?TEXT("stored"):TEXT("FAILED"),*File);
    return Ok;
}

UTexture* BakeTexture(const FString& Name, const FString& Mode)
{
    TArray<uint8> Data;
    if (!FFileHelper::LoadFileToArray(Data,*(Root/TEXT("Generated")/(Name+TEXT(".bin")))) || Data.Num()<8) return nullptr;
    const int32 W = *reinterpret_cast<const int32*>(Data.GetData());
    const int32 H = *reinterpret_cast<const int32*>(Data.GetData()+4);
    if(Mode==TEXT("volume"))
    {
        if(Data.Num()<12)return nullptr;
        const int32 D=*reinterpret_cast<const int32*>(Data.GetData()+8);
        if(W<1||H<1||D<1||W>512||H>512||D>512||Data.Num()!=W*H*D*4+12)return nullptr;
        auto* Fog=NewAsset<UVolumeTexture>(TEXT("/Game/Surf/")+Name);
        Fog->Source.Init(W,H,D,1,TSF_BGRA8,Data.GetData()+12);
        Fog->SRGB=false;
        Fog->CompressionSettings=TC_VectorDisplacementmap;
        Fog->MipGenSettings=TMGS_NoMipmaps;
        Fog->NeverStream=true;
        Fog->AddressMode=TA_Wrap;
        Fog->Filter=TF_Bilinear;
        Fog->PostEditChange();
        return Store(Fog)?Fog:nullptr;
    }
    if(W<1||H<1||Data.Num()!=W*H*4+8) return nullptr;
    UTexture2D* T=NewAsset<UTexture2D>(TEXT("/Game/Surf/")+Name);
    T->Source.Init(W,H,1,1,TSF_BGRA8,Data.GetData()+8);
    T->SRGB=Mode.Contains(TEXT("color"));
    T->CompressionSettings=Mode.Contains(TEXT("exact"))?TC_VectorDisplacementmap:(T->SRGB?TC_Default:TC_Masks);
    T->MipGenSettings=TMGS_SimpleAverage;
    if(Name==TEXT("T_Woodline"))
    {
        T->bDoScaleMipsForAlphaCoverage=true;
        T->AlphaCoverageThresholds=FVector4(0.,0.,0.,.36);
    }
    T->NeverStream=true;
    T->LODGroup=TEXTUREGROUP_World;
    T->PostEditChange();
    Textures.Add(Name,T);
    return Store(T)?T:nullptr;
}

struct FGraph
{
    UMaterial* M;
    UMaterialExpressionSingleLayerWaterMaterialOutput* Water=nullptr;
    int Y=-650;
    TMap<FString,UMaterialExpression*> Sources;
    explicit FGraph(UMaterial* In):M(In){}
    template<typename T>
    T* Node()
    {
        T* E=NewObject<T>(M,NAME_None,RF_Transactional);
        E->Material=M;
        E->MaterialExpressionEditorX=-1150;
        E->MaterialExpressionEditorY=Y;
        Y+=205;
        M->GetExpressionCollection().AddExpression(E);
        return E;
    }
    UMaterialExpression* Source(const FString& Key)
    {
        if(auto* Old=Sources.Find(Key)) return *Old;
        UMaterialExpression* In = nullptr;
        if(Key.StartsWith(TEXT("UV")))
        {
            auto* V=Node<UMaterialExpressionTextureCoordinate>();
            V->CoordinateIndex=FCString::Atoi(*Key+2);
            In=V;
        }
        else if(Key==TEXT("Tint")||Key==TEXT("Alpha")) In=Node<UMaterialExpressionVertexColor>();
        else if(Key==TEXT("Eye")) In=Node<UMaterialExpressionCameraVectorWS>();
        else if(Key==TEXT("Now")) In=Node<UMaterialExpressionTime>();
        else if(Key==TEXT("SceneZ")) In=Node<UMaterialExpressionSceneDepth>();
        else if(Key==TEXT("VertexN")) In=Node<UMaterialExpressionVertexNormalWS>();
        else if(Key==TEXT("PositionCM"))
        {
            auto* W=Node<UMaterialExpressionWorldPosition>();
            W->WorldPositionShaderOffset=WPT_ExcludeAllShaderOffsets;
            In=W;
        }
        else if(Key==TEXT("T_Clouds"))
        {
            UTexture2D* T=Textures.FindRef(Key);
            if(!T)T=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Surf/T_Clouds.T_Clouds"));
            if(!T)return nullptr;
            auto* P=Node<UMaterialExpressionTextureObjectParameter>();
            P->Texture=T;P->SamplerType=SAMPLERTYPE_LinearColor;
            P->ParameterName=FName(*Key); P->ExpressionGUID=FGuid::NewGuid();In=P;
        }
        else if(Key==TEXT("DensityMap")||Key==TEXT("DepthMap")||Key==TEXT("MotionMap"))
        {
            UTexture2D* T=Textures.FindRef(TEXT("T_Region"));
            if(!T)T=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Surf/T_Region.T_Region"));
            if(!T)return nullptr;
            auto* P=Node<UMaterialExpressionTextureObjectParameter>();
            P->Texture=T;P->SamplerType=SAMPLERTYPE_Masks;
            P->ParameterName=FName(*Key);P->ExpressionGUID=FGuid::NewGuid();In=P;
        }
        else if(Key==TEXT("T_Vortex"))
        {
            auto* Texture=LoadObject<UVolumeTexture>(nullptr,TEXT("/Game/Surf/T_Vortex.T_Vortex"));
            if(!Texture)return nullptr;
            auto* E=Node<UMaterialExpressionTextureObject>();
            E->Texture=Texture;E->SamplerType=SAMPLERTYPE_LinearColor;In=E;
        }
        else if(Key.StartsWith(TEXT("T_")))
        {
            UTexture2D* T=Textures.FindRef(Key);
            if(!T) T=LoadObject<UTexture2D>(nullptr,*(TEXT("/Game/Surf/")+Key+TEXT(".")+Key));
            if(!T) return nullptr;
            auto* E=Node<UMaterialExpressionTextureObject>();
            E->Texture=T;
            E->SamplerType=T->SRGB?SAMPLERTYPE_Color:(T->CompressionSettings==TC_Masks?SAMPLERTYPE_Masks:SAMPLERTYPE_LinearColor);
            In=E;
        }
        else if(Key.StartsWith(TEXT("V_")))
        {
            auto* P=Node<UMaterialExpressionVectorParameter>();
            P->ParameterName=FName(*Key); P->DefaultValue=FLinearColor::White;
            P->ExpressionGUID=FGuid::NewGuid(); In=P;
        }
        else
        {
            auto* P=Node<UMaterialExpressionScalarParameter>();
            P->ParameterName=FName(*Key); P->DefaultValue=0;
            P->ExpressionGUID=FGuid::NewGuid(); In=P;
        }
        Sources.Add(Key,In);
        return In;
    }
    bool Code(const FDict& Spec,int32 Ord)
    {
        auto* C=Node<UMaterialExpressionCustom>();
        C->MaterialExpressionEditorX=-600;
        C->MaterialExpressionEditorY=Ord*570-280;
        C->Description=Spec->GetStringField(TEXT("file"));
        C->Inputs.Reset();
        if(!FFileHelper::LoadFileToString(C->Code,*(Root/C->Description))) return false;
        for(auto It:Spec->GetArrayField(TEXT("in")))
        {
            const FString Key=It->AsString();
            auto* Expr=Source(Key);
            if(!Expr) return false;
            FCustomInput I;
            I.InputName=FName(*Key);
            I.Input.Connect(Key==TEXT("Alpha")?4:0,Expr);
            C->Inputs.Add(I);
        }
        using EType=ECustomMaterialOutputType;
        auto* D=M->GetEditorOnlyData();
        TArray<FExpressionInput*> Pins;
        for(auto It:Spec->GetArrayField(TEXT("out")))
        {
            FString Key=It->AsString();
            EType Kind=CMOT_Float1;
            FExpressionInput* Dest=nullptr;
            if(Key==TEXT("ColorOut")) { Dest=&D->BaseColor; Kind=CMOT_Float3; }
            if(Key==TEXT("SubsurfaceOut")) { Dest=&D->SubsurfaceColor; Kind=CMOT_Float3; }
            if(Key==TEXT("GlowOut")) { Dest=&D->EmissiveColor; Kind=CMOT_Float3; }
            if(Key==TEXT("NormalOut")) { Dest=&D->Normal; Kind=CMOT_Float3; }
            if(Key==TEXT("WPO")) { Dest=&D->WorldPositionOffset; Kind=CMOT_Float3; }
            if(Key==TEXT("IndexOut")) { Dest=&D->CustomizedUVs[2];Kind=CMOT_Float2;M->NumCustomizedUVs=3; }
            if(Key==TEXT("RoughOut")) Dest=&D->Roughness;
            if(Key==TEXT("MetalOut")) Dest=&D->Metallic;
            if(Key==TEXT("SpecOut")) Dest=&D->Specular;
            if(Key==TEXT("OcclusionOut")) Dest=&D->AmbientOcclusion;
            if(Key==TEXT("OpacityOut")) Dest=&D->Opacity;
            if(Key==TEXT("CutOut")) Dest=&D->OpacityMask;
            if(Water)
            {
                if(Key==TEXT("ScatterOut")){ Dest=&Water->ScatteringCoefficients;Kind=CMOT_Float3; }
                if(Key==TEXT("AbsorbOut")){ Dest=&Water->AbsorptionCoefficients;Kind=CMOT_Float3; }
                if(Key==TEXT("PhaseOut")) Dest=&Water->PhaseG;
                if(Key==TEXT("MultiplyOut")){ Dest=&Water->ColorScaleBehindWater;Kind=CMOT_Float3; }
            }
            if(!Dest) return false;
            if(Pins.IsEmpty()) C->OutputType=Kind;
            else
            {
                auto& Add=C->AdditionalOutputs.AddDefaulted_GetRef();
                Add.OutputName=FName(*Key); Add.OutputType=Kind;
            }
            Pins.Add(Dest);
        }
        C->RebuildOutputs();
        for(int32 I=0;I<Pins.Num();++I) Pins[I]->Connect(I,C);
        return true;
    }
};

bool BakeMaterial(const FString& Name,const FDict& Spec)
{
    UMaterial* M=NewAsset<UMaterial>(TEXT("/Game/Surf/")+Name);
    FGraph G(M);
    FString Flags=Spec->GetStringField(TEXT("flags"));
    M->SetUsageByFlag(MATUSAGE_InstancedStaticMeshes,Flags.Contains(TEXT("instances")));
    M->bAutomaticallySetUsageInEditor=false;
    M->TwoSided=Flags.Contains(TEXT("double"));
    M->DitheredLODTransition=Flags.Contains(TEXT("dither"));
    M->bIsSky=Flags.Contains(TEXT("sky"));
    if(Flags.Contains(TEXT("unlit"))) M->SetShadingModel(MSM_Unlit);
    if(Flags.Contains(TEXT("foliage"))) M->SetShadingModel(MSM_TwoSidedFoliage);
    if(Flags.Contains(TEXT("ocean")))
    {
        M->SetShadingModel(MSM_SingleLayerWater);
        G.Water=G.Node<UMaterialExpressionSingleLayerWaterMaterialOutput>();
        G.Water->MaterialExpressionEditorX=-82;G.Water->MaterialExpressionEditorY=824;
    }
    if(Flags.Contains(TEXT("masked"))) {M->BlendMode=BLEND_Masked; M->OpacityMaskClipValue=.36f;}
    if(Flags.Contains(TEXT("additive"))) M->BlendMode=BLEND_Additive;
    if(Flags.Contains(TEXT("translucent"))) M->BlendMode=BLEND_Translucent;
    if(Flags.Contains(TEXT("nofog"))) M->bUseTranslucencyVertexFog=false;
    if(Flags.Contains(TEXT("volume"))) M->bDisableDepthTest=true;
    if(Flags.Contains(TEXT("worldnormal"))) M->bTangentSpaceNormal=false;
    int32 Ord=0;
    for(const auto& V:Spec->GetArrayField(TEXT("blocks"))) if(!G.Code(V->AsObject(),Ord++))return false;
    M->PreEditChange(nullptr); M->PostEditChange();
    Materials.Add(Name,M);
    return Store(M);
}

struct FPoint
{
    FVector3f P,N;
    FVector2f Tex,Finish,Detail;
    uint8 R,G,B,A;
};
static_assert(sizeof(FPoint)==52);

bool ReadMesh(UStaticMesh* Mesh, int32 LOD, const FString& Path,bool Impostor)
{
    TArray<uint8> Bytes;
    if(!FFileHelper::LoadFileToArray(Bytes,*Path)||Bytes.Num()<12) return false;
    const uint32* H=reinterpret_cast<const uint32*>(Bytes.GetData());
    const int32 Num=H[1], Count=H[2];
    if(H[0]!=0x31504952u||Num<=0||Count<=0||Bytes.Num()!=12+52LL*Num+12LL*Count) return false;
    const FPoint* Source=reinterpret_cast<const FPoint*>(H+3);
    const uint32* Index=reinterpret_cast<const uint32*>(Source+Num);
    // SetNumSourceModels prepopulates each new LOD with a reduction of LOD0.
    // These are independently authored meshes, including a two-triangle
    // tree impostor. Preserve the topology and UVs supplied for each level.
    auto& Reduction=Mesh->GetSourceModel(LOD).ReductionSettings;
    Reduction=FMeshReductionSettings{};
    Reduction.BaseLODModel=LOD;
    Reduction.PercentTriangles=1.f;
    Reduction.PercentVertices=1.f;
    auto& Settings=Mesh->GetSourceModel(LOD).BuildSettings;
    Settings.bRecomputeNormals=false;
    Settings.bRecomputeTangents=false;
    Settings.bUseMikkTSpace=false;
    Settings.bRemoveDegenerates=true;
    Settings.bGenerateLightmapUVs=false;
    Settings.bUseFullPrecisionUVs=false;
    FMeshDescription* MD=Mesh->CreateMeshDescription(LOD);
    FStaticMeshAttributes Attr(*MD);
    Attr.Register();
    auto Locations=Attr.GetVertexPositions();
    auto Normals=Attr.GetVertexInstanceNormals();
    auto Tangents=Attr.GetVertexInstanceTangents();
    auto Signs=Attr.GetVertexInstanceBinormalSigns();
    auto Colors=Attr.GetVertexInstanceColors();
    auto UVs=Attr.GetVertexInstanceUVs();
    UVs.SetNumChannels(3);
    MD->ReserveNewVertices(Num); MD->ReserveNewVertexInstances(Num);
    MD->ReserveNewTriangles(Count); MD->ReserveNewPolygons(Count);
    MD->ReserveNewEdges(Count*2);
    FPolygonGroupID Group=MD->CreatePolygonGroup();
    Attr.GetPolygonGroupMaterialSlotNames()[Group]=Impostor?FName("Woodline"):FName("Shell");
    TArray<FVertexInstanceID> Instances;
    Instances.Reserve(Num);
    for(int32 i=0;i<Num;++i)
    {
        const auto& P=Source[i];
        FVertexID V=MD->CreateVertex();
        Locations[V]=P.P*100.0f;
        FVertexInstanceID I=MD->CreateVertexInstance(V);
        Instances.Add(I);
        Normals[I]=P.N.GetSafeNormal(SMALL_NUMBER,FVector3f::UpVector);
        Colors[I]=FVector4f(FLinearColor::FromSRGBColor(FColor(P.R,P.G,P.B,P.A)));
        UVs.Set(I,0,P.Tex); UVs.Set(I,1,P.Finish); UVs.Set(I,2,P.Detail);
    }
    for(int32 i=0;i<Count;++i)
    {
        uint32 A=Index[i*3],B=Index[i*3+1],C=Index[i*3+2];
        if(A>=uint32(Num)||B>=uint32(Num)||C>=uint32(Num))return false;
        if(A==B||B==C||C==A)continue;
        FVertexInstanceID Tri[3]={Instances[A],Instances[C],Instances[B]};
        FVector3f E1=Source[B].P-Source[A].P, E2=Source[C].P-Source[A].P;
        FVector2f D1=Source[B].Tex-Source[A].Tex, D2=Source[C].Tex-Source[A].Tex;
        float Det = D1.X*D2.Y-D1.Y*D2.X;
        FVector3f T=FMath::Abs(Det)>1.e-10f?(E1*D2.Y-E2*D1.Y)/Det:E1;
        for(auto ID:Tri)
        {
            FVector3f N=Normals[ID];
            FVector3f Axis=FMath::Abs(N.Z)<.95f?FVector3f::UpVector:FVector3f::ForwardVector;
            FVector3f Ortho=(Axis^N).GetSafeNormal();
            Tangents[ID]=(T-N*(T|N)).GetSafeNormal(SMALL_NUMBER,Ortho);
            Signs[ID]=Det>=0.f?1.f:-1.f;
        }
        MD->CreateTriangle(Group,Tri);
    }
    Mesh->CommitMeshDescription(LOD);
    return true;
}

bool BakeMesh(const FString& Name)
{
    FString Base=FPaths::ProjectContentDir()/TEXT("Forge")/Name;
    TArray<FString> Sources{Base+TEXT(".rip")};
    for(int I=1;I<=4;++I)
    {
        FString Path=Base+FString::Printf(TEXT("_lod%d.rip"),I);
        if(!FPaths::FileExists(Path))break;
        Sources.Add(Path);
    }
    FString MatName=Name.StartsWith(TEXT("leaf_"))?TEXT("M_Canopy"):TEXT("M_Shell");
    UMaterial* M=Materials.FindRef(MatName);
    if(!M)M=LoadObject<UMaterial>(nullptr,*(TEXT("/Game/Surf/")+MatName+TEXT(".")+MatName));
    if(!M)return false;
    UStaticMesh* S=NewAsset<UStaticMesh>(TEXT("/Game/Forms/")+Name);
    S->InitResources();
    S->SetLightingGuid();
    S->GetStaticMaterials().Add(FStaticMaterial(M,FName("Shell"),FName("Shell")));
    const bool Tree=Name.StartsWith(TEXT("leaf_"))&&Sources.Num()>=4&&IFileManager::Get().FileSize(*Sources.Last())==244;
    if(Tree)
    {
        UMaterial* Wood=Materials.FindRef(TEXT("M_Woodline"));
        if(!Wood)Wood=LoadObject<UMaterial>(nullptr,TEXT("/Game/Surf/M_Woodline.M_Woodline"));
        if(!Wood)return false;
        S->GetStaticMaterials().Add(FStaticMaterial(Wood,FName("Woodline"),FName("Woodline")));
    }
    S->SetNumSourceModels(Sources.Num()); S->SetAutoComputeLODScreenSize(false);
    S->SetLightMapCoordinateIndex(0);
    for(int32 i=0;i<Sources.Num();++i)
    {
        const bool Plant=Name.StartsWith(TEXT("leaf_"));
        S->GetSourceModel(i).ScreenSize=i==0?1.f:(i==1?(Plant?.26f:.19f):i==2?.066f:.022f);
        bool Impostor=Tree&&i==Sources.Num()-1;
        if(Impostor)
        {
            S->GetSourceModel(i).ScreenSize=Sources.Num()==4?.047f:.024f;
            if(i==4)S->GetSourceModel(3).ScreenSize=.041f;
            FMeshSectionInfo Info;
            Info.MaterialIndex=1;
            Info.bCastShadow=false;
            S->GetSectionInfoMap().Set(i,0,Info);
            S->GetOriginalSectionInfoMap().Set(i,0,Info);
        }
        if(!ReadMesh(S,i,Sources[i],Impostor))return false;
    }
    S->CreateBodySetup();
    S->GetBodySetup()->CollisionTraceFlag=CTF_UseSimpleAsComplex;
    S->GetBodySetup()->bNeverNeedsCookedCollisionData=true;
    S->Build(true);
    FAssetCompilingManager::Get().FinishAllCompilation();
    const auto* RenderData=S->GetRenderData();
    if(!RenderData||RenderData->LODResources.Num()!=Sources.Num())return false;
    for(int32 I=0;I<Sources.Num();++I)
    {
        const auto& L=RenderData->LODResources[I];
        const int32 In=S->GetMeshDescription(I)->Triangles().Num();
        const int32 Out=L.GetNumTriangles();
        int32 Mat=L.Sections.Num()?L.Sections[0].MaterialIndex:-1;
        UE_LOG(LogTemp,Display,TEXT("FORGED %s level=%d faces=%d/%d section=%d"),*Name,I,Out,In,Mat);
        if(Out<1||Out>In||Mat!=(Tree&&I==Sources.Num()-1?1:0))return false;
    }
    return Store(S);
}
}

UForgeCommandlet::UForgeCommandlet()
{
    IsClient=false; IsEditor=true; IsServer=false; LogToConsole=true;
}

int32 UForgeCommandlet::Main(const FString& Params)
{
    using namespace RipForge;
    Root=FPaths::ProjectDir()/TEXT("Tools/Surfaces");
    FString Filter;
    FParse::Value(*Params,TEXT("Only="),Filter);
    bool Shaders=FParse::Param(*Params,TEXT("Surfaces"));
    bool Shapes=FParse::Param(*Params,TEXT("Shapes"));
    bool Images=FParse::Param(*Params,TEXT("Images"));
    if(Shaders||Images)
    {
        FDict Spec;
        FString Blob;
        if(!FFileHelper::LoadFileToString(Blob,*(Root/TEXT("materials.json")))||!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Blob),Spec)) return 1;
        if(Images)
            for(auto& KV:Spec->GetObjectField(TEXT("textures"))->Values)
                if((Filter.IsEmpty()||FString(*KV.Key).StartsWith(Filter))&&!BakeTexture(FString(*KV.Key),KV.Value->AsString()))return 2;
        if(Shaders)
            for(auto& KV:Spec->GetObjectField(TEXT("materials"))->Values)
                if((Filter.IsEmpty()||FString(*KV.Key).StartsWith(Filter))&&!BakeMaterial(FString(*KV.Key),KV.Value->AsObject())) return 3;
    }
    // The local texture/material tables use raw pointers while authoring a
    // batch. Let the object loader own their lifetime once asset GC can run.
    Textures.Reset();
    Materials.Reset();
    if(Shapes)
    {
        TArray<FString> Files;
        FString Folder=FPaths::ProjectContentDir()/TEXT("Forge");
        IFileManager::Get().FindFiles(Files,*(Folder/TEXT("*.rip")),true,false);
        Files.Sort();
        int32 Num=0;
        for(auto& File:Files)
        {
            if(File.Contains(TEXT("_lod"))||(!Filter.IsEmpty()&&!File.StartsWith(Filter)))continue;
            FString N=FPaths::GetBaseFilename(File);
            FString Dest=FPaths::ProjectContentDir()/TEXT("Forms")/(N+TEXT(".uasset"));
            if(!FParse::Param(*Params,TEXT("All"))&&FPaths::FileExists(Dest))
            {
                FDateTime Saved=IFileManager::Get().GetTimeStamp(*Dest);
                bool Fresh=Saved>IFileManager::Get().GetTimeStamp(*(Folder/File));
                for(int j=1;j<=4;++j) Fresh &= Saved>IFileManager::Get().GetTimeStamp(*(Folder/(N+FString::Printf(TEXT("_lod%d.rip"),j))));
                if(Fresh)continue;
            }
            if(!BakeMesh(N)){UE_LOG(LogTemp,Error,TEXT("Forge failed on %s"),*N);return 4;}
            if((++Num)%10==0)CollectGarbage(RF_NoFlags);
        }
        UE_LOG(LogTemp,Display,TEXT("Forge baked %d models"),Num);
    }
    FAssetCompilingManager::Get().FinishAllCompilation();
    return 0;
}
