#include "Match.h"
void FMatch::Deploy()
{
    const TCHAR* Tags[]={TEXT("Rook"),TEXT("Vega"),TEXT("Umi"),TEXT("Saffron"),TEXT("Mercury"),TEXT("Cove"),TEXT("Typhoon"),TEXT("Osprey"),TEXT("Lupo"),TEXT("Riptide"),TEXT("Basalt"),TEXT("Torch"),TEXT("Biscay"),TEXT("Centaur"),TEXT("Raven"),TEXT("Iskra"),TEXT("Quartz"),TEXT("Skiff"),TEXT("Banshee"),TEXT("Fennec"),TEXT("Sol"),TEXT("Quill"),TEXT("Halcyon"),TEXT("Pilot"),TEXT("Roan"),TEXT("Serac"),TEXT("Mistral"),TEXT("Haze"),TEXT("Zinc"),TEXT("Cinder"),TEXT("Arc")};
    // A series of nested circles. The inner circle moves before the old boundary catches up.
    Zones.Add({FVector(0),71000,0});
    FVector Final=Flat(Places[Rand.RandRange(7,9)].P)+Head(R(0,360))*R(0,3700);
    Zones.Add({Final*.42,41400,98});
    Zones.Add({Final*.82,22400,167});
    Zones.Add({Final,11100,222});
    Zones.Add({Final+Head(R(0,360))*2500,5300,268});
    Zones.Add({Zones.Last().P+Head(R(0,360))*1770,1920,304});
    Zones.Add({Zones.Last().P+Head(R(0,360))*750,420,336});
    Zones.Add({Zones.Last().P,-180,350});
    SupplyTime=80.;
    Radius=Zones[0].Size;
    Takeoff=FVector(-11900,R(-5800,5800),23900); AirPos=Takeoff;
    Plane->SetWorldLocation(AirPos);
    Units.SetNum(Packs);
    // Pilots choose craft within parachute range. Other competitors spread over all ten sites.
    TArray<int> Assignments;
    for(int Type:{0,1,2}){
        TArray<int> Eligible;
        for(int j=0;j<Rigs.Num();j++)if(Rigs[j].Type==Type)Eligible.Add(j);
        Eligible.Sort([&](int A,int B){return Range(Rigs[A].P,AirPos)<Range(Rigs[B].P,AirPos);});
        for(int j=0;j<FMath::Min(Type==0?4:2,Eligible.Num());j++)Assignments.Add(Eligible[j]);
    }
    for(int i=0;i<Units.Num();i++){
        auto& U=Units[i];
        U.Name=i?Tags[i-1]:TEXT("You");
        U.P=AirPos;
        U.Drop=i?R(1.7,15.):31.;
        U.Goal=Landings[i%Landings.Num()]+Head(R(0,360))*R(480,3430);
        U.Goal.Z=Alt(U.Goal);
        if(i>0){
            if(Assignments.IsValidIndex(i-1)){
                U.Seek=Assignments[i-1];
                auto& Rig=Rigs[U.Seek];
                U.Goal=Rig.P+Head(Rig.Yaw+90)*219.;
                U.Drop=1.6+i*.83;
            }
            if(i==16){
                U.Drop=1.86;
                U.Goal=Ship+FVector(-39,530,372);
            }
            U.Model=0;U.Kits=1;U.Bombs=i%2;U.Think=R(.1,.34);
            int k=i%4;
            for(int j:{0,3,4,5,6,7}){
                U.Body[j]=Mesh(j!=3,j==0?nullptr:U.Body[0]);
                CastArt::Operative(j,k,false,0).Build(U.Body[j],Instrument);
                U.Body[j]->SetVisibility(false);
            }
        }
        else{U.Shield=25;U.Yaw=0.;U.Pitch=-24.;}
    }
}
void FMatch::Drop(int I)
{
    auto& U=Units[I];
    U.Phase=Fall;
    U.P=AirPos+FVector(155,I?R(-340,340):0,-177);
    U.V=FVector(460,0,-260);
    U.Timer=0;
    if(!I){
        Airborne=true;Sound.Play(SJump); Shake=.47; Map=false;Toggle(false);
        for(int j=1;j<Units.Num();j++)if(Units[j].Phase==Cabin)Units[j].Drop=FMath::Min(Units[j].Drop,Clock+R(.12,6.4));
    }
}
void FMatch::Land(int I)
{
    auto& U=Units[I]; U.Phase=Foot;U.Timer=0;U.V.Z=0;U.Grounded=true;U.Think=0;
    if(I&&U.Seek>=0&&Range(U.P,Rigs[U.Seek].P)<480&&FMath::Abs(U.P.Z-Rigs[U.Seek].P.Z)<300){
        Board(I,U.Seek);
    }
    if(U.Ride<0){
        auto Good=[&](FVector Q){
            if(Blocked(Q,44,183))return false;
            for(auto& Vehicle:Rigs)if(Vehicle.Alive()&&Range(Vehicle.P,Q)<278&&FMath::Abs(Vehicle.P.Z-Q.Z)<234)return false;
            return true;
        };
        if(!Good(U.P)){
            for(int j=0;j<90;j++){
                FVector Q=U.P+Head(j*137.5)*(70.+j*11.);
                Q.Z=SurfaceZ(Q,U.P.Z+165.);
                if(Good(Q)){ U.P=Q;break; }
            }
        }
    }
    if(!I){
        U.Pitch=FMath::Max(U.Pitch,-6.);Shake=.71;Lift=-20;
        Sound.Play(Alt(U.P)<0?SSwim:SStep,FVector(0),1.25,.78);
    }
}

