// Kestrel-07 lift aircraft. The rear frame is built around the vista. Outside
// surfaces continue to the cockpit so the transport reads in silhouette below.
static void AircraftSkin(FGeo& G)
{
    const FColor Hull=C(0x454e53,178), Low=C(0x353e44,183), Mid=C(0x5c6468,161);
    struct FFrame { double X,Y,Bottom,Top; };
    const FFrame Frames[]={
        {-1418,32,-71,-22},{-1380,117,-141,8},{-1243,189,-182,54},
        {-1118,238,-220,129},{-934,248,-228,142},{-112,248,-228,142},
        {167,235,-205,114},{332,225,-184,96}
    };
    auto Points=[](const FFrame& F,int K)
    {
        double X=F.X,Y=F.Y,H=F.Top,L=F.Bottom,Z=(H+L)*.5;
        switch(K)
        {
            case 0: return V(X,Y,Z-65);
            case 1: return V(X,Y,Z+49);
            case 2: return V(X,.79*Y,H-16);
            case 3: return V(X,.43*Y,H);
            case 4: return V(X,-.43*Y,H);
            case 5: return V(X,-.79*Y,H-16);
            case 6: return V(X,-Y,Z+49);
            case 7: return V(X,-Y,Z-65);
            case 8: return V(X,-.7*Y,L);
            default:return V(X,.7*Y,L);
        }
    };
    for(int K=0;K<10;++K)
    {
        int J=(K+1)%10;
        V A=Points(Frames[0],K),B=Points(Frames[0],J);
        G.Tri({-1432,0,-46},B,A,Low);
        for(int I=1;I<8;++I)
        {
            V D=Points(Frames[I],J), E=Points(Frames[I],K);
            bool bRearSill=I==7 && (K>=7);
            FColor Body=K>=7?Low:(K==3?Mid:Hull);
            if(I==3 && (K==1 || K==2 || K==4 || K==5)) Body=C(0x1e333b,90);
            if(!bRearSill) G.Quad(A,B,D,E,Body);
            A=E;B=D;
        }
    }
    for(double S:{-1.,1.})
    {
        // Wing box, trailing edge panels and high bypass nacelles.
        V Root(-654,159*S,93),Tip(-356,1440*S,130);
        G.Beam(Root,Tip,307,56,Hull);
        G.Beam(Root+EX*158.,Tip+EX*158.,69,32,Low);
        G.Beam(Root-EX*155.,Tip-EX*155.,62,39,Mid);
        G.Beam(Tip-EY*(S*32.),Tip,366,57.5,Hot);
        G.Beam(Tip,Tip+V(22,24*S,111),93,15,Low);
        G.Ball(Tip+V(-71,51*S,0),V(14),S>0?Cyan:Amber);
        for(double Span:{464.,930.})
        {
            V P(-657+Span*.21,Span*S,-21);
            G.Box(P+V(7,0,96),{165,34,136},Low);
            G.Tube(P-EX*170.,P+EX*113.,82,Hull,18,70);
            G.Tube(P+EX*113.,P+EX*159.,61,Titanium,18,49);
            G.Tube(P+EX*159.,P+EX*164.,47,Black,18);
            G.Tube(P+EX*164.,P+EX*190.,21,Tarnish,12,8);
            G.Tube(P-EX*171.,P-EX*128.,84,Mid,18,82);
            G.Tube(P-EX*173.,P-EX*171.,73,Black,18);
            G.Tube(P-EX*196.,P-EX*173.,9,Iron,10,26);
        }
        // Twin tail booms clear the drop path.
        V Base(-235,271*S,26),End(729,274*S,126);
        G.Tube(Base,End,65,Hull,10,33);
        G.Beam(End-EX*44.,End+V(98,0,336),31,170,Hull);
        G.Beam(End+V(94,0,312),End+V(114,0,355),32,174,Hot);
        G.Beam(End+EZ*37.,End+V(58,388*S,112),165,32,Low);
        G.Ball(End+V(111,0,369),V(7),S>0?Cyan:Amber);
        G.Box(V(-562,247*S,-56),{718,6,69},Low);
        for(int K=0;K<10;++K)
        {
            V P(-884+72*K,250*S,-48);
            G.Tube(P,P+V(0,S*3.,0),23,Mid,12);
            G.Tube(P+V(0,S*3.,0),P+V(0,S*4.,0),18,C(0x1c3037,109),12);
        }
        Ink(G,V(-452,249*S,-174),EX*S,EZ,58,"BW-07",Bone);
        G.Beam(V(-804,216*S,-169),V(-112,216*S,-169),78,94,Low);
    }
    G.Tube({-977,0,126},{-782,0,147},28,Hull,12);
    G.Ball({-880,0,161},{10,10,8},Amber);
}

