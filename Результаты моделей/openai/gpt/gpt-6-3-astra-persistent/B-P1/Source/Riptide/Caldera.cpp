#include "TideWorld.h"
#include "Tuning.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace Tide
{
void FMatch::Offshore(bool Station)
{
    TSharedPtr<FJsonObject> Root;
    FString Data;
    const FString Filename=Station?TEXT("Raw/fleet_station.json"):TEXT("Raw/fleet_wreck.json");
    if(!FFileHelper::LoadFileToString(Data,*(FPaths::ProjectContentDir()/Filename))||
       !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Data),Root))
    {
        UE_LOG(LogTemp,Error,TEXT("RIPTIDE missing offshore manifest %s"),*Filename);return;
    }
    auto Vec=[](const TArray<TSharedPtr<FJsonValue>>& Array,int I=0)
    {
        return V(Array[I]->AsNumber(),Array[I+1]->AsNumber(),Array[I+2]->AsNumber());
    };
    double Best=-1.e6;
    V Pos=V::ZeroVector,Axis=V::ForwardVector;
    const double Clearance=Station?83.:104.;
    TArray<int32> Near;
    for(int Trial=0;Trial<(Station?1990:1600);++Trial)
    {
        V D=Dir(Rand(0,360));
        V P=D*Rand(609.,1092.);
        if(Height(P)>-3.1)continue;
        V F=Dir(AngleTo(D)+Rand(55,125)+(Rand()<.5?180.:0.));
        bool Fit=true;
        // The hull is broken and skewed. Reserve both sections, their access
        // stairs, the escape craft, and a clear channel under every bridge.
        for(const auto& Cross:Bridges)
        {
            V Offset=Local(P-Cross.Center,Cross.Axis);
            double End=FMath::Max(0.,FMath::Abs(Offset.X)-Cross.Count*8.);
            if(End*End+Offset.Y*Offset.Y<Clearance*Clearance){Fit=false;break;}
        }
        if(!Fit)continue;
        double Shallow=-100.;
        for(int J=-4;J<=4&&Fit;++J)
        {
            for(int K=-1;K<=1;++K)
            {
                V Q=P+F*(J*(Station?10.:19.))+Side(F)*(K*29.);
                if(FMath::Max(FMath::Abs(Q.X),FMath::Abs(Q.Y))>1117.){Fit=false;break;}
                Shallow=FMath::Max(Shallow,Height(Q));
                if(Shallow> -1.35){Fit=false;break;}
            }
        }
        if(!Fit)continue;
        double Shore=2400.;
        for(const auto& S:Sites)Shore=FMath::Min(Shore,V::Dist2D(P,S.Pos));
        if(Shore<(Station?171.:135.))continue;
        if(Station)
        {
            Collect(P,54.,Near);
            if(!Near.IsEmpty())continue;
        }
        double Score=Rand(-1.,1.)-FMath::Abs(Shore-207.)*.018-FMath::Abs(Shallow+(Station?5.3:3.))*.28-P.Size2D()*.004;
        if(Score>Best){Pos=P;Axis=F;Best=Score;}
    }
    if(Best< -1.e5)return;
    FSite Site;
    Site.Name=TEXT("MV CALDERA"); Site.Category=TEXT("SHIPWRECK");
    Site.Type=8; Site.Pos=Pos;Site.Direction=AngleTo(Axis);Site.Size=69.;Site.Axis=Axis;
    if(Station)
    {
        Site.Name=TEXT("EYEWALL 07");Site.Category=TEXT("WEATHER STATION");
        Site.Type=10;Site.Size=39.;
    }
    auto Boat=[&](EVehicle Kind,V P,double Yaw)
    {
        auto& Unit=Rides.AddDefaulted_GetRef();
        Unit.P=P;Unit.Yaw=Yaw;Unit.Kind=Kind;Unit.Hull=MaxHull(Kind);
    };
    for(auto& KV:Root->Values)
    {
        auto Desc=KV.Value->AsObject();
        FString Name(*KV.Key);
        bool Bow=Name.Contains(TEXT("bow"));
        V At=Station?Pos:Pos+Axis*(Bow?5.:-5.);
        double Yaw=Site.Direction+(Station?0.:Bow?9.:-7.);
        V F=Dir(Yaw);
        if(!Prefabs.Contains(Name))
        {
            auto& Kit0=Prefabs.Add(Name);
            Kit0.Size=Vec(Desc->GetArrayField(TEXT("size")));
            auto& MeshData=Kit0.Models.AddDefaulted_GetRef();
            MeshData.Kind=EPart::Wreck;
            MeshData.Model=FName(*Name);
            for(auto& Value:Desc->GetArrayField(TEXT("boxes")))
            {
                auto& Box=Value->AsArray();
                MeshData.Boxes.Add({Vec(Box),Vec(Box,3)*.5,Dir(Box[6]->AsNumber()),-1});
            }
            for(auto& Item:Desc->GetArrayField(TEXT("loot"))) Kit0.Loot.Add(Vec(Item->AsArray()));
        }
        PlaceBuilding(Name,At,Yaw,false);
        auto& Kit0=Prefabs.FindChecked(Name);
        for(int I=0;I<Kit0.Loot.Num();++I)
        {
            V P=At+Rot(Kit0.Loot[I],F);
            if(I<2)Site.Entries.Add(P);
            if(I==0)SpawnItem(ELoot::Supply,P+Z(.41),RNG.RandRange(0,4),2,1);
            else if(I%4==0)SpawnItem(ELoot::Armor,P+Z(.18),0,1,55);
            else if(I%5==0)SpawnItem(ELoot::Medical,P+Z(.18),0,0,1);
            else if(I%3==0)SpawnItem(ELoot::Power,P+Z(.18),0,0,50);
            else SpawnItem(ELoot::Blaster,P+Z(.21),RNG.RandRange(0,4),Rand()<.17?2:1,1);
        }
        for(auto& Access:Desc->GetArrayField(TEXT("access")))
        {
            auto& Path=Access->AsArray();
            TArray<V> Way;
            for(auto& Point:Path)Way.Add(At+Rot(Vec(Point->AsArray()),F));
            Gangways.Add(MoveTemp(Way));
        }
        if(Station)
        {
            Boat(EVehicle::Jet,At+Rot(V(-28.,0.,11.97),F),Yaw+180.);
            for(int Sign:{-1,1})Boat(EVehicle::Boat,At+Rot(V(-12.16,21.34*Sign,0.),F),Yaw);
        }
        else if(Bow) Boat(EVehicle::Boat,At+Rot(V(6.,16.,0.),F),Yaw);
        else
        {
            Boat(EVehicle::Jet,At+Rot(V(-49.5,.43,13.36),F),Yaw+180.);
            Boat(EVehicle::Boat,At+Rot(V(-6.,-16.,0.),F),Yaw+180.);
        }
    }
    Sites.Add(MoveTemp(Site));
    UE_LOG(LogTemp,Display,TEXT("RIPTIDE %s at %.1f %.1f   %d gangways"),Station?TEXT("Eyewall"):TEXT("Caldera"),Pos.X,Pos.Y,Gangways.Num());
}
}
