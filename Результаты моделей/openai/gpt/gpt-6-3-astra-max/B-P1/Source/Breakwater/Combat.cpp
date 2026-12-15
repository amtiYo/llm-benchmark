#include "Match.h"

const FKit Gear[4]={
    {TEXT("KITE"),TEXT("SIDEARM"),.197,27,1.21,69,.010,2.1,14,1},
    {TEXT("VESPER"),TEXT("CARBINE"),.088,23,1.79,61,.014,1.45,32,1},
    {TEXT("MAKO"),TEXT("SCATTER"),.68,16,2.18,68,.069,5.7,7,10},
    {TEXT("LANCE"),TEXT("MARKSMAN"),.72,82,2.12,32,.012,4.4,8,1}
};
void FMatch::Add(const FString& Text,bool Highlight)
{
    Notices.Insert({Text,2.8,Highlight},0);
    if(Notices.Num()>3)Notices.Pop();
}
void FMatch::Interact(int I,int Item)
{
    auto& U=Units[I];auto& O=Items[Item];int Type=O.Type;
    if(!O.Mesh)return;
    if(Type<=3){
        if(!U.Armed[Type]){
            U.Armed[Type]=true;U.Clips[Type]=Gear[Type].Clip;
            U.Load=0;U.Slot=Type;U.Cool=.23;
        }
        U.Ammo[Type]+=Gear[Type].Clip*2;
    }else if(Type==4)U.Shield=FMath::Min(100.,U.Shield+60);
    else if(Type==5)U.Kits++;
    else U.Bombs+=2;
    if(!I){
        Add(Type<4?FString(Gear[Type].Name)+TEXT("   + AMMO"):Type==4?TEXT("ARMOR   +60"):Type==5?TEXT("MED KIT   +1"):TEXT("FRAGS   +2"));
        Sound.Play(SDrop,FVector(0),.8);
    }
    O.Mesh->DestroyComponent(); O.Mesh=nullptr;
}
void FMatch::Equip(int Slot)
{
    auto& U=Me();
    if(U.Ride<0&&U.Armed[Slot]&&Slot!=U.Slot){
        U.Slot=Slot; U.Cool=.24;U.Load=0;U.SinceShot=10; Ads=0;
        Sound.Play(SClick,FVector(0),.64);
    }
}
void FMatch::Reload(int I)
{
    auto& U=Units[I];
    if(U.Load>0||U.Ride>=0||U.Ammo[U.Slot]<=0||U.Clips[U.Slot]>=Gear[U.Slot].Clip)return;
    U.Load=Gear[U.Slot].Reload;U.Heal=0;
    if(!I)Sound.Play(SLoad,FVector(0),.74,1.39/U.Load);
}
void FMatch::Launch(int I,FVector Aim,int Type)
{
    auto& U=Units[I];FVector Origin=I?U.Eye():Camera;
    double Power=Type==0?2300:8700;
    FVector Velocity=Aim*Power+Zed(Type==0?415:0);
    Projectiles.Add({Origin,Velocity,Type==0?1.95:3.1,I,Type});
    U.Cool=Type==0?.58:1.04;U.Heal=0;
    if(!I&&Type==1){Kick+=2;Shake=.73;}
    Sound.Play(Type==0?SMove:SLaunch,I?Origin-Camera:FVector(0),1.);
}

