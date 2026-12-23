#pragma once
#include "CoreMinimal.h"

class FRaid;
class UInstancedStaticMeshComponent;
class UMaterialInterface;
class UPointLightComponent;
class FIsland;

// Visual handles are independent of gameplay. Blowing away a wall never changes
// another instance's index, the path planner and the renderer can share a piece.
struct FStamp
{
    int32 Batch=-1;
    int32 Index=-1;
    bool Valid() const { return Batch>=0 && Index>=0; }
};
struct FRenderGroup
{
    FString Name;
    UMaterialInterface* Material=nullptr;
    UInstancedStaticMeshComponent* Primitive=nullptr;
    TArray<FTransform> Instances;
    TMap<int32,TArray<FStamp>> Accessories;
    int32 CullDistance=0;
    bool Shadow=true;
    bool Pending=false;
};
enum class EStuff : uint8
{
    Soil, Rock, Tree, Shrub, Timber, Plaster, Concrete, Roof, Metal, Cloth, Glass, Fuel, Plank, Stone, Pavement, Sandbag, Wheel
};
struct FPiece
{
    FStamp Stamp;
    EStuff Type=EStuff::Concrete;
    float Health=0;
    int32 Structure=-1;
    int32 First=-1, Count=0;
    bool Broken=false;
    bool Bearing=false;
};
struct FStructure
{
    TArray<int32> Parts;
    TArray<FIntPoint> Links;
    FStamp Distant;
    // Some buildings swap only the fitted shop, keeping the house shell.
    int32 ProxyFirst=0,ProxyEnd=MAX_int32;
    bool Damaged=false, Simple=false;
    FVector Center=FVector::ZeroVector;
    FVector Half=FVector::ZeroVector;
    float Yaw=0;
    int32 Supports=0, Lost=0;
    bool Fallen=false, Fabric=false, Crossing=false;
};

// Z-aligned oriented volumes. RampZ is the rise per cm along local X, used
// by stairs, inclined roofs, boat launches and the crawlable sides of rocks.
struct FBarrier
{
    FVector Center=FVector::ZeroVector;
    FVector Half=FVector::ZeroVector;
    float C=1, S=0, RampZ=0;
    int32 Piece=-1;
    FVector Rotate(FVector P) const { return {P.X*C-P.Y*S,P.X*S+P.Y*C,P.Z}; }
    FVector Unrotate(FVector P) const { return {P.X*C+P.Y*S,-P.X*S+P.Y*C,P.Z}; }
    FVector Local(const FVector& P) const { return Unrotate(P-Center); }
    double High(double X) const { return Center.Z+Half.Z+FMath::Clamp(X,-Half.X,Half.X)*RampZ; }
    double Low(double X) const { return Center.Z-Half.Z+FMath::Clamp(X,-Half.X,Half.X)*RampZ; }
    bool Intersect(FVector A,FVector D,double Radius,double& Time,FVector& N) const;
};
struct FTrooper;
struct FBridgeBay
{
    int32 Lane[2]={-1,-1};
    int32 Frame=-1;
    FTransform Pose=FTransform::Identity;
    FStamp Face[2][3];
    bool Shown[2][3]={};
};
struct FDrawBridge
{
    FTransform Span=FTransform::Identity;
    FVector Handle[2]={};
    FStamp SwitchLight[2][3];
    int32 Panel[2]={-1,-1},Part[8]={};
    int32 Signal[2]={-1,-1};
    int32 First=-1,Last=-1;
    int32 Focus=-1;
    float Gate=1,Open=0,Travel=0,Traffic=1;
    float Start=-100,Delay=0,Bell=-1;
    bool Rising=false,Moving=false,Fracture=false,Lost=false;
    int32 Lamps=2;
    TArray<FBridgeBay> Bays;
    int32 Near(const FRaid& R,const FTrooper& S) const;
    void Switch(FRaid& R,int32 End);
    void Step(FRaid& R,float Dt);
    void Position(FRaid& R,bool Begin=false);
    void Fragments(FRaid& R);
    bool Ready() const { return First>=0; }
    bool Passable() const { return !Lost && Open<.12f && Gate>.29f; }
};

