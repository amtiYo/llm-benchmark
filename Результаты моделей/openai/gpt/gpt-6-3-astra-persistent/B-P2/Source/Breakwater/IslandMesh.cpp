#include "Island.h"
#include "Raid.h"
#include "ProceduralMeshComponent.h"
#include "Engine/Texture2D.h"
#include "Async/ParallelFor.h"

int32 FIsland::TargetStride(int32 Id,const FVector& View) const
{
    const FTile& Tile=Tiles[Id];
    float D2=FVector::DistSquared(View,Tile.Center);
    float Near=Tile.Step==1?19200:17000;
    float Mid=Tile.Step==2?45600:42800;
    return D2<Near*Near?1:(D2<Mid*Mid?2:4);
}

void FIsland::Remesh(int32 Id,int32 Stride)
{
    FTile& Tile=Tiles[Id];
    if(!Tile.Mesh) return;
    const int32 BaseX=(Id%Count)*TileSize, BaseY=(Id/Count)*TileSize;
    const int32 Size=TileSize/Stride;
    Tile.Step=Stride;
    Tile.bUpdate=false;
    FProcMeshSection Section;
    auto& V=Section.ProcVertexBuffer;
    auto& I=Section.ProcIndexBuffer;
    V.Reserve((Size+1)*(Size+1)+TileSize*9);
    I.Reserve(Size*Size*6+TileSize*24);
    // Aprons are part of the continuous terrain, including the painted
    // lettering. Express UVs about zero to preserve the available precision.
    struct FChart { EPort Type; float Cm; int32 X,Y; };
    static const FChart Charts[]={
#include "../../Art/Surfaces/Aprons.inl"
    };
    struct FSurfacePlan { const FSite* Site; const FChart* Chart; };
    TArray<FSurfacePlan,TInlineAllocator<4>> Nearby;
    for(const FSite& Site:Sites)
    {
        if(FVector::DistSquared2D(Tile.Center,Site.Center)>19400.*19400.) continue;
        for(const FChart& Chart:Charts) if(Chart.Type==Site.Type)
            Nearby.Add({&Site,&Chart});
    }
    auto Point=[&](int32 U,int32 W)
    {
        int32 X=BaseX+U, Y=BaseY+W;
        const FCell& C=At(X,Y);
        FProcMeshVertex& P=V.AddDefaulted_GetRef();
        P.Position=FVector(Coord(X),Coord(Y),C.H)-Tile.Center;
        Section.SectionLocalBox+=P.Position;
        float Dx=H(X+1,Y)-H(X-1,Y);
        float Dy=H(X,Y+1)-H(X,Y-1);
        P.Normal=FVector(-Dx,-Dy,2*Grid).GetSafeNormal();
        P.Tangent=FProcMeshTangent(FVector(2*Grid,0,Dx).GetSafeNormal(),false);
        P.UV0=FVector2D(C.Road,C.Along);
        P.UV1=FVector2D(C.Burn/255.f,C.Paint/255.f);
        P.UV2=FVector2D(C.Side,C.Reserved/255.f);
        P.Color=FColor(C.Soil,C.Rock,C.Hay,C.Occlusion);
        P.UV3=FVector2D(4.,4.);
        for(auto& Plan:Nearby)
        {
            const FChart& Chart=*Plan.Chart;
            const auto XY=Plan.Site->ToLocal(P.Position+Tile.Center)/Chart.Cm;
            if(FMath::Max(FMath::Abs(XY.X),FMath::Abs(XY.Y))>=681.) continue;
            P.UV3=(XY+FVector2D(Chart.X,Chart.Y))/4096.;
            break;
        }
        return V.Num()-1;
    };
    for(int32 Y=0;Y<=TileSize;Y+=Stride)
    for(int32 X=0;X<=TileSize;X+=Stride)
        Point(X,Y);

    auto Triangle=[&](int32 A,int32 B,int32 C)
    {
        I.Add(A); I.Add(B); I.Add(C);
    };
    for(int32 Y=0;Y<Size;++Y)
    for(int32 X=0;X<Size;++X)
    {
        int32 A=Y*(Size+1)+X, B=A+1,D=A+Size+1,E=D+1;
        if(Stride==1 || (X>0 && Y>0 && X<Size-1 && Y<Size-1))
        {
            Triangle(A,D,B);
            Triangle(B,D,E);
        }
        else
        {
            // Each outer edge always presents 64 samples to its neighbour. No skirts or LOD cracks.
            int32 U=X*Stride,W=Y*Stride;
            int32 Mid=Point(U+Stride/2,W+Stride/2);
            auto Edge=[&](int32 First,int32 Last,int32 StartU,int32 StartW,int32 DU,int32 DW,bool Boundary)
            {
                if(Boundary)
                    for(int32 K=1;K<Stride;++K)
                    {
                        int32 Next=Point(StartU+DU*K,StartW+DW*K);
                        Triangle(Mid,First,Next);
                        First=Next;
                    }
                Triangle(Mid,First,Last);
            };
            Edge(A,D,U,W,0,1,X==0);
            Edge(D,E,U,W+Stride,1,0,Y==Size-1);
            Edge(E,B,U+Stride,W+Stride,0,-1,X==Size-1);
            Edge(B,A,U+Stride,W,-1,0,Y==0);
        }
    }
    Tile.Mesh->SetProcMeshSection(0,Section);
}

