#include "TideWorld.h"
#include "Tuning.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

namespace Tide
{
namespace
{
// Reserve the swept hull along a circular arc. The lateral margin includes
// the stern's outward travel on bends, side stairs, and water access.
bool SoundChannel(const FMatch& M,const FHelios& Path,double Stride,bool Full)
{
    TArray<int32> Close;
    const int Count=FMath::CeilToInt((Path.Length+117.)/Stride);
    for(int I=0;I<=Count;++I)
    {
        V F;
        V P=Path.Along(-58.+(Path.Length+117.)*I/Count,F);
        if(FMath::Max(FMath::Abs(P.X),FMath::Abs(P.Y))>SeaExtent-42.)return false;
        int Ribs=Full?7:2;
        for(int J=-Ribs;J<=Ribs;++J)
        {
            V Q=P+Side(F)*(J*(26./Ribs));
            if(M.Height(Q)>-3.78)return false;
        }
        M.Collect(P,30.,Close);
        if(!Close.IsEmpty())return false;
        for(const auto& U:M.Rides)
            if(V::DistSquared2D(U.P,P)<36.*36.)return false;
        for(const auto& Item:M.Items)
            if(Item.Active&&Item.Sunken&&V::DistSquared2D(P,Item.P)<38.*38.)return false;
    }
    return true;
}

bool ChartCruise(const FMatch& M,FHelios& Winner)
{
    FRandomStream Survey(M.Seed^0x12c49cb);
    auto Pick=[&](double A,double B){return Mix(A,B,Survey.FRand());};
    TArray<int,TInlineAllocator<8>> Ports;
    for(int I=0;I<M.Sites.Num();++I)if(M.Sites[I].Port)Ports.Add(I);
    double Best=-1.e6;
    int Routes=0;
    for(int I=0;I<765;++I)
    {
        FHelios H;
        int Port=-1;
        if(!Ports.IsEmpty()&&I%3!=0)
        {
            Port=Ports[Survey.RandRange(0,Ports.Num()-1)];
            const auto& S=M.Sites[Port];
            H.Mid=Flat(S.Pos)+S.Axis*(S.Size+Pick(73.,242.))+Side(S.Axis)*Pick(-198.,198.);
        }
        else H.Mid=Dir(Pick(0,360))*Pick(713.,1056.);
        if(M.Height(H.Mid)>-4.1)continue;
        double Sign=Survey.FRand()>.5?1.:-1.;
        H.Course=Dir(AngleTo(H.Mid)+Sign*Pick(68.,119.));
        H.Length=I<468?Pick(367.,662.):Pick(214.,474.);
        H.Turn=Sign/Pick(387.,1270.);
        H.Pace=Pick(5.07,6.46);H.Start=Pick(21.,37.);
        H.Swell=Pick(.0,6.27);
        H.At=H.Along(0.,H.Axis);
        V EndDir;
        V Final=H.Along(H.Length,EndDir);
        const double Outer=FMath::Max(H.At.Size2D(),Final.Size2D());
        if(I<586&&Outer>1091.)continue;
        if(!SoundChannel(M,H,24.,false))continue;
        double Nearest=10000.;
        for(int Index:Ports)
        {
            const auto& S=M.Sites[Index];
            V Pier=S.Pos+S.Axis*(S.Size+16.);
            for(int J=0;J<=6;++J)
            {
                V Along;
                double D=V::Dist2D(Pier,H.Along(J/6.*H.Length,Along));
                Nearest=FMath::Min(Nearest,D);
            }
        }
        // Keep both boarding and the last part of the cruise within reach
        // of a port. Longer routes win ties between comparable approaches.
        double Score=H.Length*.11-FMath::Abs(Nearest-87.)*.34-Final.Size2D()*.026
            -FMath::Max(0.,Outer-1020.)*.29+Pick(-6.,6.);
        if(Score<=Best||!SoundChannel(M,H,3.8,true))continue;
        ++Routes;Best=Score;Winner=H;
    }
    return Routes>0;
}
}

void FMatch::LaunchHelios()
{
    auto& H=Helios;
    H={};
    if(FParse::Param(FCommandLine::Get(),TEXT("TideNoHelios")))return;
    TSharedPtr<FJsonObject> Root;
    FString Data;
    if(!FFileHelper::LoadFileToString(Data,*(FPaths::ProjectContentDir()/TEXT("Raw/fleet_helios.json")))||
       !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Data),Root))
    {
        UE_LOG(LogTemp,Error,TEXT("RIPTIDE missing HELIOS manifest"));return;
    }
    if(!ChartCruise(*this,H))
    {
        UE_LOG(LogTemp,Warning,TEXT("RIPTIDE no HELIOS route for %d"),Seed);return;
    }
    auto Spec=Root->GetObjectField(TEXT("fleet_helios"));
    auto Vec=[](const TArray<TSharedPtr<FJsonValue>>& Array,int I=0)
    {
        return V(Array[I]->AsNumber(),Array[I+1]->AsNumber(),Array[I+2]->AsNumber());
    };
    H.Site=Sites.AddDefaulted();
    FSite& IslandSite=Sites[H.Site];
    H.Bearing=AngleTo(H.Axis);
    IslandSite.Name=TEXT("HELIOS");
    IslandSite.Category=TEXT("RESEARCH CARRIER");
    IslandSite.Type=12;IslandSite.Size=56.;
    IslandSite.Pos=H.At;IslandSite.Direction=H.Bearing;IslandSite.Axis=H.Axis;
    H.Body=Parts.AddDefaulted();
    auto& Part=Parts[H.Body];
    Part.Kind=EPart::Wreck;Part.Pos=H.At;Part.Slot.Key=TEXT("fleet_helios");
    const auto& Shapes=Spec->GetArrayField(TEXT("boxes"));
    Part.Shapes.Reserve(Shapes.Num());H.LocalBoxes.Reserve(Shapes.Num());
    for(const auto& Node:Shapes)
    {
        const auto& B=Node->AsArray();
        FBoxShape Box{Vec(B),Vec(B,3)*.5,Dir(B[6]->AsNumber()),H.Body};
        H.LocalBoxes.Add(Box);
        Box.Center=H.World(Box.Center);
        Box.Axis=Rot(Box.Axis,H.Axis);
        AddShape(Box,H.Body);
    }
    auto Line=[&](const TArray<TSharedPtr<FJsonValue>>& Points,TArray<V>& Result)
    {
        for(const auto& Point:Points)Result.Add(Vec(Point->AsArray()));
    };
    for(const auto& Path:Spec->GetArrayField(TEXT("access")))Line(Path->AsArray(),H.Ramps.AddDefaulted_GetRef());
    auto Routes=Spec->GetObjectField(TEXT("routes"));
    for(auto Key:{TEXT("port"),TEXT("starboard"),TEXT("center"),TEXT("cross"),TEXT("wheelhouse"),TEXT("ray"),TEXT("channel")})
        Line(Routes->GetArrayField(Key),H.Passages.AddDefaulted_GetRef());
    H.StairBase=Stairs.Num();
    for(int I=0;I<2;++I)
    {
        auto& Path=Stairs.AddDefaulted_GetRef();
        Path.Base=H.At;Path.Axis=H.Axis;Path.X=31.;Path.Y=15.48;
        int FirstStep=I==0?1:2;
        for(int J=FirstStep;J<FirstStep+4;++J)
            Path.Landings.Add({H.World(H.Passages[I][J]),H.Body});
    }
    Line(Spec->GetArrayField(TEXT("lights")),H.Lights);
    Line(Spec->GetArrayField(TEXT("spray")),H.Foam);
    Line(Spec->GetArrayField(TEXT("wake")),H.Wake);
    const auto& Loot=Spec->GetArrayField(TEXT("loot"));
    for(int J=0;J<Loot.Num();++J)
    {
        V Point=Vec(Loot[J]->AsArray());
        if(J<2||J==7||J==10||J==12||J==13)
        {
            H.Entries.Add(Point);IslandSite.Entries.Add(H.World(Point));
        }
        ELoot Kind=(J==3||J==8||J==13)?ELoot::Supply:
            J==5||J==11||J==16?ELoot::Armor:J==6||J==10?ELoot::Medical:J==7||J==15?ELoot::Power:ELoot::Blaster;
        bool Box=Kind==ELoot::Supply;
        int Gear=NoiseBits(uint32(Seed)+J*541u)%5u;
        int Quantity=Kind==ELoot::Armor?48:Kind==ELoot::Power?50:1;
        SpawnItem(Kind,H.World(Point)+Z(Box?.38:.184),Gear,Box?2:1,Quantity);
        if(Box){Items.Last().Release=.0;Items.Last().Yaw=H.Bearing+90.;}
    }
    auto Berths=Spec->GetObjectField(TEXT("berths"));
    auto Park=[&](const TCHAR* Key,EVehicle Kind)
    {
        const auto& Socket=Berths->GetArrayField(Key);
        auto& U=Rides.AddDefaulted_GetRef();
        U.Kind=Kind;U.Hull=MaxHull(Kind);U.Yaw=H.Bearing+Socket[3]->AsNumber();
        U.P=H.World(Vec(Socket));return Rides.Num()-1;
    };
    H.Kite=Park(TEXT("kite"),EVehicle::Jet);
    H.Ray=Park(TEXT("ray"),EVehicle::Ray);
    H.Whistle=H.Start-1.6;
    UE_LOG(LogTemp,Display,TEXT("RIPTIDE HELIOS %d / arc %.1f m, %.1f deg / %.1f to %.1f sec / %d shapes"),
        Seed,H.Length,H.Turn*H.Length*180./UE_DOUBLE_PI,H.Start,H.End(),H.LocalBoxes.Num());
}
}
