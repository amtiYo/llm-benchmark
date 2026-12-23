#pragma once
#include "StageSet.h"
#include "Island.h"

struct FPlan
{
    FVector O, X, Y;
    float Angle;
    FPlan(FVector Center,float Yaw):O(Center),X(FRotator(0,Yaw,0).Vector()),Y(-X.Y,X.X,0),Angle(Yaw){}
    explicit FPlan(const FSite& S):O(S.Center),X(S.X),Y(S.Y),Angle(S.Heading){}
    FVector At(float U,float V,float Z=0) const { return O+X*U+Y*V+FVector(0,0,Z); }
    FPlan Child(float U,float V,float Z=0,float Yaw=0) const { return FPlan(At(U,V,Z),Angle+Yaw); }
    FTransform Pose(float U=0,float V=0,float Z=0,float Yaw=0,FVector Scale=FVector(1)) const
    {
        return FTransform(FRotator(0,Angle+Yaw,0),At(U,V,Z),Scale);
    }
};
enum class EMonument : uint8 { Hangar, Tower, Light, Chapel, Hospital, Fort, Passenger, Ship, Bastion, Hotel };
class FCivilWorks
{
public:
    FRaid& Raid;
    FStageSet& Set;
    FIsland& I;
    FRandomStream R;
    UMaterialInterface* Finish=nullptr;
    UMaterialInterface* Props=nullptr;
    TMap<FString,int32> Catalog;
    TMap<FString,int32> Record;
    int32 Site=-1;
    explicit FCivilWorks(FStageSet& InSet);
    void Develop();
    float Range(float A,float B) { return R.FRandRange(A,B); }
    int32 Int(int32 A,int32 B) { return R.RandRange(A,B); }
    bool Chance(float P=.5f) { return R.FRand()<P; }
    int32 Structure(const FPlan& Base,FVector Size);
    int32 Draw(const FString& Name,int32 Cut=0,bool Shadow=true);
    int32 Part(const FString& Name,const FPlan& Base,EStuff Type,float Health,int32 Section=-1,bool Support=false,
               int32 Cut=0,bool Shadow=true,FVector Scale=FVector(1));
    int32 Stock(const FString& Name,const FPlan& Base,int32 Section=-1);
    int32 Abandoned(const FPlan& P,int Kind=-1,int Livery=-1,bool Burnt=false);
    void Plant(const FPlan& P,int32 Variant=5,float Scale=1);
    void Supply(const FPlan& P,int32 Level=0,bool Open=false);
    void Motor(const FPlan& P,int32 Kind);
    void Door(const FPlan& P,bool Outer=true);
    void House(const FPlan& Base,int32 Width=3,int32 Depth=2,int32 Storeys=1,int32 Style=0,bool Flat=false,int32 Shop=-1);
    void Wall(const FPlan& Face,int32 Section,int32 Style,int32 Kind,bool Ground);
    void Furnish(const FPlan& P,int32 Section,int32 Width,int32 Depth,int32 Floor,int32 Style);
    void Town(const FSite& S);
    void PortoAlba(const FSite& S);
    void Frontage(const FPlan& Plane,int32 Parent,int32 Shop);
    void Rural(const FSite& S);
    void Post(const FPlan& P,int32 Mode=0);
    int32 Monument(const FPlan& Base,EMonument Kind,int32 Number=4);
    int32 Park(const FPlan& Base,int32 Kind);
    int32 Industrial(const FString& Name,const FPlan& Base);
    void Works(const FSite& S);
    void Terminal(const FPlan& P);
    void Yard(const FPlan& P);
    void Fort(const FPlan& P);
    void Bastion(const FSite& S);
    void Miralba(const FSite& S);
    void Quarry(const FPlan& P);
    void Estate(const FPlan& P);
    void Cape(const FPlan& P);
    void Signals(const FPlan& P);
    void Flood(const FPlan& P);
    void Harbor(const FSite& S);
    void Escort(const FPlan& Base);
    void Bridge(const FPlan& Start,float Run,float Rise);
    void Container(const FPlan& Base,int32 Count,bool Stack=true);
    void Staging(const FPlan& Base,int32 Style=0);
    void Airfield(const FSite& S);
    void Street(const FPlan& P,bool Marina,int Side,int32 Count);
    void Boundary(const FPlan& Face,int32 Count,int32 Type,bool Terrain=false);
    void PowerLine(const TArray<FVector>& Posts);
    void Waysides();
    void Wayfinding();
};
