#include "Raid.h"
#include "Engine/StaticMesh.h"
using namespace BW;

namespace SupplyDetail
{
static const TCHAR* Models[]={TEXT("ArmAmmo9"),TEXT("ArmAmmo556"),TEXT("ArmAmmo762"),TEXT("ArmAmmoAT"),
    TEXT("ArmFrag"),TEXT("ArmMed"),TEXT("ArmRevive"),TEXT("ArmPlate"),TEXT("ArmRadio"),TEXT("ArmBinoculars"),
    TEXT("ArmAmmo12"),TEXT("ArmAmmo338"),TEXT("ArmFitCove"),TEXT("ArmFitAER"),TEXT("ArmFitBeam"),TEXT("ArmNV"),
    TEXT("ArmSmokeCase"),TEXT("ArmCarrickCase")};
static const float Lifts[]={2.8f,4.4f,5.2f,8.f,4.3f,3.1f,2.5f,1.8f,2.6f,3.6f,4.6f,4.28f,2.84f,3.37f,2.32f,7.53f,6.027f,3.873f};
static const TCHAR* Labels[]={TEXT("9 mm rounds"),TEXT("5.56 rounds"),TEXT("7.62 rounds"),TEXT("AT munition"),
    TEXT("Frag grenade"),TEXT("Trauma kit"),TEXT("Revival kit"),TEXT("Armor plate"),TEXT("Recon radio"),TEXT("Binoculars"),
    TEXT("12 ga shells"),TEXT(".338 rounds"),TEXT("Cove 07 suppressor"),TEXT("AER MX/3 magnifier"),TEXT("Beam L4 light"),TEXT("Tern N-2"),
    TEXT("Lark smoke"),TEXT("Carrick charge")};
static_assert(UE_ARRAY_COUNT(Models)==UE_ARRAY_COUNT(Lifts) && UE_ARRAY_COUNT(Models)==UE_ARRAY_COUNT(Labels));
static int32 Item(const FStore& S)
{
    for(int I=0;I<3;++I) if(S.Tools&(1<<I)) return 12+I;
    if(S.Tern) return 15;
    if(S.Charges) return 17;
    if(S.Smokes) return 16;
    if(S.Trauma) return 6;
    if(S.Radios>0) return 8;
    if(S.Glasses) return 9;
    if(S.Care) return 5;
    if(S.Plates) return 7;
    if(S.Grenades) return 4;
    for(int32 I=BWGun::AmmoCount-1;I>=0;--I) if(S.Ammo[I]) return I<4?I:I+6;
    return -1;
}
}

void FStore::Stow(FPockets& Pack)
{
    static const int32 MaxReserve[]={216,300,120,6,56,35};
    static_assert(UE_ARRAY_COUNT(MaxReserve)==BWGun::AmmoCount);
    for(int I=0;I<BWGun::AmmoCount;++I)
    {
        Pack.Ammo[I]=FMath::Min(MaxReserve[I],Pack.Ammo[I]+Ammo[I]);
        Ammo[I]=0;
    }
    Pack.Kits=FMath::Min(4,Pack.Kits+Care);
    Pack.Frags=FMath::Min(5,Pack.Frags+Grenades);
    Pack.Smokes=FMath::Min(4,Pack.Smokes+Smokes);
    Pack.Charges=FMath::Min(3,Pack.Charges+Charges);
    Pack.Armor=FMath::Min(6,Pack.Armor+Plates);
    Pack.Radio=FMath::Min(2,Pack.Radio+Radios);
    Pack.Stash(Tools);
    Pack.Stash(SpareTools);
    Tools=SpareTools=0;
    Pack.Revive|=Trauma;
    Pack.Glasses|=Glasses;
    Pack.Tern|=Tern;
    Care=Plates=Grenades=Radios=Smokes=Charges=0;
    Trauma=Glasses=Tern=false;
}
FString FStore::Label() const
{
    if(Type==EItem::Pallet) return TEXT("Open airdrop");
    if(Display.Valid()) return ArmSpec(Display.Key).Name;
    if(Type==EItem::Rucksack) return TEXT("Field pack");
    int32 K=SupplyDetail::Item(*this);
    return K>=0?SupplyDetail::Labels[K]:TEXT("Supplies");
}
FString FStore::Detail() const
{
    if(Type==EItem::Pallet) return TEXT("RARE WEAPONS    /    REVIVAL KIT    /    RECON");
    TArray<FString> List;
    if(Display.Valid())
    {
        List.Add(RoundsFor(Display.Key).Category);
        int32 Supply=RoundsFor(Display.Key).Supply;
        List.Add(FString::Printf(TEXT("%s   %d + %d"),AmmoLabel(Supply),Display.Rounds,Ammo[Supply]));
    }
    for(int Bit:{1,2,4})
    {
        if((Tools|Display.Parts)&Bit) List.Add(FitLabel::Short(Bit));
    }
    if(Care) List.Add(TEXT("MED"));
    if(Plates) List.Add(TEXT("ARMOR"));
    if(Grenades) List.Add(TEXT("FRAG"));
    if(Smokes) List.Add(TEXT("SMOKE"));
    if(Charges) List.Add(TEXT("CARRICK"));
    if(Trauma) List.Add(TEXT("REVIVE"));
    if(Radios) List.Add(TEXT("RADIO"));
    if(Glasses) List.Add(TEXT("OPTICS"));
    if(Tern) List.Add(TEXT("NVG"));
    if(List.Num()==0)
    {
        for(int I=0;I<BWGun::AmmoCount;++I)
            if(Ammo[I]>0) List.Add(FString::Printf(TEXT("+%d %s"),Ammo[I],AmmoLabel(I)));
    }
    return FString::Join(List,TEXT("    "));
}
void FRaid::PreloadSupplies()
{
    for(const TCHAR* T:SupplyDetail::Models) Model(T);
    for(const TCHAR* M:{TEXT("ArmCrate"),TEXT("ArmCrateLow"),TEXT("ArmCrateLid"),TEXT("ArmCrateLidLow")}) Model(M);
}

