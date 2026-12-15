// Four bespoke first-person silhouettes. The separate assemblies are animated
// in the local space of each instrument so the sights stay at the optical axis.
struct FFraming
{
    V Offset;
    R Attitude;
    V RightWrist;
    V LeftWrist;
    V Cell;
    V Tip;
};

static const FFraming Framing[]={
    {{-5.,15.4,-7.8},{1.45,-6.1,7.},{31,3.8,-11.2},{32.,-4.9,-12.1},{38,0,-12.},{59,0,-3.7}},
    {{4.,13.4,-8.25},{1.75,-4.95,6.},{14,4.2,-15.},{39.,-6.,-10.3},{32.,0,-15.},{78.,0,-6.6}},
    {{3.,14.1,-8.9},{1.7,-4.6,6.},{15,4.5,-15.5},{41.,-6.1,-10.5},{33.,0,-15.},{80.,0,-5.7}},
    {{6.,13.6,-8.6},{1.58,-4.2,5.},{15,4.3,-17.},{44.,-6.6,-11.8},{34.,0,-16.},{94.,0,-7.5}}
};

static const FColor BlueBlack=C(0x273440,156), Anthracite=C(0x30363c,186), Slate=C(0x495663,166);
static const FColor Desert=C(0x9a896b,202), Earth=C(0x79705e,198), Olive=C(0x626852,209);
static const FColor Flint=C(0x434846,147), Rust=C(0x9e4729,182);

// A low-contrast print on the side of each instrument gives scale in motion.
static void Label(FGeo& G,V Origin,const char* Name,double Length,FColor Border)
{
    Panel(G,Origin-V(0,.05,0),V(Length,.21,1.67),Border,.082);
    G.Box(Origin-V(0,.19,0),V(Length-.37,.094,1.29),Rubber);
    Ink(G,Origin+V(Length*.5-.4,-.247,-.4),-EX,EZ,.87,Name,Bone);
    for(double X:{.57,.96})
        Stripe(G,Origin+V(X-Length*.5,-.246,0),-EX,EZ,.24,.81,.21,Hot);
}

static void Rails(FGeo& G,double Start,int Count,double Z,double Width,FColor Col)
{
    G.Box(V(Start+.51*(Count-1),0,Z-.21),V(Count*1.02,Width*.74,.51),Rubber);
    for(int K=0;K<Count;++K)
    {
        double X=Start+1.02*K;
        G.Box(V(X,0,Z+.06),V(.67,Width,.51),Col);
        for(double S:{-1.,1.})
            G.Box(V(X,Width*.448*S,Z+.26),V(.67,Width*.174,.22),Shade(Col,1.15),R(0,0,S*35));
    }
}

static void Knurl(FGeo& G,V Center,V Axis,double Radius,double Length,FColor Col,int Count=20)
{
    V U,W;
    Axis.FindBestAxisVectors(U,W);
    G.Tube(Center-Axis*(Length*.5),Center+Axis*(Length*.5),Radius,Col,Count);
    for(int K=0;K<Count;++K)
    {
        double T=K*UE_TWO_PI/Count;
        V P=Center+(U*FMath::Cos(T)+W*FMath::Sin(T))*Radius;
        G.Tube(P-Axis*(Length*.42),P+Axis*(Length*.42),Radius*.065,Shade(Col,1.26),5,-1,false);
    }
}

static void EnergyCell(FGeo& G,V Pivot,FColor Cover,bool bCompact)
{
    double W=bCompact?2.45:3.72,D=bCompact?3.5:6.41,L=bCompact?8.5:12.4;
    V Size(D,W,L);
    Panel(G,Pivot,Size,Cover,.48);
    Panel(G,Pivot-EZ*(L*.46),V(D+.41,W+.36,1.46),Rubber,.27);
    G.Box(Pivot-EZ*(L*.35),V(D+.12,W+.1,.44),Hot);
    for(double S:{-1.,1.})
    {
        V Side=Pivot+EY*(S*W*.5);
        G.Box(Side,V(D*.47,.11,L*.6),Black);
        for(int J=0;J<6;++J)
        {
            V Line=Side+EY*(.066*S)+EZ*((J-2.5)*L*.085);
            G.Box(Line,V(D*.3,.093,L*.041),J==5?Cyan:Titanium);
        }
        for(double X:{-1.,1.})
            G.Box(Side+EX*(D*.32*X),V(.27,.26,L*.75),Tarnish);
    }
    for(int K=0;K<4;++K)
        G.Box(Pivot-V(D*.5,0,L*(.23-.13*K)),V(.17,W*.81,.38),Rubber);
}

