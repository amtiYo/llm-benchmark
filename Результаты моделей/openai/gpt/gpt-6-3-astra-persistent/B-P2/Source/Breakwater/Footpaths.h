#pragma once
#include "CoreMinimal.h"

class FRaid;
struct FBarrier;
struct FConcourse;

struct FRouteNode
{
    int32 Cell;
    int32 Parent;
    float Z;
    float Cost;
    bool Closed;
};
struct FRouteChoice
{
    float Total;
    int32 Node;
    bool operator<(const FRouteChoice& Other) const {return Total<Other.Total;}
};
struct FRouteShelf
{
    int32 Next;
    float Low,High;
    int32 Ramp;
};
struct FRouteColumn
{
    float Ground;
    int32 First;
};

// Route planning is hierarchical. A shared low-resolution cost field handles
// long journeys. Each short walk gets an up-to-date layered raster from the
// actual collision boxes so ramps, rooms and breached walls stay navigable.
class FFootpaths
{
    static constexpr int32 Half=56;
    static constexpr int32 Count=Half*2+1;
    static constexpr int32 Deck=Count*Count;
    static constexpr int32 Layers=12;
    static constexpr int32 Pitch=42;
    TArray<uint8> Cost,Macro;
    TArray<int32> Locator;
    TArray<uint32> Visited;
    TArray<FRouteNode> Nodes;
    TArray<FRouteChoice> Frontier;
    TArray<FRouteColumn> Columns;
    TArray<FRouteShelf> Shelves;
    TArray<FVector> TempPath;
    FVector Base=FVector::ZeroVector;
    FRaid* Raid=nullptr;
    uint32 Version=0;
    void Stamp(const FBarrier& Barrier,int32 West,int32 North,int32 East,int32 South);
    void Window(FVector P);
    bool Scan(int32 Index,float Height,float& Surface,int32& Tier,float& Rate) const;
    bool Search(bool Street,int32 Start,FVector From,FVector To,TArray<FVector>& Out,float ExitRange,bool Wide=false,bool Motor=false);
    int32 SnapCell(FVector Pos) const;
    bool Leg(FVector A,FVector B,TArray<FVector>& Out,float Tolerance);
    bool Concourse(const FConcourse& Hub,FVector A,FVector B,TArray<FVector>& Out,float Tolerance);
    bool Stairs(FVector A,FVector B,TArray<FVector>& Out,float Tolerance);
public:
    TArray<FVector> Beaches;
    int32 Budget=3;
    int32 Routes=0,Detours=0,Partial=0,Expanded=0;
    float Peak=0,Total=0;
    void Bake(FRaid& Match);
    void Span();
    void Invalidate(FVector Point,float Range);
    bool Wheels(FVector From,FVector To,TArray<FVector>& Out);
    bool Coarse(FVector From,FVector To,TArray<FVector>& Out);
    bool Clear(FVector A,FVector B,float Radius=31) const;
    bool ShortTrip(FVector A,FVector& B) const;
    bool InHotel(FVector Point,bool Upstairs=false) const;
    void CheckHotel();
    bool Walk(FVector A,FVector B,TArray<FVector>& Out,float Tolerance=68);
};
