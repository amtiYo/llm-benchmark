#pragma once
#include "CoreMinimal.h"

class UMaterialInstanceDynamic;
class UProceduralMeshComponent;
class UTexture2D;
class FRaid;

enum class EPort : uint8
{
    Arsenal, Marina, Refinery, Lighthouse, Citadel, Quarry, Town, Relay, Vineyard, Airfield, Farm, Checkpoint, Hospital, Ferry, Bastion, Resort
};

struct FSite
{
    static constexpr float HotelSill=6;
    EPort Type=EPort::Farm;
    FString Name;
    FVector Center=FVector::ZeroVector;
    FVector X=FVector::ForwardVector;
    FVector Y=FVector::RightVector;
    float ExtentX=0, ExtentY=0;
    float Heading=0;
    bool Coastal() const { return Type<=EPort::Lighthouse || Type==EPort::Ferry; }
    FVector At(float U,float V,float Z=0) const { return Center+U*X+V*Y+FVector(0,0,Z); }
    FVector2D ToLocal(const FVector& P) const { return { (P-Center)|X,(P-Center)|Y }; }
};

// Through roads occupy the first segment of the ordered track list.
constexpr int32 TownRoadCount=11;

// Both landing quays are level with the road. The same span dimensions
// also drive the channel cut, traffic, structural supports and chart.
struct FStrait
{
    int32 Site=-1;
    int32 Before=2,After=2;
    float Heading=0;
    FVector Landing=FVector::ZeroVector;
    static constexpr float Throat=3550.f;
    float Length() const { return (Before+After+2)*2400.f; }
    float Hinge() const { return 1200.f+Before*2400.f; }
    FVector At(float U,float V=0,float Z=0) const { return Landing+FRotator(0,Heading,0).RotateVector({U,V,Z}); }
};

struct FTrack
{
    TArray<FVector> Path;
    TArray<float> Station;
    FVector Point(float Distance,int& Segment) const
    {
        Segment=FMath::Clamp(Segment,1,Station.Num()-1);
        while(Segment+1<Station.Num() && Distance>Station[Segment]) ++Segment;
        while(Segment>1 && Distance<Station[Segment-1]) --Segment;
        const float Length=Station[Segment]-Station[Segment-1];
        return FMath::Lerp(Path[Segment-1],Path[Segment],FMath::Clamp((Distance-Station[Segment-1])/FMath::Max(.01f,Length),0.f,1.f));
    }
};
struct FCell
{
    float H=-1800, Road=8000, Along=0, Side=8000;
    uint16 Segment=0;
    uint8 Route=255, Paint=0;
    uint8 Soil=0, Rock=0, Hay=0, Occlusion=255;
    uint8 Burn=0, Shade=255, Urban=0, Reserved=0;
};
struct FTile
{
    UProceduralMeshComponent* Mesh=nullptr;
    int32 Step=0;
    FVector Center=FVector::ZeroVector;
    bool bUpdate=false;
};

class FIsland
{
public:
    static constexpr int32 Cells=1536;
    static constexpr int32 TileSize=64;
    static constexpr int32 Width=Cells+1;
    static constexpr int32 Count=Cells/TileSize;
    static constexpr float Grid=150.f;
    static constexpr float Extent=Cells*Grid*.5f;
    static constexpr float TileSpan=TileSize*Grid;
    static constexpr float Center=Cells*.5f;
    static int32 Index(int32 X,int32 Y) { return X+Y*Width; }
    static int32 Bin(float X){return FMath::Clamp(FMath::RoundToInt(X/Grid+Center),0,Cells);}
    static float Coord(int32 X){ return (X-Center)*Grid; }

    int32 Seed=0;
    TArray<FCell> Samples;
    TArray<FSite> Sites;
    TArray<FTrack> Roads;
    TArray<FTile> Tiles;
    FStrait Strait;
    UMaterialInstanceDynamic* Terrain=nullptr;
    UMaterialInstanceDynamic* Water=nullptr;
    UProceduralMeshComponent* Ocean=nullptr;
    UTexture2D* DepthMap=nullptr;

    void Generate(int32 NewSeed);
    void Draw(FRaid& Match,const FVector& View);
    void Detail(const FVector& View,int32 Budget=3);
    void Carve(FVector Point,float Radius,float Power);
    void Shade(FVector Point,float Radius,float Amount,bool Far=false);
    FCell& At(int32 X,int32 Y) { return Samples[Index(X,Y)]; }
    const FCell& At(int32 X,int32 Y) const { return Samples[Index(X,Y)]; }
    const FCell& Sample(const FVector& P) const { return At(Bin(P.X),Bin(P.Y)); }
    float H(int32 X,int32 Y) const { return At(FMath::Clamp(X,0,Cells),FMath::Clamp(Y,0,Cells)).H; }
    float Ground(double X,double Y) const;
    float Ground(const FVector& P) const {return Ground(P.X,P.Y);}
    FVector Snap(FVector P,float Lift=0) const { P.Z=Ground(P)+Lift; return P; }
    FVector Normal(const FVector& P) const;
    float LaneDistance(FVector P) const;
    float Noise(float X,float Y,uint32 Salt=0) const;

    bool ClearTerrain(const FVector& A,const FVector& B,float Extra=0) const;
    static float Swell(FVector P,float T);
    int32 Nearest(const FVector& P,bool NamedOnly=true) const;
private:
    FRandomStream Random;
    void Plan();
    void Causeway(float Angle);
    void LinkBattery();
    void LinkResort();
    void Grade(FSite Site);
    void Route(FVector A,FVector B,bool Local=false);
    void Roadbeds();
    void Coat();
    void Remesh(int32 Id,int32 Stride);
    void Sea(FRaid& Match);
    void Mainland(FRaid& Match);
    int32 TargetStride(int32 Id,const FVector& View) const;
};