static void Ramp(FGeo& G)
{
    const FColor Base=C(0x30383c,157), Deck=C(0x454b4d,170), Tread=C(0x767670,137);
    const FColor Safety=C(0xe4aa37), Line=C(0xdbc890);
    G.Box({-547,0,-173},{1188,418,21},Base);
    // Door ramp, lip, non-skid pads and wheel guides.
    FGeo D;
    D.Box({82,0,-10},{180,411,19},Base);
    for(double S:{-1.,1.})
    {
        for(int J=0;J<3;++J)
        {
            double Y=S*(J*56.+28.);
            D.Box(V(80,Y,-.25),{168,54,1.3},J==2?Deck:C(0x3e4547,169));
            for(int K=0;K<9;++K)
            {
                double X=12.+17.*K;
                D.Box(V(X,Y,.42),{.82,50,.22},Shade(Deck,.57));
                D.Box(V(X+.61,Y,.56),{.67,50,.29},Shade(Deck,1.43));
                D.Box(V(X+5.,Y+S*19.,.41),{6.,3.,.31},Rubber);
            }
        }
        for(double Y:{54.,112.,154.})
        {
            D.Box(V(78,Y*S,.9),{176,6.8,1.63},Tread);
            for(int K=0;K<12;++K)
            {
                double X=4.+13.7*K;
                D.Box(V(X,Y*S,1.76),{8.,3.7,.41},Black);
            }
        }
        D.Box(V(76,S*141,1.45),{167,5,.9},Safety);
        D.Box(V(78,S*180,2.4),{174,31.,6.5},Base);
        D.Box(V(78,S*180,5.7),{174,9.,1.2},Black);
        for(int K=0;K<13;++K)
        {
            V P(2+K*13,S*180.,6.3);
            D.Tube(P-EY*6.,P+EY*6.,3.15,Titanium,8);
        }
        D.Box(V(87,S*80.,2.),{142,5.4,.74},Line);
        for(int K=0;K<3;++K)
        {
            V A(52+K*34,0,1.95);
            D.Beam(A,A+V(-14.,S*31.,0),6.,.41,Line);
        }
        for(double Y:{33.,97.,149.})
        {
            D.Tube(V(131,S*Y,1.1),V(131,S*Y,2.3),7.3,Black,12);
            Bezel(D,V(131,S*Y,2.22),V(131,S*Y,2.86),6.2,4.7,Titanium,12);
            D.Box(V(131,S*Y,2.88),{2.8,8.5,1.35},Tarnish);
        }
    }
    D.Box({162,0,3.8},{14.,401.,4.7},Black);
    D.Box({171,0,3.7},{3.8,398.,6.5},Titanium);
    for(int J=-12;J<=12;++J)
        Stripe(D,V(162,15.4*J,6.24),EY,EX,8.4,13.4,J<0?8.:-8.,Safety);
    G.Append(D,FTransform(R(-6.3,0,0),V(46.,0,-163.2)));
    for(double S:{-1.,1.})
    {
        G.Box(V(-546,S*80.,-161.95),{1180,5.2,.72},Line);
        for(int K=0;K<13;++K)
        {
            G.Box(V(-1019+87*K,S*36.,-162.),{2.,70,.4},Deck);
            G.Box(V(-1019+87*K,S*119.,-162.),{2.,77,.4},Deck);
        }
    }
}

