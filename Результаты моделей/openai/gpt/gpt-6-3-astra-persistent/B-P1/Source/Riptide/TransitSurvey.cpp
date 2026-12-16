#include "TideWorld.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace Tide
{
namespace
{
struct FSkyStop
{
    V P;
    int32 Site;
    double Grade;
};
const FString PlatformName=TEXT("fleet_skyline_terminal");

bool LoadPlatform(FMatch& World)
{
    if(World.Prefabs.Contains(PlatformName))return true;
    TSharedPtr<FJsonObject> Root;
    FString Data;
    if(!FFileHelper::LoadFileToString(Data,*(FPaths::ProjectContentDir()/TEXT("Raw/fleet_skyline.json")))||
       !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Data),Root)||!Root->HasField(PlatformName))
    {
        UE_LOG(LogTemp,Error,TEXT("RIPTIDE missing SKYLINE platform manifest"));return false;
    }
    const auto& Desc=Root->GetObjectField(PlatformName);
    auto Vec=[](const TArray<TSharedPtr<FJsonValue>>& Array,int I=0)
    {
        return V(Array[I]->AsNumber(),Array[I+1]->AsNumber(),Array[I+2]->AsNumber());
    };
    auto& Plan=World.Prefabs.Add(PlatformName);
    Plan.Size=Vec(Desc->GetArrayField(TEXT("size")));
    auto& Model=Plan.Models.AddDefaulted_GetRef();
    Model.Kind=EPart::Base;Model.Model=FName(*PlatformName);
    for(const auto& Value:Desc->GetArrayField(TEXT("boxes")))
    {
        const auto& Array=Value->AsArray();
        Model.Boxes.Add({Vec(Array),Vec(Array,3)*.5,Array.Num()>6?Dir(Array[6]->AsNumber()):V::ForwardVector,-1});
    }
    for(const auto& Value:Desc->GetArrayField(TEXT("loot")))Plan.Loot.Add(Vec(Value->AsArray()));
    return !Model.Boxes.IsEmpty();
}
}