struct FGroundCover
{
    UInstancedStaticMeshComponent* Mesh=nullptr;
    FIntPoint Key{MAX_int32,MAX_int32};
    int32 Variant=-1;
};
struct FSurfaceHit
{
    float Fraction=1;
    int32 Piece=-1;
    int32 Volume=-1;
    FVector Point=FVector::ZeroVector;
    FVector Normal=FVector::UpVector;
    EStuff Type=EStuff::Soil;
};

// Body path through a hatch. Positions are those of the feet, not the rungs.
struct FAscent
{
    FVector Start, Top, Exit, Face;
    float Radius=110;
    int32 Piece=-1, Deck=-1, Site=-1;
    float Reach=60, Rung=30.5f;
    bool Boarding=false;
    float Height() const { return float(Top.Z-Start.Z); }
};
struct FConcourse
{
    struct FRun
    {
        FVector Foot,Head;
    };
    TArray<FRun> Stairs;
    TArray<FVector> Doors;
    int32 Building=-1;
    FTransform Site=FTransform::Identity;
    FVector Half=FVector::ZeroVector;
    bool Contains(FVector Point) const
    {
        FVector Q=Site.InverseTransformPosition(Point);
        return FMath::Abs(Q.X)<Half.X+352 && FMath::Abs(Q.Y)<Half.Y+352 && Q.Z>=-139 && Q.Z<Half.Z*2+71;
    }
    bool High(FVector Point) const {return Point.Z-Site.GetLocation().Z>255;}
};
struct FOrbit
{
    int32 Piece=-1;
    float Speed=0;
    FVector Axis=FVector::UpVector;
};
struct FElectrics
{
    UPointLightComponent* Bulb=nullptr;
    int32 Socket=-1,Power=-1;
    float Distance=16200;
};
struct FExteriorLight
{
    FVector Point,Axis;
    FColor Color;
    float Size;
    int32 Socket;
    uint8 Type;
};
struct FRoadVehicle
{
    FStamp Model[4];
    FVector Smoke,Heat;
    float LostAt=-200,LastFlame=-100,Capacity=1;
    int32 Kind=-1,Current=-1;
    bool Burnt=false;
};
class FStageSet;
struct FNavalBattery
{
    FTransform Berth=FTransform::Identity;
    FStamp Close,Distant,Turret,Gun,Radar;
    int32 Hull=-1,Tower=-1,Barrel=-1,Site=-1;
    float Yaw=37, Pitch=15, Fire=-80, Next=0, Heading=60;
    float Elevation=24;
    FVector AimAt=FVector::ZeroVector;
    bool Trained=false;
    bool Simple=false;
    void Display(FStageSet& Set,const FVector& Eye,float Time);
};
struct FAnchor
{
    FVector Position=FVector::ZeroVector;
    float Yaw=0;
    int32 Site=-1;
    int32 Type=0;
    bool Exposed=false;
};
class FStageSet
{
public:
    FRaid* Raid=nullptr;
    TMap<FString,int32> GroupIds;
    TArray<FRenderGroup> Groups;
    TArray<FPiece> Pieces;
    TArray<FBarrier> Barriers;
    TArray<FStructure> Buildings;
    TArray<FAnchor> Supplies,Parking,Portals;
    TArray<FAscent> Ladders;
    TArray<FConcourse> Concourses;
    TMultiMap<int32,int32> Carried;
    void Bear(int32 Base,int32 Above){if(Base>=0 && Above>=0) Carried.Add(Base,Above);}
    TArray<FOrbit> Rotors;
    TArray<FElectrics> Lamps;
    TArray<FExteriorLight> Beacons;
    void ShoreLighting();
    TMap<int32,FRoadVehicle> RoadFleet;
    void Burn(int32 Id,FRoadVehicle& Vehicle,int32 From);
    void Parked(const FVector& Eye);
    void SettleCars(const FVector& Center,float Range);
    FNavalBattery Escort;
    FDrawBridge Viaduct;
    TArray<int32> DistantBlocks;
    TArray<FGroundCover> Meadows;
    UMaterialInterface* Grass=nullptr;
    TArray<int32> Changed;
    FRandomStream Stream;
    int32 Mature[8]={};
    static constexpr int32 Bins=128;
    static constexpr float Width=1800;
    static constexpr float Half=Width*Bins*.5f;
    static int32 Cell(double V) { return FMath::Clamp(int32((V+Half)/Width),0,Bins-1); }
    static int32 GridId(int32 X,int32 Y){ return Y*Bins+X; }
    TArray<TArray<int32>> Hash;

