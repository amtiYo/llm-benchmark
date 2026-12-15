#include "Match.h"
#include "Engine/TextureCube.h"
#include "Components/SkyLightComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Materials/MaterialInterface.h"

FProc* FMatch::Mesh(bool Shadows,USceneComponent* Parent)
{
    auto* M=Comp<FProc>(Parent);
    M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    M->SetCanEverAffectNavigation(false);
    M->SetCastShadow(Shadows);
    M->RegisterComponent();
    return M;
}

void FMatch::BuildSky()
{
    auto Mat=[&](const TCHAR* Name){
        UMaterialInterface* M=LoadObject<UMaterialInterface>(nullptr,*(FString(TEXT("/Game/Coast/"))+Name+TEXT(".")+Name));
        check(M); Owner->Bank.Add(M);return M;
    };
    Instrument=Mat(TEXT("Instrument")); Alloy=Mat(TEXT("Alloy")); Sky=Mat(TEXT("Cloudbank")); Ground=Mat(TEXT("Caldera")); Water=Mat(TEXT("Surf"));
    Rock=Mat(TEXT("Clinker")); Leaf=Mat(TEXT("Foliage")); Front=Mat(TEXT("Front")); Smoke=Mat(TEXT("Smoke"));Fire=Mat(TEXT("Sparks"));Combustion=Mat(TEXT("Combustion"));
    Dome=Mesh(false);
    FGeo D;D.Ball(FVector::ZeroVector,FVector(1200000),FColor::White,32,14); D.Build(Dome,Sky);
    auto* Sun=Comp<UDirectionalLightComponent>();
    Sun->SetRelativeRotation(FRotator(-19,130,0));
    Sun->SetIntensity(6.28f);
    Sun->SetLightColor(FLinearColor(1.f,.764f,.522f));
    Sun->SetDynamicShadowDistanceMovableLight(14500);
    Sun->SetDynamicShadowCascades(3);
    Sun->SetCascadeDistributionExponent(2.4);
    Sun->SetLightSourceAngle(1.7);
    Sun->SetShadowBias(.48);
    Sun->SetAtmosphereSunLight(false);
    Sun->RegisterComponent();
    auto* Ambient=Comp<USkyLightComponent>();
    Ambient->SourceType=SLS_SpecifiedCubemap;
    Ambient->SetCubemap(LoadObject<UTextureCube>(nullptr,TEXT("/Game/Coast/sky.sky")));
    Ambient->SetIntensity(1.38);
    Ambient->SetLightColor(FLinearColor(.70,.854,1.));
    Ambient->SetLowerHemisphereColor(FLinearColor(.085,.090,.108));
    Ambient->RegisterComponent();
    auto* Fog=Comp<UExponentialHeightFogComponent>();
    Fog->SetFogDensity(.0114);
    Fog->SetFogHeightFalloff(.054);
    Fog->SetFogInscatteringColor(FLinearColor(.421,.55,.72));
    Fog->SetFogMaxOpacity(.88);
    Fog->SetDirectionalInscatteringColor(FLinearColor(.45,.32,.16));
    Fog->SetDirectionalInscatteringExponent(5.);
    Fog->SetStartDistance(2100);
    Fog->SetFogCutoffDistance(1130000);
    Fog->RegisterComponent();
    Flash=Comp<UPointLightComponent>();
    Flash->SetLightColor(FLinearColor(1,.32,.052));
    Flash->SetAttenuationRadius(1700);
    Flash->SetIntensity(0);
    Flash->SetCastShadows(false); Flash->RegisterComponent();
    WallFX=Mesh(false);
    FGeo Arc;
    for(int K=0;K<=192;K++){
        FVector A=Head(K*(360./192));
        int J=Arc.Vert(A-Zed(1000),-A,FColor::White,{double(K)/192,0});
        Arc.Vert(A+Zed(42000),-A,FColor::White,{double(K)/192,1});
        if(K>0)Arc.I.Append({J-2,J,J+1,J-2,J+1,J-1});
    }
    Arc.Build(WallFX,Front);WallFX->SetVisibility(false);
    for(auto& E:Effect) E=Mesh(false);
    Plane=Comp<USceneComponent>();Plane->RegisterComponent();
    auto& PP=Owner->Lens->PostProcessSettings;
    PP.bOverride_AutoExposureMethod=true;PP.AutoExposureMethod=AEM_Manual;
    PP.bOverride_AutoExposureApplyPhysicalCameraExposure=true;PP.AutoExposureApplyPhysicalCameraExposure=false;
    PP.bOverride_AutoExposureBias=true;PP.AutoExposureBias=-.19;
    PP.bOverride_BloomIntensity=true;PP.BloomIntensity=.29;
    PP.bOverride_VignetteIntensity=true;PP.VignetteIntensity=.35;
    PP.bOverride_ColorContrast=true;PP.ColorContrast=FVector4(1.,1.,1.,1.045);
    PP.bOverride_AmbientOcclusionIntensity=true;PP.AmbientOcclusionIntensity=1.12;
    PP.bOverride_AmbientOcclusionRadius=true;PP.AmbientOcclusionRadius=90.;
}
double FMatch::Alt(double X,double Y) const
{
    double U=FMath::Clamp((X+Half)/Step,0.,Grid-.0001),V=FMath::Clamp((Y+Half)/Step,0.,Grid-.0001);
    int I=At(int(U),int(V));U-=int(U);V-=int(V);
    double A=Height[I],B=Height[I+1],D=Height[I+Grid+1],E=Height[I+Grid+2];
    return U>V ? A+(B-A)*U+(E-B)*V : A+(D-A)*V+(E-D)*U;
}