// A copper ring and a cluster of burnished vanes give each muzzle a unique outline.
static void Crown(FGeo& G,V Tip,double Radius,double Length,FColor Body,FColor Band)
{
    V A=Tip-EX*Length;
    G.Tube(A,Tip,Radius*.84,Black,20);
    G.Tube(A,A+EX*(Length*.79),Radius,Body,16,Radius*.93);
    G.Tube(A-EX*.47,A+EX*.16,Radius*1.05,Titanium,16);
    G.Tube(A+EX*.22,A+EX*.63,Radius*1.03,Band,16);
    for(int K=0;K<8;++K)
    {
        double T=K*UE_TWO_PI/8.;
        V Offset(0,Radius*.86*FMath::Cos(T),Radius*.86*FMath::Sin(T));
        G.Tube(A+Offset+EX*.88,Tip+Offset-EX*.18,Radius*.148,Shade(Body,1.+.11*(K%2)),6);
    }
    G.Tube(Tip-EX*.63,Tip,Radius*.99,Body,16,Radius*.94);
}

static void KITE(FGeo& G,FGeo& Cell,FGeo& Action)
{
    const FFraming& F=Framing[0];
    const FColor Cobalt=C(0x405e71,163), Alloy=C(0x718493,141);
    EnergyCell(Cell,F.Cell,Slate,true);
    Panel(G,{38,0,-10.1},{5.91,3.84,11.3},Rubber,.73,R(11.,0,0));
    Panel(G,{43,0,-6.17},{17.3,4.12,2.2},Cobalt,.51);
    Panel(G,{45,0,-9.6},{7.,2.2,.83},BlueBlack,.32);
    G.Beam({48,0,-9.6},{49.3,0,-6.6},2.1,1.08,Iron);
    G.Tube({49,0,-3.7},{56,0,-3.7},1.26,Tarnish,16);
    Crown(G,F.Tip,1.74,4.71,BlueBlack,Hot);
    Panel(G,{51,0,-6.91},{5.7,3.21,2.23},Anthracite,.57);
    for(int K=0;K<4;++K)
        G.Box(V(49.2+K*1.12,0,-6.91),{.46,3.35,1.11},Slate);
    G.Box({52.4,0,-7.95},{2.,1.5,.32},Hot);
    Panel(Action,{43.2,0,-3.51},{20.5,4.13,3.92},Cobalt,.51);
    Panel(Action,{43.,0,-5.26},{20.3,4.32,.68},BlueBlack,.23);
    Panel(Action,{42.,0,-1.62},{16.,2.66,.47},Tarnish,.18);
    Panel(Action,{44,0,-1.29},{5.61,2.42,.42},Rubber,.13);
    for(int K=0;K<3;++K)
        G.Box(V(42.4+K*1.48,0,-1.04),{.92,1.69,.2},Alloy);
    for(double S:{-1.,1.})
    {
        Panel(Action,V(37.01,2.03*S,-3.61),{6.5,.46,2.73},BlueBlack,.19);
        for(int K=0;K<7;++K)
        {
            V A(34.15+K*.79,2.25*S,-4.64);
            Action.Beam(A,A+V(.74,0,2.13),.18,.41,Alloy);
        }
        for(int K=0;K<3;++K)
        {
            V Center(49.25+1.26*K,2.06*S,-3.26);
            Action.Box(Center,{.74,.22,1.83},Black,R(-16,0,0));
            Action.Box(Center+V(.09,.117*S,.11),{.19,.05,1.22},Hot,R(-16,0,0));
        }
        Screw(Action,V(47.74,2.09*S,-3.5),EY*S,.32);
        Screw(G,V(40.9,2.08*S,-6.13),EY*S,.35);
        Panel(G,V(39.1,2.42*S,-6.16),{3.1,.69,.78},Rubber,.22);
    }
    Label(Action,{44.12,-2.14,-3.47},"KITE",6.4,Alloy);
    Panel(Action,{33.12,0,-3.5},{.76,3.71,3.11},Iron,.26);
    Panel(Action,{32.63,0,-3.51},{.41,2.84,2.62},Rubber,.16);
    Ink(Action,{32.409,-.89,-4.07},EY,EZ,1.24,"07",Bone);
    for(double Z:{-2.57,-4.51})
        Action.Box(V(32.4,0,Z),{.09,2.04,.12},Tarnish);
    // Split rear blade, luminous pin and matte forward cheek.
    Panel(Action,{35,0,-1.21},{3.1,4.2,.74},Anthracite,.18);
    for(double S:{-1.,1.})
    {
        Panel(Action,V(34.67,S*1.38,-.55),{2.14,1.18,1.54},BlueBlack,.24);
        Action.Tube(V(33.54,S*1.33,-.29),V(33.57,S*1.33,-.29),.23,Black,12);
        Action.Tube(V(33.5,S*1.33,-.29),V(33.54,S*1.33,-.29),.14,Cyan,12);
    }
    Panel(Action,{51.,0,-.8},{2.1,.68,1.52},Rubber,.21);
    Action.Tube({49.91,0.,0.},{51.96,0.,0.},.147,Amber,12);
    Rub(Action,{33.51,-2.084,-2.11},{52.31,-2.084,-2.11},-EZ,.061,44);
    Rub(Action,{32.41,-1.22,-4.59},{32.41,-1.22,-2.39},EY,.043,12);
    Rub(Action,{32.41,-1.2,-2.37},{32.41,1.2,-2.37},-EZ,.041,12);
    for(double S:{-1.,1.})
    {
        Screw(Action,V(32.71,1.51*S,-4.6),-EX,.138,Tarnish);
        Action.Box(V(36.,1.64*S,-.34),{.36,.41,.38},Iron);
        for(int J=0;J<5;++J)
            Action.Box(V(34.56+J*.9,2.107*S,-5.43),{.62,.31,.23},Tarnish);
    }
    for(int K=0;K<13;++K)
    {
        double Z=-7.65-.51*K;
        G.Box(V(34.515+.194*(K*.51),0.,Z),{.21,2.91,.16},Hide);
    }
}

