#include "Match.h"

void FMatch::Streets()
{
    using V=FVector;
    const auto Marking=C(0xd0c8b3),Caution=C(0xd39935),Cable=C(0x191c1e,172),Metal=C(0x566268,157),Zinc=C(0x9ea5a0,196);
    FRandomStream Street(Seed^0x7d389);
    // Markings follow the same triangles as the road bed. Short segments
    // avoid floating on the rolling approaches to the outlying villages.
    for(int k=0;k<10;k++){
        V Origin=Places[k].P;
        bool Port=k%3==0,Market=k==2||k==4||k==8;
        FGeo G;
        auto GroundAt=[&](double X,double Y,double Bias=2.2){
            V P=Origin+V(X,Y,0);P.Z=Alt(P)+Bias;
            return P;
        };
        auto Paint=[&](double X,double Y,double W,double L,FColor Color){
            V A=GroundAt(X-W,Y-L),B=GroundAt(X+W,Y-L),D=GroundAt(X+W,Y+L),E=GroundAt(X-W,Y+L);
            if(A.Z>60&&FMath::Abs(A.Z-D.Z)<19)G.Quad(A,B,D,E,Color);
        };
        for(int j=-13;j<=13;j++){
            if(j==0||j==4||j==-4)continue;
            double Y=j*294;
            Paint(0,Y,6,Street.FRandRange(38,95),k==7?Caution:Marking);
            for(int d:{-1,1}){
                if(Street.FRand()<.24)continue;
                Paint(d*294.,Y,5,109,Marking);
            }
        }
        if(!Port)for(int j=-4;j<=4;j++)for(int s:{-1,1})Paint(j*61.,s*1123.,16,103,Marking);
        if(k%2==0){
            constexpr double Y=4280;
            bool PadHere=true;
            for(int j=0;j<12;j++)if(FMath::Abs(GroundAt(510*FMath::Cos(j*.52),Y+510*FMath::Sin(j*.52)).Z-GroundAt(0,Y).Z)>66)PadHere=false;
            if(PadHere){
                auto Ring=[&](double Angle,double Size){return GroundAt(FMath::Cos(Angle)*Size,Y+FMath::Sin(Angle)*Size,4.);};
                for(int j=0;j<64;j++){
                    double A=UE_TWO_PI*j/64.,B=UE_TWO_PI*(j+1)/64.;
                    G.Quad(Ring(A,431),Ring(A,455),Ring(B,455),Ring(B,431),Caution);
                }
                for(int d:{-1,1})for(int y=-2;y<=2;y++)Paint(d*146,Y+89*y,31,44,Marking);
                Paint(0,Y,123,29,Marking);
            }
        }
        FColor Colors[]={C(0xe0bb71),C(0xcb4834),C(0x47968f),C(0xeee3d2)};
        const double Side=k%2?-1.:1.;
        V Last(0);
        for(int n=-1;n<=1;n++){
            V Foot=GroundAt(546*Side,2640*n+563,0);
            if(Foot.Z<120||Blocked(Foot,21,718))continue;
            V Top=Foot+Zed(761);
            G.Tube(Foot-Zed(37),Top,13,Port?Metal:C(0x725441),8,9);
            G.Tube(Foot,Foot+Zed(79),18,Zinc,8);
            for(int h:{87,113})G.Tube(Foot+Zed(h),Foot+Zed(h+13),15,h==87?Caution:Cable,7);
            G.Box(Top-Zed(48),V(182,14,12),Metal);
            G.Beam(Top-Zed(129),Top+V(-Side*198.,0,-66),7,8,Metal);
            G.Beam(Top-Zed(201),Top+V(-Side*83.,0,-103),5,6,Metal);
            G.Box(Top+V(-Side*206.,0,-66),{71,32,14},Metal);
            G.Box(Top+V(-Side*206.,0,-75),{66,30,6},C(0xfde5b4,43));
            for(int d:{-1,1}){
                V End=Top+V(71*d,0,-18);
                G.Tube(End-Zed(31),End,5,Zinc,6);
                for(int i=1;i<=3;i++)G.Tube(End-Zed(i*7),End-Zed(i*7-4),9,Cable,6);
                if(!Last.IsZero()){
                    V A=Last+V(71*d,0,-18);
                    V Old=A;
                    for(int i=1;i<=14;i++){
                        double T=i/14.;
                        V Q=FMath::Lerp(A,End,T)-Zed(471*T*(1.-T));
                        G.Beam(Old,Q,1.97,1.97,Cable);Old=Q;
                    }
                }
            }
            if(Market){
                V Other=GroundAt(-Side*550,2640*n+563,623);
                G.Tube(Other-Zed(667),Other,9,C(0x644733),8);
                V A=Top-Zed(173),Old=A;
                for(int i=1;i<=25;i++){
                    double T=i/25.;
                    V Q=FMath::Lerp(A,Other,T)-Zed(381*T*(1.-T));
                    G.Beam(Old,Q,1.99,1.99,Cable);
                    G.Tri(Old,FMath::Lerp(Old,Q,.91),(Q+Old)*.5+V(-19,14,-49),Colors[(i+n+2)%4]);
                    Old=Q;
                }
            }
            Last=Top;
        }
        // Low retaining walls terminate the industrial courts without sealing off the street.
        if(Port){
            for(int x:{-1,1})for(int y:{-1,1}){
                V A=GroundAt(x*3180,y*574,0);
                if(A.Z<231||Blocked(A,211,144))continue;
                CreateStructure({A,45,220,HarborArt::Barrier,x>0?0.:180.});
            }
        }
        // Whitewashed roadside bollards, each with a small amber reflector.
        for(int s:{-1,1})for(int n:{-1,1}){
            V P=GroundAt(415*s,n*3190,0.);
            G.Tube(P-Zed(12),P+Zed(81),8,Marking,6);
            G.Box(P+Zed(76),V(23,18,31),Cable);
            G.Box(P+Zed(76),V(15,21,12),Caution);
        }
        auto* Layer=Mesh();
        G.Build(Layer,Alloy);
        Layer->SetCullDistance(27700);
    }

    // Pick exposed, separated hilltops. A downed tower stops its rotor too.
    TArray<V> Tops;
    for(int n=0;n<3;n++){
        V BestP(0);double Grade=-1.e6;
        for(int trial=0;trial<150;trial++){
            V Q(Street.FRandRange(-24500,28000),Street.FRandRange(-26700,32100),0);
            Q.Z=Alt(Q);
            if(Q.Z<2240||Splat[At(Spot(Q.X),Spot(Q.Y))].B>19||Blocked(Q,460,4700))continue;
            double Score=Q.Z;
            for(auto& Site:Places)if(Range(Site.P,Q)<6610)Score-=28000;
            for(auto A:Tops)if(Range(A,Q)<7520)Score-=28000;
            if(Score>Grade){Grade=Score;BestP=Q;}
        }
        if(Grade<0)continue;
        Tops.Add(BestP);
        auto Ivory=C(0xd8dbd4,216),Red=C(0xdb5035,154);
        FGeo Mast;
        Mast.Tube(Zed(-337),Zed(53),308,C(0x686865),15);
        Mast.Tube(Zed(50),Zed(4890),213,Ivory,15,109);
        Mast.Tube(Zed(36),Zed(313),219,C(0x2a575e),15,208);
        Mast.Tube(Zed(270),Zed(302),215,Caution,15);
        Mast.Box(V(-75,0,4950),V(712,346,322),Ivory);
        Mast.Box(V(-375,0,4970),V(129,359,209),Metal);
        Mast.Tube(Zed(5110),Zed(5170),18,Cable,7);
        Mast.Ball(Zed(5184),V(14,14,31),C(0xff4630,0));
        auto* BaseMesh=Mesh();
        Mast.Build(BaseMesh,Alloy);
        BaseMesh->SetWorldLocationAndRotation(BestP,FRotator(0,-54.,0));
        int Id=Buildings.Add({BaseMesh,Walls.Num(),1,HarborArt::Mast});
        AddWall({FBox(BestP-V(170,170,235),BestP+V(170,170,5100)),Id,0,640});
        FGeo Fan;
        Fan.Tube(V(-131,0,0),V(118,0,0),171,Ivory,12,105);
        Fan.Ball(V(121,0,0),V(71,106,106),Ivory);
        for(int j=0;j<3;j++){
            FRotator R0(0,0,120.*j);
            auto P=[&](double X,double Y,double Z){return R0.RotateVector(V(X,Y,Z));};
            Fan.Tube(P(0,0,0),P(0,0,450),74,Ivory,7,92);
            Fan.Quad(P(0,-91,370),P(75,-37,2220),P(-9,69,2220),P(-45,225,370),Ivory);
            Fan.Quad(P(75,-37,2220),P(91,-52,2450),P(14,32,2450),P(-9,69,2220),Red);
            Fan.Quad(P(91,-52,2450),P(140,-85,2715),P(81,-34,2715),P(14,32,2450),Ivory);
        }
        auto* Rotor=Mesh(true,BaseMesh);Fan.Build(Rotor,Alloy);
        Rotor->SetRelativeLocation({401,0,4960});
        Windmills.Emplace(Walls.Num()-1,Rotor);
    }
}
