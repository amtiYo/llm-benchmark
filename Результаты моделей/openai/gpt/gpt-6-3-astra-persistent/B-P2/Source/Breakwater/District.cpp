#include "District.h"
#include "Raid.h"

FCivilWorks::FCivilWorks(FStageSet& InSet)
    :Raid(*InSet.Raid),Set(InSet),I(Raid.Island),R(Raid.Seed^0x50854)
{
    Finish=Raid.Surface(TEXT("Building"));
    Props=Raid.Equipment(TEXT("Kit"));
}

int32 FCivilWorks::Structure(const FPlan& Base,FVector Size)
{
    int32 Id=Set.Buildings.AddDefaulted();
    FStructure& Building=Set.Buildings[Id];
    Building.Half=Size*.5;
    Building.Center=Base.O+FVector(0,0,Building.Half.Z);
    Building.Yaw=Base.Angle;
    float Radius=FMath::Min(Size.X,Size.Y)*.66;
    for(int32 X=0;X<3;X++)
    for(int32 Y=0;Y<3;Y++)
        Set.CastShade(Base.At(.28*Size.X*(X-1),.28*Size.Y*(Y-1)),Radius,Size.Z);
    return Id;
}
int32 FCivilWorks::Draw(const FString& Name,int32 Cut,bool Shadow)
{
    if(const int32* Found=Catalog.Find(Name)) return *Found;
    int32 Id=Set.Batch(Name,Finish,Cut,Shadow);
    Catalog.Add(Name,Id);
    return Id;
}
int32 FCivilWorks::Part(const FString& Name,const FPlan& Base,EStuff Type,float Health,int32 Section,bool Support,
                       int32 Cut,bool Shadow,FVector Scale)
{
    FStamp Mark=Set.Place(Draw(Name,Cut,Shadow),Base.Pose(0,0,0,0,Scale));
    return Set.Piece(Mark,Type,Health,Section,Support);
}

int32 FCivilWorks::Stock(const FString& Name,const FPlan& Base,int32 Section)
{
    if(Name==TEXT("Car") || Name==TEXT("Wreck")) return Abandoned(Base,-1,-1,Name==TEXT("Wreck"));
    struct FInfo
    {
        const TCHAR* Key;
        FVector Size;
        EStuff Kind;
        float Hitpoints;
    };
    static const FInfo Bounds[]={
#include "../../Art/World/PropBounds.inl"
    };
    int32 Id=-1;
    if(const int32* Existing=Record.Find(Name)) Id=*Existing;
    else
    {
        for(int32 K=0;K<UE_ARRAY_COUNT(Bounds);++K) if(Name==Bounds[K].Key) {Id=K;break;}
#if WITH_EDITOR
        if(!FPaths::FileExists(FPaths::ProjectContentDir()/TEXT("Art")/(TEXT("SM_Kit")+Name+TEXT(".uasset")))) Id=-1;
#endif
        Record.Add(Name,Id);
    }
    if(Id<0) return -1;
    const auto& Data=Bounds[Id];
    const FVector Span=Data.Size;
    float Max=Span.GetMax();
    int32 Cut=Max>320?88000:(Max>130?40300:19800);
    int32 Group=Set.Batch(TEXT("Kit")+Name,Props,Cut,Max>74);
    const int32 P=Set.Piece(Set.Place(Group,Base.Pose()),Data.Kind,Data.Hitpoints,Section);
    if(Name==TEXT("Tent"))
    {
        for(int S:{-1,1}) for(int T:{-1,1})
            Set.Box(P,Base.At(249*S,299*T,119),{6,6,119},Base.Angle);
        Set.Box(P,Base.At(0,0,255),{264,315,27},Base.Angle);
    }
    else if(Name==TEXT("Light"))
    {
        Set.Box(P,Base.At(0,0,65),{69,69,65},Base.Angle);
        Set.Box(P,Base.At(0,0,336),{7,7,212},Base.Angle);
    }
    else if(Name==TEXT("Lamp"))
        Set.Box(P,Base.At(0,0,251),{9,9,251},Base.Angle);
    else if(Name==TEXT("Rebar"))
        Set.Box(P,Base.At(0,0,23),{40,129,23},Base.Angle);
    else if(Name!=TEXT("Bike") && Name!=TEXT("Trash") && Name!=TEXT("Gate"))
        Set.Box(P,Base.At(0,0,Span.Z*.486),Span*FVector(.487,.484,.485),Base.Angle);
    if(Section<0 && Span.Z>38 && Base.O.Z-I.Ground(Base.O)<61)
        Set.CastShade(Base.O,FMath::Max(169.f,float(Span.Size2D()*.61)),Span.Z);
    return P;
}
void FCivilWorks::Plant(const FPlan& P,int32 Variant,float Scale)
{
    Set.Tree(Variant,I.Snap(P.O),P.Angle+Range(-180,180),Scale,Range(.92,1.1));
}
void FCivilWorks::Supply(const FPlan& P,int32 Level,bool Open)
{
    Set.Supplies.Add({P.O,P.Angle,Site,Level,Open});
}
void FCivilWorks::Motor(const FPlan& P,int32 Kind)
{
    Set.Parking.Add({P.O,P.Angle,Site,Kind,false});
}
void FCivilWorks::Door(const FPlan& P,bool Outer)
{
    Set.Portals.Add({P.O,P.Angle,Site,0,Outer});
}

void FCivilWorks::Develop()
{
    for(Site=0;Site<I.Sites.Num();++Site)
    {
        const FSite& S=I.Sites[Site];
        switch(S.Type)
        {
        case EPort::Resort: Miralba(S);break;
        case EPort::Bastion: Bastion(S);break;
        case EPort::Town:
        case EPort::Marina: Town(S); break;
        case EPort::Ferry: PortoAlba(S); break;
        case EPort::Airfield: Airfield(S); break;
        case EPort::Hospital:
        case EPort::Farm:
        case EPort::Checkpoint: Rural(S); break;
        default: Works(S); break;
        }
        if(S.Coastal()) Harbor(S);
    }
    Site=-1;
    Waysides();
    Wayfinding();
}
void FStageSet::Districts()
{
    FCivilWorks Works(*this);
    Works.Develop();
    UE_LOG(LogTemp,Display,TEXT("Breakwater | %d supply points, %d vehicle bays, %d portals"),
        Supplies.Num(),Parking.Num(),Portals.Num());
}
