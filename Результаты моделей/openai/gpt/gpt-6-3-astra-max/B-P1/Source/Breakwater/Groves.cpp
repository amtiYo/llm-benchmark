#include "Match.h"
#include "StaticMeshAttributes.h"
#include "Engine/StaticMesh.h"
#include "MeshDescription.h"

void FMatch::Scatter(FGeo& Shape,UMaterialInterface* Material,const TArray<FTransform>& Instances,float Cull,bool Shadow)
{
    if(Instances.IsEmpty()||Shape.I.IsEmpty())return;
    FMeshDescription M;
    FStaticMeshAttributes Attr(M);Attr.Register();
    auto Pos=Attr.GetVertexPositions();auto Normal=Attr.GetVertexInstanceNormals();
    auto Tan=Attr.GetVertexInstanceTangents();auto Bin=Attr.GetVertexInstanceBinormalSigns();
    auto Tex=Attr.GetVertexInstanceUVs();Tex.SetNumChannels(1);
    auto Tint=Attr.GetVertexInstanceColors();
    FPolygonGroupID Group=M.CreatePolygonGroup();
    const FName Slot(TEXT("Grove"));
    Attr.GetPolygonGroupMaterialSlotNames()[Group]=Slot;
    TArray<FVertexInstanceID> IDs;
    for(int i=0;i<Shape.P.Num();i++){
        auto V=M.CreateVertex();Pos[V]=FVector3f(Shape.P[i]);
        auto U=M.CreateVertexInstance(V);IDs.Add(U);
        Normal[U]=FVector3f(Shape.N[i]);Tan[U]=FVector3f(Shape.T[i].TangentX);Bin[U]=1;
        Tex.Set(U,0,FVector2f(Shape.UV[i]));
        auto K=Shape.Colors[i];Tint[U]=FVector4f(K.R/255.f,K.G/255.f,K.B/255.f,K.A/255.f);
    }
    for(int j=0;j<Shape.I.Num();j+=3){
        FVertexInstanceID Tr[]={IDs[Shape.I[j]],IDs[Shape.I[j+1]],IDs[Shape.I[j+2]]};
        M.CreateTriangle(Group,Tr);
    }
    UStaticMesh* Asset=NewObject<UStaticMesh>(Owner);
    // Cooked runtime meshes resolve sections by slot name and need explicit
    // texel density. The editor can infer these values during a full build.
    FStaticMaterial SurfaceMaterial(Material,Slot);
    SurfaceMaterial.UVChannelData=FMeshUVChannelInfo(340.f);
    Asset->GetStaticMaterials().Add(SurfaceMaterial);
    UStaticMesh::FBuildMeshDescriptionsParams Opt;
    Opt.bFastBuild=true;Opt.bMarkPackageDirty=false;Opt.bCommitMeshDescription=false;
    Asset->BuildFromMeshDescriptions({&M},Opt);
    auto* Set=Comp<UInstancedStaticMeshComponent>();
    Set->SetStaticMesh(Asset);Set->SetMaterial(0,Material);
    Set->SetCanEverAffectNavigation(false); Set->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Set->SetCastShadow(Shadow);
    if(Cull>0)Set->SetCullDistances(Cull*.75,Cull);
    Set->AddInstances(Instances,false,false,false);Set->RegisterComponent();
}

static void Spray(FGeo& G,int Atlas,FVector Base,FVector Tip,FVector Side,FColor Shade)
{
    double U=.5*(Atlas%2)+.003,V=.5*(Atlas/2)+.003;
    FVector N=((Tip-Base).GetSafeNormal()*.22+FVector::UpVector).GetSafeNormal();
    FColor Dark=Shade;Dark.R*=.49;Dark.G*=.48;Dark.B*=.47;
    int J=G.Vert(Base-Side,N,Dark,{U,V+.494});
    G.Vert(Base+Side,N,Dark,{U+.494,V+.494});
    G.Vert(Tip+Side,N,Shade,{U+.494,V});
    G.Vert(Tip-Side,N,Shade,{U,V});
    G.I.Append({J,J+2,J+1,J,J+3,J+2});
}