void FMatch::Island()
{
    // One coherent height field feeds the mesh, travel, visibility, navigation, map and demolition.
    Height.SetNumUninitialized((Grid+1)*(Grid+1));
    Splat.SetNumUninitialized(Height.Num()); Char.Init(1.,Height.Num());
    FVector2D Offset(R(11,236),R(11,236));
    auto Noise=[&](FVector P,double Scale){return double(FMath::PerlinNoise2D(Offset+FVector2D(P.X,P.Y)/Scale));};
    const double Phase=R(0,6.28),Skew=R(.9,1.14);
    FVector Peak=Head(R(0,360))*R(6800,20400);
    for(int j=0;j<=Grid;j++)for(int i=0;i<=Grid;i++){
        FVector P=GridPos(i,j);
        double A=FMath::Atan2(P.Y,P.X);
        double D=FMath::Sqrt(P.X*P.X*Skew+P.Y*P.Y/Skew);
        double Fault=Noise(P,21000);
        double Bend=5200*FMath::Sin(3*A+Phase)+3300*FMath::Cos(7*A-Phase)+11800*Fault+5100*Noise(P,7200);
        double Inland=48100+Bend-D;
        double Coast=Inland<0?Inland*.122:Inland*.104;
        double Mass=Smooth(Inland/21000.);
        double Ridge=FMath::Square(Cut(1.-Range(P,Peak)/23400.));
        double H=Coast+(Ridge*7170+1100+Fault*2710+Noise(P,10000)*2150+Noise(P,4700)*768)*Mass;
        H+=Noise(P,2300)*233*Smooth(Inland/5000)+Noise(P,932)*99+Noise(P,465)*28;
        H=FMath::Lerp(H,-3600.,Smooth((D-60000)/3900.));
        Height[At(i,j)]=FMath::Max(-4800.,H);
    }
    const TCHAR* Names[]={TEXT("PORT SILVA"),TEXT("FORT LUNA"),TEXT("SAN REMO"),TEXT("THE WORKS"),TEXT("CAPE ROSSO"),TEXT("CASCADE"),TEXT("SALT YARD"),TEXT("HIGH RELAY"),TEXT("TERRACES"),TEXT("CITADEL")};
    // Look for low-gradient sites at the edge of a chain of villages.
    double Turn=R(-18,18);
    for(int k=0;k<10;k++){
        FVector BestP(0);double Cost=1.e10;
        for(int Trial=0;Trial<72;Trial++){
            FVector P=k<7?Head(Turn+k*360./7+R(-9,9))*R(29800,45200):Head(Turn+(k-7)*120.+R(-23,23))*R(8900,20600);
            P.X=FMath::GridSnap(P.X,200.);P.Y=FMath::GridSnap(P.Y,200.);
            double H=Alt(P);if(H<510)continue;
            double Grade=0;
            for(int d=0;d<8;d++)Grade+=FMath::Abs(Alt(P+Head(45*d)*4350)-H);
            for(auto& Place0:Places) if(Range(Place0.P,P)<13700)Grade+=40000;
            Grade+=k<7?H*.92:H*.23;
            if(Grade<Cost){BestP=P;Cost=Grade;}
        }
        BestP.Z=Alt(BestP);
        Places.Add({Names[k],BestP,k});
    }
    // Bench the hillside through towns for walkable plazas and a clear runway down the main road.
    for(const auto& Site:Places){
        FVector P=Site.P;
        for(int y=Spot(P.Y-7600);y<=Spot(P.Y+7600);y++)
        for(int x=Spot(P.X-7600);x<=Spot(P.X+7600);x++){
            double D=Range(GridPos(x,y),P);
            double H=Height[At(x,y)];
            double Flatness=Smooth((7580.-D)/4140.)*.93;
            Height[At(x,y)]=FMath::Lerp(H,P.Z,Flatness*Smooth((H+271.)/353.));
        }
    }
    for(int k=0;k<10;k++){
        FVector P=Places[k].P;
        int End=k<7?(k+1)%7:7+(k-6)%3;
        FVector B=Places[End].P;
        FVector Mid=(P+B)*.5+(P-B).GetSafeNormal2D().RotateAngleAxis(90,FVector::UpVector)*R(-3500,3500);
        Roads.Add({P,Mid});Roads.Add({Mid,B});
        if(k>=7)Roads.Add({P,Places[(k-7)*2].P});
    }
    auto Pad=[&](FVector P,int Type,double Yaw){
        auto Size=HarborArt::Size(Type);
        if(FMath::Abs(Head(Yaw).Y)>.5)Swap(Size.X,Size.Y);
        P.Z=FMath::Max(95.,Alt(P));
        Pads.Add({P,Size.X*.5+140,Size.Y*.5+140,Type,Yaw});
        return P;
    };
    TArray<TPair<FVector,FVector>> Docks;
    for(int k=0;k<Places.Num();k++){
        FVector P=Places[k].P;
        int Theme=(k==3||k==6||k==0)?2:0;
        Roads.Add({P-FVector(0,4650,0),P+FVector(0,4650,0)});
        for(int y=-1;y<=1;y++)for(int x:{-1,1}){
            int Type=(Theme==2?Rand.RandRange(2,3):Rand.RandRange(0,1));
            if(y==1&&x==1)Type=k%3==1?HarborArt::Mast:(Theme?HarborArt::Tank:HarborArt::Station);
            FVector T=P+FVector(x*R(1500,1960),y*2240+R(-130,130),0);
            FVector Q=Pad(T,Type,x==1?180:0);
            if(Type<=3)Doors.Add(Q+FVector(-x*(HarborArt::Size(Type).X*.5+124),0,0));
        }
        Pad(P+FVector(3350,-2100,0),HarborArt::Container,90);
        Pad(P+FVector(3400,-1160,0),HarborArt::Crates,0);
        Pad(P+FVector(-715,-1000,0),HarborArt::Barrier,0);
        Pad(P+FVector(750,1400,0),HarborArt::Crates,90);
        Pad(P+FVector(-3400,2540,0),k%2?HarborArt::Tank:HarborArt::Container,0);
        Landings.Add(P+FVector(0,-650,0));
        if(k<7){
            double Angle=FMath::RoundToDouble(P.Rotation().Yaw/90.)*90.;
            FVector F=Head(Angle),T=P;
            for(int d=0;d<176 && Alt(T)>0;d++)T+=F*200;
            T=Flat(T)+Zed(80.);
            if(FMath::Abs(T.X)>61100||FMath::Abs(T.Y)>61100)continue;
            FVector A=T-F*490.;
            A.Z=FMath::Max(80.,Alt(A)); Roads.Add({P,A});
            Docks.Emplace(T,F); Pads.Add({T,0,0,HarborArt::Pier,Angle});
            if(k%2==0)Pad(T-F*2020+Head(Angle+90)*1550,HarborArt::Beacon,0);
        }
    }
    // Build asymmetric extensions, leaving steep coves and the ridge free.
    FRandomStream Builder(Seed+5241);
    auto Room=[&](FVector Q,int Type,double Yaw){
        FVector2D L=HarborArt::Size(Type)*.5;
        if(Yaw==90.||Yaw==-90.)Swap(L.X,L.Y);
        if(Alt(Q)<295)return false;
        for(auto& Lot:Pads){
            if(FMath::Abs(Lot.P.X-Q.X)<Lot.W+L.X+419.&&FMath::Abs(Lot.P.Y-Q.Y)<Lot.D+L.Y+436.)return false;
        }
        for(int j=0;j<4;j++)if(FMath::Abs(Alt(Q+Head(90*j)*975)-Alt(Q))>366.)return false;
        for(auto& Site:Places)if(Range(Site.P+FVector(0,4280,0),Q)<1840)return false;
        return true;
    };
    for(int k=0;k<Places.Num();k++){
        FVector P=Places[k].P;
        int n=(k==3||k==9||k==0)?5:k==1?1:3;
        for(int trial=0;trial<24&&n>0;trial++){
            int side=Builder.RandRange(0,1)?1:-1;
            double X=side*Builder.FRandRange(4110.,5460.),Y=Builder.RandRange(-2,2)*2070.;
            FVector T=P+FVector(X,Y,0);
            int Kind=k%3==0?(trial%3?HarborArt::Depot:HarborArt::Container):(trial%3?HarborArt::Villa:HarborArt::Taverna);
            double Yaw=side==1?180.:0.;
            if(!Room(T,Kind,Yaw))continue;
            Pad(T,Kind,Yaw);n--;
            FVector A=T-FVector(1130.*side,0,0);
            Roads.Add({P+FVector(0,Y>0?3400:-3400,0),A});
            if(n%2)Pad(T+FVector(-920*side,480,0),HarborArt::Crates,0);
        }
    }
    // Cut graded gravel shoulders and asphalt roads. Each plot gets a level foundation.
    for(int j=0;j<=Grid;j++)for(int i=0;i<=Grid;i++){
        int Id=At(i,j);FVector P=GridPos(i,j);
        double H=Height[Id],Road=0;
        if(H>-300){
            for(const auto& Path:Roads){
                FVector V=Flat(Path.B-Path.A),D=Flat(P-Path.A);
                double Q=Cut((D|V)/FMath::Max(1.,V.SizeSquared()));
                double Dist=(D-Q*V).Size();
                Road=FMath::Max(Road,Smooth((610.-Dist)/350.));
            }
            if(Road>.01 && H>175)H=FMath::Lerp(H,double(Height[Id])*.55+.45*(Alt(P+FVector(380,0,0))+Alt(P-FVector(380,0,0))+Alt(P+FVector(0,380,0))+Alt(P-FVector(0,380,0)))*.25,Road);
            for(auto& Pad0:Pads){
                if(Pad0.W==0)continue;
                double D=FMath::Max(FMath::Abs(P.X-Pad0.P.X)-Pad0.W,FMath::Abs(P.Y-Pad0.P.Y)-Pad0.D);
                if(D>740)continue;
                H=FMath::Lerp(H,Pad0.P.Z,Smooth((740.-D)/680.));
                Road=FMath::Lerp(Road,.44,Smooth((470.-D)/490.));
            }
        }
        Height[Id]=H;
        Splat[Id]=FColor(0,0,255*Road,255);
    }
    for(int j=0;j<=Grid;j++)for(int i=0;i<=Grid;i++){
        int Id=At(i,j); FVector P=GridPos(i,j);double H=Height[Id];
        double Slope=FVector2D(Alt(P+FVector(200,0,0))-H,Alt(P+FVector(0,200,0))-H).Size()/200.;
        double Patch=Noise(P,5300)*.5+Noise(P,1321)*.27;
        double Cliff=Smooth((Slope-.225)*2.07+Patch+Smooth((H-6200.)/5300.));
        double Beach=Smooth((545-H+Patch*880)/370.)*(1.-Cliff*.82);
        double Shade=Cut(.73+Noise(P,9350)*.28+Patch*.26+Noise(P,435)*.073);
        Splat[Id].R=Beach*255;Splat[Id].G=Cliff*255;Splat[Id].A=Shade*255;
    }

    Sea();
    for(auto& Model:PickupModel)Model=CastArt::Pickup(int(&Model-PickupModel));
    for(auto& Plot:Pads)CreateStructure(Plot);
    for(int k=0;k<Places.Num();k++){
        FVector P=Places[k].P; P.Z=Alt(P);
        MakeRig(P,0,90.);
        if(k%2==0){FVector A=P+FVector(0,4280,0);A.Z=Alt(A);MakeRig(A,2,-90);}
        for(int side:{-1,1}){
            FVector A=P+FVector(-412,side*635,0);A.Z=Alt(A);SpawnItem(A,side==1?1+k%3:4);
        }
    }
    for(auto& Dock:Docks){
        FVector D=Dock.Key,F=Dock.Value;
        FVector A=D+F*1010; A.Z=0;
        for(int j=0;j<14&&Alt(A)>-41.;j++)A+=F*97.;
        MakeRig(A,1,F.Rotation().Yaw);
        SpawnItem(D,6);
    }
    Streets();
    Flora();
    Freighter();
    // Soft contact and long shadows keep distant cover grounded beyond the cascade range.
    for(const auto& W:Walls){
        if(W.Structure>=0&&!W.Floor&&W.Section!=0)continue;
        FVector B=W.Box.GetCenter(),E=W.Box.GetExtent();
        double Size=E.X<41.?285.:FMath::Max(E.X,E.Y)+165;
        double L=W.Floor?637.:FMath::Min(1090.,E.Z*2.7);
        FVector O=B-Head(-50.)*L*.5;
        for(int y=Spot(O.Y-Size-L*.5);y<=Spot(O.Y+Size+L*.5);y++)
        for(int x=Spot(O.X-Size-L*.5);x<=Spot(O.X+Size+L*.5);x++){
            FVector D=Flat(GridPos(x,y)-O);
            double K=FMath::Square((D|Head(-50))/(Size+L*.5))+FMath::Square((D|Head(40))/Size);
            Char[At(x,y)]=FMath::Min(double(Char[At(x,y)]),1.-.49*Smooth(1.-K));
        }
    }
    for(int y=0;y<Tiles;y++)for(int x=0;x<Tiles;x++)Surface(x,y);
    MapTexture();
    UE_LOG(LogTemp,Display,TEXT("BW island seed %d: %d plots, %d panels, %d vehicles, %d caches"),Seed,Pads.Num(),Walls.Num(),Rigs.Num(),Items.Num());
}

