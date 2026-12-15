inline void Launch(FGeo& G,bool Far)
{
    const Col Hull=C(0x465964,172), Blue=C(0x2A3943,138), Mist=C(0xABB9B7,182);
    const Col Pontoon=C(0x343B40), Deck=C(0x768588,227);
    struct Section { double X,Width,Keel,Top; };
    const Section Stations[]={
        {-268,96,-33,55},{-220,102,-42,58},{-92,106,-46,59},
        {82,104,-48,66},{168,93,-36,77},{234,68,-17,93},
        {283,38,12,105},{315,11,45,114},{324,2,68,117}
    };
    for(int I=0;I<8;++I)
    {
        const Section A=Stations[I], B=Stations[I+1];
        const V Keel0(A.X,0,A.Keel),Keel1(B.X,0,B.Keel);
        for(double S:{-1.,1.})
        {
            const V Deck0(A.X,S*A.Width,A.Top),Deck1(B.X,S*B.Width,B.Top);
            const V Chine0(A.X,S*A.Width*.89,A.Keel+(A.Top-A.Keel)*.37);
            const V Chine1(B.X,S*B.Width*.89,B.Keel+(B.Top-B.Keel)*.37);
            const V Belt0=FMath::Lerp(Chine0,Deck0,.68),Belt1=FMath::Lerp(Chine1,Deck1,.68);
            Panel(G,Keel0,Keel1,Chine1,Chine0,V(0,S,-1),Blue);
            Panel(G,Chine0,Chine1,Belt1,Belt0,V(0,S,0),Hull);
            Panel(G,Belt0,Belt1,Deck1,Deck0,V(0,S,0),Mist);
            G.Beam(Chine0,Chine1,4,4,Hull);
            // Segmented inflatable collar. Protective strips follow the bow.
            G.Tube(Deck0,Deck1,I<6?23:19,Pontoon,Far?7:13,I<5?23:I==5?19:I==6?14:10);
            if(!Far)
            {
                const V Rub=V(0,18*S,9);
                G.Beam(Deck0+Rub,Deck1+Rub,7,10,Tyre);
                const V In(0,-8*S,20);
                G.Beam(Deck0+In,Deck1+In,5,4,Tint(Hull,1.2));
                const double Reach=I<5?23.6:I==5?21:15;
                Band(G,FMath::Lerp(Deck0,Deck1,.42),FMath::Lerp(Deck0,Deck1,.58),Reach,(I==0||I==4)?Orange:Black,13);
            }
        }
        Panel(G,V(A.X,-A.Width,A.Top),V(B.X,-B.Width,B.Top),
                V(B.X,B.Width,B.Top),V(A.X,A.Width,A.Top),V(0,0,1),Deck);
    }
    G.Box(V(-267,0,20),V(7,188,77),Hull);
    G.Box(V(-207,0,58),V(109,154,10),Blue);
    G.Box(V(-206,0,67),V(107,151,9),Deck);
    G.Box(V(-40,0,65),V(212,154,7),Charcoal);
    G.Box(V(99,0,75),V(84,150,14),Hull);
    G.Box(V(143,0,85),V(99,123,7),Deck);
    for(double S:{-1.,1.})
    {
        const double Y=S*41;
        G.Box(V(-283,Y,37),V(34,30,61),Black);
        Upright(G,Blue,{{-300,Y,-24,8,7},{-298,Y,26,12,11},{-296,Y,66,21,17},
            {-296,Y,78,27,21},{-292,Y,107,27,22},{-288,Y,113,22,18}},Far?6:11,.36);
        G.Box(V(-297,Y,89),V(53,42,8),Orange);
        G.Box(V(-318,Y,79),V(9,24,7),Red);
        G.Box(V(-235,S*85,88),V(21,8,15),Steel);
        // Stern A-frame and navigation lanterns.
        G.Beam(V(-207,S*77,68),V(-192,S*65,209),9,10,Hull);
        G.Beam(V(-138,S*77,66),V(-192,S*65,209),10,10,Mist);
        G.Box(V(-191,S*66,214),V(13,13,9),Black);
        G.Box(V(-191,S*66,220),V(10,10,5),S<0?Red:Mint);
        G.Box(V(-113,S*53,84),V(55,34,32),Blue);
        G.Box(V(-113,S*53,102),V(55,34,8),Rubber);
        G.Beam(V(48,S*43,145),V(35,S*43,178),4.8,4.8,Charcoal);
        G.Beam(V(35,S*43,178),V(12,S*42,149),4.5,4.5,Steel);
        if(Far) continue;
        for(int I=0;I<4;++I)
            G.Box(V(-244+I*24,S*43,74),V(18,55,5),Tyre);
        for(int I=0;I<4;++I)
        {
            const double X=-133+I*48;
            G.Box(V(X,S*62,69),V(43,25,3),Rubber);
            for(double D:{-1.,1.})
                G.Box(V(X+D*11,S*62,70.7),V(2,22,1.2),Charcoal);
        }
        for(int I=0;I<6;++I)
        {
            const Section& A=Stations[I];
            const Section& B=Stations[I+1];
            const V Aft(A.X,A.Width*S,A.Top+21);
            const V Fore(B.X,B.Width*S,B.Top+21);
            const V Mid=(Aft+Fore)*.5+V(0,S*13,-3);
            Band(G,Aft,Mid,1.3,Silver,5);
            Band(G,Mid,Fore,1.3,Silver,5);
            G.Box(Aft,V(15,9,7),Charcoal);
        }
        // Low split railing keeps the pilot's line of sight unobstructed.
        const V P(102,74*S,117),Q(193,62*S,134),T(276,30*S,149);
        G.Beam(P,V(102,74*S,74),4,4,Hull);
        G.Beam(Q,V(193,62*S,85),4,4,Hull);
        G.Beam(T,V(276,30*S,108),4,4,Hull);
        Band(G,P,Q,2.4,Steel); Band(G,Q,T,2.4,Steel);
        G.Box(V(136,35*S,91),V(49,31,6),Rubber);
        G.Box(V(136,35*S,95),V(44,26,3),Blue);
        G.Box(V(116,35*S,98),V(5,13,3),Silver);
        G.Beam(V(73,S*39,122),V(93,S*36,87),6,6,Mist);
    }
    G.Box(V(-191,0,210),V(17,140,11),Hull);
    G.Tube(V(-191,0,214),V(-191,0,225),8,Charcoal,8);
    G.Box(V(-191,0,229),V(16,87,9),Mist,R(0,26,0));
    G.Box(V(-191,0,235),V(8,9,4),White);

    // Low forward mount.
    G.Tube(V(214,0,85),V(214,0,107),31,Blue,12,26);
    G.Tube(V(214,0,107),V(214,0,124),24,Hull,12,21);
    G.Box(V(214,0,130),V(41,32,14),Black);
    G.Tube(V(232,0,131),V(314,0,131),4.7,Steel,8,3.8);
    G.Box(V(223,-21,128),V(23,11,16),Blue);
    G.Box(V(235,-21,129),V(2,8,10),C(0x27616A,63));

    // Helm enclosure and raised pilot seat.
    Seat(G,V(-72,0,125),Blue,Far);
    G.Box(V(-72,0,96),V(37,44,54),Hull);
    Upright(G,Hull,{{38,0,68,45,44},{39,0,93,42,44},
        {40,0,131,37,43},{41,0,154,31,42},{42,0,165,25,39},{44,0,172,23,36}},10,.25);
    G.Box(V(42,0,173),V(38,75,7),Tyre);
    G.Box(V(38,0,176),V(49,79,4.5),Charcoal);
    if(Far) return;
    Instrument(G,V(16,-16,164),31,18,1);
    Instrument(G,V(16,16,164),23,18,2);
    Helm(G,V(-12,0,159),18);
    G.Box(V(-9,33,144),V(33,14,18),Black);
    G.Beam(V(-13,33,151),V(-19,33,170),5,6,Silver);
    G.Box(V(-19,33,170),V(10,14,8),Orange);
    G.Box(V(24,-23,180),V(14,32,8),Black);
    for(int I=0;I<5;++I)
    {
        G.Box(V(16,-35+I*6,180),V(3,4,4),Charcoal);
        G.Box(V(14,-35+I*6,181),V(1,2.4,1.3),I==0?Yellow:Mint);
    }
}