void FMatch::Flora()
{
    // Stone pine, Italian cypress, olive, date palm, lentisk, grasses and basalt.
    TArray<FTransform> Local[9];
    const FVector2D Offset(R(11,236),R(11,236));
    for(int trial=0;trial<148000;trial++){
        FVector P(R(-Half,Half),R(-Half,Half),0); P.Z=Alt(P);
        if(P.Z<-118)continue;
        int Id=At(Spot(P.X),Spot(P.Y));FColor K=Splat[Id];
        if(K.B>31||(P.Z<10&&trial>14600))continue;
        double A=FMath::PerlinNoise2D(Offset+FVector2D(P.X,P.Y)/6900.);
        double B=FMath::PerlinNoise2D(Offset+FVector2D(P.X,P.Y)/1470.);
        int Kind=-1;
        if(trial<14600){
            if(K.G>171 || (P.Z<105 && R()<.52) || (P.Z>500 && A<-.18 && R()<.062)){if(R()<.51)continue;Kind=R()>.48?6:7;}
            else if(P.Z<80)continue;
            else if(K.R>90)Kind=R()<.53?3:4;
            else if(A+B*.45>-.15)Kind=R()<.31?2:(A>.20?0:1);
            else if(R()<.25)Kind=2;
        }else if(trial<26000){
            if(P.Z>90 && K.G<165 && B>-.42)Kind=4;
            else if(P.Z>0)Kind=8;
        }else if(P.Z>222 && K.R<156 && K.G<102 && A*.6+B>-.52)Kind=5;
        if(Kind<0)continue;
        if(Kind!=5){
            bool Clear=false;
            for(auto& Rig:Rigs)if(Range(Rig.P,P)<(Rig.Type==2?831:416)){Clear=true;break;}
            if(Clear||Blocked(P,56,223))continue;
        }
        if(Kind<=5){
            bool InYard=false;
            for(auto& L:Landings)if(Range(P,L)<(Kind==5?1880.:3650.)){InYard=true;break;}
            if(InYard&&R()<.80)continue;
        }
        double S=R(.66,1.53),Yaw=R(0,360);
        FVector Scale(S);
        if(Kind==5)Scale=FVector(R(.74,1.37),R(.74,1.37),R(.46,1.4));
        if(Kind>=6){
            Scale*=Kind==8?.19:(K.G>165||P.Z<10?R(.86,2.3):.74);
            Scale.Y*=R(.69,1.16);Scale.Z*=R(.54,1.19);
        }
        Local[Kind].Emplace(FRotator(0,Yaw,0),P,Scale);
        if(Kind<=3 || (Kind>=6&&Kind<8)){
            double Rad=Kind<=3?S*16:Scale.X*128.;
            FVector E(Rad,Kind<=3?Rad:Scale.Y*124.,Kind<=3?360*S:Scale.Z*107);
            AddWall({FBox(P-E*FVector(1,1,.24),P+E),-1,0,50000});
        }
    }
    auto* Bark=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Coast/Cork.Cork"));
    Owner->Bank.Add(Bark);
    for(int k=0;k<9;k++){
        FGeo Trunk,Branches;
        FColor Wood=C(0x584636);
        if(k==0||k==2){
            bool Tall=k==0;
            double H=Tall?725.:286.;
            FVector Joint=Zed(H*.58)+FVector(14,8,0);
            Trunk.Tube(Zed(-62),Joint,Tall?32:24,Wood,8,Tall?18:13);
            for(int j=0;j<7;j++){
                double A=j*137.5;
                FVector D=Head(A);
                FVector End=Zed(H*R(.79,1.1))+D*(Tall?R(80,270):R(53,165));
                Trunk.Tube(Joint-Zed(12),End,Tall?15:11,Wood,5,4);
                for(int q=0;q<5;q++){
                    FVector Dir=Head(A+q*72);
                    FVector Top=End+Dir*(Tall?214:120)+Zed(Tall?R(121,225):R(92,185));
                    FColor Hue=Tall?(q%2?C(0x526132):C(0x68743c)):(q%2?C(0x748346):C(0x8e984e));
                    Spray(Branches,Tall?1:0,End-Dir*40-Zed(54),Top,(Dir^FVector::UpVector)*(Tall?181:124),Hue);
                }
            }
        }else if(k==1){
            Trunk.Tube(Zed(-48),Zed(818),21,Wood,6,6);
            for(int j=0;j<25;j++){
                double H=j/25.,A=j*137.5;
                double W=43+98*FMath::Sin((H*.86+.17)*UE_PI);
                Spray(Branches,1,Zed(H*810+62),Head(A)*W+Zed(H*810+R(220,360)),Head(A+90)*W,C(j%3==0?0x5d6e33:0x455b35));
            }
        }else if(k==3){
            FVector Crown(129,0,710),Bend(13,0,320);
            Trunk.Tube(Zed(-38),Bend,26,Wood,8,16);
            Trunk.Tube(Bend,Crown,17,C(0x826348),8,22);
            Trunk.Ball(Crown,FVector(37,34,52),Wood,7,5);
            for(int j=0;j<19;j++){
                FVector D=Head(137.5*j);
                double Q=R(-.68,.78);
                FVector BendPoint=Crown+D*169+Zed(74+Q*128);
                FVector Tip=BendPoint+D*(128-Q*70)+Zed(-155+Q*127);
                FVector Side=(D^FVector::UpVector)*72;
                Trunk.Tube(Crown,BendPoint,4,C(0x8b742c),4,2);
                Spray(Branches,3,Crown-D*12,BendPoint+D*16,Side*.69,C(0x889337));
                Spray(Branches,3,BendPoint-D*64,Tip,Side,Q<-.4?C(0xad852d):C(0x66752d));
            }
        }else if(k==4){
            for(int j=0;j<10;j++){
                double A=137.5*j;
                Spray(Branches,0,Zed(-21),Head(A)*R(32,109)+Zed(R(65,118)),Head(A+90)*89,j%2?C(0x889438):C(0x656e2a));
            }
        }else if(k==5){
            for(int j=0;j<7;j++){
                double A=137.5*j;FVector P=Head(A)*R(0,65);
                Spray(Branches,2,P-Zed(19),P+Zed(R(29,66)),Head(A+49.*j)*66,j%2?C(0xb2a24b):C(0x9ca74e));
            }
        }else{
            Trunk.Ball(Zed(-14),{153,124,141},C(0x908982),9,6);
            for(auto& P:Trunk.P){
                P*=1.+.39*FMath::PerlinNoise3D(P*.014+FVector(k*14.2));
                P.Z=FMath::Max(-113.,P.Z-17.);
                P.Y=FMath::Clamp(P.Y,-101.-.18*P.Z,100.+.1*P.X);
                P.X=FMath::Clamp(P.X,-129.+.35*P.Z,128.-.31*P.Z);
                P.Z=FMath::Min(P.Z,103.-P.X*.24+P.Y*.14);
                P.X+=P.Z*.39;
            }
        }
        Scatter(Trunk,k<6?Bark:Rock,Local[k],k==8?10500:0,k!=8);
        Scatter(Branches,Leaf,Local[k],k==5?7300:(k==4?22700:0),k!=5);
    }
}