static void Reflex(FGeo& G)
{
    const FColor Alloy=C(0x586365,147);
    Panel(G,{24.,0,-3.5},{11.,5.81,1.24},BlueBlack,.35);
    Panel(G,{24.,0,-2.8},{9.72,5.32,.83},Rubber,.31);
    // Slightly vaulted hood around a wide, unobstructed viewing aperture.
    for(double S:{-1.,1.})
    {
        Panel(G,V(24.,S*3.09,-.24),{4.42,.81,4.73},Anthracite,.21);
        Panel(G,V(24.,S*3.43,-.44),{3.57,.44,3.57},Alloy,.16);
        G.Beam(V(24.,2.99*S,1.81),V(24.,2.08*S,2.72),4.4,.84,Anthracite);
        G.Beam(V(22.,3.03*S,1.85),V(22.,2.12*S,2.76),.44,.75,Alloy);
        G.Box(V(24.,S*2.666,-.05),{3.71,.19,3.95},Black);
        Screw(G,V(22.64,S*3.67,-.84),EY*S,.29);
        Screw(G,V(25.36,S*3.67,-.84),EY*S,.29);
        G.Box(V(21.86,S*3.14,-.38),{.32,.38,3.31},Alloy);
        G.Box(V(21.73,S*3.15,-1.67),{.21,.36,.48},C(0xb28651,145));
        G.Box(V(21.79,S*2.81,.06),{.13,.37,.11},Bone);
        G.Box(V(21.84,S*1.71,-2.43),{.36,.1,.38},Bone);
    }
    Panel(G,{24,0,2.69},{4.51,4.82,.81},Anthracite,.28);
    G.Box({21.74,0,2.72},{.15,4.61,.39},Alloy);
    G.Box({21.69,0,2.51},{.14,.11,.31},Bone);
    G.Box({24.,0,3.11},{2.24,2.92,.1},Black);
    Ink(G,{23.46,-1.05,3.171},EY,EX,.97,"R/2",Stitch);
    G.Box({24.,0,2.33},{3.61,4.17,.23},Black);
    G.Box({24.,0,-2.61},{4.7,5.81,.53},BlueBlack);
    Panel(G,{20.95,0,-3.02},{4.22,5.86,1.45},Alloy,.29);
    Panel(G,{18.81,0,-2.91},{.64,4.13,1.24},Rubber,.17);
    Ink(G,{18.458,-1.2,-3.08},EY,EZ,.55,"VESPER",Bone);
    G.Box({18.44,1.31,-2.81},{.13,.41,.19},Cyan);
    Rub(G,{19.22,-2.58,-2.277},{22.66,-2.58,-2.277},EY,.045,17);
    Rub(G,{19.09,2.57,-2.277},{19.09,-2.57,-2.277},EX,.067,21);
    Rub(G,{21.655,-2.1,2.89},{21.655,2.1,2.89},-EZ,.046,16);
    for(double S:{-1.,1.})
    {
        Screw(G,V(18.86,S*2.39,-3.14),-EX,.193,Iron);
        Screw(G,V(21.67,S*3.1,-.79),-EX,.135,Black);
        Rub(G,V(21.68,3.27*S,1.12),V(21.68,3.27*S,-1.22),-EY*S,.041,15,Tarnish);
    }
    Ink(G,{20.27,-.82,-2.271},EY,EX,.36,"XV-13",Stitch);
    G.Tube({22,-2.1,-3.7},{22,-3.5,-3.7},.94,Tarnish,14);
    Knurl(G,{22,-3.74,-3.7},-EY,1.04,.84,Anthracite,16);
    G.Tube({22,-4.21,-3.7},{22,-4.24,-3.7},.71,Black,12);
    Screw(G,{22,-4.28,-3.7},-EY,.45);
    G.Tube({24,-3.31,-.21},{24,-3.88,-.21},1.12,Iron,20);
    Knurl(G,{24,-4.16,-.21},-EY,1.24,.76,Tarnish,20);
    G.Tube({24,-4.55,-.21},{24,-4.59,-.21},1.02,Black,18);
    Ink(G,{24.28,-4.6,-.36},-EX,EZ,.62,"+",Bone);
    // The projected dot is only visible when the front and rear are aligned.
    G.Ball({29.1,0,0},{.071,.078,.078},Amber,10,5);
}

