#include "Match.h"

void FMatch::Spark(int Type,FVector P,FVector V,FColor Shade,double Life,double Size,double Gravity)
{
    if(FX.Num()<1700)FX.Add({P,V,Shade,Life,0.,Size,Gravity,Type});
}

void FMatch::Effects(double Dt)
{
    for(int j=Projectiles.Num()-1;j>=0;j--){
        auto& S=Projectiles[j];
        S.Time-=Dt;
        FVector Old=S.P;
        S.V.Z-=(S.Type?62.:992.)*Dt;
        FVector D=S.V.GetSafeNormal();
        double L=S.V.Size()*Dt;
        FHit H=Trace(Old,D,L,S.Owner);
        S.P=H.P;
        if(S.Type){
            Spark(0,Old,Zed(49),C(0xdac6a9),.61,64.);
            Spark(1,Old,Zed(6),C(0xff9a34),.11,46.);
        }else Spark(2,S.P,S.V*.84,C(0x302a1f),.06,5.,450.);
        if(S.Time<=0||H.Dist<L-.001 || S.P.Z<=FMath::Max(0.,Alt(S.P))){
            if(!S.Type&&S.Time>.01&&H.Rig<0&&H.Enemy<0&&S.P.Z>0.){
                if(H.Wall>=0){S.P=Old;S.V=-S.V*.36; S.V.Z=81;}
                else { S.P.Z=Alt(S.P)+4.; S.V=Flat(S.V)*.53+Zed(FMath::Abs(S.V.Z)*.39); }
            }else{
                FShell Copy=S; Projectiles.RemoveAtSwap(j);
                Blast(Copy.P,Copy.Owner,Copy.Type?790:872,Copy.Type?119:161);
            }
        }
    }
    for(int j=Fires.Num()-1;j>=0;j--){
        auto& B=Fires[j];
        if((B.Remaining-=Dt)<=0){Fires.RemoveAtSwap(j);continue;}
        if(R()>Dt*8.5)continue;
        FVector P=B.P+Head(R(0,360))*R(49.,154.);
        double K=Cut(B.Remaining/5.);
        Spark(0,P+Zed(97),Zed(R(577,895))+Head(114)*R(155,330),C(R()<.5?0x35312d:0x242423),7.4*K,R(411,703));
        Spark(4,P,Zed(R(299,593)),C(R()<.4?0xffcc34:0xff5508),R(.46,.93)*K,R(110,338));
    }
    FlashTime=FMath::Max(0.,FlashTime-Dt);
    Flash->SetIntensity(FlashTime*180000.);
    for(int j=FX.Num()-1;j>=0;j--){
        auto& S=FX[j];S.Time+=Dt;
        if(S.Time>=S.Life){FX.RemoveAtSwap(j);continue;}
        if(S.Type==3)continue;
        S.V.Z-=S.Gravity*Dt; S.P+=S.V*Dt;
        if(S.Type==2&&S.P.Z<Alt(S.P)){
            S.P.Z=Alt(S.P)+S.Radius*.2; S.V*=.48;S.V.Z=FMath::Abs(S.V.Z);
        }
    }
}