void FIsland::Detail(const FVector& View,int32 Budget)
{
    int32 Jobs=0;
    for(int32 I=0;I<Tiles.Num();++I)
    {
        FTile& Tile=Tiles[I];
        if(!Tile.Mesh) continue;
        int32 Stride=TargetStride(I,View);
        if(Tile.bUpdate || (Stride!=Tile.Step && Jobs<Budget))
        {
            Remesh(I,Stride);
            Jobs++;
        }
    }
    if(Ocean)
    {
        constexpr float SnapGrid=720.f;
        FVector O(FMath::GridSnap(View.X,double(SnapGrid)),FMath::GridSnap(View.Y,double(SnapGrid)),0);
        if(Ocean->GetRelativeLocation()!=O) Ocean->SetRelativeLocation(O);
    }
}

void FIsland::Draw(FRaid& Match,const FVector& View)
{
    Terrain=Match.Surface(TEXT("Terrain"));
    for(const auto& Area:Sites) if(Area.Type==EPort::Airfield)
    {
        const int32 Number=(FMath::RoundToInt(FRotator::ClampAxis(Area.Heading)*.1)+35)%36+1;
        Terrain->SetVectorParameterValue(TEXT("StripAxis"),FLinearColor(Area.X.X,Area.X.Y,Number));
        Terrain->SetVectorParameterValue(TEXT("StripOrigin"),FLinearColor(Area.Center.X,Area.Center.Y,0));
    }
    Tiles.Reset(Count*Count);
    Tiles.SetNum(Count*Count);
    int32 Used=0;
    for(int32 J=0;J<Count;++J)
    for(int32 I=0;I<Count;++I)
    {
        int32 X=I*TileSize,Y=J*TileSize,Id=I+J*Count;
        bool Above=false;
        for(int32 V=Y;V<=Y+TileSize && !Above;V+=2)
        for(int32 U=X;U<=X+TileSize;U+=2)
            if(At(U,V).H>-150){ Above=true;break; }
        if(!Above) continue;
        FTile& Tile=Tiles[Id];
        Tile.Center=Snap(FVector(Coord(X+TileSize/2),Coord(Y+TileSize/2),0));
        Tile.Mesh=Match.MakePart<UProceduralMeshComponent>();
        Tile.Mesh->SetRelativeLocation(Tile.Center);
        Match.Configure(Tile.Mesh,true);
        Tile.Mesh->SetMaterial(0,Terrain);
        Remesh(Id,TargetStride(Id,View));
        Tile.Mesh->RegisterComponent();
        ++Used;
    }
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Terrain %d tiles, %d populated districts, %d roads."),Used,Sites.Num(),Roads.Num());
    Sea(Match);
    Mainland(Match);
}

