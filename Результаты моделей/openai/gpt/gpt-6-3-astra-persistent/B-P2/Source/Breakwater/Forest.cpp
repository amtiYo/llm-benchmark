#include "Raid.h"
#include "Engine/StaticMesh.h"
#include "../../Art/World/Strata.inl"

namespace
{
constexpr int32 PatchSpan=2160;
constexpr int32 Patches=9;
inline float InverseBand(float A,float B,float V)
{
    float T=FMath::Clamp((V-A)/(B-A),0.f,1.f);
    return 1.f-T*T*(3.f-2.f*T);
}
}

int32 FStageSet::Tree(int32 K,FVector Point,float Yaw,float Scale,float Tall)
{
    const static float Height[]={1500,1210,1360,620,809,1380,201,125};
    const static float Canopy[]={380,363,509,307,365,136,135,119};
    const static float Radius[]={30,25,36,22,26,17,0,0};
    const bool Bush=K>=6;
    FTransform T(FRotator(0,Yaw,0),Point,FVector(Scale,Scale,Scale*Tall));
    FStamp Mark=Place(Mature[K],T);
    float R=Radius[K]*Scale;
    float H=Height[K]*Scale*Tall;
    float W=Canopy[K]*Scale;
    int32 Id=Piece(Mark,Bush?EStuff::Shrub:EStuff::Tree,Bush?1.f:110.f+R*5.f);
    if(!Bush)
    {
        Box(Id,Point+FVector(0,0,H*.279f-27),FVector(R,R,H*.279f+34),Yaw);
        const float Shade=K==5?1.39f:1.04f;
        Raid->Island.Shade(Point,FMath::Max(183.f,W*Shade),.46f);
        Raid->Island.Shade(Point,220,.48f);
        FVector Sun=Raid->Sky.Sun;
        Sun.Z=0;
        FVector Shift=-Sun*H/FMath::Max(.32,Raid->Sky.Sun.Z);
        Raid->Island.Shade(Point+Shift*.21,W*.71f,.46f,true);
        Raid->Island.Shade(Point+Shift*.52,W*1.29f,.68f,true);
        Raid->Island.Shade(Point+Shift*.80,W*1.13f,.72f,true);
        if(K==5)
        {
            for(float T0:{.12f,.33f,.65f,.92f})
                Raid->Island.Shade(Point+Shift*T0,W*1.41f,.59f,true);
        }
    }
    else
    {
        // Shrubs are searchable by the destruction system but don't stop bullets.
        Box(Id,Point+FVector(0,0,H*.34),FVector(W*.66f,W*.66f,H*.38),Yaw);
        Raid->Island.Shade(Point,FMath::Max(190.f,W*1.7f),.59f);
        Raid->Island.Shade(Point-Raid->Sky.Sun*(H*.72),FMath::Max(172.f,W*1.52f),.5f,true);
    }
    return Id;
}

void FStageSet::Forest()
{
    const TCHAR* Names[]={ TEXT("Pine"),TEXT("Coastal"),TEXT("StonePine"),TEXT("Olive"),
                           TEXT("Oak"),TEXT("Cypress"),TEXT("Juniper"),TEXT("Scrub") };
    UMaterialInterface* Bark=Raid->Surface(TEXT("Grove"));
    for(int32 I=0;I<8;++I)
        Mature[I]=Batch(FString(TEXT("Grove"))+Names[I],Bark,I<6?0:43000,true);

    FIsland& I=Raid->Island;
    FRandomStream& R=Stream;
    auto Rand=[&](float A,float B){return R.FRandRange(A,B);};
    int32 Total=0,Small=0;
    for(int32 Pass=0;Pass<2;++Pass)
    {
        const bool Bush=Pass==1;
        const float Pace=Bush?463:563;
        for(float X=-I.Extent;X<=I.Extent;X+=Pace)
        for(float Y=-I.Extent;Y<=I.Extent;Y+=Pace)
        {
            const FVector P=I.Snap({X+Rand(-.475f,.475f)*Pace,Y+Rand(-.475f,.475f)*Pace,0});
            if(P.Z<(Bush?224:366)) continue;
            const auto& CellData=I.Sample(P);
            if(CellData.Urban>(Bush?55:99) || CellData.Road<(Bush?512:689)) continue;
            float Broken=CellData.Rock/255.f;
            float Arid=CellData.Soil/255.f;
            float Broad=I.Noise(P.X*.00011f,P.Y*.00010f,410);
            float Grove=I.Noise(P.X*.00034f,P.Y*.00042f,411);
            float Local=I.Noise(P.X*.00162f,P.Y*.00121f,412);
            float Damp=I.Noise(P.X*.000053f,P.Y*.000052f,414);
            float Favor=Broad*.68f+Grove*.49f+Local*.206f+(1-Arid)*.52f-Broken*.55f;
            float Density=Bush? .32f+.38f*Grove+.54f*Local-.26f*Broad+.18f*Damp :
                .037f+.94f*(1.f-InverseBand(.02f,.75f,Favor));
            if(Bush && CellData.Road<940) Density+=.24f;
            if(R.FRand()>Density || I.Normal(P).Z<(Bush?.76:.806)) continue;
            int32 Variant;
            if(Bush)
                Variant=R.FRand()+.35f*Damp>.54f?6:7;
            else if(P.Z<2300)
                Variant=R.FRand()>.58f-Damp*.34f?2:1;
            else if(Damp+Rand(-.41f,.45f)<-.32f)
                Variant=Rand(0,1)<.47f?3:(R.FRand()<.31f?5:4);
            else if(P.Z>6000)
                Variant=Rand(0,1)>.32f?0:4;
            else
                Variant=R.FRand()>.61f?0:(R.FRand()>.54f?2:4);
            float Scale=Rand(.62f,1.31f)*(Bush?1.04f:1.f);
            Tree(Variant,P,Rand(0,360),Scale,Rand(.83f,1.22f));
            if(Bush) ++Small;
            else ++Total;
        }
    }
    UE_LOG(LogTemp,Display,TEXT("Breakwater | %d trees %d scrub plants"),Total,Small);
}

