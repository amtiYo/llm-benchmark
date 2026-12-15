namespace Detail
{
// The Salvager line. Different colour blocking and silhouettes make these legible
// even when their pickup highlights are hidden. The same art is carried by rivals.
inline void Salvager(FGeo& G,int Kind,bool Carried=false)
{
    const Col Trim=Tint(Accent(Kind),.76);
    const Col Paint=Kind==0?C(0x405E71,163):Kind==1?C(0x9A896B,202):Kind==2?C(0x9E4729,182):C(0x626852,209);
    if(Kind==0)
    {
        G.Box(V(-4,0,-8),V(6,4,14),Rubber,R(16,0,0));
        G.Box(V(0,0,-2.5),V(22,4,4),Charcoal);
        G.Box(V(0,0,1.3),V(26,4.35,4.6),Paint);
        G.Box(V(-6,0,-14),V(7,4.7,2),Steel);
        G.Box(V(5.5,0,-5),V(1.1,2.4,6),Black);
        G.Box(V(2,0,-8),V(7,2.4,1),Black);
        G.Box(V(-8,0,1),V(5,4.6,4),Black);
        G.Box(V(6,0,1),V(1.4,4.5,4.6),Carried?Orange:Accent(Kind));
        G.Box(V(-10,0,4.4),V(2,3,2),Charcoal);
        for(int I=0;I<4;++I)
            G.Box(V(-10+I*1.12,0,1),V(.5,4.7,3.8),Steel,R(-13,0,0));
        G.Box(V(10,0,4),V(1.3,1.3,1.2),Ivory);
        return;
    }
    const double L=Kind==3?49:Kind==2?39:36;
    const double Tail=Kind==3?-49:Kind==2?-39:-36;
    G.Box(V(-8,0,-1),V(27,5.6,10),Charcoal);
    G.Box(V(-4,0,3.8),V(33,6.6,4.6),Paint);
    G.Box(V((Tail-18)*.5,0,.4),V(-Tail-18,5,7.6),Rubber);
    G.Beam(V(Tail+1,0,-8),V(-19,0,-1),4.4,3.4,Paint);
    G.Box(V(Tail,0,-2),V(2.6,6.2,15),Tyre);
    G.Box(V(-10,0,-10),V(5.5,4.6,12),Rubber,R(17,0,0));
    if(Kind!=2)
    {
        G.Box(V(1,0,-10),V(6.6,4.8,14),Steel,R(-10,0,0));
        if(!Carried) G.Box(V(1.9,0,-16),V(7,5.5,2.6),Black,R(-10,0,0));
    }
    G.Tube(V(6,0,0),V(L,0,0),Kind==2?3.5:2,Black,8);
    if(Kind==2)
    {
        G.Tube(V(1,0,-4),V(L-3,0,-4),2.35,Steel,8);
        G.Box(V(16,0,-3),V(17,8,7.4),Paint);
        G.Box(V(-9,0,6),V(15,4.8,3),Black);
    }
    else
    {
        G.Box(V(16,0,0),V(22,6.8,7),Paint);
        G.Box(V(L-4,0,0),V(8,5.5,5.5),Charcoal);
        if(Kind==3)
        {
            G.Box(V(-6,0,8),V(12,5,6),Black);
            G.Tube(V(-20,0,12),V(6,0,12),3.7,Charcoal,10);
            G.Tube(V(1,0,12),V(9,0,12),4.5,Black,10,5.3);
            G.Tube(V(9,0,12),V(9.2,0,12),4,C(0x324855,55),10);
        }
        else
        {
            G.Box(V(-6,0,8),V(10,5.6,5.5),Rubber);
            G.Box(V(-6,0,10),V(8,5.8,2.2),C(0x8B6A3A,64));
        }
    }
    if(Kind!=2)
    {
        G.Box(V(14,0,4.1),V(25,4.9,1.3),Tyre);
        G.Tube(V(L-9,0,0),V(L-8,0,0),3.12,Orange,8);
    }
    G.Box(V(-17,0,1),V(2,6.9,7),Carried?Orange:Accent(Kind));
    G.Box(V(-14,0,1),V(1,6.9,7),Carried?Ivory:Trim);
    for(int I=0;I<5;++I)
        G.Box(V(9+I*3.1,0,Kind==2?-3:1),V(1.8,Kind==2?8.3:7,2.2),Black,R(-14,0,0));
}
}
FGeo Pickup(int32 Kind)
{
    using namespace Detail;
    FGeo G;
    const Col Light=Accent(Kind);
    const double Width=Kind==3?110:Kind==2?91:Kind==1?87:49;
    const double Edge=Width*.5;
    G.Box(V(0,0,2.2),V(Width,36,4.4),Rubber);
    G.Box(V(0,0,4.5),V(Width+.3,36.3,2.8),Light);
    G.Box(V(0,0,6.2),V(Width,36,1.8),Steel);
    G.Box(V(0,0,7.5),V(Width-5,31,1.3),Charcoal);
    for(double S:{-1.,1.})
    {
        G.Box(V(S*(Edge-5),0,3.9),V(5.5,36.8,7.6),Tyre);
        G.Box(V(0,S*15.3,8.35),V(Width-17,2.3,.7),Light);
        G.Box(V(S*(Edge-5),0,8.4),V(3.9,25,1.7),Rubber);
        for(int I=-1;I<=1;++I)
            G.Box(V(S*(Edge-5),I*5,9.3),V(2.9,2.3,.6),I==0?Light:Silver,R(0,25,0));
    }
    if(Kind<4)
    {
        FGeo Art;
        Salvager(Art,Kind);
        const double Scale=Kind==0?1.26:1.;
        G.Append(Art,FTransform(R(0,0,-42),V(0,0,23),V(Scale)));
        for(double S:{-1.,1.})
            G.Box(V(Width*.31*S,1,13),V(3,8,12),Steel);
    }
    else if(Kind==4)
    {
        Upright(G,C(0x2B465F,178),{{0,0,8,13,9},{0,0,12,16,10},{0,0,31,16,9},{0,0,39,11,7}},8,.24);
        for(double S:{-1.,1.})
        {
            G.Box(V(S*12,0,36),V(5,15,12),Charcoal);
            G.Box(V(0,S*9,26),V(24,2.8,22),Steel);
            for(double Z:{23.,30.})
                for(double D:{-1.,1.})
                    G.Beam(V(0,S*10.6,Z),V(8*D,S*10.6,Z+4),1.2,2.8,Light);
        }
    }
    else if(Kind==5)
    {
        Block(G,V(0,0,20),V(37,23,24),C(0xAF3730),2.1);
        for(double S:{-1.,1.})
        {
            G.Box(V(S*13,0,20),V(3,24,24.5),Rubber);
            G.Box(V(0,S*11.6,20),V(15,1,5),Ivory);
            G.Box(V(0,S*11.6,20),V(5,1.1,15),Ivory);
            G.Box(V(S*7,0,34),V(3,5,5),Tyre);
        }
        G.Box(V(0,0,37),V(16,5,3),Steel);
    }
    else
    {
        for(double X:{-9.,9.})
        {
            Upright(G,C(0x6E7643,155),{{X,0,8,5,5},{X,0,12,7.6,7.6},{X,0,23,7.6,7.6},{X,0,27,5,5}},8);
            G.Tube(V(X,0,19),V(X,0,22),7.8,Light,8);
            G.Tube(V(X,0,26),V(X,0,31),4,Black,8);
            G.Box(V(X,0,31),V(5,15,2),Silver);
            G.Beam(V(X,7,31),V(X,10,16),4,1.8,Steel);
        }
    }
    return G;
}