void FRaid::IssueLoot()
{
    FRandomStream Gen(Seed^0x35815), GlassCases(Seed^0x9c5e1f);
    auto Chance=[&](float P){ return Gen.FRand()<P; };
    Stock.Items.Reserve(Field.Supplies.Num()+100);
    int32 CountGun=0,CountChest=0;
    for(const auto& P:Field.Supplies)
    {
        FVector Q=P.Position;
        const double Z=Field.Floor(Q,19,Q.Z+7);
        if(Z<0 || Z<Q.Z-44) continue;
        Q.Z=Z+.75;
        bool Good=Field.Room(Q,47,45);
        if(!Good)
        {
            for(int32 J=0;J<21 && !Good;++J)
            {
                FVector Candidate=Q+East(J*137.f)*(63+6.6f*J);
                double Floor=Field.Floor(Candidate,26,Q.Z+8);
                if(Floor<Q.Z-13 || !Field.Room(Candidate+Up(8),49,63)) continue;
                Candidate.Z=Floor+1;
                Q=Candidate;
                Good=true;
            }
        }
        if(!Good) continue;
        FStore Item;
        Item.Yaw=P.Yaw;
        Item.Point=Q;
        Item.District=P.Site;
        if(P.Type==4 || P.Type==5)
        {
            Item.Trauma=P.Type==5;
            Item.Care=Item.Trauma?1:Gen.RandRange(1,2);
            Item.Type=Item.Trauma?EItem::Trauma:EItem::Med;
            Stock.Items.Add(Item);
            continue;
        }
        Item.Military=P.Type>0;
        Item.Type=P.Exposed?EItem::Weapon:EItem::Crate;
        bool Crate=Item.Type==EItem::Crate;
        if(Crate) ++CountChest;
        if(Crate || Chance(.61f))
        {
            ++CountGun;
            static const int Close[]={0,0,0,0,0,0,2,2,2,2,2,1,1,1,5,6,6,6,6,6};
            static const int Heavy[]={0,0,0,0,0,1,1,1,2,2,4,4,4,4,5,5,5,6,6,7};
            static_assert(UE_ARRAY_COUNT(Close)==UE_ARRAY_COUNT(Heavy));
            int32 Key=(Item.Military?Heavy:Close)[Gen.RandRange(0,UE_ARRAY_COUNT(Close)-1)];
            if(P.Type==2) Key=4;
            if(P.Type==3) Key=Chance(.28f)?BWGun::Bolt:BWGun::DMR;
            Item.Display.Issue(Key);
            int32 Family=RoundsFor(Key).Supply;
            Item.Ammo[Family]=ArmSpec(Key).Capacity*(Key==5?1:2);
            if(Key==4) Item.Ammo[3]=3;
        }
        else
        {
            Item.Type=EItem::Ammo;
            if(Chance(.37f)) Item.Care=1;
            else if(Chance(.49f)) Item.Plates=2;
            else if(Chance(.55f)) Item.Grenades=1;
            else if(Chance(.5f)) Item.Radios=1;
            else Item.Trauma=true;
        }
        if(Crate)
        {
            Item.Plates=Item.Military?Gen.RandRange(1,3):Gen.RandRange(0,2);
            Item.Care=Chance(.61f)?1:0;
            Item.Grenades=Chance(.57f)?1:0;
            Item.Radios=Chance(Item.Military?.16f:.07f)?1:0;
            Item.Trauma=Chance(.08f);
            Item.Glasses=Chance(.13f);
        }
        if(!Sky.Night() && ((Item.Military && Crate) || Item.Type==EItem::Ammo))
            Item.Tern=GlassCases.FRand()<(Item.Military?.081f:.039f);
        Stock.Items.Add(Item);
    }
    // Give the fittings their own supply stream so that weapon and
    // medical placements stay reproducible over the same terrain seed.
    FRandomStream Mod(Seed^0x55fea193);
    int Counts[]={0,0,0};
    for(auto& Case:Stock.Items)
    {
        const bool Crate=Case.Type==EItem::Crate;
        if(!Crate && Case.Type!=EItem::Ammo) continue;
        float ChancePart=Case.Military?.81f:.52f;
        if(!Crate) ChancePart=.54f;
        if(Mod.FRand()>=ChancePart) continue;
        int Point=Mod.RandRange(0,8);
        int Part=Point<3?BWFit::Light:(Point<6 && (BWFit::Compatible(Case.Display.Key)&BWFit::Magnifier))?
            BWFit::Magnifier:BWFit::Suppressor;
        if(!Crate && Point==5) Part=BWFit::Magnifier;
        if(Crate && Case.Military && Mod.FRand()<.21f)
            Part|=Mod.RandRange(0,1)?BWFit::Light:BWFit::Magnifier;
        Case.Tools=Part;
        for(int I=0;I<3;++I) Counts[I]+=(Part>>I)&1;
    }
    FRandomStream Support(Seed^0x772801);
    int32 Larks=0,Carricks=0;
    for(auto& Case:Stock.Items)
    {
        const float K=Support.FRand();
        if(Case.Type==EItem::Crate)
        {
            if(K<(Case.Military?.216f:.095f)) Case.Charges=1;
            else if(K<(Case.Military?.413f:.256f)) Case.Smokes=1;
        }
        else if(Case.Type==EItem::Ammo && !Case.Tools && !Case.Tern)
        {
            if(K<.152f) Case.Charges=1;
            else if(K<.32f) Case.Smokes=1;
        }
        Larks+=Case.Smokes;
        Carricks+=Case.Charges;
    }
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Support Lark %d Carrick %d"),Larks,Carricks);
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Accessories Cove %d MX %d L4 %d"),Counts[0],Counts[1],Counts[2]);
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Distributed %d stores, %d weapon caches, %d firearms"),Stock.Items.Num(),CountChest,CountGun);
}

