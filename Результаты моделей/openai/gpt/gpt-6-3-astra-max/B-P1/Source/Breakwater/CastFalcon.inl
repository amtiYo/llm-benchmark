inline void Rotor(FGeo& G,bool Main,bool Far)
{
    const V Pivot=Main?MainHub():TailHub();
    const V Axis=Main?V(0,0,1):V(0,1,0);
    const double Scale=Main?1.:.40;
    const int Count=Main?4:5;
    G.Tube(Pivot-Axis*7.*Scale,Pivot+Axis*8.*Scale,Scale*17,Steel,Far?7:13,Scale*13);
    G.Tube(Pivot+Axis*8.*Scale,Pivot+Axis*12.*Scale,Scale*9.5,Rubber,9,Scale*7);
    FGeo Blade;
    if(Main)
    {
        Blade.Tube(V(8,0,0),V(57,0,0),6.5,Charcoal,8,4.7);
        Blade.Box(V(36,0,0),V(14,17,11),Steel);
        Long(Blade,Tyre,{{46,0,0,5,4},{81,0,0,17,3.8},{357,-3,1,16,2.4},
             {445,-7,-2,15.2,2.2},{496,-18,-4,14,2.1}},8,.65);
        Long(Blade,Orange,{{495,-18,-4,14,2.1},{508,-21,-5,13,2},{519,-27,-6,9,1.9}},8,.67);
        if(!Far)
        {
            Blade.Beam(V(105,0,0),V(119,0,0),33,8,Silver);
            Blade.Beam(V(363,-3,1),V(374,-4,1),32,5,Ivory);
            Blade.Box(V(56,0,0),V(6,15,12),Black);
            Blade.Tube(V(12,9,2),V(40,8,2),2.3,Silver,6);
        }
    }
    else
    {
        Blade.Beam(V(4,0,0),V(66,0,-6),3.1,13.3,Charcoal);
        Blade.Beam(V(66,0,-6),V(75,0,-8),3.1,13.3,Orange);
    }
    for(int I=0;I<Count;++I)
    {
        const double Angle=360.*I/Count;
        G.Append(Blade,FTransform(Main?R(0,Angle,0):R(Angle,0,0),Pivot));
    }
}