static void Core(FGeo& G,const FFraming& F,FColor Body,FColor Trim,double Z)
{
    Panel(G,V(18,0,Z-.35),{32.,5.84,5.38},Body,.8);
    Panel(G,V(12,0,Z-.16),{14.2,5.91,4.46},Rubber,.69);
    Panel(G,V(23.5,0,Z+1.24),{23.,5.76,2.21},Trim,.52);
    Panel(G,V(26.,0,Z-2.4),{19.,5.91,3.28},Body,.71);
    Panel(G,V(21.,0,Z-8.42),{5.41,3.91,12.41},Rubber,.79,R(11.,0,0));
    G.Box(F.Cell+V(0,0,4.1),{7.43,5.17,2.41},Anthracite);
    G.Box(V(26.51,0,Z-7.7),{7.92,1.97,.92},Anthracite);
    for(double S:{-1.,1.})
    {
        Panel(G,V(21.45,S*2.94,Z-.43),{16.,.48,2.34},Shade(Body,.86),.19);
        Panel(G,V(32.,S*2.89,Z-.43),{4.24,.47,2.29},Trim,.18);
        for(double X:{14.9,27.88,33.})
            Screw(G,V(X,S*3.19,Z-.38),EY*S,.39,Steel);
        for(int J=0;J<3;++J)
            G.Box(V(30.6+J*.76,3.19*S,Z-.4),{.38,.13,1.42},Anthracite,R(18.,0,0));
        G.Tube(V(23.,S*2.91,Z-2.8),V(23.,S*3.6,Z-2.8),.89,Iron,12);
        G.Beam(V(23.,S*3.71,Z-2.8),V(20.,S*3.71,Z-2.1),.57,.75,Rubber);
        Screw(G,V(23.,S*3.94,Z-2.8),EY*S,.26);
        G.Box(V(30.,S*2.91,Z-2.96),{2.47,.81,.77},Hot);
        G.Box(V(17.,S*2.97,Z+1.26),{5.71,.33,1.16},Black);
        for(int J=0;J<3;++J)
            G.Box(V(15.61+J*.88,S*3.14,Z+1.26),{.48,.06,.47},J==0?Cyan:Stitch);
    }
}