void FStageSet::GrassTile(FGroundCover& Tile,FIntPoint Key)
{
    Tile.Key=Key;
    const FVector Origin(Key.X*PatchSpan,Key.Y*PatchSpan,0);
    FIsland& I=Raid->Island;
    FRandomStream R(uint32(Raid->Seed)+uint32(Key.X)*73856093u+uint32(Key.Y)*19349663u);
    TArray<FTransform> Instances;
    Instances.Reserve(312);
    const auto& Mid=I.Sample(Origin+FVector(PatchSpan/2,PatchSpan/2,0));
    float Summer=Mid.Hay/255.f+R.FRandRange(-.26,.26);
    const int32 V=Summer>.68f?(R.FRand()<.5f?5:1):(Summer<.34f?(R.FRand()<.52f?0:3):(R.FRand()<.35f?2:4));
    for(int32 X=0;X<22;++X)
    for(int32 Y=0;Y<22;++Y)
    {
        FVector P=Origin+FVector(X+R.FRandRange(-.11,1.11),Y+R.FRandRange(-.11,1.11),0)*(PatchSpan/22.);
        P.Z=I.Ground(P);
        if(P.Z<123.) continue;
        const FCell& C=I.Sample(P);
        if(C.Road<429 || C.Burn>119 || C.Rock>216 || C.Urban>180) continue;
        const float N=I.Noise(P.X*.00125f,P.Y*.00142f,434);
        float Moist=1.02f-C.Soil/391.f-C.Rock/477.f;
        float Fraction=Moist+N*.65f;
        if(C.Road<650) Fraction=Fraction*.74f+.3f;
        if(P.Z<300) Fraction*=.53f;
        if(R.FRand()>Fraction) continue;
        FVector Normal=I.Normal(P);
        if(Normal.Z<.78) continue;
        float Scale=FMath::Clamp(.7f+.36f*N+R.FRandRange(-.29f,.38f),.45f,1.52f);
        FQuat A=FQuat::FindBetweenNormals(FVector::UpVector,Normal)*FQuat(FVector::UpVector,R.FRandRange(0,6.2832f));
        Instances.Add(FTransform(A,P-FVector(0,0,1),FVector(Scale*1.26,Scale*1.26,Scale*R.FRandRange(.63f,1.22f))));
    }
    if(!Tile.Mesh && Instances.IsEmpty()) return;
    if(!Tile.Mesh)
    {
        Tile.Mesh=Raid->MakePart<UInstancedStaticMeshComponent>();
        Raid->Configure(Tile.Mesh,false);
        Tile.Mesh->SetCullDistances(6200,8300);
        Tile.Mesh->SetMaterial(0,Grass);
    }
    else
        Tile.Mesh->ClearInstances();
    if(Tile.Variant!=V)
    {
        Tile.Variant=V;
        Tile.Mesh->SetStaticMesh(Raid->Model(FString::Printf(TEXT("Herb%d"),V)));
        Tile.Mesh->SetMaterial(0,Grass);
    }
    if(Instances.Num()) Tile.Mesh->AddInstances(Instances,false,false,false);
    if(!Tile.Mesh->IsRegistered()) Tile.Mesh->RegisterComponent();
}