void FMatch::Visuals(double Dt)
{
    FGeo Clouds[4];
    FVector Right=Look.Quaternion().GetAxisY(),Up=Look.Quaternion().GetAxisZ();
    auto Sprite=[&](int Type,FVector P,FColor Tint,double Size,double Alpha){
        Tint.A=255*Cut(Alpha);
        FVector A=Right*Size,B=Up*Size;
        Clouds[Type].Quad(P-A-B,P+A-B,P+A+B,P-A+B,Tint);
    };
    for(auto& S:FX){
        double T=S.Time/S.Life;
        if(S.Type==3){
            FVector A=S.P+S.V*FMath::Max(0.,(T-.46)*1.85);
            FVector B=S.P+S.V*Cut(T*2.35+.1);
            FVector Edge=((B-A)^(Camera-A)).GetSafeNormal()*S.Radius;
            if(Edge.SizeSquared()>.01){
                auto Col=S.Shade;Col.A=255*Cut((1.-T)*1.8);
                Clouds[1].Quad(A-Edge,B-Edge,B+Edge,A+Edge,Col);
            }
        }else if(S.Type==4){
            double Angle=S.Life*49.+T*1.1;
            double Size=S.Radius*(.61+Smooth(T*2.7)*.53);
            FVector A=Size*(Right*FMath::Cos(Angle)+Up*FMath::Sin(Angle));
            FVector B=Size*(Up*FMath::Cos(Angle)-Right*FMath::Sin(Angle));
            FColor FireTint=S.Shade; FireTint.A=255.*Cut(1.12-T*1.15);
            Clouds[3].Quad(S.P-A-B,S.P+A-B,S.P+A+B,S.P-A+B,FireTint);
        }else if(S.Type==5){
            auto V=FRotator(T*947,T*561,33.).Vector()*S.Radius;
            Clouds[2].Tube(S.P-V*2.,S.P+V*2.,S.Radius*.51,S.Shade,6);
        }else if(S.Type==6){
            FVector Tail=S.P-S.V*.048;
            auto Wide=(S.V^(Camera-S.P)).GetSafeNormal()*S.Radius;
            FColor Color=S.Shade;Color.A=255*(1.-T);
            Clouds[1].Quad(Tail-Wide,S.P-Wide,S.P+Wide,Tail+Wide,Color);
        }else if(S.Type==2){
            Clouds[2].Box(S.P,FVector(1.7,.86,1.)*S.Radius,S.Shade,FRotator(T*475,T*378,T*975));
        }else{
            double K=S.Type==0?.48+T*.82:1.-.52*T;
            Sprite(S.Type,S.P,S.Shade,S.Radius*K,S.Type==1?1.-T:.79*(1.-T*T));
        }
    }
    for(int i=1;i<Units.Num();i++){
        auto& U=Units[i];bool Air=U.Phase!=Foot;
        if(!U.Alive()||U.Phase==Cabin)continue;
        int Model=U.Ride>=0?4+Rigs[U.Ride].Type:U.Slot;
        if(U.Model!=Model){
            U.Model=Model;
            (Model>=4?CastArt::Pilot(Model-4,i%4):CastArt::Operative(0,i%4,false,Model)).Build(U.Body[0],Instrument);
        }
        U.Body[0]->SetVisibility(true);
        U.Body[3]->SetVisibility(U.Phase==Glide);
        for(int k=4;k<=7;k++)U.Body[k]->SetVisibility(U.Ride<0);
        if(U.Ride>=0){
            auto& V=Rigs[U.Ride];U.Body[0]->SetWorldTransform(FTransform(V.Rotation,V.P));
            continue;
        }
        U.Cycle+=Dt*U.V.Size2D()*.024;
        FTransform T(FRotator(U.Phase==Fall?-57.:0.,U.Yaw,0),U.P,FVector(1.,1.,U.Ducked?.68:1.));
        for(int k:{0,3,4,5,6,7}){
            if(k==3&&U.Phase!=Glide)continue;
            U.Body[k]->SetWorldTransform(CastArt::Stride(k,U.Cycle,Cut(U.V.Size2D()/510.),Air)*T);
        }
        if(Air&&U.P.Z>3200&&Clock>U.NextFX&&FVector::Dist(U.P,Camera)>1390.){
            U.NextFX=Clock+.085;
            Spark(0,U.P+Zed(101),Head(-22)*96,C(i%2?0xf08c50:0xf5ebd0),U.Phase==Glide?.79:1.1,89);
        }
    }
    for(auto& Turbine:Windmills){
        auto* Rotor=Turbine.Value;
        if(Walls[Turbine.Key].Life<=0)Rotor->SetVisibility(false);
        else Rotor->SetRelativeRotation(FRotator(0,0,Clock*62.+Turbine.Key*31.));
    }
    double Engines=0.,Blades=0.;
    for(auto& V:Rigs){
        if(!V.Alive())continue;
        if(V.Driver<0&&V.Type==2&&V.P.Z>FMath::Max(0.,Alt(V.P)))V.P.Z=FMath::Max(FMath::Max(0.,Alt(V.P)),V.P.Z-Dt*1300.);
        V.Root->SetWorldLocationAndRotation(V.P,V.Rotation);
        if(V.Type!=1)for(int j=0;j<2;j++){
            FVector Pivot=V.Type==0?CastArt::Axle(j==0):(j==0?CastArt::MainHub():CastArt::TailHub());
            FQuat Q=V.Type==0?FRotator(-FMath::RadiansToDegrees(V.Move/46.),0,0).Quaternion():
                (j==0?FRotator(0,V.Load,0):FRotator(V.Load*1.65,0,0)).Quaternion();
            V.Parts[j]->SetRelativeTransform(FTransform(Q,Pivot-Q.RotateVector(Pivot)));
        }
        double L=Range(V.P,Camera);
        if(V.Life<100&&L<24500&&R()<Dt*8)Spark(0,V.P+Zed(205),Zed(207)+Head(114)*64,C(0x282622),2.3,147);
        if(V.Driver>=0){
            if(V.Type==2){V.Load+=Dt*1350; Blades=FMath::Max(Blades,.49/(1.+L/4120.));}
            else Engines=FMath::Max(Engines,.48/(1.+L/2550.));
            if(V.Type!=2&&FMath::Abs(V.Power)>.12&&Clock>V.Last&&L<23600){
                V.Last=Clock+.055;
                for(int dir:{-1,1}){
                    bool B=V.Type==1;
                    Spark(0,V.P-Head(V.Yaw)*(B?162:142)+Head(V.Yaw+90)*dir*91+Zed(26),-V.V*.081+Zed(B?182:80)+Head(V.Yaw+90)*dir*166,B?C(0xe4f6fd):C(0xa28661),B?.78:.6,B?106:86);
                }
            }
        }
    }
    for(auto& Loot:Items){
        if(!Loot.Mesh||Range(Camera,Loot.P)>5100||!Me().Alive()||Me().Phase!=Foot)continue;
        FColor Tint=CastArt::Accent(Loot.Type);
        Sprite(1,Loot.P+Zed(43+7*FMath::Sin(Clock*3.1)),Tint,10,.79);
    }
    for(int j=0;j<4;j++){
        if(Clouds[j].I.IsEmpty()){if(Effect[j]->GetNumSections()>0)Effect[j]->ClearAllMeshSections();}
        else Clouds[j].Build(Effect[j],j==0?Smoke:j==1?Fire:j==2?Alloy:Combustion);
    }
    WallFX->SetVisibility(Clock>36&&!Ended);
    WallFX->SetWorldLocationAndRotation(Zone,FRotator::ZeroRotator);
    WallFX->SetWorldScale3D(FVector(FMath::Max(1.,Radius),FMath::Max(1.,Radius),1));

    auto& U=Me();
    double Mute=Pause?.2:1.;
    Sound.Bed(SWind,Mute*(U.Phase==Fall?.71:U.Phase==Glide?.31:.075),U.Phase==Fall?1.31:.87);
    Sound.Bed(SSea,Mute*(U.P.Z<122?.24:.045));
    Sound.Bed(SMotor,Engines*Mute,U.Ride>=0?.82+FMath::Abs(Rigs[U.Ride].Power)*1.74:1.);
    Sound.Bed(SRotor,Blades*Mute);
    double Flyby=Plane->IsVisible()?.72*Cut(1.-FVector::Dist(AirPos,Camera)/42500.):0.;
    Sound.Bed(SProp,Mute*(U.Phase==Cabin?.55:Clock<61.?.26*Cut(1.-FVector::Dist(AirPos,Camera)/15000.):Flyby),
        Clock<61.?1.:.77+.47*Smooth(.5+((Camera-AirPos)|Approach)/21500.));
    Sound.Bed(SCoda,Mute*(Ended?.21:U.Phase!=Foot?.38:Stage>=4?.34:.062));
}
