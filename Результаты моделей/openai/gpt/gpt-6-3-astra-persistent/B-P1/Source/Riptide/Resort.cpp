#include "TideWorld.h"
#include "Tuning.h"

namespace Tide
{
// Find a sheltered, open beach with the main building facing the water.
// The campus is a flat oblong with a walkable slope to the tide line.
// Use a private random stream so that rejected lots don't change the forests.
void FMatch::Resort()
{
    const FPrefab* Hotel=Prefabs.Find(TEXT("hotel"));
    if(!Hotel||Hotel->Models.Num()!=14)return;
    FRandomStream Survey(NoiseBits(Seed+0x9d581164u));
    V SiteP=V::ZeroVector,Axis=V::ZeroVector;
    int Possible=0;
    double Best=-1.e6;
    auto CellId=[](double P){return FMath::Clamp(FMath::RoundToInt32((P+SeaExtent)/Cell),0,Cells);};
    for(int I=0;I<528;++I)
    {
        V D=Dir(I*137.506+Survey.FRandRange(-4.f,4.f));
        double Length=950.;
        while(Length>371.&&Height(D*Length)<.49)Length-=4.;
        if(Length<=371.)continue;
        V Shore=D*Length;
        V F=-(D*.59+Normal(Shore).GetSafeNormal2D()*.41).GetSafeNormal2D();
        V P=Shore+F*49.;
        if(P.SizeSquared2D()>920.*920.||Height(P)<.68)continue;
        bool Good=true;
        double Nearby=1.e6;
        for(const auto& S:Sites)
        {
            double Space=V::Dist2D(P,S.Pos);
            if(Space<S.Size+87.){Good=false;break;}
            Nearby=FMath::Min(Nearby,Space);
        }
        if(!Good)continue;
        for(const auto& Cross:Bridges)
        {
            V Offset=Local(P-Cross.Center,Cross.Axis);
            if(FMath::Abs(Offset.X)<Cross.Count*8.+83.&&FMath::Abs(Offset.Y)<91.){Good=false;break;}
        }
        if(!Good)continue;
        double Cost=0.;
        for(int J=-2;J<=2&&Good;++J)
        {
            V Mid=P+Side(F)*(J*13.);
            double Water=Height(Mid-F*66.);
            double Front=Height(Mid-F*28.);
            double Rear=Height(Mid+F*25.);
            if(Water>2.||Front< -3.2||Rear<-.74||Rear>26.){Good=false;break;}
            Cost+=FMath::Abs(Water+2.25)*.41+FMath::Abs(Front-2.31)*.72+FMath::Abs(Rear-5.62)*.44;
            for(int K=-5;K<=4;++K)
            {
                V Q=Mid+F*(K*7.9);
                Cost+=G(CellId(Q.X),CellId(Q.Y)).Road*8.;
            }
        }
        if(!Good||Cost>137.)continue;
        TArray<int32> Close;
        Collect(P-F*9.,55.,Close);
        if(!Close.IsEmpty())continue;
        ++Possible;
        double Score=Survey.FRand()*3.6-Cost-FMath::Abs(Nearby-221.)*.05-P.Size2D()*.004;
        if(Score>Best){Best=Score;SiteP=P;Axis=F;}
    }
    if(!Possible)return;
    FSite Site;Site.Type=11;Site.Name=TEXT("MIRALUZ");Site.Category=TEXT("BEACH RESORT");
    SiteP.Z=2.61;Site.Pos=SiteP;Site.Axis=Axis;Site.Direction=AngleTo(Axis);Site.Size=46.;
    auto WorldP=[&](V Q){return SiteP+Rot(Q,Axis);};
    for(int Y=CellId(SiteP.Y-93.);Y<=CellId(SiteP.Y+93.);++Y)
        for(int X=CellId(SiteP.X-93.);X<=CellId(SiteP.X+93.);++X)
        {
            V P=Local(V(X*Cell-SeaExtent,Y*Cell-SeaExtent,0)-SiteP,Axis);
            double YAbs=FMath::Abs(P.Y);
            double Weight=Step(-72.,-47.,P.X)*Step(56.,22.,P.X)*Step(54.,28.,YAbs);
            if(Weight<=0.)continue;
            auto& L=G(X,Y);
            Weight*=Step(.65,.02,L.Road);
            double Deck=Mix(-2.01,SiteP.Z,Step(-61.,-33.,P.X));
            double Lawn=Step(-34.,-23.,P.X);
            double Park=Step(6.6,3.8,FMath::Abs(P.X-19.))*Step(29.,16.,YAbs);
            double Path=Step(2.4,.58,FMath::Abs(YAbs-13.84))*Step(-44.,-31.,P.X)*Step(-10.,-16.,P.X);
            L.H=Mix(L.H,Deck,Weight);
            L.Pad=FMath::Max<double>(L.Pad,Weight);
            L.Sand=Mix(L.Sand,Mix(.99,.16,Lawn),Weight);
            L.Rock=Mix(L.Rock,.045,Weight);
            L.Soil=Mix(L.Soil,FMath::Max(.16+.27*L.Variation,Path),Weight);
            L.Road=Mix(L.Road,Park,Weight);
        }

    int Id=PlaceBuilding(TEXT("hotel"),SiteP,Site.Direction,false);
    if(Id<0)return;
    const auto Sections=Buildings[Id].Parts;
    auto Support=[&](int FloorId,std::initializer_list<int> Attached)
    {
        for(int Child:Attached)Parts[Sections[FloorId]].Dependents.Add(Sections[Child]);
    };
    Support(1,{2,7,8});Support(2,{9});
    Support(3,{4,10});Support(4,{11});
    Support(5,{6,12});Support(6,{13});
    Parts[Sections[0]].HP=1460.f;
    for(int I=1;I<=6;++I)Parts[Sections[I]].HP=I==1?680.f:I==2?520.f:440.f;
    for(int J=0;J<Hotel->Loot.Num();++J)
    {
        const V L=Hotel->Loot[J];
        V At=WorldP(L);
        int Level=L.Z<1.?0:L.Z<7.?1:2;
        int Parent=(Level==0?0:Level+(L.Y< -6.3?2:L.Y>6.3?4:0));
        if(J%4==0||J==9||J==15)
        {
            int Cache=PlaceBuilding(TEXT("chest"),At,Site.Direction+(L.Y<0.?-90.:90.),true);
            if(Cache>=0)
            {
                Parts[Sections[Parent]].Dependents.Add(Buildings[Cache].Parts[0]);
                Items.Last().Quality=L.Z>12.?2:1;
            }
        }
        else
        {
            ELoot Kind=J%3==1?ELoot::Blaster:J%3==2?ELoot::Armor:J%2?ELoot::Power:ELoot::Medical;
            SpawnItem(Kind,At+Z(.16),(Seed+J)&3,Level>1?1:0,Kind==ELoot::Power?50:Kind==ELoot::Armor?45:1);
        }
    }
    PlaceBuilding(TEXT("pool"),WorldP(V(-23.,0.,0.)),Site.Direction,true);
    for(double S:{-1.,1.})
    {
        PlaceBuilding(TEXT("pavilion"),WorldP(V(-23.,17.4*S,0.)),Site.Direction,true);
        PlaceBuilding(TEXT("lamp"),WorldP(V(14.4,16.9*S,0.)),Site.Direction+180.,false);
        Site.Entries.Add(WorldP(V(-14.6,9.12*S,.18)));
        Site.Entries.Add(WorldP(V(-2.,14.1*S,13.63)));
    }
    FVehicle& Ride=Rides.AddDefaulted_GetRef();
    Ride.Kind=EVehicle::Bike;Ride.P=WorldP(V(16.08,-7.3,0.));
    Ride.Yaw=Site.Direction+84.;Ride.Hull=MaxHull(Ride.Kind);
    Sites.Add(MoveTemp(Site));
    UE_LOG(LogTemp,Display,TEXT("RIPTIDE Miraluz %d candidate beaches / %.1f %.1f"),Possible,SiteP.X,SiteP.Y);
}
}
