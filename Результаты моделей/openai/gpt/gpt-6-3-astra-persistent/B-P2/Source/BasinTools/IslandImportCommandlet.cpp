#include "IslandImportCommandlet.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "AssetCompilingManager.h"
#include "UObject/SavePackage.h"
#include "ImageUtils.h"
#include "ImageCore.h"
#include "Engine/Texture2D.h"
#include "Engine/TextureCube.h"
#include "Engine/StaticMesh.h"
#include "MeshDescription.h"
#include "StaticMeshAttributes.h"
#include "Materials/Material.h"
#include "Materials/MaterialExpressionCustom.h"
#include "Materials/MaterialExpressionTextureObjectParameter.h"
#include "Materials/MaterialExpressionTextureCoordinate.h"
#include "Materials/MaterialExpressionVertexColor.h"
#include "Materials/MaterialExpressionWorldPosition.h"
#include "Materials/MaterialExpressionLocalPosition.h"
#include "Materials/MaterialExpressionCameraVectorWS.h"
#include "Materials/MaterialExpressionCameraPositionWS.h"
#include "Materials/MaterialExpressionVertexNormalWS.h"
#include "Materials/MaterialExpressionScalarParameter.h"
#include "Materials/MaterialExpressionVectorParameter.h"
#include "Materials/MaterialExpressionPerInstanceRandom.h"
#include "Materials/MaterialExpressionTime.h"
#include "Materials/MaterialExpressionPixelDepth.h"
#include "Materials/MaterialExpressionSceneDepth.h"
#include "Materials/MaterialExpressionDepthFade.h"
#include "MaterialEditingLibrary.h"

IMPLEMENT_MODULE(FDefaultModuleImpl, BasinTools)

UIslandImportCommandlet::UIslandImportCommandlet()
{
    IsClient = false;
    IsServer = false;
    IsEditor = true;
    LogToConsole = true;
}