void FMatch::Shoot(int I,FVector Aim)
{
    auto& U=Units[I]; bool Mounted=U.Ride>=0;
    if(!U.Alive()||U.Cool>0||U.Load>0||U.Phase!=Foot)return;
    if(Mounted&&Rigs[U.Ride].Type!=0){Launch(I,Aim,1);return;}
    int Slot=Mounted?1:U.Slot;
    const auto& K=Gear[Slot];
    if(!Mounted&&U.Clips[Slot]<=0){
        if(!I&&U.Ammo[Slot]<=0)Sound.Play(SClick,FVector(0),.4);
        Reload(I);U.Cool=.23;return;
    }
    if(!Mounted)U.Clips[Slot]--;
    U.Cool=Mounted?.12:K.Delay;
    U.SinceShot=0;U.Heal=0;
    FVector Origin=I?U.Eye():Camera;
    FVector Muzzle=I?Origin+Aim*83-Zed(18):Mounted?Origin+Aim*154-Zed(24):View.Muzzle();
    double Bloom=K.Spread*(I?.48:Slot==2?(1.-.31*Ads):(1.-.962*Ads)*(1.+U.V.Size2D()/730.)*(U.Ducked?.7:1.));
    if(Mounted)Bloom=.005;
    double Recoil=K.Kick*(1.-.37*Ads);
    if(!I){
        Shots++;Sprint=0;
        Kick+=Recoil; U.Yaw+=R(-.26,.26)*Recoil; U.Pitch+=.23*Recoil;
        Shake+=.094*Recoil;
    }
    if(!I&&!Mounted){
        auto Rotation=Look.Quaternion();
        auto Right=Rotation.GetAxisY(),Up=Rotation.GetAxisZ();
        // Spent energy cells tumble clear of the receiver.
        Spark(5,Origin+Aim*10.+Right*FMath::Lerp(6.,1.,Ads)-Up*2.,
              Right*R(76,127)+Up*R(46,102)+Aim*R(8,21)+U.V,Slot==2?C(0xbc4532):C(0xe4b55c,121),.37,Slot==2?.59:.32,588.);
    }
    if(!I||Range(Origin,Camera)<31000)Sound.Play(Slot,I?Origin-Camera:FVector(0),I?.84:1.32,R(.95,1.05)*(Mounted?.79:1.));
    if(I)Spark(1,Muzzle,FVector(0),C(0xffbf55),.061,44);
    FVector X,Y;
    Aim.FindBestAxisVectors(X,Y);
    for(int j=0;j<K.Count;j++){
        double a=R(0,UE_TWO_PI);
        FVector Dir=(Aim+(X*FMath::Sin(a)+Y*FMath::Cos(a))*Bloom*FMath::Sqrt(R())).GetSafeNormal();
        FHit H=Trace(Origin,Dir,47500,I);
        double Damage=K.Hurt*(I?.80:1.)*(Mounted?1.56:1.);
        Damage*=1.-(Slot==2?.79:.34)*Smooth((H.Dist-(Slot==2?900.:7950.))/(Slot==2?2100.:13000.));
        if(H.Enemy>=0){
            Wound(H.Enemy,Damage*(H.Headshot?2.16:1.),I,H.Headshot);
            if(!I)Hits++;
        }else if(H.Rig>=0){
            HitRig(H.Rig,Damage*1.12,I);
            if(!I){Hit=.21;ImpactKind=2;Hits++;Sound.Play(SMark,FVector(0),.4);}
        }else if(H.Wall>=0)DamageWall(H.Wall,Damage*.91,I);
        if(H.Dist<47498&&Range(H.P,Camera)<12200){
            bool WaterHit=H.P.Z<6&&Alt(H.P)<4;
            FColor Hue=H.Enemy>=0?C(0x971c17):WaterHit?C(0xccedff):H.Wall>=0?C(0x999188):C(0x957953);
            Spark(0,H.P-Dir*10,Zed(77)-Dir*49,Hue,.40,36);
            if(H.Wall>=0||H.Rig>=0)Spark(1,H.P-Dir*5,Zed(19),C(0xffba57),.085,35);
            if(j==0)for(int q=0;q<7;q++)Spark(2,H.P-Dir*5,Head(R(0,360))*R(72,310)+Zed(R(71,450)),Hue,R(.18,.48),R(1,4),950);
        }
        if(j==0){
            Spark(3,Muzzle,H.P-Muzzle,I?C(0xff952f):C(0xffdc83),.071,I?2.3:.83);
            if(I && FVector::DistSquared(Camera,H.P)<500*500)Sound.Play(SCrack,H.P-Camera,.42,R(.8,1.24));
        }
    }
}

