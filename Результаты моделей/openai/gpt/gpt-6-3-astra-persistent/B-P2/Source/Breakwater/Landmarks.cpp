#include "District.h"
#include "Raid.h"
#include "../../Art/Airbase/Airbase.inl"
#include "../../Art/Coast/Coast.inl"
#include "../../Art/Hospital/Hospital.inl"
#include "../../Art/Fort/Fort.inl"
#include "../../Art/Scoglio/Scoglio.inl"
#include "../../Art/Hotel/Hotel.inl"
#include "../../Art/Motor/Ferry.inl"
#include "../../Art/Terminal/Terminal.inl"
#include "../../Art/Motor/Tactical.inl"

int32 FCivilWorks::Monument(const FPlan& Base,EMonument Kind,int32 Number)
{
    const FTransform Pose=Base.Pose();
    const FString Tail=Number==3?TEXT("03"):Number==5?TEXT("05"):TEXT("");
    const BWAero::FLadder* Access=nullptr;
    UMaterialInterface* FinishSheet=nullptr;
    TConstArrayView<BWAero::FPiece> Parts;
    TConstArrayView<FVector> Drops;
    FVector Span=FVector(1000);
    FString Low;
    float Entry=0;
    switch(Kind)
    {
        case EMonument::Hangar:
            Parts=MakeArrayView(BWAero::Hangar);
            Drops=MakeArrayView(BWAero::HangarLoot);
            FinishSheet=Raid.Equipment(TEXT("Aero"));
            Span=FVector(2836,3640,1180);
            Low=TEXT("AeroHangarLow")+Tail;
            Entry=1418;
            Door(Base.Child(-1418,0,0,180));
            break;
        case EMonument::Tower:
            Parts=MakeArrayView(BWAero::Tower);
            Drops=MakeArrayView(BWAero::TowerLoot);
            Access=&BWAero::TowerLadder;
            FinishSheet=Raid.Equipment(TEXT("Aero"));
            Span=FVector(844,882,1320);
            Entry=380;
            Low=TEXT("AeroTowerLow");
            break;
        case EMonument::Light:
            Parts=MakeArrayView(BWCoast::Lighthouse);
            Drops=MakeArrayView(BWCoast::LighthouseLoot);
            Access=&BWCoast::LighthouseLadder;
            FinishSheet=Raid.Equipment(TEXT("CoastTown"));
            Span=FVector(908,908,2600);
            Entry=510;
            break;
        case EMonument::Chapel:
            Parts=MakeArrayView(BWCoast::Chapel);
            Drops=MakeArrayView(BWCoast::ChapelLoot);
            Access=&BWCoast::ChapelLadder;
            FinishSheet=Raid.Equipment(TEXT("CoastTown"));
            Span=FVector(1680,845,830);
            Entry=770;
            Door(Base.Child(-362,361,0,90));
            Door(Base.Child(786,-502));
            break;
        case EMonument::Fort:
            Parts=MakeArrayView(BWFort::Fort);
            Drops=MakeArrayView(BWFort::FortLoot);
            FinishSheet=Raid.Equipment(TEXT("Fort"));
            Span=BWFort::FortSpan;
            Low=TEXT("FortLow");
            for(const auto& Gate:BWFort::FortDoors)
                Door(Base.Child(Gate.Center.X,Gate.Center.Y,0,Gate.Yaw));
            break;
        case EMonument::Hotel:
            Parts=MakeArrayView(BWHotel::Hotel);
            Drops=MakeArrayView(BWHotel::HotelLoot);
            FinishSheet=Raid.Equipment(TEXT("Hotel"));
            Span=BWHotel::HotelSpan;
            Low=TEXT("HotelLow");
            for(const auto& Gate:BWHotel::HotelDoors)
                Door(Base.Child(Gate.Center.X,Gate.Center.Y,0,Gate.Yaw));
            break;
        case EMonument::Bastion:
            Parts=MakeArrayView(BWScoglio::Scoglio);
            Drops=MakeArrayView(BWScoglio::ScoglioLoot);
            FinishSheet=Raid.Equipment(TEXT("Scoglio"));
            Span=BWScoglio::ScoglioSpan;
            Low=TEXT("ScoglioLow");
            for(const auto& Gate:BWScoglio::ScoglioDoors)
                Door(Base.Child(Gate.Center.X,Gate.Center.Y,0,Gate.Yaw));
            break;
        case EMonument::Passenger:
            Parts=MakeArrayView(BWTerminal::Terminal);
            Drops=MakeArrayView(BWTerminal::TerminalLoot);
            FinishSheet=Raid.Equipment(TEXT("Terminal"));
            Span=BWTerminal::TerminalSpan;
            Low=TEXT("TerminalLow");
            for(const auto& Gate:BWTerminal::TerminalDoors)
                Door(Base.Child(Gate.Center.X,Gate.Center.Y,0,Gate.Yaw));
            break;
        case EMonument::Ship:
            Parts=MakeArrayView(BWFerry::Pieces);
            Drops=MakeArrayView(BWFerry::Loot);
            FinishSheet=Raid.Equipment(BWFerry::Atlas);
            Span=BWFerry::Span;
            Low=BWFerry::Low;
            Door(Base.Child(842,0,340,180));
            Door(Base.Child(3746,0,820,180),false);
            Door(Base.Child(5680,0,1160,180),false);
            break;
        case EMonument::Hospital:
            Parts=MakeArrayView(BWHospital::Hospital);
            Drops=MakeArrayView(BWHospital::HospitalLoot);
            FinishSheet=Raid.Equipment(TEXT("Hospital"));
            Span=FVector(3120,3140,512);
            Low=TEXT("HospitalLow");
            for(const auto& Gate:BWHospital::HospitalDoors)
                Door(Base.Child(Gate.Center.X,Gate.Center.Y,0,Gate.Yaw));
            break;
    }
    if(Entry>0) Door(Base.Child(Entry,0));
    const auto Marker=Kind==EMonument::Ship?Base.Child(BWFerry::Center.X,0,-270):Base;
    const int32 Building=Structure(Marker,Span);
    auto& Block=Set.Buildings[Building];
    auto JoinFloors=[&](const auto& Steps,const auto& Doors)
    {
        auto& Hub=Set.Concourses.AddDefaulted_GetRef();
        Hub.Building=Building;
        Hub.Site=Pose;
        Hub.Half=Block.Half;
        for(const auto& Run:Steps)
            Hub.Stairs.Add({Pose.TransformPosition(Run.Bottom),Pose.TransformPosition(Run.Top)});
        for(const auto& Exit:Doors)
            Hub.Doors.Add(Pose.TransformPosition(Exit.Center+BW::East(Exit.Yaw)*108));
    };
    if(Kind==EMonument::Passenger) JoinFloors(BWTerminal::TerminalStairs,BWTerminal::TerminalDoors);
    if(Kind==EMonument::Bastion) JoinFloors(BWScoglio::ScoglioStairs,BWScoglio::ScoglioDoors);
    Block.Fabric=Kind==EMonument::Hospital;
    int32 LadderPart=-1,DeckPart=-1;
    TMap<FString,int32> ByName;
    for(const auto& Tile:Parts)
    {
        FString Name=Tile.Name;
        using namespace BWAero;
        EStuff Type=Tile.Material==Glass?EStuff::Glass:(Tile.Material==Concrete?EStuff::Concrete:EStuff::Metal);
        const bool BaseWall=Kind!=EMonument::Ship && Tile.Section==BWAero::Wall && Tile.NumBoxes && Tile.Box[0].Center.Z-Tile.Box[0].HalfSize.Z<122;
        float HP=Tile.Material==Glass?22:Tile.Material==Concrete?785:Tile.Material==Steel?458:143;
        if(Tile.Section==Roof) HP=Tile.Material==Concrete?555:345;
        if(Tile.Section==Foundation) HP=-1;
        if(Tile.Section==Ladder) HP=560;
        if(Tile.Section==Deck) HP=1250;
        if(Block.Fabric)
        {
            if((Tile.Section==Roof || Tile.Section==BWAero::Wall) && Tile.Material==Equipment)
            {
                Type=EStuff::Cloth;
                HP=Tile.Section==Roof?79.f:113.f;
            }
            if(Name==TEXT("HospitalPower")) Type=EStuff::Fuel;
            if(Name==TEXT("HospitalDeck") || Name==TEXT("HospitalCanopyMat")) HP=-1;
        }
        if(Kind==EMonument::Fort)
        {
            if(Tile.Material==Concrete)
            {
                Type=EStuff::Stone;
                HP=Tile.Section==BWAero::Wall?988.f:687.f;
            }
            if(Name==TEXT("FortGrade")) HP=-1;
            if(Name==TEXT("FortPower")) Type=EStuff::Fuel;
        }
        if(Kind==EMonument::Bastion)
        {
            if(Tile.Material==Concrete)
            {
                Type=EStuff::Stone;
                HP=Tile.Section==BWAero::Wall?968.f:654.f;
            }
            if(Name==TEXT("ScoglioPower")) Type=EStuff::Fuel;
            if(Tile.Section==Deck && Tile.NumBoxes && Tile.Box[0].Center.Z<0) HP=-1;
        }
        if(Kind==EMonument::Hotel)
        {
            if(Tile.Section==BWAero::Wall && Tile.Material==Concrete) HP=636;
            if(Name==TEXT("HotelPower")) Type=EStuff::Fuel;
            if(Tile.Section==Deck && Tile.NumBoxes && Tile.Box[0].Center.Z<0) HP=-1;
        }
        if(Kind==EMonument::Passenger)
        {
            if(Name==TEXT("TerminalPower")) Type=EStuff::Fuel;
            if(Tile.Section==Deck && Tile.NumBoxes && Tile.Box[0].Center.Z<0) HP=-1;
        }
        if(Name==TEXT("CoastLPower") || Name==TEXT("AeroHPower") || Name==TEXT("AeroTPower")) Type=EStuff::Fuel;
        bool Numbered=Name==TEXT("AeroHFrontA") || Name==TEXT("AeroHFrontC") ||
            Name==TEXT("AeroHNorthB") || Name==TEXT("AeroHRearB") || Name==TEXT("AeroHSouthB");
        int32 Group=Set.Batch(Numbered?Name+Tail:Name,FinishSheet,Tile.Material==Equipment && !Block.Fabric?59800:0,Tile.Material!=Glass);
        const int32 Id=Set.Piece(Set.Place(Group,Pose),Type,HP,Building,BaseWall);
        ByName.Add(Name,Id);
        for(int32 I0=0;I0<Tile.NumBoxes;++I0)
        {
            const auto& Box=Tile.Box[I0];
            Set.Box(Id,Pose.TransformPosition(Box.Center),Box.HalfSize,Base.Angle+Box.Yaw,Box.Rise);
        }
        if(Tile.Section==Ladder) LadderPart=Id;
        if(Tile.Section==Deck) DeckPart=Id;
        if(Name==TEXT("CoastLLamp")) Set.Rotors.Add({Id,30});
    }
    auto Link=[&](FString Parent,FString Child)
    {
        if(auto* Root=ByName.Find(Parent))
            if(auto* Target=ByName.Find(Child)) Block.Links.Emplace(*Root,*Target);
    };
    if(Kind==EMonument::Hangar)
    {
        Link(TEXT("AeroHRoofB"),TEXT("AeroHCrane"));
        Link(TEXT("AeroHRearA"),TEXT("AeroHPower"));
    }
    if(Kind==EMonument::Tower)
    {
        for(const TCHAR* Suffix:{TEXT("N"),TEXT("S"),TEXT("F"),TEXT("R")})
        {
            Link(FString(TEXT("AeroTCab"))+Suffix,FString(TEXT("AeroTPane"))+Suffix);
            Link(FString(TEXT("AeroTLower"))+Suffix,FString(TEXT("AeroTMid"))+Suffix);
            Link(FString(TEXT("AeroTMid"))+Suffix,FString(TEXT("AeroTUpper"))+Suffix);
        }
        Link(TEXT("AeroTRoof"),TEXT("AeroTCrown"));
    }
    if(Kind==EMonument::Light)
    {
        for(int32 S=0;S<4;++S)
        for(int32 Z=0;Z<3;++Z)
            Link(FString::Printf(TEXT("CoastLS%d%d"),Z,S),FString::Printf(TEXT("CoastLS%d%d"),Z+1,S));
        Link(TEXT("CoastLCage"),TEXT("CoastLLamp"));
        Link(TEXT("CoastLCage"),TEXT("CoastLDome"));
    }
    if(Kind==EMonument::Chapel)
    {
        Link(TEXT("CoastCPortal"),TEXT("CoastCGable"));
        Link(TEXT("CoastCGable"),TEXT("CoastCRose"));
        Link(TEXT("CoastCRN0"),TEXT("CoastCLights"));
    }
    if(Block.Fabric)
    {
        Link(TEXT("HospitalShade1"),TEXT("HospitalTriageCurtain"));
        Link(TEXT("HospitalFly2"),TEXT("HospitalPartition"));
        Link(TEXT("HospitalFly0"),TEXT("HospitalRearScreen"));
        for(int32 N=0;N<8;++N)
        {
            bool Side=N>=5;
            auto Fixture=FString(Side?TEXT("HospitalShade"):TEXT("HospitalFly"))+FString::FromInt(Side?N-5:N);
            FVector Origin=Side?Base.At(-260+(N-5)*480,1190,218):Base.At(-1200+N*480,0,280);
            auto Color=N%2==0?FLinearColor(1,.84,.69):FLinearColor(.74,.9,1);
            auto* Lamp=Raid.Light(nullptr,Origin,Color,Side?450:605,Raid.Sky.Radiance*(Side?1.19f:1.75f));
            Set.Lamps.Add({Lamp,ByName.FindChecked(Fixture),ByName.FindChecked(TEXT("HospitalPower"))});
        }
    }
    if(Kind==EMonument::Fort)
    {
        for(const auto& Pair:BWFort::FortLinks) Link(Pair.Parent,Pair.Child);
        for(const auto& Lamp:BWFort::FortLights)
        {
            FLinearColor Hue=Lamp.Warm?FLinearColor(1,.70,.46):FLinearColor(.74,.91,1);
            auto* Bulb=Raid.Light(nullptr,Pose.TransformPosition(Lamp.Center),Hue,Lamp.Radius,Raid.Sky.Radiance*(Lamp.Warm?2.45f:1.9f));
            Set.Lamps.Add({Bulb,ByName.FindChecked(Lamp.Part),ByName.FindChecked(TEXT("FortPower"))});
        }
    }
    if(Kind==EMonument::Bastion)
    {
        for(auto& Pair:BWScoglio::ScoglioLinks) Link(Pair.Parent,Pair.Child);
        for(auto& Lamp:BWScoglio::ScoglioLights)
        {
            FLinearColor Hue=Lamp.Warm?FLinearColor(1,.70,.442):FLinearColor(.74,.923,1);
            auto* Bulb=Raid.Light(nullptr,Pose.TransformPosition(Lamp.Center),Hue,Lamp.Radius,Raid.Sky.Radiance*(Lamp.Warm?2.16f:1.75f));
            Set.Lamps.Add({Bulb,ByName.FindChecked(Lamp.Part),ByName.FindChecked(TEXT("ScoglioPower")),13000});
        }
        for(const auto& Tree:BWScoglio::ScoglioTrees) Plant(Base.Child(Tree.X,Tree.Y),5,Range(.81f,1.08f));
        for(const auto& Prop:BWScoglio::ScoglioProps)
            Stock(FString(Prop.Name).RightChop(3),Base.Child(Prop.Center.X,Prop.Center.Y,Prop.Center.Z,Prop.Yaw));
    }
    if(Kind==EMonument::Hotel)
    {
        for(const auto& Pair:BWHotel::HotelLinks) Link(Pair.Parent,Pair.Child);
        for(const auto& Lamp:BWHotel::HotelLights)
        {
            auto Hue=Lamp.Warm?FLinearColor(1,.667f,.414f):FLinearColor(.682f,.899f,1);
            auto* Bulb=Raid.Light(nullptr,Pose.TransformPosition(Lamp.Center),Hue,Lamp.Radius,Raid.Sky.Radiance*(Lamp.Warm?1.95f:1.75f));
            Set.Lamps.Add({Bulb,ByName.FindChecked(Lamp.Part),ByName.FindChecked(TEXT("HotelPower")),10400});
        }
        for(const auto& Tree:BWHotel::HotelTrees)
            Plant(Base.Child(Tree.X,Tree.Y),5,Range(.85f,1.22f));
        for(const auto& Prop:BWHotel::HotelProps)
            Stock(FString(Prop.Name).RightChop(3),Base.Child(Prop.Center.X,Prop.Center.Y,Prop.Center.Z,Prop.Yaw));
    }
    if(Kind==EMonument::Passenger)
    {
        for(auto& Pair:BWTerminal::TerminalLinks) Link(Pair.Parent,Pair.Child);
        for(auto& Lamp:BWTerminal::TerminalLights)
        {
            FLinearColor Hue=Lamp.Warm?FLinearColor(1,.702,.445):FLinearColor(.74,.923,1);
            auto* Bulb=Raid.Light(nullptr,Pose.TransformPosition(Lamp.Center),Hue,Lamp.Radius,Raid.Sky.Radiance*(Lamp.Warm?2.16f:1.75f));
            Set.Lamps.Add({Bulb,ByName.FindChecked(Lamp.Part),ByName.FindChecked(TEXT("TerminalPower")),12000});
        }
    }
    if(Kind==EMonument::Ship)
    {
        for(auto& Pair:BWFerry::Links) Link(Pair.Parent,Pair.Child);
        for(auto& Lamp:BWFerry::Lights)
        {
            FLinearColor Hue=Lamp.Center.Z<800?FLinearColor(.76,.929,1):FLinearColor(1,.746,.517);
            auto* Bulb=Raid.Light(nullptr,Pose.TransformPosition(Lamp.Center),Hue,Lamp.Radius,Raid.Sky.Radiance*2.35f);
            Set.Lamps.Add({Bulb,ByName.FindChecked(Lamp.Part),ByName.FindChecked(TEXT("MotFerryHelm")),12400});
        }
        for(const auto& Boarding:BWFerry::Ladders)
        {
            FVector Start=Pose.TransformPosition(Boarding.Bottom);
            // Swimmers keep their eyes above the swell, feet 114 cm below it.
            Start.Z-=90;
            FVector Top=Pose.TransformPosition(Boarding.Top);
            FVector Exit=Pose.TransformPosition(Boarding.Exit);
            // The rails project 34 cm from the hull. The locator is
            // 12 cm beyond them. Keep one full forearm of clearance.
            FVector Inward=(Exit-Top).GetSafeNormal2D();
            Set.Ladders.Add({Start-Inward*48,Top-Inward*48,Exit,Inward,Boarding.Radius,
                ByName.FindChecked(TEXT("MotFerryBoarding")),ByName.FindChecked(TEXT("MotFerryPromMid")),Site,60,30,true});
        }
    }
    if(Access)
    {
        const FVector Start=Pose.TransformPosition(Access->Bottom);
        const FVector Top=Pose.TransformPosition(Access->Top);
        const FVector Exit=Pose.TransformPosition(Access->Exit);
        Set.Ladders.Add({Start,Top,Exit,(Top-Exit).GetSafeNormal2D(),Access->Radius,LadderPart,DeckPart,Site});
        auto& Path=Set.Ladders.Last();
        if(Kind==EMonument::Light) {Path.Reach=62;Path.Rung=2140.f/70;}
        if(Kind==EMonument::Chapel) {Path.Reach=59;Path.Rung=848.f/28;}
        if(Kind==EMonument::Tower) {Path.Reach=50;Path.Rung=30;}
        for(int32 Id:Block.Parts)
        {
            const auto& Panel=Set.Pieces[Id];
            if(DeckPart<0 || Id==DeckPart || Panel.Count<=0) continue;
            const auto& Shape=Set.Barriers[Panel.First];
            if(Shape.Center.Z-Shape.Half.Z>=Top.Z-35) Block.Links.Emplace(DeckPart,Id);
        }
    }
    if(!Low.IsEmpty())
    {
        Block.Distant=Set.Place(Set.Batch(Low,FinishSheet),Pose);
        Set.DistantBlocks.Add(Building);
    }
    for(int32 K=0;K<Drops.Num();++K)
    {
        // The narrow catwalk at the tower's front is a lookout.
        // Leave it clear of boxes and keep the reserve by the rear door.
        const FVector L=(Kind==EMonument::Tower && K==4)?FVector(-519,427,Drops[K].Z):Drops[K];
        if(Block.Fabric)
        {
            if(K==1 || K==10) Supply(Base.Child(L.X,L.Y,L.Z,Range(-14,28)),0);
            else if(K==9 || K==5 || (K%2==0 && Chance(.57f)))
                Supply(Base.Child(L.X,L.Y,L.Z,Range(-90,90)),K==5?5:4,true);
            continue;
        }
        if(Kind==EMonument::Ship || Kind==EMonument::Passenger)
        {
            bool Ferry=Kind==EMonument::Ship;
            if(K>1 && K!=18 && Chance(Ferry?.46f:.52f)) continue;
            bool Elite=Ferry && K==18;
            bool Heavy=Ferry && K==4;
            int32 Type=Elite?3:Heavy?2:(Ferry || K%3==0)?1:0;
            Supply(Base.Child(L.X,L.Y,L.Z+1,Range(-80,80)),Type,!Elite && !Heavy && K%2==1);
            continue;
        }
        if(Kind==EMonument::Hotel)
        {
            if(K==12 || (K>2 && Chance(K<14?.39f:.5f))) continue;
            const int32 Type=K==2?3:K==0 || K==7 || K%5==1?1:0;
            Supply(Base.Child(L.X,L.Y,L.Z+1,Range(-36,69)),Type,!Type && K%2);
            continue;
        }
        if(Kind==EMonument::Bastion)
        {
            if(K>3 && Chance(.43f)) continue;
            const int32 Type=K==2?3:K==1?2:K%6==0?0:1;
            Supply(Base.Child(L.X,L.Y,L.Z+1,Range(-41,64)),Type,Type<2 && K%2!=1);
            continue;
        }
        int32 Level=Kind==EMonument::Chapel?0:1;
        if(L.Z>200 && (Kind==EMonument::Chapel || K==2)) Level=3;
        if(Kind==EMonument::Hangar && (K==2 || K==4) && Chance(.72f)) continue;
        if(Kind==EMonument::Tower && K==3) continue;
        const float Facing=Kind==EMonument::Tower && K==4?Range(83,97):Range(-22,26);
        Supply(Base.Child(L.X,L.Y,L.Z,Facing),Level,Level!=3 && K%2!=0);
    }
    return Building;
}

