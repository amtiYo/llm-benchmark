#include "TideWorld.h"
#include "Tuning.h"
#include "HeliosAccess.h"

namespace Tide
{
void FMatch::FindPrompt()
{
    NextItem=NextRide=NextStop=-1;Prompt.Reset();SubPrompt.Reset();
    auto& A=Player();
    if(A.Tram>=0){TransitPrompt();return;}
    if(A.Ladder>=0||A.Rail>=0)return;
    if(SeaAccess::Slip(*this,A)>=0)
    {
        Prompt=TEXT("BOARD HELIOS");SubPrompt=TEXT("CATCH THE STERN RAIL");return;
    }
    if(A.Vehicle<0&&A.Standing&&Time-A.LiftAt>=8.&&Parts.IsValidIndex(SpringPart)&&Parts[SpringPart].Active&&
       V::DistSquared2D(A.P,SpringPoint)<=2.9*2.9&&FMath::Abs(A.P.Z-SpringPoint.Z)<.47)
    {
        Prompt=TEXT("RIDE THE UPDRAFT");SubPrompt=TEXT("THE WORKS  /  REDEPLOY");return;
    }
    if(A.Wet&&!A.Submerging)
        for(const auto& L:Ladders)
            if(Parts[L.Part].Active&&V::DistSquared2D(L.Water,A.P)<1.3*1.3)
            { Prompt=TEXT("CLIMB LADDER");return; }
    V Eye=A.Eyes(),Aim=A.AimVector();
    double Score=-1.e6;
    for(int I=0;I<Items.Num();++I)
    {
        const auto& L=Items[I];if(!L.Active||L.Fall>0)continue;
        V Offset=L.P-Eye;double Distance=Offset.Size();
        if(Distance>3.74||(L.P.Z< -1.7&&!A.Submerging))continue;
        double Facing=Aim|Offset.GetSafeNormal();
        if(Facing<.28&&V::DistSquared(A.P,L.P)>3.)continue;
        if(L.Type==ELoot::Power&&A.Energy>=300)continue;
        if(L.Type==ELoot::Armor&&A.Shield>=100)continue;
        if(L.Type==ELoot::Medical&&A.Medkits>=5)continue;
        double Weight=Facing*4.-Distance+(L.Type==ELoot::Blaster?.41:.0);
        if(Weight<=Score)continue;
        auto Hit=Cast(Eye,Offset,Distance-.13,0,false);
        if(Hit.Hit&&(Hit.Shape<0||Boxes[Hit.Shape].Part!=L.Part))continue;
        NextItem=I;Score=Weight;
        bool Case=L.Type==ELoot::Case||L.Type==ELoot::Supply;
        bool Replace=L.Type==ELoot::Blaster&&A.Gear[1].Id!=-1&&A.Gear[0].Id!=-1;
        FString Verb=Case?TEXT("OPEN  "):Replace?TEXT("SWAP  "):TEXT("TAKE  ");
        const bool DeckCase=L.Type==ELoot::Supply&&Helios.Valid()&&FHelios::AboveDeck(Helios.OnBoard(L.P));
        Prompt=Verb+(DeckCase?FString(TEXT("HELIOS CACHE")):ItemName(L));
        SubPrompt=L.Type==ELoot::Blaster?FString(Tier(L.Quality))+TEXT("  /  ")+Kit(L.Gear).Label:TEXT("");
    }
    for(int I=0;I<Rides.Num();++I)
    {
        const auto& Unit=Rides[I];
        if(!Unit.Active||Unit.Driver!=-1)continue;
        V Offset=Unit.P+Z(.96)-Eye;
        double Distance=Offset.Size();
        if(Distance>(Unit.Kind==EVehicle::Bike?3.8:Unit.Kind==EVehicle::Rover?4.7:5.7))continue;
        double Facing=Offset.GetSafeNormal()|Aim;
        double Weight=4.*Facing-Distance+.95;
        if(Weight<=Score||Facing<-.24)continue;
        if(!Clear(Eye,Unit.P+Z(1.34)))continue;
        Score=Weight;
        NextItem=-1;NextRide=I;
        Prompt=FString(TEXT("PILOT  "))+VehicleName(Unit.Kind);
        SubPrompt=FString::Printf(TEXT("HULL  %d%%"),FMath::CeilToInt32(Unit.Hull/MaxHull(Unit.Kind)*100));
    }
    if(A.Vehicle<0)TransitPrompt();
    if(Prompt.IsEmpty()&&ForecastPanel(A))
    {
        Prompt=TEXT("DOWNLOAD FORECAST");
        SubPrompt=TEXT("MARK THE FOLLOWING EYE ON YOUR MAP");
    }
    if(Prompt.IsEmpty()&&CanRideGale(A))
    {
        Prompt=TEXT("RIDE THE WATERSPOUT");
        SubPrompt=TEXT("SPACE  /  RISE AND REDEPLOY");
    }
}

void FMatch::Take(int32 Who,int32 Index)
{
    if(!Items.IsValidIndex(Index)||!Items[Index].Active)return;
    FItem L=Items[Index];
    FPilot& A=Agents[Who];
    if(L.Fall>0.||V::DistSquared(L.P,A.Eyes())>4.18*4.18)return;
    if(L.P.Z< -1.7&&!A.Submerging)return;
    if(L.Part==-1)
    {
        if(!Clear(A.Eyes(),L.P))return;
    }
    else
    {
        V To=L.P-A.Eyes();
        auto Hit=Cast(A.Eyes(),To,To.Size()-.115,Who,false);
        if(Hit.Hit&&(Hit.Shape<0||Boxes[Hit.Shape].Part!=L.Part))return;
    }
    bool Human=Who==0;
    bool Box=L.Type==ELoot::Case||L.Type==ELoot::Supply;
    if(Box)
    {
        A.Caches++;
        if(L.Part!=-1&&Parts.IsValidIndex(L.Part))
        {
            auto& Part=Parts[L.Part];Part.Active=false;
            Erase(Part.Slot);
            for(int Tile:Part.ShadowTiles)Scene.Changed.Add(Tile);
        }
        Burst(L.P,RGB(0xffcb49),3,.66);
        A.Shield=FMath::Min(100.,A.Shield+(L.Type==ELoot::Supply||L.Sunken?76.:35.));
        A.Energy=FMath::Min(300,A.Energy+60);
        if(L.Sunken){A.AirSupply=1.;A.Returning=false;}
        if(L.Type==ELoot::Supply||L.Sunken)A.Medkits=FMath::Min(5,A.Medkits+2);
        if(Human)Sound(TEXT("case"),L.P,.81,1.,true);
        L.Type=ELoot::Blaster;L.Sunken=false;
    }
    FString Body;
    switch(L.Type)
    {
        case ELoot::Blaster:
        {
            int32 Slot=A.Slot;
            if(A.Gear[Slot].Id!=-1&&A.Gear[1-Slot].Id==-1)Slot=1-Slot;
            for(int J=0;J<2;++J)if(A.Gear[J].Id==L.Gear) Slot=J;
            FGear Before=A.Gear[Slot];
            if(Before.Id==L.Gear)
            {
                L.Quality=FMath::Max(Before.Level,L.Quality);
                A.Energy=FMath::Min(300,A.Energy+Kit(L.Gear).Capacity);
            }
            else if(Before.Id!=-1)
            {
                V P=A.P+Dir(A.Yaw)*.88;
                P.Z=FMath::Max(0.,Floor(P,A.P.Z+.77))+.15;
                SpawnItem(ELoot::Blaster,P,Before.Id,Before.Level,Before.Charges);
            }
            A.Slot=Slot;
            A.Gear[Slot]={L.Gear,L.Quality,Kit(L.Gear).Capacity};
            A.Load=A.Med=0.;A.SwapTimer=.37;A.Cool=.16;
            Body=FString(Tier(L.Quality))+TEXT("  /  ")+Kit(L.Gear).Label;
            if(Human)Sound(TEXT("equip"),L.P,.76,.98+L.Gear*.054,true);
            break;
        }
        case ELoot::Power:
            if(A.Energy>=300)return;
            A.Energy=FMath::Min(300,A.Energy+L.Amount);
            Body=FString::Printf(TEXT("+%d ENERGY"),L.Amount);
            break;
        case ELoot::Armor:
            if(A.Shield>=100.)return;
            A.Shield=FMath::Min(100.,A.Shield+L.Amount);
            Body=FString::Printf(TEXT("%d / 100"),FMath::RoundToInt32(A.Shield));
            if(Human) Look.Heal=.62;
            break;
        case ELoot::Medical:
            if(A.Medkits>=5)return;
            ++A.Medkits; Body=TEXT("H   TO RESTORE HEALTH");
            break;
        default:break;
    }
    Items[Index].Active=false;
    A.Interest=-1;A.Think=0;A.PathAt=0;A.Route.Reset();
    if(Human)
    {
        if(L.Type==ELoot::Blaster||Toast.Until<Time)
            Tell(ItemName(L),Body,L.Type==ELoot::Blaster?1.77:1.04,ItemColor(L));
        if(L.Type!=ELoot::Blaster)Sound(TEXT("pickup"),L.P,.65,1.05,true);
        NextItem=-1;
    }
}

void FMatch::HitPart(int32 Index,double Damage,V At)
{
    if(!Parts.IsValidIndex(Index))return;
    FPart& Piece=Parts[Index];
    if(!Piece.Active||Piece.Kind==EPart::Wreck)return;
    Piece.HP-=Damage;
    if(Piece.HP<=0.)
    {
        Burst(At,Piece.Kind==EPart::Tree?RGB(0x9ca75a):RGB(0xc2b7a4),1,1.32);
        Shatter(Index,At);
    }
}
void FMatch::Shatter(int32 Index,V Impact)
{
    if(!Parts.IsValidIndex(Index)||!Parts[Index].Active)return;
    BreakAway(Index,Impact);
    const auto Supported=Parts[Index].Dependents;
    for(int Child:Supported)Shatter(Child,Impact);
    auto& Piece=Parts[Index];
    V CenterP=Piece.Pos;
    if(!Piece.Shapes.IsEmpty())CenterP=Boxes[Piece.Shapes[0]].Center;
    if(Piece.Kind==EPart::Cache)
    {
        for(int I=0;I<Items.Num();++I)
        {
            FItem& L=Items[I];
            if(L.Part!=Index||!L.Active)continue;
            L.Type=ELoot::Blaster;L.Part=-1;L.Sunken=false;
        }
    }
    Sound(Piece.Kind==EPart::Tree?TEXT("tree"):TEXT("crash"),CenterP,.83,Roll(.88,1.12));
    if(Piece.Kind==EPart::Tree||Piece.Kind==EPart::Rock)
    {
        Burst(CenterP,Piece.Kind==EPart::Tree?RGB(0x6c8349):RGB(0x797875),4,1.4);
        return;
    }
    if(!Buildings.IsValidIndex(Piece.Structure))return;
    FStructure& B=Buildings[Piece.Structure];
    if(Piece.Kind==EPart::Wall)B.Remaining--;
    bool Collapse=(B.Walls>=2&&B.Remaining<=FMath::Max(1,B.Walls/3))||Piece.Kind==EPart::Base;
    if(B.Name==TEXT("turbine"))
    {
        for(int I=Rotors.Num()-1;I>=0;--I)if(V::Dist2D(Rotors[I].P,B.P)<7.)Rotors.RemoveAtSwap(I);
    }
    SettleLoot(B.P,FMath::Max(3.,Prefabs.FindChecked(B.Name).Size.Size2D()));
    if(!Collapse||B.Ruined)return;
    B.Ruined=true;
    TArray<int32> Detached;
    for(int32 PartId:B.Parts)
    {
        FPart& Part=Parts[PartId];
        if(!Part.Active)continue;
        Detached.Append(Part.Dependents);
        BreakAway(PartId,Impact);
    }
    V P=B.P;
    double Angle=B.Heading;
    Burst(P+Z(2.),RGB(0xb9a890),4,3.8);
    Sound(TEXT("collapse"),P,1.,Roll(.91,1.08));
    // Each collapse leaves solid remnants of its own façade. Recess the
    // wall footings into craters, and leave the centre line traversable.
    const V Bounds=Prefabs.FindChecked(B.Name).Size;
    const bool Industrial=B.Name==TEXT("hangar")||B.Name==TEXT("depot")||B.Name==TEXT("citrus")||B.Name==TEXT("relay")||
        B.Name==TEXT("crane")||B.Name==TEXT("observatory");
    if(B.Name!=TEXT("rubble")&&B.Name!=TEXT("arch")&&B.Name!=TEXT("pier")&&B.Name!=TEXT("stack")&&B.Walls>=2)
    {
        const V F=Dir(Angle);
        const int Salt=Index*41+Seed;
        int FirstRemnant=Parts.Num();
        auto PlaceRuin=[&](const TCHAR* Asset,double X,double Y,double Heading,int Ion)
        {
            V Origin=Ground(P+Rot(V(X,Y,0),F));
            if(Origin.Z<-.45)return;
            V Across=Side(Dir(Heading))*2.36;
            double EdgeH=FMath::Min(Height(Origin+Across),Height(Origin-Across));
            Origin.Z=FMath::Min(Origin.Z+.019,EdgeH+.53);
            PlaceBuilding(Asset,Origin,Heading+(Hash(Salt+Ion)-.5)*9.,false);
        };
        double X0=FMath::Max(2.78,Bounds.X*.5-1.6);
        double Y0=FMath::Max(2.61,Bounds.Y*.5-1.63);
        double Flip=Hash(Salt+8)<.5?-1.:1.;
        PlaceRuin(Industrial?TEXT("ruin_truss"):TEXT("ruin_door"),-X0,0.,Angle,1);
        PlaceRuin(Industrial?TEXT("ruin_truss"):TEXT("ruin_wall"),X0,Flip*(Y0-2.37),Angle+180.,2);
        if(Y0>4.5)PlaceRuin(TEXT("ruin_wall"),0.,-Flip*Y0,Angle+Flip*90.,3);
        if(Bounds.X>13.)PlaceRuin(TEXT("ruin_truss"),-X0*.4,Flip*Y0,Angle-Flip*90.,4);
        PlaceRuin(TEXT("ruin_slab"),0.,0.,Angle,5);
        if(Bounds.X>14.&&Bounds.Y>14.)
        {
            PlaceRuin(TEXT("rubble"),-X0*.55,-Y0*.49,Angle+47.,6);
            PlaceRuin(TEXT("ruin_slab"),X0*.64,Y0*.35,Angle+118.,7);
            PlaceRuin(TEXT("ruin_door"),X0,-Flip*(Y0-2.44),Angle+180.,8);
        }
        for(int I=FirstRemnant;I<Parts.Num();++I)UncoverItems(I);
    }
    // A subsidiary cache can itself remove parts and grow the buildings array.
    // Defer those callbacks until we are finished with all structure references.
    for(int Child:Detached)Shatter(Child,Impact);
    SettleLoot(P,FMath::Max(26.,Bounds.Size2D()));
}
}