int32 FRaid::ChooseStore(const FTrooper& S,bool AllowTaken) const
{
    int32 Best=-1;
    float Score=MAX_flt;
    const FVector Origin=S.Eye();
    const FVector Axis=S.Facing.Vector();
    for(int32 I=0;I<Stock.Items.Num();++I)
    {
        const FStore& M=Stock.Items[I];
        if(M.Empty || M.Landing || (!AllowTaken && M.Open)) continue;
        const FVector Delta=M.Point-S.Feet;
        const float D2=Delta.SizeSquared();
        if(D2>288*288 || FMath::Abs(Delta.Z)>126) continue;
        FVector Target=M.Point+Up(M.Type==EItem::Pallet?82:22);
        float Dot=(Target-Origin).GetSafeNormal()|Axis;
        if(S.Id==0 && Dot<.03f && D2>121*121) continue;
        float Fit=FMath::Sqrt(D2)+259*(1-Dot);
        if(Fit>=Score || !Field.Sight(Origin,Target,M.Anchor)) continue;
        Score=Fit;
        Best=I;
    }
    return Best;
}

void FRaid::Salvage(FTrooper& Op,int32 Index)
{
    if(!Stock.Items.IsValidIndex(Index)) return;
    auto& Box=Stock.Items[Index];
    if(Box.Empty || Box.Landing || FVector::DistSquared(Box.Point,Op.Feet)>320*320 || !Op.Ready()) return;
    auto& Bag=Op.Bag;
    const bool Fresh=!Box.Open;
    if(Box.Type==EItem::Pallet)
    {
        Unpack(Op,Box.Shipment);
        return;
    }
    if(!Op.Id)
    {
        Stock.Picked=Box.Label().ToUpper();
        Stock.Flash=1.5f;
        Lens.Looted=1;
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Recovered %s at %s"),*Stock.Picked,*Box.Point.ToCompactString());
    }
    Cue(Fresh && Box.Type==EItem::Crate?EBeat::Supply:EBeat::Pickup,Box.Point,Up(1),Op.Id,int(Box.Type));
    if(Fresh && Box.Type==EItem::Crate) ++Op.Crates;
    if(Fresh) Box.OpenedAt=Time;
    Box.Open=true;
    const bool HasNewLens=Box.Tern && !Bag.Tern;
    Box.Stow(Bag);
    if(Box.Display.Valid())
    {
        int32 Key=Box.Display.Key;
        int32 Slot=Bag.Current;
        if(!Bag.Slots[0].Valid()) Slot=0;
        else if(Bag.Slots[1].Key==3) Slot=1;
        if(Bag.Slots[1-Slot].Key==Key) Slot=1-Slot;
        if(Bag.Slots[Slot].Key==Key)
        {
            Bag.Ammo[RoundsFor(Key).Supply]+=Box.Display.Rounds;
            Bag.Stash(Box.Display.Parts);
            Box.Display=FMagazine();
        }
        else
        {
            FMagazine Previous=Bag.Slots[Slot];
            Previous.Illuminated=false;
            Box.Display.Illuminated=false;
            Bag.Slots[Slot]=Box.Display;
            Bag.Current=Slot;
            Box.Display=Previous;
            Op.Handling=FHandlingState();
            Op.Handling.Raise=1;
            Op.Handling.Delay=.31f;
        }
    }
    Box.Empty=!Box.Display.Valid();
    if(!Op.Id && HasNewLens)
    {
        Stock.Picked=TEXT("TERN N-2    /    N   NIGHT VISION");
        Stock.Flash=3.12f;
    }
    else if(!Op.Id && Bag.NextPart() && !League)
    {
        Stock.Picked+=FString(TEXT("    /    J   FIT "))+FString(FitLabel::Type(Bag.NextPart())).ToUpper();
        Stock.Flash=2.84f;
    }
}