int32 FCivilWorks::Park(const FPlan& Base,int32 Kind)
{
    auto* Skin=Raid.Equipment(TEXT("Mot"));
    const auto& Vehicle=BWTactical::Spec(Kind);
    const auto Pose=Base.Pose();
    const FStamp Body=Set.Place(Set.Batch(Vehicle.Body,Skin,79600),Pose);
    if(Vehicle.Gear) Set.Attach(Body,Set.Place(Set.Batch(Vehicle.Gear,Skin,46400),Pose));
    if(Vehicle.Prop) Set.Attach(Body,Set.Place(Set.Batch(Vehicle.Prop,Skin,25900),BWTactical::Prop(Range(0,6.28))*Pose));
    bool Charred=Kind==BWTactical::TruckBurn;
    int32 Id=Set.Piece(Body,Charred?EStuff::Metal:EStuff::Fuel,Charred?675:376);
    for(int32 K=0;K<Vehicle.NumBoxes;++K)
    {
        const auto& Box=Vehicle.Box[K];
        Set.Box(Id,Pose.TransformPosition(Box.Center),Box.Extent,Base.Angle);
    }
    float Radius=FMath::Clamp(Vehicle.Size.Y*.54,102.,380.);
    for(int32 K=-1;K<=1;++K)
        Set.CastShade(Base.At(.285*Vehicle.Size.X*K,0),Radius,Vehicle.Size.Z*.77);
    return Id;
}