void FStageSet::StreamCover(const FVector& View,int32 Budget)
{
    if(View.Z-Raid->Island.Ground(View)>9500) return;
    const FIntPoint Here(FMath::FloorToInt(View.X/PatchSpan),FMath::FloorToInt(View.Y/PatchSpan));
    // Keep a fixed ring around the player. Approach inner rings first after a camera cut.
    for(int32 R=0;R<=Patches/2;++R)
    for(int32 Y=-R;Y<=R;++Y)
    for(int32 X=-R;X<=R;++X)
    {
        if(FMath::Max(FMath::Abs(X),FMath::Abs(Y))!=R) continue;
        const FIntPoint Key=Here+FIntPoint(X,Y);
        const int32 Id=((Key.X%Patches)+Patches)%Patches+((Key.Y%Patches)+Patches)%Patches*Patches;
        auto& Tile=Meadows[Id];
        if(Tile.Key==Key) continue;
        GrassTile(Tile,Key);
        if(--Budget<=0) return;
    }
}
void FStageSet::Scorch(const FVector& P,float Radius)
{
    for(auto& Tile:Meadows)
    {
        if(Tile.Key.X==MAX_int32) continue;
        FVector Center((Tile.Key.X+.5)*PatchSpan,(Tile.Key.Y+.5)*PatchSpan,0);
        if(FVector::DistSquared2D(P,Center)<FMath::Square(Radius+.72f*PatchSpan))
            Tile.Key=FIntPoint(MAX_int32,MAX_int32);
    }
}