// Find two shoulders on opposite sides of a dip. The endpoints have to be
// near real settlements and the hanging cars need space below both cables.
// A local random stream keeps the route search independent of the other sites.
void FMatch::PlanTransit()
{
    Cables.Reset();
    if(!LoadPlatform(*this))return;
    FRandomStream Survey(NoiseBits(Seed+0x57812af7u));
    auto Random=[&](double A,double B){return Mix(A,B,Survey.FRand());};
    auto CellId=[](double P){return FMath::Clamp(FMath::RoundToInt32((P+SeaExtent)/Cell),0,Cells);};
    TArray<FSkyStop> Options0;
    TArray<int32> Near;
    for(int I=0;I<Sites.Num();++I)
    {
        const auto& Site=Sites[I];
        if(Site.Type>=8&&Site.Type!=11)continue;
        int Found=0;
        for(int Trial=0;Trial<77&&Found<23;++Trial)
        {
            V P=Ground(Site.Pos+Dir(Trial*137.506+Random(-11.,11.))*Random(Site.Size+26.,Site.Size+92.));
            if(P.Z<1.6||Normal(P).Z<.92||FMath::Max(FMath::Abs(P.X),FMath::Abs(P.Y))>1114.)continue;
            bool Fit=true;
            for(const auto& S:Sites)
                if(V::DistSquared2D(P,S.Pos)<FMath::Square(S.Size+20.)){Fit=false;break;}
            if(!Fit)continue;
            Collect(P,21.,Near);if(!Near.IsEmpty())continue;
            for(const auto& Unit:Rides)if(V::DistSquared2D(P,Unit.P)<26.*26.){Fit=false;break;}
            if(!Fit)continue;
            double Grade=0.,Cap=0.;
            for(int J=0;J<10;++J)
            {
                V Q=P+Dir(36.*J)*14.1;
                const auto& Cell0=G(CellId(Q.X),CellId(Q.Y));
                double Abs=FMath::Abs(P.Z-Height(Q));
                Grade+=Abs*.1;Cap=FMath::Max(Abs,Cap);
                if(Cell0.Road>.12||Cell0.Pad>.14||Abs>6.36){Fit=false;break;}
            }
            if(!Fit)continue;
            Options0.Add({P,I,Grade+Cap*.46});
            ++Found;
        }
    }
    if(Options0.Num()<2)return;
    for(int Pass=0;Pass<2;++Pass)
    {
        double Top=-1.e6;
        int AId=-1,BId=-1;
        FCableWay Winner0;
        for(int K=0;K<4350;++K)
        {
            const auto& A=Options0[Survey.RandRange(0,Options0.Num()-1)];
            const auto& B=Options0[Survey.RandRange(0,Options0.Num()-1)];
            if(A.Site==B.Site)continue;
            double Span=V::Dist2D(A.P,B.P);
            if(Span<196.||Span>643.||FMath::Abs(A.P.Z-B.P.Z)>Span*.365)continue;
            if(Pass)
            {
                const auto& Other=Cables[0];
                if(Other.Stop[0]==Sites[A.Site].Name||Other.Stop[1]==Sites[A.Site].Name||
                   Other.Stop[0]==Sites[B.Site].Name||Other.Stop[1]==Sites[B.Site].Name)continue;
                double SideA=(A.P-Other.Pier[0])|Side(Other.Axis);
                double SideB=(B.P-Other.Pier[0])|Side(Other.Axis);
                if(SideA*SideB<=0.||FMath::Min(FMath::Abs(SideA),FMath::Abs(SideB))<65.)continue;
            }
            FCableWay Trial;
            Trial.Pier[0]=A.P;Trial.Pier[1]=B.P;
            Trial.Axis=(B.P-A.P).GetSafeNormal2D();Trial.Length=Span;
            Trial.Sag=FMath::Min(11.,.0168*Span);
            double Boost=0.,Open=0.,Peak=0.;
            int Count=FMath::CeilToInt(Span/5.);
            for(int J=2;J<Count-1;++J)
            {
                double Length=Span*J/Count;
                V P=Trial.Cable(Length,0)-Side(Trial.Axis)*2.84-Z(7.2);
                double SurfaceZ=FMath::Max(.0,Floor(P,405.,5.46));
                for(int Sign:{-1,1})
                    SurfaceZ=FMath::Max(SurfaceZ,Height(P+Side(Trial.Axis)*(3.78*Sign)));
                double Gap=P.Z-SurfaceZ;
                Boost=FMath::Max(Boost,1.93-Gap);
                if(Boost>5.28)break;
                Open+=Sat(Gap/23.)/Count;Peak=FMath::Max(Gap,Peak);
            }
            if(Boost>5.28)continue;
            double Interest=37.*Open+FMath::Min(Peak,67.)*.33+Span*.035+Random(-3.,4.);
            double Grade=4.5*Boost+(A.Grade+B.Grade)*1.21;
            double Access=(V::Dist2D(A.P,Sites[A.Site].Pos)+V::Dist2D(B.P,Sites[B.Site].Pos))*.044;
            if(Interest-Grade-Access<Top)continue;
            Top=Interest-Grade-Access;
            Trial.Pier[0].Z+=Boost;Trial.Pier[1].Z+=Boost;
            Trial.Duration=Span/FCableWay::Cruise+FCableWay::Accel;
            Trial.Stop[0]=Sites[A.Site].Name;Trial.Stop[1]=Sites[B.Site].Name;
            AId=A.Site;BId=B.Site;
            Winner0=Trial;
        }
        if(AId<0||BId<0)break;
        Winner0.Offset=Random(0.,Winner0.Cycle());
        auto& Line=Cables.Add_GetRef(Winner0);
        for(int End=0;End<2;++End)
        {
            V P=Line.Pier[End],F=End?-Line.Axis:Line.Axis;
            for(int Y=CellId(P.Y-24.);Y<=CellId(P.Y+24.);++Y)
                for(int X=CellId(P.X-24.);X<=CellId(P.X+24.);++X)
                {
                    auto& Soil=G(X,Y);
                    double D=V::Dist2D(P,V(X*Cell-SeaExtent,Y*Cell-SeaExtent,0.));
                    double Weight=Step(22.84,13.58,D)*Step(.64,.02,Soil.Road);
                    if(Weight<=0.)continue;
                    Soil.H=Mix(Soil.H,P.Z,Weight);
                    Soil.Pad=FMath::Max<double>(Soil.Pad,Weight);
                    Soil.Rock=Mix(Soil.Rock,.13,Weight);Soil.Soil=Mix(Soil.Soil,.58,Weight);
                }
            int Id=PlaceBuilding(PlatformName,P,AngleTo(F),false);
            if(Id<0)return;
            int Part=Buildings[Id].Parts[0];
            Line.Part[End]=Part;Parts[Part].HP=978.;
            int Index=0;
            for(auto& K:Prefabs.FindChecked(PlatformName).Loot)
            {
                V Point=P+Rot(K,F);
                int32 Type=Survey.RandRange(0,4);
                if(Index%3==0)SpawnItem(ELoot::Blaster,Point+Z(.16),Type,1);
                else if(Index%3==1)SpawnItem(ELoot::Armor,Point+Z(.16),0,1,39);
                else SpawnItem(ELoot::Power,Point+Z(.16),0,1,46);
                ++Index;
            }
        }
        Line.Advance(0.);
        BuildCables(Line);
        UE_LOG(LogTemp,Display,TEXT("RIPTIDE Skyline %s + %s   %.0f m  %.1f s"),*Line.Stop[0],*Line.Stop[1],Line.Length,Line.Duration);
    }
}
}