static void Hold(FGeo& G)
{
    const FColor Liner=C(0x42494a), Seat=C(0x8a3825), Structural=C(0x4c585c,168);
    G.Box({-1082,0,-38},{17,426,262},Liner);
    G.Box({-1069,0,-53},{15,128,222},Black);
    G.Box({-1061,0,-53},{8,116,209},Structural);
    G.Box({-1055,0,-11},{5,72,48},Black);
    G.Box({-1055,0,69},{6,64,5},Amber);
    G.Box({-461,0,76},{1217,421,14},Liner);
    for(double S:{-1.,1.})
    {
        G.Box(V(-453,213*S,-46),{1244,12,231},Liner);
        for(int I=0;I<9;++I)
        {
            double X=111-I*139.;
            G.Box(V(X,199*S,-52),{12,19,219},Structural);
            G.Beam(V(X,201*S,35),V(X,162*S,69),14,15,Structural);
            G.Box(V(X,84*S,64),{12,169,10},Structural);
            if(I==8) break;
            G.Box(V(X-69,200*S,-42),{124,13,181},C(0x343f41));
            G.Box(V(X-69,182*S,-116),{122,47,9},Seat);
            G.Box(V(X-69,194*S,-68),{122,6,95},Rubber);
            for(int K=0;K<8;++K)
                G.Box(V(X-16-15*K,190*S,-68),{6,4,91},Seat);
            for(int K=0;K<4;++K)
                G.Box(V(X-69,187*S,-29-21*K),{122,3,7},Seat);
            G.Tube(V(X-133,188*S,-20),V(X-5,188*S,-20),3.,Titanium,8);
            for(double O:{-97.,-38.})
            {
                G.Beam(V(X+O,185*S,-20),V(X+O-8,179*S,-109),5.2,4.,Webbing);
                G.Box(V(X+O-7,174*S,-84),{9,3,11},Buckle);
                G.Beam(V(X+O,160*S,-117),V(X+O+18,200*S,-158),4.,4.,Structural);
            }
            if(I%2==0)
            {
                G.Box(V(X-67,152*S,59),{74,18,10},Rubber);
                G.Box(V(X-67,152*S,53),{67,11,4},Arc);
            }
        }
        for(double Span:{106.,116.,127.,138.})
            G.Tube(V(-1072,Span*S,50),V(148,Span*S,50),4.3,Span==116.?Hot:Iron,8);
        for(int J=0;J<2;++J)
        {
            V Center(-927+J*221,57*S,-105);
            G.Box(Center,{193,96,116},Webbing);
            for(double O:{-77.,-31.,31.,77.})
                G.Box(Center+EX*O,{7.5,101,121},C(0x977448));
            G.Box(Center,{195,102,9},C(0x977448));
        }
    }
}