static void ForeEnd(FGeo& G,double Start,double End,double Z,FColor Body,FColor Inset)
{
    double Length=End-Start,M=(Start+End)*.5;
    G.Tube(V(Start,0,Z),V(End,0,Z),2.71,Black,16);
    Panel(G,V(M,0,Z),V(Length-.41,5.58,5.67),Body,.88);
    for(double S:{-1.,1.})
    {
        G.Box(V(M,S*2.76,Z),V(Length-.88,.17,2.33),Inset);
        for(double X=Start+2.25;X<End-1.;X+=3.21)
        {
            G.Box(V(X,S*2.88,Z+.1),{2.03,.22,1.08},Black,R(8,0,0));
            G.Box(V(X,S*3.,Z+.33),{1.48,.05,.22},Iron,R(8,0,0));
            G.Box(V(X,S*2.45,Z+2.37),{1.69,.18,.72},Anthracite,R(0,0,45.*S));
        }
        Screw(G,V(Start+1.,S*2.88,Z-1.6),EY*S,.33,Steel);
        Screw(G,V(End-1.,S*2.88,Z-1.6),EY*S,.33,Steel);
    }
    for(double X:{Start+.5,End-.62})
        Panel(G,V(X,0,Z),{1.12,6.09,6.06},Anthracite,.4);
}

static void VESPER(FGeo& G,FGeo& Cell,FGeo& Action)
{
    const FFraming& F=Framing[1];
    Core(G,F,Desert,Earth,-6.6);
    EnergyCell(Cell,F.Cell,Anthracite,false);
    ForeEnd(G,34.4,62.2,-6.6,Desert,Earth);
    G.Tube({61.,0,-6.6},F.Tip,1.35,Iron,16);
    G.Tube({62.4,0,-6.6},{65.,0,-6.6},1.75,Tarnish,12);
    Crown(G,F.Tip,1.94,8.2,Iron,Hot);
    Rails(G,13.3,5,-3.84,3.21,Iron);
    Rails(G,29.52,32,-3.49,3.41,Black);
    Reflex(G);
    Label(G,{21.8,-3.19,-6.95},"VESPER",8.92,Earth);
    for(double S:{-1.,1.})
    {
        G.Box(V(38.,3.17*S,-7.12),{6.18,.82,2.14},Black);
        for(int K=0;K<4;++K)
            G.Box(V(35.9+1.43*K,3.75*S,-7.12),{.8,.72,2.62},Tarnish);
    }
    // Offset emitter, wrap and contrasting fabric maintenance marks.
    G.Tube({48.,-4.26,-6.63},{60.,-4.26,-6.63},1.5,Slate,14);
    G.Tube({46.,-4.26,-6.63},{49.,-4.26,-6.63},1.56,Black,14);
    G.Tube({57.,-4.26,-6.63},{59.,-4.26,-6.63},1.72,Black,14);
    Knurl(G,{60.,-4.26,-6.63},EX,1.78,1.73,Iron,18);
    for(double X:{50.,55.})
    {
        G.Box(V(X,-3.12,-6.63),{2.17,2.88,2.41},Rubber);
        G.Tube(V(X-.51,-4.26,-6.63),V(X+.51,-4.26,-6.63),1.68,Tarnish,14);
    }
    G.Tube({46.,-4.26,-6.63},{45.,-4.26,-6.63},.71,Hot,10);
    G.Tube({45.,-4.26,-6.63},{42.,-3.13,-6.42},.23,Rubber,8);
    Rub(G,{15.,-3.201,-6.11},{27.,-3.201,-6.11},-EZ,.079,37);
    Panel(G,{40.,0,-3.5},{2.21,6.24,1.61},Hot,.49);
    for(int J=0;J<3;++J)
        Stripe(G,V(39.85,J*.88-.66,-2.68),EY,EX,.4,.92,.44,Bone);
    G.Box({17.,0,-4.44},{1.41,6.88,1.11},Black);
    Panel(Action,{17.,-3.8,-5.11},{2.23,2.28,1.37},Anthracite,.39);
    for(int J=0;J<5;++J)
        Action.Box(V(16.22+J*.38,-4.83,-5.13),{.21,.31,.81},Slate,R(-15,0,0));
}

