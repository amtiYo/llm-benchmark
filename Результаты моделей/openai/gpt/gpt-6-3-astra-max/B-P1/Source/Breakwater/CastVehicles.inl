namespace Detail
{
// Instruments face the driver (-X). Gauges are inlaid, so they read as part of
// the console at the bottom of the view rather than floating over the horizon.
inline void Instrument(FGeo& G,V At,double Width,double Height,int Type)
{
    const Col Cyan=C(0x429789,0), Dim=C(0x1B494A,0);
    const Col Lamp=Type==2?Yellow:Mint;
    G.Box(At,V(5,Width+4,Height+4),Tyre);
    G.Box(At-V(2.6,0,0),V(.5,Width+1,Height+1),Steel);
    G.Box(At-V(2.9,0,0),V(.5,Width,Height),C(0x102126,58));
    auto P=[&](double X,double Y){return At+V(-3.25,X*Width,Y*Height);};
    auto Line=[&](V A,V B,double Thickness,Col Colour)
    {
        const V D=(V(-1,0,0)^(B-A)).GetSafeNormal()*Thickness*.5;
        G.Quad(A-D,B-D,B+D,A+D,Colour);
    };
    auto Strip=[&](double X,double Y,double W,double H,Col Colour)
    {
        const V A=P(X-W*.5,Y-H*.5), D=P(X+W*.5,Y+H*.5);
        G.Quad(A,V(A.X,A.Y,D.Z),D,V(D.X,D.Y,A.Z),Colour);
    };
    if(Type==0)
    {
        for(int I=0;I<=22;++I)
        {
            const double T=-2.2+I*.2;
            auto Arc=[&](double Radius){return P(-.1,-.07)+V(0,FMath::Sin(T),FMath::Cos(T))*Radius*Height;};
            Line(Arc(I%4==0?.33:.38),Arc(.44),.5,I>18?Yellow:I<=11?Lamp:Dim);
        }
        Line(P(-.1,-.07),P(-.12,.23),.41,Yellow);
        Strip(-.1,-.07,.08,.105,Lamp);
        for(int I=0;I<8;++I) Strip(.36,-.31+.087*I,.15,.046,I<6?Cyan:Dim);
        Strip(-.1,-.39,.24,.051,Cyan);
    }
    else if(Type==1)
    {
        for(int I=-2;I<=2;++I)
        {
            Strip(I*.151,0,.006,.9,Dim);
            Strip(0,I*.15,.94,.009,Dim);
        }
        for(int I=0;I<18;++I)
        {
            const double T=I*UE_DOUBLE_TWO_PI/18.;
            auto Arc=[&](double Phase){return P(0,0)+V(0,FMath::Sin(Phase),FMath::Cos(Phase))*Height*.38;};
            Line(Arc(T),Arc(T+.33),.23,Cyan);
        }
        Line(P(-.087,-.113),P(0,.1),.4,Mint);
        Line(P(.087,-.113),P(0,.1),.4,Mint);
        Strip(-.28,.21,.038,.06,Yellow);
        Strip(.22,-.18,.025,.05,Cyan);
    }
    else
    {
        for(int I=0;I<6;++I)
        {
            Strip(-.33,.33-.13*I,.176,.041,I==2?Lamp:Cyan);
            for(int J=0;J<6;++J) Strip(-.1+J*.09,.33-.13*I,.067,.053,J==5-I?Lamp:J<5-I?Cyan:Dim);
        }
    }
}

inline void Helm(FGeo& G,V At,double Radius)
{
    auto Point=[&](double Angle,double D)
    {
        return At+V(D,Radius*FMath::Sin(Angle),Radius*FMath::Cos(Angle));
    };
    G.Tube(At,At+V(33,0,-13),4.4,Black,10);
    for(int I=0;I<22;++I)
    {
        const double A=UE_DOUBLE_TWO_PI/22;
        Band(G,Point((I-.53)*A,0),Point((I+.53)*A,0),1.85,I==0?Orange:Rubber,7);
    }
    for(double Angle:{1.58,-1.58,UE_DOUBLE_PI})
        G.Beam(At,Point(Angle,0),3.7,2.4,Charcoal);
    G.Tube(At+V(-2.2,0,0),At+V(2.3,0,0),5.7,Tyre,10);
    G.Box(At+V(-2.5,0,0),V(.8,5.6,1.3),Silver);
}
inline void Seat(FGeo& G,V At,Col Fabric,bool Far)
{
    G.Box(At,V(43,45,11),Rubber);
    G.Box(At+V(-23,0,24),V(11,44,55),Fabric,R(8,0,0));
    if(Far) return;
    Block(G,At+V(-26,0,61),V(14,29,25),Tyre,2.6);
    for(double S:{-1.,1.})
    {
        G.Box(At+V(-15,19*S,26),V(14,9,47),Tyre,R(7,0,0));
        G.Box(At+V(-10,12*S,27),V(3.1,5,45),Tint(Orange,.67),R(12,0,0));
    }
    for(int I=0;I<4;++I)
        G.Box(At+V(-15-I*.75,0,11+I*8),V(3,27,6.6),Tint(Fabric,.82),R(8,0,0));
}

#include "CastLaunch.inl"
#include "CastFalcon.inl"
inline void Wheelset(FGeo& G,bool Front,bool Far)
{
    const V Pivot=Axle(Front);
    const double X=Pivot.X,Z=Pivot.Z;
    G.Tube(V(X,-90,Z),V(X,90,Z),9.2,Black,Far?6:9);
    for(double S:{-1.,1.})
    {
        auto A=[&](double Offset){return V(X,S*(89+Offset),Z);};
        auto Ring=[&](double Offset,double Theta,double Radius)
        {
            return A(Offset)+V(FMath::Cos(Theta),0,FMath::Sin(Theta))*Radius;
        };
        if(Far)
        {
            G.Tube(A(-16),A(16),45,Tyre,12);
            G.Tube(A(16),A(17),25,Steel,10);
            continue;
        }
        // Continuous curved sidewall, recessed bead and staggered tread shoulders.
        FGeo Sidewall;
        Long(Sidewall,Tyre,{{-17,0,0,37,37,.58},{-14,0,0,42,42},{-11,0,0,44.5,44.5},
            {11,0,0,44.5,44.5},{15.7,0,0,41,41},{17.3,0,0,35,35,1.35},
            {16,0,0,29,29,.92},{17,0,0,26,26,.76}},24);
        G.Append(Sidewall,FTransform(R(0,S*90,0),A(0)));
        for(int I=0;I<22;++I)
        {
            const double T=I*UE_DOUBLE_TWO_PI/22;
            const double Stagger=I%2?1.:-1.;
            G.Box(Ring(Stagger,T,44.5),V(4,29,8),Rubber,R(FMath::RadiansToDegrees(T),0,Stagger*13));
        }
        G.Tube(A(16.7),A(18.5),26,Steel,20);
        G.Tube(A(18.5),A(18.9),22.3,Black,18);
        for(int I=0;I<6;++I)
        {
            const double T=I*UE_DOUBLE_PI/3.;
            G.Beam(Ring(19,T,5),Ring(19,T+.16,22.7),2.6,6.1,Charcoal);
            G.Tube(Ring(19.2,T,7),Ring(21.3,T,7),1.6,Silver,5);
        }
        G.Tube(A(19),A(21),9.5,Steel,12);
        G.Tube(A(21),A(22),5.5,Tyre,10);
    }
}
inline void Rover(FGeo& G,bool Far)
{
    const Col Body=C(0x69705C,188), Armour=C(0x4F594B,159);
    const Col Bright=C(0x878C77,170), Glass=C(0x26373C,69);

    // Recessed running gear and angular sill above the wheel wells.
    G.Box(V(0,0,46),V(413,125,18),Tyre);
    G.Box(V(0,0,54),V(210,155,8),Armour);
    for(double X:{-151.,151.}) G.Box(V(X,0,76),V(109,138,52),Armour);
    Long(G,Body,{{-213,0,91,75,26,.67},{-192,0,92,83,29},{-136,0,92,84,29},
          {-103,0,91,83,28}},12,.19);
    Long(G,Body,{{90,0,89,85,27},{117,0,91,84,24},{187,0,88,84,20},
          {211,0,84,79,18,.84}},12,.19);
    G.Box(V(-39,0,66),V(106,148,19),Rubber);
    G.Box(V(24,0,81),V(127,28,44),Charcoal);
    G.Box(V(24,0,104),V(122,26,6),Rubber);
    for(double S:{-1.,1.})
    {
        for(double X:{-141.,141.})
        {
            G.Beam(V(X-39,90*S,99),V(X+39,90*S,99),35,8.5,Armour);
            for(double D:{-1.,1.})
            {
                G.Beam(V(X+35*D,90*S,99),V(X+59*D,90*S,70),34,8.7,Armour);
                G.Beam(V(X+35*D,105*S,95),V(X+59*D,105*S,66),4.7,6,Tyre);
            }
            G.Box(V(X,106*S,95),V(73,5.8,6),Tyre);
            if(!Far)
            {
                G.Box(V(X-55,90*S,53),V(4,27,49),Rubber,R(-5,0,0));
                G.Box(V(X,91*S,105),V(60,12,4),Body);
            }
        }
        G.Box(V(0,S*92,43),V(163,24,7),Charcoal);
        G.Box(V(0,S*81,82),V(216,13,66),Armour);
        G.Box(V(0,S*74,89),V(186,5,39),Tyre);
        G.Box(V(0,S*89,56),V(151,8,7),Rubber);
        G.Beam(V(-134,S*83,117),V(106,S*83,117),9,11,Armour);
        for(double X:{-45.,34.})
        {
            G.Box(V(X,S*87,86),V(76,6,54),Charcoal);
            G.Box(V(X,S*89.5,88),V(72.5,5,49),Body);
            G.Box(V(X-23,S*92.5,104),V(15,3.8,4.4),Black);
            if(!Far)
            {
                G.Box(V(X-23,S*94.8,105),V(13,2.7,1.7),Steel);
                G.Box(V(X,S*92.3,76),V(63,1.4,3.2),Armour);
                G.Box(V(X,S*92.3,70),V(63,1.4,2.1),Armour);
            }
        }
        // C-pillars, open side windows, weather seals.
        G.Beam(V(105,S*80,116),V(56,S*70,188),8,9,Body);
        G.Beam(V(102,S*78,119),V(54,S*68,188),7,4,Tyre);
        G.Beam(V(-9,S*83,114),V(-12,S*71,187),9,10,Armour);
        G.Beam(V(-164,S*82,116),V(-129,S*73,185),14,11,Body);
        G.Beam(V(-92,S*82,119),V(-95,S*73,185),10,10,Body);
        Panel(G,V(-165,82*S,119),V(-91,82*S,119),V(-94,73*S,185),V(-129,73*S,185),V(0,S,0),Armour);
        G.Box(V(-116,S*85,129),V(37,6,15),Charcoal);
        G.Beam(V(94,81*S,125),V(79,S*102,135),4.5,4.5,Black);
        G.Box(V(77,S*105,139),V(8,16,24),Rubber,R(0,12*S,0));
        G.Box(V(72.8,S*105,139),V(2,13,20),Glass,R(0,12*S,0));
        for(double D:{-1.,1.})
            G.Beam(V(26+D*7,S*92.9,82),V(42+D*7,S*92.9,97),1.6,7.3,D>0?Ivory:Orange);
        if(!Far)
        {
            G.Beam(V(-92,S*72,134),V(-147,S*69,167),4,4,Steel);
            G.Beam(V(85,S*74,144),V(65,S*70,174),3.7,3.8,Charcoal);
            G.Beam(V(85,S*74,144),V(83,S*71,144),2.6,2.4,Silver);
            G.Beam(V(65,S*70,174),V(62,S*67,174),2.6,2.4,Silver);
            G.Box(V(27,S*70,108),V(33,8,7),Charcoal);
            for(int I=0;I<4;++I)
                G.Box(V(-103-7*I,S*88.3,129),V(2.9,1,11),Black,R(17,0,0));
            G.Box(V(-24,S*68,191),V(188,7,9),Charcoal);
            G.Box(V(0,S*102,47),V(150,4,3.4),Steel);
        }
    }
    // Rear armour and roof hatch.
    G.Beam(V(-167,0,116),V(-129,0,182),159,10,Armour);
    G.Beam(V(-158,0,140),V(-140,0,171),104,11,Glass);
    Block(G,V(-38,0,187),V(205,155,8.5),Body,3);
    G.Tube(V(-51,0,190),V(-51,0,199),44,Charcoal,12);
    G.Tube(V(-51,0,199),V(-51,0,209),39,Armour,12,33);
    G.Box(V(-45,0,212),V(68,31,16),Tyre);
    G.Box(V(-40,0,220),V(41,32,8),Armour);
    G.Tube(V(-12,0,213),V(77,0,213),5.2,Charcoal,9,3.4);
    G.Box(V(-18,-19,214),V(28,14,13),Charcoal);
    G.Box(V(-3,-19,214),V(3,9,7),C(0x427280,61));
    G.Box(V(54,0,192),V(15,103,10),Rubber);
    G.Box(V(62,0,192),V(2,99,5),White);
    // Bonnet relief and front face.
    Long(G,Armour,{{104,0,111,51,7},{129,0,110,43,9},{184,0,105,38,5},{199,0,102,35,2}},8,.34);
    G.Box(V(211,0,86),V(9,148,34),Armour);
    G.Box(V(216,0,85),V(5,87,27),Rubber);
    G.Box(V(213,0,59),V(29,176,19),Charcoal);
    G.Box(V(225,0,61),V(10,65,21),Steel);
    G.Box(V(229,0,61),V(3.6,52,10),Rubber);
    G.Box(V(-209,0,63),V(26,174,21),Charcoal);
    G.Box(V(-207,0,94),V(12,154,40),Armour);
    G.Box(V(-217,0,102),V(20,93,26),Charcoal);
    for(double S:{-1.,1.})
    {
        G.Box(V(216,60*S,89),V(7,31,22),Black);
        G.Box(V(220,60*S,92),V(2,26,6.8),White);
        G.Box(V(220,69*S,84),V(2,8,7),Yellow);
        G.Box(V(-214,64*S,96),V(5,18,26),Rubber);
        G.Box(V(-217,64*S,99),V(3,14,10),Red);
        G.Box(V(-217,64*S,88),V(3,14,4),Yellow);
        if(!Far)
        {
            G.Beam(V(122,S*53,116),V(197,S*48,106),8,2,Orange);
            G.Box(V(159,S*26,114),V(43,19,3),Black,R(-7,0,0));
            for(int I=0;I<6;++I)
                G.Box(V(144+I*6,S*26,117-I*.77),V(3.5,20,2),Steel,R(-13,0,0));
            G.Box(V(226,S*54,59),V(6,7,21),Orange);
            G.Box(V(219,S*81,60),V(18,9,19),Rubber);
            G.Beam(V(-215,S*32,93),V(-215,S*32,124),7,8,Black);
            G.Box(V(-222,S*32,105),V(11,9,5),Steel);
        }
    }
    for(int I=-5;I<=5;++I)
        G.Box(V(219,I*7.5,85),V(3.7,3.7,26.8),Steel,R(7,0,0));

    Seat(G,V(28,-38,88),Charcoal,Far);
    Seat(G,V(28,38,88),Charcoal,Far);
    if(Far) return;
    G.Tube(V(-122,61,173),V(-148,61,224),1.8,Tyre,6,.47);
    G.Box(V(98,0,112),V(17,151,35),Charcoal);
    G.Box(V(98,0,130),V(17.5,150,4),Tyre);
    Long(G,Body,{{103,0,119,76,13,.83},{116,0,117,73,9},{143,0,111,66,2}},10,.25);
    Block(G,V(92,-34,136),V(17,34,5),Rubber,1.9);
    G.Box(V(89,-34,137.4),V(13,27,1.4),Charcoal);
    Instrument(G,V(87,-34,129),26,12,0);
    Instrument(G,V(87,-4,126),21,13,1);
    Helm(G,V(70,-34,119),15.9);
    G.Box(V(100,39,132),V(13,30,3.4),Rubber);
    for(double Y:{-34.,32.})
    {
        G.Beam(V(105,Y+21,133),V(102,Y-10,134),1.2,1.5,Charcoal);
        G.Beam(V(102,Y-22,134),V(102,Y+5,134),.8,1.7,Rubber);
    }
    G.Box(V(88,-60,127),V(6,17,13),Rubber);
    for(int I=0;I<5;++I)
        G.Box(V(84.7,-60,123+I*2),V(1.4,14,.91),Charcoal);
    for(int I=0;I<5;++I)
    {
        G.Box(V(88,13+6*I,124),V(5,3.6,6),Black);
        G.Box(V(85,13+6*I,125),V(1,2.4,1.3),I==2?Yellow:Steel);
    }
    G.Box(V(63,0,184),V(6,34,4),Black);
}
}

FGeo Vehicle(int32 Kind,int32 Part,bool bFar)
{
    FGeo G;
    if(Kind==0)
    {
        if(Part==0||Part==1) Detail::Rover(G,bFar);
        if(Part==0||Part==2) Detail::Wheelset(G,true,bFar);
        if(Part==0||Part==3) Detail::Wheelset(G,false,bFar);
    }
    if(Kind==1&&Part==0) Detail::Launch(G,bFar);
    if(Kind==2)
    {
        if(Part==0) Detail::Falcon(G,bFar);
        if(Part==1||Part==2) Detail::Rotor(G,Part==1,bFar);
    }
    return G;
}