namespace Basin
{
constexpr EObjectFlags PublicAsset = RF_Public | RF_Standalone;

static bool Save(UObject* Asset)
{
    check(Asset);
    UPackage* Package = Asset->GetOutermost();
    FAssetRegistryModule::AssetCreated(Asset);
    Asset->MarkPackageDirty();
    FString File = FPackageName::LongPackageNameToFilename(Package->GetName(),FPackageName::GetAssetPackageExtension());
    FSavePackageArgs Settings;
    Settings.TopLevelFlags = RF_Standalone;
    Settings.SaveFlags = SAVE_NoError;
    bool Success = UPackage::SavePackage(Package,Asset,*File,Settings);
    if (!Success) UE_LOG(LogTemp,Error,TEXT("Save failed %s"),*File);
    return Success;
}

static UTexture2D* ImportTexture(const FString& Path, UPackage* Package, FName Name)
{
    FImage Source;
    if (!FImageUtils::LoadImage(*Path,Source)) return nullptr;
    Source.ChangeFormat(ERawImageFormat::BGRA8,EGammaSpace::sRGB);
    bool Packed = Name.ToString().EndsWith(TEXT("_P"));
    auto* Tex = NewObject<UTexture2D>(Package,Name,PublicAsset);
    Tex->Source.Init(Source);
    Tex->SRGB = !Packed;
    Tex->CompressionSettings = TC_BC7;
    Tex->LODGroup = TEXTUREGROUP_World;
    Tex->NeverStream = Name==TEXT("T_Runway_P");
    Tex->MipGenSettings = TMGS_Sharpen1;
    if(Name.ToString().StartsWith(TEXT("T_UI")))
    {
        Tex->CompressionSettings=TC_EditorIcon;
        Tex->LODGroup=TEXTUREGROUP_UI;
        Tex->NeverStream=true;
        Tex->MipGenSettings=TMGS_SimpleAverage;
        Tex->AddressX=Tex->AddressY=TA_Clamp;
        Tex->Filter=TF_Trilinear;
    }
    if(Name==TEXT("T_Branches") || Name==TEXT("T_Canopies"))
    {
        Tex->bDoScaleMipsForAlphaCoverage=true;
        Tex->AlphaCoverageThresholds=FVector4(0,0,0,.4);
        Tex->NeverStream=true;
    }

    Tex->PostEditChange();
    return Tex;
}

static UTextureCube* ImportEnvironment(const FString& Path, UPackage* Package, FName Name)
{
    TArray<uint8> Bytes;
    if (!FFileHelper::LoadFileToArray(Bytes,*Path) || Bytes.Num()!=1024*512*8) return nullptr;
    auto* Tex=NewObject<UTextureCube>(Package,Name,PublicAsset);
    Tex->Source.Init(1024,512,1,1,TSF_RGBA16F,Bytes.GetData());
    Tex->SRGB=false;
    Tex->CompressionSettings=TC_HDR;
    Tex->LODGroup=TEXTUREGROUP_Skybox;
    Tex->NeverStream=true;
    Tex->PostEditChange();
    return Tex;
}

struct FPackedPoint
{
    FVector3f Position;
    FVector3f Normal;
    FVector2f UV;
    uint8 Color[4];
    FVector2f Finish;
    FVector2f Effects;
};
static_assert(sizeof(FPackedPoint)==52);

static UStaticMesh* AddMeshLevel(UStaticMesh* Mesh,const FString& Path,int32 Level,float Size)
{
    TArray<uint8> Bytes;
    if (!FFileHelper::LoadFileToArray(Bytes,*Path) || Bytes.Num() < 12 ||
        FMemory::Memcmp(Bytes.GetData(),"BWM1",4)) return nullptr;
    const int32 Count = *reinterpret_cast<const int32*>(Bytes.GetData()+4);
    const int32 NumIndices = *reinterpret_cast<const int32*>(Bytes.GetData()+8);
    if (Count < 3 || NumIndices % 3 || Count*int64(sizeof(FPackedPoint))+12+NumIndices*4LL != Bytes.Num()) return nullptr;
    const FPackedPoint* Points = reinterpret_cast<const FPackedPoint*>(Bytes.GetData()+12);
    const int32* Indices = reinterpret_cast<const int32*>(Points + Count);
    FStaticMeshSourceModel& LOD = Mesh->GetSourceModel(Level);
    LOD.ScreenSize.Default=Size;
    // SetNumSourceModels preassigns 1/2, 1/4 etc to additional slots.
    // These meshes are authored for the actual switching distance, including
    // wind vectors, card silhouette, anchor points and thin structural parts.
    // Re-reducing by the engine's default ratios collapses trunks and apertures.
    LOD.ReductionSettings.BaseLODModel=Level;
    LOD.ReductionSettings.PercentTriangles=1.f;
    LOD.ReductionSettings.PercentVertices=1.f;
    LOD.BuildSettings.bRecomputeNormals = false;
    LOD.BuildSettings.bRecomputeTangents = false;
    LOD.BuildSettings.bUseMikkTSpace = false;
    LOD.BuildSettings.bRemoveDegenerates = false;
    LOD.BuildSettings.bGenerateLightmapUVs = false;
    LOD.BuildSettings.bUseFullPrecisionUVs = false;
    LOD.BuildSettings.bBuildReversedIndexBuffer = false;
    LOD.BuildSettings.bUseHighPrecisionTangentBasis = false;
    const FName Slot = TEXT("Base");


    FMeshDescription M;
    FStaticMeshAttributes A(M);
    A.Register();
    M.ReserveNewVertices(Count);
    M.ReserveNewVertexInstances(Count);
    M.ReserveNewTriangles(NumIndices/3);
    auto Positions = A.GetVertexPositions();
    auto Normals = A.GetVertexInstanceNormals();
    auto Tangents = A.GetVertexInstanceTangents();
    auto Binormal = A.GetVertexInstanceBinormalSigns();
    auto UVs = A.GetVertexInstanceUVs();
    auto Colors = A.GetVertexInstanceColors();
    UVs.SetNumChannels(3);
    auto Group = M.CreatePolygonGroup();
    A.GetPolygonGroupMaterialSlotNames()[Group] = Slot;

    TArray<FVector3f> Tangent, Bitangent;
    Tangent.SetNumZeroed(Count);
    Bitangent.SetNumZeroed(Count);
    TArray<FVertexInstanceID> Instances;
    Instances.Reserve(Count);
    for (int32 I=0; I<Count; ++I)
    {
        const auto& P = Points[I];
        if(P.Position.ContainsNaN() || P.Normal.ContainsNaN()) return nullptr;
        auto V = M.CreateVertex();
        auto VI = M.CreateVertexInstance(V);
        Instances.Add(VI);
        Positions[V] = P.Position;
        Normals[VI] = P.Normal.GetSafeNormal(1.e-6f,FVector3f(0,0,1));
        UVs.Set(VI,0,P.UV);
        UVs.Set(VI,1,P.Finish);
        UVs.Set(VI,2,P.Effects);
        Colors[VI] = FVector4f(P.Color[0],P.Color[1],P.Color[2],P.Color[3]) / 255.f;
    }
    for (int32 I=0; I<NumIndices; I+=3)
    {
        int32 A0=Indices[I], A1=Indices[I+1], A2=Indices[I+2];
        if (uint32(A0)>=uint32(Count) || uint32(A1)>=uint32(Count) || uint32(A2)>=uint32(Count)) return nullptr;
        const FPackedPoint& P0=Points[A0];
        const FPackedPoint& P1=Points[A1];
        const FPackedPoint& P2=Points[A2];
        const FVector3f E1=P1.Position-P0.Position, E2=P2.Position-P0.Position;
        const FVector3f Cross=E1^E2;
        if (Cross.SizeSquared()<1.e-17f) continue;
        const FVector2f D1=P1.UV-P0.UV, D2=P2.UV-P0.UV;
        const float Determinant = D1.X*D2.Y-D1.Y*D2.X;
        if(FMath::Abs(Determinant)>1.e-13f)
        {
            FVector3f T=((E1*D2.Y-E2*D1.Y)/Determinant).GetSafeNormal();
            FVector3f B=((E2*D1.X-E1*D2.X)/Determinant).GetSafeNormal();
            Tangent[A0]+=T; Tangent[A1]+=T; Tangent[A2]+=T;
            Bitangent[A0]+=B; Bitangent[A1]+=B; Bitangent[A2]+=B;
        }
        if ((Cross | (P0.Normal+P1.Normal+P2.Normal)) > 0) Swap(A1,A2);
        FVertexInstanceID Face[3] = {Instances[A0], Instances[A1], Instances[A2]};
        M.CreateTriangle(Group,MakeArrayView(Face));
    }
    for (int32 I=0; I<Count; ++I)
    {
        const FVertexInstanceID VI = Instances[I];
        const FVector3f N=Normals[VI];
        FVector3f T=Tangent[I] - N*(N | Tangent[I]);
        if (!T.Normalize())
            T=(N ^ (FMath::Abs(N.Z)<.85f ? FVector3f(0,0,1) : FVector3f(0,1,0))).GetSafeNormal();
        Tangents[VI] = T;
        Binormal[VI] = ((N ^ T) | Bitangent[I])<0?-1.f:1.f;
    }
    Mesh->CreateMeshDescription(Level,MoveTemp(M));
    UStaticMesh::FCommitMeshDescriptionParams Commit;
    Commit.bUseHashAsGuid = true;
    Mesh->CommitMeshDescription(Level,Commit);
    return Mesh;
}

static FString LevelPath(const FString& Path,int32 Level)
{
    return FPaths::ProjectDir()/TEXT("Art/World/LOD")/(FPaths::GetBaseFilename(Path)+FString::Printf(TEXT("_%d.bwm"),Level));
}
static UStaticMesh* ImportMesh(const FString& Path, UPackage* Package, FName Name)
{
    int32 Num=1;
    while(Num<4 && FPaths::FileExists(LevelPath(Path,Num))) ++Num;
    auto* Mesh=NewObject<UStaticMesh>(Package,Name,PublicAsset);
    Mesh->InitResources();
    Mesh->SetLightingGuid();
    Mesh->SetNumSourceModels(Num);
    Mesh->SetAutoComputeLODScreenSize(false);
    const FName Slot=TEXT("Base");
    Mesh->GetStaticMaterials().Emplace(UMaterial::GetDefaultMaterial(MD_Surface),Slot,Slot);
    const bool Tree=Name.ToString().StartsWith(TEXT("SM_Grove"));
    const float Screen[]={1.f, Tree?.209f:.113f, Tree?.087f:.038f, .022f};
    for(int32 I=0;I<Num;++I)
        if(!AddMeshLevel(Mesh,I==0?Path:LevelPath(Path,I),I,Screen[I])) return nullptr;
    Mesh->Build(true);
    return Mesh;
}

struct FOutputPin
{
    EMaterialProperty Property;
    ECustomMaterialOutputType Type;
};
static const TMap<FString,FOutputPin> Channels = {
    {TEXT("Color"), {MP_BaseColor,CMOT_Float3}}, {TEXT("Normal"), {MP_Normal,CMOT_Float3}},
    {TEXT("Metal"), {MP_Metallic,CMOT_Float1}}, {TEXT("Rough"), {MP_Roughness,CMOT_Float1}},
    {TEXT("Spec"), {MP_Specular,CMOT_Float1}}, {TEXT("Glow"), {MP_EmissiveColor,CMOT_Float3}},
    {TEXT("Mask"), {MP_OpacityMask,CMOT_Float1}}, {TEXT("Fade"), {MP_Opacity,CMOT_Float1}},
    {TEXT("AO"), {MP_AmbientOcclusion,CMOT_Float1}}, {TEXT("Back"), {MP_SubsurfaceColor,CMOT_Float3}},
    {TEXT("Offset"), {MP_WorldPositionOffset,CMOT_Float3}}
};

static UMaterial* ImportMaterial(const FString& Path, UPackage* Package, FName Name)
{
    TArray<FString> Lines;
    if(!FFileHelper::LoadFileToStringArray(Lines,*Path)) return nullptr;
    auto* Mat = NewObject<UMaterial>(Package,Name,PublicAsset);
    Mat->PreEditChange(nullptr);
    Mat->bAutomaticallySetUsageInEditor = false;
    int32 Y=0, BaseY=0;
    auto Make = [&](UClass* Type)
    {
        Y+=170;
        return UMaterialEditingLibrary::CreateMaterialExpressionEx(Mat,nullptr,Type,nullptr,-1040,Y);
    };
    auto Kernel = [&]() {
        auto* Node = CastChecked<UMaterialExpressionCustom>(UMaterialEditingLibrary::CreateMaterialExpression(
            Mat,UMaterialExpressionCustom::StaticClass(),-480,BaseY));
        Node->Description = Name.ToString();
        Node->Inputs.Reset();
        Node->Code.Empty();
        Node->ShowCode=false;
        return Node;
    };
    UMaterialExpressionCustom* Custom=Kernel();
    auto Input = [&](const FString& Key, UMaterialExpression* Expression,int32 Output=0)
    {
        FCustomInput& Pin=Custom->Inputs.AddDefaulted_GetRef();
        Pin.InputName=*Key;
        Pin.Input.Connect(Output,Expression);
    };
    auto Attr = [&](const FString& Key) -> bool
    {
        if(Key.StartsWith(TEXT("UV")))
        {
            auto* UV=CastChecked<UMaterialExpressionTextureCoordinate>(Make(UMaterialExpressionTextureCoordinate::StaticClass()));
            UV->CoordinateIndex=FCString::Atoi(*Key.Mid(2));
            Input(Key,UV);
        }
        else if(Key==TEXT("VC") || Key==TEXT("VA")) Input(Key,Make(UMaterialExpressionVertexColor::StaticClass()),Key==TEXT("VC")?0:4);
        else if(Key==TEXT("Pos")) Input(Key,Make(UMaterialExpressionWorldPosition::StaticClass()));
        else if(Key==TEXT("LocalP")) Input(Key,Make(UMaterialExpressionLocalPosition::StaticClass()));
        else if(Key==TEXT("CameraP")) Input(Key,Make(UMaterialExpressionCameraPositionWS::StaticClass()));
        else if(Key==TEXT("EyeDir")) Input(Key,Make(UMaterialExpressionCameraVectorWS::StaticClass()));
        else if(Key==TEXT("WNormal")) Input(Key,Make(UMaterialExpressionVertexNormalWS::StaticClass()));
        else if(Key==TEXT("Inst")) Input(Key,Make(UMaterialExpressionPerInstanceRandom::StaticClass()));
        else if(Key==TEXT("Seconds")) Input(Key,Make(UMaterialExpressionTime::StaticClass()));
        else if(Key==TEXT("Depth")) Input(Key,Make(UMaterialExpressionPixelDepth::StaticClass()));
        else if(Key==TEXT("SceneZ")) Input(Key,Make(UMaterialExpressionSceneDepth::StaticClass()));
        else if(Key==TEXT("Soft")) Input(Key,Make(UMaterialExpressionDepthFade::StaticClass()));
        else return false;
        return true;
    };
    for(const FString& L:Lines)
    {
        if(!L.StartsWith(TEXT("//% ")))
        {
            Custom->Code+=L+TEXT("\n");
            continue;
        }
        TArray<FString> Tokens;
        L.Mid(4).ParseIntoArrayWS(Tokens);
        auto Value = [&](int32 I) { return Tokens.IsValidIndex(I)?FCString::Atof(*Tokens[I]):0.f; };
        if (Tokens.Num()<1) continue;
        const FString& K=Tokens[0];
        if(K==TEXT("surface"))
        {
            if(Tokens.Contains(TEXT("light"))) Mat->MaterialDomain=MD_LightFunction;
            if(Tokens.Contains(TEXT("unlit"))) Mat->SetShadingModel(MSM_Unlit);
            if(Tokens.Contains(TEXT("foliage"))) Mat->SetShadingModel(MSM_TwoSidedFoliage);
            if(Tokens.Contains(TEXT("masked"))) Mat->BlendMode=BLEND_Masked;
            if(Tokens.Contains(TEXT("trans"))) Mat->BlendMode=BLEND_Translucent;
            if(Tokens.Contains(TEXT("add"))) Mat->BlendMode=BLEND_Additive;
            if(Tokens.Contains(TEXT("responsive"))) Mat->bEnableResponsiveAA=true;
            if(Tokens.Contains(TEXT("noz"))) Mat->bDisableDepthTest=true;
            if(Tokens.Contains(TEXT("nofog"))) Mat->bUseTranslucencyVertexFog=false;
            Mat->TwoSided=Tokens.Contains(TEXT("two"));
            Mat->bTangentSpaceNormal=!Tokens.Contains(TEXT("world"));
            Mat->bIsSky=Tokens.Contains(TEXT("sky"));
            if(Tokens.Contains(TEXT("instanced"))) Mat->SetUsageByFlag(MATUSAGE_InstancedStaticMeshes,true);
        }
        else if(K==TEXT("attributes"))
        {
            for(int32 I=1;I<Tokens.Num();++I) if(!Attr(Tokens[I])) return nullptr;
        }
        else if(K==TEXT("output"))
        {
            for(int32 I=1;I<Tokens.Num();++I)
            {
                const FOutputPin& Result=Channels.FindChecked(Tokens[I]);
                if(I==1) Custom->OutputType=Result.Type;
                else
                {
                    FCustomOutput& Pin=Custom->AdditionalOutputs.AddDefaulted_GetRef();
                    Pin.OutputName=FName(*(TEXT("Out")+Tokens[I]));
                    Pin.OutputType=Result.Type;
                }
            }
            Custom->RebuildOutputs();
            for(int32 I=1;I<Tokens.Num();++I)
                Mat->GetExpressionInputForProperty(Channels.FindChecked(Tokens[I]).Property)->Connect(I-1,Custom);
        }
        else if(K==TEXT("texture"))
        {
            UTexture2D* Tex=LoadObject<UTexture2D>(nullptr,*(TEXT("/Game/Art/T_")+Tokens[2]+TEXT(".T_")+Tokens[2]));
            if(!Tex) return nullptr;
            auto* Node=CastChecked<UMaterialExpressionTextureObjectParameter>(Make(UMaterialExpressionTextureObjectParameter::StaticClass()));
            Node->Texture=Tex;
            Node->SamplerType=Tex->SRGB ? SAMPLERTYPE_Color:SAMPLERTYPE_LinearColor;
            Node->ParameterName=FName(*Tokens[1]);
            Input(Tokens[1],Node);
        }
        else if(K==TEXT("vector"))
        {
            auto* Node=CastChecked<UMaterialExpressionVectorParameter>(Make(UMaterialExpressionVectorParameter::StaticClass()));
            Node->ParameterName=FName(*Tokens[1]);
            Node->DefaultValue=FLinearColor(Value(2),Value(3),Value(4),Value(5));
            Input(Tokens[1],Node);
        }
        else if(K==TEXT("scalar"))
        {
            auto* Node=CastChecked<UMaterialExpressionScalarParameter>(Make(UMaterialExpressionScalarParameter::StaticClass()));
            Node->ParameterName=FName(*Tokens[1]);
            Node->DefaultValue=Value(2);
            Input(Tokens[1],Node);
        }
        else if(K==TEXT("next"))
        {
            BaseY=Y+250;
            Custom=Kernel();
        }
        else return nullptr;
    }
    Mat->PostEditChange();
    return Mat;
}

static int32 Run(const FString& Params)
{
    const FString Root = FPaths::ProjectDir();
    bool All = FParse::Param(*Params,TEXT("Rebuild"));
    FString Match;
    FParse::Value(*Params,TEXT("Match="),Match);
    int32 Saved=0,Errors=0;
    auto Batch = [&](const FString& Source,const FString& Ext,const FString& Prefix,auto Convert)
    {
        TArray<FString> Files;
        IFileManager::Get().FindFiles(Files,*(Root/Source/Ext),true,false);
        Files.Sort();
        for(const FString& File:Files)
        {
            const FString Path=Root/Source/File;
            const FString Label=Prefix+FPaths::GetBaseFilename(File);
            const FString Dest=TEXT("/Game/")+Label;
            const FString Out=FPackageName::LongPackageNameToFilename(Dest,FPackageName::GetAssetPackageExtension());
            if(!Match.IsEmpty() && !File.MatchesWildcard(Match)) continue;
            FDateTime InputDate=IFileManager::Get().GetTimeStamp(*Path);
            if(File.EndsWith(TEXT(".bwm")))
                for(int32 J=1;J<4;++J)
                    InputDate=FMath::Max(InputDate,IFileManager::Get().GetTimeStamp(*LevelPath(Path,J)));
            if(!All && InputDate<=IFileManager::Get().GetTimeStamp(*Out)) continue;
            UPackage* Package=CreatePackage(*Dest);
            Package->FullyLoad();
            const FName Id(*FPaths::GetCleanFilename(Label));
            UE_LOG(LogTemp,Display,TEXT("Importing %s"),*Dest);
            UObject* NewAsset=Convert(Path,Package,Id);
            if(NewAsset && Save(NewAsset)) ++Saved;
            else { UE_LOG(LogTemp,Error,TEXT("Source error: %s"),*Path); ++Errors; }
            if((Saved+Errors)%16==0)
            {
                FAssetCompilingManager::Get().FinishAllCompilation();
                CollectGarbage(RF_NoFlags);
            }
        }
    };
    Batch(TEXT("Art/Surfaces/Ready"),TEXT("*.png"),TEXT("Art/T_"),ImportTexture);
    Batch(TEXT("Art/Surfaces/Ready"),TEXT("*.cube"),TEXT("Art/C_"),ImportEnvironment);
    Batch(TEXT("Content/Models"),TEXT("*.png"),TEXT("Art/T_"),ImportTexture);
    Batch(TEXT("Art/Shaders"),TEXT("*.hlsl"),TEXT("Materials/M_"),ImportMaterial);
    Batch(TEXT("Content/Models"),TEXT("*.bwm"),TEXT("Art/SM_"),ImportMesh);
    FAssetCompilingManager::Get().FinishAllCompilation();
    UE_LOG(LogTemp,Display,TEXT("Import complete. %d saved, %d failed."),Saved,Errors);
    return Errors==0?0:1;
}
}
int32 UIslandImportCommandlet::Main(const FString& Params) { return Basin::Run(Params); }
