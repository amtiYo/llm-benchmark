#include "Raid.h"
#include "../../Art/Airdrop/Relief.inl"
using namespace BW;

// The ramp is a moving reference frame. The bundle retains its initial
// forward speed, slows as the drogues inflate, then takes on the wind.
FVector FCargoFlight::Bundle(float T) const
{
    const FVector X=East(Heading), Y=Right(X);
    float U=Sat(T/Descent),TimeLeft=Descent*(1-U);
    float Carry=5580.f*FMath::Exp(-1.26f*T)+87*TimeLeft;
    FVector Q=Goal-X*Carry+Y*(63*TimeLeft+91*FMath::Sin(T*.83)*(1-U));
    float Vertical=(1-U)*(Height+373*T*FMath::Exp(-1.36*T));
    Q.Z=Goal.Z+Vertical;
    return Q;
}

FTransform FCargoFlight::Aircraft(float T) const
{
    return FTransform(FRotator(2.4,Heading,1.35*FMath::Sin(T*.41)),
        Bundle(0)+East(Heading)*(1175+7190*T)+Up(56+T*31));
}

void FRaid::PreloadAir()
{
    for(int K=0;K<BWAirdrop::Models;++K)
    {
        Model(BWAirdrop::Mesh(K));
        Model(BWAirdrop::Mesh(K,true));
    }
    Equipment(TEXT("Relief"));
}

void FRaid::CargoFlights(float Dt)
{
    auto& Gen=Air.Weather;
    if(Time>=Air.NextSupply && Zone.NextRadius>5400 && Air.Cargo.Num()<4)
    {
        Air.NextSupply=Time+Gen.FRandRange(95,122);
        FVector Landing=FVector::ZeroVector;
        float Low=MAX_flt;
        float Radius=FMath::Max(2100.f,Zone.NextRadius-2330);
        const auto& Focal=Subject();
        for(int J=0;J<144;++J)
        {
            // Search clearings on the playable side of the next line.
            FVector Q=Zone.Next+East(Gen.FRandRange(-180,180))*FMath::Sqrt(Gen.FRand())*Radius;
            if(J<42 && !Focal.Flying())
                Q=Focal.Feet+East(Gen.FRandRange(-180,180))*Gen.FRandRange(7530,30100);
            Q=Island.Snap(Q);
            if(FVector::DistSquared2D(Q,Zone.Next)>Radius*Radius || Q.Z<111 ||
                Island.Normal(Q).Z<.982 || !Field.Room(Q+Up(8),414,2150)) continue;
            float Score=Gen.FRandRange(0,1770);
            bool Invalid=false;
            for(const auto& V:Fleet.List)
                if(FVector::DistSquared2D(V.Pos,Q)<FMath::Square(1240)) {Invalid=true;break;}
            if(Invalid) continue;
            float Near=MAX_flt;
            int32 Players=0;
            for(const auto& S:Troops)
            {
                if(S.Dead) continue;
                float D=FVector::Dist2D(S.Feet,Q);
                Near=FMath::Min(Near,D);
                if(D<27700) ++Players;
            }
            if(Near<3570) continue;
            Score+=FMath::Abs(Near-12100)*.12f;
            Score-=FMath::Min(Players,4)*400.f;
            Score+=FMath::Min(float(FVector::Dist2D(Q,Focal.Feet)),61000.f)*.043f;
            if(!Field.Room(Q+Up(6),712,2810)) Score+=471;
            for(const auto& Old:Air.Cargo) if(FVector::Dist2D(Q,Old.Goal)<13200) Score+=8800;
            for(int K=0;K<8;++K)
            {
                float Slope=FMath::Abs(Q.Z-Island.Ground(Q+East(K*45)*284));
                Score+=FMath::Max(0.f,Slope-18)*7.f;
            }
            if(Score<Low) { Low=Score;Landing=Q; }
        }
        if(Low<MAX_flt)
        {
            auto& Supply=Air.Cargo.AddDefaulted_GetRef();
            Supply.Number=Air.Cargo.Num()-1;
            Supply.Goal=Landing;
            Supply.Release=Time+21.f;
            Supply.Height=Gen.FRandRange(18700,23100);
            Supply.Descent=Supply.Height/879.f;
            Supply.Heading=Gen.FRandRange(-180,180);
            if(Test==TEXT("Freight"))
            {
                auto& FieldSite=Island.Sites[9];
                Supply.Goal=FieldSite.At(3708,0);
                Supply.Release=Time+4.3f;
                Supply.Heading=FieldSite.Heading+9;
                Supply.Height=16000;
                Supply.Descent=18;
            }
            UE_LOG(LogTemp,Display,TEXT("Breakwater | Supply flight %d releases at %.2f over %s"),
                Supply.Number,Supply.Release,*Supply.Goal.ToCompactString());
        }
        else Air.NextSupply=Time+6.f;
    }
    for(auto& DropRun:Air.Cargo)
    {
        float T=Time-DropRun.Release;
        if(!DropRun.Inbound && T>=-3.57f)
        {
            DropRun.Inbound=true;
            Cue(EBeat::Airdrop,DropRun.Goal,Up(1),-1,0);
        }
        if(T<0) continue;
        if(!DropRun.Deployed && T>.95f)
        {
            DropRun.Deployed=true;
            Cue(EBeat::Airdrop,DropRun.Position,Up(1),-1,1);
        }
        if(DropRun.GroundAt>0)
        {
            const float Plane=Island.Ground(DropRun.Position);
            if(FMath::Abs(Plane-DropRun.Position.Z)>3)
            {
                DropRun.Position.Z=FMath::Max(double(Plane),DropRun.Position.Z-496*Dt);
                auto& Box=Field.Barriers[DropRun.Volume];
                Box.Center.Z=DropRun.Position.Z+Box.Half.Z;
                Stock.Items[DropRun.Supply].Point=DropRun.Position;
            }
            continue;
        }
        DropRun.Position=DropRun.Bundle(T);
        if(T<DropRun.Descent) continue;
        DropRun.Position=Island.Snap(DropRun.Goal,1.2f);
        DropRun.GroundAt=Time;
        // The sealed pallet can be used as hard cover. Once unstrapped
        // only its shallow skid remains in the collision grid.
        DropRun.Anchor=Field.Piece({},EStuff::Metal,-1);
        DropRun.Volume=Field.Box(DropRun.Anchor,DropRun.Position+BWAirdrop::ClosedCenter,
            BWAirdrop::ClosedExtent,DropRun.Heading);
        FStore Item;
        Item.Anchor=DropRun.Anchor;
        Item.Spawned=Time;
        Item.Type=EItem::Pallet;
        Item.Shipment=DropRun.Number;
        Item.Point=DropRun.Position;
        Item.Military=true;
        DropRun.Supply=Stock.Items.Add(Item);
        Trails.Invalidate(DropRun.Position,410);
        Cue(EBeat::Airdrop,DropRun.Position,Up(1),-1,2);
        Report(DropRun.Position,-1,16700);
        for(auto& S:Troops)
        {
            if(S.Dead || S.Flying() || S.Vehicle>=0) continue;
            auto L=DropRun.Pose().InverseTransformPosition(S.Feet);
            if(FMath::Abs(L.X)<114 && FMath::Abs(L.Y)<106 && FMath::Abs(L.Z)<131)
                S.Feet.Z=DropRun.Position.Z+126;
        }
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Pallet %d grounded %.2f at %s"),
            DropRun.Number,Time,*DropRun.Position.ToCompactString());
    }
}

