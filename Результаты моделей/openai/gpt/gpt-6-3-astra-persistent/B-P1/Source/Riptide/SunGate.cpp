#include "TideWorld.h"
#include "Tuning.h"

namespace Tide
{
void FMatch::SunGate()
{
    auto* Shape=Prefabs.Find(TEXT("arch"));
    if(!Shape)return;
    FRandomStream Survey(NoiseBits(Seed+0x9ca32e81u));
    V BestP=V::ZeroVector,BestAxis=V::ForwardVector;
    double Top=-1.e6;
    int32 Plans=0;
    for(int I=0;I<390;++I)
    {
        V D=Dir(I*137.506+Survey.FRandRange(-4.f,4.f));
        double Length=1068.;
        while(Length>371.&&Height(D*Length)<.49)Length-=5.;
        if(Length<=371.)continue;
        V Shore=D*Length;
        V F=(D*.52+Normal(Shore).GetSafeNormal2D()*.48).GetSafeNormal2D();
        V P=Shore+F*23.;
        if(FMath::Max(FMath::Abs(P.X),FMath::Abs(P.Y))>1073.)continue;
        bool Good=true;
        double Nearby=1.e6;
        for(const auto& S:Sites)
        {
            double Space=V::Dist2D(P,S.Pos);
            if(Space<S.Size+99.){Good=false;break;}
            Nearby=FMath::Min(Nearby,Space);
        }
        if(!Good)continue;
        for(auto& Cross:Bridges)
        {
            V Offset=Local(P-Cross.Center,Cross.Axis);
            if(FMath::Abs(Offset.X)<Cross.Count*8.+103.&&FMath::Abs(Offset.Y)<118.){Good=false;break;}
        }
        if(!Good)continue;
        double Rough=0.,Balance=0.;
        for(int J=-2;J<=2&&Good;++J)
        {
            V Mid=P+Side(F)*(J*14.);
            double Shelf=Height(Mid-F*38.);
            double Mouth=Height(Mid);
            if(Mouth>1.3||Shelf< -1.7||Shelf>14.){Good=false;break;}
            Rough+=FMath::Abs(Shelf-2.27)*.62+FMath::Abs(Mouth+2.89)*.43;
            Balance+=FMath::Max(0.,Height(Mid-F*59.)-9.);
        }
        if(!Good)continue;
        TArray<int32> Close;
        Collect(P,66.,Close);
        if(!Close.IsEmpty())continue;
        ++Plans;
        double Cost=Survey.FRand()*4.1-Rough-Balance-FMath::Abs(Nearby-215.)*.046-P.Size2D()*.002;
        if(Cost>Top){Top=Cost;BestP=P;BestAxis=F;}
    }
    if(!Plans)return;
    FSite Site;Site.Type=9;Site.Category=TEXT("TIDAL GROTTO");Site.Name=TEXT("SUN GATE");
    Site.Pos=BestP;Site.Axis=BestAxis;Site.Direction=AngleTo(Site.Axis);Site.Size=46.;
    auto WorldP=[&](V LocalP){return Site.Pos+Rot(LocalP,Site.Axis);};
    auto CellId=[](double P){return FMath::Clamp(FMath::RoundToInt32((P+SeaExtent)/Cell),0,Cells);};
    for(int Y=CellId(Site.Pos.Y-95.);Y<=CellId(Site.Pos.Y+95.);++Y)
        for(int X=CellId(Site.Pos.X-95.);X<=CellId(Site.Pos.X+95.);++X)
        {
            V P=Local(V(X*Cell-SeaExtent,Y*Cell-SeaExtent,0)-Site.Pos,Site.Axis);
            double Weight=Step(-70.,-49.,P.X)*Step(53.,22.,P.X)*Step(54.,19.,FMath::Abs(P.Y));
            if(Weight<=0.)continue;
            auto& L=G(X,Y);
            Weight*=Step(.65,.02,L.Road);
            double Shelf=Mix(2.30,-3.36,Step(-25.,-11.,P.X));
            L.H=Mix(L.H,Shelf,Weight);
            L.Pad=FMath::Max<double>(L.Pad,Weight);
            L.Sand=Mix(L.Sand,.89,Weight);
            L.Rock=Mix(L.Rock,.21,Weight);
            L.Soil=Mix(L.Soil,.18,Weight);
        }
    const int Id=PlaceBuilding(TEXT("arch"),Site.Pos,Site.Direction,false);
    if(Id<0)return;
    int Base=Buildings[Id].Parts[0];
    Parts[Base].HP=1340.;
    if(Buildings[Id].Parts.Num()>1)Parts[Buildings[Id].Parts[1]].HP=565.;
    for(int I:{-1,1})Occlude(WorldP(V(I*29.,0.,0.)),13.6,.89);
    for(auto LocalP:Shape->Loot)
    {
        V P=WorldP(LocalP);
        int Chest=PlaceBuilding(TEXT("chest"),P,Site.Direction+(LocalP.Y>0.?90.:-90.),true);
        if(Chest>=0)
        {
            Parts[Base].Dependents.Add(Buildings[Chest].Parts[0]);
            Items.Last().Quality=2;
        }
    }
    Site.Entries.Add(WorldP(V(-38.3,1.,2.49)));
    Site.Entries.Add(WorldP(V(-40.,13.21,2.52)));
    V Lookout=WorldP(V(26.4,.15,0));
    Lookout.Z=Floor(Lookout,41.,.12)+.19;
    SpawnItem(ELoot::Blaster,Lookout,2,2);
    Site.Entries.Add(Lookout);
    SpawnItem(ELoot::Power,WorldP(V(-39.25,9.97,19.12)),0,0,45);
    // Keep an alternative to the seaward lookout on either approach.
    for(int I=0;I<2;++I)
    {
        V P=WorldP(I==0?V(-43.8,-4.1,.0):V(-18.9,3.8,.0));
        P.Z=Floor(P,41.,.14)+.18;
        SpawnItem(ELoot::Blaster,P,I==0?1:0,1);
        Site.Entries.Add(P);
    }
    V Brow=WorldP(V(3.41,.84,.0));
    Brow.Z=Floor(Brow,41.,.12)+.19;
    SpawnItem(ELoot::Armor,Brow,0,1,45);
    Sites.Add(MoveTemp(Site));
    UE_LOG(LogTemp,Display,TEXT("RIPTIDE Sun Gate %d candidate shores / %.1f %.1f"),Plans,BestP.X,BestP.Y);
}
}