void FMatch::Move(int I,double Dt,FVector Wish,bool Fast,bool Hop)
{
    FUnit& U=Units[I];
    if(U.Phase==Cabin)return;
    if(U.Phase!=Foot){
        U.Timer+=Dt;
        double Z=SurfaceZ(U.P,U.P.Z+38.);
        double Open=I?FMath::Clamp(Range(U.P,U.Goal)*.415+2000.,6900.,22900.):6850.;
        bool BoundForDeck=I==16&&Range(U.Goal,Ship)<4100.;
        if(BoundForDeck)Open=24100.;
        if(!I&&Mark&&!Fast&&U.Timer>.47)
            Open=FMath::Max(Open,Range(U.P,Marker)*.302+1800.+Marker.Z-Z);
        if(U.Phase==Fall&&(!I||U.Timer>(BoundForDeck?.48:.85))&&((Hop&&U.Timer>.5)||U.P.Z-Z<Open)){
            U.Phase=Glide;U.Timer=0;
            if(!I){Sound.Play(SChute); Shake=.69; Lift=-18;}
        }else if(U.Phase==Glide&&Hop&&U.Timer>.48&&U.P.Z-Z>8100){
            U.Phase=Fall;U.Timer=0;
        }
        bool Gliding=U.Phase==Glide;
        double SpeedXY=Gliding?(Fast?2650.:(!I||BoundForDeck?2740.:1980.)):(Fast?2110.:2860.);
        double SpeedZ=Gliding?(Fast?-1090.:-735.):(Fast?-5830.:-3920.);
        FVector Desire=Wish*SpeedXY+Zed(SpeedZ);
        U.V=FMath::Lerp(U.V,Desire,Cut(Dt*(Gliding?3.5:2.5)));
        FVector Next=U.P+U.V*Dt;
        if(Blocked(Next,23,169)&&!Blocked(U.P,23,169)){Next.X=U.P.X;Next.Y=U.P.Y;}
        U.P=Next;U.P.X=FMath::Clamp(U.P.X,-69000.,69000.);U.P.Y=FMath::Clamp(U.P.Y,-69000.,69000.);
        Z=SurfaceZ(U.P,U.P.Z+FMath::Max(49.,-U.V.Z*Dt+20.));
        if(U.P.Z<=Z){U.P.Z=Z; Land(I);}
        return;
    }
    if(!I){
        FVector Local=U.P-Ship;
        double Side=Local.X<0?-1.:1.;
        CanUse=U.P.Z<45.&&FMath::Abs(Local.Y+415)<178.&&FMath::Abs(FMath::Abs(Local.X)-845)<196.;
        if(Climb>0.||(CanUse&&Hop)){
            if(!Climb)Sound.Play(SMove);
            Climb=Cut(Climb+Dt*1.04);
            U.P=Ship+FVector(Side*(879.-162.*Smooth((Climb-.77)/.23)),-415.,-107.+479.*Smooth(Climb/.78));
            U.V=FVector(0);U.Grounded=Climb>=1.;
            if(U.Grounded){Climb=0;CanUse=false;}
            return;
        }
    }
    bool Swim=Alt(U.P)<-83&&U.P.Z<-40;
    double Pace=Swim?287:U.Ducked?225:Fast?872:524;
    if(I==0)Pace*=1.-.41*Ads;
    if(U.Heal>0)Pace*=.47;
    FVector H=FMath::Lerp(Flat(U.V),Wish*Pace,Cut(Dt*(U.Grounded||Swim?15.:3.65)));
    U.V=H+Zed(U.V.Z);
    if(Hop&&U.Grounded&&!Swim){
        U.V.Z=566;U.Grounded=false;
        if(I==0)Sound.Play(SMove,FVector(0),.55);
    }
    if(!U.Grounded)U.V.Z-=1340.*Dt;
    double StepH=U.Grounded?43:6;
    auto Terrain=[&](FVector Dest){
        double Z=SurfaceZ(Dest,U.P.Z+StepH);
        if(Z>U.P.Z+StepH||Blocked(Dest,31,U.Height()+9))return false;
        for(int j=0;j<Rigs.Num();j++){
            auto& Veh=Rigs[j];
            if(!Veh.Alive()||Range(Veh.P,Dest)>362||FMath::Abs(Veh.P.Z-Dest.Z)>215)continue;
            FVector Q=Head(Veh.Yaw),D=Dest-Veh.P;
            if(FMath::Abs(Q|D)<(Veh.Type==1?324.:244.)&&FMath::Abs(Head(Veh.Yaw+90)|D)<131.)return false;
        }
        if(FMath::Abs(Dest.X)>69300||FMath::Abs(Dest.Y)>69300)return false;
        U.P=Dest;return true;
    };
    FVector Old=U.P;
    if(!Terrain(Old+H*Dt)){
        if(!Terrain(U.P+FVector(H.X*Dt,0,0)))U.V.X=0;
        if(!Terrain(U.P+FVector(0,H.Y*Dt,0)))U.V.Y=0;
    }
    if(I&&U.Grounded&&FVector::DistSquared(U.P,Camera)<2400.*2400.){
        U.StepCycle+=Range(Old,U.P);
        if(U.StepCycle>183){
            U.StepCycle=0;
            double Vol=(U.Ducked?.075:Fast?.53:.30)*Cut((2400.-Range(U.P,Camera))/1500.);
            Sound.Play(Swim?SSwim:SStep,U.P-Camera,Vol,R(.76,1.05));
        }
    }
    if(!I){
        if(U.Grounded)Footstep+=Range(Old,U.P);
        if(Footstep>(Fast?223.:172.)){Footstep=0;Sound.Play(Swim?SSwim:SStep,FVector(0),U.Ducked?.16:.36,R(.89,1.14));}
    }
    double Z=SurfaceZ(U.P,U.P.Z+StepH);
    if(U.V.Z>0&&Blocked(U.P+Zed(U.V.Z*Dt),28,U.Height()+9))U.V.Z=0;
    U.P.Z+=U.V.Z*Dt;
    if(U.P.Z<=Z+(U.Grounded?44.:0)){
        if(!U.Grounded&&U.V.Z<-405&&!I){Lift=FMath::Max(-20.,U.V.Z*.019); Sound.Play(Swim?SSwim:SStep,FVector(0),.63,.88);}
        if(!Swim&&U.V.Z<-1250)Wound(I,(-U.V.Z-1250)*.087,-1);
        U.P.Z=Z;U.V.Z=0;U.Grounded=true;
    }else U.Grounded=false;
}