void FRaid::Unpack(FTrooper& S,int32 Shipment)
{
    if(!Air.Cargo.IsValidIndex(Shipment)) return;
    auto& Parcel=Air.Cargo[Shipment];
    if(Parcel.OpenAt>0 || Parcel.Supply<0) return;
    Parcel.OpenAt=Time;
    ++Air.Collected;
    Stock.Items[Parcel.Supply].Open=Stock.Items[Parcel.Supply].Empty=true;
    auto& Volume=Field.Barriers[Parcel.Volume];
    Volume.Center=Parcel.Position+BWAirdrop::OpenCenter;
    Volume.Half=BWAirdrop::OpenExtent;
    ++S.Crates;
    S.Bag.Revive=true;
    S.Bag.Stash(7);
    S.Bag.Radio=FMath::Min(S.Bag.Radio+1,2);
    S.Bag.Armor=FMath::Min(S.Bag.Armor+2,6);
    Trails.Invalidate(Parcel.Position,410);
    Cue(EBeat::Supply,Parcel.Position,Up(1),S.Id);
    Cue(EBeat::Airdrop,Parcel.Position,Up(1),S.Id,3);
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Pallet %d recovered at %.2f by %s"),Shipment,Time,*S.Tag);
    if(!S.Id)
    {
        Stock.Picked=TEXT("REVIVE   /   RECON   /   ARMOR   /   FITTINGS");
        Stock.Flash=1.89f;
    }
    const int32 Featured[]={BWGun::Bolt,BWGun::Shotgun,BWGun::Launcher};
    for(int K=0;K<3;++K)
    {
        FStore Cache;
        const auto Socket=BWAirdrop::Loot[K];
        FVector Q=Island.Snap(Parcel.Pose().TransformPosition(Socket.Center),1.2f);
        Cache.Point=Q+Up(34);
        Cache.Yaw=Parcel.Heading+Socket.Yaw;
        Cache.Spawned=Time;
        Cache.Military=true;
        Cache.Shipment=Shipment;
        Cache.Type=EItem::Crate;
        Cache.Landing=true;
        Cache.Display.Issue(Featured[K]);
        Cache.Care=K!=1;
        Cache.Grenades=1;
        Cache.Charges=1;
        Cache.Plates=2;
        Cache.Glasses=K==0;
        Cache.Ammo[RoundsFor(Featured[K]).Supply]=ArmSpec(Featured[K]).Capacity*(K==2?4:2);
        Stock.Items.Add(Cache);
    }
}

