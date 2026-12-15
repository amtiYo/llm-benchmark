#include "Match.h"

// MV Albatross, an anchored short-sea freighter. Hull sections run along Y,
// broadside to the northern coast. Keep the lanes along both bulwarks clear.
void FMatch::Freighter()
{
    using V=FVector;
    V P(61100,13900,0);
    double Shortest=1.e10;
    for(int k=0;k<110;k++){
        V T(R(45800,60400),R(-19500,21300),0.);
        double Score=T.X+.27*FMath::Abs(T.Y-10100);
        for(int dx:{-1,0,1})for(int dy=-2;dy<=2;dy++){
            if(Alt(T+V(dx*1730,dy*2170,0))>-205)Score+=51000.;
        }
        for(auto& Rig:Rigs)if(Range(Rig.P,T)<5900.)Score+=57000.;
        if(Score<Shortest){Shortest=Score;P=T;}
    }
    Ship=P;
    Places.Add({TEXT("ALBATROSS"),P+Zed(372.),10});
    FGeo G;
    FColor Hull=C(0x24414b,182),Plate=C(0x40585c,189),Deck=C(0x576261,198),White=C(0xd2ccb4,209),
           Safety=C(0xeba136,172),Boot=C(0x983f2e,198),Steel=C(0x42484a,122),Dark=C(0x172025,173),Glass=C(0x173844,87);
    auto Solid=[&](V A,V B){AddWall({FBox(P+A,P+B),-1,0,50000});};
    constexpr double H=372;
    const V Sections[]={{625,-3920,0},{799,-3580,0},{819,-3180,0},{819,2640,0},{761,3070,0},{560,3550,0},{263,3980,0},{25,4200,0}};
    for(int j=0;j<7;j++){
        V A=Sections[j],B=Sections[j+1];
        double W=(A.X+B.X)*.5;
        Solid({-W,A.Y,-360},{W,B.Y,H});
        V L(-1,1,1);
        G.Quad(A*L+Zed(H),A+Zed(H),B+Zed(H),B*L+Zed(H),Deck);
        for(int d:{-1,1}){
            V X=A*V(d,1,1),Y=B*V(d,1,1);
            if(d<0)Swap(X,Y);
            G.Quad(X-Zed(310),Y-Zed(310),Y+Zed(88),X+Zed(88),Boot);
            G.Quad(X+Zed(88),Y+Zed(88),Y+Zed(H),X+Zed(H),Hull);
            G.Beam(X+Zed(94),Y+Zed(94),8,12,Dark);
            G.Beam(X+Zed(H),Y+Zed(H),17,19,Plate);
            G.Beam(X+Zed(334),Y+Zed(334),7,8,White);
        }
    }
    for(int end:{0,7}){
        V Q=Sections[end];
        G.Box(V(0,Q.Y,200),V(Q.X*2,19,H-1),Hull);
        G.Box(V(0,Q.Y,-42),V(Q.X*2,20,260),Boot);
    }
    for(int side:{-1,1}){
        for(int j=-16;j<=14;j++){
            double Y=j*209.;
            if(FMath::Abs(Y+415)<171)continue;
            double X=side*(FMath::Abs(Y)>2990?772.:809.);
            G.Tube({X,Y,372},{X,Y,468},4,Plate,6);
            if(j==14||j==-3)continue;
            for(double Level:{422.,468.})G.Beam({X,Y,Level},{X,Y+209,Level},5,5,Level>447?White:Plate);
        }
        for(int d:{-1,1}){
            V Foot(843*side,-415+43*d,-98);
            G.Tube(Foot,Foot+Zed(587),5,Safety,7);
            G.Beam(Foot+Zed(587),Foot+V(-71*side,0,587),9,9,Safety);
        }
        for(int j=0;j<16;j++)G.Beam({843.*side,-458.,-83.+j*31},{843.*side,-372.,-83.+j*31},9,9,Safety);
        G.Box(V(821*side,-415,237),V(6,184,235),Dark);
        for(int j=-12;j<=12;j++){
            G.Box(V(720*side,j*250,H+1),V(14,167,2),Safety);
            G.Box(V(820*side,j*250,216),V(6,3,242),Plate);
            if(j%3==0)G.Tube(V(820*side,j*250,81),V(823*side,j*250,283),24,Dark,8);
        }
        for(int j:{-1470,710,2730}){
            V C0(651*side,j,H);
            G.Box(C0+Zed(11),V(85,154,22),Steel);
            for(double D:{-36.,36.})G.Tube(C0+V(0,D,11),C0+V(0,D,83),16,Dark,9,24);
        }
    }
    // Raised aft bridge and signal yard.
    G.Box({0,-2640,762},{1054,1060,780},White);
    Solid({-527,-3170,H},{527,-2110,1152});
    for(int floor=0;floor<3;floor++){
        double Z=511+floor*246;
        for(int j=-4;j<=4;j++){
            G.Box(V(j*110,-2106,Z),{71,12,80},Plate);
            G.Box(V(j*110,-2098,Z),{56,8,68},Glass);
            for(int d:{-1,1}){
                G.Box(V(532*d,-2640+j*110,Z),{12,68,85},Dark);
                G.Box(V(539*d,-2640+j*110,Z),{9,57,72},Glass);
            }
        }
        G.Box(V(0,-2640,Z+98),{1100,1100,17},Plate);
    }
    G.Box({0,-2220,1182},{1480,761,61},White);
    G.Box({0,-2220,1302},{1200,599,214},Hull);
    for(int j=-5;j<=5;j++)G.Box(V(j*105,-1910,1330),{92,35,135},Glass,FRotator(-9,0,0));
    G.Box({0,-2220,1438},{1320,696,48},White);
    G.Box({0,-2220,1467},{1342,725,14},Boot);
    Solid({-660,-2560,1152},{660,-1870,1473});
    G.Box({0,-3020,1330},{421,350,490},Boot);
    G.Box({0,-3020,1410},{432,359,97},White);
    G.Box({0,-3020,1560},{436,370,142},Dark);
    for(int k:{-1,1})G.Tube(V(111*k,-3020,1580),V(111*k,-3020,1710),78,Dark,11);
    G.Tube({0,-2220,1467},{0,-2220,2216},27,White,10,10);
    G.Box({0,-2220,1907},{656,18,18},White);
    G.Beam({-336,-2220,1472},{0,-2220,1904},13,13,White);
    G.Beam({336,-2220,1472},{0,-2220,1904},13,13,White);
    G.Ball({0,-2220,2224},{23,23,23},C(0xff3d17,0));
    G.Ball({-348,-2220,1550},{104,104,121},White,11,7);
    G.Tube({0,3560,H},{0,3560,1500},31,White,8,12);
    G.Beam({0,-2220,2210},{0,3560,1490},4,4,Steel);
    G.Box({0,3560,1380},{484,14,15},White);
    // Folding yellow gantry with a suspended hook.
    for(int d:{-1,1}){
        V B(d*578,1450,H),A=B+Zed(928);
        G.Box(B+Zed(438),{90,91,876},Safety);
        G.Beam(B+V(0,-315,0),A,37,42,Safety);
        G.Beam(B+V(0,315,0),A,37,42,Safety);
        Solid(B-V(63,80,0),A+V(63,80,0));
        G.Box(A,{121,251,117},Boot);
    }
    G.Box({0,1450,1282},{1231,148,121},Safety);
    G.Box({198,1450,1230},{135,206,113},Steel);
    for(int d:{-1,1})G.Beam(V(198,1450+d*68,1217),{198,1450,934},8,8,Dark);
    G.Box({198,1450,893},{77,63,82},Safety);
    auto* MeshAtShip=Mesh();G.Build(MeshAtShip,Alloy);
    MeshAtShip->SetWorldLocation(P);
    for(int x:{-1,1})for(int y:{-1270,345,2180}){
        V Q=P+V(342*x,y,H);
        CreateStructure({Q,123,305,HarborArt::Container,90.});
    }
    for(int y:{-1680,1010,2620})CreateStructure({P+V(y==1010?205:-171,y,H),84,62,HarborArt::Crates,0.});
    for(int k=0;k<6;k++)SpawnItem(P+V(k%2?-40:60,-1740+k*843,H+2),k+1);
    MakeRig(P+V(-1200,250,0),1,90.);
}