    void Build(FRaid& Match);
    void Assemble();
    int32 Batch(const FString& Name,UMaterialInterface* Material,int32 Cull=0,bool Shadow=true);
    FStamp Place(int32 BatchId,const FTransform& Pose);
    const FTransform& Pose(FStamp Stamp) const { return Groups[Stamp.Batch].Instances[Stamp.Index]; }
    void Remove(FStamp Stamp);
    void Update(FStamp Stamp,const FTransform& Next);
    void Animate(const FVector& Eye,float Time);
    void Attach(FStamp Root,FStamp Child) { Groups[Root.Batch].Accessories.FindOrAdd(Root.Index).Add(Child); }
    bool Sound(int32 Part) const { return Part<0 || (Pieces.IsValidIndex(Part) && !Pieces[Part].Broken); }
    void Flush();
    int32 Piece(FStamp Stamp,EStuff Type,float Health,int32 Building=-1,bool Bearing=false);
    int32 Box(int32 Part,const FVector& Center,const FVector& HalfSize,float Yaw,float Rise=0);
    int32 Solid(int32 BatchId,FTransform Pose,FVector Size,EStuff Type,float Health,int32 Building=-1,bool Bearing=false);
    void CastShade(FVector Point,float Radius,float Height);
    int32 Tree(int32 Variant,FVector Point,float Yaw,float Scale,float Tall=1);
    void Forest();
    void Stones();
    void Districts();
    void StreamCover(const FVector& View,int32 Budget=4);
    void GrassTile(FGroundCover& Tile,FIntPoint Key);
    void Scorch(const FVector& Point,float Radius);

    // Every box is inserted in each overlapping grid square. Repeated visits
    // are harmless for distance tests. Gather() returns unique piece IDs.
    template <class F>
    void Nearby(const FVector& P,float Radius,F&& Visitor) const
    {
        const int32 LoX=Cell(P.X-Radius),HiX=Cell(P.X+Radius);
        const int32 LoY=Cell(P.Y-Radius),HiY=Cell(P.Y+Radius);
        for(int32 Y=LoY;Y<=HiY;++Y)
        for(int32 X=LoX;X<=HiX;++X)
        for(int32 Id:Hash[GridId(X,Y)])
        {
            const FBarrier& Shape=Barriers[Id];
            if(!Pieces[Shape.Piece].Broken) Visitor(Id,Shape);
        }
    }
    void Gather(const FVector& Pos,float Radius,TArray<int32>& Out) const;
    bool Sweep(const FVector& A,const FVector& B,FSurfaceHit& Hit,float Radius=0,int32 Ignore=-1) const;
    bool Sight(const FVector& A,const FVector& B,int32 Ignore=-1) const;
    double Floor(const FVector& P,float Radius,float Ceiling,int32* Part=nullptr) const;
    bool Room(const FVector& P,float Radius,float Height,int32 Ignore=-1) const;
    bool Resolve(FVector& P,float Radius,float Height,float Step,FVector* Impulse=nullptr,int32* Part=nullptr) const;
};