void FRaid::Scatter(FTrooper& S)
{
    if(S.Water || S.Drop!=EDescent::Ground) return;
    FStore DropItem;
    DropItem.Spawned=Time;
    DropItem.Point=S.Feet+Up(14);
    DropItem.Yaw=S.Facing.Yaw+63;
    DropItem.Type=EItem::Rucksack;
    DropItem.Display=S.Bag.Slots[0].Valid()?S.Bag.Slots[0]:S.Bag.Hand();
    DropItem.Tools=S.Bag.Loose;
    DropItem.SpareTools=S.Bag.Spare;
    if(S.Bag.Slots[0].Valid())
    {
        DropItem.SpareTools|=DropItem.Tools&S.Bag.Slots[1].Parts;
        DropItem.Tools|=S.Bag.Slots[1].Parts;
    }
    DropItem.Care=S.Bag.Kits;
    DropItem.Plates=S.Bag.Armor;
    DropItem.Radios=S.Bag.Radio;
    DropItem.Grenades=S.Bag.Frags;
    DropItem.Smokes=S.Bag.Smokes;
    DropItem.Charges=S.Bag.Charges;
    DropItem.Trauma=S.Bag.Revive;
    DropItem.Glasses=S.Bag.Glasses;
    DropItem.Tern=S.Bag.Tern;
    for(int I=0;I<BWGun::AmmoCount;++I) DropItem.Ammo[I]=S.Bag.Ammo[I];
    DropItem.Landing=true;
    Stock.Items.Add(DropItem);
}
void FRaid::TrackStores(float Dt)
{
    Stock.Flash=Dec(Stock.Flash,Dt);
    for(auto& S:Stock.Items)
    {
        if(!S.Landing || S.Type==EItem::Pallet) continue;
        float Z=Field.Floor(S.Point,18,S.Point.Z+6)+1;
        S.Speed+=Dt*1160;
        S.Point.Z=FMath::Max(double(Z),S.Point.Z-S.Speed*Dt);
        if(S.Point.Z<=Z+.4 || S.Point.Z< -80)
        {
            S.Landing=false;
            S.Speed=0;
            if(S.Point.Z< -55) S.Empty=true;
        }
    }
    Field.Viaduct.Focus=Field.Viaduct.Near(*this,Player());
    AccessFocus=NearestLadder(Player(),true);
    Stock.Focus=AccessFocus<0 && Player().Ready()?ChooseStore(Player(),true):-1;
    Fleet.Focus=AccessFocus<0 && Stock.Focus<0 && Player().Climb.Id<0?ChooseMotor(Player()):-1;
}
void FRaid::Use(FTrooper& S)
{
    if(S.Dead || S.Downed || S.Vehicle>=0) return;
    if(S.Id || League)
    {
        if(S.Brain.Motor>=0) Board(S,ChooseMotor(S));
        return;
    }
    const int32 Handle=Field.Viaduct.Near(*this,S);
    if(Handle>=0) {Field.Viaduct.Switch(*this,Handle);return;}
    const int32 Target=NearestLadder(S,true);
    if(Target>=0) {Mount(S,Target);return;}
    int32 I=S.Ready()?ChooseStore(S,true):-1;
    if(I>=0) Salvage(S,I);
    else Board(S,ChooseMotor(S));
}

