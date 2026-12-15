#include "Match.h"

// The same transport that carried the field in makes a low pass over a safe plaza.
// The route, canopy, map indicator, sound and touchdown use one flight clock.
void FMatch::Airlift(double Dt)
{
    if(Clock>=SupplyTime&&Stage<4){
        int Site=7;
        double Cost=1.e10;
        auto& Next=Zones[Stage+1];
        for(int j=7;j<10;j++){
            double Dist=Range(Places[j].P,Next.P);
            double Score=FMath::Max(0.,Dist-Next.Size*.68)+R(0,2000);
            if(Score<Cost){Cost=Score;Site=j;}
        }
        // Look for an open spot on the correct side of the road.
        FVector P=Places[Site].P;
        Supply=P;
        for(int j=0;j<20;j++){
            FVector A=P+Head(90.*j)*R(880,1680);
            A.Z=Alt(A);
            if(A.Z>80&&!Blocked(A,304,850)){Supply=A;break;}
        }
        if(!Cargo){
            Cargo=Mesh();
            FGeo Load;
            Load.Append(CastArt::Operative(3,1,false,0));
            Load.Box(Zed(70),FVector(152,132,140),C(0xbc5034));
            Load.Box(Zed(131),FVector(158,140,21),C(0xff9a32,184));
            Load.Box(Zed(12),FVector(158,140,18),C(0x424240));
            for(int Side:{-1,1}){
                Load.Box(FVector(50*Side,0,72),FVector(12,143,145),C(0x343c42));
                Load.Box(FVector(0,44*Side,72),FVector(161,12,145),C(0x353c3b));
                for(int End:{-1,1})Load.Beam(FVector(50*Side,44*End,141),FVector(0,28*End,207),4,5,C(0x212727));
            }
            Load.Build(Cargo,Instrument);
            Cargo->SetVisibility(false);
        }
        SupplyTime+=77;SupplyDelay=49;
        Approach=Head(R(-180,180));
        Add(TEXT("AIRDROP   /   ")+Places[Site].Name,true);Sound.Play(SPing);
        if(Test.Len())UE_LOG(LogTemp,Display,TEXT("BW cargo inbound %.1f %s"),Clock,*Places[Site].Name);
    }
    const double T=43.-SupplyDelay;
    bool Passing=SupplyDelay>0&&T<=8.4;
    if(Plane->IsVisible()!=Passing)Plane->SetVisibility(Passing,true);
    if(Passing){
        AirPos=Supply+Approach*(T*11700.)+Zed(14900.+330.*T);
        Plane->SetWorldLocationAndRotation(AirPos,FRotator(-1.6,Approach.Rotation().Yaw+180.,3.*FMath::Sin(T*.7)));
    }
    if(SupplyDelay<=0)return;
    if(T>=0.&&T<14.){
        double Remaining=1.-T/14.;
        FVector Drift=Head(Approach.Rotation().Yaw+90)*FMath::Sin(T*1.35)*182.;
        FVector P=Supply+Zed(14400.*Remaining)+(Drift+Approach*FMath::Min(1210.,T*1550.))*Remaining;
        Cargo->SetVisibility(true);
        Cargo->SetWorldLocationAndRotation(P,FRotator(-7.*Remaining,Approach.Rotation().Yaw,FMath::Sin(T*1.35)*11.*Remaining));
        Spark(0,P+Zed(74.),Head(114)*R(87,230)+Zed(121.),C(0xf34a1e),1.75,175.);
    }
    if(SupplyDelay>29.&&SupplyDelay-Dt<=29.){
        Cargo->SetVisibility(false);
        Supply.Z=SurfaceZ(Supply,Alt(Supply)+37.);
        for(int j=0;j<6;j++){
            FVector A=Supply+Head(j*60)*187;A.Z=SurfaceZ(A,Supply.Z+60.);
            SpawnItem(A,j+1);
        }
        for(int j=0;j<24;j++)Spark(0,Supply,Head(15.*j)*R(180,580)+Zed(94),C(0xa38869),1.8,209);
        Sound.Play(SBreak,Supply-Camera,1.3,.57);
        if(Test.Len())UE_LOG(LogTemp,Display,TEXT("BW cargo ashore %.1f"),Clock);
    }
    SupplyDelay-=Dt;
    if(SupplyDelay<=29.&&R()<Dt*10.)
        Spark(0,Supply+Zed(44),Zed(780)+Head(114)*176,C(0xe73b13),4.,330);
}