void FStageSet::Stones()
{
    auto* Surface=Raid->Surface(TEXT("Karst"));
    int32 Large[6],Small[6];
    for(int32 K=0;K<6;++K)
    {
        const FString Name=FString::Printf(TEXT("Rock%d"),K);
        Large[K]=Batch(Name,Surface,0);
        Small[K]=Batch(Name,Surface,27500,false);
    }
    FRandomStream R(Raid->Seed^0x69478);
    const auto Rand=[&R](float A,float B){return R.FRandRange(A,B);};
    FIsland& I=Raid->Island;
    int32 BigCount=0,SmallCount=0;
    int32 Crags[BWStrata::Count];
    for(int K=0;K<BWStrata::Count;++K)
        Crags[K]=Batch(FString::Printf(TEXT("Strata%d"),K),Surface,0);
    // Join the exposed strata along the contour, with the tall fractured edge
    // facing downhill. Underground returns on the meshes prevent overhangs
    // when the land falls away sharply or a shell excavates the toe.
    int32 Lengths=0;
    for(float X=-I.Extent;X<=I.Extent;X+=754)
    for(float Y=-I.Extent;Y<=I.Extent;Y+=754)
    {
        FVector Q=I.Snap({X+Rand(-358,358),Y+Rand(-358,358),0});
        if(Q.Z<-279.) continue;
        const auto& CellData=I.Sample(Q);
        if(CellData.Urban>86 || CellData.Road<879 || (CellData.Rock<75 && Q.Z>210)) continue;
        constexpr double H=352.;
        FVector N(I.Ground(Q.X-H,Q.Y)-I.Ground(Q.X+H,Q.Y),
                  I.Ground(Q.X,Q.Y-H)-I.Ground(Q.X,Q.Y+H),0);
        const float Gradient=N.Size()/(H*2);
        if(Gradient<.286f) continue;
        const float Band=I.Noise(Q.X*.00020f,Q.Y*.00017f,707);
        const float Shoulder=I.Noise(Q.X*.00061f,Q.Y*.00054f,701);
        const float Favor=.63f+.57f*Band+.32f*Shoulder;
        float Chance=(1.f-InverseBand(.285f,.86f,Gradient))*Favor;
        if(Gradient>.89f) Chance=FMath::Max(Chance,.66f);
        if(R.FRand()>Chance) continue;
        const float Yaw=N.Rotation().Yaw-90.f+Rand(-9,9);
        const FVector Along=FRotator(0,Yaw,0).Vector();
        const FVector Out=FVector(-Along.Y,Along.X,0);
        float Length=Rand(.64f,1.68f);
        float Depth=Rand(.64f,1.18f);
        const float Height=FMath::Clamp(Rand(.71f,1.08f)*Gradient+.25f,.53f,1.85f);
        // Keep the full road bed clear even at bends. On tight cuts narrow
        // the shelf toward the rock instead of leaving a line of voids.
        bool Clear=false;
        for(int Trial=0;Trial<3;++Trial)
        {
            Clear=true;
            for(float U:{-800.f,-422.f,0.f,422.f,800.f})
            for(float V:{-425.f,65.f,536.f})
            {
                const auto& C=I.Sample(Q+Along*U*Length+Out*V*Depth);
                if(C.Road<613 || C.Urban>103) {Clear=false;break;}
            }
            if(Clear) break;
            Length*=.81f;
            Depth*=.76f;
        }
        if(!Clear) continue;
        Q.Z-=Height*Rand(149,338);
        int32 K=R.RandRange(0,BWStrata::Count-1);
        FTransform T(FRotator(0,Yaw,0),Q,FVector(Length,Depth,Height));
        const int32 Id=Piece(Place(Crags[K],T),EStuff::Rock,-1.f);
        for(int J=BWStrata::Bounds[K];J<BWStrata::Bounds[K+1];++J)
        {
            const auto& S=BWStrata::Steps[J];
            const float SpanZ=(S.Top+1038.f)*.5f;
            Box(Id,T.TransformPosition(FVector(S.X,S.Y,S.Top-SpanZ)),
                FVector(S.HalfX*Length,S.HalfY*Depth,SpanZ*Height),Yaw,S.Rise*Height/Length);
        }
        for(float U:{-475.f,0.f,475.f})
        {
            const auto Point=Q+Along*U*Length+Out*95*Depth;
            I.Shade(Point,685*Depth,.39f);
            I.Shade(Point-Raid->Sky.Sun*Height*248,699*Depth,.47f,true);
        }
        ++Lengths;
    }
    UE_LOG(LogTemp,Display,TEXT("Breakwater | %d exposed cliffs"),Lengths);
    for(float X=-I.Extent;X<=I.Extent;X+=649)
    for(float Y=-I.Extent;Y<=I.Extent;Y+=649)
    {
        FVector P=I.Snap({X+Rand(-288,288),Y+Rand(-288,288),0});
        if(P.Z<-191) continue;
        const auto& CellData=I.Sample(P);
        if(CellData.Urban>76 || CellData.Road<671) continue;
        float Shore=InverseBand(-64,315,P.Z);
        float Rough=CellData.Rock/255.f;
        float Broad=I.Noise(P.X*.00022f,P.Y*.00025f,701);
        float Patch=I.Noise(P.X*.00057f,P.Y*.00049f,702);
        float F=Rough*.72f+Broad*.42f+Patch*.25f+Shore*.51f;
        const FVector N=I.Normal(P);
        const float Tilt=1-N.Z;
        float Odds=.033f+Tilt*.73f+.44f*(1-InverseBand(.59f,1.12f,F));
        float Band=I.Noise(P.X*.00020f,P.Y*.00017f,707)+.35f*Patch;
        Odds*=FMath::Clamp(.92f+Band*1.41f,.13f,1.78f);
        Odds*=.17f+.83f*InverseBand(.038f,.157f,Tilt);
        if(R.FRand()>Odds) continue;
        // Bedrock steps follow the contour. Accumulations of smaller chips lie
        // on the downhill side, with isolated boulders among the pines.
        float Yaw=Tilt>.04f ? N.Rotation().Yaw+90.f+Rand(-24,24) : Rand(0,360);
        float Scale=Rand(.47f,1.19f)+FMath::Clamp((F-.48f)*2.1f,0.f,1.6f)+FMath::Min(.88f,Tilt*6.4f);
        if(P.Z<35 && P.Z>-40) Scale*=1.24f;
        FVector Along=FRotator(0,Yaw,0).Vector();
        int32 Satellites=R.RandRange(0,3);
        for(int32 J=0;J<=Satellites;++J)
        {
            float Size=J==0?Scale:Scale*Rand(.12f,.58f);
            FVector Q=P;
            if(J)
                Q=I.Snap(P+Along*Rand(-184,188)*Scale+FVector(-Along.Y,Along.X,0)*Rand(-126,91)*Scale);
            const auto& Cover=I.Sample(Q);
            if(Cover.Urban>55 || Cover.Road<533+Size*238 || I.Normal(Q).Z<.784) continue;
            float Angle=Yaw+Rand(-12,12);
            FVector Stretch(Size*Rand(.87f,1.56f),Size*Rand(.71f,1.13f),Size*Rand(.57f,.96f));
            int32 Variant=R.RandRange(0,5);
            Q.Z-=Stretch.Z*(Rand(20,74)+Tilt*206);
            bool Detail=Stretch.Z<.38f;
            FStamp Visual=Place(Detail?Small[Variant]:Large[Variant],FTransform(FRotator(0,Angle,0),Q,Stretch));
            if(Detail) { ++SmallCount; continue; }
            ++BigCount;
            int32 Id=Piece(Visual,EStuff::Rock,Size<1.6f?265.f*Size:-1.f);
            Box(Id,Q+FVector(0,0,20)*Stretch,FVector(129,90,81)*Stretch,Angle);
            Box(Id,Q+FVector(0,0,112)*Stretch,FVector(108,70,23)*Stretch,Angle,.145f*Stretch.Z/Stretch.X);
            float Radius=FMath::Max(130.f,Size*227);
            I.Shade(Q,Radius,.61f);
            I.Shade(Q-Raid->Sky.Sun*Stretch.Z*127,Radius*1.1f,.56f,true);
        }
    }
    UE_LOG(LogTemp,Display,TEXT("Breakwater | %d outcrops and %d stones"),BigCount,SmallCount);
}
