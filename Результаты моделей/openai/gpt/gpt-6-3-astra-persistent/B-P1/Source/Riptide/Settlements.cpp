#include "TideWorld.h"
#include "Tuning.h"
#include "Street.h"
#include "Highline.h"
#include "Signage.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

namespace Tide
{
void FMatch::ReadTowns()
{
    if(!Prefabs.IsEmpty())return;
    TSharedPtr<FJsonObject> Root;
    FString Data;
    FString Path=FPaths::ProjectContentDir()/TEXT("Raw/town_layout.json");
#if WITH_EDITOR
    if(SkipDraw&&Test==TEXT("systems"))
        FParse::Value(FCommandLine::Get(),TEXT("TideFixture="),Path);
#endif
    if(!FFileHelper::LoadFileToString(Data,*Path)||!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Data),Root))
    {
        UE_LOG(LogTemp,Error,TEXT("RIPTIDE missing settlement manifest at %s"),*Path);return;
    }
    auto Vec=[](const TArray<TSharedPtr<FJsonValue>>& Array,int I=0)
    {
        return V(Array[I]->AsNumber(),Array[I+1]->AsNumber(),Array[I+2]->AsNumber());
    };
    for(auto& KV:Root->Values)
    {
        auto Prop=KV.Value->AsObject();
        auto& Blueprint=Prefabs.Add(FString(*KV.Key));
        Blueprint.Size=Vec(Prop->GetArrayField(TEXT("size")));
        for(auto& Stage:Prop->GetArrayField(TEXT("parts")))
        {
            auto Block=Stage->AsObject();
            FBlock& Part=Blueprint.Models.AddDefaulted_GetRef();
            FString Role=Block->GetStringField(TEXT("role"));
            Part.Kind=Role==TEXT("base")?EPart::Base:Role==TEXT("roof")?EPart::Roof:Role==TEXT("wall")?EPart::Wall:EPart::Prop;
            Part.Model=FName(*Block->GetStringField(TEXT("mesh")));
            for(auto& BoxValue:Block->GetArrayField(TEXT("boxes")))
            {
                auto& Box=BoxValue->AsArray();
                Part.Boxes.Add({Vec(Box),Vec(Box,3)*.5,Box.Num()>6?Dir(Box[6]->AsNumber()):V::ForwardVector,-1});
            }
        }
        for(auto& Loot:Prop->GetArrayField(TEXT("loot")))Blueprint.Loot.Add(Vec(Loot->AsArray()));
    }
}
int32 FMatch::PlaceBuilding(const FString& Name,V Pos,double Heading,bool Supplies)
{
    const FPrefab* F=Prefabs.Find(Name);
    if(!F)return -1;
    int32 Id=Buildings.AddDefaulted();
    FStructure& Structure=Buildings[Id];
    Structure.P=Pos;Structure.Heading=Heading;Structure.Name=Name;
    V Axis=Dir(Heading);
    bool Case=Name==TEXT("chest");
    for(const FBlock& Section:F->Models)
    {
        int32 Index=Parts.AddDefaulted();
        FPart& Piece=Parts[Index];
        Structure.Parts.Add(Index);
        Piece.Kind=Case?EPart::Cache:Section.Kind;
        Piece.Structure=Id;
        Piece.Pos=Pos;
        Piece.Slot=Place(Section.Model,T(R(0,Heading,0),Pos));
        Piece.HP=Section.Kind==EPart::Wall?125:Section.Kind==EPart::Roof?170:Section.Kind==EPart::Base?355:95;
        if(F->Size.Z>16.)Piece.HP*=1.8;
        if(Name==TEXT("pier")||Name==TEXT("turbine"))Piece.HP=480;
        if(Name==TEXT("crate"))Piece.HP=62;
        if(Name==TEXT("rubble"))Piece.HP=392.;
        if(Name.StartsWith(TEXT("ruin_")))Piece.HP=226.;
        if(Name==TEXT("pylon"))Piece.HP=520;
        if(Name==TEXT("bridge")||Name==TEXT("span"))Piece.HP=325;
        if(Section.Kind==EPart::Wall)Structure.Walls++;
        for(const auto& Box:Section.Boxes)
        {
            V CenterP=Pos+Rot(Box.Center,Axis);
            AddShape({CenterP,Box.Ext,Rot(Box.Axis,Axis),Index},Index);
            if(Section.Kind==EPart::Wall||Section.Kind==EPart::Prop)
            {
                if(Box.Center.Z<2.)Occlude(CenterP,FMath::Clamp(Box.Ext.Size2D()+1.,1.4,4.),.64);
            }
        }
    }
    Structure.Remaining=Structure.Walls;
    if(Name==TEXT("turbine"))Rotors.Add({Pos+Rot(V(-5.25,0,64),Axis),R(0,Heading,0),float(Rand(13.,29.))});
    if(F->Size.X>4&&F->Size.Z>1.92&&Name!=TEXT("arch")&&Name!=TEXT("pier")&&Name!=TEXT("bridge")&&Name!=TEXT("span")&&!Name.StartsWith(TEXT("fleet_")))
    {
        V D=Flat(Scene.SunDirection)*(-.51*F->Size.Z/FMath::Max(.37,Scene.SunDirection.Z));
        Occlude(Pos+D,FMath::Min(17.,.61*F->Size.Size2D()),.76);
        Occlude(Pos,.59*F->Size.Size2D(),.89);
    }
    RegisterStairs(Id);
    if(Case&&Supplies)
    {
        SpawnItem(ELoot::Case,Pos+Z(.29),RNG.RandRange(0,4),Rand()<.23?2:1,0);
        Items.Last().Part=Structure.Parts[0];
    }
    if(Supplies&&!F->Loot.IsEmpty())
    {
        int32 Count=FMath::Min(F->Loot.Num(),RNG.RandRange(2,4));
        int32 First=RNG.RandRange(0,F->Loot.Num()-1);
        for(int I=0;I<Count;++I)
        {
            V L=Pos+Rot(F->Loot[(I+First)%F->Loot.Num()],Axis)+Z(.15);
            ELoot Kind=I==0?ELoot::Blaster:(I==1?(Rand()<.57?ELoot::Armor:ELoot::Power):Rand()<.4?ELoot::Medical:Rand()<.51?ELoot::Power:ELoot::Blaster);
            double Dice=Rand();
            int32 Gear=Dice<.4?0:Dice<.61?1:Dice<.8?2:Dice<.92?3:4;
            SpawnItem(Kind,L,Gear,Rand()<.055?2:Rand()<.25?1:0,Kind==ELoot::Power?50:Kind==ELoot::Armor?45:1);
        }
    }
    return Id;
}
void FMatch::SpawnItem(ELoot Type,V Pos,int32 Gear,int32 Level,int32 Count)
{
    Items.Add({Type,Pos,Gear,Level,Count,-1,0.,true});
}