static void Hatch(FGeo& G,FGeo& Lights)
{
    const FColor Wall=C(0x414d55,177), Lip=C(0x536069,164), Rib=C(0x647078,159);
    const FColor Signal=C(0xe46324), StripePaint=C(0xf5b23d), Wire=C(0x22272b);
    // The aft spar and its overhead mechanisms.
    G.Box({241,0,67},{199,426,19},Wall);
    G.Box({282,0,55},{92,417,12},Rubber);
    G.Box({318,0,56},{29,431,21},Lip);
    G.Box({318,0,44.5},{34,407,4.5},Black);
    G.Box({318,0,41},{35,385,3},Rib);
    for(double S:{-1.,1.})
    {
        G.Box(V(244,S*72,54),{64,118,10},Lip);
        G.Box(V(291,S*134,44),{47,89,13},Wall);
        G.Box(V(263,S*143,39),{29,54,10},Black);
        G.Box(V(260,S*143,34),{23,47,3},Arc);
        for(int K=0;K<6;++K)
            G.Box(V(260,(123.+8*K)*S,31.9),{26,1.8,2},Rib);
        G.Beam(V(312,149*S,44),V(312,209*S,-11),23,21,Lip);
        G.Beam(V(299,151*S,39),V(299,195*S,-4),8,11,Black);
        G.Beam(V(294,151*S,39),V(294,195*S,-4),6,4,Signal);
        for(int J=0;J<5;++J)
        {
            double Y=(63.+13.*J)*S;
            G.Box(V(303,Y,54),{5,9,17},Black);
            Stripe(G,V(300.4,Y,54),EY,EZ,6.,13.,2.*S,StripePaint);
        }
    }
    // Side panels, conduits, hydrolocks, striped jambs and approach lamps.
    for(double S:{-1.,1.})
    {
        G.Box(V(234,216*S,-72),{196,13,264},Wall);
        G.Box(V(205,204*S,-172),{178,29,39},Iron);
        G.Box(V(199,202*S,-50),{99,19,226},Rubber);
        G.Box(V(212,191*S,-47),{72,9,222},Wall);
        G.Box(V(250,198*S,-47),{13,36,232},Lip);
        G.Box(V(319,209*S,-67),{28,35,240},Rib);
        G.Box(V(307,196*S,-63),{21,13,231},Black);
        G.Box(V(312,189*S,-69),{20,9,229},Signal);
        G.Box(V(322,183*S,-69),{12,4,231},Lip);
        // Hinge housings at each end.
        for(double Z:{-162.,-22.,16.})
        {
            G.Box(V(290,199*S,Z),{30,35,16},Wall);
            G.Tube(V(276,183*S,Z),V(276,207*S,Z),9.,Lip,12);
            Screw(G,V(276,183*S,Z),-EY*S,5.1,Steel);
        }
        // Warm-painted assembly, relieved panel and inspection windows.
        G.Box(V(265,189*S,-72),{30,13,206},Signal);
        G.Box(V(265,181*S,-71),{21,4,172},Black);
        G.Box(V(265,178*S,-72),{16,4,163},Lip);
        G.Box(V(255,176*S,-72),{4,5,160},Iron);
        for(int J=0;J<11;++J)
        {
            double Z=-148.+14.9*J;
            G.Box(V(265,175*S,Z),{11,3,8.},Black);
            G.Box(V(265,173.3*S,Z-3.1),{10,.8,1.5},Rib);
            Screw(G,V(255,173*S,Z),-EY*S,1.07,Steel,false);
        }
        G.Box(V(233,179*S,-91),{26,12,147},Black);
        G.Box(V(233,172*S,-91),{17,3,142},Wall);
        G.Box(V(244,171*S,-91),{4,4,143},Rib);
        for(int J=0;J<6;++J)
        {
            double Z=-139.+17.*J;
            Stripe(G,V(233,170.35*S,Z),-EX*S,EZ,14.,8.5,-7.*S,StripePaint);
        }
        for(int J=0;J<4;++J)
        {
            double X=196.+5.7*J;
            V A(X,171*S,-156), B(X,171*S,16), D(X,143*S,46);
            G.Tube(A,B,2.65,J==1?Signal:Wire,8);
            G.Tube(B,D,2.65,J==1?Signal:Wire,8);
            G.Tube(D,V(X,21*S,46),2.65,J==1?Signal:Wire,8);
        }
        for(double Z:{-137.,-93.,-43.,7.})
        {
            G.Box(V(204,167*S,Z),{28,6,4.},Tarnish);
            Screw(G,V(216,164*S,Z),-EY*S,1.41,Steel,false);
        }
        // Diagonal actuator and suspension lanyards.
        V A(213,148*S,-163),B(302,182*S,12),D=B-A;
        G.Tube(A,B,3.41,Steel,12);
        G.Tube(A+D*.37,B,6.19,Rubber,14);
        G.Tube(A+D*.38,A+D*.92,5.47,Wall,14);
        for(double T:{.03,.095,.34,.39,.61,.89,.93})
            G.Tube(A+D*T,A+D*(T+.026),6.38,T==.61?Signal:Iron,12);
        G.Tube(A-V(0,0,5),A+D*.1,6.1,Wall,10);
        G.Tube(A+V(-16,-11*S,0),B+V(-2,-6*S,3),.95,Titanium,7);
        G.Tube(A+V(-42,-9*S,0),B+V(-19,-11*S,7),.97,Iron,7);
        G.Box(V(209,152*S,-159),{24,24,18},Wall);
        G.Box(V(209,146*S,-151),{21,13,9},Signal);
        G.Tube(V(209,146*S,-151),V(209,134*S,-151),6.4,Titanium,12);
        Screw(G,V(209,134*S,-151),-EY*S,3.22);
        // Luminous running lights are inset in the jamb.
        for(double Z:{-145.,-103.,-61.,-19.})
        {
            G.Box(V(305,184*S,Z),{20,12,25},Black);
            G.Box(V(304,177*S,Z),{16,6,22},Iron);
            G.Box(V(302,173*S,Z),{11,4,16},C(0x9c3821));
            G.Box(V(299,170*S,Z),{6.,4,13},Amber);
            G.Box(V(296,170*S,Z),{1.4,4.5,11},Arc);
            G.Box(V(299,169*S,Z),{10,3,2},Black);
        }
        // GO beacons and lamp guards on the inboard part of the overhead rail.
        V P(279,171*S,11.);
        Panel(G,P,{22,23,41},Rubber,2.);
        G.Tube(P-EX*11.,P-EX*16.,9.2,Iron,16);
        G.Tube(P-EX*16.,P-EX*19.,8.3,Steel,16);
        G.Tube(P-EX*19.,P-EX*21.,7.6,C(0x157b71),16,6.2);
        Lights.Ball(P-EX*21.,{2.5,6.92,6.92},Cyan,16,7);
        for(double LocalZ:{-12.,12.})
        {
            G.Box(P+V(-11,0,LocalZ),{6,18,3.9},Lip);
            G.Box(P+V(-14,0,LocalZ),{1.3,12,1.7},Cyan);
        }
        // Identification plates, tie-down loops, direction chevrons and latches.
        V Q(207,142*S,-55);
        Panel(G,Q,{18,33,66},Rubber,2.);
        G.Box(Q-EX*9.,{2.1,29,60},Lip);
        G.Box(Q-EX*10.,{1.8,26,27},Black);
        Ink(G,Q+V(-11.,-11.,-7.),EY,EZ,17.,"07",Bone);
        Ink(G,Q+V(-10.2,-11.,17.),EY,EZ,7.,"BW",Bone);
        for(double T:{-1.,1.})
        {
            Screw(G,Q+V(-10.2,T*11.1,25.),-EX,1.22);
            Screw(G,Q+V(-10.2,T*11.1,-25.),-EX,1.22);
        }
        for(double T:{-23.,-17.})
            G.Box(Q+V(-10.3,0,T),{1.,14.,2.8},Signal);
        G.Tube(V(182,161*S,-142),V(182,161*S,25),3.7,Iron,10);
        G.Tube(V(182,161*S,-93),V(182,161*S,-56),4.2,Signal,10);
        for(double Z:{-147.,-98.,-52.,-11.,26.})
            G.Tube(V(182,161*S,Z),V(182,161*S,Z+6.),4.73,Titanium,10);
    }
    G.Box({267,0,48.},{13,141,12.},Black);
    G.Box({259,0,46.},{4,135,13},Wall);
    Ink(G,{256.7,-25.9,42.2},EY,EZ,8.,"BREAKWATER",Bone);
    for(double S:{-1.,1.})
    {
        G.Box(V(256.7,48*S,46.),{1.,20.,2.8},Signal);
        Screw(G,V(256.7,63*S,46.),-EX,1.2);
    }
}

static void Transport(FGeo& G,FGeo& Strobes)
{
    AircraftSkin(G);
    Hold(G);
    Ramp(G);
    FGeo Rim;
    Hatch(Rim,Strobes);
    for(FGeo* Batch : {&Rim, &Strobes})
        for(V& Point:Batch->P)
            Point.X*=.872;
    G.Append(Rim);
}