void FMatch::Wound(int I,double Damage,int By,bool Critical)
{
    auto& U=Units[I];
    if(!U.Alive()||Ended||Alive<=1)return;
    if(By>=0){
        double Block=FMath::Min(U.Shield,Damage*.86);
        U.Shield-=Block;Damage-=Block;U.LastThreat=By;U.SinceHit=0;
        if(!I){
            Hurt=1.;Shake=.6;HurtDir=Units[By].P-U.P;Sound.Play(SHurt,FVector(0),.84);
        }else if(By==0){
            Hit=.195;ImpactKind=Critical?1:Block>0?2:0; Sound.Play(SMark,FVector(0),.66,Critical?1.32:1.);
            Total+=FMath::RoundToInt(Damage+Block);
        }
    }
    U.Hp=FMath::Max(0.,U.Hp-Damage);
    if(U.Hp>0)return;
    Alive--;
    if(Test.Len())UE_LOG(LogTemp,Display,TEXT("BW down %.1f bot %d by %d range %.1f"),Clock,I,By,By<0?-1.:Range(U.P,Units[By].P)*.01);
    if(U.Ride>=0){Rigs[U.Ride].Driver=-1;U.Ride=-1;}
    if(I>0){
        U.Body[0]->SetVisibility(false,true);
        FVector Spot0=U.P;
        Spot0.Z=FMath::Max(0.,SurfaceZ(Spot0,Spot0.Z+60.));
        SpawnItem(Spot0,U.Slot);
        if(U.Slot>0)SpawnItem(Spot0+FVector(80,0,0),Rand.RandRange(4,6));
    }else{
        Place=Alive+1;Cause=By<0?TEXT("The surge"):By==0?TEXT("Blast radius"):Units[By].Name;
        Spec=By>0?By:0; Map=false;Pause=false;Toggle(false);
        Sound.Play(SOut);
    }
    if(By>=0&&I!=By){
        auto& Source=Units[By];Source.Kills++;
        if(By==0){
            Kill=2.2; LastKill=U.Name; Hit=.32;ImpactKind=3;
            Best=FMath::Max(Best,FMath::RoundToInt(Range(Source.P,U.P)*.01));Sound.Play(SKill);
        }
    }
    Reports.Insert({By>=0?Units[By].Name:TEXT("Surge"),U.Name,4.3},0);
    if(Reports.Num()>4)Reports.Pop();
}

void FMatch::DamageWall(int Index,double Amount,int By)
{
    auto& Part=Walls[Index]; if(Part.Structure<0||Part.Life<=0||Part.Floor)return;
    Part.Life-=Amount*(Buildings[Part.Structure].Type==HarborArt::Tank?1.95:1.);
    if(Part.Life>0)return;
    const auto& House=Buildings[Part.Structure];
    House.Mesh->SetMeshSectionVisible(Part.Section,false);
    FVector Center=Part.Box.GetCenter(),E=Part.Box.GetExtent();
    if(Range(Center,Camera)<18400){
        Sound.Play(SBreak,Center-Camera,.54,R(.71,1.17));
        for(int i=0;i<41;i++){
            FVector P=Center+E*FVector(R(-1,1),R(-1,1),R(-1,1));
            FVector V=Head(R(0,360))*R(75,479)+Zed(R(13,570));
            if(i%4==0) Spark(0,P,V*.43,C(0x95816f),R(.8,2.),R(80,190));
            else Spark(2,P,V,C(i%2?0x896d52:0xb8a285),R(.57,1.87),R(6,23),1000);
        }
    }
    if(House.Type==HarborArt::Tank){
        FVector Origin=Center-Zed(E.Z-175.);
        Fires.Add({Origin,34.});
        Blast(Origin+Zed(60.),By,1520.,179.);
        return;
    }
    if(!Part.Roof){
        int Standing=0,Count=0;
        for(int i=0;i<House.Count;i++){
            auto& Other=Walls[House.First+i]; if(Other.Floor||Other.Roof)continue;
            Count++;if(Other.Life>0)Standing++;
        }
        if(Standing*2<=Count)for(int i=0;i<House.Count;i++){
            if(Walls[House.First+i].Roof)DamageWall(House.First+i,5000.);
        }
    }
}