void FMatch::Surface(int TX,int TY)
{
    constexpr int L=Grid/Tiles;
    FGeo G;
    for(int j=0;j<=L;j++)for(int i=0;i<=L;i++){
        int X=TX*L+i,Y=TY*L+j,Id=At(X,Y);
        FVector P=GridPos(X,Y)+Zed(Height[Id]);
        FVector N(Alt(P.X-Step,P.Y)-Alt(P.X+Step,P.Y),Alt(P.X,P.Y-Step)-Alt(P.X,P.Y+Step),Step*2.);
        FColor C0=Splat[Id];C0.A*=Char[Id];
        int A=G.Vert(P,N.GetSafeNormal(),C0);
        if(i>0&&j>0){
            int B=A-L-2;
            if(FMath::Max(FMath::Max(G.P[A].Z,G.P[B].Z),FMath::Max(G.P[A-1].Z,G.P[B+1].Z))>=-250)
                G.I.Append({B,A,B+1,B,A-1,A});
        }
    }
    FProc*& M=Soil[TX+TY*Tiles].Ground;
    if(G.I.IsEmpty()){if(M)M->ClearAllMeshSections();return;}
    if(!M)M=Mesh(true);
    G.Build(M,Ground);
}
void FMatch::Sea()
{
    FGeo G;
    constexpr int L=Grid/2;
    // Subdivide the outer shelf geometrically to keep normals and derivatives
    // stable in the long sightlines from the transport.
    constexpr int Outer=14;
    auto Coord=[](int K){
        if(K<0)return -Half-400.*(FMath::Pow(1.72,-K)-1.);
        if(K>L)return Half+400.*(FMath::Pow(1.72,K-L)-1.);
        return double(K*Step*2-Half);
    };
    for(int j=-Outer;j<=L+Outer;j++)for(int i=-Outer;i<=L+Outer;i++){
        FVector P(Coord(i),Coord(j),0.);
        double Depth=-Alt(P);
        if(i<0||i>L||j<0||j>L)Depth=3900.;
        int A=G.Vert(P,FVector::UpVector,FColor::White,{Depth,0});
        if(i>-Outer&&j>-Outer){
            int B=A-L-2*Outer-2;
            if(FMath::Max(FMath::Max(G.UV[A].X,G.UV[B].X),FMath::Max(G.UV[A-1].X,G.UV[B+1].X))>-480.)
                G.I.Append({B,A,B+1,B,A-1,A});
        }
    }
    WaterMesh=Mesh(false);G.Build(WaterMesh,Water);
}
void FMatch::Crater(FVector P,double Rad)
{
    if(Alt(P)<-100 || P.Z-Alt(P)>Rad*.74)return;
    const int L=Grid/Tiles;
    int X0=Spot(P.X-Rad),X1=Spot(P.X+Rad),Y0=Spot(P.Y-Rad),Y1=Spot(P.Y+Rad);
    for(int j=Y0;j<=Y1;j++)for(int i=X0;i<=X1;i++){
        double r=Range(GridPos(i,j),P)/Rad;
        if(r>=1.)continue;
        int Id=At(i,j);
        Height[Id]+=Rad*(-.34*Smooth((.76-r)/.72)+.084*Smooth(1.-FMath::Abs(.76-r)*4.2));
        Char[Id]=FMath::Min(double(Char[Id]),.155+.845*r*r);
        Splat[Id].G=FMath::Max(int(Splat[Id].G),int((1-r)*304.>255?255.:(1-r)*304.));
        Splat[Id].B*=r;
    }
    for(int y=FMath::Max(0,(Y0-2)/L);y<=FMath::Min(Tiles-1,(Y1+2)/L);y++)
        for(int x=FMath::Max(0,(X0-2)/L);x<=FMath::Min(Tiles-1,(X1+2)/L);x++)Surface(x,y);
    for(auto& I:Items)if(I.Mesh && Range(I.P,P)<Rad+150){
        I.P.Z=SurfaceZ(I.P,I.P.Z+105); I.Mesh->SetWorldLocation(I.P);
    }
}