static void MAKO(FGeo& G,FGeo& Cell,FGeo& Action)
{
    const FFraming& F=Framing[2];
    Core(G,F,Anthracite,Iron,-6.1);
    EnergyCell(Cell,F.Cell,Rust,false);
    Label(G,{21.8,-3.19,-6.51},"MAKO",7.44,Rust);
    Panel(G,{29.,0,-3.62},{28.,6.65,2.83},Rust,.63);
    Panel(G,{25.,0,-2.32},{24.,3.36,.94},Rubber,.37);
    Panel(G,{17.3,0,-1.87},{6.8,2.77,.31},Anthracite,.15);
    for(double X:{15.8,16.9,18.,19.1}) G.Box(V(X,0,-1.71),{.46,2.11,.12},Black);
    for(double S:{-1.,1.})
    {
        G.Box(V(18.,S*2.08,-2.32),{6.5,.4,.15},Tarnish);
        for(double X:{16.,17.2,18.4}) 
            G.Box(V(X,S*2.08,-2.21),{.43,.46,.12},Bone);
    }
    Panel(G,{42.,0,-6.},{19.,6.54,6.2},Flint,.81);
    G.Tube({38.,0,-5.7},F.Tip,2.53,BlueBlack,20);
    G.Tube({43.,0,-10.1},{72.4,0,-10.1},1.76,Titanium,14);
    G.Tube({70.,0,-10.1},{73.4,0,-10.1},1.99,Iron,14,1.63);
    Crown(G,F.Tip,3.23,9.1,Anthracite,Rust);
    for(double X:{43.,49.,64.,69.})
    {
        G.Tube(V(X,0,-5.7),V(X+1.81,0,-5.7),2.88,Iron,16);
        G.Box(V(X+.9,0,-8.),{1.78,3.63,4.91},Iron);
        G.Tube(V(X,0,-10.1),V(X+1.81,0,-10.1),2.05,Iron,14);
    }
    for(double S:{-1.,1.})
    {
        G.Box(V(25.,S*3.26,-3.69),{15.69,.39,1.04},Black);
        for(int K=0;K<7;++K)
            G.Box(V(19.+K*1.62,S*3.5,-3.69),{.62,.29,.88},Steel,R(-21,0,0));
        G.Box(V(42.,S*3.32,-5.15),{11.,.4,2.47},Rubber);
        for(int K=0;K<4;++K)
            G.Box(V(38.33+K*2.45,S*3.5,-5.15),{1.21,.28,2.11},Rust,R(21,0,0));
    }
    Panel(Action,{51.,0,-9.54},{16.,7.53,5.61},Rust,.84);
    Panel(Action,{51.,0,-10.}, {14.,7.61,3.93},Rubber,.62);
    for(int K=0;K<9;++K)
        Action.Box(V(45.+1.48*K,0,-10.),{.74,7.96,3.62},Flint);
    Rub(G,{16.,-3.351,-2.87},{42.,-3.351,-2.87},-EZ,.083,82);
    Rub(G,{15.23,-2.67,-2.186},{41.,-2.67,-2.186},EY,.076,63);
    Rub(G,{14.21,-1.03,-1.69},{20.25,-1.03,-1.69},EY,.048,24);
    for(double S:{-1.,1.})
    {
        Screw(G,V(21.73,2.35*S,-2.11),-EX,.189,Titanium);
        for(double X:{15.9,19.5,23.1,26.7})
            G.Box(V(X,3.34*S,-4.45),{1.82,.11,.21},Iron);
    }
    // Open ring and fork, with a bright, shallow bead.
    Panel(G,{24.,0,-2.33},{5.1,5.45,1.62},Iron,.36);
    Bezel(G,{22.,0,0},{24.67,0,0},2.61,2.07,Iron,12);
    Bezel(G,{21.91,0,0},{22.05,0,0},2.42,2.24,Tarnish,12);
    for(double S:{-1.,1.})
    {
        G.Box(V(21.9,S*2.35,.03),{.17,.36,.11},Cyan);
        G.Box(V(23.81,S*2.49,-1.55),{3.1,.81,2.26},BlueBlack,R(0,0,22*S));
        G.Beam(V(71.1,S*.94,-3.),V(71.1,S*1.21,.5),1.12,.34,Black);
    }
    G.Box({71.,0,-1.91},{2.1,1.41,2.73},Iron);
    G.Box({71.,0,-.72},{1.81,.42,1.33},Black);
    G.Tube({70.,0,0},{72.,0,0},.23,Amber,10);
    G.Box({38.,0,-2.22},{4.81,2.43,.93},Iron);
    G.Box({38.,0,-1.72},{2.78,1.91,.24},Black);
    for(double X:{37.,38.,39.})
        G.Box(V(X,0,-1.57),{.38,1.08,.12},Hot);
}