void FMatch::HitRig(int I,double Damage,int By)
{
    auto& V=Rigs[I];if(!V.Alive())return;
    V.Life-=Damage;
    if(V.Life>0)return;
    int Pilot=V.Driver;
    if(Pilot>=0)Leave(Pilot);
    V.Root->SetVisibility(false,true);
    if(Pilot>=0)Wound(Pilot,170,By);
    Blast(V.P+Zed(113),By,1020,150);
    if(V.P.Z>12&&V.P.Z-Alt(V.P)<300)Fires.Add({V.P+Zed(25),17.});
}

void FMatch::Blast(FVector P,int By,double Rad,double Damage)
{
    double D=FVector::Dist(P,Camera);
    if(D<39500)Sound.Play(SBoom,P-Camera,1.61,R(.81,1.06));
    if(D<3600){Shake=FMath::Max(Shake,1.1*(1.-D/4000.));FlashTime=.17;Flash->SetWorldLocation(P+Zed(164));}
    if(D<36000){
        bool AtSea=Alt(P)<-9&&P.Z<117.;
        double Size=FMath::Clamp(Rad/850.,.74,1.63);
        for(int k=0;k<115;k++){
            FVector V=(Head(R(0,360))*R(90,1260)+Zed(R(71,1630)))*Size;
            if(AtSea){
                Spark(0,P+Zed(29),Flat(V)*.28+Zed(R(148,1857)),C(k%2?0xc0e4ee:0xdeeeec),R(1.2,2.4),R(60,225),1580.);
            }else if(k<30){
                Spark(0,P+V*.16,V*.31,C(k%2?0x302d28:0x5f554a),R(1.43,3.8),R(192,525)*Size);
            }else if(k<51){
                Spark(4,P+V*.115,V*.54,C(k%3?0xff9a27:0xffce56),R(.37,.99),R(126,339)*Size,265.);
            }else if(k<68){
                Spark(6,P,V*1.65,C(0xff9c38),R(.29,1.15),R(1.05,3.9)*Size,1410.);
            }else Spark(2,P,V,C(0x463526),R(.58,2.),R(4,18),938.);
        }
        Spark(1,P+Zed(96),Zed(113),C(0xffc553),.17,590*Size);
    }
    for(int i=0;i<Units.Num();i++){
        auto& U=Units[i];if(!U.Alive()||U.Ride>=0||U.Phase==Cabin)continue;
        double L=FVector::Dist(U.P+Zed(82),P);
        if(L<Rad){
            double Scale=Sight(P+Zed(27),U.Eye())?1.:.57;
            Wound(i,Damage*Smooth(1.22-L/Rad)*Scale,By);
        }
    }
    for(int i=0;i<Rigs.Num();i++){
        double L=FVector::Dist(Rigs[i].P+Zed(100),P);
        if(L<1.17*Rad)HitRig(i,Damage*1.33*Smooth(1.26-L/Rad),By);
    }
    for(int i=0;i<Walls.Num();i++){
        auto& W=Walls[i]; if(W.Structure<0||W.Life<=0)continue;
        double L=FMath::Sqrt(W.Box.ComputeSquaredDistanceToPoint(P));
        if(L<1.15*Rad)DamageWall(i,410*Smooth(1.28-L/Rad),By);
    }
    Crater(P,Rad*.70);
}
