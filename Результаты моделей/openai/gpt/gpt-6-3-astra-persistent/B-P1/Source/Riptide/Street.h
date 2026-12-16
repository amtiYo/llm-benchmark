#pragma once
#include "TideWorld.h"

namespace Tide::Street
{
inline bool Patch(const FMatch& World,V P,V F,double HalfX,double HalfY)
{
    if(FMath::Abs(World.Height(P)-P.Z)>.106)return false;
    for(double X:{-HalfX,HalfX})for(double Y:{-HalfY,HalfY})
        if(FMath::Abs(World.Height(P+F*X+Side(F)*Y)-P.Z)>.13)return false;
    return true;
}

// Reserve the run-up as well as the solid stair. A shop may be clear of
// the building's foundation but have a counter or post across its entry.
inline bool EntryClear(const FMatch& World,V P,V F,double HalfX,double HalfY)
{
    if(World.SpringPart>=0)
        for(const auto& Site:World.Sites)if(Site.Type==7&&V::DistSquared2D(P,Site.Pos)<67.*67.)
        {
            V D=Local(P-Site.Pos,Site.Axis);
            double A=FMath::Abs(F|Site.Axis),B=FMath::Abs(F|Side(Site.Axis));
            for(V Entrance:{V(-15.,8.9,0.),V(19.5,12.6,0.),V(-22.,-12.2,0.)})
                if(FMath::Abs(D.X-Entrance.X)<1.77+A*HalfX+B*HalfY&&
                   FMath::Abs(D.Y-Entrance.Y)<4.21+B*HalfX+A*HalfY)return false;
        }
    for(const auto& Stair:World.Stairs)
    {
        if(Stair.Landings.IsEmpty()||V::DistSquared2D(P,Stair.Base)>60.*60.)continue;
        V D=Local(Stair.Landings[0].P-P,F);
        if(FMath::Abs(D.X)<HalfX+1.12&&FMath::Abs(D.Y)<HalfY+1.12)return false;
    }
    return true;
}

// Lot dimensions are measured in the building's frame. Larger roadside
// pieces get extra space to keep boarding, doorways and corners clear.
inline bool Vacant(const FMatch& World,V P,V F,double HalfX,double HalfY)
{
    if(!Patch(World,P,F,HalfX,HalfY)||!EntryClear(World,P,F,HalfX,HalfY))return false;
    TArray<int32> Near;
    World.Collect(P,FMath::Sqrt(HalfX*HalfX+HalfY*HalfY),Near);
    for(int Id:Near)
    {
        const auto& Box=World.Boxes[Id];
        if(Box.Center.Z-Box.Ext.Z>P.Z+3.89||Box.Center.Z+Box.Ext.Z<P.Z-.09)continue;
        V Offset=Local(Box.Center-P,F);
        double A=FMath::Abs(Box.Axis|F),B=FMath::Abs(Box.Axis|Side(F));
        if(FMath::Abs(Offset.X)<HalfX+A*Box.Ext.X+B*Box.Ext.Y&&
           FMath::Abs(Offset.Y)<HalfY+B*Box.Ext.X+A*Box.Ext.Y)return false;
    }
    for(const auto& U:World.Rides)
    {
        V Delta=Local(U.P-P,F);
        double Pad=U.Kind==EVehicle::Jet?5.4:U.Kind==EVehicle::Bike?1.54:2.22;
        if(FMath::Abs(Delta.X)<HalfX+Pad&&FMath::Abs(Delta.Y)<HalfY+Pad)return false;
    }
    return true;
}

inline void Shops(FMatch& World,int I)
{
    if(!World.Prefabs.Contains(TEXT("cafe")))return;
    const auto& Site=World.Sites[I];
    bool Plaza=Site.Type==4||Site.Type==0;
    bool Work=Site.Type==1||Site.Type==7||Site.Type==5;
    // Keep this stream separate from the island survey.
    auto Previous=World.RNG;
    World.RNG.Initialize(NoiseBits(uint32(World.Seed)+I*47021u));
    auto Place=[&](const TCHAR* Name,double Depth,double ClearX,double ClearY,bool Stock,double Preference)
    {
        int32 Count=FMath::FloorToInt(Site.Size*.78/5.);
        int32 Span=2*Count+1;
        V Choice=V::ZeroVector;
        int SideChoice=0;
        double Best=-1.e6;
        for(int Sign:{1,-1})for(int J=0;J<Span;++J)
        {
            double Front=5.*(J-Count);
            V P=Site.Pos+Rot(V(Front,Sign*Depth,0.),Site.Axis);
            double Score=World.Rand(0.,2.8)-FMath::Abs(Front-Preference)*.067;
            if(Score<Best||!Vacant(World,P,Side(Site.Axis)*Sign,ClearX,ClearY))continue;
            Best=Score;Choice=P;SideChoice=Sign;
        }
        if(!SideChoice)return;
        World.PlaceBuilding(Name,Choice,Site.Direction+SideChoice*90.,Stock);
    };
    if(Plaza)Place(TEXT("cafe"),9.75,2.38,3.38,true,5.);
    if(Plaza||Work||Site.Type==6)Place(TEXT("shelter"),8.63,1.42,3.04,true,-13.);
    if(!Work&&Site.Type!=3)Place(TEXT("bikes"),8.79,1.26,1.96,false,17.);
    if(!Work)
    {
        for(int L=0;L<4;++L)
        {
            int Sign=World.Rand()>.5?1:-1;
            double X=5.*World.RNG.RandRange(-5,5);
            V Spot=Site.Pos+Rot(V(X,Sign*9.74,0.),Site.Axis);
            if(!Vacant(World,Spot,Side(Site.Axis)*Sign,1.53,3.05))continue;
            World.PlaceBuilding(TEXT("fence"),Spot,Site.Direction+Sign*90.,false);
        }
    }
    World.RNG=Previous;
}

inline void Verge(FMatch& World)
{
    if(!World.Prefabs.Contains(TEXT("walk")))return;
    int Commerce=0,Footpaths=0,Leaves=0;
    for(int I=0;I<World.Sites.Num();++I)
    {
        const auto& Site=World.Sites[I];
        if(Site.Type>=8||Site.Type==5)continue;
        bool Beach=Site.Type==0||Site.Type==2||Site.Type==4;
        const double Span=Site.Size*.78;
        V Across=Side(Site.Axis);
        uint32 Bits=NoiseBits(World.Seed+I*73u);
        auto Spot=[&](double X,double Y){return Site.Pos+Rot(V(X,Y,.0),Site.Axis);};
        for(int Sign:{-1,1})
        {
            V F=Across*Sign;
            double Yaw=Site.Direction+Sign*90.;
            int Half=FMath::FloorToInt(Span/5.);
            for(int K=-Half;K<=Half;++K)
            {
                double X=5.*K;
                uint32 Key=NoiseBits(Bits+uint32(K*31+Sign*337));
                V P=Spot(X,Sign*6.05);
                if(!Patch(World,P,F,1.2,2.5))continue;
                bool Drive=K==-Half||K==Half||K%4==0;
                V Approach=Spot(X,Sign*9.57);
                bool Brick=Beach&&(FMath::Abs(X)<16.||Site.Type==4);
                const TCHAR* Kind=Drive?TEXT("walk_drop"):Brick?TEXT("walk_brick"):
                    (K+I+Sign)%3==0?TEXT("walk_drain"):TEXT("walk");
                int Id=World.PlaceBuilding(Kind,P,Yaw,false);
                if(Id<0)continue;
                ++Footpaths;
                int Support=World.Buildings[Id].Parts[0];
                if(Drive&&Patch(World,Approach,F,2.4,1.8))
                    World.PlaceBuilding(TEXT("apron"),Approach,Yaw,false);
                if(!Drive&&Hash(Key)<.31)
                {
                    V Drift=P+Site.Axis*(Hash(Key+2)-.5)+F*(Hash(Key+1)*.52-.26)+Z(.149);
                    int Scatter=World.PlaceBuilding(Hash(Key+4)<.46?TEXT("fronds"):TEXT("litter"),Drift,Yaw+Hash(Key+5)*17.-8.,false);
                    if(Scatter>=0)World.Parts[Support].Dependents.Add(World.Buildings[Scatter].Parts[0]);
                }
                if(Drive||Site.Type==3||Hash(Key+11)>.58)continue;
                V Planter=P+F*(2.37+.66*Hash(Key+8));
                if(Vacant(World,Planter,F,.87,1.87))
                {
                    World.PlaceBuilding(TEXT("thicket"),Planter,Yaw+Hash(Key+12)*11.-5.,false);
                    ++Leaves;
                }
            }
        }
        // Dress the blind corners of the wider buildings. Locate a supporting
        // shape so the vines disappear with their own section of the wall.
        const int BuildingsBefore=World.Buildings.Num();
        for(int J=0;J<BuildingsBefore;++J)
        {
            const auto& House=World.Buildings[J];
            if(V::DistSquared2D(House.P,Site.Pos)>FMath::Square(Site.Size))continue;
            if(House.Name==TEXT("shelter")||House.Name==TEXT("cafe")||House.Name==TEXT("bikes"))++Commerce;
            if(House.Walls<2||Hash(Bits+J*539)>.76)continue;
            int Part=-1;
            V At=V::ZeroVector,Inward=V::ForwardVector;
            double Highest=0.;
            for(int Section:House.Parts)
            {
                const auto& Piece=World.Parts[Section];
                if(Piece.Kind!=EPart::Wall)continue;
                for(int BoxId:Piece.Shapes)
                {
                    const auto& B=World.Boxes[BoxId];
                    if(B.Center.Z-B.Ext.Z>House.P.Z+.79||B.Center.Z+B.Ext.Z<House.P.Z+2.74)continue;
                    double Length=FMath::Max(B.Ext.X,B.Ext.Y);
                    if(Length<1.67)continue;
                    double Score=Length+Hash(Bits+BoxId)*3.1;
                    if(Score<Highest)continue;
                    V Axis=B.Ext.X>B.Ext.Y?Side(B.Axis):B.Axis;
                    if(((House.P-B.Center)|Axis)<0.)Axis=-Axis;
                    V Q=B.Center-Axis*(FMath::Min(B.Ext.X,B.Ext.Y)+.32);
                    Q.Z=House.P.Z;
                    if(FMath::Abs(World.Height(Q)-Q.Z)>.085)continue;
                    if(V::DistSquared2D(Q,House.P)<4.8*4.8)continue;
                    Highest=Score;At=Q;Inward=Axis;Part=Section;
                }
            }
            if(Part<0||!EntryClear(World,At,Inward,.4,1.22))continue;
            int Vine=World.PlaceBuilding(TEXT("vines"),At,AngleTo(Inward),false);
            if(Vine>=0){World.Parts[Part].Dependents.Add(World.Buildings[Vine].Parts[0]);++Leaves;}
        }
    }
    UE_LOG(LogTemp,Display,TEXT("RIPTIDE streets %d pavement panels, %d shops and stops, %d plantings"),Footpaths,Commerce,Leaves);
}
}