static void LANCE(FGeo& G,FGeo& Cell,FGeo& Action,FGeo& Scope)
{
    const FFraming& F=Framing[3];
    Core(G,F,Olive,Anthracite,-7.5);
    Label(G,{21.8,-3.2,-7.96},"LANCE",8.46,Olive);
    EnergyCell(Cell,F.Cell,Iron,false);
    ForeEnd(G,35.,63.1,-7.5,Olive,Flint);
    G.Tube({61.,0,-7.5},F.Tip,1.5,Iron,16);
    G.Tube({62.,0,-7.5},{71.,0,-7.5},1.89,Flint,14,1.56);
    Crown(G,F.Tip,2.18,16.,Iron,Olive);
    for(int K=0;K<7;++K)
        G.Tube(V(80.+K*1.46,0,-7.5),V(80.75+K*1.46,0,-7.5),2.27,Tarnish,16);
    Rails(G,43.,19,-4.52,3.21,Black);
    for(double X:{24.41,35.88})
    {
        Panel(Scope,V(X,0,-5.8),{4.64,6.87,1.83},Flint,.34);
        Screw(Scope,V(X,-3.61,-5.54),-EY,.56,Titanium);
        for(double S:{-1.,1.})
        {
            Scope.Box(V(X,S*3.52,-4.52),{2.92,.8,2.4},Anthracite,R(0,0,S*32));
            Screw(Scope,V(X,S*3.92,-5.24),EY*S,.37,Black);
        }
    }
    // A flared front bell keeps the target area clear in the narrow camera FOV.
    Bezel(Scope,{19.,0,0},{29.,0,0},4.18,3.89,Anthracite,40,1.07);
    Bezel(Scope,{29.,0,0},{37.,0,0},4.5,4.16,Iron,40,1.22);
    Bezel(Scope,{37.,0,0},{44.,0,0},5.48,5.09,Olive,40,1.19);
    Bezel(Scope,{44.,0,0},{46.1,0,0},6.51,6.04,Rubber,40);
    Bezel(Scope,{18.7,0,0},{20.21,0,0},4.52,3.78,Black,40);
    Bezel(Scope,{18.55,0,0},{18.76,0,0},4.36,4.16,Flint,40);
    Bezel(Scope,{20.,0,0},{23.,0,0},4.61,4.15,Flint,40);
    Bezel(Scope,{23.1,0,0},{23.41,0,0},4.52,4.17,Hot,40);
    Bezel(Scope,{36.,0,0},{36.68,0,0},5.74,5.13,Black,40);
    for(int J=0;J<36;++J)
    {
        double T=J*UE_TWO_PI/36.;
        V N(0,FMath::Cos(T),FMath::Sin(T));
        Scope.Tube(EX*20.17+N*4.63,EX*22.87+N*4.63,.19,Anthracite,6,-1,false);
        Scope.Beam(EX*18.49+N*3.86,EX*18.49+N*(J%3==0?4.39:4.09),.075,.075,J%9==0?Hot:Titanium);
    }
    for(V Axis : {-EY,EY,EZ})
    {
        V Base(30.91,0,0);
        Scope.Tube(Base+Axis*4.71,Base+Axis*5.4,2.11,Iron,20);
        Scope.Tube(Base+Axis*5.2,Base+Axis*5.52,2.22,Hot,20);
        Knurl(Scope,Base+Axis*6.4,Axis,2.29,1.82,Anthracite,20);
        Screw(Scope,Base+Axis*7.31,Axis,1.0,Flint);
    }
    // Low-gloss, blue-black optical coating on the inner barrel. A few
    // polished retaining rings catch stray light viewed off axis.
    Bezel(Scope,{19.91,0,0},{26.23,0,0},3.96,3.72,C(0x1d414d,179),48);
    Bezel(Scope,{26.21,0,0},{29.22,0,0},4.18,3.72,C(0x325c60,127),48,1.067);
    Bezel(Scope,{26.14,0,0},{26.32,0,0},4.23,3.64,C(0x29404e,151),48);
    for(double X:{20.1,20.53,20.96,21.39})
        Bezel(Scope,V(X,0,0),V(X+.16,0,0),3.81,3.65,Black,44);
    for(double X:{23.43,23.93,24.43})
        Bezel(Scope,V(X,0,0),V(X+.061,0,0),3.81,3.68,C(0x4f706b,141),48);
    // Fine etched reticle with short posts and an illuminated central pip.
    for(double S:{-1.,1.})
    {
        Scope.Box(V(34,S*2.19,0),{.03,4.12,.037},Black);
        Scope.Box(V(34,0,S*2.19),{.03,.037,4.12},Black);
        Scope.Box(V(34,S*3.71,0),{.05,1.7,.117},Black);
        Scope.Box(V(34,0,S*3.71),{.05,.117,1.7},Black);
        for(int K=1;K<6;++K)
        {
            Scope.Box(V(34,S*.44*K,0),{.04,.04,.16},Black);
            if(S>0) Scope.Box(V(34,0,-.44*K),V(.04,.31,.04),Black);
        }
    }
    Scope.Tube({33.94,0,0},{34.,0,0},.037,Amber,12);
    Action.Tube({22.,-2.62,-7.5},{21.,-7.25,-8.13},.55,Titanium,12);
    Action.Ball({21.,-7.25,-8.13},{1.32,1.25,1.26},Black,14,8);
}

static void Equipment(int32 I,FGeo& Body,FGeo& Cell,FGeo& Action,FGeo& Hand,FGeo& Scope,FTransform* Dial=nullptr)
{
    switch(I)
    {
        case 0: KITE(Body,Cell,Action); break;
        case 1: VESPER(Body,Cell,Action); break;
        case 2: MAKO(Body,Cell,Action); break;
        default: LANCE(Body,Cell,Action,Scope); break;
    }
    const FFraming& F=Framing[I];
    Arm(Body,F.RightWrist,{4.,19.,-29.},1.,R(1.,-7.,89.));
    Arm(Hand,F.LeftWrist,{4.,-34.,-27.},-1.,I==0?R(4.,4.,-84.):R(6.,7.,-72.),false,Dial);
}