void FMatch::BuildTowns()
{
    TArray<int32> Near;
    auto Free=[&](V P,double Safety)
    {
        if(!Street::EntryClear(*this,P,V::ForwardVector,Safety,Safety))return false;
        Collect(P,Safety,Near);
        if(!Near.IsEmpty())return false;
        for(auto& Unit:Rides)if(V::Dist2D(P,Unit.P)<Safety+4.)return false;
        return true;
    };
    auto AddRide=[&](EVehicle Kind,V P,double Yaw)
    {
        FVehicle& Veh=Rides.AddDefaulted_GetRef();
        Veh.P=P;Veh.Yaw=Yaw;Veh.Kind=Kind;Veh.Hull=MaxHull(Kind);
    };
    Apex={};
    bool HasPost=false;
    for(int32 I=0;I<Sites.Num();++I)
    {
        FSite& S=Sites[I];
        auto Spot=[&](double X,double Y){return S.Pos+Rot(V(X,Y,0),S.Axis);};
        bool LocalPost=false;
        auto Build=[&](FString Name,double X,double Y,double Yaw,bool Loot=true)
        {
            // Vary the street frontage without consuming a roll from the loot stream.
            if(S.Type==0||S.Type==4)
            {
                const double Pick=Hash(uint32(Seed)+I*73849u+uint32((X+60.)*37.)+uint32((Y+60.)*751.));
                if(Name==TEXT("casita")&&!LocalPost&&(!HasPost||Pick<.43)&&Prefabs.Contains(TEXT("post")))
                    {Name=TEXT("post");HasPost=LocalPost=true;}
                if(Name==TEXT("cabana")&&(Pick<(S.Port?.63:.36)||Y< -33.)&&Prefabs.Contains(TEXT("fisher")))
                    Name=TEXT("fisher");
                if(Name==TEXT("villa")&&(Pick<.45||Y>33.)&&Prefabs.Contains(TEXT("bakery")))
                    Name=TEXT("bakery");
            }
            if(Name==TEXT("clinic"))
            {
                if(S.Type==4&&Prefabs.Contains(TEXT("library")))Name=TEXT("library");
                else if(S.Port&&(S.Type==0||S.Type==2)&&Prefabs.Contains(TEXT("ferry")))Name=TEXT("ferry");
            }
            if(Name==TEXT("depot")&&((S.Type==1&&X<0.)||(S.Type==6&&Hash(uint32(Seed)+I*1619u)<.47))&&
               Prefabs.Contains(TEXT("citrus")))Name=TEXT("citrus");
            if(!Prefabs.Contains(Name))Name=TEXT("villa");
            V SiteP=Spot(X,Y);
            int32 Id=PlaceBuilding(Name,SiteP,S.Direction+Yaw,Loot);
            const int32 Wall=Name==TEXT("villa")?2:Name==TEXT("cabana")?3:Name==TEXT("clinic")?4:-1;
            if(Id>=0&&Buildings[Id].Parts.IsValidIndex(Wall))
            {
                if(auto* Kit=Prefabs.Find(TEXT("dress_")+Name);Kit&&!Kit->Models.IsEmpty())
                    Fixtures.Add(Buildings[Id].Parts[Wall],Place(Kit->Models[0].Model,T(R(0,S.Direction+Yaw,0),SiteP)));
            }
            if(Id>=0&&Loot&&Prefabs.FindChecked(Name).Size.X>8.)
                S.Entries.Add(SiteP-Dir(S.Direction+Yaw)*(Prefabs.FindChecked(Name).Size.X*.5+1.6));
            return Id;
        };
        bool Industrial=S.Type==1||S.Type==7;
        if(S.Port)
        {
            // The navigation channel is cut before the road survey.
            int Pier=Build(TEXT("pier"),S.Size-4.,0,0);
            if(Pier>=0)
            {
                V Water=Spot(S.Size+21.1,3.54);Water.Z=-.74;
                Ladders.Add({Water,Spot(S.Size+21.1,1.98),Buildings[Pier].Parts[0]});
            }
            for(int J=0;J<3;++J)for(int SideId:{-1,1})
            {
                int Post=Build(TEXT("bollard"),S.Size+1.1+J*12.3,2.38*SideId,0,false);
                if(Pier>=0&&Post>=0)Parts[Buildings[Pier].Parts[0]].Dependents.Add(Buildings[Post].Parts[0]);
            }
            if(!Industrial)
            {
                V Q=Spot(S.Size+17.,-4.68);Q.Z=0.;
                PlaceBuilding(TEXT("skiff"),Q,S.Direction+Rand(-4.,4.),false);
            }
            AddRide(EVehicle::Boat,Spot(S.Size+21.,6.4)-Z(S.Pos.Z),S.Direction);
            if(Industrial)AddRide(EVehicle::Boat,Spot(S.Size+19.,-6.4)-Z(S.Pos.Z),S.Direction);
            if(S.Type==0||S.Type==1)Build(TEXT("crane"),S.Size-12.,-19.,0,false);
        }
        if(S.Type==2)
        {
            Build(TEXT("lighthouse"),11,-11.,-36.);
            Build(TEXT("casita"),-9,15,80);
            Build(TEXT("cabana"),-13,-15,-90);
            Build(TEXT("clinic"),12,14,106.);
        }
        else if(S.Type==3)
        {
            WeatherStation(S);
        }
        else if(S.Type==6)
        {
            Build(TEXT("relay"),-14.,-12.,-90.);
            Build(TEXT("depot"),-13.,15.,91.);
            Build(TEXT("clinic"),13.,14.,100.);
            Build(TEXT("villa"),13.,-16.,-98.);
        }
        else if(S.Type==5)
        {
            Build(TEXT("hangar"),-29.,27.,90.);
            Build(TEXT("hangar"),1.,27.,90.);
            Build(TEXT("depot"),31.,23.,90.);
            Airfield::Campus(*this,S);
            S.Entries.Add(Spot(40.,-13.));
            if(Prefabs.Contains(TEXT("terminal")))S.Entries.Add(Spot(20.,-13.));
            Build(TEXT("clinic"),-32.,-21.,-89.);
            Build(TEXT("container_red"),12.,-43.,0.);
            Build(TEXT("container"),5.,-49.,0.);
        }
        else if(Industrial)
        {
            if(S.Type==7&&Prefabs.Contains(TEXT("stack"))&&Prefabs.Contains(TEXT("vent"))&&
               Prefabs.Contains(TEXT("dynamo"))&&Prefabs.Contains(TEXT("conduit"))&&Prefabs.Contains(TEXT("wellhead")))
                Geothermal(I);
            else
            {
                Build(TEXT("depot"),-23.,21.,90.);
                Build(TEXT("depot"),1.,21.,90.);
                Build(TEXT("clinic"),25.,20.,90.);
                Build(TEXT("hangar"),-22.,-24.,-90.);
            }
            for(int K=0;K<3;++K)
            {
                int Lower=Build(TEXT("container"),4.,-16.-5.*K,0.,false);
                Build(K==0?TEXT("container_red"):TEXT("container"),14.,-16.-5.*K,0.,K==0);
                if(K==1)
                {
                    int Upper=PlaceBuilding(TEXT("container_red"),Spot(4.,-21.)+Z(2.59),S.Direction,false);
                    if(Lower>=0&&Upper>=0)Parts[Buildings[Lower].Parts[0]].Dependents.Add(Buildings[Upper].Parts[0]);
                }
            }
        }
        else
        {
            const int Count=S.Type==4?4:3;
            for(int Row=-1;Row<=1;Row+=2)for(int K=0;K<Count;++K)
            {
                const double X=(K-.5*(Count-1))*21.;double Y=Row*Rand(14.,21.);
                if(S.Port&&Row<0&&K==Count-1)continue;
                FString Name=K==1&&Row==1?TEXT("cantina"):K==1&&Row==-1?TEXT("clinic"):
                    (K+I)%3==0?TEXT("casita"):Rand()<.48?TEXT("villa"):TEXT("cabana");
                Build(Name,X,Y,Row*90.+Rand(-5.,5.));
            }
            if(S.Type==4)
            {
                Build(TEXT("cabana"),4.,-41.,-93.);
                Build(TEXT("villa"),-21.,37.,78.);
                Build(TEXT("relay"),19.,41.,90.);
            }
        }
        V Car=S.Type==5?Spot(1.,11.6):Spot(S.Type==3?14.:-10.,3.85);
        if(!Free(Car,2.9)) Car=Spot(-.7*S.Size,0.);
        if(Free(Car,2.55))AddRide(EVehicle::Rover,Car,S.Direction+Rand(-8.,8.));
        if(S.Type==5||S.Type==3||S.Type==7||I==1)
        {
            V Pad=Spot(S.Type==5?-1.:S.Type==3?26.:4.,S.Type==5?-21.:0.);
            if(Free(Pad,4.35))AddRide(EVehicle::Jet,Pad,S.Direction);
        }
        if(S.Type==5)
        {
            for(int Side0:{-1,1})
                for(double X:{-55.,-35.,-15.,15.,35.,55.})
                {
                    V Q=Spot(X,Side0*10.83);
                    if(Free(Q,.73))PlaceBuilding(TEXT("lamp"),Q,S.Direction-Side0*90.,false);
                }
            // Keep the entire threshold and the marked pad clear for piloting.
            for(int K=-27;K<=27;++K)
            {
                V Q=Spot(K*2.22,0.);
                for(int J=-4;J<=4;++J)
                {
                    V Q0=Q+Side(S.Axis)*J*Cell;
                    int X=FMath::Clamp(FMath::RoundToInt32((Q0.X+SeaExtent)/Cell),0,Cells);
                    int Y=FMath::Clamp(FMath::RoundToInt32((Q0.Y+SeaExtent)/Cell),0,Cells);
                    auto& Node=G(X,Y);
                    Node.Road=Node.Soil=FMath::Max<float>(Node.Road,Step(4.6,2.,FMath::Abs(double(J))));
                }
            }
            continue;
        }
        // Keep the anemometer and aerostat clear of utility lines.
        if(S.Type!=3)
        {
        // Each cable is tied to both poles so either end can be severed.
        double Edge=(I&1)?1.:-1.;
        int Previous=-1;
        V Last=V::ZeroVector;
        int Beyond=int(S.Size*.80/19.);
        for(int J=-Beyond;J<=Beyond;++J)
        {
            V Pole=Spot(19.*J+1.6,Edge*6.16);
            V Lamp=Spot(19.*J-1.6,-Edge*5.44);
            if(Free(Lamp,.74))PlaceBuilding(TEXT("lamp"),Lamp,S.Direction-Edge*90.,false);
            if(S.Type==5||!Free(Pole,.71))continue;
            int Id=PlaceBuilding(TEXT("pole"),Pole,S.Direction,false);
            if(Id<0)continue;
            int Current=Buildings[Id].Parts[0];
            if(Previous>=0&&V::Dist(Pole,Last)<39.)
            {
                T Pose(R(0,S.Direction,0),Last+Z(8.35),V(V::Dist(Pole,Last)/12.,1.,1.));
                Wires.Add({Previous,Current,Pose});
                if(!Industrial&&(S.Type==0||S.Type==2||S.Type==4)&&V::Dist(Pole,Last)<19.1)
                {
                    int Flags=PlaceBuilding(TEXT("pennants"),(Last+Pole)*.5+Z(6.91),S.Direction,false);
                    if(Flags>=0)
                    {
                        int Bunting=Buildings[Flags].Parts[0];
                        Parts[Previous].Dependents.Add(Bunting);
                        Parts[Current].Dependents.Add(Bunting);
                    }
                }
            }
            Previous=Current;Last=Pole;
        }
        Street::Shops(*this,I);
        // Break up the long sightlines on the verges with market frontages.
        int Markets=0;
        for(int K=0;K<34;++K)
        {
            double Row=K%2?1.:-1.;
            double X=Rand(-.81,.81)*S.Size;
            double Y=Rand(7.5,11.8)*Row;
            V P=Spot(X,Y);
            if(!Free(P,1.9))continue;
            bool Merchant=!Industrial&&S.Type!=5&&Markets<3;
            FString Name=Merchant?(S.Port&&Markets==0?TEXT("kiosk"):Rand()<.56?TEXT("stall"):TEXT("shade")):
                K%3==0?TEXT("seawall"):Industrial?TEXT("barrier"):TEXT("garden");
            bool Shade=Name==TEXT("shade");
            if(!Free(P,Shade?3.47:Merchant?2.63:2.39))continue;
            if(Name==TEXT("barrier"))
                PlaceBuilding(Name,P,S.Direction+Rand(-13.,13.),false);
            else PlaceBuilding(Name,P,S.Direction+Row*90.+Rand(-5.,5.),Merchant);
            if(Merchant)++Markets;
        }
        if(!Industrial&&S.Type!=5)
        {
            for(int J=0;J<13;++J)
            {
                double A0=Rand(0,360);
                V P=S.Pos+Dir(A0)*Rand(.64,.86)*S.Size;
                if(FMath::Abs(Local(P-S.Pos,S.Axis).Y)<12.||!Free(P,3.38))continue;
                int X=FMath::Clamp(FMath::RoundToInt32((P.X+SeaExtent)/Cell),0,Cells);
                int Y=FMath::Clamp(FMath::RoundToInt32((P.Y+SeaExtent)/Cell),0,Cells);
                if(G(X,Y).Road>.06)continue;
                FString Name=J%3==0?TEXT("shade"):J%3==1?TEXT("garden"):TEXT("seawall");
                PlaceBuilding(Name,P,A0+Rand(-32.,32.),J%3==0);
            }
        }
        // Keep the main street open, with loot and cover on both shoulders.
        for(int K=0;K<(Industrial?20:11);++K)
        {
            V P=Spot(Rand(-.76,.76)*S.Size,(K%2?1:-1)*Rand(5.2,9.3));
            if(!Free(P,1.))continue;
            PlaceBuilding(K%4==0?TEXT("chest"):K%3==0?TEXT("barrier"):TEXT("crate"),P,S.Direction+Rand(-14,14));
        }
        for(int K=0;K<4;++K)
        {
            V P=Spot((K-1.5)*7.4,(K%2?-1:1)*3.3);
            if(Free(P,1.1))
                SpawnItem(K%2?ELoot::Blaster:ELoot::Power,P+Z(.18),K==1?0:RNG.RandRange(0,4),Rand()<.14?1:0,40);
        }
        }
        // Add worn tracks through the cleared plazas.
        for(int Y=FMath::Max(0,int32((S.Pos.Y+SeaExtent-S.Size)/Cell));Y<=FMath::Min(Cells,int32((S.Pos.Y+SeaExtent+S.Size)/Cell));++Y)
            for(int X=FMath::Max(0,int32((S.Pos.X+SeaExtent-S.Size)/Cell));X<=FMath::Min(Cells,int32((S.Pos.X+SeaExtent+S.Size)/Cell));++X)
            {
                V L=Local(V(X*Cell-SeaExtent,Y*Cell-SeaExtent,0)-S.Pos,S.Axis);
                if(L.Size2D()>S.Size)continue;
                auto& All=G(X,Y);
                double W=Step(5.,2.8,FMath::Abs(L.Y));
                All.Road=FMath::Max<double>(W,All.Road);
                All.Soil=FMath::Max<double>(W,All.Soil);
            }
    }
    // Park beside the street after furnishing the site, keeping the open road
    // and the approaches to docks and bridges clear. Preserve the seed stream.
    for(int I=0;I<Sites.Num();++I)
    {
        const auto& S=Sites[I];
        if(S.Type>=8||S.Type==5||S.Type==3||(I>1&&I%3==1))continue;
        bool Parked=false;
        for(int K=0;K<26&&!Parked;++K)
        {
            double Sidewalk=(K%2?1.:-1.)*(K<12?4.65:7.91);
            V Q=Ground(S.Pos+Rot(V((K/2-5)*3.49,Sidewalk,0),S.Axis));
            if(!Free(Q,1.56)||Q.Z<1.01||Normal(Q).Z<.99)continue;
            if(FMath::Abs(Q.Z-S.Pos.Z)>.264)continue;
            bool Blocked=false;
            for(const auto& Item:Items)
                if(Item.Active&&V::Dist(Item.P,Q)<1.86){Blocked=true;break;}
            if(Blocked)continue;
            double Heading=S.Direction+((I&1)?180.:0.)+(Sidewalk>0?-7.:7.);
            AddRide(EVehicle::Bike,Q,Heading);
            Parked=true;
        }
    }
    Street::Verge(*this);
    Street::Signage(*this);
    if(Prefabs.Contains(TEXT("turbine")))
    {
        for(int32 I=0;I<7;++I)
        {
            V Q=Dir(AngleTo(Sites[0].Pos)+42.+I*6.4)*Rand(882.,1082.);
            if(Height(Q)>-2.||!Free(Q,13.))continue;
            PlaceBuilding(TEXT("turbine"),Q,AngleTo(Scene.SunDirection)+46.,false);
        }
        for(V Peak:Peaks)
        {
            V Q=Ground(Peak);
            if(Q.Z<=35.||!Free(Q,14.))continue;
            bool ClearLane=true;
            for(const auto& Road:Roads)
                if(Road.Points.ContainsByPredicate([&](const V& P){return V::DistSquared2D(Q,P)<11.*11.;}))
                    {ClearLane=false;break;}
            if(ClearLane)PlaceBuilding(TEXT("turbine"),Q,35.,false);
        }
    }
    for(int32 I=0;I<220;++I)
    {
        V P=Ground(V(Rand(-960.,960.),Rand(-960.,960.),0));
        if(P.Z<.55||Normal(P).Z<.954||!Free(P,2.5))continue;
        int X=FMath::Clamp(FMath::RoundToInt32((P.X+SeaExtent)/Cell),0,Cells);
        int Y=FMath::Clamp(FMath::RoundToInt32((P.Y+SeaExtent)/Cell),0,Cells);
        if(G(X,Y).Road>.03||G(X,Y).Pad>.08)continue;
        PlaceBuilding(I%3==0?TEXT("chest"):TEXT("crate"),P,Rand(0,360),true);
        if(I%3!=0)SpawnItem(I%2?ELoot::Blaster:ELoot::Armor,P+Z(1.37),RNG.RandRange(0,4),Rand()<.2?1:0,40);
    }
}
}