void FRaid::DisplaySupplies()
{
    int32 Cursor=0;
    auto Paint=[&](int32 Index,const FString& Name,const FTransform& Pose,bool Shadow)
    {
        if(Cursor>=Stock.Pool.Num()) Stock.Pool.AddDefaulted();
        auto& Visual=Stock.Pool[Cursor++];
        UStaticMesh* Mesh=Model(Name);
        if(!Visual.Primitive)
            Visual.Primitive=Prop(Name,Equipment(TEXT("Arm")),Pose,nullptr,Shadow);
        else
        {
            if(Visual.Mesh!=Mesh) Visual.Primitive->SetStaticMesh(Mesh);
            if(Visual.Owner!=Index || !Pose.Equals(Visual.Primitive->GetRelativeTransform(),.001))
                Visual.Primitive->SetRelativeTransform(Pose);
            Visual.Primitive->SetCastShadow(Shadow);
            if(!Visual.Primitive->IsVisible()) Visual.Primitive->SetVisibility(true);
        }
        Visual.Owner=Index;
        Visual.Mesh=Mesh;
    };
    for(int32 I=0;I<Stock.Items.Num();++I)
    {
        auto& Item=Stock.Items[I];
        if(Item.Type==EItem::Pallet) continue;
        bool Crate=Item.Type==EItem::Crate;
        if(!Crate && Item.Empty) continue;
        float D2=FVector::DistSquared(Item.Point,Eye);
        if(D2>(Crate?8800*8800:4800*4800)) continue;
        FTransform T(FRotator(0,Item.Yaw,0),Item.Point);
        if(Crate)
        {
            bool Near=D2<1380*1380;
            float Phase=Item.Open?EaseOut((Time-Item.OpenedAt)*3.9f):0.f;
            const FVector Hinge(0,23.5,29);
            const FRotator Rotation(0,0,104*Phase);
            const FTransform Lid(Rotation,Hinge-Rotation.RotateVector(Hinge));
            Paint(I,Near?TEXT("ArmCrate"):TEXT("ArmCrateLow"),T,D2<5200*5200);
            Paint(I,Near?TEXT("ArmCrateLid"):TEXT("ArmCrateLidLow"),Lid*T,D2<5200*5200);
            if(!Item.Open || Item.Empty || Phase<.64f) continue;
        }
        float Lift=Crate?23.f:1.f;
        if(Item.Display.Valid())
        {
            FString Key=FString(TEXT("Arm"))+ArmSpec(Item.Display.Key).Key+TEXT("Low");
            FBox Bounds=Model(Key)->GetBoundingBox();
            FRotator Rotation(0,0,90);
            FVector Loc=Up(Lift+Bounds.GetExtent().Y)-Rotation.RotateVector(Bounds.GetCenter());
            const auto Place=FTransform(Rotation,Loc)*T;
            Paint(I,Key,Place,D2<2400*2400);
            if(Item.Display.Parts && D2<1830*1830)
            {
                auto Scheme=BWFit::Pose(Item.Display.Key,Item.Display.Parts,Item.Display.Flip,false);
                if(Scheme.Mesh[0]) Scheme.Mesh[0]=BWFit::LowCan(Item.Display.Key);
                for(int J=0;J<BWFit::Count;++J)
                    if(Scheme.Mesh[J]) Paint(I,Scheme.Mesh[J],Scheme.Local[J]*Place,true);
            }
        }
        else
        {
            int32 K=SupplyDetail::Item(Item);
            if(K>=0) Paint(I,SupplyDetail::Models[K],FTransform(Up(Lift+SupplyDetail::Lifts[K]))*T,true);
        }
    }
    for(int32 I=Cursor;I<Stock.Pool.Num();++I)
        if(Stock.Pool[I].Primitive->IsVisible()) Stock.Pool[I].Primitive->SetVisibility(false);
}