void FMatch::MapTexture()
{
    // North is +X. Generate shaded relief and bathymetry from the actual match height field.
    Owner->Chart=UTexture2D::CreateTransient(Grid,Grid,PF_B8G8R8A8);
    auto& Bulk=Owner->Chart->GetPlatformData()->Mips[0].BulkData;
    FColor* Ptr=(FColor*)Bulk.Lock(LOCK_READ_WRITE);
    for(int j=0;j<Grid;j++)for(int i=0;i<Grid;i++){
        int Id=At(Grid-1-j,i);double H=Height[Id]; auto K=Splat[Id];
        double Shade=FMath::Clamp(.80+(Height[Id+1]-Height[Id+Grid+1])*.003,.4,1.33);
        FColor A=H<0?(H>-270?C(0x287789):H>-1150?C(0x19566a):C(0x133b50)):
                 H<288?C(0xd0b78a):H<3200?C(0x638976):H<6200?C(0x557268):C(0x927c63);
        FVector Vessel=GridPos(Grid-1-j,i)-Ship;
        if(FMath::Abs(Vessel.X)<805&&FMath::Abs(Vessel.Y)<3950){A=C(0xb9c8b7);Shade=1.;}
        if(H>0&&FMath::Fmod(H,815.)<61)Shade*=.7;
        if(K.B>42&&H>0)A=K.B>138?C(0xfde5af):C(0xbfb5ac);
        auto Byte=[&](uint8 U){return uint8(FMath::Min(255.,U*Shade));};
        Ptr[i+j*Grid]=FColor(Byte(A.R),Byte(A.G),Byte(A.B));
    }
    Bulk.Unlock(); Owner->Chart->SRGB=true;Owner->Chart->NeverStream=true;Owner->Chart->UpdateResource();
}