inline void Falcon(FGeo& G,bool Far)
{
    const Col Green=C(0x50594F,171), Belly=C(0x3D453F,193), Trim=C(0x747C67,174);
    const Col Glass=C(0x294147,56), Paint=C(0xD6A645,159);
    // Airframe and swept boom.
    Long(G,Belly,{
        {-600,0,222,6,9,.7},{-568,0,218,14,19},{-450,0,209,18,24},
        {-276,0,193,23,30},{-174,0,178,38,47},{-58,0,159,61,72}
    },Far?7:12,.85);
    Long(G,Green,{
        {-236,0,177,30,24,.82},{-206,0,169,41,38},
        {-134,0,149,58,65},{-74,0,140,73,81},{-11,0,136,82,92},
        {89,0,137,84,93},{116,0,136,81,91},{124,0,136,76,83,.92}
    },Far?8:16,.71);
    Upright(G,Green,{{-543,0,164,34,7,.68},{-542,0,201,57,9},
                      {-556,0,234,50,8},{-589,0,294,32,5},{-594,0,305,27,5}},8,.32);
    Upright(G,Paint,{{-588,0,289,34,5.6},{-594,0,305,28,5.5}},8,.28);
    G.Box(V(-599,0,306),V(14,9,5),Red);
    G.Tube(V(-570,-9,242),V(-570,22,242),9.2,Steel,9,6.1);
    // Narrowed lower cockpit and curved forward cowl.
    Long(G,Belly,{
        {65,0,98,78,50},{124,0,97,80,54},{190,0,96,79,49},{230,0,102,72,41},
        {277,0,109,58,32},{317,0,115,42,22},{338,0,117,24,16},{348,0,118,10,9}
    },Far?8:16,.76);
    Long(G,Green,{{78,0,206,77,32},{127,0,222,73,24},{167,0,233,62,15},{189,0,236,48,8}},12,.71);
    G.Ball(V(308,0,85),V(25,21,24),Charcoal,Far?7:12,Far?4:7);
    G.Tube(V(320,0,86),V(332,0,86),15,Black,12,12);
    G.Tube(V(332,0,86),V(333,0,86),9,C(0x3E6266,60),10);
    G.Box(V(191,0,48),V(70,36,21),Charcoal);
    G.Tube(V(186,0,38),V(186,0,60),25,Black,10);
    G.Tube(V(211,0,46),V(335,0,46),6.6,Steel,9,4.3);
    G.Tube(V(328,0,46),V(351,0,46),6.4,Black,9);
    // Rotor transmission cover.
    Long(G,Green,{{-119,0,221,22,12},{-31,0,239,45,21},
         {43,0,247,44,32},{86,0,240,40,25},{122,0,231,28,16}},10,.61);
    G.Tube(V(42,0,261),V(42,0,279),36,Charcoal,12,29);
    G.Tube(V(42,0,279),V(42,0,286),22,Steel,12,15);
    G.Tube(V(42,0,286),V(42,0,321),8,Silver,10);
    G.Tube(V(42,0,294),V(42,0,303),21,Black,12,17);
    G.Tube(V(42,0,305),V(42,0,310),15,Charcoal,12);
    for(double S:{-1.,1.})
    {
        // Tailplanes, leading edges and recognition stripes.
        G.Beam(V(-440,13*S,216),V(-468,99*S,205),61,7,Green);
        G.Beam(V(-468,98*S,205),V(-471,109*S,204),59,7.6,Paint);
        G.Box(V(-471,109*S,206),V(41,6,19),Belly,R(4,0,0));
        G.Box(V(-462,109*S,216),V(12,7,4),S>0?Mint:Red);
        for(double X:{-393.,-370.})
            G.Beam(V(X-10,20*S,185),V(X+10,20*S,225),4,11,X<-380?Paint:Ivory);

        // Raised turbine fairings and rear exhaust recesses.
        Long(G,Trim,{{-118,51*S,222,18,17},{-92,52*S,224,31,28},
            {-26,52*S,227,33,32},{56,52*S,230,31,31},{92,52*S,230,26,27},
            {99,52*S,230,22,23}},Far?7:12,.78);
        G.Tube(V(98,52*S,230),V(101,52*S,230),21,Black,12,19);
        G.Tube(V(-153,51*S,229),V(-103,51*S,220),20,Charcoal,12,22);
        G.Tube(V(-155,51*S,229),V(-153,51*S,229),17,Black,12);
        G.Box(V(24,83*S,157),V(161,4.5,109),Belly);
        G.Box(V(24,86*S,121),V(150,3.5,52),Green);
        G.Box(V(27,86*S,177),V(136,3.5,53),Tyre);
        G.Box(V(28,88*S,177),V(126,1.5,44),Glass);
        G.Box(V(17,89*S,177),V(8,3,49),Belly);
        G.Box(V(74,89*S,137),V(23,3,5),Tyre);
        G.Box(V(15,86*S,94),V(137,6,7),Charcoal);
        G.Box(V(109,79*S,159),V(14,12,108),Belly,R(-6,0,0));
        // Canopy windshield posts leave the centre of the pilot's view clear.
        G.Beam(V(114,S*77,129),V(113,S*66,219),10,10,Green);
        G.Beam(V(114,S*66,219),V(186,S*52,234),9,10,Green);
        G.Beam(V(186,S*52,234),V(257,S*62,145),8,10,Green);
        G.Beam(V(187,S*48,231),V(256,S*58,143),5,6,Black);
        G.Beam(V(255,S*61,144),V(121,S*77,133),11,14,Green);
        G.Beam(V(250,S*60,144),V(318,S*31,134),8,9,Green);
        G.Beam(V(197,S*48,220),V(226,S*54,183),2.7,3.8,Paint);
        // Outrigger pods and rails.
        G.Beam(V(2,S*63,110),V(-11,S*119,97),89,12,Green);
        G.Beam(V(1,S*75,91),V(-9,S*116,96),56,9,Belly);
        G.Tube(V(-63,114*S,77),V(60,114*S,77),17,Charcoal,Far?8:14);
        G.Tube(V(54,114*S,77),V(63,114*S,77),17.4,Paint,Far?8:14);
        G.Tube(V(63,114*S,77),V(65,114*S,77),15.8,Steel,Far?8:14);
        G.Box(V(0,122*S,104),V(27,13,9),Belly);
        G.Box(V(4,126*S,110),V(11,7,5),S<0?Red:Mint);
        G.Tube(V(-136,87*S,6),V(181,87*S,6),5.7,Charcoal,Far?6:9);
        G.Tube(V(181,87*S,6),V(222,87*S,24),5.7,Charcoal,Far?6:9,4.3);
        for(double X:{-53.,126.})
        {
            G.Tube(V(X,87*S,6),V(X+6,32*S,67),6.8,Steel,8);
            G.Tube(V(X-12,87*S,6),V(X+12,87*S,6),7,Black,8);
        }
        if(Far) continue;
        for(int I=0;I<6;++I)
        {
            const double Phi=I*UE_DOUBLE_PI/3.;
            Dot(G,V(65,114*S+FMath::Cos(Phi)*10,77+FMath::Sin(Phi)*10),Black,3.5);
            G.Box(V(-57+I*8,84*S,229),V(4,3.6,23),Black,R(-16,0,0));
        }
        Dot(G,V(65,114*S,77),Black,3.5);
        for(int I=0;I<6;++I)
            G.Box(V(102,52*S+(I-2.5)*5.5,230),V(2,2.1,I==0||I==5?24:33),Steel);
        G.Tube(V(-136,51*S,226),V(-128,51*S,224),21.5,Silver,12);
        G.Beam(V(11,90*S,134),V(29,90*S,117),2,8,Paint);
        G.Beam(V(32,90*S,134),V(50,90*S,117),2,8,Ivory);
        G.Box(V(-26,88*S,130),V(27,2,9),Belly);
        for(int I=0;I<4;++I)
            G.Box(V(-36+I*6,90*S,130),V(3,2,5),Ivory);
        G.Beam(V(78,66*S,61),V(109,90*S,37),6,5,Charcoal);
        G.Beam(V(171,59*S,65),V(158,90*S,37),6,5,Charcoal);
        G.Beam(V(105,90*S,37),V(163,90*S,37),8,5,Steel);
        G.Tube(V(42,S*17,279),V(35,S*23,315),2.3,Steel,6);
        G.Tube(V(42,S*13,279),V(54,S*17,318),1.5,Silver,6);
        G.Box(V(231,S*26,142),V(53,13,6),Rubber,R(0,-S*12,0));
    }
    G.Box(V(187,0,235),V(11,105,10),Rubber);
    G.Box(V(306,0,134),V(32,75,7),Belly);
    G.Box(V(226,0,144),V(48,102,9),Black);
    if(Far) return;
    G.Box(V(238,0,157),V(22,76,22),Tyre);
    G.Box(V(235,0,168),V(26,79,4),Charcoal);
    Instrument(G,V(224,0,158),25,16,1);
    Instrument(G,V(227,-28,158),19,15,0);
    Instrument(G,V(227,28,158),19,15,2);
    G.Box(V(230,0,170),V(17,24,6),Rubber);
    for(int I=-2;I<=2;++I)
        G.Box(V(222,I*4,171),V(2,2.2,1.3),I==2?Yellow:Mint);
    G.Box(V(149,0,144),V(39,53,6),Rubber);
    G.Box(V(128,0,167),V(8,52,55),Tyre);
    G.Beam(V(131,0,202),V(115,0,263),3,3,Charcoal);
    G.Tube(V(-97,0,210),V(-147,0,257),1.7,Black,6,.71);
}