void FMatch::Board(int I,int Index)
{
    auto& U=Units[I];auto& V=Rigs[Index]; if(V.Driver>=0||!V.Alive())return;
    U.Ride=Index;U.Ducked=false; U.Heal=0; U.Load=0;
    if(Test.Len())UE_LOG(LogTemp,Display,TEXT("BW board %.1f bot %d kind %d"),Clock,I,V.Type);
    U.P=V.P;U.Yaw=V.Yaw;U.Pitch=0;U.Cool=.27;U.Stuck=0;U.Timer=0; V.Driver=I;V.Stall=0;
    if(!I){Ads=0;ToggleZoom=false;Sound.Play(SClick); Add(V.Type==0?TEXT("ROVER   /   ONLINE"):V.Type==1?TEXT("CUTTER   /   ONLINE"):TEXT("KESTREL   /   ONLINE"));}
}

void FMatch::Leave(int I)
{
    auto& U=Units[I]; if(U.Ride<0)return;
    auto& V=Rigs[U.Ride];
    if(Test.Len())UE_LOG(LogTemp,Display,TEXT("BW exit %.1f bot %d kind %d time %.1f distance %.1f"),Clock,I,V.Type,U.Timer,V.Move*.01);
    V.Driver=-1;U.Ride=-1;
    U.Grounded=false; U.V=V.V*.37;U.P=V.P+Zed(55);
    for(int j=0;j<12;j++){
        FVector A=V.P+Head(V.Yaw-90+30*j)*(V.Type==2?372.:j<2?203.:371.);
        A.Z=FMath::Max(Base(A),V.P.Z)+25;
        if(!Blocked(A,38,172)){ U.P=A;break; }
    }
    if(V.Type==2&&U.P.Z-Base(U.P)>1650){ U.Phase=Glide; U.Timer=0; if(!I) Sound.Play(SChute);}
    U.Seek=-1; U.Timer=0;U.Act=4.;
    if(!I){Ads=0;ToggleZoom=false;Sound.Play(SClick);}
}
void FMatch::Motor(int I,double Dt,double Thrust,double Turn,double Up)
{
    FUnit& U=Units[I];FRig& V=Rigs[U.Ride];
    bool Heli=V.Type==2,Boat=V.Type==1;
    double Max=Heli?3700.:Boat?3360.:2580.;
    double Rate=Heli?77.:Boat?69.:93.;
    double OldYaw=V.Yaw;
    V.Yaw+=Turn*Rate*Dt*(Heli?1.:(.28+FMath::Min(.72,FMath::Abs(V.Power)*1.46)));
    if(!I)U.Yaw+=V.Yaw-OldYaw;else U.Yaw=V.Yaw;
    V.Power=FMath::FInterpTo(V.Power,Thrust<0?Thrust*.54:Thrust,Dt,Heli?1.7:2.35);
    FVector F=Head(V.Yaw);
    V.V=FMath::Lerp(Flat(V.V),F*Max*V.Power,Cut(Dt*(Heli?1.5:Boat?3.4:7.)))+Zed(V.V.Z);
    if(Heli)V.V.Z=FMath::FInterpTo(V.V.Z,Up*1590,Dt,4.);
    FVector A=V.P+V.V*Dt;
    double H=Alt(A),Floor=FMath::Max(0.,H);
    A.Z=Heli?FMath::Clamp(A.Z,Floor,23800.):Boat?FMath::Sin(Clock*2.7)*6:Floor;
    int Part=-1;
    bool Crash=Blocked(A,Heli?146:116,Heli?245:178,&Part);
    if(Crash&&FMath::Abs(V.Power)>.46&&Part>=0&&Walls[Part].Structure>=0){
        DamageWall(Part,325.,I);
        if(!U.Alive()||U.Ride<0)return;
        Crash=Blocked(A,126,186);
    }
    if(Boat&&H>-16&&H>Alt(V.P))Crash=true;
    if(Heli&&Up>0&&A.Z<Floor+850){
        A.X=V.P.X;A.Y=V.P.Y;
        Crash=false;
    }
    if(!Boat&&!Heli&&H<-48&&H<Alt(V.P))Crash=true;
    if(FMath::Abs(A.X)>69000||FMath::Abs(A.Y)>69000)Crash=true;
    if(Crash){
        if(!I&&FMath::Abs(V.Power)>.42){Shake=1;Sound.Play(SBreak,FVector(0),.49);}
        V.Power=0;V.V=FVector(0);V.Stall+=Dt;
    }else{
        V.P=A;V.Stall=FMath::Max(0.,V.Stall-Dt*.25);
    }
    U.P=V.P;U.V=V.V; V.Move+=V.Power*Max*Dt;
    if(Heli){
        V.Rotation=FRotator(-V.Power*10.,V.Yaw,FMath::FInterpTo(V.Rotation.Roll,Turn*17.,Dt,5.));
    }else if(Boat){
        V.Rotation=FRotator(1.7*FMath::Cos(Clock*2)+V.Power*3,V.Yaw,FMath::Sin(Clock*1.35)*2.+Turn*5.);
    }else{
        FVector Side=Head(V.Yaw+90);
        double PF=FMath::RadiansToDegrees(FMath::Atan((Alt(A+F*156)-Alt(A-F*156))/312.));
        double RF=FMath::RadiansToDegrees(FMath::Atan((Alt(A-Side*104)-Alt(A+Side*104))/208.));
        V.Rotation=FRotator(FMath::FInterpTo(V.Rotation.Pitch,PF,Dt,10.),V.Yaw,FMath::FInterpTo(V.Rotation.Roll,RF,Dt,10.));
    }
    if(FMath::Abs(V.Power)>.34){
        for(int j=0;j<Units.Num();j++){
            if(j==I||!Units[j].Alive()||Units[j].Ride>=0)continue;
            if(Range(U.P,Units[j].P)<202&&FMath::Abs(U.P.Z-Units[j].P.Z)<167)
                Wound(j,151,I);
        }
    }
}