void FCombatVisuals::CargoPlanes(float Dt)
{
    for(const auto& Shipment:R->Air.Cargo)
    {
        float T=Time-Shipment.Release;
        if(T<25)
        {
            FTransform Plane=Shipment.Aircraft(T);
            bool Far=FVector::DistSquared(Plane.GetTranslation(),Eye)>41000.*41000.;
            Place(Far?TEXT("MotPlaneLow"):TEXT("MotPlane"),R->Equipment(TEXT("Mot")),Plane,true);
            auto Heading=East(Shipment.Heading);
            for(int K:{-1,1})
            {
                auto Q=Plane.TransformPosition({-230.,K*1936.,312});
                auto Color=K<0?FColor(255,32,8):FColor(55,255,124);
                Sprite(ESheet::Sparks,Q,221,221,0,1,Color,FMath::Fmod(Time,1.31f)<.093f?.94f:.23f,4.7f);
                auto Engine=Plane.TransformPosition({-140.,1186.*K,126});
                Ribbon(Engine-Heading*9100,Engine,393,0,FColor(93,89,85),.27f,.41f,false);
            }
        }
        if(T<0) continue;
        const float Landed=Shipment.GroundAt>0?Time-Shipment.GroundAt:-1.f;
        const float Open=Shipment.OpenAt>0?Time-Shipment.OpenAt:-1.f;
        auto Root=Shipment.Pose();
        float Distance=FVector::Dist(Shipment.Position,Eye);
        if(Landed>110 && Distance>35000) continue;
        auto Rig=BWAirdrop::Pose(T,Landed,Open>=0,Distance>11200,Shipment.Number+R->Seed%721);
        for(int J=0;J<Rig.Num;++J)
        {
            const auto& Part=Rig.Part[J];
            Place(Part.Name,R->Equipment(TEXT("Relief")),Part.Pose*Root,true);
        }
        if(Landed>=0 && Landed<Dt)
        {
            for(int K=0;K<6;++K)
            {
                auto X=East(60*K);
                auto& Dust=Puff(ESheet::Fleck,Shipment.Position+Up(29)+X*71,Range(134,219),Range(1.11,2.1),.47f);
                Dust.Height*=.72;
                Dust.Expand=Range(179,361);
                Dust.Light=.53;
                Dust.Soft=1.5;
                Dust.Hue=FColor(214,192,145);
                Dust.Motion=X*Range(106,234)+Up(Range(24,62));
            }
        }
        float Core=FMath::Max(64.f,Distance*.006f);
        auto Grenade=Root.TransformPosition(BWAirdrop::Smoke)+Up(10);
        if(Landed<0)
        {
            Sprite(ESheet::Sparks,Shipment.Position+Up(124),Core,Core,0,1,FColor(255,185,71),.58,4.1);
            continue;
        }
        float Flame=Ramp(.06,.68,Landed)*Ramp(128,97,Landed)*Ramp(4,.3f,Open);
        if(Flame<.01f) continue;
        float Size=FMath::Lerp(847.f,1844.f,Flame);
        float Frame=FMath::Fmod(Shipment.Number*6+Time*16,32.f);
        Quad(ESheet::Signal,Grenade,-Across*Size,FVector(-170,63,-Size*1.41),Frame,FColor(255,144,28),
            Flame,1.81f,2.61f,.5,.9);
        Sprite(ESheet::Sparks,Grenade,Core,Core,0,3,FColor(255,215,81),Flame*.85f,4.8);
        for(int K=0;K<5;++K)
        {
            float U=FMath::Frac(Time*.106f+.2f*K);
            float Radius=1186+U*2491;
            float Alpha=Ramp(0,.24f,U)*Ramp(1,.52f,U);
            auto Point=Grenade+FVector(134,-63,1240)+FVector(1860,-624,3210)*U;
            Sprite(ESheet::Fleck,Point,Radius,Radius*.87,.26*K+.82*U,4+K%4,FColor(237,151,46),
                .63f*Alpha*Flame,1.26f,1.11f);
        }
    }
}