void FIsland::Sea(FRaid& Match)
{
    TArray<FColor> Depth;
    Depth.SetNumUninitialized(Samples.Num());
    ParallelFor(Width,[&](int32 Y){
        for(int32 X=0;X<Width;++X)
        {
            const FCell& C=At(X,Y);
            Depth[Index(X,Y)]=FColor(uint8(FMath::Clamp((1670.f+C.H)*(255.f/2100.f),0.f,255.f)),
                uint8(FMath::Clamp((420.f-C.Road)*(255.f/140),0.f,255.f)),C.Shade,C.Occlusion);
        }
    });
    DepthMap=Match.Keep(UTexture2D::CreateTransient(Width,Width,PF_B8G8R8A8,NAME_None,
        TConstArrayView64<uint8>(reinterpret_cast<uint8*>(Depth.GetData()),Depth.Num()*4)));
    DepthMap->SRGB=false;
    DepthMap->NeverStream=true;
    DepthMap->Filter=TF_Bilinear;
    DepthMap->UpdateResource();
    Terrain->SetTextureParameterValue(TEXT("TownMap"),DepthMap);
    Water=Match.Surface(TEXT("Sea"));
    Water->SetTextureParameterValue(TEXT("Bathymetry"),DepthMap);
    Water->SetTextureParameterValue(TEXT("Clouds"),Match.Image(FString::Printf(TEXT("Sky%dSmall"),Match.Sky.Panorama())));
    Water->SetVectorParameterValue(TEXT("Bearing"),FLinearColor(Match.Sky.Offset,Match.Sky.Night()?1.f:0.f,0));
    Water->SetVectorParameterValue(TEXT("SunDir"),FLinearColor(Match.Sky.Sun.X,Match.Sky.Sun.Y,Match.Sky.Sun.Z));
    Water->SetVectorParameterValue(TEXT("SunHue"),Match.Sky.Hue);
    Water->SetScalarParameterValue(TEXT("Radiance"),Match.Sky.Radiance);

    Ocean=Match.MakePart<UProceduralMeshComponent>();
    Match.Configure(Ocean,false);
    Ocean->SetMaterial(0,Water);
    FProcMeshSection Sheet;
    // Dense near field, extending in nested bands far past the atmospheric horizon.
    constexpr int32 Half=126, Side=Half*2+1;
    auto Dist=[](int32 I)
    {
        int32 A=FMath::Abs(I);
        double L=A<=72?A*75.:5400.+(A-72)*77.+FMath::Pow((A-72)*.073,4.0)*920.;
        if(A==125) L=490000.;
        if(A==126) L=2210000.;
        return I<0?-L:L;
    };
    Sheet.ProcVertexBuffer.Reserve(Side*Side);
    Sheet.ProcIndexBuffer.Reserve((Side-1)*(Side-1)*6);
    for(int32 J=-Half;J<=Half;++J)
    for(int32 I=-Half;I<=Half;++I)
    {
        int32 N=Sheet.ProcVertexBuffer.Num();
        FProcMeshVertex& P=Sheet.ProcVertexBuffer.AddDefaulted_GetRef();
        P.Position=FVector(Dist(I),Dist(J),0);
        P.Normal=FVector::UpVector;
        P.Tangent=FProcMeshTangent(1,0,0);
        if(I==Half || J==Half) continue;
        auto& Ind=Sheet.ProcIndexBuffer;
        Ind.Add(N); Ind.Add(N+Side); Ind.Add(N+1);
        Ind.Add(N+1); Ind.Add(N+Side); Ind.Add(N+Side+1);
    }
    Sheet.SectionLocalBox=FBox(FVector(-2220000,-2220000,-84),FVector(2220000,2220000,84));
    Ocean->SetProcMeshSection(0,Sheet);
    Ocean->RegisterComponent();
}
