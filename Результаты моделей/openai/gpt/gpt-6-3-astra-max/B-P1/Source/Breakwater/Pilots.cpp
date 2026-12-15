#include "Match.h"

// A short, receding search over the live demolition grid. Long paths only need a local way around cover.
static FVector Navigate(const FMatch& Game,const FUnit& Bot,FVector To)
{
    constexpr int N=35,Mid=N/2,Width=107;
    constexpr int Origin=Mid*N+Mid;
    FVector Delta=Flat(To-Bot.P);
    FVector F=Delta.GetSafeNormal();
    auto Clear=[&](FVector P){
        P.Z=Game.SurfaceZ(P,Bot.P.Z+38.);
        if(P.Z>Bot.P.Z+50&&Range(P,Bot.P)<105.)return false;
        if(Game.Blocked(P,34,152))return false;
        for(auto& Rig:Game.Rigs)if(Rig.Alive()&&Range(P,Rig.P)<250&&FMath::Abs(P.Z-Rig.P.Z)<215)return false;
        return true;
    };
    bool Direct=true;
    for(double d=44.;d<FMath::Min(660.,Delta.Size());d+=61.){
        if(!Clear(Bot.P+F*d)){Direct=false;break;}
    }
    if(Direct&&Bot.Stuck<.21)return To;
    struct FPoint {int ID;float F; bool operator<(const FPoint& B) const{return F>B.F;}};
    TArray<FPoint,TInlineAllocator<192>> Queue;
    int16 Prev[N*N];float Cost[N*N];
    FMemory::Memset(Prev,255,sizeof(Prev));
    Queue.HeapPush(FPoint{Origin,0});Cost[Origin]=0;Prev[Origin]=Origin;
    int Selected=Origin; double Remaining=Delta.Size();
    auto Pos=[&](int ID){return Bot.P+FVector((ID%N-Mid)*Width,(ID/N-Mid)*Width,0);};
    for(int it=0;it<420&&!Queue.IsEmpty();it++){
        FPoint Node;Queue.HeapPop(Node,EAllowShrinking::No);
        int J=Node.ID; FVector A=Pos(J);
        double L=Range(A,To);
        if(L<Remaining){Remaining=L;Selected=J;}
        if(L<105||J%N==0||J/N==0||J%N==N-1||J/N==N-1)break;
        for(int dx=-1;dx<=1;dx++)for(int dy=-1;dy<=1;dy++){
            int K=J+dx+dy*N;
            if(Prev[K]!=-1)continue;
            FVector B=Pos(K);
            if(!Clear(B)){Prev[K]=-2;continue;}
            if(!Clear((A+B)*.5))continue;
            double Grade=FMath::Abs(Game.Base(A)-Game.Base(B));
            Cost[K]=Cost[J]+(dx&&dy?1.414f:1.f)+FMath::Max(0.,Grade-65.)*.019;
            Prev[K]=J;
            Queue.HeapPush(FPoint{K,float(Cost[K]+Range(B,To)/Width)});
        }
    }
    if(Selected==Origin)return Bot.P+Head(Bot.Yaw+99.)*280;
    int Target=Selected;
    while(Prev[Target]!=Origin&&Range(Pos(Target),Bot.P)>310.)Target=Prev[Target];
    return Pos(Target);
}
void FMatch::Think(int I,double Dt)
{
    auto& U=Units[I];
    if(!U.Alive())return;
    if(U.Phase==Cabin){
        if(Clock>=U.Drop)Drop(I);
        return;
    }
    if(U.Phase!=Foot){
        FVector To=Flat(U.Goal-U.P);
        U.Yaw=To.Rotation().Yaw;
        Move(I,Dt,To.GetSafeNormal()*Cut(To.Size()/1400.),To.Size()<2000,false);return;
    }
    U.Think-=Dt;U.Nav-=Dt;U.Act-=Dt;U.Forget-=Dt;U.Mind-=Dt;U.Plan-=Dt;U.Evade-=Dt;U.Breath-=Dt;
    U.Timer+=Dt;
    bool InRig=U.Ride>=0;
    auto& Next=Zones[FMath::Min(Stage+1,Zones.Num()-1)];
    double Margin=Stage>1?FMath::Min(2130.,Radius*.39):1470.;
    double TimeToRun=FMath::Max(0.,Next.Until-Clock-(Stage>0?7.:3.));
    bool Hazard=Range(U.P,Zone)>Radius-Margin||Range(U.P,Next.P)>Next.Size*.82+TimeToRun*(U.P.Z<0?199.:352.);
    bool Endgame=Alive<=6||Stage>=4;
    if(U.Think<=0){
        U.Think=R(.12,.27);
        int Pick=-1;
        double Priority=1.e9;
        // React to nearby shots, chase a lost target briefly, and require a clear view to take a shot.
        FVector A=U.Eye();
        for(int j=0;j<Units.Num();j++){
            auto& Other=Units[j];
            if(j==I||!Other.Alive()||Other.Phase!=Foot||(!j&&Other.Timer<2.8))continue;
            double L=FVector::Dist(A,Other.Eye());
            bool Loud=Other.SinceShot<1.6||Other.Ride>=0;
            if(L>(InRig?22600:Other.Ducked&&!Loud?7400:Loud?16200:11700))continue;
            double Facing=(Head(U.Yaw)|(Other.P-U.P).GetSafeNormal2D());
            if(!Loud&&Facing<-.24&&L>2930&&U.LastThreat!=j&&U.Target!=j)continue;
            double Rank=L*(j==U.Target?.66:1.)*(j==U.LastThreat&&U.SinceHit<4?.53:1.);
            if(Rank>=Priority)continue;
            if(!Sight(A,Other.Eye()-Zed(31))){
                if(Loud&&U.Target<0&&L<7830){U.LastSeen=Other.P;U.Forget=2.7;}
                continue;
            }
            Pick=j;Priority=Rank;
        }
        if(Pick!=U.Target){U.Focus=0;U.Burst=0;}
        U.Target=Pick;
        if(Pick>=0){
            U.LastSeen=Units[Pick].P;U.Forget=4.;U.Goal=U.LastSeen;
        }else if(U.SinceHit<1.6&&U.LastThreat>=0){
            U.LastSeen=Units[U.LastThreat].P;U.Forget=3.1;
        }
        if(U.Mind<=0||U.SinceHit<.25){
            U.Mind=R(1.13,2.4);
            U.Brave=R();
            U.Dodge=Head((U.LastSeen-U.P).Rotation().Yaw+(R()<.5?90:-90));
            if(U.Hp<54&&U.Kits>0&&U.Heal<=0&&U.SinceHit>2.&&Pick<0&&!InRig){U.Heal=2.55;U.Load=0;}
            if(Pick<0&&U.Clips[U.Slot]<Gear[U.Slot].Clip*.45)Reload(I);
        }
        if(!InRig&&U.Seek>=0&&U.Timer<14&&Rigs[U.Seek].Alive()&&Rigs[U.Seek].Driver<0){
            if(Range(U.P,Rigs[U.Seek].P)<414&&FMath::Abs(U.P.Z-Rigs[U.Seek].P.Z)<331){
                Board(I,U.Seek);return;
            }
            U.Target=-1; U.Goal=Rigs[U.Seek].P;
        }else if(!InRig){
            // Search nearby supplies. Sorting by utility lets a hurt bot prefer armor or a kit.
            int Cache=-1;double Value=U.Slot==0?5900.:2360.;
            for(int j=0;j<Items.Num();j++){
                auto& Box=Items[j];if(!Box.Mesh)continue;
                double Need=Box.Type==4&&U.Shield<60?1.45:Box.Type==5&&U.Kits==0?1.:Box.Type>0&&Box.Type<4&&!U.Armed[Box.Type]?(U.Slot==0?1.85:.7):.18;
                double L=Range(Box.P,U.P);
                if(L<174&&FMath::Abs(Box.P.Z-U.P.Z)<112&&Sight(A,Box.P+Zed(31.))){
                    Interact(I,j);continue;
                }
                if(Need>.2&&L/Need<Value){Cache=j;Value=L/Need;}
            }
            if(U.Target>=0){
                double Dist=Range(U.LastSeen,U.P);
                int BestGun=Dist<1540&&U.Armed[2]?2:Dist>4580&&U.Armed[3]?3:U.Armed[1]?1:U.Slot;
                if((U.Clips[BestGun]+U.Ammo[BestGun])==0)BestGun=0;
                if(BestGun!=U.Slot){U.Slot=BestGun;U.Load=0;U.Cool=.30;}
            }
            U.Seek=-1;
            if(U.Act<=0&&(U.Target<0||U.SinceHit>5.)&&(I%3!=0||Hazard)&&Stage<4){
                double Near=10000.;
                for(int j=0;j<Rigs.Num();j++){
                    auto& V=Rigs[j]; if(!V.Alive()||V.Driver>=0||V.P.Z-U.P.Z>330)continue;
                    if(V.Type==1&&(Stage>=1||I%5!=1))continue;
                    double L=Range(V.P,U.P)*(V.Type==2?.59:1.);
                    if(L<Near){U.Seek=j; Near=L;}
                }
            }
            if(U.Seek>=0&&Range(U.P,Rigs[U.Seek].P)<412&&FMath::Abs(U.P.Z-Rigs[U.Seek].P.Z)<331){
                Board(I,U.Seek);return;
            }
            if(I==16&&Range(U.P,Ship)<4370.&&U.Timer>2.&&Rigs.Last().Driver<0&&Rigs.Last().Alive()){
                U.Seek=Rigs.Num()-1;
                U.Goal=Rigs.Last().P;
            }else if(Hazard)U.Goal=Next.P;
            else if(U.Target>=0)U.Goal=U.LastSeen;
            else if(U.Seek>=0)U.Goal=Rigs[U.Seek].P;
            else if(U.Forget>0)U.Goal=U.LastSeen;
            else if(SupplyDelay>0.&&SupplyDelay<38.&&Range(Supply,U.P)<14600.&&I%3&&Range(Supply,U.P)>510.)U.Goal=Supply;
            else if(Cache>=0)U.Goal=Items[Cache].P;
            else if(U.Plan<=0||Range(U.P,U.Goal)<260){
                U.Plan=R(6.,12.);
                U.Goal=Next.P+Head(R(0,360))*R(0.,FMath::Max(80.,Next.Size*.68));
                if(Stage==0&&Clock<57)U.Goal=Landings[Rand.RandRange(0,Landings.Num()-1)];
            }
        }
    }
    bool Attack=U.Target>=0&&Units[U.Target].Alive();
    double Dist=Range(U.P,U.LastSeen);
    if(Attack){
        U.Focus+=Dt;
        FUnit& Other=Units[U.Target];
        FVector Delta=Other.P+Zed(Other.Ride>=0?119.:Other.Height()*.78)-U.Eye();
        if(InRig)Delta+=Other.V*FMath::Min(.88,Dist/9000.);
        double To=Delta.Rotation().Yaw;
        if(!InRig)U.Yaw+=FMath::Clamp(FMath::UnwindDegrees(To-U.Yaw),-236.*Dt,236.*Dt);
        double Gap=FMath::Abs(FMath::UnwindDegrees(To-U.Yaw));
        if(U.Focus>(InRig?1.13:.46)&&Gap<(InRig?52.:6.)&&U.Cool<=0&&U.Heal<=0&&U.Breath<=0&&U.Load<=0){
            // Burst cadence and moving accuracy depend on composure, range and movement.
            double Inaccuracy=FMath::Max(.52,1.5-U.Focus*.21);
            double Error=(InRig?144.:31.+Dist*.005)*Inaccuracy*(U.Target==0?1.41:1.);
            if(Other.Ride>=0)Error*=.8;
            FVector Offset(R(-Error,Error),R(-Error,Error),R(-Error*.95,Error));
            if(!InRig&&U.Bombs>0&&Dist>1520&&Dist<3440&&U.Focus>2.6&&R()<.19){
                U.Bombs--;Launch(I,(Delta+Zed(Dist*.18)).GetSafeNormal(),0);
            }else Shoot(I,(Delta+Offset).GetSafeNormal());
            U.Burst++;
            if(U.Burst>=(U.Slot==1?5.:3.)||InRig){U.Burst=0;U.Breath=R(.45,InRig?1.68:.93);}
        }
    }else{
        U.Focus=0;
        if(!InRig)U.Yaw+=FMath::Clamp(FMath::UnwindDegrees((U.Goal-U.P).Rotation().Yaw-U.Yaw),-179.*Dt,179.*Dt);
    }
    if(InRig){
        FRig& Rig=Rigs[U.Ride];
        if(Rig.Stall>1.3||Rig.Life<55||U.Timer>(Rig.Type==1?27:49)||Stage>=5){Leave(I);return;}
        bool Fly=Rig.Type==2, Sail=Rig.Type==1;
        if(!Attack){
            if(Sail)U.Goal=Head(U.P.Rotation().Yaw+34)*56300.;
            else if(Hazard||Range(U.P,U.Goal)<2200||U.Plan<=0){U.Goal=Next.P+Head(R(0,360))*R(0,FMath::Max(55.,Next.Size*.77));U.Plan=R(6.,13.);}
        }
        double Angle=FMath::UnwindDegrees((U.Goal-U.P).Rotation().Yaw-Rig.Yaw);
        double Throttle=Attack&&Dist<(Fly?5000.:2350.)?.12:FMath::Abs(Angle)>52?.23:.76;
        double Up=Fly?FMath::Clamp((Alt(U.P+Head(Rig.Yaw)*2450)+3660.-U.P.Z)/1140.,-1.,1.):0.;
        if(Rig.Stall>.12){
            Throttle=-.83; Angle=I%2?108.:-108.;
            if(Rig.Stall>.30)U.Plan=0;
        }
        if(Fly&&U.Timer<1.6)Throttle=0.;
        Motor(I,Dt,Throttle,FMath::Clamp(Angle/28.,-1.,1.),Up); return;
    }
    FVector Wish(0);
    if(Attack&&!Hazard){
        bool Retreat=U.Load>0||U.Hp<39;
        FVector F=(U.LastSeen-U.P).GetSafeNormal2D();
        double Standoff=U.Slot==2?795.:U.Slot==3?4620.:2370.;
        Wish=(U.Dodge*.68+F*(Retreat?-.91:FMath::Clamp((Dist-Standoff)/1300.,-.64,1.))).GetSafeNormal();
        if(Retreat&&U.Evade<=0){
            U.Evade=1.6;
            // Seek the nearest point hidden from the attacker.
            for(int n=0;n<11;n++){
                FVector B=U.P+Head(R(0,360))*R(380,1400);B.Z=Base(B);
                if(!Blocked(B,35,167)&&!Sight(U.LastSeen+Zed(140),B+Zed(109))){U.Intent=B;break;}
            }
        }
        if(U.Evade>0&&Range(U.Intent,U.P)<1590)Wish=(U.Intent-U.P).GetSafeNormal2D();
    }else{
        if(U.Nav<=0||Range(U.Path,U.P)<93){
            U.Nav=R(.16,.29); U.Path=Navigate(*this,U,U.Goal);
        }
        Wish=(U.Path-U.P).GetSafeNormal2D();
    }
    U.Ducked=Attack&&!Hazard&&U.Brave<.24&&U.Stuck<.2;
    FVector Before=U.P;
    Move(I,Dt,Wish,Hazard||(!Attack&&Endgame),U.Stuck>.6&&U.Stuck<.75);
    if(Range(U.P,Before)<Dt*59){
        U.Stuck+=Dt;
        if(U.Stuck>1.3){U.Stuck=0;U.Plan=0;U.Path=U.P+Head(R(0,360))*733;U.Nav=.7;}
    }else U.Stuck=FMath::Max(0.,U.Stuck-Dt*2.);
}
